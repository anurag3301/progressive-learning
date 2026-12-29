"""crypto03 scenes. Terminal text is copied from demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12); $K, $IV and $CTR stand for the public test values of
NIST SP 800-38A. The padlock images in assets/ are written by demo/run.sh."""
from manim import (
    DOWN, LEFT, RESAMPLING_ALGORITHMS, RIGHT, UP, Create, FadeIn, FadeOut, Group, GrowArrow,
    GrowFromEdge, ImageMobject, Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13)"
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


def img(name, h=3.0, label=None, color=FG):
    im = ImageMobject(f"assets/{name}.png")
    im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    im.set_height(h)
    g = Group(im)
    if label:
        g.add(T(label, 24, color).next_to(im, DOWN, buff=0.18))
    return g


def hexgrid(hexstr, size=24, w=0.9, h=0.68, color=BLUE):
    """4x4 AES state, column-major: byte i goes to row i%4, column i//4."""
    b = [hexstr[i:i + 2] for i in range(0, 32, 2)]
    g = VGroup(*[cells([b[r + 4 * c]], w, h, color, size)[0] for r in range(4) for c in range(4)])
    return g.arrange_in_grid(rows=4, cols=4, buff=0)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  03", 20, BLUE, weight="BOLD")
        big = T("Symmetric encryption", 52, weight="BOLD")
        head = stack(kick, big, buff=0.25).move_to([0, 2.6, 0])
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(head, DOWN, buff=0.25)
        a, b = img("lock_raw", 2.9, "the picture"), img("lock_ecb", 2.9, "encrypted with AES", RED)
        Group(a, b).arrange(RIGHT, buff=1.2).move_to([0, -0.55, 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.0)], FadeIn(a, run_time=0.8))
        self.L(1, FadeIn(b))
        self.L(2)
        self.L(3, Create(h := hl(b[0], RED)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), GrowFromEdge(bar, LEFT))
        self.L(7)


class SharedKey(Sec):
    SID = "sharedkey"

    def body(self):
        t = title("One key, on both sides")
        m, n, o = box("message", 2.8, 1.1, BLUE, size=26), box("noise", 2.8, 1.1, DIM, size=26), box("message", 2.8, 1.1, BLUE, size=26)
        r = row(m, n, o, buff=2.2)
        k1, k2 = box("key", 1.7, 0.8, YELLOW, size=26), box("key", 1.7, 0.8, YELLOW, size=26)
        k1.move_to([(m.get_x() + n.get_x()) / 2, r.get_y() - 1.9, 0])
        k2.move_to([(o.get_x() + n.get_x()) / 2, r.get_y() - 1.9, 0])
        l1, l2 = T("you", 26, DIM).next_to(m, UP, buff=0.3), T("your friend", 26, DIM).next_to(o, UP, buff=0.3)
        fit(VGroup(r, k1, k2, l1, l2))
        a1, a2 = arrow(m, n, how="right"), arrow(n, o, how="right")
        u1 = arrow(k1, Line(a1.get_start(), a1.get_end()), YELLOW, how="up")
        u2 = arrow(k2, Line(a2.get_start(), a2.get_end()), YELLOW, how="up")
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(m), FadeIn(l1)], FadeIn(k1))
        self.L(2, [GrowArrow(a1), GrowArrow(u1)], FadeIn(n))
        self.L(3, [FadeIn(k2), FadeIn(l2)])
        self.L(4, [GrowArrow(a2), GrowArrow(u2)], FadeIn(o))
        self.L(5, Indicate(n))
        self.L(6, [Indicate(k1), Indicate(k2)])
        self.L(7)
        self.L(8)


class Guess(Sec):
    SID = "guess"

    def body(self):
        t = title("Can't you just guess the key?")
        g = VGroup(*[row(T(a, 28, DIM), T(b, 34, c, weight="BOLD"), buff=0.6) for a, b, c in (
            ("1 bit", "2 keys", FG), ("2 bits", "4 keys", FG), ("3 bits", "8 keys", FG),
            ("128 bits", "2 x 2 x 2 ... 128 times", YELLOW))])
        g.arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        for r in g:
            r[1].align_to(g[3][1], LEFT)
        n = chip("the front door is closed", GREEN, 26)
        fit(stack(g, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g[0]))
        self.L(3, FadeIn(g[1]), FadeIn(g[2]))
        self.L(4, FadeIn(g[3]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Block(Sec):
    SID = "block"

    def body(self):
        t = title("AES knows one block")
        a, e, b = box("16 bytes in", 3.2, 1.2, BLUE, size=28), box("AES", 2.4, 1.4, YELLOW, size=34), box("16 bytes out", 3.2, 1.2, PURPLE, size=28)
        r = row(a, e, b, buff=1.4)
        bk = T("like a huge code book, one per key", 26, DIM)
        n = chip("same block in, same block out", RED, 30)
        fit(stack(r, bk, n, buff=0.75))
        a1, a2 = arrow(a, e, how="right"), arrow(e, b, how="right")
        self.add(t)
        self.L(0, FadeIn(e))
        self.L(1, [FadeIn(a), GrowArrow(a1)], [GrowArrow(a2), FadeIn(b)])
        self.L(2)
        self.L(3, FadeIn(bk))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))


START, R2 = "00102030405060708090a0b0c0d0e0f0", "89d810e8855ace682d1843d8cb128fe4"
R3, OUT = "4915598f55e5d7a0daca94fa1f0a63f7", "69c4e0d86a7b0430d8cdb78070b4c55a"


class Rounds(Sec):
    SID = "rounds"

    def body(self):
        t = title("One round of AES")
        g = hexgrid(START)
        s = VGroup(*[box(x, 4.6, 0.75, c, size=26) for x, c in (
            ("swap every byte", BLUE), ("shift the rows", GREEN), ("mix the columns", PURPLE), ("mix in the key", YELLOW))])
        s.arrange(DOWN, buff=0.22)
        r = row(g, s, buff=1.6)
        n = chip("ten rounds, like shuffling cards", YELLOW, 26)
        fit(stack(r, n, buff=0.55))
        g2 = hexgrid(R2).scale_to_fit_width(g.width).move_to(g)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g))
        self.L(2)
        self.L(3, FadeIn(s[0]))
        self.L(4, FadeIn(s[1]), FadeIn(s[2]))
        self.L(5, FadeIn(s[3]))
        self.L(6, [FadeOut(g), FadeIn(g2)])
        self.L(7, up(n))
        self.L(8)


class Proof(Sec):
    SID = "proof"

    def body(self):
        t = title("Did we get it right?")
        lines = ["$ python3 aes.py 0001020304... 0011223344...",
                 "round[ 1].start  " + START, "round[ 2].start  " + R2, "round[ 3].start  " + R3, "...",
                 "output  " + OUT]
        tm = term(lines, 24, head=SHORT)
        n = row(chip("the standard says the same", GREEN, 26), chip("so does OpenSSL", GREEN, 26), buff=0.7)
        fit(stack(tm, n, buff=0.7))
        hide(tm)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1)
        self.L(2)
        self.L(3, show(tm, 0))
        self.L(4, show(tm, 1))
        self.L(5, show(tm, 2, 5))
        self.L(6, show(tm, 5), up(n[0]))
        self.L(7, up(n[1]))
        self.L(8)


class Long(Sec):
    SID = "long"

    def body(self):
        t = title("From one block to many")
        one = box("16 bytes", 2.0, 0.9, BLUE)
        many = VGroup(*[box("", 0.85, 0.7, BLUE) for _ in range(12)]).arrange(RIGHT, buff=0.12)
        q = T("a long message", 24, DIM)
        n = box("the plan: a mode", 5.0, 1.1, YELLOW, size=30)
        fit(stack(one, stack(many, q, buff=0.2), n, buff=0.75))
        self.add(t)
        self.L(0, FadeIn(one))
        self.L(1, LaggedStart(*[FadeIn(x) for x in many], lag_ratio=0.1, run_time=1.8))
        self.L(2, FadeIn(q))
        self.L(3)
        self.L(4, FadeIn(n))
        self.L(5)
        self.L(6)
        self.L(7)


class Ecb(Sec):
    SID = "ecb"

    def body(self):
        t = title("ECB: each block by itself")
        txt = ("ATTACK AT DAWN!!", "ATTACK AT DAWN!!", "RETREAT AT NOON!")
        enc = ("541ff0c92b9251ae06c624c4a8ab2a85", "541ff0c92b9251ae06c624c4a8ab2a85", "806c4044830798bf4226d7a3cccdc951")
        c = (RED, RED, BLUE)
        g = VGroup(*[row(box(a, 4.0, 0.95, BLUE, size=24), T(b, 24, x, mono=True), buff=1.4) for a, b, x in zip(txt, enc, c)])
        g.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        cap = T("real output of openssl enc -aes-128-ecb", 18, DIM)
        fit(stack(g, cap, buff=0.5))
        ar = [arrow(r[0], r[1], how="right") for r in g]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, LaggedStart(*[FadeIn(r[0]) for r in g], lag_ratio=0.3, run_time=1.4))
        self.L(3, Create(h := hl(VGroup(g[0][0], g[1][0]), RED)))
        self.L(4, Transform(h, hl(g[2][0], BLUE)))
        self.L(5, [FadeOut(h), FadeIn(cap), *[GrowArrow(a) for a in ar], *[FadeIn(r[1]) for r in g]])
        self.L(6, Create(hl(VGroup(g[0][1], g[1][1]), RED)))
        self.L(7)
        self.L(8)
        self.L(9)


class Picture(Sec):
    SID = "picture"

    def body(self):
        t = title("Why the padlock shows")
        a, b = img("lock_raw", 3.1, "44 different blocks"), img("lock_ecb", 3.1, "still 44 different blocks", RED)
        Group(a, b).arrange(RIGHT, buff=1.2).move_to([0, 0.55, 0])
        n = chip("1536 blocks in each picture", DIM, 24).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[0]))
        self.L(2)
        self.L(3)
        self.L(4, up(n), FadeIn(a[1]))
        self.L(5, FadeIn(b))
        self.L(6)
        self.L(7, Create(hl(b[0], RED)))
        self.L(8)


class Cbc(Sec):
    SID = "cbc"

    def body(self):
        t = title("CBC: chain the blocks")
        ps = VGroup(*[box(f"block {i + 1}", 2.0, 0.85, BLUE) for i in range(3)])
        cs = VGroup(*[box(f"noise {i + 1}", 2.0, 0.85, PURPLE) for i in range(3)])
        ps.arrange(RIGHT, buff=0.9)
        cs.arrange(RIGHT, buff=0.9).next_to(ps, DOWN, buff=1.7)
        d = VGroup(ps, cs)
        pic = img("lock_cbc", 2.7, "our padlock, with CBC", GREEN)
        Group(d, pic).arrange(RIGHT, buff=0.7).move_to([0, 0.1, 0])
        dn = [arrow(p, c, how="down") for p, c in zip(ps, cs)]
        ch = VGroup(*[Line(cs[i].get_corner(UP + RIGHT) + UP * 0.08, [dn[i + 1].get_x() - 0.12, dn[i + 1].get_y() + 0.1, 0],
                           color=YELLOW, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2) for i in range(2)])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ps))
        self.L(2, [FadeIn(cs), *[GrowArrow(a) for a in dn]], Create(ch[0]), Create(ch[1]))
        self.L(3, LaggedStart(*[Indicate(c, color=PURPLE) for c in cs], lag_ratio=0.5, run_time=2))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(pic))


class Iv(Sec):
    SID = "iv"

    def body(self):
        t = title("A fresh start, every time")
        iv, b = box("something random", 4.2, 1.0, YELLOW, size=26, sub="the IV, not a secret", subsize=18), box("block 1", 2.6, 1.0, BLUE, size=26)
        r = row(iv, b, buff=1.4)
        w = T("pay 100 EUR to alice", 28, FG, mono=True)
        x = T("15c98d8c67fe4f1bfad73ff01edaf64d...", 26, GREEN, mono=True)
        y = T("c85c301985e667ce1be3a6e4c9aca517...", 26, PURPLE, mono=True)
        cap = T("same key, two different starts  (real output, shortened)", 18, DIM)
        fit(stack(r, w, stack(x, y, buff=0.25), cap, buff=0.5))
        a = arrow(iv, b, YELLOW, how="right")
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1)
        self.L(2, [FadeIn(iv), GrowArrow(a)])
        self.L(3)
        self.L(4, Indicate(iv))
        self.L(5, FadeIn(w), [FadeIn(x), FadeIn(cap)])
        self.L(6, FadeIn(y))
        self.L(7, Create(hl(VGroup(x, y))))
        self.L(8)


class Ctr(Sec):
    SID = "ctr"

    def body(self):
        t = title("CTR: encrypt a counter")
        cn = VGroup(*[box(s, 1.7, 0.75, DIM, size=26) for s in "123"]).arrange(RIGHT, buff=0.5)
        ks = box("a stream of noise", 6.1, 0.8, YELLOW, size=26)
        ms = box("message", 6.1, 0.8, BLUE, size=26)
        ct = box("encrypted message", 6.1, 0.8, PURPLE, size=26)
        d = stack(cn, ks, ms, ct, buff=0.62)
        pic = img("lock_ctr", 2.9, "our padlock, with CTR", GREEN)
        Group(d, pic).arrange(RIGHT, buff=0.9).move_to([0, 0.05, 0])
        dn = VGroup(*[arrow(c, Line([c.get_x() - 0.1, ks.get_top()[1], 0], [c.get_x() + 0.1, ks.get_top()[1], 0]), how="down") for c in cn])
        pl = T("mixed with", 20, DIM).move_to([ks.get_x(), (ks.get_bottom()[1] + ms.get_top()[1]) / 2, 0])
        a = arrow(ms, ct, how="down")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ms))
        self.L(2, LaggedStart(*[FadeIn(c) for c in cn], lag_ratio=0.5, run_time=2))
        self.L(3, [FadeIn(ks), *[GrowArrow(x) for x in dn]])
        self.L(4)
        self.L(5, FadeIn(pl), [GrowArrow(a), FadeIn(ct)])
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(pic))


class Reuse(Sec):
    SID = "reuse"

    def body(self):
        t = title("Never use the same noise twice")

        def r(name, c):
            return row(box(name, 3.4, 0.95, c, size=26), T("+", 34, DIM), box("noise", 2.6, 0.95, YELLOW, size=26), buff=0.4)

        a, b = r("message 1", BLUE), r("message 2", PURPLE)
        res = row(box("message 1", 3.4, 0.95, BLUE, size=26), T("+", 34, DIM), box("message 2", 3.4, 0.95, PURPLE, size=26), buff=0.4)
        n = T("the noise is gone", 26, RED)
        fit(stack(a, b, stack(res, n, buff=0.25), buff=0.65))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[2]))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, [FadeIn(a[0]), FadeIn(a[1]), FadeIn(b)])
        self.L(6, [a[2].animate.set_opacity(0.2), b[2].animate.set_opacity(0.2)])
        self.L(7, FadeIn(res), up(n))


class ReuseRun(Sec):
    SID = "reuse_run"

    def body(self):
        t = title("One careless repeat")
        f = row(box("encrypted 1", 3.2, 0.95, DIM), box("encrypted 2", 3.2, 0.95, DIM), box("the known order", 3.6, 0.95, BLUE), buff=0.6)
        tm = term(["$ python3 xor.py xor c1 c2 order.txt", "meet at gate 9, bring"], 28, head=ENV)
        n = chip("no key needed", RED, 28)
        fit(stack(f, tm, n, buff=0.7))
        hide(tm)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(f[0]), FadeIn(f[1])])
        self.L(2, FadeIn(f[2]))
        self.L(3, Indicate(f[1]))
        self.L(4, Create(h := hl(f)))
        self.L(5, [FadeIn(tm), show(tm, 0)])
        self.L(6, FadeOut(h), [show(tm, 1), Create(hl(tm.lines[1], RED))])
        self.L(7, up(n))
        self.L(8)


class Tamper(Sec):
    SID = "tamper"

    def body(self):
        t = title("Hidden, but not guarded")
        tm = term(["$ cat order.txt", "pay 100 EUR to alice",
                   "$ python3 xor.py flip order.ctr 4 08",
                   "$ openssl enc -d -aes-128-ctr -K $K -iv $CTR -in order.ctr",
                   "pay 900 EUR to alice"], 26, head=ENV)
        n = chip("no warning, no error", RED, 28)
        fit(stack(tm, n, buff=0.7))
        hide(tm)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(tm))
        self.L(3, show(tm, 0, 2))
        self.L(4, show(tm, 2))
        self.L(5, [show(tm, 3, 5), Create(hl(tm.lines[4], RED))])
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("So which one?")
        a = row(*[box(s, 2.4, 0.95, c, size=30) for s, c in (("ECB", RED), ("CBC", DIM), ("CTR", DIM))], buff=0.6)
        b = row(box("AES-GCM", 4.2, 1.1, GREEN, size=30), box("ChaCha20-Poly1305", 5.2, 1.1, GREEN, size=30), buff=0.6)
        n = T("hides the message, and notices changes", 28, GREEN)
        fit(stack(a, b, n, buff=0.75))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, a.animate.set_opacity(0.4))
        self.L(2, FadeIn(n))
        self.L(3, FadeIn(b[0]), FadeIn(b[1]))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, Create(hl(a[0], RED)))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Looking back")
        g = VGroup(*[box(s, 9.8, 0.8, c, size=26) for s, c in (
            ("AES scrambles one block", BLUE), ("the mode handles the rest", YELLOW),
            ("ECB: the pattern shines through", RED), ("CBC and CTR: start fresh, every time", GREEN),
            ("none of them notices changes", RED))]).arrange(DOWN, buff=0.2)
        nx = chip("next: encryption that refuses a forged message", PURPLE, 24)
        fit(stack(g, nx, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6, up(nx))
        self.L(7)
