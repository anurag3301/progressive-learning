"""linux02 scenes. Terminal text comes from demo/out.txt (the real run of demo/run.sh on WSL2 Ubuntu
24.04, kernel 6.18, gcc 13.3, strace 6.8). Shortened output and simplified code say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, gcc 13.3)"
SHORT = ENV + "  # shortened"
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


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def c_(lines, size=22, head=""):
    return code(lines, size, head=head, language="c")


def hook(n, c=BLUE, w=1.0, h=0.75):
    """One slot of the descriptor table."""
    return box(str(n), w, h, c, size=28)


def mark(cs, i, c=YELLOW, s="bookmark"):
    """A bookmark under the letters cs, before letter i (i = len(cs): after the last one)."""
    x = cs[i].get_left()[0] if i < len(cs) else cs[-1].get_right()[0]
    ln = Line([x, cs.get_top()[1] + 0.15, 0], [x, cs.get_bottom()[1] - 0.25, 0], color=c, stroke_width=7)
    return VGroup(ln, T(s, 18, c).next_to(ln, DOWN, buff=0.08))


def letters(s, y=0.0, x=0.0, c=BLUE):
    return cells(list(s), w=0.95, h=0.85, color=c, size=32).move_to([x, y, 0])


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  02", 20, BLUE, weight="BOLD")
        big = T("File descriptors", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = c_(['write(1, "Hello, syscalls!\\n", 17)'], 26, "from the last video")
        one = T("1", 84, YELLOW, weight="BOLD")
        q = T("the screen?", 28, DIM)
        fit(stack(kick, big, bar, c, row(one, q, buff=0.7), buff=0.45), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, GrowFromEdge(bar, LEFT), FadeIn(c))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(one))
        self.L(5)
        self.L(6, FadeIn(q))
        self.L(7)
        self.L(8, Indicate(one, color=YELLOW))
        self.L(9)


class Ticket(Sec):
    SID = "ticket"

    def body(self):
        t = title("A ticket for your coat")
        a = box("you", 2.8, 1.3, BLUE, size=26)
        k = box("ticket 3", 2.6, 1.0, YELLOW, size=26)
        b = box("your coat", 3.2, 1.3, GREEN, size=26, sub="hangs in the back", subsize=17)
        r1 = row(a, k, b, buff=1.3)
        p = box("your program", 2.8, 1.3, BLUE, size=22)
        n = box("3", 2.6, 1.0, YELLOW, size=32)
        f = box("open file", 3.2, 1.3, GREEN, size=26, sub="kept by the kernel", subsize=17)
        r2 = row(p, n, f, buff=1.3)
        lab = T("a file descriptor", 26, YELLOW)
        fit(stack(r1, r2, lab, buff=0.6))
        e1 = arrow(k, b, how="right")
        e2 = arrow(n, f, how="right")
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1)
        self.L(2, FadeIn(k))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, GrowArrow(e1))
        self.L(7, FadeIn(p))
        self.L(8, FadeIn(f), [FadeIn(n), GrowArrow(e2)])
        self.L(9)
        self.L(10, up(lab))
        self.L(11)
        self.L(12)


class Three(Sec):
    SID = "three"

    def body(self):
        t = title("Three hooks are already taken")
        rows = [row(hook(i, c), T(s, 28, FG), buff=0.6) for i, s, c in
                ((0, "where input comes from", BLUE), (1, "where output goes", GREEN), (2, "error messages", RED))]
        g = stack(*rows, buff=0.35, aligned_edge=LEFT)
        w = row(*[chip(s, YELLOW, 23) for s in ("the screen", "a file", "a network connection")], buff=0.4)
        fit(stack(g, w, buff=0.8))
        self.add(t)
        self.L(0, [FadeIn(r[0]) for r in rows])
        self.L(1)
        for i in range(3):
            self.L(i + 2, FadeIn(rows[i][1]))
        self.L(5)
        self.L(6)
        self.L(7, Create(h := hl(rows[1], GREEN, buff=0.12)))
        self.L(8, up(w))
        self.L(9)
        self.L(10, FadeOut(h))
        self.L(11)


class Lowest(Sec):
    SID = "lowest"

    def body(self):
        t = title("The lowest free number")
        hs = row(*[hook(i, DIM if i < 3 else BLUE, 1.6, 1.0) for i in range(5)], buff=0.35)
        p = tm(["$ ./fdtable", "a.txt -> fd 3, b.txt -> fd 4", "closed 3, c.txt -> fd 3 (the lowest free slot)"], 23, SHORT)
        gap = Rectangle(width=1, height=0.8).set_opacity(0)
        fit(stack(hs, gap, p, buff=0.3))
        hide(p)
        f = {k: chip(s, c, 22).next_to(hs[i], DOWN, buff=0.25) for k, s, i, c in
             (("a", "a.txt", 3, YELLOW), ("b", "b.txt", 4, GREEN), ("c", "c.txt", 3, PURPLE))}
        self.add(t)
        self.L(0, FadeIn(hs), FadeIn(p))
        self.L(1, FadeIn(f["a"]))
        self.L(2)
        self.L(3, FadeIn(f["b"]), show(p, 1))
        self.L(4, FadeOut(f["a"]))
        self.L(5)
        self.L(6)
        self.L(7, Indicate(hs[3], color=YELLOW))
        self.L(8, [FadeIn(f["c"]), show(p, 2)])
        self.L(9, Create(h := hl(p.lines[2])))
        self.L(10)
        self.L(11, FadeOut(h))


class Bookmark(Sec):
    SID = "bookmark"

    def body(self):
        t = title("An open book, with a bookmark")
        h = hook(3, BLUE, 1.2, 1.0)
        b = box("open file", 3.4, 1.0, GREEN, size=26)
        f = box("the file", 3.0, 1.0, DIM, size=26, sub="on the disk", subsize=17)
        r = row(h, b, f, buff=1.2).move_to([0, 1.7, 0])
        a1, a2 = arrow(h, b, how="right"), arrow(b, f, how="right")
        cs = letters("AAAA    ", -0.2)
        for i in range(4):
            cs[i][1].set_opacity(0)
        m = mark(cs, 0)
        m4 = mark(cs, 4)
        q = T("two numbers: one bookmark, or two?", 28, YELLOW).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(h))
        self.L(1, FadeIn(f))
        self.L(2)
        self.L(3, FadeIn(b), [GrowArrow(a1), GrowArrow(a2)])
        self.L(4, FadeIn(cs), FadeIn(m))
        self.L(5, [cs[i][1].animate.set_opacity(1) for i in range(4)], Transform(m, m4))
        self.L(6, Indicate(m, color=YELLOW))
        self.L(7)
        self.L(8, up(q))
        self.L(9)
        self.L(10)


def floor(p):
    """Put a panel right above the subtitle zone."""
    return p.shift(UP * (BOT - p.get_bottom()[1]))


def pair(n1, n2, y=1.75):
    return VGroup(hook(n1, BLUE, 1.2, 0.8).move_to([-2.4, y, 0]), hook(n2, GREEN, 1.2, 0.8).move_to([2.4, y, 0]))


class TwoOpens(Sec):
    SID = "two_opens"

    def body(self):
        t = title("Open the same file twice")
        h = pair(3, 4)
        a, b = letters("AAAA", 0.5), letters("BBAA", 0.5)
        for i in (0, 1):
            b[i][0].set_stroke(GREEN)
        p = tm(["$ ./offsets", "open twice: fd 3 at offset 4, fd 4 at offset 2", '  two.txt contains "BBAA"'], 22, SHORT)
        floor(p)
        hide(p)
        m1 = Line([a[-1].get_right()[0], 1.15, 0], [a[-1].get_right()[0], -0.15, 0], color=BLUE, stroke_width=8)
        m2 = Line([a[2].get_left()[0], 1.15, 0], [a[2].get_left()[0], -0.15, 0], color=GREEN, stroke_width=8)
        m0 = Line([a[0].get_left()[0], 1.15, 0], [a[0].get_left()[0], -0.15, 0], color=GREEN, stroke_width=8)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(h[0]), FadeIn(h[1]))
        self.L(2, FadeIn(a), Create(m1))
        self.L(3, Indicate(h[1], color=GREEN))
        self.L(4)
        self.L(5)
        self.L(6, [FadeIn(p), show(p, 1, 3)])
        self.L(7, [FadeOut(a[0]), FadeOut(a[1]), FadeIn(b[0]), FadeIn(b[1])], Create(m2))
        self.L(8, Indicate(m1, color=YELLOW), Indicate(m2, color=YELLOW))
        self.L(9)
        self.L(10, Transform(m2, m0))
        self.L(11)


class Dup(Sec):
    SID = "dup"

    def body(self):
        t = title("dup: a second ticket")
        h = pair(5, 6, 1.9)
        bk = box("one open file", 4.2, 0.8, YELLOW, size=24).move_to([0, 0.85, 0])
        e = [Line(h[0].get_bottom(), bk.get_corner(UP + LEFT) + RIGHT * 0.6, color=DIM, stroke_width=4),
             Line(h[1].get_bottom(), bk.get_corner(UP + RIGHT) + LEFT * 0.6, color=DIM, stroke_width=4)]
        cs = letters("AAAABB", -0.25)
        for i in (4, 5):
            cs[i][0].set_stroke(GREEN)

        def bm(i):
            x = cs[i].get_left()[0] if i < 6 else cs[5].get_right()[0]
            return Line([x, 0.35, 0], [x, -0.85, 0], color=YELLOW, stroke_width=8)
        m = bm(0)
        p = tm(['dup:        fd 5 at offset 6, fd 6 at offset 6'], 20, SHORT)
        floor(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(bk), [FadeIn(h[0]), Create(e[0])])
        self.L(2, FadeIn(h[1]), Create(e[1]))
        self.L(3)
        self.L(4, Create(m))
        self.L(5)
        self.L(6, FadeIn(cs[:4]))
        self.L(7, Transform(m, bm(4)))
        self.L(8, FadeIn(cs[4:]), Transform(m, bm(6)))
        self.L(9, FadeIn(p, run_time=0.8))
        self.L(10)


class Fork(Sec):
    SID = "fork"

    def body(self):
        t = title("fork: the tickets are copied")
        a = box("parent", 3.0, 1.0, BLUE, size=26).move_to([-3.4, 1.85, 0])
        b = box("child", 3.0, 1.0, GREEN, size=26).move_to([3.4, 1.85, 0])
        bk = box("one open file", 4.4, 0.85, YELLOW, size=24, sub="one bookmark", subsize=16).move_to([0, 0.6, 0])
        e1 = Line(a.get_bottom(), bk.get_corner(UP + LEFT) + RIGHT * 0.5, color=DIM, stroke_width=4)
        e2 = Line(b.get_bottom(), bk.get_corner(UP + RIGHT) + LEFT * 0.5, color=DIM, stroke_width=4)
        cp = Line(a.get_right(), b.get_left(), color=GREEN, stroke_width=4).add_tip(tip_length=0.2)
        w = row(box("child ", 2.4, 0.8, GREEN, size=26), box("parent", 2.4, 0.8, BLUE, size=26), buff=0)
        w.move_to([0, -0.4, 0])
        p = tm(['  fork.txt contains "child parent"'], 21, SHORT)
        floor(p)
        self.add(t, a, bk, e1)
        self.L(0)
        self.L(1, [Create(cp), FadeIn(b)])
        self.L(2)
        self.L(3, Create(e2))
        self.L(4)
        self.L(5, Indicate(bk, color=YELLOW))
        self.L(6)
        self.L(7, FadeIn(w[0]))
        self.L(8, FadeIn(w[1]))
        self.L(9, FadeIn(p))
        self.L(10, Create(hl(p.lines[0], GREEN)))


class Append(Sec):
    SID = "append"

    def body(self):
        t = title("Always write at the end")
        r = row(box("program A", 3.0, 0.8, BLUE, size=24), box("program B", 3.0, 0.8, GREEN, size=24), buff=1.6)
        f = chip("O_APPEND", YELLOW, 28)
        cs = letters("AAAABB")
        for i in (4, 5):
            cs[i][0].set_stroke(GREEN)
        p = tm(["O_APPEND:   fd 9 at offset 4, fd 10 at offset 6", '  log.txt contains "AAAABB"'], 21, SHORT)
        fit(stack(r, f, cs, p, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(f))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10, FadeIn(cs[:4]))
        self.L(11, FadeIn(cs[4:]), FadeIn(p))
        self.L(12, Indicate(f, color=YELLOW))


def redirected():
    """The rack of the shell: hook 1, its old target and the file."""
    h = hook(1, YELLOW, 1.4, 1.1).move_to([-3.6, 0, 0])
    s = box("the screen", 3.4, 0.9, BLUE, size=24).move_to([2.6, 0.8, 0])
    f = box("out.txt", 3.4, 0.9, GREEN, size=24).move_to([2.6, -0.8, 0])
    e1 = Line(h.get_right() + RIGHT * 0.1, s.get_left() + LEFT * 0.1, color=BLUE, stroke_width=5).add_tip(tip_length=0.2)
    e2 = Line(h.get_right() + RIGHT * 0.1, f.get_left() + LEFT * 0.1, color=GREEN, stroke_width=5).add_tip(tip_length=0.2)
    return VGroup(h, s, f, e1, e2)


class ArrowScene(Sec):
    SID = "arrow"

    def body(self):
        t = title("What does the arrow do?")
        p = tm(["$ echo hi > out.txt"], 32)
        p.move_to([0, 1.6, 0])
        g = redirected().shift(DOWN * 1.1)
        h, s, f, e1, e2 = g
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, FadeIn(f))
        self.L(3)
        self.L(4, FadeIn(h), [FadeIn(s), Create(e1)])
        self.L(5)
        self.L(6, FadeOut(e1), Create(e2))
        self.L(7)


class Redirect(Sec):
    SID = "redirect"

    def body(self):
        t = title("The shell swaps the hook")
        p = tm(["$ strace ... sh -c 'echo hi > out.txt'",
                'openat(AT_FDCWD, "out.txt", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 3',
                "dup2(3, 1)                              = 1",
                'write(1, "hi\\n", 3)                     = 3',
                "dup2(10, 1)                             = 1"], 21, SHORT)
        g = redirected().scale(0.8)
        fit(stack(p, g, buff=0.45))
        h, s, f, e1, e2 = g
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), [FadeIn(h), FadeIn(s), FadeIn(e1)])
        self.L(1)
        self.L(2, show(p, 1), FadeIn(f))
        self.L(3)
        self.L(4, show(p, 2))
        self.L(5)
        self.L(6, Create(b := hl(p.lines[2])))
        self.L(7, FadeOut(e1), Create(e2))
        self.L(8)
        self.L(9, FadeOut(b), show(p, 3))
        self.L(10, Indicate(f, color=GREEN))
        self.L(11, show(p, 4), [FadeOut(e2), FadeIn(e1)])
        self.L(12)
        self.L(13)


class Cloexec(Sec):
    SID = "cloexec"

    def body(self):
        t = title("Who gets my tickets?")
        a = box("server", 3.0, 1.0, BLUE, size=26)
        b = box("helper", 3.0, 1.0, YELLOW, size=26)
        ta = stack(*[chip(s, BLUE, 21) for s in ("log file", "customer data", "connection")], buff=0.18)
        tb = stack(*[chip(s, RED, 21) for s in ("log file", "customer data", "connection")], buff=0.18)
        r = row(stack(a, ta, buff=0.35), stack(b, tb, buff=0.35), buff=3.6)
        f = chip("O_CLOEXEC: don't pass it on", GREEN, 26)
        fit(stack(r, f, buff=0.55))
        e = arrow(a, b, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(a), FadeIn(ta))
        self.L(4)
        self.L(5, [GrowArrow(e), FadeIn(b)], FadeIn(tb))
        self.L(6)
        self.L(7, Indicate(tb, color=RED))
        self.L(8, tb.animate.set_opacity(0.15))
        self.L(9, up(f))
        self.L(10)


class ShortRead(Sec):
    SID = "short_read"

    def body(self):
        t = title("You ask for a lot, and get a little")
        a = chip("10 characters", GREEN, 24)
        pi = box("pipe", 4.0, 1.0, BLUE, size=26)
        b = chip("asks for 4096", YELLOW, 24)
        r = row(a, pi, b, buff=1.0)
        p = tm(["$ ./partial", "read(4096) from a pipe holding 10 bytes -> 10"], 24, SHORT)
        n = chip("the number you ask for is only a maximum", BLUE, 24)
        fit(stack(r, p, n, buff=0.65))
        e = [arrow(a, pi, how="right"), arrow(pi, b, how="right")]
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(pi))
        self.L(3)
        self.L(4, FadeIn(a), GrowArrow(e[0]))
        self.L(5, FadeIn(b))
        self.L(6, [FadeIn(p), show(p, 1)])
        self.L(7)
        self.L(8, GrowArrow(e[1]))
        self.L(9)
        self.L(10, up(n))
        self.L(11)


class ShortWrite(Sec):
    SID = "short_write"

    def body(self):
        t = title("A pipe can be full")
        full = Rectangle(width=10.0, height=0.8, color=DIM, stroke_width=3)
        got = Rectangle(width=6.5536, height=0.8, color=BLUE, fill_color=BLUE, fill_opacity=0.5, stroke_width=0)
        lab = T("100,000 characters to write", 24, DIM)
        p = tm(["write(100000) to an empty non-blocking pipe -> 65536"], 22, SHORT)
        n = chip("no error, only a smaller number", RED, 24)
        fit(stack(lab, full, p, n, buff=0.55))
        got.align_to(full, LEFT).set_y(full.get_y())
        g = T("written", 24, FG).move_to(got)
        x = T("not written", 24, RED).move_to([(got.get_right()[0] + full.get_right()[0]) / 2, full.get_y(), 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(lab), Create(full))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(p), [GrowFromEdge(got, LEFT), FadeIn(g)])
        self.L(6, FadeIn(x))
        self.L(7)
        self.L(8, up(n))
        self.L(9, Create(hl(p.lines[0])))
        self.L(10, Indicate(x, color=RED))
        self.L(11)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("Write until nothing is left")
        c = c_(["while (done < len) {", "    ssize_t n = write(fd, p + done, len - done);",
                "    if (n < 0) return -1;", "    done += n;", "}"], 23, "demo/partial.c, write_all() (simplified)")
        p = tm(["write_all(100000) -> 100000", "reader got 100000 bytes in total"], 23, SHORT)
        fit(stack(c, p, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[3])))
        self.L(3, Transform(h, hl(c.lines[1])))
        self.L(4, Transform(h, hl(c.lines[0])))
        self.L(5, FadeOut(h))
        self.L(6, FadeIn(p))
        self.L(7)
        self.L(8)
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.75, c, size=24) for s, c in (
            ("a descriptor is a number, like a ticket", BLUE),
            ("behind it: an open file with a bookmark", YELLOW),
            ("dup and fork share it, a second open doesn't", GREEN),
            ("the arrow only changes hook 1", PURPLE),
            ("read and write may do less: loop", RED))], buff=0.2)
        n = T("Next: linux 03, processes", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5)
        self.L(6, up(g[3]))
        self.L(7, up(g[4]))
        self.L(8, up(n))
        self.L(9)
