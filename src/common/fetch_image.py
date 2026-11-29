"""Download ONE user-approved web image into a video's assets/ and record its credit.

usage (manim venv, it has Pillow):
  python src/common/fetch_image.py <video_dir> <url> <name> --license "CC BY-SA 4.0" \
      --author "Jane Doe" --source "<page url>"
writes <video_dir>/assets/<name>.png (re-encoded, max 1920 px wide) and appends a
line to <video_dir>/assets/CREDITS.md. The download is treated as untrusted data:
it must decode as an image or it is deleted.
"""
import argparse
import io
import sys
import urllib.request
from pathlib import Path

from PIL import Image

MAX_BYTES = 15 * 1024 * 1024
UA = "progressive-learning-video-builder/1.0 (educational video tooling)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir")
    ap.add_argument("url")
    ap.add_argument("name")
    ap.add_argument("--license", required=True)
    ap.add_argument("--author", required=True)
    ap.add_argument("--source", required=True, help="page the image and license were read from")
    a = ap.parse_args()

    if not a.url.startswith("https://"):
        sys.exit("only https URLs")
    assets = Path(a.video_dir).resolve() / "assets"
    assets.mkdir(exist_ok=True)
    req = urllib.request.Request(a.url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        sys.exit("image larger than 15 MB, refused")
    try:
        im = Image.open(io.BytesIO(data))
        im.verify()                                # structural check
        im = Image.open(io.BytesIO(data)).convert("RGBA")
    except Exception as e:                         # noqa: BLE001
        sys.exit(f"not a decodable image: {e}")
    if im.width > 1920:
        im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    out = assets / f"{a.name}.png"
    im.save(out, "PNG")
    with open(assets / "CREDITS.md", "a", encoding="utf-8") as f:
        if f.tell() == 0:
            f.write("# Image credits\n\n| file | author | license | source |\n|---|---|---|---|\n")
        f.write(f"| {out.name} | {a.author} | {a.license} | {a.source} |\n")
    print(f"{out} {im.width}x{im.height} ({len(data)//1024} KB downloaded)")


if __name__ == "__main__":
    main()
