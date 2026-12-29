"""net08 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3); shortened panels say so in their head. Code panels
are excerpts read from demo/nodelay.c, or marked hand-written."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
NODE = Path("demo/nodelay.c").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def cmd(c):
    """The command c of demo/out.txt, plus its output."""
    k = OUT.index("$ " + c)
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l == "" or l.startswith("$ "):
            break
        res.append(l)
    return res


def src(first, last, dedent=0):
    """Lines of nodelay.c from the one containing first to the next one containing last."""
    a = next(i for i, l in enumerate(NODE) if first in l)
    b = next(i for i in range(a, len(NODE)) if last in NODE[i])
    return [l[dedent:] for l in NODE[a:b + 1]]


def c_(lines, size=22, head="demo/nodelay.c (excerpt)"):
    return code(lines, size, head=head, language="c")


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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  08", 20, BLUE, weight="BOLD")
        big = T("Socket options that matter", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b = box("client", 3.0, 1.1, YELLOW, size=26), box("server", 3.0, 1.1, PURPLE, size=26)
        r = row(a, b, buff=3.6)
        n = T("41 ms", 48, RED, weight="BOLD")
        fit(stack(kick, big, bar, r, n, buff=0.5), top=3.3)
        d = UP * 0.25
        a1 = Arrow(a.get_right() + d, b.get_left() + d, buff=0.1, color=YELLOW, stroke_width=4)
        a2 = Arrow(b.get_left() - d, a.get_right() - d, buff=0.1, color=PURPLE, stroke_width=4)
        l1 = T("20 bytes", 20, YELLOW).next_to(a1, UP, buff=0.08)
        l2 = T("1 byte", 20, PURPLE).next_to(a2, DOWN, buff=0.08)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, [FadeIn(a), FadeIn(b)], [GrowArrow(a1), FadeIn(l1)])
        self.L(2, [GrowArrow(a2), FadeIn(l2)])
        self.L(3)
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, GrowFromEdge(bar, LEFT))
        self.L(9)


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("Write, write, read")
        l = src("if (write(s, hdr", "read_full(s, &rep", 8)
        l = [x.strip() for x in l]
        c = c_(l, 23)
        i = next(k for k, x in enumerate(l) if "read_full" in x)
        rq = row(box("header", 3.0, 0.9, YELLOW, size=24, sub="10 bytes"), box("body", 3.0, 0.9, GREEN, size=24, sub="10 bytes"), buff=0.1)
        s = box("server: wait for 20 bytes, then answer with 1", 8.6, 0.9, PURPLE, size=23)
        fit(stack(rq, c, s, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(rq[0]), FadeIn(rq[1])])
        self.L(2, FadeIn(c), Create(h := hl(c.lines[0], YELLOW)))
        self.L(3, Transform(h, hl(c.lines[1], GREEN)))
        self.L(4, Transform(h, hl(c.lines[i], BLUE)))
        self.L(5, FadeOut(h))
        self.L(6, FadeIn(s))
        self.L(7)
        self.L(8)


class Slow(Sec):
    SID = "slow"

    def body(self):
        t = title("Twenty rounds")
        p = tm(cmd("./nodelay nagle 20"), 24)
        n = chip("always about 40 ms: that smells like a timer", YELLOW, 25)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3, Create(h := hl(p.lines[2], RED)))
        self.L(4, show(p, 3, 5))
        self.L(5, show(p, 5, 7))
        self.L(6, Transform(h, hl(VGroup(*p.lines[2:6]), RED)))
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Nagle(Sec):
    SID = "nagle"

    def body(self):
        t = title("The courier with a rule")
        a = box("you", 2.2, 1.1, YELLOW, size=26)
        b = box("post office", 2.8, 1.1, PURPLE, size=26)
        road = row(a, b, buff=6.6).move_to([0, 1.5, 0])
        way = Line(a.get_right() + RIGHT * 0.15, b.get_left() + LEFT * 0.15, color=DIM, stroke_width=3)
        bag = box(" ", 3.4, 1.0, DIM).move_to([a.get_x() + 0.6, -0.35, 0])
        bl = T("the bag", 20, DIM).next_to(bag, DOWN, buff=0.12)

        def note():
            return box("note", 1.0, 0.5, GREEN, size=17)
        n1 = note().move_to([-1.6, 1.5, 0])
        n2 = note().move_to(bag.get_center() + LEFT * 0.6)
        n3 = note().move_to(bag.get_center() + RIGHT * 0.6)
        nm = chip("Nagle's algorithm: on by default", BLUE, 26).move_to([0, -1.95, 0])
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(b), Create(way)])
        self.L(2, FadeIn(n1))
        self.L(3)
        self.L(4, [FadeIn(bag), FadeIn(bl)], [FadeIn(n2), FadeIn(n3)])
        self.L(5, FadeOut(n1), [n2.animate.move_to([-0.6, 1.5, 0]), n3.animate.move_to([0.6, 1.5, 0])])
        self.L(6)
        self.L(7, up(nm))
        self.L(8)
        self.L(9)


class Delack(Sec):
    SID = "delack"

    def body(self):
        t = title("The receiver waits a little, too")
        s, r = box("sender", 2.8, 1.1, YELLOW, size=26), box("receiver", 2.8, 1.1, PURPLE, size=26)
        g = row(s, r, buff=4.6)
        w = Rectangle(width=6.4, height=0.55, color=RED, stroke_width=2, fill_color=RED, fill_opacity=0.3)
        wl = T("wait: at least 40 ms on Linux", 22, FG)
        n = chip("delayed ACK", BLUE, 28)
        fit(stack(g, w, n, buff=0.8))
        wl.move_to(w)
        d = UP * 0.25
        a1 = Arrow(s.get_right() + d, r.get_left() + d, buff=0.1, color=GREEN, stroke_width=4)
        a2 = Arrow(r.get_left() - d, s.get_right() - d, buff=0.1, color=BLUE, stroke_width=4)
        l1 = T("data", 20, GREEN).next_to(a1, UP, buff=0.08)
        l2 = T("ACK: got it", 20, BLUE).next_to(a2, DOWN, buff=0.08)
        self.add(t)
        self.L(0, [FadeIn(s), FadeIn(r)])
        self.L(1, [GrowArrow(a1), FadeIn(l1)])
        self.L(2, [GrowArrow(a2), FadeIn(l2)])
        self.L(3)
        self.L(4, [a2.animate.set_opacity(0.3), l2.animate.set_opacity(0.3)])
        self.L(5)
        self.L(6, GrowFromEdge(w, LEFT), FadeIn(wl))
        self.L(7)
        self.L(8, up(n))


class Timeline(Sec):
    SID = "timeline"

    def body(self):
        t = title("One round, slowly")
        cx, sx, y0, y1 = -3.0, 3.0, 2.1, -2.3
        cl = T("client", 24, YELLOW).move_to([cx, y0 + 0.28, 0])
        sl = T("server", 24, PURPLE).move_to([sx, y0 + 0.28, 0])
        lc = Line([cx, y0, 0], [cx, y1, 0], color=DIM)
        ls = Line([sx, y0, 0], [sx, y1, 0], color=DIM)

        def msg(y, color, label, rev=False):
            a, b = ([sx, y, 0], [cx, y - 0.3, 0]) if rev else ([cx, y, 0], [sx, y - 0.3, 0])
            ar = Arrow(a, b, buff=0, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.04)
            return ar, T(label, 20, color).move_to(ar.get_center() + UP * 0.3)

        h, hlb = msg(1.65, GREEN, "header")
        ack, alb = msg(-0.55, BLUE, "ACK", rev=True)
        bd, blb = msg(-1.2, GREEN, "body")
        rp, rlb = msg(-1.8, PURPLE, "answer", rev=True)
        held = T("body: in the bag", 21, YELLOW).move_to([cx - 0.25, 0.95, 0], aligned_edge=RIGHT)
        n10 = T("10 of 20 bytes", 21, PURPLE).move_to([sx + 0.45, 0.95, 0], aligned_edge=LEFT)
        nack = T("ACK: later", 21, BLUE).move_to([sx + 0.45, 0.45, 0], aligned_edge=LEFT)
        gap = Line([sx + 0.2, 1.3, 0], [sx + 0.2, -0.5, 0], color=RED, stroke_width=7)
        gl = T("40 ms", 26, RED, weight="BOLD").move_to([sx + 0.45, -0.15, 0], aligned_edge=LEFT)
        self.add(t)
        self.L(0, [FadeIn(cl), FadeIn(sl), Create(lc), Create(ls)])
        self.L(1, GrowArrow(h), FadeIn(hlb))
        self.L(2, up(held))
        self.L(3)
        self.L(4, Indicate(held, color=YELLOW))
        self.L(5, up(n10))
        self.L(6)
        self.L(7, up(nack))
        self.L(8, Create(gap))
        self.L(9, FadeIn(gl))
        self.L(10, [GrowArrow(ack), FadeIn(alb)])
        self.L(11, [GrowArrow(bd), FadeIn(blb)], [GrowArrow(rp), FadeIn(rlb)])


C_STRACE = "strace -T -e trace=write,read ./nodelay nagle 3 2>&1 | grep -E '^(write|read)\\(4'"


class Strace(Sec):
    SID = "strace"

    def body(self):
        t = title("Where does the time show up?")
        o = cmd(C_STRACE)
        p = tm(["$ strace -T ./nodelay nagle 3"] + o[4:7], 21, ENV + "  # command and output shortened: one round")
        n = chip("a read that takes 40 ms: think of the two waits", YELLOW, 25)
        fit(stack(p, n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1, 3), Create(h := hl(VGroup(*p.lines[1:3]), GREEN)))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, show(p, 3), Transform(h, hl(p.lines[3], RED)))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10, up(n))


def avg(mode):
    return cmd(f"./nodelay {mode} 20")[-1]


class FixOne(Sec):
    SID = "fix_one"

    def body(self):
        t = title("Fix one: send it in one piece")
        rq = row(box("header", 2.6, 0.8, YELLOW, size=22), box("body", 2.6, 0.8, GREEN, size=22), buff=0.9)
        l = [x.strip() for x in src("struct iovec v[2]", "if (writev")]
        c = c_(l, 23)
        p = tm(["$ ./nodelay nagle 20", avg("nagle"), "$ ./nodelay writev 20", avg("writev")], 21, SHORT)
        fit(stack(rq, c, p, buff=0.3))
        d = (rq[1].get_left()[0] - rq[0].get_right()[0] - 0.05) / 2
        hide(p, 0)
        self.add(t)
        self.L(0, [FadeIn(rq[0]), FadeIn(rq[1])])
        self.L(1, [rq[0].animate.shift(RIGHT * d), rq[1].animate.shift(LEFT * d)])
        self.L(2)
        self.L(3, FadeIn(c), Create(h := hl(c.lines[1], GREEN)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7, FadeIn(p), show(p, 0, 2))
        self.L(8, show(p, 2, 4), Create(hl(p.lines[3], GREEN)))
        self.L(9)


class FixTwo(Sec):
    SID = "fix_two"

    def body(self):
        t = title("Fix two: TCP_NODELAY")
        c = c_([x.strip() for x in src("int one = 1", "TCP_NODELAY")], 22)
        p = tm(["$ ./nodelay nodelay 20", avg("nodelay")], 22, SHORT)
        n = row(chip("one piece: 1 packet", GREEN, 23), chip("two writes: 2 packets", YELLOW, 23), buff=0.7)
        fit(stack(c, p, n, buff=0.65))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(2)
        self.L(3)
        self.L(4, FadeOut(h), FadeIn(p), Create(hl(p.lines[1], GREEN)))
        self.L(5)
        self.L(6, up(n))
        self.L(7, Indicate(n[1], color=YELLOW))


class Both(Sec):
    SID = "both"

    def body(self):
        t = title("Which one? Often, both")
        a = box("send the whole message at once", 8.4, 1.0, GREEN, size=26)
        b = box("quick answers matter: TCP_NODELAY too", 8.4, 1.0, BLUE, size=26)
        n = T("you decide when a message is ready, not a timer", 25, YELLOW)
        fit(stack(a, b, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, up(a))
        self.L(2, up(b))
        self.L(3)
        self.L(4, FadeIn(n))
        self.L(5)
        self.L(6)
        self.L(7)


class Restart(Sec):
    SID = "restart"

    def body(self):
        t = title("Stop the server, start it again")
        e = chip("bind: Address already in use", RED, 28)
        old = box("old server", 3.4, 1.1, DIM, size=24)
        tb = box("old connection", 3.8, 1.1, YELLOW, size=24, sub="TIME_WAIT", subsize=18)
        new = box("new server", 3.4, 1.1, GREEN, size=24)
        r = row(old, tb, new, buff=0.8)
        n = T("the guests have left, the table isn't cleared yet", 25, YELLOW)
        fit(stack(e, r, n, buff=0.8))
        sub = tb[1][1]
        tb[1].remove(sub)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(old), [old.animate.set_opacity(0.3), FadeIn(new)])
        self.L(2, up(e))
        self.L(3)
        self.L(4, FadeIn(tb))
        self.L(5, Indicate(tb, color=YELLOW))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(n))
        self.L(9, FadeIn(sub))


def restart(k):
    """The listen lines of one ./reuse restart run (the ss lines are left out)."""
    o = cmd(f"./reuse restart {k}")
    return [l for l in o if not l.startswith(("Recv-Q", "0 "))]


class Reuse(Sec):
    SID = "reuse"

    def body(self):
        t = title("SO_REUSEADDR")
        a, b = restart(0), restart(1)
        assert "already in use" in a[-1] and b[-1].endswith("ok")
        p, q = tm(a, 20, SHORT), tm(b, 20, SHORT)
        fit(stack(p, q, buff=0.2, aligned_edge=LEFT))
        hide(p, 1)
        hide(q, 1)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p), show(p, 1, len(a) - 1))
        self.L(3, show(p, len(a) - 1), Create(hl(p.lines[len(a) - 1], RED)))
        self.L(4)
        self.L(5)
        self.L(6, Create(h := hl(p.lines[2], YELLOW)))
        self.L(7)
        self.L(8, FadeOut(h), FadeIn(q), [show(q, 1, 3), Create(h2 := hl(q.lines[2], GREEN))])
        self.L(9, FadeOut(h2), [show(q, 3, len(b)), Create(hl(q.lines[len(b) - 1], GREEN))])
        self.L(10)


class Always(Sec):
    SID = "always"

    def body(self):
        t = title("Every server, every start")
        c = c_(["int one = 1;",
                "setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);",
                "bind(ls, ...);",
                "listen(ls, ...);"], 22, head="example (hand-written)")
        a = chip("two servers on one port: still not allowed", BLUE, 24)
        b = chip("leftovers of old connections: ignored", GREEN, 24)
        fit(stack(c, a, b, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(VGroup(*c.lines[0:2]), GREEN)))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(a))
        self.L(6, up(b))
        self.L(7)
        self.L(8, Indicate(h, color=GREEN))


class Reuseport(Sec):
    SID = "reuseport"

    def body(self):
        t = title("SO_REUSEPORT: sharing a port")
        p = tm(cmd("./reuse port"), 21)
        port = box("one port", 2.4, 0.9, YELLOW, size=22)
        ws = stack(*[box(f"worker {i}", 2.4, 0.75, PURPLE, size=21) for i in (1, 2)], buff=0.25)
        dia = row(port, ws, buff=2.0)
        n = row(chip("REUSEADDR: restart", GREEN, 23), chip("REUSEPORT: share", PURPLE, 23), buff=0.6)
        fit(stack(p, dia, n, buff=0.35))
        ar = VGroup(*[Arrow(port.get_right(), w.get_left(), buff=0.1, color=DIM, stroke_width=3) for w in ws])
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, show(p, 1, 3), Create(h := hl(p.lines[2], RED)))
        self.L(4, [show(p, 3, 5), Transform(h, hl(VGroup(*p.lines[3:5]), GREEN))])
        self.L(5, FadeIn(port), [FadeIn(ws), *[GrowArrow(x) for x in ar]])
        self.L(6)
        self.L(7, up(n[0]))
        self.L(8, up(n[1]))


class Buffers(Sec):
    SID = "buffers"

    def body(self):
        t = title("Asking for a bigger buffer")
        o = cmd("./sockopts")
        p = tm([o[0], next(l for l in o if "1000000" in l)], 24, SHORT)
        full = Rectangle(width=10.0, height=0.6, color=DIM, stroke_width=2)
        got = Rectangle(width=10.0 * 0.425984, height=0.6, color=BLUE, fill_color=BLUE, fill_opacity=0.5, stroke_width=0)
        got.align_to(full, LEFT)
        e = T("asked for: 1,000,000 bytes", 22, DIM)
        n = chip("a wish, not an order", YELLOW, 27)
        fit(stack(p, e, VGroup(full, got), n, buff=0.5))
        g1 = T("got", 21, FG).move_to(got)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, FadeIn(e), Create(full))
        self.L(4, show(p, 1), [GrowFromEdge(got, LEFT), FadeIn(g1)])
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Autotune(Sec):
    SID = "autotune"

    def body(self):
        t = title("Linux grows it for you")
        k = 9.5 / 4416320
        a = Rectangle(width=131072 * k, height=0.7, color=GREEN, fill_color=GREEN, fill_opacity=0.5, stroke_width=1)
        b = Rectangle(width=9.5, height=0.7, color=GREEN, fill_color=GREEN, fill_opacity=0.5, stroke_width=1)
        d = Rectangle(width=425984 * k, height=0.7, color=RED, fill_color=RED, fill_opacity=0.5, stroke_width=1)
        la = T("left alone: grows when needed", 23, GREEN)
        ld = T("our own size: stuck", 23, RED)
        n = chip("don't touch it, unless you've measured a problem", YELLOW, 25)
        fit(stack(la, b, ld, d, n, buff=0.4))
        for m in (la, ld, d, a):
            m.align_to(b, LEFT)
        a.set_y(b.get_y())
        vb = T("up to 4.4 million bytes", 22, FG).move_to(b)
        vd = T("about 0.4 million bytes", 22, FG).next_to(d, RIGHT, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(la), FadeIn(a))
        self.L(2, Transform(a, b, run_time=2.0))
        self.L(3, FadeIn(vb))
        self.L(4, FadeIn(ld), GrowFromEdge(d, LEFT))
        self.L(5, FadeIn(vd))
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("write, write, read: two waits, 40 ms", RED),
            ("send one piece, and TCP_NODELAY for speed", GREEN),
            ("SO_REUSEADDR on every start", BLUE),
            ("leave the buffer sizes to the kernel", YELLOW))], buff=0.25)
        n = T("Next: net 09, sending a file without copying it", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6)
        self.L(7, up(n))
