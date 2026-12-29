"""net02 scenes. Terminal panels are real output of the demo/ programs on a small VPS (Ubuntu 24.04,
kernel 6.8, gcc 13.3, loopback), shortened where the head says so. Sequence numbers 1000 and 5000 in
the drawings are examples picked by hand; the counts in the panels are from the run."""
import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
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


def ladder(events, left="client", right="server", top=1.65, step=0.85, x=3.0):
    """Messages between two vertical lines. events: (left_to_right, label, colour).
    Returns the frame and one (arrow, label) group per message."""
    yb = top - step * len(events) - 0.15
    frame = VGroup(T(left, 24, BLUE, weight="BOLD").move_to([-x, top + 0.5, 0]),
                   T(right, 24, GREEN, weight="BOLD").move_to([x, top + 0.5, 0]),
                   Line([-x, top + 0.2, 0], [-x, yb, 0], color=BLUE, stroke_width=3),
                   Line([x, top + 0.2, 0], [x, yb, 0], color=GREEN, stroke_width=3))
    msgs = []
    for i, (l2r, lab, col) in enumerate(events):
        y = top - step * i - 0.2
        a, b = ([-x, y, 0], [x, y - 0.3, 0]) if l2r else ([x, y, 0], [-x, y - 0.3, 0])
        ar = Arrow(np.array(a), np.array(b), buff=0, color=col, stroke_width=4, max_tip_length_to_length_ratio=0.05)
        msgs.append(VGroup(ar, T(lab, 21, col).move_to([0, y + 0.17, 0])))
    return frame, msgs


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  02", 20, BLUE, weight="BOLD")
        big = T("Inside a TCP connection", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(cells(["h", "e", "l", "l", "o"], 0.7, 0.8, BLUE, 26), T("?", 52, YELLOW, weight="BOLD"),
                cells(["h", "e", "l", "l", "o"], 0.7, 0.8, GREEN, 26), buff=1.2)
        n = row(*[chip(s, c, 24) for s, c in (("begin", GREEN), ("slow down", YELLOW), ("say goodbye", PURPLE))], buff=0.5)
        fit(stack(kick, big, bar, r, n, buff=0.6), top=3.3)
        tcp = T("TCP", 36, YELLOW, weight="BOLD").move_to(r[1])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(r[0]))
        self.L(1, FadeIn(r[2]))
        self.L(2, GrowFromEdge(bar, LEFT))
        self.L(3)
        self.L(4, FadeIn(r[1]))
        self.L(5, [FadeOut(r[1]), FadeIn(tcp)])
        self.L(6)
        self.L(7, LaggedStart(*[up(c) for c in n], lag_ratio=0.5, run_time=2))


class Postcards(Sec):
    SID = "postcards"

    def body(self):
        t = title("A book, sent as postcards")
        b = box("the book", 2.4, 2.2, YELLOW, 25)
        cards = stack(*[box(f"piece {c}", 2.2, 0.75, BLUE, 21) for c in "ABCD"], buff=0.25)
        got = stack(*[box(f"piece {c}", 2.2, 0.75, GREEN, 21) for c in "BDA"], buff=0.25)
        f = T("your friend?", 24, DIM)
        right = stack(f, got, buff=0.35)
        fit(row(b, cards, right, buff=2.0))
        a1, a2 = arrow(b, cards, how="right"), arrow(cards, got, how="right")
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1)
        self.L(2, GrowArrow(a1), LaggedStart(*[FadeIn(c) for c in cards], lag_ratio=0.4, run_time=2))
        self.L(3, GrowArrow(a2), LaggedStart(*[FadeIn(c) for c in got], lag_ratio=0.5, run_time=2))
        self.L(4, cards[2][0].animate.set_stroke(RED))
        self.L(5, FadeIn(f))
        self.L(6)
        self.L(7)


def hello(first=1001, size=1.3):
    c = cells(["h", "e", "l", "l", "o"], size, 0.9, BLUE, 30)
    n = VGroup(*[T(str(first + i), 21, YELLOW, mono=True).next_to(x, DOWN, buff=0.12) for i, x in enumerate(c)])
    return VGroup(c, n)


class Numbers(Sec):
    SID = "numbers"

    def body(self):
        t = title("Every byte has a number")
        h = hello()
        road = row(*[cells([s], 1.3, 0.9, PURPLE, 30) for s in "olhel"], buff=0.35)
        cap = T("on the road", 22, DIM)
        gap = cells(["h", "e", " ", "l", "o"], 1.3, 0.9, GREEN, 30)
        cap2 = T("one is missing, and we can see it", 22, RED)
        fit(stack(h, cap, road, buff=0.45))
        g = stack(cap2, gap, buff=0.45).move_to(VGroup(cap, road))
        m = hl(gap[2], RED)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(h[0]))
        self.L(3)
        self.L(4, FadeIn(h[1]), Create(b := hl(h[1][0])))
        self.L(5, Transform(b, hl(h[1][4])))
        self.L(6, FadeOut(b), [FadeIn(cap), FadeIn(road)])
        self.L(7, Indicate(h[1], color=GREEN))
        self.L(8, [FadeOut(cap), FadeOut(road)], [FadeIn(g), Create(m)])
        self.L(9)


class Ack(Sec):
    SID = "ack"

    def body(self):
        t = title("A short note back")
        h = hello()
        n = box("please send 1006 next", 6.4, 1.1, GREEN, 30, sub="ACK", subsize=22)
        k = chip("the sender keeps a copy until the note arrives", YELLOW, 24)
        fit(stack(h, n, k, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(h))
        self.L(1)
        self.L(2, FadeIn(n[0]))
        self.L(3, FadeIn(n[1][1]))
        self.L(4, FadeIn(n[1][0]))
        self.L(5, Create(b := hl(h, GREEN)))
        self.L(6, up(k))
        self.L(7, FadeOut(b))
        self.L(8)


class Lost(Sec):
    SID = "lost"

    def body(self):
        t = title("One piece gets lost")
        s = row(*[box(str(i), 1.5, 0.9, BLUE, 30) for i in range(1, 6)], buff=0.3)
        r = row(*[box(str(i), 1.5, 0.9, GREEN, 30) for i in range(1, 6)], buff=0.3)
        n = chip("still waiting for 3", YELLOW, 26)
        g = fit(stack(T("sent", 22, DIM), s, T("arrived", 22, DIM), r, n, buff=0.35))
        x = VGroup(Line(s[2].get_corner(UP + LEFT), s[2].get_corner(DOWN + RIGHT), color=RED, stroke_width=5),
                   Line(s[2].get_corner(DOWN + LEFT), s[2].get_corner(UP + RIGHT), color=RED, stroke_width=5))
        a = arrow(s[2], r[2], YELLOW, how="down")
        g[2].shift(LEFT * 3.0)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(g[0]), FadeIn(s)], Create(x))
        self.L(2, FadeIn(g[2]), [FadeIn(r[0]), FadeIn(r[1])], FadeIn(r[3]), FadeIn(r[4]))
        self.L(3)
        self.L(4, up(n))
        self.L(5, Indicate(n))
        self.L(6, [FadeOut(x), GrowArrow(a)], [FadeIn(r[2]), FadeOut(n)])
        self.L(7)
        self.L(8)
        self.L(9)


class Start(Sec):
    SID = "start"

    def body(self):
        t = title("Where do we start counting?")
        z = chip("start at 0", RED, 28)
        why = row(chip("old cards look fresh", DIM, 23), chip("strangers can guess", DIM, 23), buff=0.6)
        r = row(box("client", 4.2, 1.3, BLUE, 26, sub="starts at 1000", subsize=22),
                box("server", 4.2, 1.3, GREEN, 26, sub="starts at 5000", subsize=22), buff=1.6)
        q = T("how does the other side know?", 26, YELLOW)
        fit(stack(z, why, r, q, buff=0.55))
        x = Line(z.get_left(), z.get_right(), color=RED, stroke_width=6)
        self.add(t)
        self.L(0)
        self.L(1, up(z))
        self.L(2, up(why[0]))
        self.L(3, up(why[1]))
        self.L(4, Create(x), FadeIn(r))
        self.L(5)
        self.L(6, up(q))
        self.L(7)
        self.L(8)


class Handshake(Sec):
    SID = "handshake"

    def body(self):
        t = title("The handshake")
        f, m = ladder([(True, "SYN: I start at 1000", BLUE), (False, "got it, I start at 5000", GREEN),
                       (True, "got yours too", BLUE)], step=1.05)
        n = chip("both sides are ready", YELLOW, 25).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1, GrowArrow(m[0][0]), FadeIn(m[0][1]))
        self.L(2, Indicate(m[0][1], color=YELLOW))
        self.L(3, GrowArrow(m[1][0]), FadeIn(m[1][1]))
        self.L(4, GrowArrow(m[2][0]), FadeIn(m[2][1]))
        self.L(5, up(n))
        self.L(6)
        self.L(7, Create(b := hl(m[2])))
        self.L(8, FadeOut(b))
        self.L(9)


class Watch(Sec):
    SID = "watch"

    def body(self):
        t = title("Just ask the kernel")
        c = code(["struct tcp_info ti;", "socklen_t len = sizeof ti;", "getsockopt(fd, IPPROTO_TCP, TCP_INFO, &ti, &len);"],
                 24, head="demo/common.h (simplified)", language="c")
        s = row(*[chip(x, col, 24) for x, col in (("packets out", BLUE), ("packets in", GREEN), ("bytes confirmed", YELLOW))], buff=0.5)
        fit(stack(c, s, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c))
        self.L(4, Create(hl(c.lines[2])))
        self.L(5, LaggedStart(*[up(x) for x in s], lag_ratio=0.6, run_time=2.2))
        self.L(6)
        self.L(7)
        self.L(8)


CNT = ["$ ./handshake",
       "client after connect: ESTABLISHED",
       "client, handshake:     segs out 2, in 1; bytes_acked 1",
       "client, after hello:   segs out 3, in 2; bytes_acked 6"]


class Counted(Sec):
    SID = "counted"

    def body(self):
        t = title("The handshake, counted")
        p = term(CNT, 24, head=SHORT)
        c = cells(["hi", "h", "e", "l", "l", "o"], 1.2, 0.85, BLUE, 25)
        c[0][0].set_stroke(YELLOW)
        n = VGroup(*[T(str(i + 1), 21, DIM).next_to(x, DOWN, buff=0.12) for i, x in enumerate(c)])
        fit(stack(p, VGroup(c, n), buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1, 3))
        self.L(1, Create(h := hl(p.lines[2], BLUE)))
        self.L(2)
        self.L(3, Transform(h, hl(p.lines[2][-12:])))
        self.L(4)
        self.L(5, [FadeIn(c[0]), FadeIn(n[0])])
        self.L(6, [FadeIn(c[1:]), FadeIn(n[1:])])
        self.L(7, show(p, 3), Transform(h, hl(p.lines[3][-12:], GREEN)))
        self.L(8)
        self.L(9)


def bucket(w=3.0, h=2.6):
    """A bucket outline and the full-height water inside it, both around the origin."""
    b = VGroup(Line([-w / 2, h / 2, 0], [-w / 2, -h / 2, 0]), Line([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0]),
               Line([w / 2, -h / 2, 0], [w / 2, h / 2, 0])).set_stroke(FG, 5)
    water = Rectangle(width=w - 0.12, height=h - 0.3, stroke_width=0, fill_color=BLUE, fill_opacity=0.6)
    water.align_to(b, DOWN).shift(UP * 0.05)
    return b, water


class Bucket(Sec):
    SID = "bucket"

    def body(self):
        t = title("Too fast for the reader")
        b, w = bucket()
        g = VGroup(b, w).move_to([0, 0.35, 0])
        s = box("sender", 2.8, 1.1, BLUE, 25).move_to([-4.6, 1.1, 0])
        r = box("program", 2.8, 1.1, GREEN, 25, sub="reads", subsize=18).move_to([4.6, -0.4, 0])
        a = Arrow([-3.1, 1.1, 0], [-1.6, 1.1, 0], buff=0.05, color=BLUE, stroke_width=6)
        tap = Arrow([1.6, -0.4, 0], [3.1, -0.4, 0], buff=0.05, color=GREEN, stroke_width=6)
        low = w.copy().stretch_to_fit_height(0.7).align_to(w, DOWN)
        win = chip("window: the room that is left", YELLOW, 24).move_to([0, -1.6, 0])
        z = chip("window 0: please wait", RED, 24).move_to(win)
        full = w.copy()
        w.become(low)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, [FadeIn(b), GrowArrow(a)], GrowFromEdge(w, DOWN))
        self.L(3, FadeIn(r), GrowArrow(tap))
        self.L(4)
        self.L(5, FadeOut(tap), Transform(w, full, run_time=1.5))
        self.L(6, a.animate.set_color(RED))
        self.L(7)
        self.L(8, up(win))
        self.L(9, [FadeOut(win), FadeIn(z)], FadeOut(a))
        self.L(10)


FL = ["$ ./flow",
      "write #41: -1 Resource temporarily unavailable",
      "accepted by the kernel: 2578176 bytes in 40 writes",
      "server window advertised to client: 0 bytes",
      "server read 1048576 bytes; client write now = 65536"]


class Full(Sec):
    SID = "full"

    def body(self):
        t = title("A server that never reads")
        p = term(FL[:4], 25, head=SHORT)
        r = row(box("client", 3.6, 1.1, BLUE, 26, sub="writes and writes", subsize=18),
                box("server", 3.6, 1.1, GREEN, 26, sub="never reads", subsize=18), buff=3.0)
        fit(stack(r, p, buff=0.8))
        a = arrow(r[0], r[1], BLUE, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r[1]))
        self.L(2, FadeIn(r[0]), GrowArrow(a))
        self.L(3, FadeIn(p))
        self.L(4, show(p, 1), [Create(h := hl(p.lines[1], RED)), a.animate.set_color(RED)])
        self.L(5, show(p, 2), Transform(h, hl(p.lines[2])))
        self.L(6, show(p, 3), Transform(h, hl(p.lines[3], RED)))
        self.L(7)
        self.L(8)
        self.L(9)


class Reopen(Sec):
    SID = "reopen"

    def body(self):
        t = title("Open the tap")
        b, w = bucket(3.0, 2.0)
        p = term([FL[0], FL[4]], 24, head=SHORT)
        n = chip("write hangs? maybe nobody is reading", YELLOW, 25)
        fit(stack(VGroup(b, w), p, n, buff=0.45))
        hide(p)
        tap = Arrow(b.get_right() + DOWN * 0.6, b.get_right() + DOWN * 0.6 + RIGHT * 1.6, buff=0.1, color=GREEN, stroke_width=6)
        low = w.copy().stretch_to_fit_height(w.height * 0.4).align_to(w, DOWN)
        self.add(t, b, w)
        self.L(0)
        self.L(1, GrowArrow(tap))
        self.L(2, FadeIn(p), Transform(w, low, run_time=1.2))
        self.L(3)
        self.L(4, show(p, 1), Create(hl(p.lines[1], GREEN)))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Network(Sec):
    SID = "network"

    def body(self):
        t = title("How much fits into the network?")
        v = [10, 20, 40, 80, 40, 46, 52]
        c = [GREEN] * 4 + [RED] + [BLUE] * 2
        bars = VGroup(*[Rectangle(width=1.0, height=x * 0.038, stroke_width=0, fill_color=k, fill_opacity=0.8) for x, k in zip(v, c)])
        bars.arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
        ax = Line(bars.get_corner(DOWN + LEFT) + LEFT * 0.3, bars.get_corner(DOWN + RIGHT) + RIGHT * 0.3, color=DIM)
        cap = T("packets on the way, over time (the shape, not a measurement)", 20, DIM)
        fit(stack(VGroup(bars, ax), cap, buff=0.3), top=2.0)
        ten = T("10", 22, GREEN).next_to(bars[0], UP, buff=0.1)
        lost = T("lost", 22, RED).next_to(bars[3], UP, buff=0.1)
        self.add(t)
        self.L(0)
        self.L(1, Create(ax), FadeIn(cap))
        self.L(2)
        self.L(3)
        self.L(4, GrowFromEdge(bars[0], DOWN), FadeIn(ten))
        self.L(5, *[GrowFromEdge(x, DOWN, run_time=0.8) for x in bars[1:4]])
        self.L(6, FadeIn(lost), GrowFromEdge(bars[4], DOWN), [GrowFromEdge(x, DOWN) for x in bars[5:]])
        self.L(7, Indicate(bars[0], color=GREEN))
        self.L(8)


class Goodbye(Sec):
    SID = "goodbye"

    def body(self):
        t = title("Two goodbyes")
        f, m = ladder([(True, "FIN: I'm done talking", BLUE), (False, "ok", GREEN),
                       (False, "FIN: me too", GREEN), (True, "ok", BLUE)], step=0.95)
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1)
        self.L(2, GrowArrow(m[0][0]), FadeIn(m[0][1]))
        self.L(3, GrowArrow(m[1][0]), FadeIn(m[1][1]))
        self.L(4)
        self.L(5, GrowArrow(m[2][0]), FadeIn(m[2][1]))
        self.L(6, GrowArrow(m[3][0]), FadeIn(m[3][1]))
        self.L(7)
        self.L(8)


class TimeWait(Sec):
    SID = "time_wait"

    def body(self):
        t = title("One more minute")
        r = row(box("said goodbye first", 4.8, 1.2, YELLOW, 25, sub="TIME_WAIT", subsize=22),
                box("the other side", 4.8, 1.2, DIM, 25, sub="gone", subsize=22), buff=1.4)
        p = term(["$ ss -tano state time-wait", "127.0.0.1:33640    127.0.0.1:41505 timer:(timewait,59sec,0)"], 23,
                 head=ENV + "  # shortened: header and queue columns cut")
        why = row(chip("the last note may be lost", BLUE, 23), chip("late packets die out", GREEN, 23), buff=0.6)
        fit(stack(r, p, why, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(r[1]), FadeIn(r[0][0]))
        self.L(1, FadeIn(r[0][1]))
        self.L(2, FadeIn(p), Create(hl(p.lines[1][-24:])))
        self.L(3)
        self.L(4)
        self.L(5, up(why[0]))
        self.L(6, up(why[1]))
        self.L(7)
        self.L(8)
        self.L(9)


class Restart(Sec):
    SID = "restart"

    def body(self):
        t = title("Can I have my port back?")
        a = term(["$ ./timewait", "restart without SO_REUSEADDR: bind: Address already in use"], 23, head=SHORT)
        c = code(["setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof reuse);"], 23, head="demo/timewait.c (excerpt)", language="c")
        b = term(["$ ./timewait reuse", "restart with SO_REUSEADDR: bind ok"], 23, head=SHORT)
        fit(stack(a, c, b, buff=0.4, aligned_edge=LEFT))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, show(a, 1))
        self.L(3, Create(h := hl(a.lines[1], RED)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), FadeIn(c))
        self.L(7, FadeIn(b), show(b, 1), Create(hl(b.lines[1], GREEN)))
        self.L(8)
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, (("every byte has a number; lost ones are sent again", BLUE),
                     ("the handshake: where does the counting start?", GREEN),
                     ("window 0: the other program isn't reading", RED),
                     ("who closes first waits in TIME_WAIT", YELLOW)),
              "Next: net 03, UDP and DNS", gap=1)
        self.L(7)
