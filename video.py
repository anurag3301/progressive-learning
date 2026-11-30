"""Single entry point for every video (replaces the Makefile). Any Python works:
it re-runs itself inside ~/.venvs/manim.

  python video.py                     list topics and videos
  python video.py <video>             render <topic>/<video>.mp4 at 1080p24
  python video.py <topic>             render every video of a topic
  python video.py all | transcript | clean
  python video.py preview <video>     480p15 layout preview, no mp4
  python video.py sheet <video>       contact sheets of the preview -> temp/<topic>/<video>/sheets
Env: ENC=amf (AMD GPU encode), JOBS=<n> (parallel scene renders, default = CPU threads).
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = Path.home() / ".venvs" / "manim" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

if Path(sys.executable).resolve() != VENV_PY.resolve():
    if not VENV_PY.exists():
        sys.exit(f"missing {VENV_PY}; see .claude/skills/tutorial-video/SKILL.md (Setup)")
    kw = {}
    if os.name == "nt" and os.environ.get("PL_HIDDEN") == "1":   # login render window: no consoles
        kw = {"creationflags": subprocess.CREATE_NO_WINDOW, "stdout": sys.stdout, "stderr": subprocess.STDOUT}
    sys.exit(subprocess.run([str(VENV_PY), __file__, *sys.argv[1:]], **kw).returncode)

sys.path.insert(0, str(ROOT / "src" / "common"))
import build  # noqa: E402


def main(argv):
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(__doc__)
        return build.main(["help"])
    cmd, rest = argv[0], argv[1:]
    if cmd in ("all", "transcript", "clean"):
        return build.main([cmd])
    if cmd == "lint":
        return build.main(["lint", rest[0]])
    if cmd == "preview":
        return build.main(["video", rest[0], "--ql"])
    if cmd == "sheet":
        vdir = build.videos().get(rest[0]) or sys.exit(f"unknown video {rest[0]}")
        return subprocess.run([sys.executable, str(ROOT / "src/common/sheet.py"), str(vdir),
                               "480p15", *rest[1:]], check=True)
    vids = build.videos()
    if cmd in vids:
        return build.main(["video", cmd])
    if cmd in {v.parent.name for v in vids.values()}:
        return build.main(["topic", cmd])
    sys.exit(f"unknown target {cmd!r}; run: python video.py")


if __name__ == "__main__":
    main(sys.argv[1:])
