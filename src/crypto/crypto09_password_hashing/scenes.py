"""crypto09 scenes. Terminal panels are taken from demo/out.txt (real run on a small VPS: Ubuntu 24.04,
Python 3.12, OpenSSL 3.0.13); digests cut with .. and left out lines are marked shortened in the head.
Users and passwords are invented. The door and the desks are drawings, labelled on screen."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart,
    Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13)"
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


def run(prefix, nth=0):
    """The output of the nth command of demo/out.txt that starts with prefix."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res and res[-1].strip() == "":
        res.pop()
    return res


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


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def only_picture(s="just a picture, not demo output"):
    return T(s, 17, DIM)


def tint(b, c):
    return b[0].animate.set_stroke(c)

def cut(ls, n=16):
    """Shorten long digests to n characters and '..'."""
    return [re.sub(r"([0-9a-f]{%d})[0-9a-f]{12,}" % n, r"\1..", l) for l in ls]


PLAIN = cut(run("cat plain.txt"), 24)
SALTED = cut(run("cat salted.txt"), 16)
CR_PLAIN = run("python3 crack.py plain")
CR_SALTED = run("python3 crack.py salted")
CR_SCRYPT = run("python3 crack.py scrypt")


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  09", 20, BLUE, weight="BOLD")
        big = T("Where do passwords go?", 56, weight="BOLD")
        sub = T("password hashing", 28, DIM)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b = box("password", 3.2, 1.1, YELLOW, size=26), box("a file", 3.2, 1.1, BLUE, size=26)
        r = row(a, b, buff=2.4)
        tp = row(chip("break it", RED, 24), chip("repair it", GREEN, 24), buff=0.6)
        fit(stack(kick, big, sub, bar, r, tp, buff=0.4), top=3.3)
        ar = arrow(a, b, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(a))
        self.L(2, [GrowArrow(ar), FadeIn(b)])
        self.L(3, FadeIn(sub), GrowFromEdge(bar, LEFT))
        self.L(4, tint(b, RED))
        self.L(5)
        self.L(6, up(tp[0]))
        self.L(7, up(tp[1]))


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("One day, the file is gone")
        a, b = box("our file", 3.6, 1.2, BLUE, size=27), box("a copy", 3.6, 1.2, RED, size=27, sub="at the attacker's home", subsize=18)
        r = row(a, b, buff=2.8)
        c = row(chip("no login page", DIM, 23), chip("nobody watching", DIM, 23), chip("all the time in the world", DIM, 23), buff=0.4)
        d = chip("one password often opens many doors", YELLOW, 24)
        n = chip("how useful will the file be?", GREEN, 27)
        fit(stack(r, c, d, n, buff=0.55))
        ar = arrow(a, b, RED, how="right")
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1)
        self.L(2, [GrowArrow(ar), FadeIn(b)])
        self.L(3, up(c[0]))
        self.L(4, up(c[1]), up(c[2]))
        self.L(5, up(d))
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Hash(Sec):
    SID = "hash"

    def body(self):
        t = title("First idea: store a fingerprint")
        r = row(box("password", 3.0, 1.0, YELLOW, size=25), box("hash", 3.0, 1.0, BLUE, size=25, sub="SHA-256", subsize=17),
                box("fingerprint", 3.0, 1.0, GREEN, size=25), buff=1.2)
        p = term(["$ cat plain.txt"] + PLAIN, 23, head="bash  (invented users)  # digits shortened with ..")
        fit(stack(r, p, buff=0.6))
        a = [arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")]
        self.add(t)
        self.L(0, FadeIn(r[0]))
        self.L(1, [GrowArrow(a[0]), FadeIn(r[1])])
        self.L(2, [GrowArrow(a[1]), FadeIn(r[2])])
        self.L(3)
        self.L(4, Indicate(r[2], color=GREEN))
        self.L(5, FadeIn(p))
        self.L(6)
        self.L(7)
        self.L(8)


class Twins(Sec):
    SID = "twins"

    def body(self):
        t = title("Look a little closer")
        p = term(PLAIN, 23, head="plain.txt  # digits shortened with ..")
        a, b = box("password", 3.4, 1.0, YELLOW, size=25), box("fingerprint", 3.4, 1.0, GREEN, size=25)
        r = row(a, b, buff=3.6)
        fit(stack(p, r, buff=0.9), bottom=-1.8)
        f = Line(a.get_right() + UP * 0.22, b.get_left() + UP * 0.22, color=GREEN, stroke_width=4, buff=0.1).add_tip(tip_length=0.2)
        k = Line(b.get_left() + DOWN * 0.22, a.get_right() + DOWN * 0.22, color=RED, stroke_width=4, buff=0.1).add_tip(tip_length=0.2)
        fl = T("guess: easy", 21, GREEN).next_to(f, UP, buff=0.1)
        kl = T("back: impossible", 21, RED).next_to(k, DOWN, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(h := VGroup(hl(p.lines[0], YELLOW), hl(p.lines[2], YELLOW))))
        self.L(2)
        self.L(3)
        self.L(4, FadeOut(h), FadeIn(r))
        self.L(5, [Create(k), FadeIn(kl)])
        self.L(6)
        self.L(7, [Create(f), FadeIn(fl)])
        self.L(8)
        self.L(9, Indicate(b, color=GREEN))


class Guess(Sec):
    SID = "guess"

    def body(self):
        t = title("How people make a password")
        g = row(*[box(s, 2.75, 1.0, c, size=23, sub=u, subsize=17) for s, c, u in (
            ("summer", BLUE, "a word"), ("Summer", BLUE, "a big letter"),
            ("Summer2024", YELLOW, "a year"), ("Summer2024!", RED, "a symbol"))], buff=0.55)
        p = term(["$ python3 wordlist.py"] + run("python3 wordlist.py"), 22, head="bash  (small VPS)")
        fit(stack(g, p, buff=1.0))
        a = [arrow(x, y, how="right") for x, y in zip(g, g[1:])]
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g[0]))
        for i in range(3):
            self.L(i + 2, [GrowArrow(a[i]), FadeIn(g[i + 1])])
        self.L(5)
        self.L(6, FadeIn(p))
        self.L(7)
        self.L(8, show(p, 1, 3))


class Crack(Sec):
    SID = "crack"

    def body(self):
        t = title("Attacking our own file")
        p = term(["$ python3 crack.py plain"] + CR_PLAIN, 25, head="bash  (small VPS: Python 3.12)")
        n = chip("five of six, in less than a second", RED, 27)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2)
        self.L(3, show(p, 1, 8))
        self.L(4)
        self.L(5, Create(h := hl(VGroup(*p.lines[1:6]), RED)))
        self.L(6, Transform(h, hl(p.lines[7], RED)), up(n))
        self.L(7, Transform(h, hl(p.lines[1], YELLOW)))
        self.L(8, Transform(h, hl(p.lines[6], GREEN)))


class Salt(Sec):
    SID = "salt"

    def body(self):
        t = title("A pinch of salt")
        s, w = box("salt", 2.8, 1.0, PURPLE, size=25, sub="random, one per user", subsize=17), box("password", 2.8, 1.0, YELLOW, size=25)
        h, f = box("hash", 2.4, 1.0, BLUE, size=25), box("fingerprint", 2.8, 1.0, GREEN, size=25)
        plus = T("+", 34)
        r = row(s, plus, w, h, f, buff=0.35)
        VGroup(h, f).shift(RIGHT * 0.7)
        f.shift(RIGHT * 0.7)
        p = term(["$ cat salted.txt"] + SALTED, 23, head="user, salt, fingerprint  # digits shortened with ..")
        fit(stack(r, p, buff=0.6))
        a = [arrow(w, h, how="right"), arrow(h, f, how="right")]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(s))
        self.L(3, Indicate(s, color=PURPLE))
        self.L(4, [FadeIn(plus), FadeIn(w)], [FadeIn(h), GrowArrow(a[0]), FadeIn(f), GrowArrow(a[1])])
        self.L(5, FadeIn(p))
        self.L(6)
        self.L(7, [Create(hl(p.lines[1], YELLOW)), Create(hl(p.lines[3], YELLOW))])
        self.L(8)


class SaltWhy(Sec):
    SID = "salt_why"

    def body(self):
        t = title("What the salt is good for")
        tb = box("one huge table", 4.0, 1.3, RED, size=26, sub="made once, in advance", subsize=19)
        fs = stack(*[box(f"stolen file {i}", 3.4, 0.8, BLUE, size=22) for i in (1, 2, 3)], buff=0.3)
        r = row(tb, fs, buff=3.0)
        n = chip("with salt: start from zero, for every user", GREEN, 27)
        fit(stack(r, n, buff=0.8))
        a = [arrow(tb, x, RED, how="right") for x in fs]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tb))
        self.L(2)
        self.L(3, FadeIn(fs), [GrowArrow(x) for x in a])
        self.L(4, [FadeOut(x) for x in a] + [tb.animate.set_opacity(0.3)])
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class CrackAgain(Sec):
    SID = "crack_again"

    def body(self):
        t = title("The same attack, with salt")
        p = term(["$ python3 crack.py salted"] + CR_SALTED, 24, head="bash  (small VPS: Python 3.12)")
        n = row(chip("work can't be shared", GREEN, 25), chip("one guess is still cheap", RED, 25), buff=0.6)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2)
        self.L(3, show(p, 1, 8))
        self.L(4, Create(h := hl(VGroup(*p.lines[1:6]), RED)))
        self.L(5, Transform(h, hl(p.lines[7], YELLOW)))
        self.L(6)
        self.L(7)
        self.L(8, up(n[0]))
        self.L(9, up(n[1]))


class Fast(Sec):
    SID = "fast"

    def body(self):
        t = title("Too fast for passwords")
        a = box("our small server", 6.0, 1.3, BLUE, size=26, sub="half a million guesses a second (measured)", subsize=19)
        b = box("a graphics card", 6.0, 1.3, RED, size=26, sub="20 billion a second (published hashcat, RTX 4090)", subsize=17)
        c = row(chip("a login: one password", GREEN, 25), chip("an attacker: billions", RED, 25), buff=0.7)
        fit(stack(row(a, b, buff=0.7), c, buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(a))
        self.L(4, FadeIn(b))
        self.L(5)
        self.L(6)
        self.L(7, up(c[0]))
        self.L(8, up(c[1]))
        self.L(9)


class Slow(Sec):
    SID = "slow"

    def body(self):
        t = title("Slow on purpose")
        d = row(box("you", 4.4, 1.2, GREEN, size=26, sub="one key, half a second", subsize=19),
                box("a burglar", 4.4, 1.2, RED, size=26, sub="a million keys, half a second each", subsize=19), buff=1.0)
        note = only_picture("just a picture")
        c = row(*[box("hash", 1.9, 0.9, BLUE, size=23) for _ in range(4)], T("...", 30), box("stored", 2.0, 0.9, GREEN, size=23), buff=0.55)
        n = chip("every single guess pays this price", YELLOW, 26)
        fit(stack(d, note, c, n, buff=0.5))
        a = [arrow(c[i], c[i + 1], how="right") for i in range(5)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(note))
        self.L(2, FadeIn(d[0]))
        self.L(3, FadeIn(d[1]))
        self.L(4, FadeIn(c[0]))
        self.L(5, LaggedStart(*[x for i in range(5) for x in (GrowArrow(a[i]), FadeIn(c[i + 1]))], lag_ratio=0.3, run_time=3.5))
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("A big desk for every guess")
        w = VGroup(*[box("", 0.42, 0.42, RED) for _ in range(40)]).arrange_in_grid(4, 10, buff=0.12)
        wl = T("many little workers", 21, RED)
        d = VGroup(*[box("desk", 2.2, 0.9, BLUE, size=21) for _ in range(4)]).arrange_in_grid(2, 2, buff=0.25)
        dl = T("room for only a few desks", 21, BLUE)
        r = row(stack(w, wl, buff=0.25), stack(d, dl, buff=0.25), buff=1.6)
        note = only_picture("just a picture: a real card has thousands")
        n = chip("scrypt: slow, and hungry for memory", GREEN, 27)
        fit(stack(r, note, n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(w), FadeIn(wl), FadeIn(note)])
        self.L(2)
        self.L(3, FadeIn(d[0]))
        self.L(4, Indicate(d[0], color=BLUE))
        self.L(5)
        self.L(6, FadeIn(VGroup(*d[1:])))
        self.L(7, FadeIn(dl))
        self.L(8, VGroup(*w[4:]).animate.set_opacity(0.25))
        self.L(9, up(n))


class CrackSlow(Sec):
    SID = "crack_slow"

    def body(self):
        t = title("The same attack, against scrypt")
        p = term(["$ python3 crack.py scrypt"] + CR_SCRYPT[-2:], 22, head="bash  (small VPS: Python 3.12)  # shortened")
        a = box("fast hash", 5.2, 1.2, RED, size=26, sub="the whole list: 0.69 seconds", subsize=20)
        b = box("scrypt", 5.2, 1.2, GREEN, size=26, sub="the whole list: 41 hours per user", subsize=20)
        fit(stack(p, row(a, b, buff=0.8), buff=1.0))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2)
        self.L(3, show(p, 1), Create(h := hl(p.lines[1], YELLOW)))
        self.L(4)
        self.L(5)
        self.L(6, show(p, 2), Transform(h, hl(p.lines[2], GREEN)))
        self.L(7)
        self.L(8, FadeIn(a), FadeIn(b))


class Dave(Sec):
    SID = "dave"

    def body(self):
        t = title("Poor Dave")
        p = term(["$ python3 crack.py scrypt"] + CR_SCRYPT[:6], 24, head="bash  (small VPS: Python 3.12)  # shortened")
        n = row(chip("check against known bad ones", YELLOW, 25), chip("allow long passwords", GREEN, 25), buff=0.6)
        fit(stack(p, n, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(h := hl(p.lines[4], RED)))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n[0]))
        self.L(8, up(n[1]))


STORE = run("python3 store.py")


def rec(l):
    """name $scrypt$settings$salt..$hash.."""
    head, salt, dig = l.rsplit("$", 2)
    return f"{head}${salt[:6]}..${dig[:6]}.."


class Login(Sec):
    SID = "login"

    def body(self):
        t = title("Every line says how it was made")
        old, new = next(l for l in STORE if l.startswith("bob")), STORE[-1]
        p = term([rec(old)], 28, head="Bob's line before the login  # shortened with ..")
        q = term([rec(new)], 28, head="and after it  # shortened with ..")
        m = term([next(l for l in STORE if "record upgraded" in l)], 24, head="python3 store.py  # shortened")
        lab = row(chip("the function", BLUE, 22), chip("its settings", YELLOW, 22), chip("salt and fingerprint", DIM, 22), buff=0.4)
        fit(stack(p, lab, m, q, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, FadeIn(lab))
        self.L(3, Create(h := hl(p.lines[0], YELLOW)))
        self.L(4, FadeOut(h), FadeIn(m))
        self.L(5, FadeIn(q))
        self.L(6, p.animate.set_opacity(0.3))
        self.L(7)
        self.L(8, Create(hl(q.lines[0], GREEN)))


class Library(Sec):
    SID = "library"

    def body(self):
        t = title("In your own project")
        a = box("a good library", 6.4, 1.1, BLUE, size=27, sub="salt, settings, and the line in the file", subsize=19)
        b = box("Argon2id", 6.4, 1.1, GREEN, size=29, sub="slow, and hungry for memory", subsize=19)
        n = T("not run in this demo (OpenSSL 3.0 doesn't have it)", 21, DIM)
        fit(stack(a, b, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3, FadeIn(b))
        self.L(4)
        self.L(5, Indicate(b, color=GREEN))
        self.L(6, FadeIn(n))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("one day the file may leak", RED),
            ("a normal hash is much too fast", YELLOW),
            ("salt: every line different, no shared work", PURPLE),
            ("a slow, hungry function: every guess is expensive", GREEN))], buff=0.25)
        n = T("Next: crypto 10, secure boot", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
