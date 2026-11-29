"""Write transcript.md next to script.py, or print the video title.

usage: python transcript.py <video_dir>          -> writes <video_dir>/transcript.md
       python transcript.py <video_dir> --title  -> prints the one-line title
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import load_script, video_dir  # noqa: E402


def title(vdir: Path) -> str:
    t = vdir / "TITLE"
    if t.exists():
        return t.read_text(encoding="utf-8").strip()
    return load_script(vdir)[0][1][0]


def write(vdir: Path):
    lines = [f"# {title(vdir)}", ""]
    for sid, sents in load_script(vdir):
        lines += [f"## {sid}", "", " ".join(sents), ""]
    (vdir / "transcript.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    v = video_dir(sys.argv[1] if len(sys.argv) > 1 else None)
    if "--title" in sys.argv:
        print(title(v))
    else:
        write(v)
