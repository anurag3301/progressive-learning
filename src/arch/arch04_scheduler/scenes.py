"""arch04 scenes. Terminal text is copied from demo/out.txt (small VPS: Ubuntu 24.04, kernel 6.8,
2 vCPU). The swing and the clock bars are simplified hand models, not traces."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
TOP, BOT = 2.5, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def lines(panel, a, b):
    return VGroup(*panel.lines[a:b])


def kid(name, color, r=0.36):
    c = Circle(radius=r, color=color, fill_color=PANEL, fill_opacity=1, stroke_width=4)
    return VGroup(c, T(name, 24, color, weight="BOLD").move_to(c))


def swing(x=0.0, y=0.0, label="processor"):
    """A swing frame; .seat is where the riding kid goes."""
    legs = VGroup(Line([-1.3, -1.3, 0], [-1.0, 1.2, 0], color=DIM, stroke_width=6),
                  Line([1.3, -1.3, 0], [1.0, 1.2, 0], color=DIM, stroke_width=6),
                  Line([-1.15, 1.2, 0], [1.15, 1.2, 0], color=DIM, stroke_width=8))
    ropes = VGroup(Line([-0.45, 1.2, 0], [-0.45, -0.75, 0], color=GREEN, stroke_width=3),
                   Line([0.45, 1.2, 0], [0.45, -0.75, 0], color=GREEN, stroke_width=3),
                   Line([-0.6, -0.75, 0], [0.6, -0.75, 0], color=GREEN, stroke_width=8))
    g = VGroup(legs, ropes, T(label, 20, GREEN).move_to([0, -1.6, 0])).shift([x, y, 0])
    g.seat = [x, y - 0.34, 0]
    return g


X0 = -3.6                       # left end of every clock bar


def clock(y, w, color):
    r = Rectangle(width=max(w, 0.04), height=0.6, color=color, fill_color=color, fill_opacity=0.55)
    return r.move_to([X0 + r.width / 2, y, 0])


def track(y):
    return Line([X0, y - 0.42, 0], [5.6, y - 0.42, 0], color=DIM, stroke_width=2)


# ---------------------------------------------------------------- scenes
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE & OS  ·  04", 20, BLUE, weight="BOLD")
        big = T("Whose turn is it?", 56, weight="BOLD")
        sub = T("How Linux schedules threads", 28, DIM)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        dots = VGroup(*[Circle(radius=0.12, color=c, fill_color=c, fill_opacity=0.7, stroke_width=1)
                        for _ in range(14) for c in (BLUE, PURPLE, YELLOW)]).arrange_in_grid(3, 14, buff=0.22)
        cpus = row(box("processor 1", 3.0, 0.9, GREEN, size=22), box("processor 2", 3.0, 0.9, GREEN, size=22), buff=0.8)
        sch = chip("the scheduler", RED, 26)
        fit(stack(kick, big, sub, bar, dots, sch, cpus, buff=0.36), top=3.4)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(dots))
        self.L(2)
        self.L(3, up(cpus))
        self.L(4)
        self.L(5)
        self.L(6, LaggedStart(*[Indicate(d, color=GREEN) for d in dots[::5]], lag_ratio=0.2, run_time=2.0))
        self.L(7, up(sch), FadeIn(sub))


class Swing(Sec):
    SID = "swing"

    def body(self):
        t = title("One swing, three kids")
        s = swing(0, 0.6)
        ks = VGroup(kid("A", BLUE), kid("B", YELLOW), kid("C", PURPLE)).arrange(RIGHT, buff=0.25).move_to([-4.6, -0.2, 0])
        spots = [k.get_center() for k in ks]
        par = box("the scheduler", 3.0, 0.9, RED, size=24).move_to([4.4, 0.3, 0])
        kl = T("threads", 22, BLUE).next_to(ks, DOWN, buff=0.3)
        note = chip("turns go to threads, not to programs", GREEN, 24).move_to([0, -2.1, 0])
        s[2].set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, LaggedStart(*[FadeIn(k) for k in ks], lag_ratio=0.3, run_time=1.2))
        self.L(2, ks[2].animate.move_to(s.seat), [ks[2].animate.move_to(spots[2]), ks[1].animate.move_to(s.seat)])
        self.L(3, [ks[1].animate.move_to(spots[1]), ks[0].animate.move_to(s.seat)])
        self.L(4, s[2].animate.set_opacity(1), FadeIn(kl))
        self.L(5, FadeIn(par[0]))
        self.L(6, FadeIn(par[1]))
        self.L(7)
        self.L(8, up(note))


class States(Sec):
    SID = "states"

    def body(self):
        t = title("Running, waiting, sleeping")
        s = swing(-4.6, 0.6)
        s[2].set_opacity(0)
        a = kid("A", BLUE).move_to(s.seat)
        q = VGroup(kid("B", YELLOW), kid("C", YELLOW)).arrange(RIGHT, buff=0.25).move_to([-1.0, 0.25, 0])
        sl = VGroup(*[kid(x, DIM) for x in "DEFGHIJK"]).arrange_in_grid(2, 4, buff=0.25).move_to([4.0, 0.35, 0])
        la = T("running", 26, GREEN, weight="BOLD").move_to([-4.6, -1.15, 0])
        lb = T("runnable", 26, YELLOW, weight="BOLD").move_to([-1.0, -1.15, 0])
        lc = T("sleeping", 26, DIM, weight="BOLD").move_to([4.0, -1.15, 0])
        why = T("a key press  ·  the disk  ·  a timer", 22, DIM).move_to([4.0, -1.75, 0])
        self.add(t, s)
        self.L(0, FadeIn(q))
        self.L(1, FadeIn(a), FadeIn(la))
        self.L(2, FadeIn(lb))
        self.L(3, LaggedStart(*[FadeIn(k) for k in sl], lag_ratio=0.15, run_time=1.6))
        self.L(4, FadeIn(lc))
        self.L(5, FadeIn(why))
        self.L(6)
        self.L(7, Indicate(sl, color=FG, scale_factor=1.05))
        self.L(8, Indicate(q, color=YELLOW))


class Clock(Sec):
    SID = "clock"

    def body(self):
        t = title("Everybody gets a clock")
        ys, ws = (1.6, 0.4, -0.8), (5.2, 2.6, 6.8)
        cols = (BLUE, YELLOW, PURPLE)
        ks = VGroup(*[kid(n, c).move_to([X0 - 1.0, y, 0]) for n, c, y in zip("ABC", cols, ys)])
        bs = [clock(y, w * 0.8, c) for y, w, c in zip(ys, ws, cols)]
        zero = [clock(y, 0, c) for y, c in zip(ys, cols)]
        tr = VGroup(*[track(y) for y in ys])
        nx = chip("lowest clock: you're next", GREEN, 22).move_to([2.4, ys[1], 0])
        vr = chip("in the kernel: virtual runtime", PURPLE, 24).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(ks))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(tr), FadeIn(VGroup(*zero)))
        self.L(5, *[Transform(z, b, run_time=0.8) for z, b in zip(zero, bs)])
        self.L(6)
        self.L(7, Create(hl(ks[1], GREEN)))
        self.L(8, up(nx))
        self.L(9, up(vr))


class Turns(Sec):
    SID = "turns"

    def body(self):
        t = title("Two threads, equal clocks")
        ya, yb, st = 1.3, 0.0, 1.9
        ka, kb = kid("A", BLUE).move_to([X0 - 1.0, ya, 0]), kid("B", YELLOW).move_to([X0 - 1.0, yb, 0])
        a, b = clock(ya, 0, BLUE), clock(yb, 0, YELLOW)
        note = chip("whoever is behind goes next", GREEN, 24).move_to([0, -1.3, 0])
        ms = chip("one turn: about 2 ms  (measured)", PURPLE, 24).move_to([0, -2.1, 0])
        h = hl(ka, GREEN)
        self.add(t)
        self.L(0, FadeIn(ka), FadeIn(kb))
        self.L(1, FadeIn(VGroup(track(ya), track(yb), a, b)))
        self.L(2, Create(h, run_time=0.6), Transform(a, clock(ya, st, BLUE)))
        self.L(3, Transform(h, hl(kb, GREEN), run_time=0.6), Transform(b, clock(yb, st, YELLOW)))
        self.L(4, Transform(h, hl(ka, GREEN), run_time=0.6), Transform(a, clock(ya, 2 * st, BLUE)),
               Transform(h, hl(kb, GREEN), run_time=0.6), Transform(b, clock(yb, 2 * st, YELLOW)))
        self.L(5)
        self.L(6, up(note))
        self.L(7, up(ms))
        self.L(8)


class Nice(Sec):
    SID = "nice"

    def body(self):
        t = title("When you don't want equal")
        m = box("the movie", 4.0, 1.3, GREEN, size=28, sub="should win", subsize=20)
        f = box("the huge folder", 4.0, 1.3, BLUE, size=28, sub="can take its time", subsize=20)
        r = row(m, f, buff=1.4)
        n = T("nice", 48, YELLOW, weight="BOLD")
        ax = Line(LEFT * 4.5, RIGHT * 4.5, color=DIM, stroke_width=4)
        lo, hi = T("low: I want more", 24, RED), T("high: you go first", 24, GREEN)
        fit(stack(r, n, ax, row(lo, hi, buff=4.0), buff=0.45))
        d = Circle(radius=0.16, color=YELLOW, fill_color=YELLOW, fill_opacity=1).move_to(ax)
        self.add(t)
        self.L(0)
        self.L(1, up(f), up(m))
        self.L(2, m[0].animate.set_stroke(YELLOW))
        self.L(3, FadeIn(n))
        self.L(4, FadeIn(ax), FadeIn(d))
        self.L(5, d.animate.move_to(ax.point_from_proportion(0.9)))
        self.L(6, FadeIn(hi))
        self.L(7, d.animate.move_to(ax.point_from_proportion(0.1)), FadeIn(lo))


class Weights(Sec):
    SID = "weights"

    def body(self):
        t = title("A clock that ticks faster")
        ya, yb, st = 1.3, 0.0, 2.2
        ka, kb = kid("A", BLUE).move_to([X0 - 1.0, ya, 0]), kid("B", YELLOW).move_to([X0 - 1.0, yb, 0])
        la, lb = T("normal", 18, BLUE).next_to(ka, LEFT, buff=0.2), T("nice", 18, YELLOW).next_to(kb, LEFT, buff=0.2)
        a, b = clock(ya, 0, BLUE), clock(yb, 0, YELLOW)
        sm = T("simplified: B's clock runs three times as fast", 20, DIM).move_to([0, -1.1, 0])
        res = chip("three turns for A, one turn for B", GREEN, 26).move_to([0, -2.0, 0])
        h = hl(ka, GREEN)
        self.add(t, track(ya), track(yb), a, b)
        self.L(0, FadeIn(ka), FadeIn(kb))
        self.L(1, Indicate(b, color=YELLOW))
        self.L(2)
        self.L(3, FadeIn(la), FadeIn(lb))
        self.L(4, Transform(a, clock(ya, st, BLUE)), Transform(b, clock(yb, 3 * st, YELLOW)), FadeIn(sm))
        self.L(5, Create(h, run_time=0.5), Transform(a, clock(ya, 2 * st, BLUE)), Transform(a, clock(ya, 3 * st, BLUE)))
        self.L(6, Transform(h, hl(kb, GREEN)))
        self.L(7, up(res))
        self.L(8)


SRC = ["CPU_SET(0, &set);                       // everyone on CPU 0",
       "sched_setaffinity(0, sizeof set, &set);",
       "setpriority(PRIO_PROCESS, 0, nice_of[i]);",
       "while (!*go) ;                          // start together",
       "for (;;) work[i * 8]++;                 // burn CPU"]


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("Let's test it")
        c = code(SRC, 23, head="demo/share.c, what each child does (shortened)", language="c")
        q = chip("one step of nice: how much does it change?", YELLOW, 26)
        g = stack(c, q, buff=0.8)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(lines(c, 0, 2), GREEN)))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[2])))
        self.L(5, Transform(h, hl(c.lines[4], RED)))
        self.L(6, FadeOut(h))
        self.L(7)
        self.L(8, up(q))


def share_bar(name, pct, color, y):
    w = pct / 100 * 9.0
    r = Rectangle(width=w, height=0.6, color=color, fill_color=color, fill_opacity=0.55)
    r.move_to([X0 + w / 2, y, 0])
    return VGroup(r, T(name, 22, color).next_to([X0, y, 0], LEFT, buff=0.25),
                  T(f"{pct}%", 24, FG, weight="BOLD").next_to(r, RIGHT, buff=0.2))


EQ = ["$ ./share 3 +0 +0",
      "nice 10   w 110  cpu 1600 ms  50.0% (predicted 50.0%)",
      "nice 10   w 110  cpu 1600 ms  50.0% (predicted 50.0%)"]
ONE = ["$ ./share 3 +0 +1",
       "nice 10   w 110  cpu 1785 ms  55.8% (predicted 55.8%)",
       "nice 11   w  87  cpu 1412 ms  44.2% (predicted 44.2%)"]
FIVE = ["$ ./share 3 +0 +5",
        "nice 10   w 110  cpu 2412 ms  75.3% (predicted 75.3%)",
        "nice 15   w  36  cpu  791 ms  24.7% (predicted 24.7%)"]
IDLE = ["$ ./share 3 +0 idle",
        "nice 10     w 110  cpu 3113 ms  97.3% (predicted 97.3%)",
        "SCHED_IDLE  w   3  cpu   86 ms   2.7% (predicted  2.7%)"]
SHORT = ENV + "  # shortened: last column cut"


def out_panel(ls):
    p = term(ls, 21, head=SHORT)
    p.move_to([0, 1.35, 0])
    return p


class Equal(Sec):
    SID = "equal"

    def body(self):
        t = title("Two children, one processor")
        p1, p2 = out_panel(EQ), out_panel(ONE)
        b1 = VGroup(share_bar("nice 10", 50.0, BLUE, -0.7), share_bar("nice 10", 50.0, YELLOW, -1.6))
        b2 = VGroup(share_bar("nice 10", 55.8, BLUE, -0.7), share_bar("nice 11", 44.2, YELLOW, -1.6))
        self.add(t)
        self.L(0, FadeIn(p1))
        self.L(1, FadeIn(b1))
        self.L(2)
        self.L(3)
        self.L(4, [FadeOut(p1), FadeOut(b1)], FadeIn(p2))
        self.L(5)
        self.L(6, FadeIn(b2))
        self.L(7)


class Five(Sec):
    SID = "five"

    def body(self):
        t = title("Five steps apart")
        p = out_panel(FIVE)
        b = VGroup(share_bar("nice 10", 75.3, BLUE, -0.7), share_bar("nice 15", 24.7, YELLOW, -1.6))
        ln = p.lines[1]
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(b))
        self.L(2, Indicate(b, scale_factor=1.03))
        self.L(3, Create(h := hl(ln)))
        self.L(4)
        self.L(5)
        self.L(6, Indicate(b[0][2], color=GREEN))
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9)


class Free(Sec):
    SID = "free"

    def body(self):
        t = title("Nice is not slow")
        s = swing(0, 0.9)
        s[2].set_opacity(0)
        k = kid("B", YELLOW).move_to(s.seat)
        n1 = chip("no queue: ride all day", GREEN, 24).move_to([0, -1.2, 0])
        n2 = chip("nice only matters when somebody waits", YELLOW, 24).move_to([0, -2.0, 0])
        g = VGroup(s, k, n1, n2)
        p = out_panel(IDLE)
        b = VGroup(share_bar("nice 10", 97.3, BLUE, -0.7), share_bar("idle", 2.7, YELLOW, -1.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s), FadeIn(k))
        self.L(2, up(n1))
        self.L(3, up(n2))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(g), FadeIn(p))
        self.L(7, FadeIn(b))
        self.L(8, Indicate(b[1][2], color=YELLOW))


class Deadline(Sec):
    SID = "deadline"

    def body(self):
        t = title("Who's in a hurry?")
        ya, yb = 1.2, -0.1
        ka, kb = kid("A", BLUE).move_to([X0 - 1.0, ya, 0]), kid("B", YELLOW).move_to([X0 - 1.0, yb, 0])
        a, b = clock(ya, 6.0, BLUE), clock(yb, 1.5, YELLOW)
        la, lb = T("a long turn", 22).move_to(a), T("short", 20).move_to(b)
        da = T("deadline", 20, RED).next_to(a, RIGHT, buff=0.25)
        db = T("early deadline", 20, RED).next_to(b, RIGHT, buff=0.25)
        ea, eb = [Line(UP * 0.45, DOWN * 0.45, color=RED, stroke_width=6).move_to([m.get_right()[0], m.get_y(), 0]) for m in (a, b)]
        s1, s2 = chip("1. not ahead of the others", GREEN, 22), chip("2. earliest deadline", RED, 22)
        row(s1, s2, buff=0.6).move_to([0, -1.3, 0])
        ev = T("EEVDF  ·  since Linux 6.6", 26, PURPLE, weight="BOLD").move_to([0, -2.15, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ka), FadeIn(kb))
        self.L(2, FadeIn(VGroup(b, lb)))
        self.L(3, FadeIn(VGroup(a, la)))
        self.L(4)
        self.L(5, [FadeIn(ea), FadeIn(da)])
        self.L(6, [FadeIn(eb), FadeIn(db)])
        self.L(7, up(s1))
        self.L(8, up(s2), Create(hl(kb, GREEN)))
        self.L(9, up(ev))


class Wakeup(Sec):
    SID = "wakeup"

    def body(self):
        t = title("Back from the ice cream")
        s = swing(3.6, 0.7)
        s[2].set_opacity(0)
        ks = VGroup(*[kid(x, BLUE) for x in "ABCD"]).arrange(RIGHT, buff=0.2).move_to([-0.6, 0.36, 0])
        w = kid("w", YELLOW).move_to([-5.4, 0.36, 0])
        zz = T("sleeping 1 ms", 20, DIM).next_to(w, DOWN, buff=0.25)
        lb = T("four busy threads", 20, BLUE).next_to(ks, DOWN, buff=0.25)
        r1 = chip("usually 10 us late", GREEN, 26)
        r2 = chip("at worst, a few ms", RED, 26)
        row(r1, r2, buff=0.6).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0, FadeIn(w))
        self.L(1, FadeIn(s))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(ks), FadeIn(lb))
        self.L(6, FadeIn(zz))
        self.L(7, up(r1))
        self.L(8, up(r2))
        self.L(9, w.animate.shift(UP * 1.6), w.animate.move_to([3.6, 1.96, 0]), w.animate.move_to(s.seat))


class Switch(Sec):
    SID = "switch"

    def body(self):
        t = title("Changing turns: a context switch")
        cpu = box("", 3.6, 2.0, GREEN).move_to([0, 1.0, 0])
        cl = T("processor registers", 20, GREEN).next_to(cpu, UP, buff=0.12)
        a = box("thread A", 3.0, 1.0, BLUE, size=24).move_to([-5.0, 1.0, 0])
        b = box("thread B", 3.0, 1.0, YELLOW, size=24).move_to([5.0, 1.0, 0])
        ra = VGroup(T("A's values", 26, BLUE, weight="BOLD")).move_to(cpu)
        rb = VGroup(T("B's values", 26, YELLOW, weight="BOLD")).move_to([5.0, -0.1, 0])
        s1, s2 = chip("1. save", BLUE, 24), chip("2. load", YELLOW, 24)
        row(s1, s2, buff=0.8).move_to([0, -1.1, 0])
        q = T("how long does that take?", 28, PURPLE).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(cpu), FadeIn(cl))
        self.L(1, FadeIn(a), FadeIn(b))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(ra), FadeIn(s1), ra.animate.move_to([-5.0, -0.1, 0]))
        self.L(5, [FadeIn(rb), FadeIn(s2)], rb.animate.move_to(cpu))
        self.L(6)
        self.L(7, Indicate(rb, color=YELLOW))
        self.L(8, up(q))


class Pingpong(Sec):
    SID = "pingpong"

    def body(self):
        t = title("Ping pong with one byte")
        a = box("process 1", 3.0, 1.1, BLUE, size=24).move_to([-3.8, 1.5, 0])
        b = box("process 2", 3.0, 1.1, YELLOW, size=24).move_to([3.8, 1.5, 0])
        ball = Circle(radius=0.17, color=FG, fill_color=FG, fill_opacity=1).move_to([-1.9, 1.5, 0])

        def bar(name, us, color, y, sc=0.15):
            r = Rectangle(width=us * sc, height=0.6, color=color, fill_color=color, fill_opacity=0.55)
            r.move_to([-2.6 + r.width / 2, y, 0])
            return VGroup(r, T(name, 20, color).next_to([-2.6, y, 0], LEFT, buff=0.25),
                          T(f"{us} us", 22, FG, weight="BOLD").next_to(r, RIGHT, buff=0.2))
        b1 = bar("same processor", 9.65, GREEN, -0.2)
        b2 = bar("two processors", 46.97, RED, -1.1)
        u = T("time for one round trip, over 200000 rounds", 18, DIM).move_to([0, -1.7, 0])
        why = chip("the other one must wake up first  (our explanation)", PURPLE, 21).move_to([0, -2.2, 0])
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, FadeIn(ball, run_time=0.4), ball.animate.move_to([1.9, 1.5, 0]))
        self.L(2, ball.animate.move_to([-1.9, 1.5, 0]))
        self.L(3)
        self.L(4, FadeIn(b1), FadeIn(u))
        self.L(5)
        self.L(6, a[0].animate.set_stroke(GREEN), b[0].animate.set_stroke(RED))
        self.L(7, FadeIn(b2))
        self.L(8, up(why))


MG = ["$ ./migrate",
      "hog 0: cpu  2075 ms  migrations    5",
      "hog 1: cpu  2103 ms  migrations    5",
      "hog 2: cpu  1784 ms  migrations   13"]


class Two(Sec):
    SID = "two"

    def body(self):
        t = title("Two swings, two queues")
        c0 = box("processor 1", 2.8, 0.9, GREEN, size=22).move_to([-4.0, 1.8, 0])
        c1 = box("processor 2", 2.8, 0.9, GREEN, size=22).move_to([-4.0, 0.6, 0])
        q = VGroup(*[kid(x, BLUE) for x in "ABC"]).arrange(RIGHT, buff=0.3).move_to([-0.9, 1.8, 0])
        e = T("empty", 22, DIM).move_to([-1.9, 0.6, 0])
        p = term(MG, 21, head=ENV + "  # shortened")
        p.move_to([0, -1.35, 0])
        self.add(t)
        self.L(0, FadeIn(c0), FadeIn(c1))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(q), FadeIn(e))
        self.L(4, FadeOut(e, run_time=0.5), q[2].animate.move_to([-1.9, 0.6, 0]))
        self.L(5, FadeIn(p))
        self.L(6, Create(h := hl(lines(p, 1, 4), GREEN)))
        self.L(7)
        self.L(8, FadeOut(h))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("turns", "short ones, and sleepers don't queue", BLUE),
                ("clock", "whoever is behind goes next", GREEN),
                ("nice", "bends the clock, changes the share", YELLOW),
                ("switch", "quick, but not free", PURPLE)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.4, 0.75, col, size=24), T(d, 26, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next  ·  how Linux boots", BLUE, 24)
        fit(stack(g, nx, buff=0.5))
        self.add(t)
        self.L(0)
        for k in range(4):
            self.L(k + 1, up(g[k]))
        self.L(5)
        self.L(6, up(nx))
        self.L(7)
