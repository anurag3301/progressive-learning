"""net04 scenes. Terminal panels are read from demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3, loopback). Code panels are simplified from
demo/server.cpp and say so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
SHORT = ENV + "  # shortened"
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
TOP, BOT = 2.55, -2.5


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


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def recap(self, items, nxt, first=1, gap=0):
    """Title, one box per sentence from `first`, `gap` quiet sentences, then the pointer."""
    t = title("What to remember")
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.25)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.4))
    self.add(t)
    for i in range(first):
        self.L(i)
    for i, b in enumerate(g):
        self.L(first + i, up(b))
    for i in range(gap):
        self.L(first + len(g) + i)
    self.L(first + len(g) + gap, up(n))


def after(server, *starts):
    """From the run of `server` in demo/out.txt: the first line beginning with each of starts."""
    i = OUT.index("$ " + server)
    j = next((k for k in range(i + 1, len(OUT)) if OUT[k].startswith("$ ./server")), len(OUT))
    return ["$ " + server] + [next(l for l in OUT[i + 1:j] if l.startswith(s)) for s in starts]


def simple(lines, size=24):
    return code(lines, size, head="demo/server.cpp (simplified)", language="cpp")


def tables(n=5, w=1.9):
    return row(*[box(f"client {i + 1}", w, 0.9, BLUE, 21) for i in range(n)], buff=0.4)


def glass(w=2.2, h=2.4, level=0.5):
    """A glass (the send buffer) and the water in it."""
    g = VGroup(Line([-w / 2, h / 2, 0], [-w / 2, -h / 2, 0]), Line([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0]),
               Line([w / 2, -h / 2, 0], [w / 2, h / 2, 0])).set_stroke(FG, 5)
    f = Rectangle(width=w - 0.12, height=(h - 0.1) * level, stroke_width=0, fill_color=BLUE, fill_opacity=0.6)
    f.align_to(g, DOWN).shift(UP * 0.04)
    return g, f


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  04", 20, BLUE, weight="BOLD")
        big = T("One thread, a thousand clients", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(tables(4), box("server", 2.6, 1.2, GREEN, 26), buff=0.9)
        n = chip("and a bug that passes every quick test", RED, 24)
        fit(stack(kick, big, bar, r, n, buff=0.6), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(r[1]))
        self.L(1, FadeIn(r[0][3]))
        self.L(2, FadeIn(r[0][:3]))
        self.L(3, GrowFromEdge(bar, LEFT))
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class LineUp(Sec):
    SID = "line"

    def body(self):
        t = title("One client at a time")
        s = box("server", 3.2, 1.2, GREEN, 26, sub="read: waiting...", subsize=19)
        c = tables(4, 2.3)
        n = chip("the waiter who stands at your table", YELLOW, 25)
        fit(stack(s, c, n, buff=0.95))
        a = arrow(c[0], s, GREEN, how="up")
        self.add(t)
        self.L(0, FadeIn(s[0]), FadeIn(s[1][0]))
        self.L(1, FadeIn(c[0]), GrowArrow(a))
        self.L(2, FadeIn(s[1][1]))
        self.L(3)
        self.L(4, FadeIn(c[1:]))
        self.L(5, c[1][0].animate.set_stroke(RED))
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Waiter(Sec):
    SID = "waiter"

    def body(self):
        t = title("How a good waiter does it")
        c = tables(5, 2.0)
        w = box("waiter", 1.9, 0.9, GREEN, 23)
        n = chip("one thread, many clients, no standing around", YELLOW, 25)
        fit(stack(c, w, n, buff=0.95))
        w.next_to(c[0], DOWN, buff=0.5)

        def go(i):
            return w.animate.next_to(c[i], DOWN, buff=0.5)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(w))
        self.L(1, go(3))
        self.L(2, go(1), go(4))
        self.L(3, go(2))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8, Indicate(c, color=YELLOW))
        self.L(9)


class Bell(Sec):
    SID = "bell"

    def body(self):
        t = title("A bell on every table: epoll")
        c = tables(5, 2.0)
        k = box("the kernel", 4.4, 1.0, PURPLE, 25, sub="epoll", subsize=20)
        q = chip("who needs me?", GREEN, 26)
        a = chip("client 2, client 5", YELLOW, 26)
        r = row(q, a, buff=1.6)
        fit(stack(c, k, r, buff=0.85))
        ar = VGroup(*[arrow(x, k, how="down") for x in c])
        ra = arrow(q, a, how="right")
        self.add(t)
        self.L(0, FadeIn(k[0]), FadeIn(k[1][0]))
        self.L(1, FadeIn(k[1][1]))
        self.L(2, FadeIn(c), FadeIn(ar))
        self.L(3, up(q))
        self.L(4)
        self.L(5)
        self.L(6, [c[1][0].animate.set_stroke(YELLOW), c[4][0].animate.set_stroke(YELLOW)])
        self.L(7, GrowArrow(ra), FadeIn(a))
        self.L(8, [Indicate(c[1]), Indicate(c[4])])
        self.L(9, [x.animate.set_opacity(0.3) for x in (c[0], c[2], c[3], ar[0], ar[2], ar[3])])
        self.L(10)


LOOP = ["while (running) {",
        "    int n = epoll_wait(ep, evs, 256, -1);",
        "    for (int i = 0; i < n; i++) {",
        "        // the front door: accept, and add a bell",
        "        // a client: read, then send",
        "    }",
        "}"]


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("The whole server is one loop")
        c = fit(simple(LOOP, 26))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, Transform(h, hl(c.lines[2])))
        self.L(3, Transform(h, hl(c.lines[3], GREEN)))
        self.L(4)
        self.L(5)
        self.L(6, Transform(h, hl(c.lines[4], BLUE)))
        self.L(7)
        self.L(8, Transform(h, hl(c.lines[1])))
        self.L(9, FadeOut(h))


class Block(Sec):
    SID = "block"

    def body(self):
        t = title("Never stop and wait")
        a = row(box("normal socket", 4.6, 1.2, RED, 25, sub="waits as long as it likes", subsize=19),
                box("non-blocking socket", 4.6, 1.2, GREEN, 25, sub="answers right away", subsize=19), buff=1.0)
        c = tables(5, 2.0)
        e = chip("EAGAIN: not now, try again later", YELLOW, 27)
        fit(stack(c, a, e, buff=0.8))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, [x[0].animate.set_stroke(RED) for x in c])
        self.L(3, FadeIn(a[0]))
        self.L(4, FadeIn(a[1][0]), FadeIn(a[1][1]))
        self.L(5, Indicate(a[1], color=GREEN))
        self.L(6, [x[0].animate.set_stroke(BLUE) for x in c])
        self.L(7)
        self.L(8, up(e))
        self.L(9)
        self.L(10)


class Glass(Sec):
    SID = "glass"

    def body(self):
        t = title("What send really does")
        g, f = glass(level=0.5)
        VGroup(g, f).move_to([0, 0.75, 0])
        full = glass(level=0.9)[1].move_to([g.get_x(), 0, 0]).align_to(f, DOWN)
        j = box("your jug", 2.8, 1.2, YELLOW, 25, sub="the data to send", subsize=18).move_to([-4.6, 0.75, 0])
        c = box("the client", 2.8, 1.2, GREEN, 25).move_to([4.6, 0.75, 0])
        cap = T("a small buffer in the kernel", 21, DIM).next_to(g, DOWN, buff=0.2)
        a1 = Arrow(j.get_right(), g.get_left(), buff=0.15, color=YELLOW, stroke_width=5)
        a2 = Arrow(g.get_right(), c.get_left(), buff=0.15, color=BLUE, stroke_width=5)
        n = chip("send returns how much it took", RED, 26).move_to([0, -1.85, 0])
        left = T("some is still here", 21, RED).next_to(j, DOWN, buff=0.2)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(j), FadeIn(c))
        self.L(3, FadeIn(g), FadeIn(cap))
        self.L(4, FadeIn(f))
        self.L(5, GrowArrow(a2))
        self.L(6, Indicate(j))
        self.L(7)
        self.L(8, GrowArrow(a1), Transform(f, full))
        self.L(9, up(n))
        self.L(10)
        self.L(11)
        self.L(12, FadeIn(left))


class Bug(Sec):
    SID = "bug"

    def body(self):
        t = title("The sneaky bug")
        c = simple(["ssize_t n = send(fd, data, pending, 0);", "off = out.size();     // \"it was all sent\""], 26)
        a = Rectangle(width=5.0, height=0.8, color=GREEN, fill_color=GREEN, fill_opacity=0.3)
        b = Rectangle(width=5.0, height=0.8, color=RED, fill_color=RED, fill_opacity=0.3)
        r = row(VGroup(a, T("taken: n bytes", 23).move_to(a)), VGroup(b, T("forgotten", 23).move_to(b)), buff=0)
        n = chip("no crash, no error message", YELLOW, 25)
        fit(stack(c, r, n, buff=0.75))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0], BLUE)))
        self.L(3, Transform(h, hl(c.lines[1], RED)))
        self.L(4)
        self.L(5, FadeIn(r[0]), FadeIn(r[1]))
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Passes(Sec):
    SID = "passes"

    def body(self):
        t = title("The broken server passes the test")
        l = after("./server 5600 naive &", "$ ./load", "load: connected")
        p = term(l, 21, head=SHORT)
        n = chip("the bug is there, but it's asleep", YELLOW, 26)
        g, f = glass(1.6, 1.6, 0.2)
        cap = T("a small message always fits", 22, DIM)
        fit(stack(p, row(VGroup(g, f), cap, buff=0.5), n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2)
        self.L(3)
        self.L(4, show(p, 2))
        self.L(5, Create(h := hl(p.lines[2], GREEN)))
        self.L(6, FadeOut(h), [FadeIn(g), FadeIn(f), FadeIn(cap)])
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Fails(Sec):
    SID = "fails"

    def body(self):
        t = title("Bigger messages, smaller glass")
        l = after("./server 5600 naive tiny &", "$ ./load", "load: STALLED")
        i = l[2].index(", 50 clients")
        p = term(l[:2] + [l[2][:i + 1], "      " + l[2][i + 2:]], 23, head=ENV + "  # shortened, last line wrapped")
        n = row(chip("came in: 3,276,800 bytes", BLUE, 24), chip("went out: 931,840 bytes", RED, 24), buff=0.6)
        e = T("and no error anywhere", 25, YELLOW)
        fit(stack(p, n, e, buff=0.65))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1))
        self.L(3, show(p, 2, 4))
        self.L(4, Create(h := hl(p.lines[2], RED)))
        self.L(5)
        self.L(6, Transform(h, hl(p.lines[3], RED)))
        self.L(7, up(n))
        self.L(8, up(e))
        self.L(9)


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("A notebook for every client")
        c = simple(["struct Conn {", "    std::string out;   // what we still have to send", "    size_t off = 0;    // how much of it is gone", "};",
                    "off += n;              // only as far as it really went"], 23)
        W = 10.0
        whole = Rectangle(width=W, height=0.75, color=YELLOW, stroke_width=3)
        done = Rectangle(width=W * 0.35, height=0.75, stroke_width=0, fill_color=GREEN, fill_opacity=0.45)
        cap = T("waiting to be sent", 22, YELLOW)
        fit(stack(c, whole, cap, buff=0.6))
        done.move_to(whole).align_to(whole, LEFT)
        dl = T("sent", 22, FG).move_to(done)
        fin = Arrow(done.get_corner(DOWN + RIGHT) + DOWN * 0.75, done.get_corner(DOWN + RIGHT), buff=0.05, color=RED, stroke_width=6)
        cap.set_x(1.8)
        hide(c, 4)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[1])), [FadeIn(whole), FadeIn(cap)])
        self.L(3, Transform(h, hl(c.lines[2], GREEN)), GrowFromEdge(done, LEFT), [FadeIn(dl), GrowArrow(fin)])
        self.L(4, show(c, 4), Transform(h, hl(c.lines[4], GREEN)))
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7)
        self.L(8)


class When(Sec):
    SID = "when"

    def body(self):
        t = title("A second bell: can I write?")
        r = row(box("bell one", 4.4, 1.2, BLUE, 25, sub="EPOLLIN: you can read", subsize=20),
                box("bell two", 4.4, 1.2, GREEN, 25, sub="EPOLLOUT: you can write", subsize=20), buff=1.0)
        b = chip("always on: it rings all day long", RED, 25)
        c = simple(["want = EPOLLIN | (c.pending() > 0 ? EPOLLOUT : 0);"], 25)
        fit(stack(r, b, c, buff=0.75))
        self.add(t)
        self.L(0, FadeIn(r[0]))
        self.L(1)
        self.L(2, FadeIn(r[1]))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, up(b))
        self.L(7)
        self.L(8, Indicate(b, color=RED))
        self.L(9, FadeIn(c), Create(h := hl(c.lines[0], GREEN)))
        self.L(10)
        self.L(11, FadeOut(h))


class Again(Sec):
    SID = "again"

    def body(self):
        t = title("The same hard test, fixed")
        l = after("./server 5600 tiny &", "$ ./load", "load: connected", "server: short sends")
        p = term(l[:3] + [l[3][:l[3].index(", EAGAIN")] + ", ..."], 23, head=SHORT)
        n = chip("took only a part: 2,637 times. Lost: nothing", GREEN, 26)
        fit(stack(p, n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3, Create(h := hl(p.lines[2], GREEN)))
        self.L(4, show(p, 3), Transform(h, hl(p.lines[3])))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Slow(Sec):
    SID = "slow"

    def body(self):
        t = title("The guest who never eats")
        c = box("client", 3.4, 1.2, BLUE, 26, sub="sends, never reads", subsize=19).move_to([-4.6, 0.9, 0])
        s = box("server", 3.0, 1.2, GREEN, 26).move_to([0.2, 0.9, 0])
        a = arrow(c, s, BLUE, how="right")
        base = -1.0
        x = 4.6
        pages = VGroup(*[Rectangle(width=2.6, height=0.4, color=YELLOW, fill_color=YELLOW, fill_opacity=0.35, stroke_width=2)
                         .move_to([x, base + i * 0.48, 0]) for i in range(7)])
        cap = T("his page in the notebook", 20, YELLOW).move_to([x, base - 0.5, 0])
        x1 = Line(a.get_center() + UP * 0.3 + LEFT * 0.25, a.get_center() + DOWN * 0.3 + RIGHT * 0.25, color=RED, stroke_width=7)
        n = chip("backpressure: we stop reading from him", RED, 25).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(s), GrowArrow(a))
        self.L(3, FadeIn(cap), LaggedStart(*[FadeIn(p) for p in pages[:5]], lag_ratio=0.5, run_time=2))
        self.L(4, FadeIn(pages[5:]))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, Create(x1))
        self.L(9)
        self.L(10, up(n))


class Limit(Sec):
    SID = "limit"

    def body(self):
        t = title("Sixteen megabytes, one lazy client")
        i = OUT.index("$ ./load 5600 slow 16")
        p = term(["$ ./server 5600 &", OUT[i], OUT[i + 1]], 21, head=SHORT)
        W = 10.0
        full = Rectangle(width=W, height=0.7, color=BLUE, fill_color=BLUE, fill_opacity=0.25)
        held = Rectangle(width=W * 1114112 / 16777216, height=0.7, color=YELLOW, fill_color=YELLOW, fill_opacity=0.8)
        a, b = T("sent by the client: 16 MiB", 22, BLUE), T("held by the server, at most: about 1 MiB", 22, YELLOW)
        fit(stack(p, a, full, b, held, buff=0.35))
        held.align_to(full, LEFT)
        a.align_to(full, LEFT)
        b.align_to(full, LEFT)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1), [FadeIn(a), GrowFromEdge(full, LEFT)])
        self.L(3)
        self.L(4, [FadeIn(b), GrowFromEdge(held, LEFT)])
        self.L(5)
        self.L(6, show(p, 2))
        self.L(7, Create(h := hl(p.lines[2], GREEN)))
        self.L(8, FadeOut(h))
        self.L(9)
        self.L(10)


class Thousand(Sec):
    SID = "thousand"

    def body(self):
        t = title("A thousand clients")
        l = after("./server 5600 &", "$ ./load", "load: connected", "load: 0.39 s")
        l[3] = l[3][:l[3].index(", latency")] + ", ..."
        p = term(l, 22, head=SHORT)
        dots = VGroup(*[Rectangle(width=0.09, height=0.09, stroke_width=0, fill_color=BLUE, fill_opacity=0.9) for _ in range(1000)])
        dots.arrange_in_grid(rows=20, cols=50, buff=0.05)
        cap = T("1000 clients, one thread", 23, DIM)
        fit(stack(p, dots, cap, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), FadeIn(dots))
        self.L(2, show(p, 2))
        self.L(3, show(p, 3), Create(h := hl(p.lines[3], GREEN)))
        self.L(4, FadeIn(cap))
        self.L(5)
        self.L(6, FadeOut(h), dots.animate.set_color(GREEN))
        self.L(7)
        self.L(8)
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, (("one thread serves everybody, if it never waits", BLUE),
                     ("send may take only a part: keep the rest", RED),
                     ("the writing bell: only while something is waiting", YELLOW),
                     ("a client that doesn't read: stop reading from him", GREEN)),
              "Next: net 05, HTTP from scratch", gap=1)
        self.L(7)
