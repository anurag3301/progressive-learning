---
name: tutorial-video
description: Build narrated tutorial videos (always 1080p mp4) about systems programming topics (C++, Rust, Linux, crypto, data structures and algorithms, embedded) or a codebase, natively on Windows. Pipeline is script.py -> Piper TTS -> Manim scenes -> ffmpeg, driven by one Python entry point, video.py. Use when asked to make a video, explainer or tutorial (or "today's videos" from the plan in plan/), from docs and real source code; can pull licensed images from the web.
---

# Tutorial video pipeline (Windows native)

Rootdir: the repo root (`progressive-learning/`). Adapted from the original Linux
skill (`lsmf/video/`, pycairo + Manim, bash `render.sh`, symlinks). Here: **Manim only**,
a Python build driver instead of bash, and `PYTHONPATH` instead of symlinks, so it
runs on plain Windows (no WSL, no Developer Mode). The same files also run on Linux
(the driver picks `Scripts/` or `bin/` in the venvs).

Reference video: `src/cpp/cpp_raii_demo/` (4 scenes, ~40 s). Copy its structure.

## The plan (what to make next)
- `plan/SCOPE.md`: the long-term map and the video format rules (2 videos a day, weekends
  too, each 10-15 min; keep the tracks balanced: the plan mixes them;
  id = `<track><NN>_<slug>`, track = topic dir: cpp, linux, arch, rust, crypto, dsa, tools, net).
- `plan/PLAN-01-months-1-2.md` (first 90 videos), then `plan/PLAN-02-every-track-to-20.md` (92
  more: every track to 20, C++ to 42), with ids, scope and demo per video.
- "Make today's videos": take the **first day with unchecked boxes** (order, not date),
  build both videos, and tick each box only after its mp4 rendered and passed ffprobe
  (`[x]`). The user ticks "watched" themselves if they want; say playback was not reviewed.
- **Length: 10-15 minutes, at a calm pace (user rules, 2026-11-29 and 2026-12-28).**
  About 14-17 scenes, 100-120 short sentences, 1,300-1,600 words. See "Calm pace" below;
  it wins over covering everything. If a script is too short, stay longer on the main
  example; never add facts to reach the length. Videos before 2026-12-28 are denser
  (~2,100 words) and stay as they are.
- When a plan's last week is done, draft the next `PLAN-NN-...md` from SCOPE.md's roadmap
  and show it to the user before making videos from it.

## Calm pace (user rule, 2026-12-28: "too much info/words in short time, it is not a documentation readout, keep it calm like a YouTube video")
Write like a friendly person explaining one thing to a friend at a whiteboard, not like a
man page read aloud. The viewer cannot re-read a sentence, so say less and let it land.
- **One idea per video, one small idea per scene.** Before writing, name the 3-4 things the
  viewer should remember. Anything that serves none of them is cut, however interesting.
- **Why before what.** Start from a problem or a question the viewer can picture, then show
  the answer. Give the everyday picture first and the technical name after it.
- **Short spoken sentences.** One thought each, about 8-14 words. Contractions and "you" are
  good. No chains of commas, no lists of flags, options or numbers in the narration.
- **Leave detail out.** Edge cases, version differences, exact flags and extra numbers go in
  slides.md, or nowhere. At most one new term per scene, and one number that matters.
- **Do not read the screen aloud.** For code, say what it does and point at the one line
  that matters. For output, say what to notice. Show at most ~8 lines at a time.
- **Breathing room.** After a key point, follow with a short plain sentence, a "so what", or a
  look at the picture. Repeat the main idea in other words before building on it.
- **Quiet pictures too.** One thing moves at a time. Finish an animation before the sentence ends.
- **Read it aloud in your head.** If it sounds like documentation, rewrite it.

Too dense: "epoll_wait returns up to maxevents ready events, level-triggered by default, or
edge-triggered with EPOLLET, in which case you must drain the fd until EAGAIN."
Calm: "So we ask the kernel one question: who has something for me? / And it answers with a
short list. / Everyone else can keep sleeping. / That is all epoll does."

The numbers live in `src/common/pace.py` and `video.py lint` fails with `PACE ...` when a
script breaks them: at most 1,600 words, 145 words a minute with pauses, 14 words per
sentence on average, 22 in any sentence, 120 in any scene; 10-15 minutes. The voice speed
and the pauses after sentences and scenes are set there too. Never raise the limits, and
never squeeze facts into fewer words to pass: cut facts.

## Mandatory rules (read first, they override anything below)
1. **Check the system tools first; ask the user to install what is missing.** Needed:
   `ffmpeg` + `ffprobe`, fonts Noto Sans and DejaVu Sans Mono (in
   `C:\Windows\Fonts`), Python 3.12, the two venvs and the Piper voice (see Setup).
   Do not work around a missing system tool: print one ready-to-paste PowerShell
   command (winget preferred, user scope, no admin), ask the user to run it, wait.
   Python packages go in venvs and need no admin; install those yourself.
2. **Always render the final video in 1080p** (1920x1080, 24 fps, h264 + aac). `-ql`
   (480p15) is only for layout previews, never a deliverable.
3. **Directory layout** (exactly ONE `src/`, ONE `temp/`, ONE `video.py` in the rootdir,
   plus one directory per topic that holds only finished mp4s):
```
progressive-learning/
  video.py                 # the single entry point (re-runs itself in ~/.venvs/manim, calls src/common/build.py)
  .gitignore               # everything generated: *.mp4, temp/, transcript.md, voice model, progress
  .claude/skills/tutorial-video/SKILL.md   # this file
  src/
    common/                # paths.py kit.py tts.py words.py sheet.py transcript.py build.py fetch_image.py (+ voice/, gitignored)
    <topic>/_common/       # optional topic helpers (on PYTHONPATH, has no script.py)
    <topic>/<video>/       # script.py, scenes*.py, TITLE (optional), generated transcript.md,
                           #   assets/ (images used by the video + CREDITS.md)
  temp/<topic>/<video>/    # gitignored: audio/, durations.json, media/<Scene>/, logs/, sheets/, concat.txt
  <topic>/<video>.mp4      # finished 1080p videos only
```
   Sources and transcripts live only in `src/`. A video name is the mp4 name without
   extension and must be unique across topics (it is the video.py target). No make/Makefile: plain Python only.
4. **One entry point, `video.py`** (any `python` works, it re-runs itself in the manim venv).
   `python video.py` (no argument) prints every topic and video with its title;
   `python video.py <video>` renders `<topic>/<video>.mp4`; `python video.py <topic>`,
   `all`, `transcript`, `clean`; plus `python video.py preview <video>` (480p15) and
   `python video.py sheet <video>` (contact sheets of the preview).
   Verify `python video.py` and `python video.py <video>` actually work before reporting done.

## Setup on this PC (done once, 2026-11-29)
- System: ffmpeg 9 (winget Gyan.FFmpeg, has `h264_amf`), fonts already in Windows.
  No make needed (the user chose plain Python over a Makefile).
- Venvs (Python 3.12, `py -3.12 -m venv`):
  - `~/.venvs/video` : `piper-tts` (1.8.0). Narration.
  - `~/.venvs/manim` : `manim` (0.22.1, Cairo renderer, has Pillow/pygments). Rendering + driver.
- Voice: `~/.venvs/video/Scripts/python -m piper.download_voices en_US-lessac-medium --data-dir src/common/voice`
- No LaTeX: never use `Tex`/`MathTex`, only `Text` (via `kit.T`) and `Code` (via `kit.code`).

## What `python video.py <video>` does (`build.py video <name>`)
1. `transcript.py` writes `src/<topic>/<video>/transcript.md`.
2. `tts.py` (video venv) synthesises one wav per sentence, cached by MD5 of the spoken
   text, into `temp/.../audio/`, and writes `durations.json`.
3. Renders every scene class (a class with `SID = "..."` in `scenes*.py`), in
   `script.py` order, one `manim` process per scene in parallel (`JOBS`, default = CPU
   threads). **Each scene gets its own `--media_dir temp/.../media/<Scene>`**: sharing one
   media dir makes parallel processes race on cached text SVGs (`ParseError: no element found`).
   Logs in `temp/.../logs/`; fails on `OVERRUN`, `Traceback`, `...Error:`.
4. Concatenates with ffmpeg (libx264 `-preset slow -crf 20` + aac 160k, `+faststart`).
   Each scene's audio ends ~1.7 s before its video (the final pad has no sound), so the
   concat uses `-af aresample=async=1:first_pts=0` to fill those joins with silence;
   without it every later scene's narration starts too early.
   `ENC=amf python video.py <video>` (PowerShell: `$env:ENC='amf'`) uses the AMD GPU encoder (`h264_amf`, cqp 18/20) instead.
5. Checks the result with `ffprobe` (1920x1080 h264 + aac).

Hardware note: Manim's Cairo renderer draws frames on the CPU; the GPU only helps the
final encode, and x264 is already seconds for short videos. Speed comes from rendering
scenes in parallel. (The OpenGL renderer could use the GPU but is less mature; not used.)

## Files per video (`src/<topic>/<video>/`)
| file | purpose |
|---|---|
| `script.py` | `SCENES = [(scene_id, [sentence, ...]), ...]`: the narration |
| `scenes.py` (or `scenes_a.py`, ...) | one `Sec` subclass per scene id, `SID = "<id>"`, `def body(self)` |
| `TITLE` | optional one-line title shown by `python video.py`; else the first sentence |
| `transcript.md` | generated by the build, gitignored |
| `slides.md` | code slides for the course page (copyable code + real output), see "Code slides" |
| `demo/out.txt` | the full real output of `demo/run.sh` (stdout+stderr); the slides quote it |

## Shared kit (`src/common/kit.py`)
- Palette `FG DIM BLUE GREEN RED YELLOW PURPLE PANEL`, fonts `SANS` (Noto Sans), `MONO` (DejaVu Sans Mono).
- `T(text, size, color, mono, weight)`, `title(s, sub)`, `box(label, w, h, color, sub=...)`,
  `arrow(a, b)`, `cells(values)` (byte cells), `hl(mob, color)` (outline a line/group).
- `code(lines, size=22, head="example (hand-written)")`: syntax-highlighted `Code`
  (window style, one-dark theme). `c.lines[i]` is source line i for `hl()`. Auto-scales
  to 13 units wide. Blank lines are padded with a space (empty lines crash Pango).
- `Sec(Scene)`: `self.L(k, *steps)` adds sentence k's audio, shows the subtitle, plays
  the steps (Animation; list = parallel; number = wait) and pads to audio + `pace.PAD`; every
  scene ends with a `pace.SCENE_PAD` beat.
  Prints `OVERRUN` if the animations are longer than the audio. Call every sentence
  index once, in order (asserted). Unused sentences are also reported as OVERRUN.

## Workflow
1. **Research first, read only.** Read the docs and the real source. Record file:line
   facts. Do not claim anything you did not see. Hand-built examples must be labelled
   (the `head=` of `code()`). Hedge facts recalled from memory.
2. **Write `script.py`.** 14-17 scenes, 5-8 short sentences each, 10-15 min, following
   "Calm pace" above. Plain spoken English. Add pronunciation rules to `src/common/words.py`
   (`WORDS`, regex list applied before TTS; subtitles keep the original text).
3. **TTS**: `python video.py preview <video>` runs it, or alone:
   `~/.venvs/video/Scripts/python src/common/tts.py src/<topic>/<video>`.
4. **Write `scenes.py`**, one element revealed per sentence, in spoken order.
5. **Preview + sheets**: `python video.py preview <video>` then `python video.py sheet <video>`; view
   `temp/<topic>/<video>/sheets/<sid>_N.png` (3x2 grid, one frame near each sentence end).
   Fix overlaps and re-render. 2-3 rounds per scene is normal.
6. **Final**: `python video.py <video>`; grab one full-res still with
   `ffmpeg -ss <t> -i <topic>/<video>.mp4 -frames:v 1 temp/.../still.png` to check sharpness.

## Layout rules (learned the hard way)
- Frame is +-7.1 x +-4. Keep content within y 3.3 .. -2.6; the subtitle bar is below.
- Keep sentences short (<= 2 subtitle lines); three lines touch the content.
- Compute arrows only after both boxes are at their final positions; never route an
  arrow through another box.
- Long monospace lines clip at the right edge: <= ~62 chars at code size 22 (or let
  `code()` scale down, but not below ~16 effective).
- Box sub-captions: keep short or widen the box rather than shrinking below ~13.
- Glyphs missing from Noto Sans render as white boxes (seen: `→`). Use plain words or
  ASCII (`->`, "calls").
- `Text` drops leading spaces; `T()` converts them to non-breaking spaces. For code use `code()`.
- When swapping content within a scene, `FadeOut` the old and `FadeIn` the new in the same step.
- `TransformFromCopy(src, dst)` is the tool for "this byte is copied/widened here";
  `Indicate`, `GrowArrow`, `LaggedStart`, `Create(SurroundingRectangle)` cover most else.

## Content guidance
- Show real code with file path (and line) in the code header; simplify but say "simplified".
- Run one example end to end and reuse it across scenes.
- Each video: title card, concept scenes, code walkthrough, demo/tool scene, recap,
  pointer to the next video.
- Be honest about limits: only stills/sheets were reviewed, not playback; pronunciation
  and pacing are unverified unless the user watched it.

## DSA track (`dsa`): implemented in Rust, animated from its own trace
The algorithm videos must be the most animated ones on the channel: the viewer watches
the real algorithm run, step by step, not a hand-drawn approximation.
- **Sources are Rust.** `src/dsa/<id>/demo/*.rs` implements the structure or algorithm
  from scratch (no crates; std only), compiled in `run.sh` with
  `rustc -O --edition 2021 x.rs -o x && ./x > out/x.txt`. Show the Rust code in scenes
  (`code(..., language="rust")`). Compare with `std` (Vec, VecDeque, HashMap, BinaryHeap,
  `slice::sort`/`sort_unstable`) and verify claims about std against the installed
  version's source or docs (rustc 1.75 on the VPS and WSL); say which version.
- **Traces.** The demo includes `src/dsa/_common/trace.rs`
  (`#[path = "../../_common/trace.rs"] mod trace;`) and calls `Tracer` at every step:
  `cmp(i, j)`, `look(i)`, `swap(i, j)`, `set(i, v)`, `ptr("lo", i)`, `mark(i, "done"|"pivot"|"active")`,
  `note("text")`. Each prints `TRACE {json}`; `NO_TRACE=1` silences it for timing runs.
  Commit the captured `demo/out/*.txt` (small, and it is the source of the animation).
  Use inputs of 6-16 elements for animated runs; time large inputs separately.
- **Animation kit** `src/dsa/_common/algo.py` (on PYTHONPATH for dsa videos):
  - `Array(values, style="bars"|"cells", width=, height=, index=True, tree=False)`: bars
    (height = value) or cells; `tree=True` adds the implicit binary-tree view of the same
    slots (heaps), kept in sync on every op.
  - `load_trace(path)`, `chunks(ops, n)` (split over n sentences by on-screen weight),
    `count(ops, "swap")` (quote real counts in the narration).
  - `arr.replay(ops, seconds)` returns ONE animation lasting exactly `seconds`, so it
    fits `self.L(k, arr.replay(part, dur - 0.3))`. Use the sentence's duration from
    `self._sents[k]["dur"]`. Single ops are available too: `arr.swap(i, j)`, `arr.cmp(i, j)`,
    `arr.set(i, v)`, `arr.mark(i, "done")`, `arr.ptr("lo", i)`, `arr.note("partition")`.
  - Colours carry meaning everywhere: yellow = compare, red = swap, purple = write/pivot,
    green = final position. Say so once per video.
  - Every animation reads state when it starts, so long successions stay consistent.
    Add the Array to the scene (FadeIn) before replaying; keep its slot count fixed
    (show a resize as a new Array plus a copy animation).
  - Extend algo.py for new structures (linked nodes, hash buckets, trees, graphs) in the
    same style: state-reading animations, groups bound to the view (`group=self`) so Manim
    does not redraw parts on top of their labels, and a smoke render before use. Never set
    `.depth` on a mobject (it is Manim's z-extent property and squashes it to nothing).
- **Shape of a DSA video:** the problem and a naive approach; the invariant in one line;
  the Rust code in pieces; the animated trace (at least a third of the video, spread over
  several sentences with `chunks`); the cost (count ops from the trace, then a timing at
  scale vs std, "measured on ..."); where it shows up in real systems (kernel, allocators,
  databases, std); a recap.

## Demos: real output from WSL (Linux content runs on Linux)
- Every video with code has `src/<topic>/<video>/demo/`: the sources plus `run.sh` (and
  `run2.sh`...) that reproduce every command shown. Commit them; delete build outputs.
- Run them in WSL Ubuntu 24.04 (gcc 13.3, strace 6.8, gdb 15.1, valgrind 3.22, pahole):
  `MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 --cd /mnt/c/<path>/demo -- sh run.sh` from the
  Bash tool. For anything with tricky quoting, write a script under the gitignored
  `temp/wsl/` and run `wsl.exe -d Ubuntu-24.04 -- bash /mnt/c/<path>/temp/wsl/x.sh`
  (PowerShell -> wsl quoting breaks `$`, `|`, `'`).
- Copy terminal text into scenes verbatim. If shortened, say `# shortened` in the command
  line or the panel head. Use `kit.term()` (console lexer) for terminal panels.
- Facts worth calling out come from the run itself (e.g. Ubuntu's -O2 turns printf
  into __printf_chk; --as-needed drops libstdc++; raw syscall returns -ENOENT).
- Root access: the user keeps a root shell in tmux session `copilot` inside WSL; send
  commands with `wsl -d Ubuntu-24.04 -- tmux send-keys -t copilot "<cmd> > /tmp/x.log 2>&1" Enter`
  and read `/tmp/x.log` (capture-pane output is lossy). Read-only diagnosis first.
- apt on this network: Canonical's archive/security hosts time out (also from Windows),
  so `/etc/apt/sources.list.d/ubuntu.sources` points at `https://mirrors.edge.kernel.org/ubuntu/`
  (backup: `ubuntu.sources.bak-2026-11-29`). The Espressif repo still warns NO_PUBKEY.

## Code slides (`slides.md`): every video gets one
The course page shows, under each video, a separate set of slides with the demo code,
the commands to run it and its real output, so a viewer can copy and run everything.
They are not the video's slides and not the narration. Example: `src/cpp/cpp02_object_lifetime/slides.md`.
- **Output first**: save the full run as `demo/out.txt` (`sh run.sh > out.txt 2>&1` from
  inside `demo/`, so build outputs can be deleted after; UTF-8, LF, no BOM). Prefer run.sh
  without `set -x` (its `+ cmd` lines interleave with output); echo commands with a
  helper like cpp02's `r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }` instead.
- **Format**: optional leading `<!-- -->` comment, slides separated by a line `---`.
  Each slide: `## Title`, 1-2 short sentences and/or `- ` bullets (inline `code` and
  **bold** only; no tables, images or links), then fenced blocks:
  - ```` ```cpp storage.cpp ```` (or c, rust, python, asm, txt): a source file; the word
    after the language is its path relative to `demo/`, and the block must equal that file
    exactly. Use the language alone (no name) for a snippet that is not a whole file (rare).
  - ```` ```sh ````: the commands to type (no `$ `), exactly as in run.sh.
  - ```` ```output ````: what they printed, whole lines copied verbatim from `demo/out.txt`.
    Dropping lines is fine if the slide says so ("(trimmed: the banner is left out)");
    never edit, reformat or invent output.
- **Shape**: slide 1 "What you need" (toolchain + versions actually used, packages, shared
  helper files); then about one slide per demo step in the order the video teaches (file,
  commands, output, 2-5 bullets on what to notice in this output; split long ones); last
  slide "Cheat sheet" (6-10 bullets) and "Next: **<id>**, <topic>". Usually 8-16 slides.
  Copy-paste-runnable is the goal. Timings/addresses vary: describe trends, and say where
  the numbers came from (e.g. "measured on a small VPS").
- **Check**: `python course/check_slides.py <id>` must print `ok` (file blocks equal
  `demo/` files, every output line is in `demo/out.txt`, every slide has a title).
- The course page renders them with syntax highlighting (`course/web/hl.js`) and copy
  buttons; `python course/server.py` shows them locally. Commit slides.md and out.txt.

## Scene-writing gotchas (from cpp01 / linux01)
- Build every mobject and position it BEFORE the `L()` that first shows it; positioning a
  group after it is on screen makes it appear in the wrong place, then jump.
- Keep a handle on every highlight (`b = hl(...)`) so it can be faded out with its target.
- `arrow(a, b, how="down")` for tree layouts; `auto` picks horizontal for wide gaps.
- Colour a box outline with `box[0].animate.set_stroke(c)`, never `set_color` (fills it).
- Wide two-column layouts: `scale_to_fit_width(13.2)` the group, then `.set_x(0)`.
- When generating scene code from a script, never put real newlines inside string
  literals; write `
`.

## Images from the web (when a picture beats a diagram)
Use a real image only where drawing it in Manim would be worse: photos of hardware
(a CPU die shot, a board, a TPM chip), screenshots of real tools (Wireshark, perf
flame graph you did not generate), historical or official figures. Draw diagrams
(boxes, arrows, memory layouts, protocol flows) in Manim instead; never copy someone
else's diagram.
1. **Find**: WebSearch, preferring Wikimedia Commons (`commons.wikimedia.org`),
   then official project sites whose license allows reuse. Open the file page and
   read the actual license and author there; do not trust the search snippet.
2. **Allowed licenses only**: public domain / CC0, CC BY, CC BY-SA (credit on screen and in
   CREDITS.md). Anything else (no license stated, "all rights reserved", NC/ND for a
   possibly monetised channel, stock photo sites, Google Images results): do not use.
3. **Ask before downloading.** List each proposed image to the user: file name,
   direct URL, source page, license, approximate size. Download only what they approve.
4. **Fetch** with the manim venv (validates it decodes as an image, re-encodes to
   PNG, max 1920 px, appends to `assets/CREDITS.md`):
   `~/.venvs/manim/Scripts/python src/common/fetch_image.py src/<topic>/<video> <url> <name> --license "CC BY-SA 4.0" --author "..." --source "<file page>"`
5. **Show**: `picture("assets/<name>.png", height=4, credit="Author, CC BY-SA 4.0, Wikimedia Commons")`
   from kit.py (paths are relative to the video dir, where manim runs). Keep it inside
   y 3.3..-2.6 with the credit line visible. The credit must be on screen while the
   image is, for every CC BY / BY-SA image.
6. Mention each web image and its license in the report to the user.

## Nightly pipeline: VPS writes, PC renders (automation/)
- **VPS** (anurag@anurag3301.dev, 2 vCPU / 653 MB + 2.5 GB swap, repo at ~/progressive-learning):
  systemd user timer `pl-nightly.timer` runs `automation/nightly.sh` at 04:00 IST. It merges
  main into branch `vps/nightly`, then runs `claude -p` with `automation/nightly_prompt.md`
  and the scoped permissions in `automation/nightly_settings.json` (no push, no sudo, no
  network tools). The VPS writes demos/script/scenes for the next 3 videos (PL_VIDEOS to
  change), strictly in plan day order (day by day, slot A then B; gaps first, never by topic), runs demos on real Linux, runs TTS, and checks layout with
  `python3 video.py lint <id>` (Manim dry run, no frames: OVERRUN, SUBTITLE-ZONE, OFF-FRAME,
  TEXT-OVERLAP after every sentence, plus PACE for the narration), writes `demo/out.txt` and `slides.md` (checked with
  `course/check_slides.py`), then commits one commit per video. It never renders.
  Logs: ~/progressive-learning/temp/nightly/<date>.log; tag `vps-<date>` marks each night.
- **PC**: at login `course/start_server.vbs` also starts `course/render_window.py` (tkinter,
  no console): fetch remote `vps`, merge `vps/nightly` into main (skipped if tracked files
  are dirty). The merged videos' slides.md come with it (they are sources) and go out with
  the push; the window marks each video "slides ✓ / no slides / slides check failed" and
  sync.json notes list any problem (`slides_status()`). If videos need rendering it shows a window listing them and starts
  rendering automatically after a 10 s countdown (Start now / Not now; parallel jobs; low
  priority; PL_RENDER_DELAY=-1 restores ask-first). While rendering: overall + per-video
  progress bars and a Stop button (kills the whole process tree). After: tick the plan,
  commit, push main to origin and vps, upload to the VPS (course/publish.py), where anurag3301.dev/learn serves them
  (learn/ blueprint in the anurag3301.dev repo; key-based progress sync).
  Resume: build.py reuses any 1080p scene render newer than scenes.py, script.py,
  durations.json and kit.py, so stopped/failed videos continue where they left off at the
  next login. Children run with CREATE_NO_WINDOW when PL_HIDDEN=1 (no terminal windows).
  `course/sync_and_render.py` is the same pipeline without a window (CLI).
- In an interactive session, `python video.py lint <id>` is a cheap first check before the
  preview/sheet rounds; it costs no tokens to run.

## Course page (course/)
- `course/server.py` (stdlib only) serves http://127.0.0.1:8377/ and is started hidden at
  Windows login. Everything lives in the repo: `course/start_server.vbs` runs `pyw course/server.py`
  hidden; the only file outside the repo is the shortcut `Progressive Learning.lnk` in the Startup
  folder, made by `course/install_autostart.py` (re-run it if the repo moves). It discovers `<topic>/*.mp4`, `src/<topic>/<id>/TITLE`,
  `transcript.md`, `slides.md` and `plan/PLAN-*.md` on every request, so a newly rendered video needs
  nothing else: keep ids, TITLE and the plan line format (`- [ ] \`id\`: **Title.** desc`).
- Progress (watched + resume position) is the user's, in `course/progress.json` (gitignored).
  Never edit or reset it except when cleaning up after your own testing.

## Git
- Commit sources only; never anything the build can regenerate (user rule, 2026-11-29):
  no `*.mp4`, no `transcript.md`, no `temp/`, no voice model, no `course/progress.json`
  (all in `.gitignore`). Do commit scripts, scenes, TITLE, `demo/` sources and run scripts,
  plan files, the course page, and `assets/` + `CREDITS.md` (downloaded images cannot be
  regenerated by the build).
- Commit author: Claude <noreply@anthropic.com>, unsigned (user rule, 2026-12-14).
- No Co-Authored-By or other AI attribution trailer in commit messages or PRs (user rule,
  2026-11-30); the nightly settings set includeCoAuthoredBy: false.

## Reporting to the user
Give file paths, durations, what each video covers, caveats (hand-built examples,
unverified playback), and corrections to anything said earlier. Keep it short.
