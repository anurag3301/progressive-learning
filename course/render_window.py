"""Login-time render window (started hidden by course/start_server.vbs via pyw).

1. fetch + merge the VPS's nightly work (network only, no CPU load)
2. if nothing needs rendering: exit silently
3. otherwise show a window listing the new / unfinished videos and ask first;
   rendering never starts on its own
4. while rendering: overall + per-video progress bars, a Stop button that kills the
   whole process tree. Finished scenes are reused next time (build.py resume), so a
   stopped or failed video simply shows up again at the next login.
5. ticks the plan, commits, pushes, and uploads to anurag3301.dev/learn

  pyw course/render_window.py          # what login runs
  python course/render_window.py --no-sync   # skip the fetch/merge (testing)
"""
import os
import subprocess
import sys
import threading
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import ttk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STATE = ROOT / "temp" / "course"
STATE.mkdir(parents=True, exist_ok=True)
if sys.stdout is None or sys.stderr is None:                 # pyw: log to a file
    sys.stdout = sys.stderr = open(STATE / "render_window.log", "a", encoding="utf-8", buffering=1)

sys.path[:0] = [str(HERE), str(ROOT / "src" / "common")]
import build                                                 # noqa: E402  scene lists, resume rule
import sync_and_render as sync                               # noqa: E402  fetch/merge, tick, push, upload

WIN = os.name == "nt"
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LOW = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
BG, PANEL, LINE, FG, DIM = "#0f1115", "#171a21", "#272c37", "#e7e9ee", "#8b93a3"
BLUE, GREEN, YELLOW, RED = "#5aa9ff", "#6bd68a", "#ffd166", "#ff6b6b"


# ------------------------------------------------------------------ model
class Video:
    def __init__(self, vid):
        self.id = vid
        self.dir = build.videos()[vid]
        self.topic = self.dir.parent.name
        t = self.dir / "TITLE"
        self.title = t.read_text(encoding="utf-8").strip() if t.exists() else vid
        self.scenes = build.scene_classes(self.dir)
        self.bdir = ROOT / "temp" / self.topic / vid
        words = sum(len(s.split()) for _, sents in build.load_script(self.dir) for s in sents)
        self.minutes = words / 135                            # words per minute, pauses included (see pace.py)
        self.state = "pending"

    def scene_mp4s(self):
        return [build.scene_mp4(self.bdir, f, cls, "1080p24") for _, f, cls in self.scenes]

    def done_scenes(self):
        """Scenes whose 1080p render is current (what the build will reuse)."""
        inputs = [self.dir / "script.py", self.bdir / "durations.json", build.COMMON / "kit.py", build.COMMON / "pace.py"]
        return sum(1 for (_, f, _), mp4 in zip(self.scenes, self.scene_mp4s()) if build.fresh(mp4, [f, *inputs]))


# ------------------------------------------------------------------ window
class App:
    def __init__(self, root, videos, merged):
        self.root, self.videos, self.merged = root, videos, merged
        self.proc = None
        self.stop = threading.Event()
        self.finished = threading.Event()  # set by the worker when everything (incl. upload) is over
        self.started = None
        self.phase = ""
        root.title("Progressive Learning · render new videos")
        root.configure(bg=BG)
        root.geometry("720x" + str(min(260 + 64 * len(videos), 760)))
        root.minsize(620, 360)
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        st = ttk.Style(root)
        st.theme_use("clam")
        st.configure("TProgressbar", troughcolor=LINE, background=GREEN, bordercolor=LINE, lightcolor=GREEN, darkcolor=GREEN, thickness=10)
        st.configure("Cur.Horizontal.TProgressbar", troughcolor=LINE, background=BLUE, bordercolor=LINE, lightcolor=BLUE, darkcolor=BLUE, thickness=6)

        f = ("Segoe UI", 10)
        tk.Label(root, text="New videos to render", bg=BG, fg=FG, font=("Segoe UI Semibold", 17)).pack(anchor="w", padx=22, pady=(18, 0))
        sub = f"{len(videos)} video(s) need rendering"
        if merged:
            sub += f" · {len(merged)} new commit(s) merged from the VPS"
        self.sub = tk.Label(root, text=sub + ". Rendering uses a lot of CPU (low priority keeps the PC usable).",
                            bg=BG, fg=DIM, font=f, wraplength=670, justify="left")
        self.sub.pack(anchor="w", padx=22, pady=(2, 12))

        box = tk.Frame(root, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        box.pack(fill="both", expand=True, padx=22)
        self.rows = {}
        for v in videos:
            r = tk.Frame(box, bg=PANEL)
            r.pack(fill="x", padx=14, pady=7)
            tk.Label(r, text=v.title, bg=PANEL, fg=FG, font=("Segoe UI Semibold", 10), anchor="w").pack(fill="x")
            done = v.done_scenes()
            resume = f" · {done}/{len(v.scenes)} scenes already rendered (resumes)" if done else ""
            sl = sync.status.get("slides", {}).get(v.id)
            slides = {"ok": " · slides ✓", "missing": " · no slides"}.get(sl, " · slides check failed" if sl else "")
            meta = tk.Label(r, text=f"{v.id} · ~{v.minutes:.0f} min · {len(v.scenes)} scenes{slides}{resume}",
                            bg=PANEL, fg=DIM if sl in (None, "ok") else YELLOW, font=("Segoe UI", 9), anchor="w")
            meta.pack(fill="x")
            stl = tk.Label(r, text="waiting", bg=PANEL, fg=DIM, font=("Segoe UI", 9), anchor="e")
            stl.place(relx=1.0, rely=0.0, anchor="ne")
            self.rows[v.id] = stl

        self.prog = tk.Frame(root, bg=BG)
        self.overall_lbl = tk.Label(self.prog, text="", bg=BG, fg=FG, font=f, anchor="w")
        self.overall_lbl.pack(fill="x")
        self.overall = ttk.Progressbar(self.prog, mode="determinate")
        self.overall.pack(fill="x", pady=(3, 8))
        self.cur_lbl = tk.Label(self.prog, text="", bg=BG, fg=DIM, font=("Segoe UI", 9), anchor="w")
        self.cur_lbl.pack(fill="x")
        self.cur = ttk.Progressbar(self.prog, mode="determinate", style="Cur.Horizontal.TProgressbar")
        self.cur.pack(fill="x", pady=(3, 0))

        bar = tk.Frame(root, bg=BG)
        bar.pack(fill="x", side="bottom", padx=22, pady=16)
        cpus = os.cpu_count() or 4
        tk.Label(bar, text="Parallel jobs", bg=BG, fg=DIM, font=f).pack(side="left")
        self.jobs = tk.IntVar(value=max(2, cpus // 2))
        self.jobs_box = tk.Spinbox(bar, from_=1, to=cpus, width=3, textvariable=self.jobs, font=f,
                                   bg=PANEL, fg=FG, buttonbackground=PANEL, relief="flat", insertbackground=FG)
        self.jobs_box.pack(side="left", padx=(6, 14))
        self.low = tk.BooleanVar(value=True)
        self.low_box = tk.Checkbutton(bar, text="Low priority (PC stays usable)", variable=self.low, bg=BG, fg=DIM,
                                      selectcolor=PANEL, activebackground=BG, activeforeground=FG, font=f)
        self.low_box.pack(side="left")
        self.btns = tk.Frame(bar, bg=BG)
        self.btns.pack(side="right")
        self.set_buttons([("Not now", self.on_close, False), ("Start now", self.start, True)])
        sync.save(state="waiting", pending=[v.id for v in videos], current=None)
        # autostart: render begins on its own after a short countdown (Not now cancels,
        # Stop interrupts later); PL_RENDER_DELAY=0 starts at once, -1 waits for a click
        self.countdown = int(os.environ.get("PL_RENDER_DELAY", "10"))
        self.base_sub = self.sub.cget("text")
        if self.countdown >= 0:
            self.count_tick()

    def count_tick(self):
        if self.started:                                       # Start now was clicked
            return
        if self.countdown <= 0:
            self.start()
            return
        self.sub.configure(text=f"{self.base_sub}\nStarting automatically in {self.countdown} s: "
                                "click Not now to skip, or Stop any time once it runs.", fg=FG)
        self.countdown -= 1
        self.root.after(1000, self.count_tick)

    def button(self, parent, text, cmd, primary):
        return tk.Button(parent, text=text, command=cmd, font=("Segoe UI Semibold", 10), relief="flat", padx=16, pady=6,
                         bg=GREEN if primary else PANEL, fg="#0b1a10" if primary else FG, cursor="hand2",
                         activebackground="#8be0a2" if primary else LINE, activeforeground="#0b1a10" if primary else FG)

    def set_buttons(self, specs):
        for w in self.btns.winfo_children():
            w.destroy()
        for text, cmd, primary in specs:
            self.button(self.btns, text, cmd, primary).pack(side="left", padx=(8, 0))

    # ---------------------------------------------------------- actions
    def start(self):
        if self.started:
            return
        self.sub.configure(text=self.base_sub, fg=DIM)
        self.jobs_box.configure(state="disabled")
        self.low_box.configure(state="disabled")
        self.prog.pack(fill="x", padx=22, pady=(12, 0), before=self.btns.master)
        self.set_buttons([("Stop", self.on_stop, False)])
        self.started = time.time()
        threading.Thread(target=self.worker, daemon=True).start()
        self.tick()

    def on_stop(self):
        if self.finished.is_set():
            return                         # nothing left to stop
        self.stop.set()                    # no further videos start; push/upload of done ones still run
        if self.proc and self.proc.poll() is None:
            self.phase = "stopping…"
            if WIN:   # kill video.py, the venv python it re-execs, every manim and ffmpeg child
                subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"],
                               capture_output=True, creationflags=NOWIN)
            else:
                self.proc.kill()

    def on_close(self):
        if self.proc and self.proc.poll() is None:
            self.on_stop()
            self.root.after(800, self.root.destroy)
        else:
            if sync.status.get("state") == "waiting":
                sync.save(state="postponed")
            self.root.destroy()

    # ---------------------------------------------------------- render thread
    def worker(self):
        sync.save(state="rendering")
        env = {**os.environ, "JOBS": str(self.jobs.get()), "PL_HIDDEN": "1", "PYTHONIOENCODING": "utf-8"}
        flags = NOWIN | (LOW if self.low.get() else 0)
        py = Path(sys.executable).with_name("python.exe")     # console exe, but CREATE_NO_WINDOW
        py = str(py) if py.exists() else sys.executable
        for v in self.videos:
            if self.stop.is_set():
                break
            v.state, v.t0 = "rendering", time.time()
            sync.save(current=v.id)
            log = STATE / f"render_{v.id}.log"
            with open(log, "w", encoding="utf-8") as lf:
                self.proc = subprocess.Popen([py, str(ROOT / "video.py"), v.id], cwd=ROOT, env=env,
                                             stdout=lf, stderr=subprocess.STDOUT, creationflags=flags)
                rc = self.proc.wait()
            if self.stop.is_set():
                v.state = "stopped"
                break
            if rc == 0:
                v.state = "done"
                sync.status["rendered"].append(v.id)
                sync.tick(v.id)
            else:
                v.state = "failed"
                sync.status["failed"].append(v.id)
        sync.save(current=None)
        self.proc = None
        if sync.status["rendered"]:
            # upload first (no signing needed): the videos go live right away; the plan-tick
            # commit is signed, so it waits for the user's "Commit & push" click
            self.phase = "uploading to anurag3301.dev/learn…"
            sync.upload()
        stopped = any(v.state == "stopped" for v in self.videos) or (
            self.stop.is_set() and any(v.state == "pending" for v in self.videos))
        self.phase = "stopped" if stopped else "done"
        sync.save(state=self.phase, finished=int(time.time()))
        self.finished.set()

    # ---------------------------------------------------------- UI refresh (main thread)
    def tick(self):
        total = sum(len(v.scenes) for v in self.videos)
        done_all, cur = 0, None
        for v in self.videos:
            if v.state == "done":
                done_all += len(v.scenes)
            elif v.state in ("rendering", "stopped", "failed", "pending"):
                done_all += v.done_scenes() if v.state != "pending" else 0
            if v.state == "rendering":
                cur = v
            colour = {"done": GREEN, "failed": RED, "rendering": BLUE, "stopped": YELLOW}.get(v.state, DIM)
            label = {"pending": "waiting", "rendering": "rendering…", "done": "✓ done", "failed": "failed (see log)",
                     "stopped": "stopped (resumes next time)"}[v.state]
            self.rows[v.id].configure(text=label, fg=colour)
        el = int(time.time() - self.started)
        self.overall["maximum"], self.overall["value"] = total, done_all
        self.overall_lbl.configure(text=f"Overall: {done_all} of {total} scenes · {el // 60}:{el % 60:02d} elapsed")
        if cur:
            d = cur.done_scenes()
            self.cur["maximum"], self.cur["value"] = len(cur.scenes), d
            what = "joining scenes and encoding…" if d >= len(cur.scenes) else f"{d} of {len(cur.scenes)} scenes"
            self.cur_lbl.configure(text=f"{cur.id}: {what}")
        else:
            self.cur_lbl.configure(text=self.phase)
        if self.finished.is_set():
            ok = sum(v.state == "done" for v in self.videos)
            left = sum(v.state != "done" for v in self.videos)
            msg = f"Finished: {ok} rendered" + (f", {left} left for next time" if left else "") + "."
            if ok:
                msg += " Uploaded to the course site. Commit the plan ticks (signed) and push?"
            self.sub.configure(text=msg, fg=FG)
            if ok:
                self.set_buttons([("Skip", self.root.destroy, False), ("Commit & push", self.commit, True)])
            else:
                self.set_buttons([("Close", self.root.destroy, True)])
            if "--exit-when-done" in sys.argv:                 # test mode
                self.root.after(1500, self.root.destroy)
            return
        self.root.after(1000, self.tick)

    # ---------------------------------------------------------- commit (on click)
    def commit(self):
        """Signed commit of the plan ticks, then push. git runs gpg, and Gpg4win's agent
        shows its own passphrase window; this window just waits for the result."""
        self.set_buttons([])
        self.cur_lbl.configure(text="Committing: enter your GPG passphrase in the dialog if it asks…", fg=YELLOW)

        def run():
            ok, msg = sync.commit_plan(sync.status["rendered"])
            if ok:
                pok, pmsg = sync.push_all()
                self.root.after(0, lambda: self.committed(pok, f"{msg} · pushed ({pmsg})" if pok else f"{msg} · push failed: {pmsg}"))
            else:
                self.root.after(0, lambda: self.committed(False, f"commit failed: {msg}"))
        threading.Thread(target=run, daemon=True).start()

    def committed(self, ok, msg):
        self.cur_lbl.configure(text=msg, fg=GREEN if ok else RED)
        sync.save(state="done" if ok else "commit-failed")
        if ok:
            self.set_buttons([("Open course page", lambda: webbrowser.open("https://anurag3301.dev/learn/"), False),
                              ("Close", self.root.destroy, True)])
        else:
            self.set_buttons([("Close", self.root.destroy, False), ("Retry commit", self.commit, True)])


def main():
    if not sync.lock():
        return
    try:
        if "--no-sync" not in sys.argv:
            sync.save(state="syncing")
            sync.sync()
        todo = sync.pending_videos()
        sync.slides_status(todo)
        sync.save(state="idle" if not todo else "waiting", pending=todo)
        if not todo:
            return                                            # nothing to do: no window at all
        root = tk.Tk()
        app = App(root, [Video(v) for v in todo], sync.status.get("merged", []))
        if "--jobs" in sys.argv:                              # test mode: fixed parallelism
            app.jobs.set(int(sys.argv[sys.argv.index("--jobs") + 1]))
        if "--start" in sys.argv:                             # test mode: no click needed
            root.after(500, app.start)
        if "--stop-after" in sys.argv:                        # test mode: press Stop after N s
            root.after(int(float(sys.argv[sys.argv.index("--stop-after") + 1]) * 1000), app.on_stop)
        root.mainloop()
    finally:
        sync.LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
