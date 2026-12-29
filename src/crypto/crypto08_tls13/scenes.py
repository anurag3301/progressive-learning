"""crypto08 scenes. Terminal panels are lines of demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12), with lines left out where the head says shortened.
The message diagrams are drawn from RFC 8446, section 2."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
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

TRACE = "recorded messages, demo/out.txt  # shortened"
T13 = run("grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=|_version=")


def pick(lines, *needles):
    """The first line containing each needle, searching forward."""
    res, i = [], 0
    for n in needles:
        i = at(lines, n, i)
        res.append(lines[i])
        i += 1
    return res


class Talk(VGroup):
    """Client and server with their time lines; msg(y, ...) draws one message between them."""
    X = 4.6

    def __init__(self, top=2.1, bottom=-2.4):
        self.c = box("client", 2.6, 0.75, BLUE, size=25).move_to([-self.X, top, 0])
        self.s = box("server", 2.6, 0.75, PURPLE, size=25).move_to([self.X, top, 0])
        lines = [Line(b.get_bottom(), [b.get_x(), bottom, 0], color=DIM, stroke_width=2) for b in (self.c, self.s)]
        super().__init__(self.c, self.s, *lines)

    def msg(self, y, text, right, color=FG, size=22):
        x = self.X - 0.12
        a, b = ([-x, y, 0], [x, y, 0]) if right else ([x, y, 0], [-x, y, 0])
        l = Line(a, b, color=color, stroke_width=3).add_tip(tip_length=0.2)
        return VGroup(l, T(text, size, color).move_to([0, y + 0.24, 0]))


def send(m):
    return [Create(m[0]), FadeIn(m[1])]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  08", 20, BLUE, weight="BOLD")
        big = T("The secret handshake", 58, weight="BOLD")
        sub = T("what happens before the little lock appears (TLS 1.3)", 26, DIM)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b = box("browser", 3.0, 1.1, BLUE, size=26), box("server", 3.0, 1.1, PURPLE, size=26)
        r = row(a, b, buff=3.6)
        n = chip("one message at a time", GREEN, 25)
        fit(stack(kick, big, sub, bar, r, n, buff=0.42), top=3.3)
        l = Line(a.get_right(), b.get_left(), color=GREEN, stroke_width=5)
        s = T("shared secret", 20, GREEN).next_to(l, UP, buff=0.12)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(sub))
        self.L(2)
        self.L(3, FadeIn(a), FadeIn(b))
        self.L(4, [Create(l), FadeIn(s)])
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6, up(n))
        self.L(7)


class Wishes(Sec):
    SID = "wishes"

    def body(self):
        t = title("Three wishes")
        w = [box(s, 5.2, 1.0, c, size=25) for s, c in (
            ("a shared secret", BLUE), ("the right person", PURPLE), ("nobody reads or changes it", GREEN))]
        h = [box(s, 5.2, 1.0, c, size=25) for s, c in (
            ("key exchange", BLUE), ("certificates", PURPLE), ("authenticated encryption", GREEN))]
        rows = [row(a, b, buff=1.4) for a, b in zip(w, h)]
        n = chip("TLS puts them in the right order", YELLOW, 26)
        fit(stack(*rows, n, buff=0.4))
        a = [arrow(x, y, how="right") for x, y in zip(w, h)]
        self.add(t)
        self.L(0)
        for i in range(3):
            self.L(i + 1, FadeIn(w[i]))
        self.L(4)
        for i in range(3):
            self.L(i + 5, [GrowArrow(a[i]), FadeIn(h[i])])
        self.L(8, up(n))


class Setup(Sec):
    SID = "setup"

    def body(self):
        t = title("A server and a client, on one machine")
        c = box("client", 3.6, 1.2, BLUE, size=27, sub="openssl s_client", subsize=19)
        s = box("server", 3.6, 1.2, PURPLE, size=27, sub="openssl s_server", subsize=19)
        r = row(c, s, buff=3.4)
        c1, c2 = chip("trusts cert.pem", GREEN, 21), chip("shows cert.pem", GREEN, 21)
        o = run("openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3")
        p = term(["$ openssl s_client ... -tls1_3 ..."] + pick(o, "Verification: OK", "New, TLSv1.3"), 23, head=SHORT)
        fit(stack(r, row(c1, c2, buff=3.4), p, buff=0.45))
        c1.set_x(c.get_x())
        c2.set_x(s.get_x())
        a = arrow(c, s, how="right")
        note = T("records every message", 20, YELLOW).next_to(a, UP, buff=0.12)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(c))
        self.L(1)
        self.L(2, up(c2))
        self.L(3, up(c1))
        self.L(4)
        self.L(5, FadeIn(note))
        self.L(6, [GrowArrow(a), FadeIn(p)])
        self.L(7, show(p, 1, 3), Create(hl(p.lines[2], GREEN)))
        self.L(8)


class Hello(Sec):
    SID = "hello"

    def body(self):
        t = title("The client says hello")
        l = pick(T13, "ClientHello, Length", "cipher_suites", "TLS_AES_128", "extension_type=server_name")
        p = term([x[4:] for x in l], 24, head=TRACE)
        b = box("\"hello, these are the languages I speak\"", 8.6, 1.0, BLUE, size=25)
        n = chip("nothing is secret yet: anyone can read this", YELLOW, 25)
        fit(stack(b, p, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(p), Create(h := hl(p.lines[0], BLUE)))
        self.L(1)
        self.L(2, FadeIn(b))
        self.L(3, Transform(h, hl(VGroup(p.lines[1], p.lines[2]), GREEN)))
        self.L(4, Transform(h, hl(p.lines[3], PURPLE)))
        self.L(5, FadeOut(h))
        self.L(6, up(n))
        self.L(7)


class Guess(Sec):
    SID = "guess"

    def body(self):
        t = title("A clever guess")
        ks = at(T13, "extension_type=key_share")
        l = [T13[ks].strip(), T13[ks + 1].strip(), T13[ks + 2].strip()[:38] + "..."]
        p = term(l, 24, head="in the client hello, demo/out.txt  # shortened")
        a = box("ask first, then wait", 5.0, 1.0, DIM, size=25)
        b = box("guess, and send it now", 5.0, 1.0, GREEN, size=25)
        r = row(a, b, buff=1.0)
        n = chip("a right guess saves a whole trip", GREEN, 26)
        fit(stack(r, p, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(a))
        self.L(5)
        self.L(6, FadeIn(b))
        self.L(7, FadeIn(p), Create(h := hl(p.lines[0], YELLOW)))
        self.L(8, Transform(h, hl(p.lines[2], YELLOW)))
        self.L(9, FadeOut(h), up(n))


class Reply(Sec):
    SID = "reply"

    def body(self):
        t = title("The server answers")
        k = Talk(top=2.2, bottom=-0.6)
        m1 = k.msg(1.0, "client hello + its half", True, BLUE)
        m2 = k.msg(0.1, "server hello + its half", False, PURPLE)
        kc = box("same secret", 3.4, 0.9, GREEN, size=24).move_to([-4.6, -1.1, 0])
        ks = box("same secret", 3.4, 0.9, GREEN, size=24).move_to([4.6, -1.1, 0])
        e = box("listener", 3.2, 0.9, RED, size=24, sub="saw both halves, no secret", subsize=16).move_to([0, -1.1, 0])
        n = chip("two messages, one key", YELLOW, 25).move_to([0, -2.15, 0])
        self.add(t, k, m1)
        self.L(0, send(m2))
        self.L(1)
        self.L(2, Indicate(m2[1], color=PURPLE))
        self.L(3)
        self.L(4, FadeIn(kc))
        self.L(5, FadeIn(ks))
        self.L(6, [Indicate(kc, color=GREEN), Indicate(ks, color=GREEN)])
        self.L(7)
        self.L(8, FadeIn(e))
        self.L(9, up(n))


class Dark(Sec):
    SID = "dark"

    def body(self):
        t = title("The lights go out")
        i = at(T13, "Certificate, Length") - 3
        l = [x.strip() for x in T13[i:i + 4]]
        p = term(l, 26, head="one message in our recording, demo/out.txt")
        o = chip("from outside: just \"application data\"", RED, 24)
        s = chip("inside: the real label", GREEN, 24)
        env = row(*[box("sealed", 2.4, 1.0, YELLOW, size=23) for _ in range(4)], buff=0.35)
        fit(stack(p, row(o, s, buff=0.5), env, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(p))
        self.L(4, Create(h := hl(p.lines[1], RED)), up(o))
        self.L(5, Transform(h, hl(VGroup(p.lines[2], p.lines[3]), GREEN)), up(s))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(env))
        self.L(9)


class Who(Sec):
    SID = "who"

    def body(self):
        t = title("A secret, but with whom?")
        a, s = box("client", 3.0, 1.1, BLUE, size=26), box("server?", 3.0, 1.1, PURPLE, size=26)
        r = row(a, s, buff=5.2)
        c = row(*[box("certificate", 3.0, 0.9, c_, size=23, sub=u, subsize=17) for c_, u in (
            (GREEN, "the server's"), (DIM, "a copy"), (DIM, "another copy"))], buff=0.5)
        n = chip("showing the card is not enough", RED, 26)
        fit(stack(r, c, n, buff=0.75))
        ar = arrow(s, a, GREEN, how="right")
        lab = T("certificate", 21, GREEN).next_to(ar, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(s))
        self.L(1)
        self.L(2, [GrowArrow(ar), FadeIn(lab)])
        self.L(3)
        self.L(4, FadeIn(c[0]))
        self.L(5, FadeIn(c[1]), FadeIn(c[2]))
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(s, color=YELLOW))


class Proof(Sec):
    SID = "proof"

    def body(self):
        t = title("The proof: sign this conversation")
        parts = row(*[box(s, 3.7, 0.95, c, size=22) for s, c in (
            ("client hello + half", BLUE), ("server hello + half", PURPLE), ("certificate", GREEN))], buff=0.25)
        k = box("the server's private key", 5.0, 0.95, RED, size=24)
        sg = box("signature", 5.0, 0.95, YELLOW, size=25)
        low = row(k, sg, buff=1.6)
        m = chip("Mallory can't swap the halves", GREEN, 26)
        fit(stack(parts, low, m, buff=0.8))
        a = arrow(k, sg, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(parts), FadeIn(sg))
        self.L(2, [FadeIn(k), GrowArrow(a)])
        self.L(3, Indicate(k, color=RED))
        self.L(4)
        self.L(5, Create(h := hl(parts, YELLOW)))
        self.L(6)
        self.L(7, Transform(h, hl(VGroup(parts[0], parts[1]), YELLOW)))
        self.L(8, up(m))
        self.L(9)


class Finished(Sec):
    SID = "finished"

    def body(self):
        t = title("Comparing notes")
        a = box("client", 4.2, 1.3, BLUE, size=26, sub="what I heard", subsize=20)
        b = box("server", 4.2, 1.3, PURPLE, size=26, sub="what I said", subsize=20)
        r = row(a, b, buff=2.6)
        v = row(chip("check value", YELLOW, 24), chip("check value", YELLOW, 24), buff=2.6)
        bad, good = chip("one bit changed: stop", RED, 26), chip("same notes: done", GREEN, 26)
        fit(stack(r, v, row(bad, good, buff=0.8), buff=0.75))
        for x, y in zip(v, r):
            x.set_x(y.get_x())
        q = T("equal?", 24, FG).move_to([0, v.get_y(), 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r))
        self.L(2, FadeIn(v))
        self.L(3)
        self.L(4, FadeIn(q))
        self.L(5, up(bad))
        self.L(6)
        self.L(7, up(good))


class Trip(Sec):
    SID = "trip"

    def body(self):
        t = title("One trip there, one trip back")
        k = Talk()
        m1 = k.msg(1.15, "hello + its half", True, BLUE)
        m2 = VGroup(*[k.msg(y, s, False, c) for y, s, c in (
            (0.45, "hello + its half", PURPLE), (-0.15, "certificate + proof", YELLOW), (-0.75, "finished", YELLOW))])
        m3 = k.msg(-1.45, "finished", True, YELLOW)
        m4 = k.msg(-2.1, "\"the page, please\"", True, GREEN)
        leg = T("yellow and green: encrypted", 17, DIM).move_to([0, 2.1, 0])
        self.add(t, k)
        self.L(0)
        self.L(1, send(m1))
        self.L(2, *[send(m) for m in m2])
        self.L(3)
        self.L(4, send(m3))
        self.L(5, FadeIn(leg))
        self.L(6, send(m4))
        self.L(7, Indicate(m1[1], color=BLUE), Indicate(m2[0][1], color=PURPLE))
        self.L(8)


CHK = run("python3 tls13_check.py msg1.txt")
CHK2 = run("python3 tls13_check.py msg2.txt")


def fin(lines):
    return [l for l in lines if "Finished: computed" in l]


class Check(Sec):
    SID = "check"

    def body(self):
        t = title("Don't believe me, check it")
        a = box("recorded messages", 4.2, 1.0, BLUE, size=23)
        b = box("our script", 3.2, 1.0, YELLOW, size=23, sub="Python, no OpenSSL", subsize=17)
        c = box("finished values", 3.6, 1.0, GREEN, size=23)
        r = row(a, b, c, buff=0.9)
        p = term(["$ python3 tls13_check.py msg1.txt keys1.txt"] + fin(CHK), 21,
                 head="bash  (small VPS: Python 3.12)  # shortened")
        n = chip("our values = the values on the wire", GREEN, 26)
        fit(stack(r, p, n, buff=0.7))
        a1, a2 = arrow(a, b, how="right"), arrow(b, c, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b))
        self.L(2, [FadeIn(a), GrowArrow(a1)])
        self.L(3, [GrowArrow(a2), FadeIn(c)])
        self.L(4)
        self.L(5, FadeIn(p))
        self.L(6, show(p, 1, 3))
        self.L(7, Create(hl(VGroup(p.lines[1], p.lines[2]), GREEN)))
        self.L(8)
        self.L(9, up(n))


class Again(Sec):
    SID = "again"

    def body(self):
        t = title("The same server, a second time")
        s1, s2 = ([l for l in x if "x25519 share" in l] for x in (CHK, CHK2))
        a = term(s1, 24, head="first connection (tls13_check.py)  # shortened")
        b = term(s2, 24, head="second connection  # shortened")
        n = chip("new keys every time, thrown away at the end", GREEN, 26)
        fit(stack(a, b, n, buff=0.55))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1)
        self.L(2, FadeIn(b))
        self.L(3, [Create(hl(VGroup(*a.lines), BLUE)), Create(hl(VGroup(*b.lines), YELLOW))])
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Recording(Sec):
    SID = "recording"

    def body(self):
        t = title("A recording on a shelf")
        a = box("today", 3.6, 1.2, BLUE, size=26, sub="records your traffic", subsize=18)
        b = box("a year later", 3.6, 1.2, RED, size=26, sub="steals the private key", subsize=18)
        c = box("old recording", 3.6, 1.2, GREEN, size=26, sub="can it be opened?", subsize=18)
        r = row(a, b, c, buff=0.9)
        k = row(chip("private key: only signed", YELLOW, 23), chip("the secrets: long gone", GREEN, 23), buff=0.6)
        n = chip("forward secrecy: the past stays closed", GREEN, 27)
        fit(stack(r, k, n, buff=0.8))
        a1, a2 = arrow(a, b, how="right"), arrow(b, c, how="right")
        x = T("no", 26, RED, weight="BOLD").next_to(c, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1)
        self.L(2, [GrowArrow(a1), FadeIn(b)])
        self.L(3, [GrowArrow(a2), FadeIn(c)])
        self.L(4)
        self.L(5, FadeIn(x))
        self.L(6, up(k[0]))
        self.L(7, up(k[1]))
        self.L(8, Indicate(b, color=RED))
        self.L(9, tint(c, FG))
        self.L(10, up(n))


class Older(Sec):
    SID = "older"

    def body(self):
        t = title("The older way: TLS 1.2")
        k = Talk()
        m = [k.msg(y, s, d, c) for y, s, d, c in (
            (1.15, "hello, but no half", True, BLUE),
            (0.4, "hello, certificate, its half", False, PURPLE),
            (-0.35, "its half, finished", True, BLUE),
            (-1.1, "finished", False, PURPLE),
            (-1.85, "\"the page, please\"", True, GREEN))]
        two = chip("two trips", RED, 23).move_to([0, 2.1, 0])
        self.add(t, k)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, send(m[0]))
        self.L(4, send(m[1]), send(m[2]))
        self.L(5, send(m[3]), send(m[4]), up(two, run_time=0.5))
        self.L(6, Create(h := hl(m[1][1], RED, buff=0.04)))
        self.L(7)
        self.L(8)


class Wrong(Sec):
    SID = "wrong"

    def body(self):
        t = title("What if the guess is wrong?")
        k = Talk(bottom=-1.5)
        m = [k.msg(y, s, d, c) for y, s, d, c in (
            (1.15, "hello + X25519 half", True, BLUE),
            (0.4, "please use P-256", False, YELLOW),
            (-0.35, "hello + P-256 half", True, BLUE),
            (-1.1, "hello + its half, and so on", False, PURPLE))]
        n = chip("a wrong guess costs one extra trip", GREEN, 25).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(k))
        self.L(2, send(m[0]))
        self.L(3, send(m[1]))
        self.L(4, send(m[2]))
        self.L(5, send(m[3]))
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("the client guesses, and sends its half right away", BLUE),
            ("after the server's answer, everything is encrypted", YELLOW),
            ("the server signs the conversation to prove who it is", PURPLE),
            ("fresh keys every time: old recordings stay closed", GREEN))], buff=0.25)
        n = T("Next: crypto 09, password hashing", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)
