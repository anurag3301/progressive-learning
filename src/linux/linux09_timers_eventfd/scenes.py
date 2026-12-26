"""linux09 scenes. Every terminal panel is copied from demo/out.txt (the real run of demo/run.sh
on a small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3, strace 6.8). Code panels are excerpts of
the demo files. The timelines are drawn from the times printed in the same output."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, Dot, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3)"
TOP, BOT = 2.55, -2.5
OUT = [l.expandtabs(4) for l in Path("demo/out.txt").read_text(encoding="utf-8").splitlines()]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(c):
    """The output of '$ c' in demo/out.txt (first occurrence)."""
    k = next(i for i, l in enumerate(OUT) if l == "$ " + c)
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res and res[-1] == "":
        res.pop()
    return res


def cmd(c):
    return ["$ " + c] + run(c)


def full(prefix):
    return next(l[2:] for l in OUT if l.startswith("$ " + prefix))


def file(name):
    return Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def part(name, first, last):
    """Lines of a demo file from `first` to `last`, dedented."""
    ls = file(name)
    a = at(ls, first)
    ls = ls[a:at(ls, last, a) + 1]
    ind = min(len(l) - len(l.lstrip()) for l in ls if l.strip())
    return [l[ind:] for l in ls]


def c_(lines, name, size=18):
    return code(lines, size, head=f"demo/{name} (excerpt)", language="c")


def tm(lines, size=18, head=ENV):
    return term(lines, size, head=head)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def pick(panel, lines, *subs):
    """The panel lines that contain the given substrings."""
    return VGroup(*[panel.lines[at(lines, s)] for s in subs])


def stack(*ms, buff=0.25, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  09", 20, BLUE, weight="BOLD")
        big = T("timerfd, eventfd, signalfd", 58, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        ev = VGroup(box("time passes", 3.6, 0.75, BLUE, size=21), box("a thread is done", 3.6, 0.75, PURPLE, size=21),
                    box("SIGTERM", 3.6, 0.75, RED, size=21)).arrange(RIGHT, buff=0.4)
        fd = VGroup(box("timerfd", 3.6, 0.75, BLUE, size=23), box("eventfd", 3.6, 0.75, PURPLE, size=23),
                    box("signalfd", 3.6, 0.75, RED, size=23)).arrange(RIGHT, buff=0.4)
        a = chip("one epoll loop driven by all three", GREEN, 21)
        b = chip("a loop that eats a CPU, a child that ignores SIGTERM", YELLOW, 21)
        env = T("small VPS  ·  C, gcc 13.3  ·  kernel 6.8  ·  all output is real", 20, GREEN)
        fit(stack(kick, big, bar, ev, fd, a, b, env, buff=0.3), top=3.4)
        ar = VGroup(*[arrow(ev[i], fd[i], how="down") for i in range(3)])
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT))
        self.L(1, LaggedStart(*[up(e) for e in ev], lag_ratio=0.8, run_time=3.0))
        self.L(2, [FadeIn(ar), up(fd)])
        self.L(3, up(a))
        self.L(4, up(b))
        self.L(5, up(env))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("One place to wait")
        ep = box("epoll_wait()", 5.0, 0.8, GREEN, size=25, sub="the only place we sleep")
        rows = VGroup(box("timer: compute the timeout by hand", 10.5, 0.7, BLUE, size=21, sub="messy with more than one"),
                      box("thread: condition variable", 10.5, 0.7, PURPLE, size=21, sub="cannot wait for it and for epoll at once"),
                      box("signal: handler", 10.5, 0.7, RED, size=21, sub="runs at a random point, few functions are safe"))
        rows.arrange(DOWN, buff=0.2)
        a = chip("everything is an fd: one place to sleep, one place to handle events", GREEN, 21)
        b = chip("readable = something happened;  read() = what", YELLOW, 21)
        fit(stack(ep, rows, a, b, buff=0.27))
        self.add(t)
        self.L(0, up(ep))
        for k in range(3):
            self.L(k + 1, up(rows[k]))
        self.L(4, up(a), Indicate(ep, color=GREEN))
        self.L(5, up(b))


# ---------------------------------------------------------------- timerfd
class TimerApi(Sec):
    SID = "timer_api"

    def body(self):
        t = title("timerfd: a timer you can read()")
        l = part("timer.c", "int tfd = timerfd_create", "timerfd_settime(")
        l2 = part("timer.c", "uint64_t n;  ", "read(tfd, &n, sizeof n);")
        a, b = c_(l, "timer.c", 20), c_(l2, "timer.c", 20)
        n = chip("it_interval = 0: one shot.   it_value = 0: disarmed, not \"now\"", RED, 21)
        fit(stack(a, n, b, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(a), Create(h := hl(a.lines[0])))
        self.L(1, Transform(h, hl(VGroup(*a.lines[1:3]))))
        self.L(2, Transform(h, hl(VGroup(*a.lines[1:3]), GREEN)))
        self.L(3, up(n))
        self.L(4, FadeOut(h), FadeIn(b))


class TimerRun(Sec):
    SID = "timer_run"

    def body(self):
        t = title("Missed expirations are counted")
        l = cmd("./timer")
        a = tm(l, 19)
        # expirations at 50 + 100 k ms; reads at the printed times
        X = lambda ms: -5.6 + ms * 11.2 / 650
        axis = Line([X(0), 0, 0], [X(650), 0, 0], color=DIM, stroke_width=3)
        exp = VGroup(*[VGroup(Line([X(m), -0.12, 0], [X(m), 0.12, 0], color=BLUE, stroke_width=5),
                              T(str(m), 15, BLUE, mono=True).move_to([X(m), -0.34, 0])) for m in range(50, 600, 100)])
        busy = Rectangle(width=X(600) - X(250), height=0.26, color=RED, fill_color=RED, fill_opacity=0.35,
                         stroke_width=1).move_to([(X(600) + X(250)) / 2, 0, 0])
        times = [int(m.group(1)) for m in (re.match(r"\s*(\d+) ms  read", x) for x in l) if m]
        rd = VGroup(*[VGroup(Dot([X(m), 0.33, 0], color=GREEN, radius=0.08),
                             T(s, 16, GREEN).move_to([X(m), 0.62, 0])) for m, s in zip(times, "1113")])
        leg = T("blue: the timer expires    green: read() returns, with this number    red: busy", 17, DIM)
        leg.move_to([0, -0.75, 0])
        tl = VGroup(axis, busy, exp, rd, leg)
        fit(stack(a, tl, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(a), [FadeIn(axis), FadeIn(exp), FadeIn(leg)], LaggedStart(*[FadeIn(r) for r in rd[:3]], lag_ratio=0.5, run_time=1.5))
        self.L(1, [FadeIn(busy), Create(h := hl(pick(a, l, "busy"), RED))])
        self.L(2, [FadeIn(rd[3]), Transform(h, hl(pick(a, l, "3 expiration"), GREEN))], Indicate(exp[3:6], color=YELLOW))
        self.L(3, 0.3)
        self.L(4, Transform(h, hl(pick(a, l, "disarmed"))))
        self.L(5, Transform(h, hl(pick(a, l, "4-byte"), RED)))


class Drift(Sec):
    SID = "drift"

    def body(self):
        t = title("Sleeping in a loop drifts", "20 periods of 50 ms, 5 ms of work in each")

        def lane(name, starts, col, y):
            g = VGroup(T(name, 18, col).move_to([-5.9, y, 0]))
            for s in starts:
                g.add(Rectangle(width=0.35, height=0.36, color=col, fill_color=col, fill_opacity=0.6, stroke_width=1)
                      .move_to([-4.4 + s * 0.0338 + 0.17, y, 0]))
            return g

        grid = VGroup(*[Line([-4.4 + k * 1.69, 0.45, 0], [-4.4 + k * 1.69, -0.95, 0], color=DIM, stroke_width=1.5) for k in range(1, 7)])
        # drawn from the program's rules: period 55 ms (sleep + work) vs 50 ms
        s1 = lane("nanosleep", [50 + 55 * k for k in range(5)], RED, 0.15)
        s2 = lane("timerfd", [50 + 50 * k for k in range(5)], GREEN, -0.55)
        cap = T("grid: every 50 ms;  blocks: the work (schematic, first five periods)", 16, DIM).move_to([0, -1.2, 0])
        pic = VGroup(grid, s1, s2, cap)
        l = cmd("./drift")
        a = tm(l, 20)
        n = chip("the kernel counts from when the timer was armed, not from your call", YELLOW, 21)
        fit(stack(a, pic, n, buff=0.35), top=2.2)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a))
        self.L(2, Create(h := hl(a.lines[2], RED)), [FadeIn(grid), FadeIn(cap)], LaggedStart(*[FadeIn(m) for m in s1], lag_ratio=0.4, run_time=2.5))
        self.L(3, Transform(h, hl(a.lines[3], GREEN)), LaggedStart(*[FadeIn(m) for m in s2], lag_ratio=0.4, run_time=2.5))
        self.L(4, up(n))


class Clocks(Sec):
    SID = "clocks"

    def body(self):
        t = title("Which clock?")
        r = VGroup(box("CLOCK_MONOTONIC", 11.0, 0.8, GREEN, size=22, sub="only forward, cannot be set: timeouts and periods"),
                   box("CLOCK_BOOTTIME", 11.0, 0.8, BLUE, size=22, sub="the same, and also counts time in suspend"),
                   box("CLOCK_REALTIME", 11.0, 0.8, RED, size=22, sub="time of day, can jump: only for calendar alarms"),
                   box("TFD_TIMER_ABSTIME", 11.0, 0.8, YELLOW, size=22, sub="it_value is a point in time, not a delay"),
                   box("TFD_TIMER_CANCEL_ON_SET", 11.0, 0.8, PURPLE, size=22, sub="the clock jumped: read() fails with ECANCELED"))
        fit(r.arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, up(r[k]))


# ---------------------------------------------------------------- eventfd
class EventApi(Sec):
    SID = "event_api"

    def body(self):
        t = title("eventfd: a counter behind an fd")
        cnt = box("0", 2.2, 1.1, PURPLE, size=40)
        w = box("write(v)", 2.6, 0.8, BLUE, size=22, sub="counter += v")
        rd = box("read()", 2.6, 0.8, GREEN, size=22, sub="returns it, sets 0")
        row = VGroup(w, cnt, rd).arrange(RIGHT, buff=1.2)
        lab = T("64-bit counter in the kernel", 18, DIM)
        top = stack(row, lab, buff=0.15)
        l = cmd("./event")[:7]
        a = tm(l, 19, head=ENV + "  # shortened")
        n = chip("wakeups merge: many writes, one wakeup", YELLOW, 21)
        fit(stack(top, a, n, buff=0.35))
        a1, a2 = arrow(w, cnt, how="right"), arrow(cnt, rd, how="right")

        def num(s):
            return T(s, 40).move_to(cnt[0])
        self.add(t)
        self.L(0, FadeIn(cnt), FadeIn(lab))
        self.L(1, [up(w), GrowArrow(a1)], [up(rd), GrowArrow(a2)])
        self.L(2, Indicate(cnt, color=GREEN))
        self.L(3, FadeIn(a, run_time=0.5), Transform(cnt[1], num("1"), run_time=0.5), Transform(cnt[1], num("2"), run_time=0.5),
               Transform(cnt[1], num("7"), run_time=0.5), [Transform(cnt[1], num("0"), run_time=0.6), Create(h := hl(a.lines[5], GREEN), run_time=0.6)],
               Transform(h, hl(a.lines[6], RED), run_time=0.6))
        self.L(4, up(n))


class EventSem(Sec):
    SID = "event_sem"

    def body(self):
        t = title("EFD_SEMAPHORE, and the limit")
        l = run("./event")
        l = l[at(l, "semaphore mode"):]
        a = tm(l, 20, head="./event, second half of the output")
        n1 = chip("one unit = one job for one worker", GREEN, 21)
        n2 = chip("limit: 2^64 - 2.  Beyond it, write blocks or fails with EAGAIN", RED, 21)
        fit(stack(a, n1, n2, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(a), Create(h := hl(a.lines[0])))
        self.L(1, Transform(h, hl(VGroup(*a.lines[1:6]), GREEN)))
        self.L(2, up(n1))
        self.L(3, Transform(h, hl(VGroup(*a.lines[6:9]), RED)), up(n2))
        self.L(4, Indicate(a.lines[7], color=RED))


class EventVsPipe(Sec):
    SID = "event_vs_pipe"

    def body(self):
        t = title("eventfd or a pipe?", "measured on a small VPS; varies between runs")
        p = VGroup(box("pipe", 5.2, 0.8, DIM, size=22, sub="2 fds, a buffer that can fill up"),
                   box("eventfd", 5.2, 0.8, GREEN, size=22, sub="1 fd, 1 counter")).arrange(RIGHT, buff=0.5)
        ks = [i for i, l in enumerate(OUT) if l == "$ ./bench"]
        l = OUT[ks[0]:ks[0] + 3] + [""] + OUT[ks[1]:ks[1] + 3]
        a = tm(l, 19)
        n = chip("the thread switch dominates: the gain is modest here", YELLOW, 21)
        n2 = chip("use it because it is simpler", GREEN, 21)
        fit(stack(p, a, n, n2, buff=0.3), top=2.2)
        self.add(t)
        self.L(0, up(p[0]))
        self.L(1, Indicate(p[0], color=RED))
        self.L(2, FadeIn(a), Create(h := hl(VGroup(*a.lines[1:3]))))
        self.L(3, Transform(h, hl(VGroup(a.lines[1], a.lines[6]), PURPLE)))
        self.L(4, FadeOut(h), up(n))
        self.L(5, up(p[1]), up(n2))


# ---------------------------------------------------------------- signalfd
class SignalApi(Sec):
    SID = "signal_api"

    def body(self):
        t = title("signalfd: signals as data")
        l = part("sig.c", "sigset_t m;", "int sfd = signalfd")
        l2 = part("sig.c", "struct signalfd_siginfo si[8]", "ssize_t n = read")
        a, b = c_(l, "sig.c", 19), c_(l2, "sig.c", 19)
        n = chip("struct signalfd_siginfo: 128 bytes, ssi_signo, ssi_pid, ssi_uid, ...", BLUE, 20)
        fit(stack(a, b, n, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(pick(a, l, "sigprocmask"), RED)))
        self.L(2, Transform(h, hl(pick(a, l, "signalfd("), GREEN)), FadeIn(b))
        self.L(3, up(n))
        self.L(4, Transform(h, hl(b.lines[0])))


class SignalRun(Sec):
    SID = "signal_run"

    def body(self):
        t = title("Seven signals, five in the read")
        l = cmd("./sig")
        l2 = cmd(full("./sig noblock"))
        a, b = tm(l, 19), tm(l2, 19)
        n1 = chip("a standard signal means: it happened at least once", YELLOW, 20)
        n2 = chip("never via signalfd: SIGKILL, SIGSTOP, your own SIGSEGV", RED, 20)
        fit(stack(VGroup(a, b).arrange(RIGHT, buff=0.3, aligned_edge=UP), n1, n2, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(a), Create(h := hl(a.lines[1])))
        self.L(1, Transform(h, hl(a.lines[2])))
        self.L(2, Transform(h, hl(a.lines[3], RED)))
        self.L(3, Transform(h, hl(VGroup(*a.lines[5:8]), GREEN)))
        self.L(4, up(n1))
        self.L(5, FadeIn(b), Transform(h, hl(VGroup(*b.lines[2:4]), RED)))
        self.L(6, up(n2))


# ---------------------------------------------------------------- the loop
class LoopPlan(Sec):
    SID = "loop_plan"

    def body(self):
        t = title("One loop, three sources")
        src = VGroup(box("timerfd", 5.2, 1.0, BLUE, size=24, sub="tick every 100 ms"),
                     box("eventfd", 5.2, 1.0, PURPLE, size=24, sub="worker: results are in the queue"),
                     box("signalfd", 5.2, 1.0, RED, size=24, sub="SIGHUP: reload.  SIGINT, SIGTERM: stop")).arrange(DOWN, buff=0.4)
        ep = box("epoll", 2.6, 1.6, GREEN, size=30, sub="EPOLLIN")
        lp = box("loop", 2.4, 1.6, YELLOW, size=28, sub="one thread")
        g = VGroup(src, ep, lp).arrange(RIGHT, buff=1.2)
        fit(g, top=2.2)
        ar = VGroup(*[arrow(s, ep, how="right") for s in src])
        ar2 = arrow(ep, lp, how="right")
        self.add(t)
        self.L(0, FadeIn(ep), [FadeIn(lp), GrowArrow(ar2)])
        for k in range(3):
            self.L(k + 1, up(src[k]), GrowArrow(ar[k]))
        self.L(4, Indicate(ep, color=GREEN))


class LoopSetup(Sec):
    SID = "loop_setup"

    def body(self):
        t = title("Setup: block first, then create")
        l = part("loop.c", "sigaddset(&m, SIGHUP)", "pthread_create")
        c = c_(l, "loop.c", 18)
        n = chip("SIGTERM in an unblocked thread: the default action ends the process", RED, 20)
        fit(stack(c, n, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(pick(c, l, "pthread_sigmask"), RED)))
        self.L(1, up(n))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "int sfd"):at(l, "watch(ep, efd)") + 1]), BLUE)))
        self.L(3, Transform(h, hl(pick(c, l, "tick_every"), GREEN)))


class LoopPost(Sec):
    SID = "loop_post"

    def body(self):
        t = title("First the data, then the wakeup")
        l = part("loop.c", "static void post(", "write(efd") + ["}"]
        c = c_(l, "loop.c", 19)
        l2 = part("loop.c", "} else if (fd == efd", "pthread_mutex_unlock")
        d = c_(l2, "loop.c", 17)
        n = chip("result in between: the counter is 1 again, one more wakeup, nothing lost", GREEN, 20)
        fit(c)
        fit(stack(d, n, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[1:4]), BLUE)), Transform(h, hl(VGroup(*c.lines[4:6]), PURPLE)))
        self.L(2, Indicate(VGroup(*c.lines[4:6]), color=RED))
        self.L(3, [FadeOut(h), FadeOut(c)], FadeIn(d), Create(g := hl(d.lines[0], PURPLE)), Transform(g, hl(VGroup(*d.lines[1:6]), BLUE)))
        self.L(4, up(n))


class LoopBody(Sec):
    SID = "loop_body"

    def body(self):
        t = title("The loop")
        l = part("loop.c", "int running = 1", "running = 0;")
        c = c_(l, "loop.c", 17)
        fit(c, top=2.6)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(pick(c, l, "epoll_wait("), GREEN)))
        self.L(1, Transform(h, hl(VGroup(*c.lines[at(l, "fd == tfd"):at(l, "fd == tfd") + 2]), BLUE)))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "fd == efd"):at(l, "mutex_unlock") + 1]), PURPLE)))
        self.L(3, Transform(h, hl(VGroup(*c.lines[at(l, "fd == sfd"):]), RED)))
        self.L(4, FadeOut(h))


LOOP = full("./loop & sleep")


class LoopRun(Sec):
    SID = "loop_run"

    def body(self):
        t = title("The run")
        l = cmd(LOOP)
        a = tm(l, 18)
        X = lambda ms: -5.4 + ms * 11.2 / 1400
        rows = {"timer": (0.5, BLUE), "event": (0.0, PURPLE), "signal": (-0.5, RED)}
        lanes, dots = VGroup(), []
        for name, (y, col) in rows.items():
            lanes.add(Line([X(0), y, 0], [X(1400), y, 0], color=DIM, stroke_width=2),
                      T(name, 17, col).move_to([X(0) - 0.75, y, 0]))
        for x in l[1:]:
            m = re.match(r"\s*(\d+) ms  (\w+)", x)
            if m:
                y, col = rows[m.group(2)]
                dots.append((int(m.group(1)), m.group(2), Dot([X(int(m.group(1))), y, 0], color=col, radius=0.1)))
        tl = VGroup(lanes, *[d for _, _, d in dots])
        fit(stack(a, tl, buff=0.3))
        D = lambda lo, hi: [FadeIn(d, scale=2) for ms, _, d in dots if lo <= ms < hi]
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(lanes))
        self.L(1, [*D(0, 150), Create(h := hl(VGroup(*a.lines[1:3])))])
        self.L(2, [*D(150, 520), Transform(h, hl(pick(a, l, "counter 3"), PURPLE))])
        self.L(3, D(520, 600) + [Transform(h, hl(pick(a, l, "552 ms"), RED))],
               [*D(600, 1320), Transform(h, hl(VGroup(*a.lines[at(l, "803 ms"):at(l, "1302 ms") + 1]), BLUE))])
        self.L(4, [*D(1320, 1400), Transform(h, hl(pick(a, l, "1354 ms"), RED))])
        self.L(5, Transform(h, hl(a.lines[-1], GREEN)))


class StraceScene(Sec):
    SID = "strace"

    def body(self):
        t = title("Underneath: strace")
        g = full("grep -oE")
        l = ["$ grep ... st.txt | head -14"] + run(g)
        short = [re.sub(r"\{it_interval=.*\}\}", "{it_interval=..., it_value=...}", x) for x in l]
        a = term(short, 16, head=ENV + "  # shortened: command and timer struct")
        fit(a)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(VGroup(*a.lines[1:4]), BLUE)))
        self.L(2, Transform(h, hl(VGroup(*a.lines[4:8]), GREEN)))
        self.L(3, Transform(h, hl(VGroup(*a.lines[8:15]), YELLOW)))
        self.L(4, Transform(h, hl(VGroup(*a.lines[8:10]), DIM)))


# ---------------------------------------------------------------- mistakes
class Spin(Sec):
    SID = "spin"

    def body(self):
        t = title("Mistake 1: the fd nobody reads")
        l = part("spin.c", "while (now_ms() < end)", "read(tfd")
        c = c_(l, "spin.c", 18)
        o = cmd("./spin")
        a = tm(o, 20)
        n1 = chip("level-triggered: readable until you read it", BLUE, 20)
        n2 = chip("event loop at 100% CPU: look for an fd nobody drains", YELLOW, 20)
        fit(stack(n1, VGroup(c, a).arrange(RIGHT, buff=0.3), n2, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(n1))
        self.L(2, FadeIn(c))
        self.L(3, FadeIn(a), Create(h := hl(a.lines[1], GREEN)), Transform(h, hl(a.lines[2], RED)))
        self.L(4, Transform(h, hl(a.lines[3])))
        self.L(5, FadeOut(h), up(n2))


class Inherit(Sec):
    SID = "inherit"

    def body(self):
        t = title("Mistake 2: the mask survives fork and exec")
        l = part("inherit.c", "if (pid == 0) {", "execlp(")
        c = c_(l, "inherit.c", 18)
        o = cmd("./inherit")
        a = tm(o, 19)
        n1 = chip("a service that refuses to stop: check its signal mask", YELLOW, 20)
        n2 = chip("after fork: the child creates its own signalfd", BLUE, 20)
        fit(stack(c, a, n1, buff=0.25))
        n2.move_to(n1)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[-1], RED)))
        self.L(2, FadeIn(a), Transform(h, hl(a.lines[1], RED)))
        self.L(3, Transform(h, hl(VGroup(*c.lines[1:5]), GREEN)), Transform(h, hl(a.lines[2], GREEN)))
        self.L(4, up(n1))
        self.L(5, [FadeOut(h), FadeOut(n1)], up(n2))


class Look(Sec):
    SID = "look"

    def body(self):
        t = title("The three fds in /proc")
        l = cmd("./look")
        a = tm(l, 18)
        n = VGroup(box("fires once", 3.8, 0.9, BLUE, size=20, sub="ticks = 1, not re-armed"),
                   box("read()", 3.8, 0.9, GREEN, size=20, sub="adds the missed periods"),
                   box("re-armed", 3.8, 0.9, BLUE, size=20, sub="for the next period")).arrange(DOWN, buff=0.45)
        src = T("fs/timerfd.c, kernel 6.8", 16, DIM)
        right = stack(n, src, buff=0.2)
        fit(VGroup(a, right).arrange(RIGHT, buff=0.7))
        ar = VGroup(arrow(n[0], n[1], how="down"), arrow(n[1], n[2], how="down"))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(pick(a, l, "[timerfd]"))))
        self.L(2, Transform(h, hl(pick(a, l, "eventfd-count"), PURPLE)), Transform(h, hl(pick(a, l, "sigmask"), RED)))
        self.L(3, Transform(h, hl(pick(a, l, "ticks"), BLUE)))
        self.L(4, [up(n[0]), FadeIn(src)], [up(n[1]), GrowArrow(ar[0])], [up(n[2]), GrowArrow(ar[1])])
        self.L(5, FadeOut(h))


class Practice(Sec):
    SID = "practice"

    def body(self):
        t = title("In practice")
        r = VGroup(box("many timeouts", 11.5, 0.9, BLUE, size=22, sub="keep them in a heap, arm one timer for the earliest"),
                   box("eventfd", 11.5, 0.9, PURPLE, size=22, sub="wake a loop from another thread; the kernel can write to it too"),
                   box("signalfd", 11.5, 0.9, RED, size=22, sub="for programs with one main loop, not for libraries"),
                   box("Linux only", 11.5, 0.9, DIM, size=22, sub="BSD and macOS: kqueue has filters for timers and signals"))
        fit(r.arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, 0.3)
        for k in range(4):
            self.L(k + 1, up(r[k]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("time, wakeups and signals as fds", 11.0, 0.75, GREEN, size=22),
                   box("timerfd", 11.0, 0.75, BLUE, size=22, sub="read = number of expirations; no drift"),
                   box("eventfd", 11.0, 0.75, PURPLE, size=22, sub="a counter: data first, then write"),
                   box("signalfd", 11.0, 0.75, RED, size=22, sub="block before threads; reset the mask before exec"),
                   box("always read the fd", 11.0, 0.75, YELLOW, size=22, sub="or the loop spins"))
        nx = chip("Next in Linux  ·  linux10: inotify and file locking", BLUE, 21)
        fit(stack(*g, nx, buff=0.2))
        self.add(t)
        for k in range(5):
            self.L(k, up(g[k]))
        self.L(5, up(nx))
        self.L(6, 0.3)
