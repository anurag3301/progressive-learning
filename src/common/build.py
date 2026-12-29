"""Cross-platform build driver (replaces the Linux render.sh). Normally called via ../../video.py.

usage (from the repo root, with any Python 3.10+):
  python src/common/build.py help                  list topics and videos
  python src/common/build.py video <name> [--ql]   render <topic>/<name>.mp4 (1080p24; --ql = 480p15 preview, no mp4)
  python src/common/build.py topic <topic>         render every video of a topic
  python src/common/build.py all                   render everything
  python src/common/build.py transcript            regenerate every transcript.md
  python src/common/build.py clean                 delete temp/
A video is any src/<topic>/<video>/ with a script.py. Scene files are scenes*.py;
a scene is a class with a SID attribute, rendered in script.py order.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace  # noqa: E402
from paths import COMMON, ROOT, build_dir, load_script, out_mp4  # noqa: E402

WIN = os.name == "nt"
if sys.stdout is not None and hasattr(sys.stdout, "reconfigure"):   # None under pythonw
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
VENVS = Path.home() / ".venvs"


def venv_py(name):
    return VENVS / name / ("Scripts/python.exe" if WIN else "bin/python")


def videos():
    """{video_name: video_dir}, sorted by topic then name."""
    out = {}
    for s in sorted((ROOT / "src").glob("*/*/script.py")):
        v = s.parent
        if v.parent.name in ("common",) or v.name.startswith("_"):
            continue
        if v.name in out:
            sys.exit(f"duplicate video name {v.name}: {out[v.name]} and {v}")
        out[v.name] = v
    return out


def env_for(vdir, bdir):
    e = dict(os.environ)
    paths = [str(COMMON), str(vdir.parent / "_common"), str(vdir)]
    e["PYTHONPATH"] = os.pathsep.join(paths + [e.get("PYTHONPATH", "")])
    e["BUILD_DIR"] = str(bdir)
    e["PYTHONIOENCODING"] = "utf-8"
    # on a native crash (seen: 0xC0000005 inside python312.dll), dump the Python stack of
    # every thread into the scene log, so the faulting library call can be identified
    e["PYTHONFAULTHANDLER"] = "1"
    return e


def scene_classes(vdir):
    """[(sid, file, class)] for every class with SID = "..." in scenes*.py."""
    found = {}
    for f in sorted(vdir.glob("scenes*.py")):
        for node in ast.parse(f.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.ClassDef):
                for st in node.body:
                    if (isinstance(st, ast.Assign) and any(getattr(t, "id", "") == "SID" for t in st.targets)
                            and isinstance(st.value, ast.Constant)):
                        found[st.value.value] = (f, node.name)
    order = [sid for sid, _ in load_script(vdir)]
    missing = [s for s in order if s not in found]
    if missing:
        sys.exit(f"{vdir.name}: no scene class for {missing}")
    return [(sid, *found[sid]) for sid in order]


# PL_HIDDEN=1 (set by the login render window): never open console windows for child
# processes, and send their output to our own stdout (the window's log file).
HIDDEN = WIN and os.environ.get("PL_HIDDEN") == "1"


def quiet(kw=None):
    kw = dict(kw or {})
    if HIDDEN:
        kw["creationflags"] = kw.get("creationflags", 0) | subprocess.CREATE_NO_WINDOW
        if "stdout" not in kw and "capture_output" not in kw and hasattr(sys.stdout, "fileno"):
            kw["stdout"], kw["stderr"] = sys.stdout, subprocess.STDOUT
    return kw


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **quiet(kw))


def fresh(out, inputs):
    """True if `out` exists and is newer than every existing input (resume support)."""
    if not out.exists() or out.stat().st_size == 0:
        return False
    t = out.stat().st_mtime
    return all(t > p.stat().st_mtime for p in inputs if p.exists())


def scene_media(bdir, cls):
    return bdir / "media" / cls


def scene_mp4(bdir, f, cls, quality):
    return scene_media(bdir, cls) / "videos" / f.stem / quality / f"{cls}.mp4"


def native_crash(rc):
    """Process died from a crash, not a Python error (which exits 1)."""
    return rc < 0 or rc > 255          # POSIX signal, or a Windows NTSTATUS like 0xC0000005


def render_scene(vdir, bdir, env, f, cls, ql):
    q = ["-ql"] if ql else ["-r", "1920,1080", "--fps", "24"]
    log = bdir / "logs" / f"{cls}.log"
    # one media dir per scene: parallel manim processes sharing media/texts race
    # on the same cached SVG files (ParseError: no element found)
    cmd = [venv_py("manim"), "-m", "manim", "render", *q, "--disable_caching",
           "--media_dir", scene_media(bdir, cls), f.name, cls]
    mp4 = scene_mp4(bdir, f, cls, "480p15" if ql else "1080p24")
    # resume: a final scene render newer than everything it depends on is reused, so an
    # interrupted build only re-renders the scenes it had not finished
    if not ql and fresh(mp4, [f, *vdir.glob("*.py"), *(vdir.parent / "_common").glob("*.py"), bdir / "durations.json", COMMON / "kit.py", COMMON / "pace.py"]):
        print(f"reuse {cls} (already rendered)", flush=True)
        return cls, mp4, []
    # Under heavy parallel load a manim process occasionally dies with a native crash
    # (Windows 0xC0000005 access violation in cairo/pango, or a signal on Linux) while
    # the same scene renders fine on a second try. Retry those; never retry real errors.
    for attempt in range(1, 4):
        with open(log, "w", encoding="utf-8") as lf:
            rc = subprocess.run([str(c) for c in cmd], cwd=vdir, env=env, stdout=lf,
                                stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW if HIDDEN else 0).returncode
        text = log.read_text(encoding="utf-8", errors="replace")
        bad = [l for l in text.splitlines() if re.search(r"OVERRUN|Traceback|\w+Error:", l)]
        if rc == 0 or bad or not native_crash(rc):
            break
        print(f"{cls}: native crash (exit {rc}), retry {attempt}/2", flush=True)
    if rc or bad or not mp4.exists():
        return cls, None, (bad[:8] or [f"exit {rc}, see {log}"])
    return cls, mp4, []


def probe(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,width,height:format=duration",
                        "-of", "default=nw=1", str(mp4)], capture_output=True, text=True, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW if HIDDEN else 0)
    return r.stdout


def build_video(name, ql=False):
    vdir = videos().get(name) or sys.exit(f"unknown video {name}; run: python video.py")
    bdir = build_dir(vdir)
    (bdir / "logs").mkdir(exist_ok=True)
    env = env_for(vdir, bdir)
    run([sys.executable, COMMON / "transcript.py", vdir])
    run([venv_py("video"), COMMON / "tts.py", vdir], env=env)
    scenes = scene_classes(vdir)
    jobs = int(os.environ.get("JOBS", os.cpu_count() or 4))  # one manim process per scene
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        res = list(ex.map(lambda s: render_scene(vdir, bdir, env, s[1], s[2], ql), scenes))
    errs = [(c, e) for c, m, e in res if e]
    for c, e in errs:
        print(f"FAILED {c}:", *e, sep="\n  ")
    if errs:
        sys.exit(1)
    print("scenes ok:", ", ".join(c for c, _, _ in res))
    if ql:
        print(f"preview renders in {bdir / 'media'} (no mp4 written for -ql)")
        return
    out = out_mp4(vdir)
    out.parent.mkdir(exist_ok=True)
    lst = bdir / "concat.txt"
    lst.write_text("".join(f"file '{m.as_posix()}'\n" for _, m, _ in res), encoding="utf-8")
    if os.environ.get("ENC") == "amf":   # AMD GPU encoder (RX 9070 XT etc.)
        venc = ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp",
                "-qp_i", "18", "-qp_p", "20", "-pix_fmt", "yuv420p"]
    else:                                # default: CPU x264, best quality per MB
        venc = ["-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p"]
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
         # each scene's audio ends a little before its video; fill the joins with
         # silence so later scenes' narration stays in sync
         *venc, "-r", "24", "-af", "aresample=async=1:first_pts=0", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    info = probe(out)
    ok = ("width=1920" in info and "height=1080" in info and "codec_name=h264" in info
          and "codec_name=aac" in info)
    print(info.strip())
    if not ok:
        sys.exit(f"{out}: not 1920x1080 h264+aac")
    print(f"OK {out.relative_to(ROOT)}")


# -s skips frame drawing (only layout + timing are computed): ~2x faster, same findings
LINT_FLAGS = os.environ.get("LINT_FLAGS", "-ql -s --dry_run").split()


def lint_video(name):
    """No-render check for machines that cannot render (the VPS): runs TTS, then
    every scene with LAYOUT_LINT=1 in Manim dry-run mode. Reports OVERRUN,
    exceptions, layout problems (off-frame, subtitle zone, overlapping text) and
    PACE (narration too dense or too fast, see pace.py).
    Writes temp/<topic>/<video>/lint.txt; exit code 1 if anything was found."""
    vdir = videos().get(name) or sys.exit(f"unknown video {name}")
    bdir = build_dir(vdir)
    (bdir / "logs").mkdir(exist_ok=True)
    env = env_for(vdir, bdir)
    env["LAYOUT_LINT"] = "1"
    run([sys.executable, COMMON / "transcript.py", vdir])
    run([venv_py("video"), COMMON / "tts.py", vdir], env=env)
    durs = json.loads((bdir / "durations.json").read_text(encoding="utf-8"))
    found = [f"PACE {p}" for p in pace.check(durs)]
    for sid, f, cls in scene_classes(vdir):
        log = bdir / "logs" / f"lint_{cls}.log"
        cmd = [venv_py("manim"), "-m", "manim", "render", *LINT_FLAGS, "--disable_caching",
               "--media_dir", scene_media(bdir, cls), f.name, cls]
        with open(log, "w", encoding="utf-8") as lf:
            rc = subprocess.run([str(c) for c in cmd], cwd=vdir, env=env, stdout=lf,
                                stderr=subprocess.STDOUT).returncode
        text = log.read_text(encoding="utf-8", errors="replace")
        bad = [l.strip() for l in text.splitlines() if re.search(r"^LAYOUT |OVERRUN|Traceback|\w+Error:", l)]
        if rc and not bad:
            bad = [f"exit {rc}, see {log}"]
        print(f"{cls:<18} {'ok' if not bad else str(len(bad)) + ' issue(s)'}", flush=True)
        found += [f"{cls}: {b}" for b in bad]
    (bdir / "lint.txt").write_text("\n".join(found) + ("\n" if found else ""), encoding="utf-8")
    for b in found:
        print("  " + b)
    print(pace.summary(durs))
    print(f"lint {name}: {'CLEAN' if not found else str(len(found)) + ' issue(s)'}")
    if found:
        sys.exit(1)


def help_():
    by_topic = {}
    for name, v in videos().items():
        by_topic.setdefault(v.parent.name, []).append((name, v))
    for t, vs in by_topic.items():
        print(f"topic {t}   (python video.py {t})")
        for name, v in vs:
            r = subprocess.run([sys.executable, COMMON / "transcript.py", v, "--title"],
                               capture_output=True, text=True)
            print(f"  python video.py {name:<24} {r.stdout.strip()}")
        print()


def main(argv):
    cmd = argv[0] if argv else "help"
    if cmd == "help":
        help_()
    elif cmd == "video":
        build_video(argv[1], "--ql" in argv)
    elif cmd == "lint":
        lint_video(argv[1])
    elif cmd == "topic":
        for name, v in videos().items():
            if v.parent.name == argv[1]:
                build_video(name)
    elif cmd == "all":
        for name in videos():
            build_video(name)
    elif cmd == "transcript":
        for v in videos().values():
            run([sys.executable, COMMON / "transcript.py", v])
    elif cmd == "clean":
        shutil.rmtree(ROOT / "temp", ignore_errors=True)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
