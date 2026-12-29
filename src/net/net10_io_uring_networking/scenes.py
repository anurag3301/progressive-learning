"""net10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3); code panels are excerpts read from the demo files.
Shortened panels say so. The ring and restaurant pictures are drawn by hand to explain the idea."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term,
    title,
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


def part(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def c_(lines, name, size=22, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}")


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def at(lines, s):
    return next(i for i, l in enumerate(lines) if s in l)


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


def calls(nth):
    """syscall -> calls from the nth strace table (epoll server, echo, multi)."""
    res = {}
    for l in cmd("head -7 trace.txt", nth)[3:]:
        f = l.split()
        res[f[-1]] = int(f[3])
    return res


TOTAL = sum(calls(0).values())
RING = calls(1)["io_uring_enter"]
assert TOTAL > 30000 and RING == 823


def speeds(name):
    return [int(re.search(r"(\d+) round trips/s", l)[1]) for l in OUT if re.match(rf"\./{name}\s+100 clients", l)]


def bars(rows, scale, h=0.5, gap=0.25, size=22):
    """(name, value, color, text) rows as horizontal bars."""
    g = VGroup()
    for i, (name, v, col, txt) in enumerate(rows):
        r = Rectangle(width=max(0.05, v * scale), height=h, color=col, fill_color=col, fill_opacity=0.6, stroke_width=0)
        r.move_to([0, -i * (h + gap), 0]).align_to([0, 0, 0], LEFT)
        g.add(VGroup(T(name, size, FG).next_to(r, LEFT, buff=0.25), r, T(txt, size, col).next_to(r, RIGHT, buff=0.2)))
    return g


def grow(b):
    return [FadeIn(b[0]), GrowFromEdge(b[1], LEFT), FadeIn(b[2])]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  10", 20, BLUE, weight="BOLD")
        big = T("io_uring for networking", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        b = bars([("epoll", TOTAL, RED, f"about {round(TOTAL, -3):,} calls"), ("io_uring", RING, GREEN, f"{RING} calls")], 6.0 / TOTAL)
        q = chip("fewer calls. Is it faster?", YELLOW, 27)
        fit(stack(kick, big, bar, b, q, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2, grow(b[0]))
        self.L(3, grow(b[1]))
        self.L(4, GrowFromEdge(bar, LEFT))
        self.L(5, up(q))
        self.L(6)
        self.L(7)
        self.L(8)


class Restaurant(Sec):
    SID = "restaurant"

    def body(self):
        t = title("Two restaurants")
        k1, y1 = box("counter", 2.8, 1.0, YELLOW, size=24), box("you", 2.0, 1.0, BLUE, size=24)
        k2, y2 = box("kitchen", 2.8, 1.0, YELLOW, size=24), box("you", 2.0, 1.0, BLUE, size=24)
        r1, r2 = row(k1, y1, buff=5.0), row(k2, y2, buff=5.0)
        n1, n2 = chip("epoll: it's ready, come and get it", RED, 25), chip("io_uring: it's done, on your table", GREEN, 25)
        fit(stack(stack(r1, n1, buff=0.35), stack(r2, n2, buff=0.35), buff=0.6))
        me = box("you walk", 1.5, 0.55, RED, size=17).next_to(y1, LEFT, buff=0.15)
        wa = box("waiter", 1.5, 0.55, GREEN, size=17).next_to(k2, RIGHT, buff=0.15)
        self.add(t)
        self.L(0, [FadeIn(k1), FadeIn(y1)])
        self.L(1, Indicate(k1, color=YELLOW))
        self.L(2, FadeIn(me), me.animate.next_to(k1, RIGHT, buff=0.15), me.animate.next_to(y1, LEFT, buff=0.15))
        self.L(3, up(n1))
        self.L(4)
        self.L(5, [FadeIn(k2), FadeIn(y2)], FadeIn(wa))
        self.L(6)
        self.L(7, wa.animate.next_to(y2, LEFT, buff=0.15))
        self.L(8, up(n2))
        self.L(9)


class TwoWays(Sec):
    SID = "two_ways"

    def body(self):
        t = title("The same with a socket")

        def side(head, col, items):
            return stack(T(head, 28, col, weight="BOLD"), *[box(s, 5.6, 0.8, col, size=23) for s in items], buff=0.3)
        a = side("epoll", RED, ("which socket has data?", "read the data", "write the answer"))
        b = side("io_uring", GREEN, ("request: data into this buffer", "result: done, 512 bytes"))
        n = chip("every step: a call to the kernel", RED, 23)
        m = chip("the data is already there", GREEN, 23)
        r = fit(stack(row(a, b, buff=0.9, aligned_edge=UP), row(n, m, buff=1.6), buff=0.5))
        n.set_x(a.get_x())
        m.set_x(b.get_x())
        self.add(t, a[0], b[0])
        self.L(0)
        self.L(1, up(a[1]))
        self.L(2, up(a[2]))
        self.L(3, up(a[3]))
        self.L(4, up(n))
        self.L(5, up(b[1]))
        self.L(6)
        self.L(7, up(b[2]))
        self.L(8, up(m))


def belts():
    """Program, kernel, and the two rings between them, drawn as rows of slots."""
    app, ker = box("your program", 2.6, 3.4, BLUE, size=22), box("kernel", 2.6, 3.4, YELLOW, size=22)
    rq = VGroup(T("requests", 23, GREEN, weight="BOLD"), cells([""] * 6, w=0.72, h=0.62, color=GREEN)).arrange(DOWN, buff=0.2)
    rs = VGroup(T("results", 23, PURPLE, weight="BOLD"), cells([""] * 6, w=0.72, h=0.62, color=PURPLE)).arrange(DOWN, buff=0.2)
    mid = stack(rq, rs, buff=0.6)
    return app, ker, rq, rs, row(app, mid, ker, buff=1.1)


def flow(app, ker, r, right, col):
    """The two arrows that lead into and out of ring r."""
    y, g = r[1].get_y(), VGroup()
    for x0, x1 in ((app.get_right()[0], r[1].get_left()[0]), (r[1].get_right()[0], ker.get_left()[0])):
        x0, x1 = x0 + 0.1, x1 - 0.1
        if not right:
            x0, x1 = x1, x0
        g.add(Line([x0, y, 0], [x1, y, 0], color=col, stroke_width=5).add_tip(tip_length=0.17, tip_width=0.17))
    return g if right else VGroup(g[1], g[0])


class Rings(Sec):
    SID = "rings"

    def body(self):
        t = title("Two rings in shared memory")
        app, ker, rq, rs, g = belts()
        n = T("drawn flat here: after the last slot comes the first one", 20, DIM)
        fit(stack(g, n, buff=0.6))
        a, b = flow(app, ker, rq, True, GREEN), flow(app, ker, rs, False, PURPLE)
        self.add(t)
        self.L(0, FadeIn(app))
        self.L(1, FadeIn(ker))
        self.L(2, [FadeIn(rq[1]), FadeIn(rs[1])], FadeIn(n))
        self.L(3, FadeIn(rq[0]))
        self.L(4, FadeIn(a[0]), FadeIn(a[1]))
        self.L(5, FadeIn(rs[0]))
        self.L(6, FadeIn(b[0]), FadeIn(b[1]))
        self.L(7)
        self.L(8, Indicate(rq[1], color=GREEN), Indicate(rs[1], color=PURPLE))


class OneCall(Sec):
    SID = "one_call"

    def body(self):
        t = title("Many requests, one call")
        app, ker, rq, rs, g = belts()
        n = chip("one call: io_uring_enter", RED, 27)
        fit(stack(g, n, buff=0.6))
        a, b = flow(app, ker, rq, True, GREEN), flow(app, ker, rs, False, PURPLE)

        def fill(r, i, col, op=0.5):
            return r[1][i][0].animate.set_fill(col, opacity=op)
        self.add(t, g, a, b)
        self.L(0)
        self.L(1, fill(rq, 0, GREEN))
        self.L(2)
        self.L(3, *[fill(rq, i, GREEN) for i in (1, 2)])
        self.L(4)
        self.L(5, up(n))
        self.L(6, Indicate(rq[1], color=GREEN))
        self.L(7, fill(rs, 0, PURPLE))
        self.L(8)
        self.L(9)


class Four(Sec):
    SID = "four"

    def body(self):
        t = title("Four requests")
        l = [re.sub(r"\s*//.*", "", x) for x in part("first.cpp", "ring.get(IORING_OP_READ", "int n = ring.enter", 4) if x.strip()]
        c = c_(l, "first.cpp", 23, " (excerpt, comments removed)")
        s = row(*[chip(x, k, 23) for x, k in (("1 read", BLUE), ("2 nothing", DIM), ("3 mistake", RED), ("4 write", GREEN))], buff=0.5)
        fit(stack(c, s, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0], BLUE)), up(s[0]))
        self.L(3, Transform(h, hl(c.lines[1], DIM)), up(s[1]))
        self.L(4, Transform(h, hl(c.lines[2], RED)), up(s[2]))
        self.L(5, Transform(h, hl(c.lines[3], GREEN)), up(s[3]))
        self.L(6, Indicate(s, color=YELLOW))
        self.L(7, Transform(h, hl(c.lines[4])))


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("Results come when they're ready")
        p = tm(["$ ./first"] + cmd("g++ -std=c++17 -O2 -Wall -o first")[1:], 25)
        n = chip("the name tag connects a result with its request", YELLOW, 25)
        fit(stack(p, n, buff=0.7))
        k = at(["$"] + cmd("g++ -std=c++17 -O2 -Wall -o first")[1:], "user_data 2")
        hide(p, k)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, k, k + 3))
        self.L(2, show(p, k + 3, len(p.lines)))
        self.L(3, Create(h := hl(p.lines[k + 3], BLUE)))
        self.L(4, Transform(h, hl(p.lines[k + 2], GREEN)))
        self.L(5, FadeOut(h))
        self.L(6, up(n))
        self.L(7, Create(h2 := hl(p.lines[k + 1], RED)))
        self.L(8)
        self.L(9, FadeOut(h2))
        self.L(10, Create(hl(p.lines[k - 1], GREEN)))


class Owner(Sec):
    SID = "owner"

    def body(self):
        t = title("Whose buffer is it?")
        bar = row(box("yours", 2.6, 1.0, BLUE, size=25), box("the kernel's", 5.6, 1.0, RED, size=25), box("yours", 2.6, 1.0, BLUE, size=25), buff=0.05)
        n = chip("hands off, until the result is there", RED, 27)
        fit(stack(bar, n, buff=1.3))
        s = T("request", 21, GREEN).move_to([bar[1].get_left()[0], bar.get_top()[1] + 0.35, 0])
        e = T("result", 21, PURPLE).move_to([bar[1].get_right()[0], bar.get_top()[1] + 0.35, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(bar[0]), FadeIn(s), GrowFromEdge(bar[1], LEFT))
        self.L(2, FadeIn(e), FadeIn(bar[2]))
        self.L(3)
        self.L(4)
        self.L(5, Indicate(bar[1], color=RED))
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Broken(Sec):
    SID = "broken"

    def body(self):
        t = title("Breaking the rule")
        full = part("lifetime.cpp", "ring.get(IORING_OP_READ", "strcpy(note", 4)
        l = [re.sub(r"\s*//.*", "", x) for x in full if x.strip()]
        c = c_(l, "lifetime.cpp", 22, " (excerpt, comments removed)")
        o = cmd("g++ -std=c++17 -O2 -Wall -o lifetime")[1:]
        p = tm(["$ ./lifetime"] + o, 25)
        fit(stack(c, p, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0], BLUE)), Transform(h, hl(c.lines[at(l, "delete")], RED)))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "char* note"):]))))
        self.L(3, FadeIn(p), show(p, 1))
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6, show(p, 2))
        self.L(7, Create(hl(p.lines[2], RED)))
        self.L(8)
        self.L(9)


class Silent(Sec):
    SID = "silent"

    def body(self):
        t = title("Nobody will warn you")
        z = cmd("g++ -std=c++17 -g -fsanitize=address")[1:]
        p = tm(["$ ./lifetime_asan; echo exit status $?"] + z, 23, ENV + "  # built with AddressSanitizer")
        r = row(box("our program writes", 4.8, 1.0, GREEN, size=24, sub="checked", subsize=18), box("the kernel writes", 4.8, 1.0, RED, size=24, sub="not seen", subsize=18), buff=0.7)
        n = chip("keep the buffer until you've seen its result", YELLOW, 26)
        fit(stack(p, r, n, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, Create(h := hl(p.lines[3], YELLOW)))
        self.L(4)
        self.L(5, FadeOut(h), up(r[0]))
        self.L(6, up(r[1]))
        self.L(7)
        self.L(8)
        self.L(9, up(n))


class Server(Sec):
    SID = "server"

    def body(self):
        t = title("A chain of requests")
        A = box("accept", 2.8, 1.1, BLUE, size=27).move_to([-4.6, 1.2, 0])
        R = box("receive", 2.8, 1.1, GREEN, size=27).move_to([0, 1.2, 0])
        S = box("send", 2.8, 1.1, PURPLE, size=27).move_to([4.6, 1.2, 0])
        C = box("close", 2.8, 1.1, DIM, size=27).move_to([0, -0.9, 0])
        n = T("every result leads to the next request", 25, YELLOW).move_to([0, -2.1, 0])
        d = UP * 0.22

        def ln(p, q, col):
            return Line(p, q, color=col, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        a1 = arrow(A, R, BLUE, how="right")
        a2 = ln(R.get_right() + d + RIGHT * 0.1, S.get_left() + d + LEFT * 0.1, GREEN)
        a3 = ln(S.get_left() - d + LEFT * 0.1, R.get_right() - d + RIGHT * 0.1, PURPLE)
        a4 = arrow(R, C, how="down")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(A))
        self.L(4)
        self.L(5, Indicate(A, color=BLUE))
        self.L(6, GrowArrow(a1), FadeIn(R))
        self.L(7, FadeIn(a2), FadeIn(S))
        self.L(8, FadeIn(a3))
        self.L(9, GrowArrow(a4), FadeIn(C))
        self.L(10, FadeIn(n))


class MainLoop(Sec):
    SID = "main_loop"

    def body(self):
        t = title("The main loop")
        l = part("echo.cpp", "ring.enter(1);", "int fd = (int)", 8)
        k = part("echo.cpp", "case RECV:", "send(fd);", 8)
        l = [re.sub(r"\s+//.*", "", x) for x in l]
        k = [re.sub(r"\s+//.*", "", x).replace("    ", "", 1) for x in k]
        keep = [k[0]] + [x for x in k if "len = res" in x or "send(fd)" in x]
        c = c_(l + ["    // ..."] + keep, "echo.cpp", 23, " (shortened)")
        n = chip("no waiting and no call in here: only new requests", GREEN, 25)
        fit(stack(c, n, buff=0.6))
        m = len(l) + 1
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1], BLUE)))
        self.L(3, Transform(h, hl(VGroup(*c.lines[2:4]), PURPLE)))
        self.L(4, Transform(h, hl(c.lines[m], GREEN)))
        self.L(5, Transform(h, hl(VGroup(*c.lines[m:m + len(keep)]), GREEN)))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9, Transform(h, hl(c.lines[0])))


class Count(Sec):
    SID = "count"

    def body(self):
        t = title("Calls for 10,000 messages")
        b = bars([("epoll", TOTAL, RED, f"{TOTAL:,}"), ("io_uring", RING, GREEN, str(RING))], 8.0 / TOTAL, h=0.8, gap=0.4, size=27)
        s = T("strace -c, 100 clients; the five most frequent rows of each table", 19, DIM)
        a, z = chip("many busy clients: one call for a whole group", GREEN, 24), chip("one client: nothing to collect", YELLOW, 24)
        fit(stack(b, s, a, z, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, grow(b[0]))
        self.L(3, grow(b[1]))
        self.L(4, Indicate(b[1], color=GREEN))
        self.L(5, up(a))
        self.L(6)
        self.L(7, up(z))
        self.L(8)


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("Is it faster?")
        e, r = speeds("server"), speeds("echo")
        assert len(e) == 3 and r == [64960, 61467, 76169]
        b = bars([("epoll" if i == 1 else " ", v, BLUE, f"{v:,}") for i, v in enumerate(e)] +
                 [("io_uring" if i == 1 else " ", v, GREEN, f"{v:,}") for i, v in enumerate(r)], 8.0 / 80000, h=0.42, gap=0.16, size=23)
        VGroup(*b[3:]).shift(DOWN * 0.3)
        s = T("messages there and back per second, 100 clients, small VPS", 20, DIM)
        fit(stack(b, s, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, FadeIn(b[1][0]))
        self.L(3, [GrowFromEdge(x[1], LEFT) for x in b[:3]] + [FadeIn(x[2]) for x in b[:3]])
        self.L(4, FadeIn(b[4][0]))
        self.L(5, *[[GrowFromEdge(x[1], LEFT), FadeIn(x[2])] for x in b[3:]])
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Where the time goes")
        c = box("calls", 1.8, 1.2, RED, size=23)
        net = box("network code in the kernel", 5.4, 1.2, YELLOW, size=24)
        cl = box("the 100 clients", 4.0, 1.2, BLUE, size=24)
        r = row(c, net, cl, buff=0.08)
        s = T("a sketch, not to scale", 19, DIM)
        n = chip("first find out where the time goes", GREEN, 27)
        fit(stack(r, s, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(s))
        self.L(1, FadeIn(net))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(cl))
        self.L(5)
        self.L(6, c.animate.set_opacity(0.2))
        self.L(7, Indicate(VGroup(net, cl), color=YELLOW))
        self.L(8)
        self.L(9, up(n))


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which one should you use?")
        a = stack(T("epoll", 30, BLUE, weight="BOLD"), box("simple, and fast enough", 5.8, 0.85, BLUE, size=23), box("on every Linux", 5.8, 0.85, BLUE, size=23), buff=0.3)
        b = stack(T("io_uring", 30, GREEN, weight="BOLD"), box("calls are your real cost", 5.8, 0.85, GREEN, size=23), box("sockets and files together", 5.8, 0.85, GREEN, size=23), buff=0.3)
        n = chip("real projects: the library liburing", YELLOW, 26)
        fit(stack(row(a, b, buff=0.8), n, buff=0.8))
        self.add(t, a[0], b[0])
        self.L(0)
        self.L(1, up(a[1]))
        self.L(2, up(a[2]))
        self.L(3)
        self.L(4, up(b[1]))
        self.L(5, up(b[2]))
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("epoll: you can start.  io_uring: it's done", BLUE),
            ("two rings, and one call for many requests", GREEN),
            ("the buffer is the kernel's until the result", RED),
            ("fewer calls isn't always faster: measure", YELLOW))], buff=0.25)
        n = T("Next: net 11, Ethernet", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        for i in range(5):
            self.L(i, *([up(g[i - 1])] if i else []))
        self.L(5)
        self.L(6, up(n))
