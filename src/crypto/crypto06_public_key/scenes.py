"""crypto06 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
OpenSSL 3.0.13, Python 3.12, python3-cryptography 41.0.7); long lines are cut with '...' and marked
shortened. Code panels are excerpts of the demo files. The paint picture is an illustration; the curve
over the reals is drawn from its formula and its points are computed by hand."""
import math

from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, Circle, Create, DashedLine, Dot, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12)"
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


def tip(a, b, color=DIM):
    return Line(a, b, color=color, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  06", 20, BLUE, weight="BOLD")
        big = T("A secret agreed in public", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b = box("you", 3.0, 1.1, BLUE, size=28), box("a new website", 3.4, 1.1, GREEN, size=25)
        r = row(a, b, buff=4.0)
        n = T("everyone can listen", 23, RED)
        k = chip("where does the key come from?", YELLOW, 27)
        fit(stack(kick, big, bar, r, n, k, buff=0.45), top=3.3)
        w = Line(a.get_right(), b.get_left(), color=DIM, stroke_width=5)
        l = T("encrypted", 21, GREEN).next_to(w, UP, buff=0.12)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(b)])
        self.L(1, Create(w), FadeIn(l))
        self.L(2)
        self.L(3, up(k))
        self.L(4)
        self.L(5, FadeIn(n), Indicate(w, color=RED))
        self.L(6)
        self.L(7, GrowFromEdge(bar, LEFT))


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Two strangers and a listener")
        a, b = box("Alice", 2.8, 1.1, BLUE, size=28), box("Bob", 2.8, 1.1, GREEN, size=28)
        e = box("Eve", 2.4, 1.0, RED, size=26, sub="listens", subsize=17)
        VGroup(a, b).arrange(RIGHT, buff=5.6).move_to([0, 1.55, 0])
        e.move_to([0, -0.35, 0])
        w = Line(a.get_right(), b.get_left(), color=DIM, stroke_width=5)
        ew = DashedLine(e.get_top(), [0, w.get_y(), 0], color=RED)
        k = chip("key", YELLOW, 22).next_to(a, RIGHT, buff=0.2).shift(UP * 0.45)
        k2 = chip("key", YELLOW, 22).next_to(e, RIGHT, buff=0.3)
        o = chip("the old answer: meet in person", DIM, 25).move_to([0, -1.5, 0])
        n = chip("1976: another way", GREEN, 25).move_to([0, -2.2, 0])
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, Create(w), [FadeIn(e), Create(ew)])
        self.L(2, k.animate.next_to(b, LEFT, buff=0.2).shift(UP * 0.45), FadeIn(k2))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(o))
        self.L(8, up(n))


def pot(color, r=0.52):
    return Circle(radius=r, color=FG, fill_color=color, fill_opacity=1, stroke_width=2)


class Paint(Sec):
    SID = "paint"

    def body(self):
        t = title("Mixing paint")
        Y, A, B, MA, MB, ALL = YELLOW, RED, BLUE, "#ff9e68", "#a8c08a", "#9a7a5e"
        x, ys = 4.2, [1.7, 0.45, -0.8, -2.05]
        na, nb = T("Alice", 26, FG).move_to([-x, 2.55, 0]), T("Bob", 26, FG).move_to([x, 2.55, 0])
        y1, y2 = pot(Y).move_to([-x, ys[0], 0]), pot(Y).move_to([x, ys[0], 0])
        s1, s2 = pot(A).move_to([-x, ys[1], 0]), pot(B).move_to([x, ys[1], 0])
        m1, m2 = pot(MA).move_to([-x, ys[2], 0]), pot(MB).move_to([x, ys[2], 0])
        f1, f2 = pot(ALL, 0.45).move_to([-x, ys[3], 0]), pot(ALL, 0.45).move_to([x, ys[3], 0])
        lab = [T(s, 19, DIM).move_to([-x - 1.75, y, 0]) for s, y in zip(("in public", "secret", "the mix", "shared"), ys)]
        g1, g2 = pot(MA, 0.4).move_to([-0.65, ys[1], 0]), pot(MB, 0.4).move_to([0.65, ys[1], 0])
        p1 = tip(m1.get_right() + RIGHT * 0.15, f2.get_left() + LEFT * 0.15, MA)
        p2 = tip(m2.get_left() + LEFT * 0.15, f1.get_right() + RIGHT * 0.15, MB)
        e = T("Eve sees", 21, RED).move_to([0, 2.05, 0])
        ey = pot(Y, 0.4).move_to([0, 1.4, 0])
        note = T("(illustration)", 16, DIM).move_to([0, 2.65, 0])
        self.add(t)
        self.L(0, [FadeIn(na), FadeIn(nb), FadeIn(note)])
        self.L(1, [FadeIn(y1), FadeIn(y2), FadeIn(lab[0])], [FadeIn(e), FadeIn(ey)])
        self.L(2, [FadeIn(s1), FadeIn(s2), FadeIn(lab[1])])
        self.L(3, [FadeIn(m1), FadeIn(lab[2])], Create(p1), FadeIn(g1))
        self.L(4, FadeIn(m2), Create(p2))
        self.L(5, [FadeIn(f1), FadeIn(f2), FadeIn(lab[3])])
        self.L(6, [Indicate(f1, color=ALL), Indicate(f2, color=ALL)])
        self.L(7)
        self.L(8, FadeIn(g2), Indicate(VGroup(g1, g2), color=FG))
        self.L(9)


def clock(r=2.15, c=(-3.4, 0.1, 0)):
    """A clock face with the numbers 0..22; returns (group, position of number k)."""
    def at(k, rr=r):
        a = math.pi / 2 - 2 * math.pi * k / 23
        return [c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), 0]
    ring = Circle(radius=r + 0.32, color=DIM, stroke_width=2).move_to(c)
    return VGroup(ring, *[T(str(k), 19, DIM).move_to(at(k)) for k in range(23)]), at


class Numbers(Sec):
    SID = "numbers"

    def body(self):
        t = title("Paint made of numbers")
        g, at = clock()
        res = [5, 2, 10, 4, 20]
        rows = VGroup(*[row(T(s, 25, DIM), T(str(v), 29, YELLOW, weight="BOLD"), buff=0.4) for s, v in
                        zip(("5", "5 x 5", "5 x 5 x 5", "5 x 5 x 5 x 5", "5 x 5 x 5 x 5 x 5"), res)])
        for i, r in enumerate(rows):
            r[0].move_to([3.0, 2.0 - 0.62 * i, 0], aligned_edge=RIGHT).set_x(3.0 - r[0].width / 2)
            r[1].move_to([3.8, 2.0 - 0.62 * i, 0])
        q = chip("8: how many times?", RED, 26).move_to([2.6, -1.75, 0])
        hops = VGroup(*[Line(at(a, 1.8), at(b, 1.8), color=YELLOW, stroke_width=3) for a, b in zip(res, res[1:])])
        dots = VGroup(*[Dot(at(v, 1.8), radius=0.09, color=YELLOW) for v in res])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(rows[0]))
        self.L(3, FadeIn(g))
        self.L(4, FadeIn(dots[0]), Indicate(g[1], color=FG))
        self.L(5, *[[Create(hops[i]), FadeIn(dots[i + 1]), FadeIn(rows[i + 1])] for i in range(4)])
        self.L(6)
        self.L(7, up(q), Indicate(g[9], color=RED))
        self.L(8)


class Exchange(Sec):
    SID = "exchange"

    def body(self):
        t = title("Now with numbers", "start with 5, on a clock of 23")
        a, b = box("Alice", 3.0, 0.9, BLUE, size=26), box("Bob", 3.0, 0.9, GREEN, size=26)
        x = 4.0
        a.move_to([-x, 1.75, 0])
        b.move_to([x, 1.75, 0])
        sa, sb = chip("secret 6", YELLOW, 24).move_to([-x, 0.75, 0]), chip("secret 15", YELLOW, 24).move_to([x, 0.75, 0])
        ma, mb = T("8", 38, BLUE, weight="BOLD").move_to([-x, -0.15, 0]), T("19", 38, GREEN, weight="BOLD").move_to([x, -0.15, 0])
        w1 = tip([-x + 0.7, -0.05, 0], [x - 0.8, -0.05, 0], BLUE)
        w2 = tip([x - 0.8, -0.65, 0], [-x + 0.7, -0.65, 0], GREEN)
        l1, l2 = T("8", 24, BLUE).next_to(w1, UP, buff=0.08), T("19", 24, GREEN).next_to(w2, DOWN, buff=0.08)
        ra, rb = box("19 with 6:  2", 4.0, 0.9, PURPLE, size=25).move_to([-x, -1.85, 0]), box("8 with 15:  2", 4.0, 0.9, PURPLE, size=25).move_to([x, -1.85, 0])
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, FadeIn(sa))
        self.L(2, FadeIn(ma), Create(w1), FadeIn(l1))
        self.L(3, FadeIn(sb), [FadeIn(mb), Create(w2), FadeIn(l2)])
        self.L(4, FadeIn(ra))
        self.L(5, Indicate(ra, color=PURPLE))
        self.L(6)
        self.L(7, FadeIn(rb))
        self.L(8, Indicate(rb, color=PURPLE))
        self.L(9)


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why both get the same")
        s1, s2 = box("5", 1.4, 1.0, YELLOW, size=30), box("5", 1.4, 1.0, YELLOW, size=30)
        a1, a2 = box("6 times", 2.6, 1.0, BLUE, size=26), box("15 times", 2.6, 1.0, GREEN, size=26)
        b1, b2 = box("15 times", 2.6, 1.0, GREEN, size=26), box("6 times", 2.6, 1.0, BLUE, size=26)
        e1, e2 = box("2", 1.4, 1.0, PURPLE, size=30), box("2", 1.4, 1.0, PURPLE, size=30)
        r1, r2 = row(s1, a1, b1, e1, buff=1.0), row(s2, a2, b2, e2, buff=1.0)
        m = T("6 x 15  =  15 x 6", 36, FG, weight="BOLD")
        n = chip("Diffie-Hellman key exchange", PURPLE, 26)
        fit(stack(r1, r2, m, n, buff=0.5))
        ar = [[arrow(p, q, how="right") for p, q in zip(r, r[1:])] for r in (r1, r2)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s1), [GrowArrow(ar[0][0]), FadeIn(a1)])
        self.L(2, [GrowArrow(ar[0][1]), FadeIn(b1)])
        self.L(3, [FadeIn(s2), GrowArrow(ar[1][0]), FadeIn(a2)], [GrowArrow(ar[1][1]), FadeIn(b2)])
        self.L(4, up(m))
        self.L(5, [GrowArrow(ar[0][2]), FadeIn(e1), GrowArrow(ar[1][2]), FadeIn(e2)])
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class EveScene(Sec):
    SID = "eve"

    def body(self):
        t = title("What Eve sees")
        e = box("Eve", 2.4, 1.1, RED, size=28)
        s = row(chip("5", YELLOW, 27), chip("clock 23", YELLOW, 27), chip("8", BLUE, 27), chip("19", GREEN, 27), buff=0.35)
        top = row(e, s, buff=0.9)
        tr = cells(["1?", "2?", "3?", "4?", "5?", "6!"], w=1.15, h=0.85, color=DIM, size=26)
        l = box("Alice and Bob: a little more work", 8.6, 0.85, GREEN, size=25)
        r = box("Eve: a different story", 8.6, 0.85, RED, size=25)
        fit(stack(top, tr, l, r, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(e))
        self.L(1, LaggedStart(*[FadeIn(x) for x in s], lag_ratio=0.5, run_time=2.4))
        self.L(2)
        self.L(3, LaggedStart(*[FadeIn(x) for x in tr[:3]], lag_ratio=0.9, run_time=2.8))
        self.L(4, LaggedStart(*[FadeIn(x) for x in tr[3:]], lag_ratio=0.5, run_time=1.5), tr[5][0].animate.set_stroke(RED))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(l))
        self.L(9, up(r))


G_OUT = ["$ python3 dlog.py",
         "16-bit p =    65521: found x =     4156 after     4156 steps,      5.5 ms ...",
         "20-bit p =  1048573: found x =    38703 after    38703 steps,     36.8 ms ...",
         "24-bit p = 16777213: found x =  1302646 after  1302646 steps,    496.0 ms ..."]


class Grow(Sec):
    SID = "grow"

    def body(self):
        t = title("Being Eve")
        p = term(G_OUT, 21, SHORT)
        n = chip("one more bit: twice the work", YELLOW, 27)
        r = box("real systems: about 2,000 bits", 8.0, 1.0, GREEN, size=28)
        fit(stack(p, n, r, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2, 4))
        self.L(3, Create(hl(p.lines[3], RED)))
        self.L(4, up(n))
        self.L(5, up(r))
        self.L(6)
        self.L(7)


class TwoKeys(Sec):
    SID = "two_keys"

    def body(self):
        t = title("Two keys that belong together")
        a = box("private key", 4.4, 1.5, RED, size=30, sub="you keep it", subsize=20)
        b = box("public key", 4.4, 1.5, GREEN, size=30, sub="everybody may see it", subsize=20)
        r = row(a, b, buff=2.6)
        n = chip("half of it can be shown to the whole world", YELLOW, 26)
        fit(stack(r, n, buff=1.4))
        f = tip(a.get_right() + UP * 0.35 + RIGHT * 0.15, b.get_left() + UP * 0.35 + LEFT * 0.15, GREEN)
        k = tip(b.get_left() + DOWN * 0.35 + LEFT * 0.15, a.get_right() + DOWN * 0.35 + RIGHT * 0.15, RED)
        lf, lk = T("easy", 21, GREEN).next_to(f, UP, buff=0.08), T("nobody can", 21, RED).next_to(k, DOWN, buff=0.08)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b), [Create(f), FadeIn(lf)])
        self.L(3)
        self.L(4, [Create(k), FadeIn(lk)])
        self.L(5)
        self.L(6)
        self.L(7, up(n))


class Rsa(Sec):
    SID = "rsa"

    def body(self):
        t = title("RSA: another one-way street")
        p, q = box("61", 1.8, 1.1, RED, size=34), box("53", 1.8, 1.1, RED, size=34)
        n = box("3233", 3.0, 1.1, GREEN, size=34)
        x = T("x", 32, DIM)
        r = row(row(p, x, q, buff=0.3), n, buff=3.0)
        s = chip("today: mostly signatures", BLUE, 27)
        fit(stack(r, s, buff=1.9))
        left, right = q.get_right()[0] + 0.15, n.get_left()[0] - 0.15
        y = p.get_y()
        f, b = tip([left, y + 0.3, 0], [right, y + 0.3, 0], GREEN), tip([right, y - 0.3, 0], [left, y - 0.3, 0], RED)
        lf, lb = T("easy", 22, GREEN).next_to(f, UP, buff=0.08), T("search", 22, RED).next_to(b, DOWN, buff=0.08)
        ls = T("secret", 23, RED).next_to(VGroup(p, q), DOWN, buff=0.25)
        lp = T("public", 23, GREEN).next_to(n, DOWN, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p), [FadeIn(x), FadeIn(q)])
        self.L(3, [Create(f), FadeIn(lf)], FadeIn(n))
        self.L(4, [Create(b), FadeIn(lb)])
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(lp), FadeIn(ls))
        self.L(8, up(s))
        self.L(9)


# all 18 points of y^2 = x^3 + 2x + 2 mod 17 (demo/out.txt, 1G .. 18G)
TOY = [(5, 1), (6, 3), (10, 6), (3, 1), (9, 16), (16, 13), (0, 6), (13, 7), (7, 6), (7, 11),
       (13, 10), (0, 11), (16, 4), (9, 1), (3, 16), (10, 11), (6, 14), (5, 16)]


class Curve(Sec):
    SID = "curve"

    def body(self):
        t = title("A game on a curve")
        ax = Axes(x_range=[-1.6, 2.4, 1], y_range=[-3, 3, 1], x_length=6.0, y_length=4.4, tips=False,
                  axis_config={"include_numbers": False, "color": DIM, "stroke_width": 1.5, "include_ticks": False})
        ax.move_to([-3.0, 0.2, 0])

        def f(x):
            return math.sqrt(max(0.0, x ** 3 - x + 1))
        x0 = -1.32471795
        c = VGroup(ax.plot(f, x_range=[x0, 2.05, 0.01], color=BLUE), ax.plot(lambda x: -f(x), x_range=[x0, 2.05, 0.01], color=BLUE))
        cap = T("y^2 = x^3 - x + 1", 19, BLUE).next_to(ax, DOWN, buff=0.08)
        P, Q, R1, R = (ax.c2p(*v) for v in ((-1, 1), (0, 1), (1, 1), (1, -1)))
        dP, dQ, d1, dR = Dot(P, color=GREEN, radius=0.1), Dot(Q, color=GREEN, radius=0.1), Dot(R1, color=PURPLE, radius=0.1), Dot(R, color=RED, radius=0.1)
        line = Line(ax.c2p(-1.6, 1), ax.c2p(2.2, 1), color=PURPLE, stroke_width=3)
        mir = DashedLine(R1, R, color=DIM)
        add = chip("one point + another = a third", RED, 23).move_to([3.6, 1.9, 0])
        # hops: G = (1, 1), 2G = (-1, 1), 3G = (0, -1) on the same curve
        G = [ax.c2p(*v) for v in ((1, 1), (-1, 1), (0, -1))]
        gd = [Dot(p, color=YELLOW, radius=0.11) for p in G]
        gl = [T(s, 20, YELLOW).next_to(d, w, buff=0.1) for s, d, w in zip(("1", "2", "3"), gd, (UP, UP, DOWN))]
        gh = [Line(G[i], G[i + 1], color=YELLOW, stroke_width=3) for i in range(2)]
        fr = Rectangle(width=3.0, height=3.0, color=DIM, stroke_width=1.5).move_to([3.6, -0.35, 0])
        o = fr.get_corner(DOWN + LEFT)
        dots = VGroup(*[Dot([o[0] + 0.18 + x * 0.165, o[1] + 0.18 + y * 0.165, 0], radius=0.06, color=YELLOW) for x, y in TOY])
        l2 = T("the same game with dots, on a clock of 17", 19, YELLOW).next_to(fr, DOWN, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ax), Create(c, run_time=1.4), FadeIn(cap))
        self.L(2)
        self.L(3, [FadeIn(dP), FadeIn(dQ)], Create(line))
        self.L(4, FadeIn(d1))
        self.L(5, Create(mir), FadeIn(dR))
        self.L(6, up(add))
        self.L(7, [FadeOut(x) for x in (dP, dQ, d1, dR, line, mir)], [FadeIn(gd[0]), FadeIn(gl[0])],
               [Create(gh[0]), FadeIn(gd[1]), FadeIn(gl[1])])
        self.L(8, [Create(gh[1]), FadeIn(gd[2]), FadeIn(gl[2])])
        self.L(9, FadeIn(fr), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.1, run_time=1.8), FadeIn(l2))
        self.L(10)


SZ = ["$ wc -c < alice.pem; wc -c < rsa.pem", "119", "1704"]


class WhyCurve(Sec):
    SID = "why_curve"

    def body(self):
        t = title("Same story, smaller keys")
        a = box("private key", 4.0, 1.1, RED, size=26, sub="how many hops", subsize=19)
        b = box("public key", 4.0, 1.1, GREEN, size=26, sub="where you land", subsize=19)
        r = row(a, b, buff=2.0)
        p = term(SZ, 22, ENV + "  file sizes in bytes")
        k = Rectangle(width=9.0 * 119 / 1704, height=0.45, color=GREEN, fill_color=GREEN, fill_opacity=0.6, stroke_width=0)
        q = Rectangle(width=9.0, height=0.45, color=BLUE, fill_color=BLUE, fill_opacity=0.6, stroke_width=0)
        bars = stack(k, q, buff=0.15, aligned_edge=LEFT)
        fit(stack(r, p, bars, buff=0.45))
        lk = T("curve key: smaller, and stronger", 20, GREEN).next_to(k, RIGHT, buff=0.2)
        lq = T("RSA-2048 key", 20, FG).move_to(q)
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, GrowArrow(ar), FadeIn(b))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(p), [GrowFromEdge(k, LEFT), GrowFromEdge(q, LEFT), FadeIn(lq)])
        self.L(8, FadeIn(lk))


EX = ["alice = X25519PrivateKey.generate()",
      "bob = X25519PrivateKey.generate()",
      "s_alice = alice.exchange(bob.public_key())",
      "s_bob = bob.exchange(alice.public_key())"]
EX_OUT = ["$ python3 exchange.py",
          "Alice public: a493326c0a421db1cc4897fb1cec3c5d...",
          "Bob public:   5714e13862924c0e535b896f15bb14c8...",
          "shared (Alice): 1ef9224ec609c9b0412ff7e45cf3441e...",
          "shared (Bob):   1ef9224ec609c9b0412ff7e45cf3441e..."]


class Real(Sec):
    SID = "real"

    def body(self):
        t = title("For real: X25519")
        c = code(EX, 23, head="demo/exchange.py (shortened)", language="python")
        p = term(EX_OUT, 22, SHORT)
        fit(stack(c, p, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(b := hl(c.lines[0], BLUE)))
        self.L(3, Transform(b, hl(c.lines[1], GREEN)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[2:4]))))
        self.L(5)
        self.L(6, FadeOut(b), FadeIn(p), show(p, 1, 3))
        self.L(7, show(p, 3, 5), Create(hl(VGroup(*p.lines[3:5]), PURPLE)))


U_OUT = ["$ python3 exchange.py      # last two lines",
         "Alice sends: b1df152a6fedfee2a60cf1cf9bea09324c1b47c20089bf60a048dd87",
         "Bob reads:   b'meet at noon'"]


class Use(Sec):
    SID = "use"

    def body(self):
        t = title("From shared secret to message")
        s = box("shared secret", 3.2, 1.1, PURPLE, size=24)
        w = box("clean it up", 3.0, 1.1, YELLOW, size=24, sub="HKDF", subsize=18)
        k = box("key", 1.8, 1.1, GREEN, size=26)
        b = box("AEAD", 2.4, 1.1, BLUE, size=26, sub="the box", subsize=18)
        r = row(s, w, k, b, buff=0.95)
        p = term(U_OUT, 22, SHORT)
        n = chip("public keys start it, normal encryption does the rest", GREEN, 25)
        fit(stack(r, p, n, buff=0.6))
        a = [arrow(x, y, how="right") for x, y in zip(r, r[1:])]
        hide(p)
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1)
        self.L(2, [GrowArrow(a[0]), FadeIn(w)], [GrowArrow(a[1]), FadeIn(k)])
        self.L(3)
        self.L(4, [GrowArrow(a[2]), FadeIn(b)])
        self.L(5, FadeIn(p), show(p, 1))
        self.L(6, show(p, 2))
        self.L(7, up(n))


M_OUT = ["$ python3 mitm.py",
         "Alice's key: 0a7ef3bcb4dd2547  Mallory's copy: 0a7ef3bcb4dd2547",
         "Bob's key:   f29aed372d0ed4c2  Mallory's copy: f29aed372d0ed4c2",
         "Alice and Bob share a key: False"]


class Mallory(Sec):
    SID = "mallory"

    def body(self):
        t = title("Somebody in the middle")
        a, m, b = box("Alice", 2.6, 1.0, BLUE, size=26), box("Mallory", 2.8, 1.0, RED, size=26), box("Bob", 2.6, 1.0, GREEN, size=26)
        r = row(a, m, b, buff=2.4)
        p = term(M_OUT, 22, SHORT)
        fit(stack(r, p, buff=1.1))
        l1, l2 = Line(a.get_right(), m.get_left(), color=RED, stroke_width=5), Line(m.get_right(), b.get_left(), color=RED, stroke_width=5)
        k1, k2 = T("secret 1", 21, YELLOW).next_to(l1, UP, buff=0.12), T("secret 2", 21, YELLOW).next_to(l2, UP, buff=0.12)
        s1, s2 = T("her own key", 17, RED).next_to(l2, DOWN, buff=0.12), T("her own key", 17, RED).next_to(l1, DOWN, buff=0.12)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, FadeIn(m))
        self.L(2, Create(l1), Create(l2), FadeIn(s1))
        self.L(3, FadeIn(s2))
        self.L(4, FadeIn(k1), FadeIn(p), show(p, 1))
        self.L(5, FadeIn(k2), show(p, 2))
        self.L(6)
        self.L(7, show(p, 3), Create(hl(p.lines[3], RED)))
        self.L(8)


class Who(Sec):
    SID = "who"

    def body(self):
        t = title("Who is behind the door?")
        a = box("Alice", 2.8, 1.2, BLUE, size=28)
        d = Rectangle(width=0.5, height=2.4, color=YELLOW, fill_color=YELLOW, fill_opacity=0.35, stroke_width=3)
        q = box("?", 2.8, 1.2, RED, size=40)
        r = row(a, d, q, buff=1.6)
        n = chip("a public key needs a name, and someone who vouches for it", GREEN, 25)
        fit(stack(r, n, buff=0.8))
        l1, l2 = Line(a.get_right(), d.get_left(), color=GREEN, stroke_width=5), Line(d.get_right(), q.get_left(), color=GREEN, stroke_width=5)
        s = T("safe line", 21, GREEN).next_to(l1, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, [Create(l1), FadeIn(s)], [Create(l2), FadeIn(q)])
        self.L(2, Indicate(q, color=RED))
        self.L(3, FadeIn(d))
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("two strangers can agree on a secret in public", GREEN),
            ("easy to mix, hard to take apart", YELLOW),
            ("today: elliptic curves, with tiny keys", BLUE),
            ("it doesn't tell you who is on the other side", RED))], buff=0.25)
        n = T("Next: crypto 07, signatures and certificates", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, up(n))
        self.L(6)
        self.L(7)
