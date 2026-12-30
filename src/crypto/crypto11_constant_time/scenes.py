"""crypto11 scenes. Terminal text and numbers are copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, gcc 13.3, Xeon E5-2680 v4). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Rotate, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3)"
TOP, BOT = 2.5, -2.45
SECRET = "opensesame"
PREFIX = [0, 2, 4, 6, 8, 10]                       # right letters per guess, from demo/timing.c
EARLY = [8.0, 9.6, 10.9, 12.1, 13.4, 14.2]        # second run in demo/out.txt
STEADY = [14.6] * 6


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


def paint(cell, c):
    return cell[0].animate.set_stroke(c).set_fill(c, 0.3)


def clock(r=0.75):
    """A stopwatch: g[1] is the hand."""
    face = Circle(radius=r).set_stroke(FG, 4).set_fill(PANEL, 1)
    hand = Line([0, 0, 0], [0, r * 0.75, 0], color=YELLOW, stroke_width=5)
    knob = Rectangle(width=0.16, height=0.18, stroke_width=0).set_fill(FG, 1).move_to([0, r + 0.12, 0])
    return VGroup(face, hand, knob)


def turn(c, angle, t=1.0):
    return Rotate(c[1], -angle, about_point=c[0].get_center(), run_time=t)


class S(Sec):
    def play_all(self, n, steps):
        """n sentences; steps maps a sentence number to its animations (none = just listen)."""
        for k in range(n):
            self.L(k, *steps.get(k, ()))


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("CRYPTOGRAPHY  ·  11", 20, BLUE, weight="BOLD")
        big = T("When the clock gives it away", 50, weight="BOLD")
        r = row(box("you", 2.6, 1.2, BLUE, size=28), box("a guard", 2.6, 1.2, YELLOW, size=28),
                box("a door", 2.6, 1.2, GREEN, size=28), buff=1.3)
        no = chip("no", RED, 28)
        c = clock()
        fit(stack(kick, big, r, row(no, c, buff=1.6), buff=0.5), top=3.3)
        a = arrow(r[0], r[1], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(r))
        self.L(1, GrowArrow(a), up(no))
        self.L(2)
        self.L(3, FadeIn(c))
        self.L(4, turn(c, 0.8, 0.4))
        self.L(5)
        self.L(6, turn(c, 2.4, 1.6))
        self.L(7)
        self.L(8)
        self.L(9, Indicate(c, color=YELLOW, scale_factor=1.1))
        self.L(10)


class Guard(S):
    SID = "guard"

    def body(self):
        t = title("Letter by letter")
        a = cells("opensesame", w=0.8, h=0.75, size=28)
        b = cells("oxxxxxxxxx", w=0.8, h=0.75, size=28, color=DIM)
        la, lb = T("the secret", 24, DIM), T("your guess", 24, DIM)
        g = stack(la, a, b, lb, buff=0.3)
        n = chip("a slow no: you were on the right track", YELLOW, 26)
        fit(stack(g, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(la), FadeIn(a))
        self.L(3, FadeIn(b), FadeIn(lb))
        self.L(4)
        self.L(5, [paint(a[0], GREEN), paint(b[0], GREEN)])
        self.L(6, [paint(a[1], RED), paint(b[1], RED)])
        self.L(7)
        self.L(8, up(n))
        self.L(9)
        self.L(10)


class Early(S):
    SID = "early"

    def body(self):
        t = title("The guard in C")
        c = code(["int same_early(const char *a, const char *b, int n) {",
                  "    for (int i = 0; i < n; i++)",
                  "        if (a[i] != b[i])",
                  "            return 0;",
                  "    return 1;",
                  "}"], 27, head="demo/same.h (excerpt)")
        r = row(chip("right answer", GREEN, 25), chip("fast", GREEN, 25), chip("but not for secrets", RED, 25), buff=0.6)
        fit(stack(c, r, buff=0.6))
        self.add(t)
        h = hl(c.lines[1], BLUE)
        self.play_all(10, {
            0: [FadeIn(c)],
            1: [Create(h)],
            2: [Transform(h, hl(VGroup(*c.lines[2:4])))],
            3: [FadeOut(h)],
            4: [up(r[0])],
            7: [up(r[1])],
            8: [up(r[2])],
        })


class Watch(S):
    SID = "watch"

    def body(self):
        t = title("How do you time something so short?")
        c = clock(1.1)
        r = row(box("ask 1000 times", 3.9, 1.1, BLUE, size=25), box("divide", 2.6, 1.1, BLUE, size=25),
                box("keep the best", 3.6, 1.1, GREEN, size=25), buff=0.9)
        fit(stack(c, r, buff=0.9))
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.add(t)
        self.play_all(10, {
            0: [FadeIn(c)],
            1: [turn(c, 0.3, 0.3)],
            4: [FadeIn(r[0]), turn(c, 5.0, 1.8)],
            5: [[GrowArrow(a1, run_time=0.7), FadeIn(r[1], run_time=0.7)]],
            8: [[GrowArrow(a2), FadeIn(r[2])]],
        })


def bars(values, color, x0=-1.4, w=6.0, top=1.75, dy=0.68, h=0.42):
    """One bar per guess, to one scale (15 ns = w): rows of (guess, bar, value)."""
    g = VGroup()
    for k, (p, v) in enumerate(zip(PREFIX, values)):
        y = top - k * dy
        good = T(SECRET[:p], 27, GREEN, mono=True) if p else None
        rest = T("x" * (10 - p), 27, DIM, mono=True) if p < 10 else None
        lab = VGroup(*[m for m in (good, rest) if m]).arrange(RIGHT, buff=0.05, aligned_edge=UP)
        lab.move_to([-6.2 + lab.width / 2, y, 0])
        r = Rectangle(width=w * v / 15, height=h, stroke_width=0).set_fill(color, 0.9)
        r.move_to([x0 + r.width / 2, y, 0])
        g.add(VGroup(lab, r, T(f"{v:.1f} ns", 23, FG).next_to(r, RIGHT, buff=0.25)))
    return g


def grow(r, t=0.8):
    return [FadeIn(r[0], run_time=t), GrowFromEdge(r[1], LEFT, run_time=t), FadeIn(r[2], run_time=t)]


class Table(S):
    SID = "table"

    def body(self):
        t = title("The staircase", "one compare, stopping early (measured on a small VPS)")
        b = bars(EARLY, RED)
        self.add(t)
        self.play_all(12, {
            1: [FadeIn(b[0][0])],
            2: [grow(b[0])],
            3: [grow(b[1])],
            4: [grow(b[2])],
            5: [grow(b[3], 0.5), grow(b[4], 0.5), grow(b[5], 0.5)],
            6: [Indicate(b[5][2], color=YELLOW)],
        })


class Huge(S):
    SID = "huge"

    def body(self):
        t = title("Guessing without a clue")
        q = cells("??????????", w=0.8, h=0.75, size=28)
        n = T("141,167,095,653,376", 54, RED, mono=True, weight="BOLD")
        s = T("26 x 26 x 26 ... ten times", 25, DIM)
        r = row(*[chip("no", RED, 25) for _ in range(5)], buff=0.5)
        fit(stack(q, n, s, r, buff=0.55))
        self.add(t)
        self.play_all(10, {
            2: [FadeIn(q)],
            3: [FadeIn(s)],
            5: [FadeIn(n)],
            8: [FadeIn(r)],
        })


class Small(S):
    SID = "small"

    def body(self):
        t = title("One wheel at a time")
        w = cells("??????????", w=0.8, h=0.8, size=30)
        az = T("a b c d e f g h i j k l m n o p q r s t u v w x y z", 27, DIM, mono=True)
        big = T("26 tries for each wheel", 34, GREEN, weight="BOLD")
        fit(stack(w, az, big, buff=0.8))
        letters = [m for m in az]                       # Text has one glyph per letter, spaces left out or empty
        o = letters[14] if len(letters) == 26 else letters[28]
        self.add(t)
        first = T("o", 30, GREEN, mono=True).move_to(w[0])
        self.play_all(12, {
            1: [FadeIn(w)],
            2: [paint(w[0], YELLOW)],
            3: [FadeIn(az)],
            4: [o.animate.set_color(YELLOW).scale(1.6)],
            5: [[FadeOut(w[0][1]), FadeIn(first), w[0][0].animate.set_stroke(GREEN).set_fill(GREEN, 0.3)]],
            7: [paint(w[1], YELLOW)],
            10: [up(big)],
        })


FOUND = ["$ ./guess  # shortened", "early exit:", "  o.........", "  op........", "  ope.......", "  open......",
         "  opense....", "  opensesa..", "  opensesame", "  found after 239 guesses"]


class Attack(S):
    SID = "attack"

    def body(self):
        t = title("Let the clock spell it")
        p = term(FOUND, 25, head=ENV)
        n = stack(chip("239 guesses", GREEN, 30), T("instead of", 24, DIM), chip("141 trillion", RED, 30), buff=0.4)
        fit(row(p, n, buff=1.2))
        hide(p)
        self.add(t)
        self.play_all(12, {
            0: [FadeIn(p)],
            1: [show(p, 1)],
            4: [show(p, 2)],
            5: [show(p, 3), show(p, 4, 6)],
            6: [show(p, 6, 8)],
            7: [show(p, 8), Create(hl(p.lines[8], GREEN))],
            8: [show(p, 9), up(n[0])],
            9: [[FadeIn(n[1]), FadeIn(n[2])]],
        })


class Real(S):
    SID = "real"

    def body(self):
        t = title("And in real life?")
        a, b = box("attacker", 3.2, 1.2, RED, size=27), box("web server", 3.2, 1.2, BLUE, size=27, sub="with a private key", subsize=19)
        r = row(a, b, buff=4.0)
        w = T("the network: a bit sooner, a bit later", 23, DIM)
        ask = chip("ask often, and it averages out", YELLOW, 25)
        src = T("Brumley and Boneh, \"Remote timing attacks are practical\", 2003", 22, FG)
        fit(stack(w, r, ask, src, buff=0.65))
        go = arrow(a, b, how="right").shift(UP * 0.22)
        back = arrow(b, a, how="right", color=GREEN).shift(DOWN * 0.22)
        self.add(t)
        self.play_all(11, {
            1: [FadeIn(a), FadeIn(b)],
            2: [FadeIn(w)],
            3: [GrowArrow(go), GrowArrow(back)],
            4: [up(ask)],
            6: [FadeIn(src)],
            7: [Indicate(b, color=RED, scale_factor=1.08)],
        })


class Idea(S):
    SID = "idea"

    def body(self):
        t = title("A better guard")
        a = box("wait a random moment", 5.6, 1.2, RED, size=27, sub="it averages out", subsize=21)
        g = cells("oxxxxxxxxx", w=0.8, h=0.75, size=28)
        yes = chip("read to the end, then answer", GREEN, 27)
        fit(stack(a, g, yes, buff=0.75))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a[0]), FadeIn(a[1][0]))
        self.L(3)
        self.L(4, FadeIn(a[1][1]))
        self.L(5)
        self.L(6, FadeIn(g))
        self.L(7, paint(g[1], RED), [paint(g[k], YELLOW) for k in range(2, 10)])
        self.L(8, up(yes))
        self.L(9)
        self.L(10)


class Steady(S):
    SID = "steady"

    def body(self):
        t = title("Look at everything")
        c = code(["int same_steady(const char *a, const char *b, int n) {",
                  "    unsigned char diff = 0;",
                  "    for (int i = 0; i < n; i++)",
                  "        diff |= a[i] ^ b[i];",
                  "    return diff == 0;",
                  "}"], 28, head="demo/same.h (excerpt)")
        n = chip("diff: our note, empty at first", YELLOW, 26)
        fit(stack(c, n, buff=0.65))
        self.add(t)
        h = hl(c.lines[2], BLUE)
        self.play_all(11, {
            0: [FadeIn(c)],
            1: [Create(h)],
            3: [Transform(h, hl(c.lines[3]))],
            5: [up(n)],
            8: [Transform(h, hl(c.lines[4], GREEN))],
            10: [FadeOut(h)],
        })


class Table2(S):
    SID = "table2"

    def body(self):
        t = title("A flat floor", "one compare, looking at everything (measured on a small VPS)")
        a, b2 = bars(EARLY, RED), bars(STEADY, GREEN)
        self.add(t[0])
        self.play_all(10, {
            1: [FadeIn(a)],
            2: [[FadeOut(VGroup(*[VGroup(r[1], r[2]) for r in a])), FadeIn(t[1])]],
            3: [grow(b2[0])[1:]],
            4: [grow(b2[1], 0.5)[1:], grow(b2[2], 0.5)[1:]],
            5: [grow(b2[3], 0.5)[1:], grow(b2[4], 0.5)[1:], grow(b2[5], 0.5)[1:]],
        })


class Attack2(S):
    SID = "attack2"

    def body(self):
        t = title("The same attack again")
        p = term(["$ ./guess  # shortened", "steady:", "  a.........", "  af........", "  afa.......",
                  "  afaat.....", "  afaataf...", "  afaatafaad", "  wrong after 260 guesses"], 25, head=ENV)
        n = stack(chip("constant time", GREEN, 32), T("the time doesn't depend\non the secret", 25, FG), buff=0.4)
        fit(row(p, n, buff=1.2))
        hide(p)
        self.add(t)
        self.play_all(12, {
            1: [FadeIn(p), show(p, 1)],
            2: [show(p, 2)],
            3: [show(p, 3, 5)],
            4: [show(p, 5, 8)],
            6: [show(p, 8), Create(hl(p.lines[7], RED))],
            10: [up(n[0])],
            11: [FadeIn(n[1])],
        })


class Others(S):
    SID = "others"

    def body(self):
        t = title("Other places where it leaks")
        a = code(["if (secret_bit)", "    long_way();", "else", "    short_way();"], 26, head="example (hand-written)")
        b = code(["x = table[secret];"], 26, head="example (hand-written)")
        sa, sb = T("which way did you go?", 24, YELLOW), T("was it in the cache?", 24, YELLOW)
        q = chip("does the secret decide what happens next?", GREEN, 26)
        fit(stack(row(stack(a, sa, buff=0.35), stack(b, sb, buff=0.35), buff=1.3), q, buff=0.75))
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(a)],
            3: [FadeIn(sa)],
            4: [FadeIn(b)],
            6: [FadeIn(sb)],
            8: [up(q)],
        })


class Library(S):
    SID = "library"

    def body(self):
        t = title("Take the one from the library")
        m = box("the compiler promises the right answer", 8.4, 1.1, BLUE, size=26, sub="not the time it takes", subsize=20)
        c = code(["print(\"right tag:\", hmac.compare_digest(good, good))",
                  "print(\"wrong tag:\", hmac.compare_digest(good, bad))"], 25, head="demo/library.py (excerpt)", language="python")
        p = term(["$ python3 library.py", "right tag: True", "wrong tag: False"], 25, head=ENV)
        fit(stack(m, c, p, buff=0.45))
        hide(p)
        self.add(t)
        self.play_all(11, {
            2: [FadeIn(m[0]), FadeIn(m[1])],
            7: [FadeIn(c)],
            8: [FadeIn(p), show(p, 1, 3)],
        })


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("stopping early", "tells how far you got", RED),
                 ("then", "you can guess one letter at a time", YELLOW),
                 ("the fix", "look at everything, decide at the end", GREEN),
                 ("in real life", "use the function from your library", BLUE)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.2, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in crypto: where do keys live?", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            4: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            5: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            7: [up(nx)],
        })
