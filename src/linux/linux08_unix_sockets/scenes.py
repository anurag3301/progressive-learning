"""linux08 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3); shortened panels and simplified code say so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Rectangle,
    Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  08", 20, BLUE, weight="BOLD")
        big = T("Reading a file that has no name", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        f = box("the open file", 3.4, 1.1, YELLOW, size=24)
        a, b = box("my program", 3.0, 1.1, BLUE, size=24), box("another program", 3.2, 1.1, GREEN, size=24)
        r = row(a, f, b, buff=1.2)
        n = chip("Unix sockets", PURPLE, 28)
        fit(stack(kick, big, bar, r, n, buff=0.55), top=3.3)
        name = T("secret.txt", 22, YELLOW, mono=True).next_to(f, UP, buff=0.12)
        a1, a2 = arrow(a, f, how="right"), arrow(b, f, GREEN, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, [FadeIn(a), FadeIn(f), FadeIn(name), GrowArrow(a1)])
        self.L(2, FadeOut(name))
        self.L(3)
        self.L(4, [FadeIn(b), GrowArrow(a2)])
        self.L(5)
        self.L(6)
        self.L(7, GrowFromEdge(bar, LEFT))
        self.L(8, up(n))


class Intercom(Sec):
    SID = "intercom"

    def body(self):
        t = title("Phone or intercom?")
        a, b = box("program A", 3.0, 1.2, BLUE, size=24), box("program B", 3.0, 1.2, GREEN, size=24)
        r = row(a, b, buff=3.6)
        ph = chip("the phone: a network connection", DIM, 24)
        ic = chip("the intercom: a Unix socket", GREEN, 24)
        fit(stack(r, ph, ic, buff=0.65))
        house = Rectangle(width=r.width + 0.8, height=1.9, color=YELLOW, stroke_width=3).move_to(r)
        lab = T("one machine", 18, YELLOW).next_to(house, UP, buff=0.08)
        l1 = Line(a.get_right() + UP * 0.2 + RIGHT * 0.1, b.get_left() + UP * 0.2 + LEFT * 0.15, color=BLUE, stroke_width=5)
        l2 = Line(b.get_left() + DOWN * 0.2 + LEFT * 0.1, a.get_right() + DOWN * 0.2 + RIGHT * 0.15, color=GREEN, stroke_width=5)
        l1.add_tip(tip_length=0.2, tip_width=0.2)
        l2.add_tip(tip_length=0.2, tip_width=0.2)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b), Create(house), FadeIn(lab)])
        self.L(1, up(ph))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(ic))
        self.L(6)
        self.L(7, Create(l1), Create(l2))
        self.L(8, Indicate(lab, color=YELLOW))


class Address(Sec):
    SID = "address"

    def body(self):
        t = title("The address is a file name")
        net = box("network address", 5.0, 1.1, DIM, size=23, sub="an address and a port", subsize=18)
        c = box("client", 2.6, 1.1, BLUE, size=24)
        f = box("demo.sock", 3.4, 1.1, YELLOW, size=24)
        s = box("server", 2.6, 1.1, GREEN, size=24)
        r = row(c, f, s, buff=1.4)
        n = chip("a door bell: it marks the spot, nothing is stored", YELLOW, 23)
        fit(stack(net, r, n, buff=0.75))
        a1, a2 = arrow(c, f, BLUE, how="right"), arrow(s, f, GREEN, how="right")
        self.add(t)
        self.L(0)
        self.L(1, up(net))
        self.L(2, net.animate.set_opacity(0.35), FadeIn(f))
        self.L(3, [FadeIn(s), GrowArrow(a2)])
        self.L(4, [FadeIn(c), GrowArrow(a1)])
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("The server")
        l = ["strcpy(a.sun_path, \"demo.sock\");",
             "int s = socket(AF_UNIX, SOCK_STREAM, 0);",
             "bind(s, (struct sockaddr *)&a, sizeof a);",
             "listen(s, 8);",
             "int c = accept(s, NULL, NULL);"]
        c = code(l, 25, head="demo/pathsock.c  # shortened", language="c")
        n = chip("same steps as a network server, another address", GREEN, 24)
        fit(stack(c, n, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, Transform(h, hl(c.lines[2])))
        self.L(3, Transform(h, hl(VGroup(*c.lines[3:5]))))
        self.L(4)
        self.L(5, up(n))
        self.L(6, Transform(h, hl(c.lines[0], GREEN)))
        self.L(7)
        self.L(8, FadeOut(h))


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Ping and pong")
        o = cmd("./pathsock")
        p = tm([o[0]] + [x for x in o if "got" in x], 24, SHORT)
        q = tm(cmd("ls -l demo.sock"), 24)
        n = T("who may ring the bell?", 24, YELLOW)
        fit(stack(p, q, n, buff=0.5, aligned_edge=LEFT))
        n.set_x(0)
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(q))
        self.L(6, show(q, 1))
        self.L(7, Create(h := hl(q.lines[1][0], RED)))
        self.L(8)
        self.L(9, Transform(h, hl(q.lines[1][1:])))
        self.L(10, FadeIn(n))


class Stale(Sec):
    SID = "stale"

    def body(self):
        t = title("The second start")
        o = cmd("./pathsock", 1)
        p = tm([o[0], o[-1]], 25, SHORT)
        s = box("server", 3.0, 1.1, GREEN, size=24)
        f = box("demo.sock", 3.4, 1.1, YELLOW, size=24)
        r = row(s, f, buff=1.8)
        g1, g2 = T("gone", 22, DIM), T("still on the wall", 22, RED)
        fit(stack(p, r, buff=1.0))
        g1.next_to(s, DOWN, buff=0.2)
        g2.next_to(f, DOWN, buff=0.2)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2)
        self.L(3, Create(hl(p.lines[1], RED)))
        self.L(4, FadeIn(s))
        self.L(5, [s.animate.set_opacity(0.3), FadeIn(g1)], FadeIn(f))
        self.L(6, FadeIn(g2))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class StaleFix(Sec):
    SID = "stale_fix"

    def body(self):
        t = title("Take the old bell down first")
        l = ["unlink(\"demo.sock\");",
             "bind(s, (struct sockaddr *)&a, sizeof a);",
             "listen(s, 8);"]
        c = code(l, 27, head="example (hand-written)", language="c")
        n = chip("address already in use? look for a leftover file", YELLOW, 25)
        fit(stack(c, n, buff=0.9))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(c.lines[0], GREEN)))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, Transform(h, hl(c.lines[1])))
        self.L(7)
        self.L(8, FadeOut(h), up(n))
        self.L(9)


class Who(Sec):
    SID = "who"

    def body(self):
        t = title("Who's calling?")
        c = box("client", 2.8, 1.1, BLUE, size=24)
        s = box("server", 2.8, 1.1, GREEN, size=24)
        k = box("the kernel", 7.4, 1.2, YELLOW, size=26, sub="knows everybody in the house", subsize=18)
        fit(stack(row(c, s, buff=3.4), k, buff=1.35))
        ln = Line(c.get_right(), s.get_left(), color=DIM, stroke_width=4)
        x = s.get_x()
        q = Line([x - 0.25, s.get_bottom()[1] - 0.1, 0], [x - 0.25, k.get_top()[1] + 0.1, 0], color=GREEN, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2)
        a = Line([x + 0.25, k.get_top()[1] + 0.1, 0], [x + 0.25, s.get_bottom()[1] - 0.1, 0], color=YELLOW, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2)
        ql = T("who's this?", 21, GREEN).next_to(q, LEFT, buff=0.2)
        al = T("process, user", 21, YELLOW).next_to(a, RIGHT, buff=0.2)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, [FadeIn(c), FadeIn(s), Create(ln)])
        self.L(5, up(k))
        self.L(6, [Create(q), FadeIn(ql)])
        self.L(7, Create(a))
        self.L(8)
        self.L(9, FadeIn(al))


class WhoRun(Sec):
    SID = "who_run"

    def body(self):
        t = title("The kernel doesn't guess")
        o = cmd("./pathsock")
        l = next(x for x in o if "peer pid" in x)
        p = tm([o[0], l], 25, SHORT)
        pid = l.split("peer pid ")[1].split()[0]
        a = box("the kernel says", 4.4, 1.3, YELLOW, size=22, sub=pid, subsize=28)
        b = box("the real client", 4.4, 1.3, BLUE, size=22, sub=pid, subsize=28)
        n = chip("no password needed", GREEN, 25)
        fit(stack(p, row(a, b, buff=1.2), n, buff=0.6))
        eq = T("=", 44, GREEN).move_to([(a.get_right()[0] + b.get_left()[0]) / 2, a.get_y(), 0])
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, up(a))
        self.L(2, up(b))
        self.L(3, FadeIn(eq))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Number(Sec):
    SID = "number"

    def body(self):
        t = title("Can I just send the number?")
        a = box("my program", 4.6, 1.2, BLUE, size=24, sub="number 3", subsize=22)
        b = box("another program", 4.6, 1.2, GREEN, size=24, sub="number 3", subsize=22)
        ca, cb = box("my file", 3.4, 0.9, YELLOW, size=22), box("some other file", 3.4, 0.9, DIM, size=22)
        n = chip("a coat ticket only works in its own theater", YELLOW, 24)
        g = row(stack(a, ca, buff=0.8), stack(b, cb, buff=0.8), buff=1.6)
        fit(stack(g, n, buff=0.6))
        aa, ab = arrow(a, ca, how="down"), arrow(b, cb, how="down")
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(ca), GrowArrow(aa)])
        self.L(2, Indicate(a[1][1], color=YELLOW))
        self.L(3, FadeIn(b))
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7, Indicate(ca, color=YELLOW))
        self.L(8, [FadeIn(cb), GrowArrow(ab)])
        self.L(9)
        self.L(10)


def shared():
    """Two programs, two tickets, one open file."""
    a = box("sender", 3.6, 1.2, BLUE, size=24, sub="ticket 3", subsize=21)
    b = box("visitor", 3.6, 1.2, GREEN, size=24, sub="ticket 4", subsize=21)
    f = box("one open file", 5.0, 1.2, YELLOW, size=25, sub="and one bookmark", subsize=19)
    fit(stack(row(a, b, buff=2.8), f, buff=1.4))
    return a, b, f


class Handover(Sec):
    SID = "handover"

    def body(self):
        t = title("The kernel makes a new ticket")
        a, b, f = shared()
        a1, a2 = arrow(a, f, BLUE, how="down"), arrow(b, f, GREEN, how="down")
        f[1][1].set_opacity(0)
        tk = b[1][1]
        b[1].remove(tk)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(f), GrowArrow(a1)])
        self.L(1, FadeIn(b))
        self.L(2)
        self.L(3, TransformFromCopy(a[1][1], tk), GrowArrow(a2))
        self.L(4)
        self.L(5)
        self.L(6, Indicate(tk, color=GREEN))
        self.L(7, Indicate(f[0], color=YELLOW))
        self.L(8, f[1][1].animate.set_opacity(1))
        self.L(9)


class Plan(Sec):
    SID = "plan"

    def body(self):
        t = title("The plan")
        lines = ["line 1: opened by fdsend", "line 2: read by fdrecv"]
        c = code(lines, 26, head="secret.txt", language="text")
        l = ["read(fd, line, 25);      /* the first line */",
             "unlink(\"secret.txt\");    /* no name any more */",
             "int c = accept(s, NULL, NULL);"]
        s = code(l, 23, head="demo/fdsend.c  # shortened", language="c")
        n = T("What will the visitor read?", 27, YELLOW)
        fit(stack(c, s, n, buff=0.5))
        x = Line(c[0].get_left() + LEFT * 0.1, c[0].get_right() + RIGHT * 0.1, color=RED, stroke_width=5)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(s), Create(h := hl(s.lines[0])))
        self.L(3, Transform(h, hl(s.lines[1], RED)))
        self.L(4, Create(x))
        self.L(5)
        self.L(6)
        self.L(7, Transform(h, hl(s.lines[2], GREEN)))
        self.L(8, FadeIn(n))
        self.L(9)


class Trick(Sec):
    SID = "trick"

    def body(self):
        t = title("The magic trick")
        o = cmd("./fdsend &")
        p = tm(o, 22)
        fit(p)
        hide(p)
        i = next(k for k, l in enumerate(o) if "got fd" in l)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1, 3))
        self.L(1, show(p, 3), show(p, i))
        self.L(2)
        self.L(3, Create(h := hl(p.lines[i], GREEN)))
        self.L(4)
        self.L(5)
        self.L(6, show(p, i + 1), Transform(h, hl(p.lines[i + 1])))
        self.L(7, Create(h2 := hl(p.lines[1], BLUE)))
        self.L(8)
        self.L(9, FadeOut(h2), show(p, i + 2))
        self.L(10, Transform(h, hl(p.lines[i + 2], GREEN)))
        self.L(11)


class Parcel(Sec):
    SID = "parcel"

    def body(self):
        t = title("A postcard with a parcel")
        a = box("postcard", 4.6, 1.4, BLUE, size=26, sub="one normal byte: F", subsize=20)
        b = box("parcel", 4.6, 1.4, YELLOW, size=26, sub="the open file", subsize=20)
        r = row(a, b, buff=1.2)
        n1 = T("tied together with sendmsg (code in the slides)", 23, DIM)
        n2 = chip("no file name was sent, only the open file", GREEN, 25)
        fit(stack(r, n1, n2, buff=0.75))
        ln = Line(a.get_right(), b.get_left(), color=YELLOW, stroke_width=5)
        self.add(t)
        self.L(0)
        self.L(1, up(a))
        self.L(2, [FadeIn(b), Create(ln)])
        self.L(3, Indicate(a[1][1], color=BLUE))
        self.L(4, Indicate(b[1][1], color=YELLOW))
        self.L(5)
        self.L(6, FadeIn(n1))
        self.L(7)
        self.L(8, up(n2))
        self.L(9)


class Uses(Sec):
    SID = "uses"

    def body(self):
        t = title("Where this is useful")
        h = box("tiny helper", 3.4, 1.1, RED, size=24, sub="has the power", subsize=17)
        f = box("open file", 2.8, 1.1, YELLOW, size=24)
        b = box("big program", 3.4, 1.1, BLUE, size=24, sub="has only this file", subsize=17)
        r = row(h, f, b, buff=1.3)
        n1 = chip("desktops: windows share their pictures", PURPLE, 24)
        n2 = chip("Docker: careful who may ring that bell", RED, 24)
        fit(stack(r, n1, n2, buff=0.6))
        a1, a2 = arrow(h, f, how="right"), arrow(f, b, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b))
        self.L(2)
        self.L(3, FadeIn(h), [FadeIn(f), GrowArrow(a1)], GrowArrow(a2))
        self.L(4, h.animate.set_opacity(0.35))
        self.L(5)
        self.L(6, up(n1))
        self.L(7)
        self.L(8, up(n2))
        self.L(9)


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("One byte there, one byte back")
        o = cmd("./bench")
        us = {l.split("round trip")[0].strip(): float(l.split("round trip")[1].split()[0]) for l in o[1:]}
        x0, k = -3.6, 0.095

        def bar(name, v, c, y):
            r = Rectangle(width=v * k, height=0.8, color=c, fill_color=c, fill_opacity=0.55, stroke_width=0)
            r.move_to([x0 + v * k / 2, y, 0])
            return T(name, 24, c).next_to([x0, y, 0], LEFT, buff=0.3), r, T(f"{v:.0f} us", 24, c).next_to(r, RIGHT, buff=0.2)
        tcp = bar("network", us["TCP loopback"], DIM, 1.2)
        ux = bar("Unix socket", us["AF_UNIX"], GREEN, 0.0)
        n = T("measured on a small VPS, time for one round trip", 19, DIM).move_to([0, -1.0, 0])
        m = chip("same machine? a Unix socket is a good choice", GREEN, 24).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(n))
        self.L(2, FadeIn(tcp[0]), GrowFromEdge(tcp[1], LEFT), FadeIn(tcp[2]))
        self.L(3, FadeIn(ux[0], run_time=0.5), GrowFromEdge(ux[1], LEFT), FadeIn(ux[2], run_time=0.5))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(m))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("an intercom between programs on one machine", BLUE),
            ("the address is a file: remove the old one first", YELLOW),
            ("the kernel tells you who's calling", GREEN),
            ("you can hand over an open file, even without a name", PURPLE))], buff=0.25)
        n = T("Next: linux 09, timers and signals as files", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3)
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6, up(n))
        self.L(7)
