"""crypto05 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
kernel 6.8, gcc 13.3, glibc 2.39, Python 3.12); long lines are cut with '...' and marked shortened.
Code panels are excerpts of the demo files. Cookbook, cards and pool are illustrations."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart,
    Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  05", 20, BLUE, weight="BOLD")
        big = T("Can a computer keep a surprise?", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        m = box("reset your password", 8.6, 1.4, YELLOW, size=26, sub="https://example.com/reset/7abf8fc5...   (example)", subsize=19)
        c = box("a computer", 3.6, 0.95, BLUE, size=25)
        s = T("follows instructions", 24, DIM)
        r = row(c, s, buff=0.4)
        g = row(chip("guess it", RED, 25), chip("do it properly", GREEN, 25), buff=0.7)
        fit(stack(kick, big, bar, m, r, g, buff=0.4), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, GrowFromEdge(bar, LEFT))
        self.L(2, FadeIn(m))
        self.L(3)
        self.L(4, Indicate(m[1][1], color=YELLOW))
        self.L(5)
        self.L(6, FadeIn(c))
        self.L(7, FadeIn(s))
        self.L(8)
        self.L(9, up(g[0]))
        self.L(10, up(g[1]))


class Recipe(Sec):
    SID = "recipe"

    def body(self):
        t = title("A cookbook for random numbers")
        you, fr = box("you", 2.4, 0.95, BLUE, size=25), box("your friend", 2.4, 0.95, GREEN, size=23)
        p1, p2 = chip("page 42", YELLOW, 24), chip("page 42", YELLOW, 24)
        n = ["7", "2", "9", "4", "1"]
        c1, c2 = cells(n, w=0.95, h=0.85, size=30), cells(n, w=0.95, h=0.85, color=GREEN, size=30)
        r1, r2 = row(you, p1, c1, buff=0.8), row(fr, p2, c2, buff=0.8)
        s = T("page = seed", 32, YELLOW, weight="BOLD")
        g = row(chip("game: lovely", GREEN, 25), chip("secret: disaster", RED, 25), buff=0.8)
        note = T("(made-up numbers, just for the picture)", 17, DIM)
        fit(stack(r1, r2, note, s, g, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(you), FadeIn(p1))
        self.L(2, LaggedStart(*[FadeIn(x) for x in c1], lag_ratio=0.4, run_time=2.0), FadeIn(note))
        self.L(3)
        self.L(4, FadeIn(fr), FadeIn(p2))
        self.L(5, LaggedStart(*[FadeIn(x) for x in c2], lag_ratio=0.3, run_time=1.6))
        self.L(6)
        self.L(7, up(s))
        self.L(8, Indicate(VGroup(p1, p2), color=YELLOW))
        self.L(9)
        self.L(10, up(g[0]))
        self.L(11)
        self.L(12, up(g[1]))


TOK = ["static void token(char *out) {",
       "    sprintf(out, \"%08x%08x%08x%08x\", rand(), rand(), rand(), rand());",
       "}",
       "srand((unsigned)time(NULL));   // the seed is the current second"]


class Token(Sec):
    SID = "token"

    def body(self):
        t = title("A reset token, the old way")
        c = code(TOK, 22, head="demo/token.c (shortened)", language="c")
        q = T("Is the time a secret?", 34, YELLOW)
        n = chip("there's a clock on every wall", RED, 26)
        fit(stack(c, q, n, buff=0.65))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(c.lines[1], BLUE)))
        self.L(2, Transform(b, hl(c.lines[3], YELLOW)))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(q))
        self.L(8)
        self.L(9, up(n))


TK_OUT = ["$ ./token | tee tokens.txt",
          "reset token for alice: 7abf8fc509f8b5552ce1163b2f91a4f1",
          "reset token for admin: 74353a0d17cf0dc077562b106dcbae60"]


class Strong(Sec):
    SID = "strong"

    def body(self):
        t = title("It looks strong")
        p = term(TK_OUT, 24, ENV)
        a = chip("guess the digits: hopeless", GREEN, 26)
        b = chip("guess the second: not so many", RED, 26)
        fit(stack(p, a, b, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3)
        self.L(4, up(a))
        self.L(5)
        self.L(6)
        self.L(7, a.animate.set_opacity(0.3))
        self.L(8, up(b))
        self.L(9)
        self.L(10)


CR_OUT = ["$ ./crack $(sed -n 's/.*alice: //p' tokens.txt)",
          "seed found: 1797289039 (0 seconds ago, 1 tries)",
          "predicted admin token:  74353a0d17cf0dc077562b106dcbae60"]


class Crack(Sec):
    SID = "crack"

    def body(self):
        t = title("Now we're the attacker")
        tk = term(TK_OUT, 21, ENV)
        steps = row(chip("take a second", BLUE, 23), chip("make a token", YELLOW, 23), chip("compare", GREEN, 23), buff=1.0)
        p = term(CR_OUT, 21, ENV)
        fit(stack(tk, steps, p, buff=0.4))
        a = [arrow(steps[0], steps[1], how="right"), arrow(steps[1], steps[2], how="right")]
        hide(p)
        hide(tk, 2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tk), Create(b := hl(tk.lines[1], BLUE)))
        self.L(2)
        self.L(3, up(steps[0]))
        self.L(4)
        self.L(5, [GrowArrow(a[0]), up(steps[1])], [GrowArrow(a[1]), up(steps[2])])
        self.L(6, Indicate(steps[0], color=BLUE))
        self.L(7)
        self.L(8, FadeIn(p), show(p, 1))
        self.L(9)
        self.L(10, show(p, 2))
        self.L(11, show(tk, 2))
        self.L(12, Transform(b, hl(tk.lines[2], RED)), Create(hl(p.lines[2], RED)))
        self.L(13)


DAY = ["$ ./crack 00000000000000000000000000000000",
       "not found: tried all 86400 seeds of the last 24 hours in 161 ms"]


class Day(Sec):
    SID = "day"

    def body(self):
        t = title("A whole day of seconds")
        p = term(DAY, 23, ENV)
        a = chip("86,400 seconds in 0.16 seconds", RED, 27)
        d = box("Debian, 2008", 8.4, 1.2, YELLOW, size=27, sub="only about 32,000 possible starting points", subsize=20)
        fit(stack(p, a, d, buff=0.65))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(4, up(a))
        self.L(5)
        self.L(6)
        self.L(7, up(d[0]), FadeIn(d[1][0]))
        self.L(8, FadeIn(d[1][1]))


class BetterSeed(Sec):
    SID = "better_seed"

    def body(self):
        t = title("What if the seed is good?")
        s = box("seed", 2.8, 1.1, GREEN, size=27, sub="nobody knows it", subsize=17)
        r = box("the recipe", 3.2, 1.1, BLUE, size=27)
        o = box("numbers", 2.8, 1.1, YELLOW, size=27, sub="everybody sees them", subsize=16)
        g = row(s, r, o, buff=1.4)
        q = T("Is it safe now?", 32, FG)
        q2 = chip("how many numbers give it away?", RED, 27)
        fit(stack(g, q, q2, buff=0.8))
        a, b = arrow(s, r, how="right"), arrow(r, o, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2)
        self.L(3, FadeIn(q))
        self.L(4)
        self.L(5, [GrowArrow(a), FadeIn(r)], [GrowArrow(b), FadeIn(o)])
        self.L(6, Indicate(o, color=YELLOW))
        self.L(7, up(q2))
        self.L(8)


def deck(k=0, vals=()):
    """A row of ten face-down cards standing for the 624 inner numbers; the first k are open."""
    v = [vals[i] if i < k else "?" for i in range(9)] + ["..."]
    return cells(v, w=1.0, h=1.05, color=PURPLE, size=26)


class Twister(Sec):
    SID = "twister"

    def body(self):
        t = title("Inside the Mersenne Twister")
        d = deck()
        l = T("624 numbers inside (a picture, not real values)", 20, DIM)
        sh = box("shake the bits", 4.0, 0.9, BLUE, size=25)
        o = chip("the number you see", YELLOW, 25)
        n = T("the shaking can be undone", 28, RED)
        fit(stack(VGroup(d, l).arrange(DOWN, buff=0.2), sh, o, n, buff=0.5))
        sh.set_x(d[0].get_x() + 1.4)
        o.set_x(sh.get_x())
        n.next_to(sh, RIGHT, buff=0.9)
        a = Line([d[0].get_x(), d[0].get_bottom()[1], 0], [d[0].get_x(), sh.get_top()[1], 0], color=DIM, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        b = arrow(sh, o, how="down")
        l.align_to(d, RIGHT)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(d), FadeIn(l))
        self.L(3)
        self.L(4, Create(h := hl(d[0], YELLOW)))
        self.L(5, [Create(a), FadeIn(sh)], [GrowArrow(b), FadeIn(o)])
        self.L(6)
        self.L(7, FadeIn(n))
        self.L(8, Transform(h, hl(d[0], RED)))
        self.L(9)


class Clone(Sec):
    SID = "clone"

    def body(self):
        t = title("Building a copy")
        w = T("(a picture, not real values)", 17, DIM)
        vals = list("5838174026")
        orig, mine = deck(), deck()
        lo, lm = T("the original", 23, PURPLE), T("our copy", 23, GREEN)
        g = stack(lo, orig, lm, mine, w, buff=0.25)
        n = chip("after 624 numbers: a perfect copy", GREEN, 27)
        fit(stack(g, n, buff=0.5))
        full = deck(9, vals)
        full.scale(mine.width / full.width).move_to(mine)
        for c in full:
            c[0].set_stroke(GREEN)
        self.add(t)
        self.L(0, FadeIn(VGroup(lo, orig)))
        self.L(1, FadeIn(VGroup(lm, mine)), FadeIn(w))
        self.L(2, [FadeOut(mine[0]), FadeIn(full[0])])
        self.L(3, LaggedStart(*[FadeIn(c) for c in full[1:]], lag_ratio=0.3, run_time=1.8), FadeOut(mine[1:], run_time=0.2))
        self.L(4, Create(b := hl(full, GREEN)))
        self.L(5, up(n))
        self.L(6)
        self.L(7, FadeOut(b))
        self.L(8, Indicate(full, color=GREEN, scale_factor=1.04))


D_OUT = ["$ python3 mt_predict.py",
         "predicted: ['e3898168', 'febdf02d', 'fcf6159b', '276c496c', 'b565db45']",
         "actual:    ['e3898168', 'febdf02d', 'fcf6159b', '276c496c', 'b565db45']",
         "next randint(1, 6) rolls, predicted: [4, 4, 2, 6, 3, 6, 1, 6, 3, 3]",
         "next randint(1, 6) rolls, actual:    [4, 4, 2, 6, 3, 6, 1, 6, 3, 3]"]


class Dice(Sec):
    SID = "dice"

    def body(self):
        t = title("Predicting the dice")
        p = term(D_OUT, 22, ENV)
        n = T("Python docs: \"should not be used for security purposes\"", 24, YELLOW)
        fit(stack(p, n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3, Create(b := hl(VGroup(*p.lines[1:3]), GREEN)))
        self.L(4, FadeOut(b))
        self.L(5, show(p, 3))
        self.L(6)
        self.L(7, show(p, 4))
        self.L(8, Create(hl(VGroup(*p.lines[3:5]), GREEN)))
        self.L(9)
        self.L(10, up(n))
        self.L(11)


class TwoKinds(Sec):
    SID = "two_kinds"

    def body(self):
        t = title("Two kinds of random")
        a = box("looks random", 5.4, 1.4, BLUE, size=29, sub="games, tests, simulations", subsize=19)
        b = box("stays a surprise", 5.4, 1.4, GREEN, size=29, sub="keys, tokens, passwords", subsize=19)
        x = T("rand, Mersenne Twister", 22, DIM)
        y = T("cryptographically secure", 22, DIM)
        g = row(stack(a, x, buff=0.3), stack(b, y, buff=0.3), buff=1.0)
        n = chip("you already have one", YELLOW, 27)
        fit(stack(g, n, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), FadeIn(x))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(y))
        self.L(8, up(n))


class Kernel(Sec):
    SID = "kernel"

    def body(self):
        t = title("The kernel collects surprises")
        src = stack(chip("a key is pressed", BLUE, 23), chip("a disk answers", BLUE, 23), chip("other small events", BLUE, 23), buff=0.35)
        pool = box("stirred together", 3.0, 2.0, PURPLE, size=23)
        ci = box("a cipher", 2.4, 1.2, YELLOW, size=25)
        o = chip("random bytes", GREEN, 24)
        r = row(src, pool, ci, o, buff=0.95)
        s = T("the seed: no clock this time", 25, PURPLE)
        fit(stack(r, s, buff=0.8))
        a = [arrow(x, pool, how="right") for x in src]
        b, c = arrow(pool, ci, how="right"), arrow(ci, o, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(src[0]), up(src[1]))
        self.L(3, up(src[2]), [FadeIn(pool)] + [GrowArrow(x) for x in a])
        self.L(4)
        self.L(5, up(s))
        self.L(6)
        self.L(7, [GrowArrow(b), FadeIn(ci)], [GrowArrow(c), FadeIn(o)])
        self.L(8, Indicate(ci, color=YELLOW))
        self.L(9)


GR = ["unsigned char key[32];",
      "ssize_t n = getrandom(key, sizeof key, 0);",
      "if (n != (ssize_t)sizeof key) {",
      "    perror(\"getrandom\");",
      "    return 1;",
      "}"]
GR_OUT = ["$ ./getrandom",
          "got 32 bytes: 4bceac555aeb6e88fba2ac284b70d061...",
          "$ strace -e trace=getrandom ./getrandom",
          "got 32 bytes: f250dacd1e6b17da3f402fa82fe7b4ea..."]


class Ask(Sec):
    SID = "ask"

    def body(self):
        t = title("Just ask: getrandom")
        c = code(GR, 22, head="demo/getrandom.c (excerpt)", language="c")
        p = term(GR_OUT, 21, SHORT)
        fit(stack(c, p, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(b := hl(c.lines[1], GREEN)))
        self.L(2)
        self.L(3, Transform(b, hl(VGroup(*c.lines[2:6]))))
        self.L(4)
        self.L(5, FadeOut(b))
        self.L(6, FadeIn(p), show(p, 1))
        self.L(7, show(p, 2, 4))
        self.L(8)


PY = ["import secrets",
      "print(secrets.token_hex(16))"]
PY_OUT = ["$ strace -e trace=getrandom python3 -c '...'",
          "getrandom(\"\\xd5\\x44\\xb6\\xea\\xa6\\x6e\\x76\\x50\"..., 16, 0) = 16",
          "d544b6eaa66e76508e2d5dd40a26c773"]


class Python(Sec):
    SID = "python"

    def body(self):
        t = title("In Python: secrets")
        c = code(PY, 26, head="Python", language="python")
        p = term(PY_OUT, 22, SHORT)
        n = chip("same look, better source", GREEN, 26)
        fit(stack(c, p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(b := hl(c.lines[0], BLUE)))
        self.L(2, Transform(b, hl(c.lines[1], GREEN)))
        self.L(3)
        self.L(4, FadeOut(b), FadeIn(p))
        self.L(5, show(p, 1))
        self.L(6, Create(b2 := hl(p.lines[1], YELLOW)))
        self.L(7, show(p, 2), Transform(b2, hl(VGroup(*p.lines[1:3]), YELLOW)))
        self.L(8, FadeOut(b2))
        self.L(9)
        self.L(10, up(n))


class Myth(Sec):
    SID = "myth"

    def body(self):
        t = title("Can it run out?")
        a = box("\"wait until the counter is full\"", 8.6, 1.0, RED, size=26)
        b = box("once started, it doesn't run dry", 8.6, 1.0, GREEN, size=26)
        s, r, k = chip("boot", YELLOW, 25), chip("getrandom waits", BLUE, 25), chip("ready", GREEN, 25)
        g = row(s, r, k, buff=1.2)
        fit(stack(a, b, g, buff=0.8))
        x = Line(a.get_left(), a.get_right(), color=RED, stroke_width=5)
        a1, a2 = arrow(s, r, how="right"), arrow(r, k, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, Create(x))
        self.L(3)
        self.L(4, up(b))
        self.L(5)
        self.L(6, FadeIn(s))
        self.L(7, GrowArrow(a1), FadeIn(r))
        self.L(8, GrowArrow(a2), FadeIn(k))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("same seed, same numbers: the time is no secret", RED),
            ("a better seed isn't enough", YELLOW),
            ("games and tests: the normal random function", BLUE),
            ("secrets: ask the operating system", GREEN))], buff=0.25)
        n = T("Next: crypto 06, a secret agreed in public", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)
