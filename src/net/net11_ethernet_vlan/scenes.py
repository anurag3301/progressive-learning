"""net11 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
Python 3.12). The frames are hand-made and the switch is a toy model; panels that show only some
lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, Python 3.12)"
TOP, BOT = 2.5, -2.45
TO, FROM, KIND, DATA, TAG = BLUE, GREEN, PURPLE, FG, YELLOW


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def hide(p, start=1):
    for ln in p.lines[start:]:
        ln.set_opacity(0)


def show(p, a, b=None):
    return VGroup(*p.lines[a:b or a + 1]).animate.set_opacity(1)


def envelope(tag=False, scale=1.0):
    """The frame as a row of labelled fields; widths are not to scale."""
    parts = [box("to", 2.3, 1.2, TO, size=26, sub="6 bytes", subsize=18),
             box("from", 2.3, 1.2, FROM, size=26, sub="6 bytes", subsize=18)]
    if tag:
        parts.append(box("sticker", 2.1, 1.2, TAG, size=26, sub="4 bytes", subsize=18))
    parts += [box("kind", 1.9, 1.2, KIND, size=26, sub="2 bytes", subsize=18),
              box("what's inside", 3.6, 1.2, DIM, size=26, sub="the letter", subsize=18)]
    return row(*parts, buff=0.08).scale(scale)


def host(name, color=BLUE, sub=None):
    return box(name, 2.3, 0.95, color, size=24, sub=sub, subsize=17)


def four(cols=(BLUE, BLUE, BLUE, BLUE), third="Cleo"):
    """A switch with four computers under it. Returns (group, switch, hosts)."""
    sw = box("switch", 11.0, 0.9, DIM, size=26)
    hs = row(*[host(n, c, f"port {i + 1}") for i, (n, c) in enumerate(zip(("Anna", "Ben", third, "Dan"), cols))], buff=0.6)
    return stack(sw, hs, buff=1.1), sw, hs


def cables(sw, hs):
    """Straight lines from each computer up to the switch (call after the final layout)."""
    return VGroup(*[Line(h.get_top(), [h.get_x(), sw.get_bottom()[1], 0], color=h[0].get_stroke_color(), stroke_width=5)
                    for h in hs])


class S(Sec):
    def play_all(self, n, steps):
        """n sentences; steps maps a sentence number to its animations (none = just listen)."""
        for k in range(n):
            self.L(k, *steps.get(k, ()))


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  11", 20, BLUE, weight="BOLD")
        big = T("Ethernet and VLANs", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        layers = stack(box("ports: TCP and UDP", 5.4, 0.7, DIM, size=23), box("addresses: IP", 5.4, 0.7, DIM, size=23),
                       box("the cable: Ethernet", 5.4, 0.7, GREEN, size=23), buff=0.1)
        fit(stack(kick, big, bar, layers, buff=0.5), top=3.3)
        self.play_all(7, {
            0: [[FadeIn(kick), Write(big, run_time=1.2)]],
            1: [GrowFromEdge(bar, LEFT)],
            3: [[FadeIn(layers[0]), FadeIn(layers[1])]],
            4: [FadeIn(layers[2])],
        })


class Envelope(S):
    SID = "envelope"

    def body(self):
        t = title("A frame is an envelope")
        e = envelope()
        n = chip("one frame, as it goes over the cable", BLUE, 25)
        fit(stack(e, n, buff=0.9))
        self.add(t)
        self.play_all(11, {
            1: [FadeIn(e[0])],
            2: [FadeIn(e[1])],
            3: [FadeIn(e[3])],
            4: [up(n)],
            7: [FadeIn(e[2])],
            8: [Indicate(e[2], color=KIND, scale_factor=1.08)],
        })


class Mac(S):
    SID = "mac"

    def body(self):
        t = title("The MAC address")
        m = cells(["02", "00", "00", "00", "00", "0a"], w=1.2, h=1.0, size=32, color=GREEN)
        col = T("02:00:00:00:00:0a", 36, mono=True)
        r = row(box("IP address", 4.4, 1.0, DIM, size=25, sub="on the letter", subsize=18),
                box("MAC address", 4.4, 1.0, GREEN, size=25, sub="on the envelope", subsize=18), buff=0.8)
        fit(stack(r, m, col, buff=0.6))
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(r[0])],
            2: [FadeIn(r[1])],
            3: [FadeIn(m)],
            5: [FadeIn(col)],
        })


class Two(S):
    SID = "two"

    def body(self):
        t = title("Why two addresses?")
        hops = row(box("you", 2.3, 1.0, BLUE, size=25), box("router", 2.3, 1.0, DIM, size=25),
                   box("router", 2.3, 1.0, DIM, size=25), box("friend", 2.3, 1.0, BLUE, size=25), buff=1.3)
        ip = box("IP: from you, to your friend", 11.5, 0.8, BLUE, size=25)
        macs = row(*[box(f"envelope {i}", 2.6, 0.7, GREEN, size=21) for i in (1, 2, 3)], buff=1.0)
        fit(stack(ip, hops, macs, buff=0.75))
        for i, m in enumerate(macs):
            m.set_x((hops[i].get_x() + hops[i + 1].get_x()) / 2)
        ars = [arrow(hops[i], hops[i + 1], how="right") for i in range(3)]
        self.add(t)
        self.play_all(9, {
            1: [[FadeIn(h) for h in hops]],
            2: [FadeIn(ip)],
            3: [[GrowArrow(ars[0]), FadeIn(macs[0])]],
            4: [[GrowArrow(ars[1]), FadeIn(macs[1])], [GrowArrow(ars[2]), FadeIn(macs[2])]],
            6: [Indicate(ip, color=BLUE, scale_factor=1.04)],
            7: [Indicate(macs, color=GREEN, scale_factor=1.04)],
        })


def dump(vals, w=0.74):
    return cells(vals, w=w, h=0.8, size=22, color=DIM)


def paint(cs, a, b, color):
    return [c[0].animate.set_stroke(color) for c in cs[a:b]] + [c[1].animate.set_color(color) for c in cs[a:b]]


PLAIN = "02 00 00 00 00 0b 02 00 00 00 00 0a 08 00 68 65 6c 6c 6f".split()
TAGGED = "02 00 00 00 00 0b 02 00 00 00 00 0a 81 00 00 14 08 00 68 65 6c 6c 6f".split()


class Bytes(S):
    SID = "bytes"

    def body(self):
        t = title("The first bytes of our frame", "hand-made, hexadecimal (demo/plain.bin)")
        d = dump(PLAIN, w=0.66)
        fit(d, top=1.6, bottom=-1.2)
        labs = []
        for s, a, b, c in (("to", 0, 6, TO), ("from", 6, 12, FROM), ("kind", 12, 14, KIND), ("h e l l o", 14, 19, YELLOW)):
            labs.append(T(s, 26, c).next_to(VGroup(*d[a:b]), DOWN, buff=0.35))
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(d)],
            4: [[*paint(d, 0, 6, TO), FadeIn(labs[0])]],
            5: [[*paint(d, 6, 12, FROM), FadeIn(labs[1])]],
            6: [[*paint(d, 12, 14, KIND), FadeIn(labs[2])]],
            7: [[*paint(d, 14, 19, YELLOW)]],
            9: [FadeIn(labs[3])],
        })


class Decode(S):
    SID = "decode"

    def body(self):
        t = title("Reading the front")
        c = code(["print(\"to:     \", mac(frame[0:6]))",
                  "print(\"from:   \", mac(frame[6:12]))",
                  "kind = int.from_bytes(frame[12:14], \"big\")",
                  "rest = frame[14:]"], 27, head="demo/frame.py (excerpt)", language="python")
        e = envelope(scale=0.85)
        fit(stack(c, e, buff=0.7))
        self.add(t)
        h = hl(VGroup(*c.lines[0:2]), BLUE)
        self.play_all(9, {
            0: [FadeIn(c)],
            2: [Create(h)],
            3: [Transform(h, hl(c.lines[2], KIND))],
            4: [Transform(h, hl(c.lines[3]))],
            6: [FadeOut(h), FadeIn(e)],
        })


class DecodeRun(S):
    SID = "decode_run"

    def body(self):
        t = title("There's our envelope")
        p = term(["$ python3 frame.py plain.bin", "to:      02:00:00:00:00:0b", "from:    02:00:00:00:00:0a",
                  "inside:  IPv4", "data:    hello"], 29, head=ENV)
        n = chip("14 bytes on the front", GREEN, 25)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.play_all(8, {
            0: [FadeIn(p)],
            1: [show(p, 1)],
            2: [show(p, 2)],
            3: [show(p, 3)],
            4: [show(p, 4)],
            5: [up(n)],
        })


class Switch(S):
    SID = "switch"

    def body(self):
        t = title("The switch")
        g, sw, hs = four()
        fit(g)
        cb = cables(sw, hs)
        q = T("?", 40, YELLOW, weight="BOLD").move_to([(hs[1].get_x() + hs[2].get_x()) / 2, (sw.get_bottom()[1] + hs.get_top()[1]) / 2, 0])
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(sw)],
            3: [[*[FadeIn(h) for h in hs], *[Create(c) for c in cb]]],
            4: [Indicate(hs[0], color=GREEN, scale_factor=1.1)],
            6: [FadeIn(q)],
        })


class Learn(S):
    SID = "learn"

    def body(self):
        t = title("It learns by watching")
        g, sw, hs = four()
        tab = row(box("Anna: port 1", 3.6, 0.8, GREEN, size=24), box("Ben: port 2", 3.6, 0.8, GREEN, size=24), buff=0.5)
        fit(stack(tab, g, buff=0.55))
        cb = cables(sw, hs)
        self.add(t, sw, hs, cb)
        self.play_all(9, {
            1: [cb[0].animate.set_color(GREEN)],
            3: [FadeIn(tab[0])],
            5: [[c.animate.set_color(YELLOW) for c in cb[1:]]],
            6: [[cb[2].animate.set_color(DIM), cb[3].animate.set_color(DIM), cb[1].animate.set_color(GREEN)]],
            8: [FadeIn(tab[1])],
        })


class LearnRun(S):
    SID = "learn_run"

    def body(self):
        t = title("Watch it think")
        p = term(["$ python3 switch.py  # shortened", "anna -> ben: unknown, so ports [2, 3, 4]", "ben -> anna: port 1",
                  "anna -> ben: port 2"], 28, head="a toy switch, not a real one  (small VPS, Python 3.12)")
        n = chip("nobody had to set anything up", GREEN, 25)
        fit(stack(p, n, buff=0.7))
        hide(p)
        self.add(t)
        self.play_all(11, {
            0: [FadeIn(p)],
            2: [show(p, 1)],
            4: [show(p, 2)],
            6: [show(p, 3)],
            8: [up(n)],
        })


class Problem(S):
    SID = "problem"

    def body(self):
        t = title("All in the same room")
        g, sw, hs = four((BLUE, BLUE, RED, BLUE), third="camera")
        n = chip("a second switch, and a second cable?", DIM, 25)
        fit(stack(g, n, buff=0.6))
        cb = cables(sw, hs)
        self.add(t, sw, cb, hs)
        self.play_all(10, {
            2: [Indicate(hs[2], color=RED, scale_factor=1.1)],
            4: [Indicate(hs[0], color=BLUE, scale_factor=1.1)],
            6: [up(n)],
            8: [FadeOut(n)],
        })


class Vlan(S):
    SID = "vlan"

    def body(self):
        t = title("One box, two networks")
        s10 = box("network 10", 5.4, 0.9, GREEN, size=26)
        s20 = box("network 20", 5.4, 0.9, YELLOW, size=26)
        sw = row(s10, s20, buff=0.3)
        hs = row(*[host(n, c, f"port {i + 1}") for i, (n, c) in
                   enumerate((("Anna", GREEN), ("Ben", GREEN), ("camera", YELLOW), ("camera", YELLOW)))], buff=0.6)
        n = chip("VLAN: a virtual network", BLUE, 26)
        fit(stack(n, sw, hs, buff=0.8))
        cb = cables(sw, hs)
        self.add(t)
        self.play_all(10, {
            0: [FadeIn(n)],
            1: [FadeIn(s10), [FadeIn(hs[0]), FadeIn(hs[1]), Create(cb[0]), Create(cb[1])]],
            2: [FadeIn(s20), [FadeIn(hs[2]), FadeIn(hs[3]), Create(cb[2]), Create(cb[3])]],
            5: [Indicate(hs[1], color=GREEN, scale_factor=1.1)],
            6: [Indicate(hs[2], color=YELLOW, scale_factor=1.1)],
        })


class VlanRun(S):
    SID = "vlan_run"

    def body(self):
        t = title("The toy, cut in two")
        p = term(["$ python3 switch.py  # shortened", "two VLANs", "anna -> ben: unknown, so ports [2]",
                  "camera -> anna: unknown, so ports [4]"], 28, head="a toy switch, not a real one  (small VPS, Python 3.12)")
        r = row(box("network 10", 4.4, 1.0, GREEN, size=25, sub="Anna: port 1", subsize=19),
                box("network 20", 4.4, 1.0, YELLOW, size=25, sub="no Anna here", subsize=19), buff=0.6)
        fit(stack(p, r, buff=0.7))
        hide(p)
        self.add(t)
        self.play_all(9, {
            0: [FadeIn(p), show(p, 1)],
            3: [show(p, 2)],
            6: [FadeIn(r[0])],
            7: [FadeIn(r[1])],
            8: [show(p, 3)],
        })


def floors():
    """Two switches with one cable between them, an Anna or Ben and a camera on each floor."""
    rows = VGroup()
    for name, person in (("upstairs", "Anna"), ("downstairs", "Ben")):
        rows.add(row(host(person, GREEN), box(name, 3.6, 0.95, DIM, size=24, sub="switch", subsize=17),
                     host("camera", YELLOW), buff=1.0))
    return rows.arrange(DOWN, buff=1.9)


def links(f):
    return VGroup(*[Line(r[0].get_right(), r[1].get_left(), color=GREEN, stroke_width=5) for r in f],
                  *[Line(r[1].get_right(), r[2].get_left(), color=YELLOW, stroke_width=5) for r in f])


class Cable(S):
    SID = "cable"

    def body(self):
        t = title("Two switches, one cable")
        f = floors()
        fit(f)
        lk = links(f)
        trunk = Line(f[0][1].get_bottom(), f[1][1].get_top(), color=BLUE, stroke_width=9)
        q = chip("to, from ... but which network?", YELLOW, 22).move_to([3.4, trunk.get_center()[1], 0])
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(f[0][1]), FadeIn(f[1][1])],
            2: [[*[FadeIn(r[i]) for r in f for i in (0, 2)], *[Create(x) for x in lk]]],
            3: [Create(trunk)],
            6: [FadeIn(q)],
        })


class Tag(S):
    SID = "tag"

    def body(self):
        t = title("The sticker", "the same frame, without and with a VLAN tag (demo/out.txt)")
        a, b = dump(PLAIN, w=0.56), dump(TAGGED, w=0.56)
        g = stack(a, b, buff=1.3, aligned_edge=LEFT)
        fit(g, top=1.5, bottom=-1.5)
        for d, parts in ((a, ((0, 6, TO), (6, 12, FROM), (12, 14, KIND))),
                         (b, ((0, 6, TO), (6, 12, FROM), (16, 18, KIND)))):
            for i, j, c in parts:
                for x in d[i:j]:
                    x[0].set_stroke(c)
                    x[1].set_color(c)
        mark = T("a sticker follows", 21, TAG)
        mark.next_to(VGroup(*b[12:14]), UP, buff=0.2)
        num = T("VLAN 20", 21, TAG).next_to(VGroup(*b[14:16]), DOWN, buff=0.2)
        h = hl(VGroup(*b[16:23]), GREEN)
        self.add(t)
        self.play_all(9, {
            2: [FadeIn(a)],
            3: [FadeIn(b)],
            4: [[*paint(b, 12, 14, TAG)]],
            5: [FadeIn(mark)],
            6: [[*paint(b, 14, 16, TAG), FadeIn(num)]],
            7: [Create(h)],
        })


class TagRun(S):
    SID = "tag_run"

    def body(self):
        t = title("One small question")
        c = code(["if kind == 0x8100:                              # a VLAN tag",
                  "    tag = int.from_bytes(frame[14:16], \"big\")",
                  "    print(\"vlan:   \", tag & 0x0FFF)             # the number",
                  "    kind = int.from_bytes(frame[16:18], \"big\")",
                  "    rest = frame[18:]"], 23, head="demo/frame.py (comments shortened)", language="python")
        p = term(["$ python3 frame.py tagged.bin  # shortened", "from:    02:00:00:00:00:0a", "vlan:    20", "inside:  IPv4",
                  "data:    hello"], 23, head=ENV)
        fit(stack(c, p, buff=0.35))
        hide(p)
        self.add(t)
        h = hl(c.lines[0])
        self.play_all(9, {
            0: [FadeIn(c)],
            1: [Create(h)],
            2: [Transform(h, hl(VGroup(*c.lines[1:5])))],
            3: [FadeIn(p), show(p, 2)],
            4: [show(p, 1), show(p, 3, 5)],
        })


class Trip(S):
    SID = "trip"

    def body(self):
        t = title("All the way down")
        f = floors()
        fit(f)
        lk = links(f)
        trunk = Line(f[0][1].get_bottom(), f[1][1].get_top(), color=BLUE, stroke_width=9)
        y = trunk.get_center()[1]
        ten = box("10", 1.3, 0.7, GREEN, size=26).move_to([-1.3, y, 0])
        twenty = box("20", 1.3, 0.7, YELLOW, size=26).move_to([1.3, y, 0])
        env = box("envelope", 2.1, 0.6, GREEN, size=21).move_to([f[0][0].get_x(), y + 0.45, 0])
        self.add(t, f, lk, trunk)
        self.play_all(10, {
            1: [Indicate(f[0][0], color=GREEN), Indicate(f[1][0], color=GREEN)],
            2: [FadeIn(env)],
            4: [[FadeOut(env), FadeIn(ten)]],
            5: [FadeIn(twenty)],
            7: [Indicate(ten, color=GREEN, scale_factor=1.2)],
            8: [FadeOut(ten), Indicate(f[1][0], color=GREEN)],
        })


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("a frame", "an envelope: to, from, and what's inside", BLUE),
                 ("its address", "only for the next stop", GREEN),
                 ("a switch", "learns who sits where, by watching", PURPLE),
                 ("a VLAN", "a small number that keeps networks apart", YELLOW)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in networking: how TCP shares the road", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            3: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            4: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            6: [up(nx)],
        })
