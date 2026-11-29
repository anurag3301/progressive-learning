"""Contact sheets: one frame near the end of every sentence, 3x2 per image.

usage (manim venv, it has Pillow):  python sheet.py <video_dir> [480p15|1080p24] [SID ...]
writes $BUILD_DIR/sheets/<sid>_<n>.png. Review these instead of single stills.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import scene_classes, scene_mp4  # noqa: E402
from paths import build_dir, durations, video_dir  # noqa: E402

PAD = 0.35  # must match kit.Sec.PAD


def main():
    vdir = video_dir(sys.argv[1])
    q = sys.argv[2] if len(sys.argv) > 2 else "480p15"
    only = set(sys.argv[3:])
    bdir = build_dir(vdir)
    sdir = bdir / "sheets"
    sdir.mkdir(exist_ok=True)
    dur = durations(vdir)
    for sid, f, cls in scene_classes(vdir):
        if only and sid not in only:
            continue
        mp4 = scene_mp4(bdir, f, cls, q)
        if not mp4.exists():
            print("skip (not rendered):", mp4)
            continue
        t, frames = 0.0, []
        for i, s in enumerate(dur[sid]):
            t += s["dur"] + PAD
            png = sdir / f"_{sid}_{i}.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(t - 0.4, 0):.2f}",
                            "-i", str(mp4), "-frames:v", "1", "-vf", "scale=640:-1", str(png)], check=True)
            frames.append(png)
        for n in range(0, len(frames), 6):
            chunk = frames[n:n + 6]
            ims = [Image.open(p) for p in chunk]
            w, h = ims[0].size
            sheet = Image.new("RGB", (w * 3, h * 2), "black")
            d = ImageDraw.Draw(sheet)
            for j, im in enumerate(ims):
                x, y = (j % 3) * w, (j // 3) * h
                sheet.paste(im, (x, y))
                d.text((x + 6, y + 4), f"{sid}[{n + j}]", fill="yellow")
            out = sdir / f"{sid}_{n // 6}.png"
            sheet.save(out)
            print(out)
        for p in frames:
            p.unlink()


if __name__ == "__main__":
    main()
