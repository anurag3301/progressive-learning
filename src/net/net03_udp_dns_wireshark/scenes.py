"""net03 scenes. Terminal panels and all bytes are read from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3; the resolver is 8.8.8.8)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, AnimationGroup, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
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


def cmd(line):
    """The command line of demo/out.txt plus its output."""
    i = OUT.index("$ " + line)
    j = next((k for k in range(i + 1, len(OUT)) if OUT[k].startswith("$ ")), len(OUT))
    return [l for l in OUT[i:j] if l.strip()]


def dump(lines, what):
    """The bytes of the 'query' or 'reply' hex dump in the output of ./dnsq."""
    i = next(k for k, l in enumerate(lines) if l.startswith(what))
    res = []
    for l in lines[i + 1:]:
        if not l.startswith("  "):
            break
        res += l.split()[1:]
    return res


class Grid(VGroup):
    """Bytes as cells, 16 per row."""

    def __init__(self, bs, w=0.72, h=0.62, size=21):
        super().__init__()
        self.cells = VGroup()
        for r in range(0, len(bs), 16):
            line = cells(bs[r:r + 16], w=w, h=h, color=DIM, size=size)
            self.add(line)
            self.cells.add(*line)
        self.arrange(DOWN, buff=0.12, aligned_edge=LEFT)

    def paint(self, a, b, color):
        return AnimationGroup(*[c[0].animate.set_fill(color, 0.45).set_stroke(color) for c in self.cells[a:b]], run_time=0.8)


DG = cmd("./dgram")
Q = cmd("./dnsq example.com")


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  03", 20, BLUE, weight="BOLD")
        big = T("UDP, and asking for an address", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("example.com", 3.8, 1.2, BLUE, 28), box("?", 3.8, 1.2, YELLOW, 40), buff=3.0)
        n = chip("UDP: the simple brother of TCP", GREEN, 25)
        fit(stack(kick, big, bar, r, n, buff=0.55), top=3.3)
        a = arrow(r[0], r[1], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(r[0]))
        self.L(1, GrowFromEdge(bar, LEFT))
        self.L(2, GrowArrow(a), FadeIn(r[1]))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class Postcard(Sec):
    SID = "postcard"

    def body(self):
        t = title("A phone call, or a postcard")
        a = box("TCP: a phone call", 5.6, 1.1, BLUE, 27)
        b = box("UDP: a postcard", 5.6, 1.1, GREEN, 27)
        al = stack(*[T(s, 25, DIM) for s in ("dial", "talk", "say goodbye")], buff=0.3)
        bl = stack(*[T(s, 25, DIM) for s in ("write the address", "drop it in the mailbox", "done")], buff=0.3)
        n = chip("datagram: whole, or not at all", YELLOW, 26)
        cols = row(stack(a, al, buff=0.4), stack(b, bl, buff=0.4), buff=0.9)
        fit(stack(cols, n, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, LaggedStart(*[FadeIn(x) for x in al], lag_ratio=0.6, run_time=2))
        self.L(2, FadeIn(b))
        self.L(3, LaggedStart(*[FadeIn(x) for x in bl], lag_ratio=0.6, run_time=2))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(n[0]), FadeIn(n[1]))
        self.L(7, Indicate(n))
        self.L(8)


def talk(n, col, labels, x0, w=4.4, dy=0.62):
    """Messages between 'you' (left) and 'server' (right), stacked downwards."""
    g = VGroup()
    for i, s in enumerate(labels):
        y = -i * dy
        a = Line([x0, y, 0], [x0 + w, y, 0], color=col, stroke_width=4)
        if i % 2:
            a = Line([x0 + w, y, 0], [x0, y, 0], color=col, stroke_width=4)
        a.add_tip(tip_length=0.16, tip_width=0.16)
        g.add(VGroup(a, T(s, 19, FG).move_to([x0 + w / 2, y + 0.2, 0])))
    return g


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("What time is it?")
        a = talk(7, BLUE, ("hello", "hello", "got it, what time is it?", "ten past four", "bye", "bye", "ok"), -6.0)
        b = talk(2, GREEN, ("what time is it?", "ten past four"), 1.6)
        ha = T("over TCP", 26, BLUE, weight="BOLD").next_to(a, UP, buff=0.3)
        hb = T("over UDP", 26, GREEN, weight="BOLD").move_to([b.get_x(), ha.get_y(), 0])
        fit(VGroup(a, b, ha, hb))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(ha), LaggedStart(*[FadeIn(x) for x in a], lag_ratio=0.5, run_time=3))
        self.L(3)
        self.L(4, FadeIn(hb))
        self.L(5, FadeIn(b[0]), FadeIn(b[1]))
        self.L(6)
        self.L(7, Indicate(b, color=GREEN))
        self.L(8)


class Boundaries(Sec):
    SID = "boundaries"

    def body(self):
        t = title("Three in, three out")
        w = row(*[box(s, 3.6, 0.95, c, 23) for s, c in (("one", BLUE), ("two two", GREEN), ("three three three", PURPLE))], buff=0.5)
        p = term(["$ ./dgram"] + DG[1:5], 25, head=SHORT)
        fit(stack(w, p, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, LaggedStart(*[up(x) for x in w], lag_ratio=0.7, run_time=2.4))
        self.L(2)
        self.L(3, *[show(p, i) for i in (2, 3, 4)])
        self.L(4, Create(h := hl(VGroup(*p.lines[2:5]), GREEN)))
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7)


class Compare(Sec):
    SID = "compare"

    def body(self):
        t = title("The same three messages over TCP")
        p = term(["$ ./dgram", DG[7]], 23, head=SHORT)
        a = cells(list("onetwo twothree three three"), 0.42, 0.75, BLUE, 21)
        b = row(*[cells(list(s), 0.42, 0.75, GREEN, 21) for s in ("one", "two two", "three three three")], buff=0.45)
        la, lb = T("TCP: one stream", 23, BLUE), T("UDP: the message is the border", 23, GREEN)
        fit(stack(p, la, a, lb, b, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), Create(h := hl(p.lines[1])))
        self.L(2, FadeIn(a))
        self.L(3, FadeOut(h))
        self.L(4, FadeIn(la))
        self.L(5, FadeIn(lb), FadeIn(b))
        self.L(6)
        self.L(7)


class Cut(Sec):
    SID = "cut"

    def body(self):
        t = title("A buffer that's too small")
        full = box("100 bytes", 11.0, 0.9, BLUE, 25)
        keep = box("16", 11.0 * 0.16, 0.9, GREEN, 25)
        gone = box("84 bytes: gone", 11.0 * 0.84, 0.9, RED, 25)
        p = term(["$ ./dgram", DG[5], DG[6]], 21, head=SHORT)
        nx = box("next", 2.4, 0.9, PURPLE, 25)
        fit(stack(full, nx, p, buff=0.6))
        keep.move_to(full).align_to(full, LEFT)
        gone.move_to(full).align_to(full, RIGHT)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(full), FadeIn(p))
        self.L(3, [FadeOut(full), FadeIn(keep)], show(p, 1))
        self.L(4)
        self.L(5, up(nx), show(p, 2))
        self.L(6, FadeIn(gone))
        self.L(7)
        self.L(8)


class Silence(Sec):
    SID = "silence"

    def body(self):
        t = title("Sent is not the same as arrived")
        p = term(["$ ./dgram"] + DG[8:10], 26, head=SHORT)
        r = row(box("us", 2.8, 1.1, BLUE, 26), box("nobody here", 3.6, 1.1, DIM, 26), buff=4.2)
        fit(stack(r, p, buff=0.9))
        a = arrow(r[0], r[1], BLUE, how="right")
        lab = T("hello", 24, BLUE).next_to(a, UP, buff=0.1)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r), [GrowArrow(a), FadeIn(lab)])
        self.L(2, FadeIn(p), show(p, 1))
        self.L(3)
        self.L(4)
        self.L(5, show(p, 2), Create(h := hl(p.lines[2], RED)))
        self.L(6)
        self.L(7, Transform(h, hl(p.lines[1])))
        self.L(8)


class Phonebook(Sec):
    SID = "phonebook"

    def body(self):
        t = title("The phone book of the internet")
        y = box("you", 3.0, 1.4, BLUE, 28)
        s = box("resolver", 3.4, 1.4, GREEN, 28, sub="looks it up", subsize=19)
        d = chip("DNS: the domain name system", YELLOW, 26)
        fit(stack(row(y, s, buff=5.0), d, buff=1.1))
        x = [y.get_right()[0] + 0.15, s.get_left()[0] - 0.15]
        c = y.get_y()
        a = Line([x[0], c + 0.3, 0], [x[1], c + 0.3, 0], color=BLUE, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        b = Line([x[1], c - 0.3, 0], [x[0], c - 0.3, 0], color=GREEN, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        la = T("example.com?", 24, BLUE).next_to(a, UP, buff=0.12)
        lb = T("an address", 24, GREEN).next_to(b, DOWN, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(y))
        self.L(2)
        self.L(3, up(d))
        self.L(4, Create(a), FadeIn(la))
        self.L(5, FadeIn(s), Create(b), FadeIn(lb))
        self.L(6)
        self.L(7)
        self.L(8)


def tag(s, c):
    return chip(s, c, 23)


class Question(Sec):
    SID = "question"

    def body(self):
        t = title("The whole question: 29 bytes")
        g = Grid(dump(Q, "query"))
        k = row(tag("ticket number", YELLOW), tag("paperwork", DIM), tag("the name", BLUE), tag("what we want", GREEN), buff=0.35)
        fit(stack(g, k, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g))
        self.L(2)
        self.L(3, g.paint(0, 2, YELLOW), up(k[0]))
        self.L(4, g.paint(2, 12, FG), up(k[1]))
        self.L(5, g.paint(12, 25, BLUE), up(k[2]))
        self.L(6, g.paint(25, 29, GREEN), up(k[3]))
        self.L(7)
        self.L(8)


class Name(Sec):
    SID = "name"

    def body(self):
        t = title("A name without dots")
        top = T("example.com", 40, FG, mono=True)
        b = dump(Q, "query")[12:25]
        raw = cells(b, 0.88, 0.8, DIM, 23)
        say = cells(["7"] + list("example") + ["3"] + list("com") + ["0"], 0.88, 0.8, BLUE, 27)
        for i in (0, 8, 12):
            say[i][0].set_stroke(YELLOW)
        for i in (0, 8, 12):
            say[i].set_z_index(1)
        cap = T("the bytes in our question", 21, DIM)
        fit(stack(top, say, raw, cap, buff=0.55))
        self.add(t)
        self.L(0, FadeIn(top))
        self.L(1, FadeIn(raw), FadeIn(cap))
        self.L(2)
        self.L(3, FadeIn(say[0]), FadeIn(say[1:8]))
        self.L(4, FadeIn(say[8]), FadeIn(say[9:12]))
        self.L(5, FadeIn(say[12]))
        self.L(6, Indicate(say[0]))
        self.L(7)
        self.L(8)


SEND = ["setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);",
        "sendto(s, q, qn, 0, (struct sockaddr *)&to, sizeof to);",
        "int rn = recvfrom(s, r, sizeof r, 0, ...);"]


class Send(Sec):
    SID = "send"

    def body(self):
        t = title("Ask, and wait a little")
        c = code(SEND, 24, head="demo/dnsq.c (excerpt, simplified)", language="c")
        r = row(chip("to 8.8.8.8, port 53", BLUE, 26), chip("wait at most 3 seconds", YELLOW, 26), buff=1.0)
        fit(stack(c, r, buff=0.9))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[1], BLUE)))
        self.L(1)
        self.L(2, up(r[0]))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[2], GREEN)))
        self.L(5, Transform(h, hl(c.lines[0])), up(r[1]))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)


class Answer(Sec):
    SID = "answer"

    def body(self):
        t = title("The answer: 61 bytes")
        g = Grid(dump(Q, "reply"))
        k = row(tag("ticket number", YELLOW), tag("our question", BLUE), tag("two answers", GREEN), buff=0.4)
        n = T("104.20.23.154", 36, GREEN, mono=True, weight="BOLD")
        fit(stack(g, k, n, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1)
        self.L(2, g.paint(0, 2, YELLOW), up(k[0]))
        self.L(3, g.paint(2, 12, FG))
        self.L(4, g.paint(12, 29, BLUE), up(k[1]))
        self.L(5, g.paint(29, 61, GREEN), up(k[2]))
        self.L(6, Create(hl(g.cells[41:45], RED)))
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Pointer(Sec):
    SID = "pointer"

    def body(self):
        t = title("See above")
        g = Grid(dump(Q, "reply")[:45])
        n = chip("c0 0c: the name is at position 12", YELLOW, 26)
        fit(stack(g, n, buff=0.9))
        nums = VGroup(T("0", 17, DIM).next_to(g.cells[0], UP, buff=0.08), T("12", 17, YELLOW).next_to(g.cells[12], UP, buff=0.08))
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1)
        self.L(2, g.paint(29, 31, YELLOW), Create(h := hl(g.cells[29:31], YELLOW)))
        self.L(3, up(n))
        self.L(4, FadeIn(nums), g.paint(12, 25, BLUE))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)


class Nobody(Sec):
    SID = "nobody"

    def body(self):
        t = title("No such name")

        def pick(name):
            ls = cmd("./dnsq " + name)
            return [ls[0]] + [next(l for l in ls if l.startswith(s)) for s in ("header", "counts")]
        a, b = term(pick("no-such-name.invalid"), 20, head=SHORT), term(pick("no-such-name.example.com"), 20, head=SHORT)
        n = chip("no error does not mean there's an answer", YELLOW, 24)
        fit(stack(a, b, n, buff=0.4))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, show(a, 1, 3), Create(h := hl(a.lines[1][-17:], RED)))
        self.L(3, FadeIn(b))
        self.L(4, show(b, 1, 3), Transform(h, hl(b.lines[1][-16:], GREEN)))
        self.L(5, FadeOut(h), Create(h2 := hl(b.lines[2])))
        self.L(6)
        self.L(7, FadeOut(h2), up(n))
        self.L(8)


class Ticket(Sec):
    SID = "ticket"

    def body(self):
        t = title("Why the ticket number matters")
        y = box("you", 3.0, 1.2, BLUE, 27, sub="ticket 1234", subsize=19)
        l = box("a liar", 3.6, 1.2, RED, 27, sub="ticket ????", subsize=19)
        r = row(y, l, buff=4.6)
        n = row(chip("random ticket number", GREEN, 25), chip("random port", GREEN, 25), buff=0.7)
        fit(stack(r, n, buff=1.3))
        a = arrow(l, y, RED, how="right")
        lab = T("a wrong address", 23, RED).next_to(a, UP, buff=0.12)
        x = VGroup(Line(LEFT * 0.3 + UP * 0.3, RIGHT * 0.3 + DOWN * 0.3), Line(LEFT * 0.3 + DOWN * 0.3, RIGHT * 0.3 + UP * 0.3))
        x.set_stroke(YELLOW, 7).move_to(a)
        self.add(t)
        self.L(0, FadeIn(y))
        self.L(1)
        self.L(2, FadeIn(l[0]), FadeIn(l[1][0]))
        self.L(3, GrowArrow(a))
        self.L(4, FadeIn(lab))
        self.L(5, up(n[0]))
        self.L(6, up(n[1]))
        self.L(7, FadeIn(l[1][1]), Create(x))
        self.L(8)
        self.L(9)


class Wireshark(Sec):
    SID = "wireshark"

    def body(self):
        t = title("Watching them on the wire")
        r = row(box("tcpdump", 4.2, 1.1, BLUE, 27, sub="small, in the terminal", subsize=18),
                box("Wireshark", 4.2, 1.1, PURPLE, 27, sub="big, with windows", subsize=18), buff=1.0)
        c = term(["$ sudo tcpdump -i any -n -vv -X 'udp port 53'"], 25, head="demo/capture.sh  (a recipe: not run here, needs root)")
        n = chip("ticket number, name, answer", GREEN, 25)
        fit(stack(r, c, n, buff=0.65))
        self.add(t)
        self.L(0)
        self.L(1, up(r[0]))
        self.L(2, up(r[1]))
        self.L(3)
        self.L(4, FadeIn(c))
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, (("UDP: a postcard, whole or not at all", BLUE),
                     ("nobody confirms: set a time limit, ask again", RED),
                     ("DNS: one small question, one small answer", GREEN),
                     ("a random ticket number keeps liars out", YELLOW)),
              "Next: IP, and how a packet finds its way", gap=1)
