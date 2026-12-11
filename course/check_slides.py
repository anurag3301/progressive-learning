"""Check src/<topic>/<id>/slides.md against the video's real demo files.

  python course/check_slides.py              # every video that has slides.md
  python course/check_slides.py cpp02_object_lifetime rust01_why_rust

For each slides.md:
  * a fenced block with a file name (```cpp storage.cpp) must equal demo/<name> exactly
  * every line of an ```output block must appear in demo/out.txt (real output only)
  * the slide must parse: --- separators, closed fences, a ## title per slide
Exit code 1 if anything fails.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"^\s*```\s*([\w+-]*)\s*(.*)$")


def slides_of(text):
    text = re.sub(r"<!--.*?-->", "", text.replace("\r\n", "\n"), flags=re.S)
    out, cur, fence = [], [], False
    for line in text.split("\n"):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        if not fence and re.match(r"^---\s*$", line):
            out.append(cur); cur = []
        else:
            cur.append(line)
    out.append(cur)
    return [s for s in out if "".join(s).strip()], fence


def check(d):
    errs = []
    sl = d / "slides.md"
    slides, open_fence = slides_of(sl.read_text(encoding="utf-8"))
    if open_fence:
        errs.append("unclosed ``` fence")
    out_file = d / "demo" / "out.txt"
    out_lines = set(out_file.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").split("\n")) if out_file.exists() else None
    nfiles = nout = 0
    for k, lines in enumerate(slides, 1):
        if not any(re.match(r"^#{1,3}\s+\S", l) for l in lines):
            errs.append(f"slide {k}: no ## title")
        i = 0
        while i < len(lines):
            m = FENCE.match(lines[i])
            if not m:
                i += 1; continue
            lang, name = m.group(1).lower(), m.group(2).strip()
            body = []
            i += 1
            while i < len(lines) and not re.match(r"^\s*```\s*$", lines[i]):
                body.append(lines[i]); i += 1
            i += 1
            text = "\n".join(body)
            if name:
                f = d / "demo" / name
                nfiles += 1
                if not f.exists():
                    errs.append(f"slide {k}: {name} is not in demo/")
                elif f.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n") != text:
                    errs.append(f"slide {k}: {name} differs from demo/{name}")
            if lang == "output":
                nout += 1
                if out_lines is None:
                    errs.append(f"slide {k}: output block but no demo/out.txt")
                else:
                    bad = [l for l in body if l not in out_lines]
                    if bad:
                        errs.append(f"slide {k}: {len(bad)} output line(s) not in demo/out.txt, first: {bad[0]!r}")
    return len(slides), nfiles, nout, errs


def main(ids):
    dirs = sorted(p.parent for p in (ROOT / "src").glob("*/*/slides.md"))
    if ids:
        dirs = [p for p in dirs if p.name in ids]
        missing = set(ids) - {p.name for p in dirs}
        for m in sorted(missing):
            print(f"FAIL {m}: no slides.md")
    bad = bool(ids) and bool(missing)
    for d in dirs:
        n, nf, no, errs = check(d)
        print(f"{'FAIL' if errs else 'ok  '} {d.name}: {n} slides, {nf} files, {no} output blocks")
        for e in errs:
            print("     ", e)
        bad |= bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
