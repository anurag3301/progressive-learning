"""arch10 scenes. Terminal panels and the bar chart are read from demo/out.txt (the real run of
demo/run.sh on a small VPS: 2 vCPU Xeon E5-2680 v4, Ubuntu 24.04, g++ 13.3). The pictures of cores
and caches are drawn from the MESI rules, not from a hardware trace."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Succession, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: 2 vCPU Xeon E5-2680 v4, g++ 13.3)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def cmd(prefix):
    """The first command of demo/out.txt that starts with prefix, plus its output."""
    k = next(i for i, l in enumerate(OUT) if l.startswith("$ " + prefix))
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def part(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def cc(lines, name, size=22):
    return code(lines, size, head=f"demo/{name} (excerpt)")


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


COL = {"M": RED, "E": GREEN, "S": BLUE, "I": DIM}


class Office:
    """Two cores, each with one cached page (a value and a state letter), and main memory."""

    def __init__(self, y=0.9, letters=True):
        self.y = y
        self.x = (-3.8, 3.8)
        self.letters = letters
        self.core = [box(" ", 4.0, 2.4, c).move_to([x, y, 0]) for x, c in zip(self.x, (BLUE, GREEN))]
        self.name = [T(f"core {i + 1}", 24, c).move_to([x, y + 0.85, 0]) for i, (x, c) in enumerate(zip(self.x, (BLUE, GREEN)))]
        self.mem = box("main memory", 5.0, 0.8, YELLOW, size=22).move_to([0, y - 2.3, 0])
        self.all = VGroup(*self.core, *self.name, self.mem)

    def page(self, i, val, state=None):
        r = Rectangle(width=1.7, height=1.0, color=COL.get(state, FG), fill_color="#0d0f13", fill_opacity=1, stroke_width=3)
        r.move_to([self.x[i] - (0.5 if self.letters else 0), self.y - 0.25, 0])
        g = VGroup(r, T(str(val), 34, FG if state != "I" else DIM, weight="BOLD").move_to(r))
        if state:
            g.add(T(state, 44, COL[state], weight="BOLD").move_to([self.x[i] + 1.05, self.y - 0.25, 0]))
        return g

    def fly(self, a, color=YELLOW):
        """Arrow between the cores: a = 0 (1 to 2) or 1 (2 to 1)."""
        l, r = self.core[0].get_right()[0] + 0.15, self.core[1].get_left()[0] - 0.15
        p, q = ([l, self.y, 0], [r, self.y, 0]) if a == 0 else ([r, self.y, 0], [l, self.y, 0])
        return Line(p, q, color=color, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  10", 20, BLUE, weight="BOLD")
        big = T("Why is this so slow?", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = row(box("thread 1", 3.0, 0.95, BLUE), box("its counter", 3.0, 0.95, BLUE), buff=1.4)
        b = row(box("thread 2", 3.0, 0.95, GREEN), box("its counter", 3.0, 0.95, GREEN), buff=1.4)
        n = T("almost 5 times slower than it should be", 28, RED)
        k = chip("cache coherence", YELLOW, 24)
        fit(stack(kick, big, bar, a, b, n, k, buff=0.38), top=3.4)
        a1, b1 = arrow(a[0], a[1], how="right"), arrow(b[0], b[1], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(b), GrowArrow(a1), GrowArrow(b1)])
        self.L(1)
        self.L(2, GrowFromEdge(bar, LEFT))
        self.L(3)
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7, up(k))


class Mystery(Sec):
    SID = "mystery"

    def body(self):
        t = title("Two threads, two variables")
        c = cc(part("stats.cpp", "struct Plain", "received") + ["};"], "stats.cpp", 22)
        w = row(box("thread 1", 4.2, 0.95, BLUE, size=23, sub="only writes sent", subsize=17),
                box("thread 2", 4.2, 0.95, GREEN, size=23, sub="only writes received", subsize=17), buff=1.0)
        l = cmd("./stats")[:2]
        p = tm(l, 22, ENV + "  # shortened")
        fit(stack(c, w, p, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, up(w[0]), Create(h := hl(c.lines[1], BLUE)))
        self.L(3, up(w[1]), Transform(h, hl(c.lines[2], GREEN)))
        self.L(4, FadeOut(h))
        self.L(5)
        self.L(6, FadeIn(p), show(p, 1))
        self.L(7)
        self.L(8, Create(hl(p.lines[1], RED)))


class Copies(Sec):
    SID = "copies"

    def body(self):
        t = title("Everyone works on photocopies")
        o = Office(letters=False)
        p = [o.page(0, "5"), o.page(1, "5")]
        c = [T("copy", 18, DIM).next_to(x, DOWN, buff=0.1) for x in p]
        a = [arrow(o.mem, o.core[i], how="up") for i in (0, 1)]
        for i, k in enumerate(a):
            k.put_start_and_end_on([(-1.8, 1.8)[i], o.mem.get_top()[1] + 0.08, 0], [(-2.8, 2.8)[i], o.core[i].get_bottom()[1] - 0.08, 0])
        q = T("the filing cabinet", 20, DIM).next_to(o.mem, DOWN, buff=0.15)
        self.add(t)
        self.L(0, [FadeIn(x) for x in (*o.core, *o.name)])
        self.L(1, FadeIn(o.mem))
        self.L(2, [GrowArrow(a[0]), FadeIn(p[0])], [GrowArrow(a[1]), FadeIn(p[1])])
        self.L(3, FadeIn(q))
        self.L(4)
        self.L(5, [FadeIn(x) for x in c])
        self.L(6)
        self.L(7)
        self.L(8, Indicate(p[0], color=RED))


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Two copies, two answers")
        o = Office(letters=False)
        p = [o.page(0, "5"), o.page(1, "5")]
        m = T("5", 26, FG).next_to(o.mem, RIGHT, buff=0.25)
        n6 = o.page(0, "6")
        n6[0].set_stroke(RED)
        q = T("6 or 5?", 34, RED, weight="BOLD").move_to([0, o.y, 0])
        k = T("cache coherence", 34, GREEN, weight="BOLD").move_to([0, o.y, 0]).scale(0.75)
        self.add(t, o.all)
        self.L(0, FadeIn(m))
        self.L(1, FadeIn(p[0]), FadeIn(p[1]))
        self.L(2, [FadeOut(p[0]), FadeIn(n6)])
        self.L(3, Indicate(p[1], color=YELLOW))
        self.L(4, FadeIn(q))
        self.L(5)
        self.L(6)
        n62 = o.page(1, "6")
        self.L(7, [FadeOut(p[1]), FadeIn(n62), FadeOut(q)])
        self.L(8, Write(k, run_time=1.0))


class Rule(Sec):
    SID = "rule"

    def body(self):
        t = title("One simple rule")
        a = box("many readers", 5.0, 2.0, BLUE, size=30, sub="everyone keeps a copy", subsize=20)
        o = T("or", 34, DIM)
        b = box("one writer", 5.0, 2.0, RED, size=30, sub="nobody else has a copy", subsize=20)
        r = row(a, o, b, buff=0.7)
        n = chip("Throw your copy away!", YELLOW, 28)
        fit(stack(r, n, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, up(a), [FadeIn(o), up(b)])
        self.L(2)
        self.L(3, Indicate(o, color=RED))
        self.L(4)
        self.L(5, Indicate(a, color=BLUE))
        self.L(6, Indicate(b, color=RED))
        self.L(7, up(n))
        self.L(8)


class Letters(Sec):
    SID = "letters"

    def body(self):
        t = title("A small note on every sheet")
        d = (("M", "modified", "changed here: the only correct copy"), ("E", "exclusive", "nobody else has it"),
             ("S", "shared", "others may have it: read only"), ("I", "invalid", "out of date: don't use it"))
        g = VGroup()
        for k, n, s in d:
            b = Rectangle(width=11.0, height=0.95, color=COL[k], fill_color="#1f232b", fill_opacity=1, stroke_width=3)
            l = T(k, 38, COL[k], weight="BOLD").move_to(b.get_left() + RIGHT * 0.6)
            m = T(n, 26).next_to(b.get_left() + RIGHT * 1.2, RIGHT, buff=0)
            x = T(s, 21, DIM).next_to(b.get_left() + RIGHT * 4.1, RIGHT, buff=0)
            g.add(VGroup(b, l, m, x))
        g.arrange(DOWN, buff=0.22)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1, up(g[2]))
        self.L(2)
        self.L(3)
        self.L(4, up(g[1]))
        self.L(5)
        self.L(6, up(g[0]))
        self.L(7)
        self.L(8)
        self.L(9, up(g[3]))
        self.L(10)
        self.L(11, LaggedStart(*[Indicate(x[1], color=FG, scale_factor=1.4) for x in g], lag_ratio=0.5, run_time=2.5))
        self.L(12)


class Walk(Sec):
    SID = "walk"

    def body(self):
        t = title("Playing it through")
        o = Office()
        e0, s0, s1 = o.page(0, 5, "E"), o.page(0, 5, "S"), o.page(1, 5, "S")
        m0, i1 = o.page(0, 6, "M"), o.page(1, 5, "I")
        z0, z1 = o.page(0, 6, "S"), o.page(1, 6, "S")
        f = o.fly(0)
        self.add(t, o.all)
        self.L(0)
        self.L(1, FadeIn(e0))
        self.L(2, FadeIn(s1), [FadeOut(e0), FadeIn(s0)])
        self.L(3, Indicate(s0, color=RED))
        self.L(4, [FadeOut(s1), FadeIn(i1)], [FadeOut(s0), FadeIn(m0)])
        self.L(5, Indicate(i1, color=YELLOW))
        self.L(6, Create(f), [FadeOut(m0), FadeIn(z0), FadeOut(i1), FadeIn(z1)])
        self.L(7, FadeOut(f))
        self.L(8)


class PingPong(Sec):
    SID = "pingpong"

    def body(self):
        t = title("When both keep writing")
        o = Office()
        P = [[o.page(0, 6, "M"), o.page(0, 6, "I")], [o.page(1, 6, "M"), o.page(1, 6, "I")]]
        f = [o.fly(0), o.fly(1)]
        w = [T("waits", 20, DIM).next_to(o.core[i], DOWN, buff=0.12) for i in (0, 1)]
        self.add(t, o.all, P[0][1], P[1][1])
        self.L(0)
        self.L(1, Indicate(VGroup(*o.name), color=RED))
        self.L(2, [FadeOut(P[0][1]), FadeIn(P[0][0])])
        self.L(3)
        self.L(4, [Create(f[0]), FadeOut(P[0][0]), FadeIn(P[0][1]), FadeOut(P[1][1]), FadeIn(P[1][0])])
        self.L(5, [FadeOut(f[0]), Create(f[1]), FadeOut(P[1][0], run_time=0.8), FadeIn(P[1][1], run_time=0.8),
                   FadeOut(P[0][1], run_time=0.8), FadeIn(P[0][0], run_time=0.8)])
        ball = chip("line", YELLOW, 18)
        x0, x1 = f[1].get_left()[0] + 0.7, f[1].get_right()[0] - 0.7
        ball.move_to([x0, o.y + 0.5, 0])
        self.L(6, FadeIn(ball, run_time=0.4), Succession(*[ball.animate(run_time=0.6).set_x(x) for x in (x1, x0, x1, x0)]))
        self.L(7, FadeIn(w[1]))
        self.L(8)
        self.L(9)


class Trip(Sec):
    SID = "trip"

    def body(self):
        t = title("How long is one trip?")
        l = part("pingpong.cpp", "while (ball.load()", "ball.store", 8)
        c = cc(l, "pingpong.cpp", 23)
        p = tm(cmd("./pingpong"), 23)
        n = T("about 100 ns", 40, YELLOW, weight="BOLD")
        fit(stack(c, p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])), 0.4, Transform(h, hl(c.lines[1], GREEN)))
        self.L(3, FadeOut(h), FadeIn(p), show(p, 1, 4))
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7, Indicate(n, color=RED))


def line_cells(k0="sent", k1="received"):
    """One cache line as eight slots of eight bytes, the first two named."""
    g = VGroup()
    for i in range(8):
        c = (BLUE, GREEN)[i] if i < 2 else DIM
        r = Rectangle(width=1.4, height=0.95, color=c, fill_color="#1f232b", fill_opacity=1, stroke_width=3 if i < 2 else 1.5)
        g.add(VGroup(r, T((k0, k1)[i], 19, c).move_to(r)) if i < 2 else VGroup(r))
    return g.arrange(RIGHT, buff=0.04)


class LineScene(Sec):
    SID = "line"

    def body(self):
        t = title("A cache copies whole lines")
        w = row(box("thread 1", 3.0, 0.8, BLUE, size=23), box("thread 2", 3.0, 0.8, GREEN, size=23), buff=1.6)
        ln = line_cells()
        p = tm(cmd("cat /sys/devices"), 19)
        fit(stack(w, ln, p, buff=0.95))
        w[0].set_x(ln[0].get_x() + 0.2)
        w[1].next_to(w[0], RIGHT, buff=0.7)
        a = [arrow(w[i], ln[i], c, how="down") for i, c in enumerate((BLUE, GREEN))]
        fr = hl(ln, YELLOW, buff=0.12)
        lb = T("one cache line: 64 bytes", 22, YELLOW).next_to(fr, DOWN, buff=0.12)
        q = T("why would anything fly?", 24, YELLOW).next_to(w, RIGHT, buff=0.7)
        self.add(t)
        self.L(0, FadeIn(w))
        self.L(1)
        self.L(2, [FadeIn(ln[0]), GrowArrow(a[0])], [FadeIn(ln[1]), GrowArrow(a[1])])
        self.L(3, FadeIn(q))
        self.L(4, FadeOut(q))
        self.L(5, [FadeIn(x) for x in ln[2:]], Create(fr))
        self.L(6, FadeIn(p), FadeIn(lb))
        self.L(7)
        self.L(8, Indicate(ln[0], color=BLUE))
        self.L(9, LaggedStart(*[Indicate(x, color=YELLOW, scale_factor=1.08) for x in ln], lag_ratio=0.2, run_time=2.2))


class FalseSharing(Sec):
    SID = "false"

    def body(self):
        t = title("False sharing")
        w = row(box("core 1", 3.0, 0.9, BLUE, size=24), box("core 2", 3.0, 0.9, GREEN, size=24), buff=5.0)
        ln = line_cells()
        n = T("nothing is shared, except the sheet", 28, YELLOW)
        g = fit(stack(w, ln, n, buff=1.1))
        fr = hl(ln, RED, buff=0.12)
        a = [arrow(w[i], ln, c, how="down") for i, c in enumerate((BLUE, GREEN))]
        for i, k in enumerate(a):
            x = w[i].get_x()
            k.put_start_and_end_on([x, w.get_bottom()[1] - 0.08, 0], [x, fr.get_top()[1] + 0.08, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ln), Create(fr))
        self.L(2, [ln[0][1].animate.set_opacity(0.15), ln[1][1].animate.set_opacity(0.15)])
        self.L(3, FadeIn(w), [GrowArrow(a[0]), GrowArrow(a[1])])
        self.L(4)
        self.L(5, a[0].animate.set_color(RED), a[1].animate.set_color(RED))
        self.L(6, Indicate(t, color=RED, scale_factor=1.1))
        self.L(7, up(n), [ln[0][1].animate.set_opacity(1), ln[1][1].animate.set_opacity(1)])


class Sweep(Sec):
    SID = "sweep"

    def body(self):
        t = title("Moving the counters apart")
        rows = []
        for l in cmd("./share")[1:]:
            m = re.match(r"\s*(.*?):\s+(\d+) ms", l)
            rows.append((m[1].replace("one thread alone", "one thread"), int(m[2])))
        g, bars = VGroup(), []
        for i, (s, v) in enumerate(rows):
            y = 2.2 - i * 0.52
            c = GREEN if i == 0 else (RED if v > 1000 else BLUE)
            r = Rectangle(width=v / 1913 * 7.0, height=0.36, color=c, fill_color=c, fill_opacity=0.6, stroke_width=0)
            r.move_to([-2.6 + r.width / 2, y, 0])
            n = T(s, 20, FG)
            n.move_to([-2.9 - n.width / 2, y, 0])
            bars.append(VGroup(n, r, T(f"{v} ms", 20, c).next_to(r, RIGHT, buff=0.15)))
            g.add(bars[-1])
        cap = T("50 million additions per thread, best of 5, measured on a small VPS", 17, DIM).move_to([0, -2.2, 0])
        y = (bars[4].get_y() + bars[5].get_y()) / 2
        cut = Line([-6.2, y, 0], [6.2, y, 0], color=YELLOW, stroke_width=3)
        cl = T("one line: 64 bytes", 20, YELLOW).move_to([4.6, y - 0.3, 0])

        def grow(i):
            return [FadeIn(bars[i][0]), GrowFromEdge(bars[i][1], LEFT), FadeIn(bars[i][2])]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(cap))
        self.L(2, grow(0))
        self.L(3, grow(1))
        self.L(4, grow(2), grow(3), grow(4))
        self.L(5, grow(5))
        self.L(6, [Create(cut), FadeIn(cl)])
        self.L(7)
        self.L(8, grow(6), grow(7))


class Readers(Sec):
    SID = "readers"

    def body(self):
        t = title("Only reading? No problem")
        w = row(box("core 1", 3.4, 1.0, BLUE, size=24, sub="reads", subsize=17), box("counter", 3.0, 1.0, YELLOW, size=24),
                box("core 2", 3.4, 1.0, GREEN, size=24, sub="reads", subsize=17), buff=1.4)
        p = tm(cmd("./share read"), 23)
        n = chip("sharing is fine, writing hurts", GREEN, 26)
        fit(stack(w, p, n, buff=0.7))
        a = [arrow(w[1], w[0], BLUE, how="right"), arrow(w[1], w[2], GREEN, how="right")]
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(w), [GrowArrow(x) for x in a])
        self.L(2, FadeIn(p), show(p, 1))
        self.L(3, show(p, 2))
        self.L(4)
        self.L(5, Create(h := hl(VGroup(*p.lines[1:3]), GREEN)))
        self.L(6, FadeOut(h))
        self.L(7, up(n))


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("The fix: one word")
        l = part("stats.cpp", "struct Padded", "received") + ["};"]
        c = cc(l, "stats.cpp", 22)
        a = row(line_cells()[0], T("empty", 19, DIM), buff=2.2)

        def padded(name, col):
            r = Rectangle(width=6.0, height=0.7, color=DIM, fill_color="#0d0f13", fill_opacity=1, stroke_width=2)
            s = Rectangle(width=1.3, height=0.7, color=col, fill_color="#1f232b", fill_opacity=1, stroke_width=3).align_to(r, LEFT)
            return VGroup(r, s, T(name, 18, col).move_to(s), T("empty", 17, DIM).move_to(r.get_center() + RIGHT * 0.6))
        pic = row(padded("sent", BLUE), padded("received", GREEN), buff=0.35)
        p = tm(cmd("./stats"), 22)
        fit(stack(c, pic, p, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := hl(VGroup(*c.lines[1:3]), GREEN)))
        self.L(3)
        self.L(4, FadeOut(h), up(pic[0]), up(pic[1]))
        self.L(5, FadeIn(p))
        self.L(6, show(p, 1))
        self.L(7, show(p, 2), Create(hl(p.lines[2], GREEN)))
        self.L(8)
        self.L(9)


class Calm(Sec):
    SID = "calm"

    def body(self):
        t = title("Two lines, two quiet cores")
        o = Office()
        a = [o.page(0, k, "M") for k in (1, 2, 3)]
        b = [o.page(1, k, "M") for k in (1, 2, 3)]
        la = T("sent", 20, BLUE).next_to(o.core[0], DOWN, buff=0.12)
        lb = T("received", 20, GREEN).next_to(o.core[1], DOWN, buff=0.12)
        q = T("nothing in the air", 24, GREEN).move_to([0, o.y, 0])
        self.add(t, o.all)
        self.L(0)
        self.L(1, [FadeIn(a[0]), FadeIn(la)])
        self.L(2, [FadeIn(b[0]), FadeIn(lb)])
        self.L(3)
        self.L(4, [FadeOut(a[0]), FadeIn(a[1])])
        self.L(5, [FadeOut(b[0]), FadeIn(b[1])])
        self.L(6, FadeIn(q))
        self.L(7, [FadeOut(a[1]), FadeIn(a[2]), FadeOut(b[1]), FadeIn(b[2])])


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("When is it worth it?")
        s = row(box("before", 3.6, 1.1, BLUE, size=24, sub="16 bytes", subsize=20), box("after", 3.6, 1.1, YELLOW, size=24, sub="128 bytes", subsize=20), buff=1.8)
        a = chip("not everywhere", RED, 25)
        b = chip("data that different threads write all the time", GREEN, 25)
        c = chip("even better: count locally, add it up at the end", PURPLE, 25)
        fit(stack(s, a, b, c, buff=0.45))
        ar = arrow(s[0], s[1], how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s[0]), [GrowArrow(ar), FadeIn(s[1])])
        self.L(2, Indicate(s[1], color=YELLOW))
        self.L(3)
        self.L(4, up(a))
        self.L(5, up(b))
        self.L(6)
        self.L(7, up(c))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.8, 0.7, c, size=23) for s, c in (
            ("every core works on copies, one 64-byte line at a time", BLUE),
            ("many readers, or one writer", YELLOW),
            ("two writers on one line: it bounces", RED),
            ("even with different variables: false sharing", PURPLE),
            ("busy data of different threads: different lines", GREEN))], buff=0.2)
        n = T("Next: arch 11, the TLB and huge pages", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6, up(n))
