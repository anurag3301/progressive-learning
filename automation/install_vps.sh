#!/bin/bash
# One-time setup of the nightly writer on the VPS (run from the repo root on the VPS).
# Prerequisites (done once with sudo): python3-venv python3-dev gdb valgrind clang rustc
# cargo libcairo2-dev libpango1.0-dev pkg-config fonts-noto-core fonts-dejavu-core ltrace,
# a 2 GB swap file, and `sudo loginctl enable-linger $USER` so the timer runs logged out.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -x ~/.venvs/video/bin/python ] || { python3 -m venv ~/.venvs/video && ~/.venvs/video/bin/pip install -q piper-tts; }
[ -x ~/.venvs/manim/bin/python ] || { python3 -m venv ~/.venvs/manim && ~/.venvs/manim/bin/pip install -q manim; }
[ -f src/common/voice/en_US-lessac-medium.onnx ] || \
    ~/.venvs/video/bin/python -m piper.download_voices en_US-lessac-medium --data-dir src/common/voice

mkdir -p ~/.config/systemd/user
cp automation/systemd/pl-nightly.service automation/systemd/pl-nightly.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now pl-nightly.timer
# the course page is served by the main website (anurag3301.dev/learn, learn/ blueprint)
systemctl --user list-timers pl-nightly.timer --no-pager
