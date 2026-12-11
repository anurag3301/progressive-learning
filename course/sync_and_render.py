"""PC half of the nightly pipeline: run at login (course/start_server.vbs starts it).

1. git fetch the VPS remote ("vps") and merge its vps/nightly branch into main
   (skipped if you have uncommitted changes to tracked files, so it never clobbers work)
2. render every video that has sources (src/<topic>/<id>/scenes.py) but no
   <topic>/<id>.mp4 yet, at below-normal CPU priority so the PC stays usable
3. tick rendered videos in plan/PLAN-*.md, commit that, push main to origin and to vps
   (the videos' slides.md come with the merge as sources and go out with this push;
   slides_status() reports any that are missing or fail course/check_slides.py)

  python course/sync_and_render.py            # what login runs
  python course/sync_and_render.py --dry-run  # only report what it would do
Status for the course page: temp/course/sync.json. Log: temp/course/sync.log.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "temp" / "course"
STATUS = STATE / "sync.json"
LOCK = STATE / "sync.lock"
REMOTE, BRANCH = "vps", "vps/nightly"
WIN = os.name == "nt"
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LOW = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
DRY = "--dry-run" in sys.argv
status = {"started": int(time.time()), "state": "starting", "merged": [], "pending": [],
          "rendered": [], "failed": [], "current": None, "notes": []}


def save(**kw):
    status.update(kw)
    status["updated"] = int(time.time())
    STATUS.write_text(json.dumps(status, indent=1), encoding="utf-8")


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)


def git(*args, check=False, timeout=120):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def lock():
    if LOCK.exists():
        try:
            pid = int(LOCK.read_text())
            if WIN:
                alive = str(pid) in subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True,
                                                   text=True, creationflags=NOWIN).stdout
            else:
                os.kill(pid, 0)
                alive = True
            if alive:
                return False
        except (ValueError, OSError):
            pass
    LOCK.write_text(str(os.getpid()))
    return True


def plan_order():
    ids = []
    for pf in sorted((ROOT / "plan").glob("PLAN-*.md")):
        ids += re.findall(r"^- \[[ xX]\] `([^`]+)`", pf.read_text(encoding="utf-8"), re.M)
    return ids


def pending_videos():
    order = {v: i for i, v in enumerate(plan_order())}
    out = []
    for s in (ROOT / "src").glob("*/*/scenes.py"):
        vdir = s.parent
        topic, vid = vdir.parent.name, vdir.name
        if topic == "common" or vid.startswith("_") or not (vdir / "script.py").exists():
            continue
        if not (ROOT / topic / f"{vid}.mp4").exists():
            out.append(vid)
    return sorted(out, key=lambda v: (order.get(v, 10**6), v))


def slides_status(ids):
    """{id: "ok" | "missing" | "check failed: ..."} for each video's src/<topic>/<id>/slides.md,
    checked with course/check_slides.py (file blocks = demo/ files, output lines in demo/out.txt).
    Slides are sources written next to the video by the VPS writer: they arrive with the
    merge and go out with the push, so this only reports; it never blocks a render."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_slides
    out = {}
    for vid in ids:
        d = next((p for p in (ROOT / "src").glob(f"*/{vid}") if p.is_dir()), None)
        if d is None or not (d / "slides.md").exists():
            out[vid] = "missing"
            continue
        try:
            errs = check_slides.check(d)[3]
        except Exception as e:  # noqa: BLE001
            errs = [f"{type(e).__name__}: {e}"]
        out[vid] = "ok" if not errs else f"check failed: {errs[0]}"
    status["slides"] = out
    bad = {k: v for k, v in out.items() if v != "ok"}
    if out:
        status["notes"].append("slides: " + (f"all {len(out)} ok" if not bad else "; ".join(f"{k} {v}" for k, v in bad.items())))
        for k, v in bad.items():
            log(f"slides {k}: {v}")
    return out


def tick(vid):
    for pf in (ROOT / "plan").glob("PLAN-*.md"):
        t = pf.read_text(encoding="utf-8")
        n = t.replace(f"- [ ] `{vid}`", f"- [x] `{vid}`")
        if n != t:
            pf.write_text(n, encoding="utf-8")
            return True
    return False


def sync():
    if git("remote").stdout.split().count(REMOTE) == 0:
        status["notes"].append("no 'vps' remote configured; skipping fetch")
        return
    if git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() != "main":
        status["notes"].append("not on main; skipping merge")
        return
    r = git("fetch", "--quiet", REMOTE, timeout=60)
    if r.returncode:
        status["notes"].append(f"fetch failed: {r.stderr.strip()[:200]}")
        return
    new = git("log", "--format=%s", f"main..{REMOTE}/{BRANCH}").stdout.strip().splitlines()
    if not new:
        status["notes"].append("nothing new from the VPS")
        return
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        status["notes"].append("uncommitted changes to tracked files; merge skipped (commit, then re-run)")
        return
    if DRY:
        status["notes"].append(f"would merge {len(new)} commit(s)")
        status["merged"] = new
        return
    # vps/nightly is built on top of main, so this is normally a fast-forward: no merge
    # commit, nothing to sign, no passphrase dialog at login. Only a real divergence
    # needs a (signed) merge commit.
    r = git("merge", "--ff-only", f"{REMOTE}/{BRANCH}")
    if r.returncode:
        r = git("merge", "--no-edit", f"{REMOTE}/{BRANCH}", timeout=900)
    if r.returncode:
        git("merge", "--abort")
        status["notes"].append(f"merge failed and was aborted: {r.stdout.strip()[:200]}")
        return
    status["merged"] = new
    log(f"merged {len(new)} commit(s) from {REMOTE}/{BRANCH}")


def render_all():
    todo = pending_videos()
    save(pending=todo, state="rendering" if todo and not DRY else "idle")
    jobs = str(max(2, (os.cpu_count() or 4) // 2))
    for vid in todo:
        if DRY:
            continue
        save(current=vid)
        logf = STATE / f"render_{vid}.log"
        log(f"render {vid} (JOBS={jobs})")
        with open(logf, "w", encoding="utf-8") as lf:
            rc = subprocess.run([sys.executable, str(ROOT / "video.py"), vid], cwd=ROOT,
                                env={**os.environ, "JOBS": jobs, "PYTHONIOENCODING": "utf-8"},
                                stdout=lf, stderr=subprocess.STDOUT,
                                creationflags=NOWIN | LOW).returncode
        if rc == 0:
            status["rendered"].append(vid)
            tick(vid)
        else:
            status["failed"].append(vid)
            log(f"render {vid} FAILED, see {logf}")
        save(current=None)


def commit_plan(rendered):
    """Commit the plan ticks for `rendered`. Commits are GPG-signed (commit.gpgsign), so
    this can wait on Gpg4win's passphrase dialog: generous timeout. Returns (ok, message)."""
    git("add", "plan")
    if not git("diff", "--cached", "--quiet").returncode:
        return True, "nothing to commit"
    r = git("commit", "-q", "-m", f"render {time.strftime('%Y-%m-%d')}: " + ", ".join(rendered), timeout=900)
    if r.returncode:
        return False, (r.stderr or r.stdout).strip()[:300] or f"git commit exit {r.returncode}"
    return True, git("log", "-1", "--format=%h %s").stdout.strip()


def push_all():
    """Push main to GitHub and to the VPS. Returns (ok, message)."""
    msgs, ok = [], True
    for remote in ("origin", REMOTE):
        r = git("push", "--quiet", remote, "main", timeout=120)
        ok &= r.returncode == 0
        msgs.append(f"{remote}: {'ok' if r.returncode == 0 else r.stderr.strip()[:150]}")
    status["notes"].append("push " + "; ".join(msgs))
    return ok, "; ".join(msgs)


def publish():
    """Headless (CLI) variant: commit and push without asking."""
    if DRY or not status["rendered"]:
        return
    ok, msg = commit_plan(status["rendered"])
    status["notes"].append(f"commit: {msg}")
    if ok:
        push_all()


def upload():
    """Copy new/changed mp4s, posters and transcripts to the VPS course site."""
    if DRY:
        return
    save(state="uploading")
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import publish as pub
        sent = pub.main()
        status["notes"].append(f"uploaded {len(sent)} file(s) to anurag3301.dev/learn")
    except Exception as e:  # noqa: BLE001  (offline VPS must not break the local render)
        status["notes"].append(f"upload to VPS failed: {e}")


def main():
    STATE.mkdir(parents=True, exist_ok=True)
    if sys.stdout is None or sys.stderr is None:          # started hidden by pyw
        sys.stdout = sys.stderr = open(STATE / "sync.log", "a", encoding="utf-8", buffering=1)
    if not lock():
        log("another sync is running; exiting")
        return
    try:
        save(state="syncing")
        sync()
        slides_status(pending_videos())
        render_all()
        publish()
        upload()
        save(state="done", finished=int(time.time()))
        log(f"done: merged {len(status['merged'])}, rendered {status['rendered']}, failed {status['failed']}")
    except Exception as e:  # noqa: BLE001  (never crash silently at login)
        status["notes"].append(f"error: {e}")
        save(state="error")
        log(f"error: {e}")
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
