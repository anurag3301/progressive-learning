# progressive-learning

Narrated tutorial videos on systems programming (C++, Rust, Linux, crypto, data structures and algorithms, embedded),
built from source: `script.py` narration -> Piper TTS -> Manim scenes -> ffmpeg, 1080p.

```
python video.py                     # list topics and videos
python video.py cpp_raii_demo       # render cpp/cpp_raii_demo.mp4
python video.py preview <video>     # fast 480p layout preview
python video.py sheet <video>       # contact sheets of the preview (temp/<topic>/<video>/sheets)
$env:ENC='amf'; python video.py <video>   # encode on the AMD GPU instead of x264
```

Setup and the full workflow: [.claude/skills/tutorial-video/SKILL.md](.claude/skills/tutorial-video/SKILL.md).

## Plan
- [plan/SCOPE.md](plan/SCOPE.md): what a systems programmer needs to learn (the long-term map).
- [plan/PLAN-01-months-1-2.md](plan/PLAN-01-months-1-2.md): the first 90 videos, every track to 10 or more.
- [plan/PLAN-02-every-track-to-20.md](plan/PLAN-02-every-track-to-20.md): the next 92, every track to 20.

## Course page
A local course page for watching the videos with progress tracking:
`http://127.0.0.1:8377/`. Today's videos come from the plan, there are topic folders
(found automatically from `<topic>/*.mp4`), the player resumes where you left off, and
videos are ticked off automatically when you finish them.

```
python course/server.py                 # run it by hand
python course/install_autostart.py      # Startup-folder shortcut -> course/start_server.vbs (re-run if the repo moves)
python course/install_autostart.py --remove
```
Plain Python standard library, no build step. Progress lives in `course/progress.json` (not in git).
