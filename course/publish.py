"""Upload rendered videos (and their poster images) to the VPS course site.

  python course/publish.py            # upload whatever is missing or changed
  python course/publish.py --dry-run  # only list what would be uploaded

On the VPS, https://anurag3301.dev/learn/ (the learn/ blueprint of the anurag3301.dev
repo) serves them from ~/progressive-learning. mp4s are gitignored, so they travel by scp, not git.
Posters are made here with ffmpeg (the VPS has none) into temp/course/posters/ and
uploaded to the same path, where the server picks them up as a ready cache.
Called by sync_and_render.py after rendering; safe to run any time.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "anurag@anurag3301.dev"
RDIR = "progressive-learning"
SKIP = {"src", "temp", "plan", "course", "automation", ".git", ".claude"}
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15"]


def local_files():
    """{relative posix path: size} for every mp4 and its poster."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from server import poster_path                    # same cache the local server uses
    out = {}
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name not in SKIP and not p.name.startswith(".")):
        for mp4 in sorted(d.glob("*.mp4")):
            out[mp4.relative_to(ROOT).as_posix()] = mp4.stat().st_size
            poster = poster_path(d.name, mp4.stem) if shutil.which("ffmpeg") else None
            if poster:
                out[poster.relative_to(ROOT).as_posix()] = poster.stat().st_size
            tx = ROOT / "src" / d.name / mp4.stem / "transcript.md"   # generated, so not in git
            if tx.exists():
                out[tx.relative_to(ROOT).as_posix()] = tx.stat().st_size
    return out


def remote_sizes(paths):
    # The paths go over stdin, one per line: as one command line they got too long for ssh
    # (~200 files) and were cut off mid-quote.
    script = "cd ~/%s && while IFS= read -r f; do [ -f \"$f\" ] && echo \"$(stat -c %%s \"$f\") $f\"; done; true" % RDIR
    # bytes, not text: text mode on Windows would send CRLF and every path would end in \r
    r = subprocess.run(SSH + [HOST, script], input=("\n".join(paths) + "\n").encode(), capture_output=True,
                       timeout=60, creationflags=NOWIN)
    if r.returncode:
        raise RuntimeError(f"ssh failed: {r.stderr.decode(errors='replace').strip()}")
    sizes = {}
    for line in r.stdout.decode().splitlines():
        size, _, path = line.partition(" ")
        sizes[path] = int(size)
    return sizes


def main(dry=False):
    files = local_files()
    have = remote_sizes(list(files))
    todo = [p for p, s in files.items() if have.get(p) != s]
    total = sum(files[p] for p in todo) / 1e6
    print(f"publish: {len(todo)} file(s), {total:.1f} MB to upload")
    if dry or not todo:
        for p in todo:
            print("  would upload", p)
        return todo
    dirs = sorted({str(Path(p).parent.as_posix()) for p in todo})
    subprocess.run(SSH + [HOST, f"cd ~/{RDIR} && mkdir -p " + " ".join(f"'{d}'" for d in dirs)],
                   check=True, timeout=60, creationflags=NOWIN)
    for p in todo:                                     # one file per scp: simple, resumable by re-run
        print("  upload", p, flush=True)
        subprocess.run(["scp", "-q", "-p", "-o", "BatchMode=yes", str(ROOT / p), f"{HOST}:{RDIR}/{p}"],
                       check=True, timeout=1800, creationflags=NOWIN)
    return todo


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
