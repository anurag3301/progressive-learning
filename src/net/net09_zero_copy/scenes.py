"""net09 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3); shortened panels say so in their head. Code panels
are excerpts of demo/zc.c, or marked hand-written. Bars are drawn from demo/out.txt."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, DashedLine, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
SHORT = ENV + "  # shortened, 2nd of 3 runs"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
ZC = Path("demo/zc.c").read_text(encoding="utf-8").splitlines()
LOOP = "for m in rw mmap sendfile splice zerocopy; do ./zc $m big.bin; done"


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def run(c, nth=0):
    """Lines printed by the nth `$ c` in demo/out.txt (up to the next blank line)."""
    ks = [i for i, l in enumerate(OUT) if l == "$ " + c]
    res = []
    for l in OUT[ks[nth] + 1:]:
        if l == "" or l.startswith("$ "):
            break
        res.append(l)
    return res


R2 = run(LOOP, 1)


def line(mode):
    return next(l for l in R2 if l.startswith(mode + " "))


def ms(mode):
    return float(line(mode).split()[4])


def src(first, last, dedent=0):
    """Lines of zc.c from the one containing first to the next one containing last."""
    a = next(i for i, l in enumerate(ZC) if first in l)
    b = next(i for i in range(a, len(ZC)) if last in ZC[i])
    return [l[dedent:] for l in ZC[a:b + 1]]


def c_(lines, size=22, head="demo/zc.c (excerpt)"):
    return code(lines, size, head=head, language="c")


def tm(lines, size=20, head=SHORT):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms_, buff=0.3, **kw):
    return VGroup(*ms_).arrange(DOWN, buff=buff, **kw)


def row(*ms_, buff=0.5, **kw):
    return VGroup(*ms_).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


class Path_:
    """User / kernel / hardware bands with the five places a byte can be."""

    def __init__(self):
        self.bands = VGroup(*[DashedLine([-6.6, y, 0], [6.6, y, 0], color=DIM, stroke_width=2) for y in (0.8, -0.8)])
        self.tags = VGroup(T("your program", 18, DIM).move_to([-5.8, 1.1, 0]),
                           T("kernel", 18, DIM).move_to([-6.1, 0.5, 0]),
                           T("hardware", 18, DIM).move_to([-6.0, -1.1, 0]))
        self.disk = box("disk", 2.2, 0.8, DIM, size=22).move_to([-4.4, -1.75, 0])
        self.pc = box("page cache", 2.8, 0.8, BLUE, size=22).move_to([-2.4, 0.0, 0])
        self.buf = box("your buffer", 2.8, 0.8, YELLOW, size=22).move_to([0, 1.75, 0])
        self.sk = box("socket", 2.8, 0.8, PURPLE, size=22).move_to([2.4, 0.0, 0])
        self.nic = box("network card", 2.8, 0.8, DIM, size=22).move_to([4.6, -1.75, 0])
        self.all = VGroup(self.bands, self.tags, self.disk, self.pc, self.buf, self.sk, self.nic)

        def hop(a, b, color, label, at):
            return VGroup(Arrow(a, b, buff=0.08, color=color, stroke_width=4), T(label, 20, color).move_to(at))
        self.h1 = Arrow(self.disk.get_top(), self.pc.get_left(), buff=0.08, color=GREEN, stroke_width=4)
        self.h2 = hop(self.pc.get_top(), self.buf.get_left(), RED, "copy 1", [-2.9, 1.25, 0])
        self.h3 = hop(self.buf.get_right(), self.sk.get_top(), RED, "copy 2", [3.0, 1.25, 0])
        self.h4 = Arrow(self.sk.get_right(), self.nic.get_top(), buff=0.08, color=GREEN, stroke_width=4)


def anim_hop(h):
    return [GrowArrow(h[0]), FadeIn(h[1])]


COL = {"rw": RED, "sendfile": GREEN, "splice": BLUE, "zerocopy": PURPLE}
NAME = {"rw": "read + write", "sendfile": "sendfile", "splice": "splice", "zerocopy": "MSG_ZEROCOPY"}


def bars(modes, k=0.05):
    """One bar per mode, wall time of the 2nd run."""
    g = VGroup()
    for i, m in enumerate(modes):
        r = Rectangle(width=ms(m) * k, height=0.55, color=COL[m], fill_color=COL[m], fill_opacity=0.6, stroke_width=0)
        r.move_to([0, -i * 0.8, 0]).align_to([0, 0, 0], LEFT)
        n = T(NAME[m], 22, FG).next_to(r, LEFT, buff=0.25)
        g.add(VGroup(n, r, T(f"{ms(m):.0f} ms", 22, COL[m]).next_to(r, RIGHT, buff=0.2)))
    return g


def grow(b):
    return [FadeIn(b[0]), GrowFromEdge(b[1], LEFT), FadeIn(b[2])]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  09", 20, BLUE, weight="BOLD")
        big = T("Sending a file without copying it", 50, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("disk", 2.6, 1.0, DIM, size=24), box("your program", 3.2, 1.0, YELLOW, size=24), box("network", 2.6, 1.0, DIM, size=24), buff=1.5)
        n = chip("every byte copied twice", RED, 26)
        m = chip("one call, about 3 times faster", GREEN, 26)
        fit(stack(kick, big, bar, r, row(n, m, buff=0.6), buff=0.5), top=3.3)
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2, FadeIn(r[1]))
        self.L(3, [FadeIn(r[0]), GrowArrow(a1)], [GrowArrow(a2), FadeIn(r[2])])
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7, GrowFromEdge(bar, LEFT))
        self.L(8, up(m))
        self.L(9)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("Read a piece, write a piece")
        c = c_(["char buf[65536];",
                "while ((n = read(file, buf, sizeof buf)) > 0)",
                "    write(sock, buf, n);"], 24, head="example (hand-written, no error checks)")
        s = row(*[chip(x, k, 25) for x, k in (("read", BLUE), ("write", GREEN), ("read", BLUE), ("write", GREEN))], buff=0.8)
        fit(stack(c, s, buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(c), Create(h := hl(c.lines[0]))])
        self.L(2, Transform(h, hl(c.lines[1], BLUE)))
        self.L(3, Transform(h, hl(c.lines[2], GREEN)))
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(s))
        self.L(6)
        self.L(7)
        self.L(8)


class Copies(Sec):
    SID = "copies"

    def body(self):
        t = title("Follow one piece")
        p = Path_()
        self.add(t)
        self.L(0, FadeIn(p.all), GrowArrow(p.h1))
        self.L(1, Indicate(p.pc, color=BLUE))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, GrowArrow(p.h2[0]))
        self.L(6, FadeIn(p.h2[1]))
        self.L(7)
        self.L(8, GrowArrow(p.h3[0]))
        self.L(9, FadeIn(p.h3[1]))
        self.L(10, GrowArrow(p.h4))


class Pointless(Sec):
    SID = "pointless"

    def body(self):
        t = title("Up, and straight back down")
        p = Path_()
        self.add(t, p.all, p.h1, p.h2, p.h3, p.h4)
        g = VGroup(p.all, p.h1, p.h2, p.h3, p.h4)
        a, l, b = box("shelf", 2.6, 1.3, BLUE, size=26), box("your living room", 4.0, 1.3, YELLOW, size=26), box("shelf", 2.6, 1.3, PURPLE, size=26)
        r = row(a, l, b, buff=1.3)
        n = chip("more bytes, more carrying", RED, 26)
        q = T("Can't the kernel do it without us?", 30, GREEN)
        fit(stack(r, n, q, buff=0.8))
        bx = box("box", 0.9, 0.55, FG, size=17).next_to(a, UP, buff=0.12)
        self.L(0, Create(h := hl(p.buf)))
        self.L(1, Indicate(p.h2[1], color=RED), Indicate(p.h3[1], color=RED))
        self.L(2)
        self.L(3, [FadeOut(g), FadeOut(h)], [FadeIn(a), FadeIn(b), FadeIn(bx)])
        self.L(4, FadeIn(l), bx.animate.next_to(l, UP, buff=0.12), bx.animate.next_to(b, UP, buff=0.12))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10, FadeIn(q))


class Sendfile(Sec):
    SID = "sendfile"

    def body(self):
        t = title("One call: sendfile")
        l = src("while ((size_t)off < size) {", "}", 8)
        c = c_(l, 23)
        k = next(i for i, x in enumerate(l) if "sendfile(s" in x)
        r = row(box("file", 2.6, 1.0, BLUE, size=26), box("socket", 2.6, 1.0, PURPLE, size=26), buff=4.0)
        n = chip("the whole file: 1 call", GREEN, 26)
        fit(stack(r, c, n, buff=0.55))
        a = arrow(r[0], r[1], GREEN, how="right")
        al = T("inside the kernel", 20, GREEN).next_to(a, UP, buff=0.1)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(r[0]), FadeIn(r[1])])
        self.L(2, FadeIn(c), Create(h := hl(c.lines[k], GREEN)))
        self.L(3)
        self.L(4, GrowArrow(a), FadeIn(al))
        self.L(5, Transform(h, hl(c.lines[0])))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8, up(n))


class Pointing(Sec):
    SID = "pointing"

    def body(self):
        t = title("The socket points at the data")
        pc = box("page cache", 4.4, 2.0, BLUE, size=24, sub=" ", subsize=44)
        sk = box("socket", 4.4, 2.0, PURPLE, size=24, sub=" ", subsize=44)
        nic = box("network card", 3.4, 0.9, DIM, size=23)
        r = row(pc, sk, buff=2.4).move_to([0, 1.3, 0])
        nic.move_to([0, -1.05, 0])
        for b in (pc, sk):
            b[1].remove(b[1][1])
            b[1].move_to([b.get_x(), b.get_top()[1] - 0.4, 0])
        data = row(*[box(str(i), 0.75, 0.75, GREEN, size=20) for i in (1, 2, 3, 4)], buff=0.1).move_to([pc.get_x(), pc.get_y() - 0.35, 0])
        note = box("note: 1, 2, 3, 4", 3.0, 0.7, YELLOW, size=20).move_to([sk.get_x(), sk.get_y() - 0.35, 0])
        ptr = Arrow(sk.get_left(), pc.get_right(), buff=0.08, color=YELLOW, stroke_width=4)
        pl = T("over there", 19, YELLOW).next_to(ptr, UP, buff=0.1)
        dma = Arrow(pc.get_bottom(), nic.get_left(), buff=0.08, color=GREEN, stroke_width=4)
        n = chip("zero copy: the processor doesn't copy the data", GREEN, 25).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(pc), FadeIn(data))
        self.L(1)
        self.L(2, FadeIn(sk))
        self.L(3)
        self.L(4, FadeIn(note))
        self.L(5, GrowArrow(ptr), FadeIn(pl))
        self.L(6, FadeIn(nic), GrowArrow(dma))
        self.L(7)
        self.L(8, Indicate(data, color=GREEN))
        self.L(9, Indicate(note, color=YELLOW))
        self.L(10, up(n))
        self.L(11)


class Measure(Sec):
    SID = "measure"

    def body(self):
        t = title("Let's measure it")
        r = row(box("big.bin", 2.8, 1.1, BLUE, size=24, sub="128 MiB, in memory"), box("sender", 2.8, 1.1, GREEN, size=24), box("receiver", 2.8, 1.1, DIM, size=24, sub="throws it away"), buff=1.4)
        n = T("measured: the cost of sending", 24, YELLOW)
        p = tm(["$ ./zc rw big.bin", line("rw")], 20)
        fit(stack(r, n, p, buff=0.7))
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r[0]))
        self.L(2, [FadeIn(r[1]), GrowArrow(a1)], [FadeIn(r[2]), GrowArrow(a2)])
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(n))
        self.L(6, FadeIn(p))
        self.L(7, show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(8)


class Result(Sec):
    SID = "result"

    def body(self):
        t = title("read and write, or sendfile")
        p = tm(["$ ./zc rw big.bin", line("rw"), "$ ./zc sendfile big.bin", line("sendfile")], 20)
        b = bars(("rw", "sendfile"), 0.07)
        n = chip("4096 calls, or 1", YELLOW, 26)
        fit(stack(p, b, n, buff=0.55))
        hide(p, 3)
        self.add(t, p, b[0])
        self.L(0)
        self.L(1, show(p, 3), grow(b[1]))
        self.L(2, Indicate(b[1][1], color=GREEN))
        self.L(3)
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)


class Careful(Sec):
    SID = "careful"

    def body(self):
        t = title("Don't change the file yet")
        f = box("the file in memory", 4.2, 1.2, BLUE, size=24)
        s = box("socket", 3.0, 1.2, PURPLE, size=24, sub="only a note", subsize=18)
        w = box("another program", 4.2, 1.0, RED, size=23, sub="writes to the file", subsize=17)
        r = row(f, s, buff=3.2)
        n = chip("leave the file alone until it has arrived", GREEN, 26)
        r.move_to([0, 1.7, 0])
        w.move_to([f.get_x(), -0.4, 0])
        n.move_to([0, -1.9, 0])
        a = arrow(s, f, YELLOW, how="right")
        x = arrow(w, f, RED, how="up")
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(f), FadeIn(s)], GrowArrow(a))
        self.L(2, FadeIn(w), GrowArrow(x))
        self.L(3, f[0].animate.set_stroke(RED))
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7)
        self.L(8)


class Splice(Sec):
    SID = "splice"

    def body(self):
        t = title("splice: from socket to socket")
        r = row(box("socket", 2.8, 1.1, PURPLE, size=25), box("pipe", 2.8, 1.1, YELLOW, size=25, sub="notes, no bytes", subsize=18), box("socket", 2.8, 1.1, PURPLE, size=25), buff=1.6)
        l = T("a proxy: take it here, pass it on there", 24, DIM)
        b = bars(("rw", "sendfile", "splice"), 0.055)
        fit(stack(l, r, b, buff=0.55))
        sub = r[1][1][1]
        r[1][1].remove(sub)
        a1, a2 = arrow(r[0], r[1], GREEN, how="right"), arrow(r[1], r[2], GREEN, how="right")
        l1, l2 = (T("splice", 19, GREEN).next_to(a, UP, buff=0.1) for a in (a1, a2))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(l), [FadeIn(r[0]), FadeIn(r[2])])
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(r[1]))
        self.L(6, [GrowArrow(a1), FadeIn(l1)], [GrowArrow(a2), FadeIn(l2)])
        self.L(7)
        self.L(8, FadeIn(sub))
        self.L(9, FadeIn(b[0]), FadeIn(b[1]))
        self.L(10, grow(b[2]))


class OwnMemory(Sec):
    SID = "own_memory"

    def body(self):
        t = title("What if the data is ours?")
        r = row(box("your memory", 3.6, 1.1, YELLOW, size=25, sub="built by your program", subsize=17), box("network card", 3.6, 1.1, DIM, size=25), buff=3.4)
        c = c_(["setsockopt(s, SOL_SOCKET, SO_ZEROCOPY, &one, sizeof one);",
                "send(s, p + off, len, MSG_ZEROCOPY);"], 22, head="demo/zc.c (simplified)")
        fit(stack(r, c, buff=1.0))
        a = arrow(r[0], r[1], GREEN, how="right")
        al = T("reads it directly", 20, GREEN).next_to(a, UP, buff=0.1)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(r[0]))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(r[1]))
        self.L(6, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(7, Transform(h, hl(c.lines[0])), 1.0, Transform(h, hl(c.lines[1])))
        self.L(8, FadeOut(h), GrowArrow(a), FadeIn(al))
        self.L(9)
        self.L(10)


class Borrowed(Sec):
    SID = "borrowed"

    def body(self):
        t = title("Your buffer is on loan")
        b = box("your buffer", 4.0, 1.2, YELLOW, size=26)
        k = box("the kernel", 4.0, 1.2, BLUE, size=26)
        r = row(b, k, buff=3.2)
        lent = chip("lent out: don't write in it", RED, 25)
        n = chip("worth it from about 10 KB per send", GREEN, 25)
        fit(stack(r, lent, n, buff=0.75))
        a = arrow(k, b, GREEN, how="right")
        al = T("done, it's yours", 20, GREEN).next_to(a, UP, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1)
        self.L(2, b[0].animate.set_stroke(RED), up(lent))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(k), GrowArrow(a), FadeIn(al))
        self.L(7)
        self.L(8)
        self.L(9, up(n))


class Surprise(Sec):
    SID = "surprise"

    def body(self):
        t = title("The race")
        b = bars(("rw", "sendfile", "splice", "zerocopy"), 0.055)
        s = T("128 MiB on one machine, 2nd of 3 runs, shorter is better", 20, DIM)
        fit(stack(b, s, buff=0.6))
        self.add(t, s)
        self.L(0, [FadeIn(b[0]), FadeIn(b[1]), FadeIn(b[2])])
        self.L(1, FadeIn(b[3][0]))
        self.L(2)
        self.L(3)
        self.L(4, [GrowFromEdge(b[3][1], LEFT), FadeIn(b[3][2])])
        self.L(5)
        self.L(6)
        self.L(7, Indicate(b[0][1], color=RED))
        self.L(8)
        self.L(9)


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("The kernel copied anyway")
        l = next(x for x in R2 if "copied anyway" in x).strip()
        a, z = l.split(", kernel ")
        p = tm(["$ ./zc zerocopy big.bin", a + ",", "  kernel " + z], 20, ENV + "  # shortened, long line wrapped")
        r = row(box("sender", 2.8, 1.1, GREEN, size=24), box("receiver", 2.8, 1.1, DIM, size=24, sub="same machine", subsize=17), buff=3.0)
        n = chip("a copy, plus the extra messages", RED, 26)
        fit(stack(p, r, n, buff=0.65))
        ar = arrow(r[0], r[1], how="right")
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3))
        self.L(2, Create(hl(p.lines[2], PURPLE)))
        self.L(3)
        self.L(4, [FadeIn(r[0]), FadeIn(r[1])], GrowArrow(ar))
        self.L(5, Indicate(r[1], color=RED))
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Lesson(Sec):
    SID = "lesson"

    def body(self):
        t = title("Measure in the right place")
        a = box("same machine: no improvement", 9.0, 1.0, RED, size=26)
        b = box("real network card, your real data: try it there", 9.0, 1.0, GREEN, size=26)
        n = T("a clever name is not a measurement", 28, YELLOW)
        fit(stack(a, b, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, up(a))
        self.L(7, up(b))
        self.L(8)
        self.L(9, FadeIn(n))


class Where(Sec):
    SID = "where"

    def body(self):
        t = title("Where you'll meet it")
        a = box("web servers: pictures, videos, downloads", 9.0, 0.95, GREEN, size=25)
        b = box("Kafka: stored messages for its readers", 9.0, 0.95, BLUE, size=25)
        c = box("encryption: somebody must touch every byte", 9.0, 0.95, RED, size=25)
        d = T("unless the kernel encrypts for you", 24, YELLOW)
        fit(stack(a, b, c, d, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, up(a))
        self.L(2, up(b))
        self.L(3)
        self.L(4, up(c))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(d))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("a read and write loop copies everything twice", RED),
            ("sending a file: sendfile", GREEN),
            ("socket to socket: splice", BLUE),
            ("your own big data: MSG_ZEROCOPY, but measure it", PURPLE))], buff=0.25)
        n = T("Next: net 10, io_uring for networking", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        for i in range(5):
            self.L(i, *([up(g[i - 1])] if i else []))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
