"""crypto02 scenes. Terminal text is copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, coreutils 9.4, Python 3.12); shortened output says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, coreutils 9.4, Python 3.12)"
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


def hide(panel, start=0):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def pot(label="", sub=None, w=2.2, h=1.1, color=YELLOW, size=22):
    """The state of the hash: 'the pot'."""
    return box(label, w, h, color, size=size, sub=sub, subsize=18)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  02", 20, BLUE, weight="BOLD")
        big = T("Hash functions", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        s = VGroup(box("secret", 2.2, 1.0, RED, size=26), box("message", 3.0, 1.0, BLUE, size=26)).arrange(RIGHT, buff=0)
        h = box("hash", 2.2, 1.0, YELLOW, size=26)
        o = box("tag", 2.2, 1.0, GREEN, size=26)
        r = row(s, h, o, buff=1.1)
        n = chip("we'll forge one, without the secret", RED, 26)
        fit(stack(kick, big, bar, r, n, buff=0.5), top=3.3)
        a1, a2 = arrow(s, h, how="right"), arrow(h, o, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(s))
        self.L(1, [GrowArrow(a1), FadeIn(h)], [GrowArrow(a2), FadeIn(o)])
        self.L(2, Indicate(s[0], color=RED))
        self.L(3)
        self.L(4, up(n))
        self.L(5, Indicate(h, color=YELLOW))
        self.L(6, GrowFromEdge(bar, LEFT))


class Fingerprint(Sec):
    SID = "fingerprint"

    def body(self):
        t = title("A fingerprint for data")
        p1, p2 = box("a person", 4.0, 1.2, DIM, size=26), box("a fingerprint", 3.2, 0.9, DIM, size=24)
        f, h, d = box("a file, any size", 4.0, 1.5, BLUE, size=28), box("hash", 2.2, 1.1, YELLOW, size=28), \
            box("digest", 3.2, 0.9, GREEN, size=28)
        r2 = row(f, h, d, buff=1.2)
        p1.move_to([f.get_x(), 1.9, 0])
        p2.move_to([d.get_x(), 1.9, 0])
        n = row(chip("same file, same digest", GREEN, 24), chip("no key, anyone can do it", RED, 24), buff=0.7)
        n.next_to(r2, DOWN, buff=0.7)
        fit(VGroup(p1, p2, r2, n))
        ap, a1, a2 = arrow(p1, p2, how="right"), arrow(f, h, how="right"), arrow(h, d, how="right")
        self.add(t)
        self.L(0, FadeIn(p2))
        self.L(1, [FadeIn(p1), GrowArrow(ap)])
        self.L(2)
        self.L(3, FadeIn(h))
        self.L(4, [FadeIn(f), GrowArrow(a1)])
        self.L(5, [GrowArrow(a2), FadeIn(d)])
        self.L(6, Indicate(d, color=GREEN))
        self.L(7, up(n[0]))
        self.L(8)
        self.L(9, up(n[1]))


SUM = ["$ cat order.txt",
       "pay 100 EUR to alice",
       "$ sha256sum order.txt",
       "02d442291398a9e337df70ada77491c894253bed6d7f13a8b8066f890df88cb1  order.txt",
       "$ head -c 100000000 /dev/zero | sha256sum",
       "a993f8c574e0fea8c1cdcbcd9408d9e2e107ee6e4d120edcfa11decd53fa0cae  -"]


class Sum(Sec):
    SID = "sum"

    def body(self):
        t = title("Trying it with sha256sum")
        tm = fit(term(SUM, 22, head=ENV))
        hide(tm)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 0, 2))
        self.L(2, show(tm, 2, 4))
        self.L(3)
        self.L(4, Create(h := hl(tm.lines[3], GREEN)))
        self.L(5, FadeOut(h), show(tm, 4))
        self.L(6, show(tm, 5))
        self.L(7, Create(VGroup(hl(tm.lines[3], GREEN), hl(tm.lines[5], GREEN))))
        self.L(8)


class Avalanche(Sec):
    SID = "avalanche"

    def body(self):
        t = title("One small change")

        def r(word, last, c, a, b):
            w = T(word + last, 30, mono=True)
            w[-1].set_color(c)
            return stack(w, stack(T(a, 24, c, mono=True), T(b, 24, c, mono=True), buff=0.1), buff=0.25)

        x = r("pay 100 EUR to alic", "e", BLUE, "744f935ce1d0f599db2b5476b9d805e7", "15f8fa77045c2653ebfa7e69e17e0e94")
        y = r("pay 100 EUR to alic", "d", RED, "dc5c8d481b96261f8e51ba26e2b2e190", "04838576d9b07e49fc944999e45a93a4")
        n = chip("127 of 256 bits changed", YELLOW, 26)
        fit(stack(x, y, n, buff=0.55))
        self.add(t)
        self.L(0, FadeIn(x))
        self.L(1, FadeIn(y[0]))
        self.L(2, Indicate(y[0][-1], color=RED))
        self.L(3, FadeIn(y[1]))
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7)


class OneWay(Sec):
    SID = "oneway"

    def body(self):
        t = title("Promise one: it only goes one way")
        a, b = box("file", 3.2, 1.6, BLUE, size=32), box("fingerprint", 3.6, 1.2, GREEN, size=30)
        r = row(a, b, buff=4.4)
        n = chip("one-way function", PURPLE, 28)
        fit(stack(r, n, buff=1.3))
        x1, x2, y = a.get_right()[0] + 0.15, b.get_left()[0] - 0.15, r.get_y()
        f = Line([x1, y + 0.35, 0], [x2, y + 0.35, 0], color=GREEN, stroke_width=5).add_tip(tip_length=0.22, tip_width=0.2)
        k = Line([x2, y - 0.35, 0], [x1, y - 0.35, 0], color=RED, stroke_width=5).add_tip(tip_length=0.22, tip_width=0.2)
        fl, kl = T("easy", 26, GREEN).next_to(f, UP, buff=0.15), T("hopeless", 26, RED).next_to(k, DOWN, buff=0.15)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(b)])
        self.L(2, [Create(f), FadeIn(fl)])
        self.L(3, [Create(k), FadeIn(kl)])
        self.L(4, up(n))
        self.L(5, Indicate(b, color=GREEN))
        self.L(6)
        self.L(7, Indicate(a, color=BLUE))
        self.L(8)


class Collision(Sec):
    SID = "collision"

    def body(self):
        t = title("Promise two: no twins")
        a, b = box("one file", 4.4, 1.0, BLUE, size=26), box("another file", 4.4, 1.0, PURPLE, size=26)
        d = box("same fingerprint", 4.4, 1.2, RED, size=28)
        r = row(stack(a, b, buff=0.9), d, buff=2.4)
        n = chip("a collision", RED, 28)
        fit(stack(r, n, buff=0.7))
        a1 = Line(a.get_right() + RIGHT * 0.1, d.get_left() + LEFT * 0.1 + UP * 0.25, color=DIM, stroke_width=4).add_tip(tip_length=0.2, tip_width=0.2)
        a2 = Line(b.get_right() + RIGHT * 0.1, d.get_left() + LEFT * 0.1 + DOWN * 0.25, color=DIM, stroke_width=4).add_tip(tip_length=0.2, tip_width=0.2)
        c1 = box("the nice contract", 4.4, 1.0, GREEN, size=26).scale_to_fit_width(a.width).move_to(a)
        c2 = box("the nasty contract", 4.4, 1.0, RED, size=26).scale_to_fit_width(b.width).move_to(b)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)])
        self.L(1, [Create(a1), Create(a2), FadeIn(d)])
        self.L(2, up(n))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, Indicate(d, color=RED))
        self.L(7, [FadeOut(a), FadeOut(b), FadeIn(c1), FadeIn(c2)])
        self.L(8, Indicate(c2, color=RED))


class Birthday(Sec):
    SID = "birthday"

    def body(self):
        t = title("A room full of birthdays")
        ppl = VGroup(*[box(str(i + 1), 0.75, 0.75, BLUE, size=22) for i in range(23)])
        ppl.arrange_in_grid(rows=3, cols=8, buff=0.25)
        n = chip("23 people: more likely than not", GREEN, 28)
        fit(stack(ppl, n, buff=0.8))
        i, j = 5, 18
        ln = Line(ppl[i].get_center(), ppl[j].get_center(), color=YELLOW, stroke_width=5)
        ln.set_z_index(-1)
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(p) for p in ppl], lag_ratio=0.1, run_time=3))
        self.L(2)
        self.L(3, up(n))
        self.L(4, Indicate(ppl[i], color=YELLOW))
        self.L(5, [ppl[i][0].animate.set_stroke(YELLOW, width=6), ppl[j][0].animate.set_stroke(YELLOW, width=6), Create(ln)])
        self.L(6)
        self.L(7)
        self.L(8)


class Small(Sec):
    SID = "small"

    def body(self):
        t = title("Tiny fingerprints, 16 bits")
        W = 10.0
        b1 = Rectangle(width=W, height=0.8, color=BLUE, fill_color=BLUE, fill_opacity=0.5, stroke_width=0)
        b2 = Rectangle(width=W * 94 / 27912, height=0.8, color=RED, fill_color=RED, fill_opacity=0.9, stroke_width=0)
        l1, l2 = T("hit one particular value", 26), T("any two that match", 26)
        n1, n2 = T("27,912 tries", 30, BLUE, weight="BOLD"), T("94 tries", 30, RED, weight="BOLD")
        cap = T("demo/birthday.py, one random run", 18, DIM)
        g = stack(l1, b1, l2, b2, buff=0.3, aligned_edge=LEFT)
        VGroup(l2, b2).shift(DOWN * 0.5)
        n1.move_to(b1)
        n2.next_to(b2, RIGHT, buff=0.3)
        cap.next_to(b2, DOWN, buff=0.5).align_to(b1, LEFT)
        fit(VGroup(g, n1, n2, cap))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(cap))
        self.L(2, FadeIn(l1))
        self.L(3, GrowFromEdge(b1, LEFT), FadeIn(n1))
        self.L(4, FadeIn(l2))
        self.L(5, [FadeIn(b2), FadeIn(n2)])
        self.L(6)
        self.L(7)


class Broken(Sec):
    SID = "broken"

    def body(self):
        t = title("When somebody finds a shortcut")
        g = VGroup()
        for name, what, c in (("MD5", "2004: real collisions", RED), ("SHA-1", "2017: two PDFs, one fingerprint", RED),
                              ("SHA-256", "a good choice today", GREEN)):
            g.add(row(box(name, 3.0, 1.0, c, size=30), T(what, 30), buff=0.6))
        g.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g[0]))
        self.L(3, FadeIn(g[1][0]))
        self.L(4)
        self.L(5, FadeIn(g[1][1]))
        self.L(6, [g[0].animate.set_opacity(0.45), g[1].animate.set_opacity(0.45)])
        self.L(7, FadeIn(g[2]))
        self.L(8, Indicate(g[2][0], color=GREEN))


class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("One block at a time")
        ps = VGroup(pot("the base"), pot("stirred"), pot("stirred"), pot("fingerprint", color=GREEN)).arrange(RIGHT, buff=1.1)
        bs = VGroup(*[box(f"block {i + 1}", 2.0, 0.8, BLUE, size=22, sub="64 bytes", subsize=16) for i in range(3)])
        for i, b in enumerate(bs):
            b.next_to(ps[i + 1], UP, buff=1.1)
        fit(VGroup(ps, bs))
        ar = [arrow(ps[i], ps[i + 1], how="right") for i in range(3)]
        dn = [arrow(bs[i], ps[i + 1], BLUE, how="down") for i in range(3)]
        cap = T("the pot", 24, YELLOW).next_to(ps[0], DOWN, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(b) for b in bs], lag_ratio=0.3, run_time=1.5))
        self.L(2, FadeIn(cap))
        self.L(3, FadeIn(ps[0]))
        self.L(4, GrowArrow(dn[0]), [GrowArrow(ar[0]), FadeIn(ps[1])])
        self.L(5, GrowArrow(dn[1]), [GrowArrow(ar[1]), FadeIn(ps[2])])
        self.L(6)
        self.L(7, GrowArrow(dn[2]), [GrowArrow(ar[2]), FadeIn(ps[3])])
        self.L(8, Indicate(ps[3], color=GREEN))


class Padding(Sec):
    SID = "padding"

    def body(self):
        t = title("Filling up the last block")
        g = VGroup(box("abc", 1.8, 1.2, BLUE, size=28, sub="message", subsize=18),
                   box("80", 1.4, 1.2, YELLOW, size=28, sub="marker", subsize=18),
                   box("00 00 ... 00", 4.6, 1.2, DIM, size=28, sub="zeros", subsize=18),
                   box("18", 2.6, 1.2, GREEN, size=28, sub="length, 24 bits", subsize=18)).arrange(RIGHT, buff=0)
        cap = T("one block, 64 bytes (values in hex)", 22, DIM)
        n = chip("padding: 61 bytes, and no secrets", YELLOW, 26)
        fit(stack(cap, g, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(cap), FadeIn(g[0])])
        self.L(2)
        self.L(3, LaggedStart(*[FadeIn(x) for x in g[1:]], lag_ratio=0.9, run_time=3.5))
        self.L(4, Create(h := hl(VGroup(*g[1:]))))
        self.L(5, up(n))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h))


STATE = ["chain 0 (IV) : 6a09e667 bb67ae85 3c6ef372 a54ff53a ...",
         "chain 1      : 512a3655 60bc7a31 4b8c1ab6 de4b266e ...",
         "chain 2      : cf765b05 9f2d66ae 866a1679 ca318364 ...",
         "digest       : cf765b059f2d66ae866a1679ca318364..."]


class State(Sec):
    SID = "state"

    def body(self):
        t = title("What's in the pot?")
        tm = term(["$ python3 sha256.py 'pay 100 EUR to alice, and this line ...'"] + STATE, 24, head=SHORT)
        n = chip("the fingerprint is the whole pot", RED, 28)
        fit(stack(tm, n, buff=0.8))
        hide(tm)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0))
        self.L(1, show(tm, 1))
        self.L(2, show(tm, 2))
        self.L(3, show(tm, 3))
        self.L(4, show(tm, 4))
        self.L(5, Create(hl(VGroup(tm.lines[3], tm.lines[4]), GREEN)))
        self.L(6)
        self.L(7, up(n))
        self.L(8)


def server_row():
    s = VGroup(box("secret", 2.0, 0.95, RED, size=24), box("to=alice&amount=100", 4.4, 0.95, BLUE, size=22)).arrange(RIGHT, buff=0)
    return s


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("Back to the server")
        s, tg = server_row(), box("tag", 2.4, 0.95, YELLOW, size=26)
        r = row(s, tg, buff=2.0)
        who = row(chip("the attacker sees this", DIM, 24), buff=0)
        n = chip("the tag is the pot", RED, 28)
        g = stack(r, who, n, buff=0.8)
        fit(g)
        a = arrow(s, tg, how="right")
        al = T("SHA-256", 20, DIM).next_to(a, UP, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s[0]), [GrowArrow(a), FadeIn(al), FadeIn(tg)])
        self.L(2, FadeIn(s[1]))
        self.L(3, Indicate(tg, color=YELLOW))
        self.L(4, up(who), Create(VGroup(hl(s[1]), hl(tg))))
        self.L(5, Indicate(s[0], color=RED))
        self.L(6)
        self.L(7, up(n))


class Extend(Sec):
    SID = "extend"

    def body(self):
        t = title("Keep cooking")
        s = server_row()
        pd = box("padding", 1.9, 0.95, DIM, size=22)
        msg = VGroup(s[0], s[1], pd).arrange(RIGHT, buff=0)
        ex = box("&to=mallory&amount=1000000", 5.8, 0.95, PURPLE, size=22)
        tg, nt = box("old tag", 2.4, 0.95, YELLOW, size=24), box("new tag", 2.4, 0.95, GREEN, size=24)
        VGroup(msg, tg).arrange(RIGHT, buff=1.0).move_to([0, 1.7, 0])
        nt.move_to([tg.get_x(), -0.1, 0])
        ex.move_to([msg.get_right()[0] - ex.width / 2, -0.1, 0])
        n = chip("length extension", RED, 28).move_to([0, -1.7, 0])
        fit(VGroup(msg, tg, nt, ex, n))
        a1, a2, a3 = arrow(msg, tg, how="right"), arrow(tg, nt, YELLOW, how="down"), arrow(ex, nt, PURPLE, how="right")
        self.add(t, s[0], s[1], pd, a1)
        self.L(0, FadeIn(tg))
        self.L(1, FadeIn(ex))
        self.L(2, [GrowArrow(a2), GrowArrow(a3)], FadeIn(nt))
        self.L(3, Indicate(nt, color=GREEN))
        self.L(4, LaggedStart(Indicate(s[1], color=BLUE), Indicate(pd), Indicate(ex, color=PURPLE), lag_ratio=0.8, run_time=3.5))
        self.L(5, Create(h := hl(pd)))
        self.L(6, Transform(h, hl(s[0], RED)))
        self.L(7)
        self.L(8, FadeOut(h), up(n))


FORGE = ["$ python3 length_ext.py",
         "observed message : to=alice&amount=100",
         "forged message   : to=alice&amount=100\\x80\\x00 ... &to=mallory&amount=1000000",
         "naive server     : ACCEPTED",
         "HMAC server      : rejected"]


class Forged(Sec):
    SID = "forged"

    def body(self):
        t = title("The forgery")
        tm = fit(term(FORGE[:4], 24, head=SHORT))
        hide(tm)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1))
        self.L(2, show(tm, 2))
        self.L(3, Create(h := hl(tm.lines[2], PURPLE)))
        self.L(4, FadeOut(h))
        self.L(5, [show(tm, 3), Create(hl(tm.lines[3], RED))])
        self.L(6)
        self.L(7)
        self.L(8)


class Hmac(Sec):
    SID = "hmac"

    def body(self):
        t = title("The right tool: HMAC")
        r1 = row(VGroup(box("key", 1.8, 0.9, RED), box("message", 3.0, 0.9, BLUE)).arrange(RIGHT, buff=0),
                 box("inner hash", 3.2, 0.9, YELLOW, sub="stays inside", subsize=16), buff=1.6)
        r2 = row(VGroup(box("key", 1.8, 0.9, RED), box("inner hash", 3.0, 0.9, YELLOW)).arrange(RIGHT, buff=0),
                 box("tag", 3.2, 0.9, GREEN), buff=1.6)
        tm = term(["naive server     : ACCEPTED", "HMAC server      : rejected"], 24, head=SHORT)
        fit(stack(r1, r2, tm, buff=0.65))
        a1, a2 = arrow(r1[0], r1[1], how="right"), arrow(r2[0], r2[1], how="right")
        hide(tm, 1)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(r1[0]), [GrowArrow(a1), FadeIn(r1[1])])
        self.L(4, FadeIn(r2[0]), [GrowArrow(a2), FadeIn(r2[1])])
        self.L(5, Indicate(r1[1], color=YELLOW))
        self.L(6, Indicate(r2[1], color=GREEN))
        self.L(7, FadeIn(tm), show(tm, 1))
        self.L(8, Create(hl(tm.lines[1], GREEN)))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("All together")
        g = VGroup(*[box(s, 9.6, 0.8, c, size=26) for s, c in (
            ("a hash is a one-way fingerprint", BLUE),
            ("nobody should find two files that share one", YELLOW),
            ("SHA-256 hands you the whole pot", PURPLE),
            ("secret + message: use HMAC", GREEN))]).arrange(DOWN, buff=0.25)
        nx = chip("next: symmetric encryption, and a picture that won't hide", BLUE, 24)
        fit(stack(g, nx, buff=0.5))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(nx))
        self.L(7)
