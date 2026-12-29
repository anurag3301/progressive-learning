"""linux07 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3); shortened panels say so. The restaurant (tables,
waiter, board, light, bell) is the picture for connections, thread, ready list, level and edge."""
import math
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def cmd(prefix, nth=0):
    """The nth command of demo/out.txt that starts with prefix, plus its output."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def tables(rows, cols, r=0.3, buff=0.35):
    """The dining room: one circle per connection."""
    return VGroup(*[Circle(radius=r, color=DIM, fill_color=PANEL, fill_opacity=1, stroke_width=3)
                    for _ in range(rows * cols)]).arrange_in_grid(rows, cols, buff=buff)


def lit(t, c=YELLOW):
    return t.animate.set_stroke(c, width=6)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  07", 20, BLUE, weight="BOLD")
        big = T("One thread, many connections", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        room = tables(3, 12, 0.22, 0.3)
        w = box("waiter", 2.2, 0.9, GREEN, size=24)
        th = box("one thread", 2.6, 0.9, GREEN, size=24)
        pic = row(w, room, buff=1.0)
        n = chip("epoll", PURPLE, 28)
        fit(stack(kick, big, bar, pic, n, buff=0.42), top=3.3)
        th.move_to(w)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(w), FadeIn(room)])
        self.L(1, GrowFromEdge(bar, LEFT))
        self.L(2, lit(room[17]))
        self.L(3, Indicate(w, color=GREEN))
        self.L(4)
        self.L(5, [FadeOut(w), FadeIn(th)])
        self.L(6, up(n))


class Stuck(Sec):
    SID = "stuck"

    def body(self):
        t = title("The waiter who gets stuck")
        room = tables(1, 5, 0.62, 1.1)
        w = box("waiter", 1.9, 0.7, GREEN, size=22)
        n = chip("read(): no data yet, so the thread sleeps", RED, 24)
        fit(stack(room, w, n, buff=0.75))
        w.next_to(room[0], DOWN, buff=0.35)
        zz = T("waiting...", 20, DIM).next_to(w, RIGHT, buff=0.3)
        wave = T("hello?", 20, YELLOW).next_to(room[1], UP, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(room))
        self.L(1, up(w))
        self.L(2, FadeIn(zz))
        self.L(3, lit(room[1]), FadeIn(wave))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8, Indicate(wave, color=YELLOW))


class StuckRun(Sec):
    SID = "stuck_run"

    def body(self):
        t = title("Reading in a fixed order")
        axis = Line(LEFT * 5, RIGHT * 5, color=DIM, stroke_width=3)
        p = tm(cmd("./blocking"), 22)
        pic = VGroup(axis)

        def x(ms):
            return axis.point_from_proportion(ms / 1100)
        fast, slow = chip("fast one ready", GREEN, 19), chip("slow one ready", BLUE, 19)
        fast.next_to(x(100), UP, buff=0.6)
        slow.next_to(x(1000), UP, buff=0.6)
        ms1, ms2 = T("0.1 s", 18, DIM).next_to(x(100), DOWN, buff=0.2), T("1 s", 18, DIM).next_to(x(1000), DOWN, buff=0.2)
        gap = Line(x(100), x(1000), color=RED, stroke_width=12)
        gl = T("ready, but nobody picks it up", 21, RED).next_to(gap, UP, buff=0.18)
        pic.add(fast, slow, ms1, ms2, gap, gl)
        fit(stack(pic, p, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, Create(axis))
        self.L(1, [up(fast), FadeIn(ms1)], [up(slow), FadeIn(ms2)])
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1, 3))
        self.L(4, Create(hl(VGroup(*p.lines[1:3]))))
        self.L(5, Create(gap))
        self.L(6, FadeIn(gl))
        self.L(7)
        self.L(8)
        self.L(9)


class WaysOut(Sec):
    SID = "ways_out"

    def body(self):
        t = title("Three ways to look after the room")
        a = box("a waiter per table", 4.0, 1.7, RED, size=23, sub="one thread per connection", subsize=17)
        b = box("run around all day", 4.0, 1.7, RED, size=23, sub="ask everybody, again and again", subsize=17)
        c = box("ask one question", 4.0, 1.7, GREEN, size=23, sub="and sleep until there's an answer", subsize=17)
        q = T("\"Who's ready?\"", 36, YELLOW, weight="BOLD")
        k = chip("the kernel knows", GREEN, 24)
        fit(stack(row(a, b, c, buff=0.4), q, k, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1, up(a))
        self.L(2)
        self.L(3, up(b))
        self.L(4)
        self.L(5, [a.animate.set_opacity(0.35), b.animate.set_opacity(0.35)])
        self.L(6, up(c), FadeIn(q))
        self.L(7)
        self.L(8, up(k))


class Ready(Sec):
    SID = "ready"

    def body(self):
        t = title("What \"ready\" means")
        m = T("a read won't get stuck", 34, GREEN, weight="BOLD")
        a = box("there is data", 4.6, 1.1, BLUE, size=25)
        b = box("the other side hung up", 4.6, 1.1, PURPLE, size=25)
        n = chip("you still call read yourself", YELLOW, 24)
        fit(stack(m, row(a, b, buff=0.8), n, buff=0.75))
        self.add(t)
        self.L(0)
        self.L(1, up(m))
        self.L(2, up(a), up(b))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(m, color=GREEN))


class Poll(Sec):
    SID = "poll"

    def body(self):
        t = title("poll: check every table")
        room = tables(4, 14, 0.2, 0.28)
        ready = room[37]
        a = T("kernel: checks the whole list", 22, BLUE)
        b = T("you: check the whole list again", 22, GREEN)
        n = chip("10,000 connections, 1 ready: 10,000 checks", RED, 23)
        fit(stack(room, stack(a, b, buff=0.2), n, buff=0.5))

        def bar(c):
            return Line(room.get_corner(UP + LEFT) + LEFT * 0.15, room.get_corner(DOWN + LEFT) + LEFT * 0.15,
                        color=c, stroke_width=6)
        s, s2 = bar(BLUE), bar(GREEN)
        far = RIGHT * (room.width + 0.3)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(room))
        self.L(2, [FadeIn(a), FadeIn(s, run_time=0.4)], [s.animate.shift(far), lit(ready)], FadeOut(s, run_time=0.4))
        self.L(3, [FadeIn(b), FadeIn(s2, run_time=0.4)], s2.animate.shift(far), FadeOut(s2, run_time=0.4))
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


def board():
    """The kitchen board: epoll's ready list."""
    r = Rectangle(width=2.6, height=2.5, color=GREEN, fill_color=PANEL, fill_opacity=1, stroke_width=3)
    h = T("ready", 22, GREEN).next_to(r.get_top(), DOWN, buff=0.15)
    return VGroup(r, h)


class Idea(Sec):
    SID = "idea"

    def body(self):
        t = title("epoll: a board in the kitchen")
        room = tables(4, 7, 0.32, 0.32)
        bd = board()
        g = row(room, bd, buff=2.2)
        n = T("quiet tables cost nothing", 26, GREEN)
        fit(stack(g, n, buff=0.5))
        lab = T("the kernel remembers the list", 22, BLUE).next_to(bd, DOWN, buff=0.12)
        n.next_to(room, DOWN, buff=0.4)
        lab.set_y(n.get_y())
        nums = [T(s, 30, YELLOW, weight="BOLD").move_to(bd[0].get_center() + DOWN * d)
                for s, d in (("table 10", 0.0), ("table 19", 0.65))]
        dots = VGroup(*[Circle(radius=0.08, color=RED, fill_color=RED, fill_opacity=1).move_to(c) for c in room])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(room))
        self.L(2, FadeIn(lab))
        self.L(3)
        self.L(4, FadeIn(dots), up(bd))
        self.L(5, lit(room[9]), FadeIn(nums[0]))
        self.L(6)
        self.L(7, Indicate(bd[1], color=GREEN))
        self.L(8, lit(room[18]), FadeIn(nums[1]))
        self.L(9, FadeIn(n))


class Calls(Sec):
    SID = "calls"

    def body(self):
        t = title("Three calls")
        l = ["int ep = epoll_create1(EPOLL_CLOEXEC);",
             "epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);",
             "int n = epoll_wait(ep, evs, 8, -1);"]
        c = code(l, 25, head="demo/epoll_pipes.c  # shortened", language="c")
        s = row(chip("make the board", BLUE, 23), chip("add a button", YELLOW, 23), chip("sleep, get a list", GREEN, 23), buff=0.8)
        fit(stack(c, s, buff=0.9))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], BLUE)), up(s[0]))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[1])), up(s[1]))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[2], GREEN)))
        self.L(6, up(s[2]))
        self.L(7, FadeOut(h))
        self.L(8)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("The event loop")
        l = ["while (open > 0) {",
             "    int n = epoll_wait(ep, evs, 8, -1);   // sleep here",
             "    for (int j = 0; j < n; j++) {",
             "        ssize_t r = read(evs[j].data.fd, buf, sizeof buf);",
             "        if (r > 0) print_message(buf, r);",
             "        else       remove_pipe(evs[j].data.fd);",
             "    }",
             "}"]
        c = code(l, 23, head="demo/epoll_pipes.c  # simplified", language="c")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(c.lines[1], GREEN)))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[2])))
        self.L(5, Transform(h, hl(c.lines[3])))
        self.L(6, Transform(h, hl(c.lines[4], BLUE)))
        self.L(7, Transform(h, hl(c.lines[5], RED)))
        self.L(8, Transform(h, hl(c.lines[1], GREEN)))
        self.L(9, FadeOut(h))


class LoopRun(Sec):
    SID = "loop_run"

    def body(self):
        t = title("One thread, four pipes")
        o = cmd("./epoll_pipes")
        l = [o[0]] + [x for x in o if " IN " in x][:6] + ["..."]
        p = tm(l, 23, SHORT)
        n = chip("one thread, asleep between the messages", GREEN, 24)
        fit(stack(p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2, 5))
        self.L(3)
        self.L(4, show(p, 5, 8))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Scale(Sec):
    SID = "scale"

    def body(self):
        t = title("Many quiet pipes, one with data")
        rows = [l.split() for l in cmd("./scale")[2:]]
        x0, step = -3.9, 2.6

        def h(v):                                       # log scale, 0.1 us at the base
            return 0.85 * (math.log10(v) + 1)
        base = Line([x0 - 1.2, -1.5, 0], [x0 + 3 * step + 1.2, -1.5, 0], color=DIM, stroke_width=2)
        polls, eps, ns, pv, ev = [], [], VGroup(), [], []
        for i, (n, a, b, _) in enumerate(rows):
            x = x0 + i * step
            for v, c, dx, bars, vals in ((a, RED, -0.42, polls, pv), (b, GREEN, 0.42, eps, ev)):
                r = Rectangle(width=0.7, height=h(float(v)), color=c, fill_color=c, fill_opacity=0.6, stroke_width=0)
                r.move_to([x + dx, -1.5 + r.height / 2, 0])
                bars.append(r)
                vals.append(T(f"{float(v):.1f}" if float(v) < 10 else f"{float(v):.0f}", 19, c).next_to(r, UP, buff=0.1))
            ns.add(T(f"{int(n):,} pipes", 19, DIM).move_to([x, -1.8, 0]))
        leg = row(T("poll", 24, RED), T("epoll_wait", 24, GREEN), T("microseconds per call, log scale", 18, DIM), buff=0.6)
        leg.move_to([0, -2.3, 0])

        def bars(i):
            return [GrowFromEdge(polls[i], DOWN), FadeIn(pv[i])]

        def ebars(i):
            return [GrowFromEdge(eps[i], DOWN), FadeIn(ev[i])]
        self.add(t)
        self.L(0, Create(base))
        self.L(1, FadeIn(ns), FadeIn(leg))
        self.L(2, bars(0) + ebars(0))
        self.L(3, bars(1), bars(2))
        self.L(4, bars(3))
        self.L(5)
        self.L(6)
        self.L(7, ebars(1) + ebars(2) + ebars(3))
        self.L(8, LaggedStart(*[Indicate(e, color=GREEN) for e in eps], lag_ratio=0.2, run_time=1.5))
        self.L(9)


def signal(y, w=9.0):
    """Data in the pipe over time: a step up when it arrives."""
    a, b = -3.2, 3.6
    return VGroup(Line([-w / 2, y, 0], [a, y, 0], color=YELLOW, stroke_width=5),
                  Line([a, y, 0], [a, y + 0.7, 0], color=YELLOW, stroke_width=5),
                  Line([a, y + 0.7, 0], [b, y + 0.7, 0], color=YELLOW, stroke_width=5),
                  Line([b, y + 0.7, 0], [b, y, 0], color=YELLOW, stroke_width=5),
                  Line([b, y, 0], [w / 2, y, 0], color=YELLOW, stroke_width=5))


def marks(xs, y, c):
    return VGroup(*[Circle(radius=0.16, color=c, fill_color=c, fill_opacity=0.9).move_to([x, y, 0]) for x in xs])


class Level(Sec):
    SID = "level"

    def body(self):
        t = title("The light")
        s = signal(0.2)
        sl = T("the guest still wants something", 20, YELLOW).move_to([0.2, 0.55, 0])
        m = marks([-2.9, -0.8, 1.3], 1.5, GREEN)
        ml = T("told again and again", 21, GREEN).move_to([-0.8, 2.05, 0])
        n = chip("level-triggered (the default)", GREEN, 26).move_to([0, -1.5, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, LaggedStart(*[Create(x) for x in s], lag_ratio=0.8, run_time=2.0), FadeIn(sl))
        self.L(4, FadeIn(m[0]))
        self.L(5, FadeIn(m[1]))
        self.L(6, FadeIn(m[2]))
        self.L(7, up(n))
        self.L(8, FadeIn(ml))


class Edge(Sec):
    SID = "edge"

    def body(self):
        t = title("The bell")
        s = signal(0.2)
        sl = T("the guest still wants something", 20, YELLOW).move_to([0.2, 0.55, 0])
        m = marks([-3.2], 1.5, BLUE)
        ml = T("told once", 21, BLUE).next_to(m, RIGHT, buff=0.25)
        n = chip("edge-triggered (EPOLLET)", BLUE, 26).move_to([0, -1.5, 0])
        self.add(t)
        self.L(0, FadeIn(s[0]))
        self.L(1, Create(s[1]))
        self.L(2, FadeIn(m, run_time=0.6))
        self.L(3, Create(s[2]), FadeIn(sl))
        self.L(4, up(n))
        self.L(5, FadeIn(ml))
        self.L(6)
        self.L(7)
        self.L(8)


class Hang(Sec):
    SID = "hang"

    def body(self):
        t = title("Ten bytes, four at a time")
        o = cmd("./lt_et")
        i = next(k for k, l in enumerate(o) if "one read per wakeup" in l)
        l = o[:i + 3]
        p = tm(l, 21, SHORT)
        c, s = box("client", 2.4, 0.8, BLUE, size=22), box("server", 2.4, 0.8, GREEN, size=22)
        w = T("each waits for the other", 22, RED)
        r = row(c, w, s, buff=0.7)
        fit(stack(p, r, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3))
        self.L(2, show(p, 3, i))
        self.L(3, show(p, i))
        self.L(4, show(p, i + 1))
        self.L(5, show(p, i + 2))
        self.L(6)
        self.L(7, Create(hl(p.lines[i + 2], RED)))
        self.L(8)
        self.L(9)
        self.L(10, [FadeIn(c), FadeIn(s)])
        self.L(11, FadeIn(w))


class Drain(Sec):
    SID = "drain"

    def body(self):
        t = title("When the bell rings, take everything")
        o = cmd("./lt_et")
        i = next(k for k, l in enumerate(o) if "until EAGAIN" in l)
        p = tm([o[0]] + o[i:], 22, SHORT)
        a = chip("1. switch to non-blocking", BLUE, 24)
        b = chip("2. read until nothing is left", BLUE, 24)
        n = chip("not sure? take the light: level-triggered", GREEN, 24)
        fit(stack(row(a, b, buff=0.6), p, n, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, up(b))
        self.L(2)
        self.L(3, up(a))
        self.L(4, FadeIn(p), show(p, 1))
        self.L(5)
        self.L(6, show(p, 2), Create(hl(p.lines[2], GREEN)))
        self.L(7, show(p, 3))
        self.L(8)
        self.L(9, up(n))


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Do I need epoll?")
        a = box("a handful of connections", 5.6, 1.6, BLUE, size=25, sub="poll is fine, on any Unix", subsize=19)
        b = box("many, mostly quiet", 5.6, 1.6, GREEN, size=25, sub="epoll, on Linux", subsize=19)
        n = chip("often hidden inside an event library", PURPLE, 24)
        fit(stack(row(a, b, buff=0.7), n, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, up(a))
        self.L(2)
        self.L(3, up(b))
        self.L(4, Indicate(b, color=GREEN))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("a plain read can get stuck on one client", RED),
            ("ask the kernel: who's ready?", BLUE),
            ("poll checks every table, epoll looks at the board", GREEN),
            ("the light repeats, the bell rings once: read everything", YELLOW))], buff=0.25)
        n = T("Next: linux 08, Unix sockets", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
