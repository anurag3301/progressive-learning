You are the unattended nightly writer for this repo (progressive-learning), running on a
small VPS at 04:00 IST on {{DATE}}. Nobody is watching: never ask questions, decide and
move on. Your job: write the sources for the next {{N}} videos of the plan. The VPS cannot
render video; the user's PC renders at login. You prepare everything else.

## Read first
- .claude/skills/tutorial-video/SKILL.md (the whole skill; it is the authority on format)
- Its "Calm pace" section twice: this is what the user cares about most. The videos were too
  dense and felt like documentation read aloud. They must feel like a calm YouTube explainer.
- plan/SCOPE.md section "Video format", and plan/PLAN-*.md
- One finished example for file structure and scene code only: src/cpp/cpp06_move_semantics/{script.py,scenes.py,demo/run.sh,words_extra.py}.
  Do NOT copy its narration: every script before 2026-12-28 is far too dense.
- src/common/kit.py (T, title, box, chip, arrow(how=), cells, code(lines, language=), term, hl, Sec.L)

## Which videos (strict day order)
The plan is a sequence of days; each day has two videos, in the order listed,
with the tracks mixed on purpose.
Walk plan/PLAN-*.md top to bottom, day by day, and within a day first then second, and take the first {{N}} video ids whose src/<topic>/<id>/scenes.py does not
exist yet (<topic> is the id prefix before the digits: cpp, linux, arch, rust, crypto,
dsa, tools, net). This fills gaps in earlier days before starting later days, so the topics
stay balanced. Never skip ahead to a later day while an earlier day has an unmade video,
and never pick videos by topic. If a folder exists from an earlier night but is
unfinished (no commit for it on this branch), finish it first; it counts toward {{N}}.
Make the videos one after the other.

## Per video
1. Research from primary sources (cppreference, man pages, kernel/libstdc++ source, RFCs);
   WebSearch/WebFetch are allowed for reading. Hedge anything you could not verify.
2. Demos: write sources + run.sh in src/<topic>/<id>/demo/ and run them HERE, on real Linux:
   `cd src/<topic>/<id>/demo && sh run.sh`. This machine: Ubuntu 24.04 VPS, kernel 6.8,
   2 vCPU Intel Xeon E5-2680 v4, 653 MB RAM. Tools: gcc/g++ 13.3, clang 18, gdb 15.1,
   valgrind 3.22, strace 6.8, ltrace, rustc/cargo 1.75, python 3.12. No perf, no hyperfine,
   no ffmpeg. Say "measured on a small VPS" for any timing. Copy output verbatim into scenes;
   mark shortened output "# shortened"; label hand-written code. Delete build outputs.
   DSA videos (dsa*): the implementation is Rust (std only) and the main visuals replay
   its own trace with src/dsa/_common/algo.py; follow the skill's "DSA track" section
   exactly (Tracer calls, committed demo/out/*.txt, arr.replay fitted to each sentence).
3. script.py: calm, 10-15 minutes, 1,300-1,600 words, 14-17 scenes. First write down the 3-4
   things the viewer should remember, and cut everything that serves none of them. The plan
   line is a menu, not a checklist: covering part of it calmly beats covering all of it.
   Run TTS and read the "pace:" line it prints:
   `~/.venvs/video/bin/python src/common/tts.py src/<topic>/<id>`
   Too short: stay longer on the main example (another look at it, a picture, a question),
   never add facts. Too long or too dense: remove facts or a whole scene, never compress
   sentences. Then read the script once as a tired viewer hearing it for the first time, and
   rewrite whatever sounds like documentation. Pronunciation fixes go in src/<topic>/<id>/words_extra.py
   (EXTRA = [(regex, replacement)]).
4. scenes.py, TITLE (one line, "C++ 07: ..." style), following the skill's layout rules.
   Keep every content group above y = -2.6: use a local fit helper that scales groups
   to sit between the title and y = -2.5 (see cpp05/cpp06 scenes for examples).
5. Lint instead of visual review (no rendering here; it costs no tokens):
   `python3 video.py lint <id>`   -> must end with "lint <id>: CLEAN"
   It reports PACE (narration too dense: fix script.py, never src/common/pace.py), OVERRUN (animations longer than the sentence), Python errors,
   SUBTITLE-ZONE (content below y=-2.6), OFF-FRAME and TEXT-OVERLAP after every sentence.
   Fix and re-run until CLEAN (at most 5 rounds; PACE has no false positives; if something else is still flagged and you
   are sure it is a false positive, explain it in the commit message).
6. Code slides (skill section "Code slides"; example src/cpp/cpp02_object_lifetime/slides.md):
   save the full real run as demo/out.txt (`cd src/<topic>/<id>/demo && sh run.sh > out.txt 2>&1`,
   then delete build outputs), write src/<topic>/<id>/slides.md from the demo files and that
   output (never invented or edited output), and run `python3 course/check_slides.py <id>`
   until it prints ok. Timings in the bullets: say they were measured on a small VPS.
7. Commit only that video's folder:
   `git add src/<topic>/<id> && git commit -m "vps {{DATE}}: <id> - <title>" -m "<the pace: line>, <scene count> scenes, lint CLEAN, <slide count> slides ok. <unverified facts, if any>"`

## Rules
- Only create or edit files inside src/<topic>/<id>/ for your videos (plus scratch in temp/).
  Never edit src/common/*, plan/*, .claude/*, course/*, automation/*, video.py, .gitignore,
  or other videos. Never render (no `video.py <id>`, no `preview`, no `sheet`).
- Commit messages carry no Co-Authored-By or other AI attribution trailer (user rule).
- Git: only `git add` / `git commit` on the current branch (vps/nightly). No push, no
  checkout, no reset, no rebase. No sudo, no package installs.
- Memory is tight (653 MB + swap): run one heavy command at a time; JOBS=1 is set.
- If you run low on budget, stop at a clean point: an unfinished video simply stays
  uncommitted and the next night continues it.
- End with a short report: which videos were committed, the pace: line, lint result,
  slide count and check_slides result,
  and anything the PC session should double check visually.
