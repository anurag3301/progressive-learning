"""Path helpers shared by every tool. Works on Windows and Linux.

A video dir is src/<topic>/<video>/ (it holds script.py). Intermediates go to
temp/<topic>/<video>/ (BUILD_DIR), finished videos to <topic>/<video>.mp4.
"""
import importlib.util
import json
import os
from pathlib import Path

COMMON = Path(__file__).resolve().parent
ROOT = COMMON.parent.parent
VOICE = COMMON / "voice" / "en_US-lessac-medium.onnx"


def video_dir(arg=None) -> Path:
    return Path(arg).resolve() if arg else Path.cwd().resolve()


def topic_video(vdir: Path):
    rel = vdir.relative_to(ROOT / "src")
    return rel.parts[0], rel.parts[1]


def build_dir(vdir: Path) -> Path:
    env = os.environ.get("BUILD_DIR")
    if env:
        b = Path(env)
    else:
        t, v = topic_video(vdir)
        b = ROOT / "temp" / t / v
    b.mkdir(parents=True, exist_ok=True)
    return b


def out_mp4(vdir: Path) -> Path:
    t, v = topic_video(vdir)
    return ROOT / t / f"{v}.mp4"


def load_script(vdir: Path):
    spec = importlib.util.spec_from_file_location("script", vdir / "script.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.SCENES


def durations(vdir: Path) -> dict:
    return json.loads((build_dir(vdir) / "durations.json").read_text(encoding="utf-8"))
