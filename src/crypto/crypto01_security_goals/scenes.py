"""crypto01 scenes. Terminal text is copied from real runs of demo/run.sh on a small VPS
(Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12). The salt is random, so hex dumps and tags differ per
run; the ones shown are from one run. Shortened commands and output say so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term,
    title,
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


def switch_row(bits, colors=None, w=0.8, h=0.85, size=30):
    """A row of light switches, drawn as cells holding 0 or 1."""
    g = cells(bits, w=w, h=h, color=DIM, size=size)
    for i, c in (colors or {}).items():
        g[i][0].set_stroke(c, width=5)
        g[i][1].set_color(c)
    return g


def flipped(bits, mask):
    return [b ^ m for b, m in zip(bits, mask)]


BITS = [0, 1, 1, 0, 1, 0, 0, 1]          # an illustration, not demo data
LIST = [1, 0, 1, 1, 0, 0, 1, 0]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  01", 20, BLUE, weight="BOLD")
        big = T("What crypto actually protects", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        msg = box("encrypted message", 5.0, 1.2, BLUE, size=28)
        a = chip("nobody can read it", GREEN, 26)
        b = chip("somebody rewrites it anyway", RED, 26)
        fit(stack(kick, big, bar, msg, row(a, b, buff=0.6), buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(msg))
        self.L(1, up(a))
        self.L(2)
        self.L(3, up(b), msg[0].animate.set_stroke(RED))
        self.L(4)
        self.L(5)
        self.L(6, GrowFromEdge(bar, LEFT))


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("A payment order")
        tm = term(["$ cat order.txt", "TO: alice   AMOUNT: 00000100 EUR"], 28, head=ENV)
        you, net, bank = box("you", 2.4, 1.0, BLUE), box("network", 3.4, 1.0, DIM, sub="not ours"), box("bank", 2.4, 1.0, GREEN)
        r = row(you, net, bank, buff=1.5)
        fit(stack(tm, r, buff=1.0))
        a1, a2 = arrow(you, net, how="right"), arrow(net, bank, how="right")
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, Create(h := hl(tm.lines[1])))
        self.L(2)
        self.L(3)
        self.L(4, FadeOut(h))
        self.L(5, [FadeIn(you), FadeIn(bank)])
        self.L(6, [FadeIn(net), GrowArrow(a1), GrowArrow(a2)])
        self.L(7, net[0].animate.set_stroke(RED))


class Goals(Sec):
    SID = "goals"

    def body(self):
        t = title("Three worries, three goals")
        g = VGroup()
        for worry, goal, c in (("somebody reads it", "confidentiality", BLUE),
                               ("somebody changes it", "integrity", YELLOW),
                               ("somebody pretends to be you", "authenticity", GREEN)):
            g.add(row(box(worry, 5.4, 0.95, DIM, size=26), box(goal, 4.2, 0.95, c, size=28), buff=1.2))
        g.arrange(DOWN, buff=0.4)
        n = chip("encryption covers only the first one", RED, 26)
        fit(stack(g, n, buff=0.6))
        ar = [arrow(x[0], x[1], how="right") for x in g]
        self.add(t)
        self.L(0)
        for i in range(3):
            self.L(2 * i + 1, FadeIn(g[i][0]))
            self.L(2 * i + 2, [GrowArrow(ar[i]), FadeIn(g[i][1])])
        self.L(7)
        self.L(8, up(n), Create(hl(g[0][1], BLUE)))


class Attacker(Sec):
    SID = "attacker"

    def body(self):
        t = title("Who are we up against?")
        a, b = box("you", 2.2, 0.9, GREEN), box("bank", 2.2, 0.9, GREEN)
        r = row(a, b, buff=7.0)
        l = box("the listener", 4.2, 1.1, BLUE, size=26, sub="reads what goes by", subsize=20)
        m = box("the one who touches", 5.2, 1.1, RED, size=26, sub="changes, drops, sends", subsize=20)
        n = chip("plan for this one: that's your threat model", YELLOW, 24)
        fit(stack(r, row(l, m, buff=0.9), n, buff=0.9))
        w = Line(a.get_right(), b.get_left(), color=DIM, stroke_width=5)
        y = w.get_y()

        def to_wire(x, c):
            return arrow(x, Line([x.get_x() - 0.1, y, 0], [x.get_x() + 0.1, y, 0]), c, how="up")

        al, am = to_wire(l, BLUE), to_wire(m, RED)
        self.add(t)
        self.L(0, [FadeIn(r), Create(w)])
        self.L(1, FadeIn(l))
        self.L(2, GrowArrow(al))
        self.L(3)
        self.L(4, FadeIn(m))
        self.L(5, GrowArrow(am))
        self.L(6)
        self.L(7, Indicate(m, color=RED))
        self.L(8, up(n))


ENC = ["$ openssl enc -aes-256-ctr ... -in order.txt -out order.enc",
       "$ xxd order.enc",
       "00000000: 5361 6c74 6564 5f5f 93be 9523 86c6 3d5f  Salted__...#..=_",
       "00000010: ce32 d169 c3b1 06f3 6358 0136 fe3c db0b  .2.i....cX.6.<..",
       "00000020: 96a5 149e 1010 e4dd 08f2 853d 630b ceef  ...........=c...",
       "00000030: 5e                                       ^"]


class Encrypt(Sec):
    SID = "encrypt"

    def body(self):
        t = title("Encrypting the order")
        tm = term(ENC, 22, head=SHORT)
        n = row(chip("nobody can read it", GREEN, 26), chip("but how does it work?", YELLOW, 26), buff=0.8)
        fit(stack(tm, n, buff=0.8))
        hide(tm)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 0))
        self.L(2, show(tm, 1, 6))
        self.L(3, Create(h := hl(VGroup(*tm.lines[3:6]), BLUE)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), up(n[0]))
        self.L(7)
        self.L(8, up(n[1]))


def switch_table(mask, extra=None):
    """Four labelled rows: message, secret list, encrypted, after decryption."""
    enc = flipped(BITS, mask)
    seen = list(enc)
    if extra is not None:
        seen[extra] ^= 1
    dec = flipped(seen, mask)
    lst = VGroup(*[T("flip" if m else "·", 20, YELLOW if m else DIM) for m in mask])
    rows = [("message", switch_row(BITS)), ("secret list", lst), ("encrypted", switch_row(enc)),
            ("decrypted", switch_row(dec))]
    y, g = 1.95, VGroup()
    for i, (n, r) in enumerate(rows):
        lab = T(n, 24, DIM)
        if i == 1:
            for j, x in enumerate(r):
                x.move_to([rows[0][1][j].get_x() + 1.2, y, 0])
        else:
            r.move_to([1.2, y, 0])
        lab.move_to([-3.4, y, 0], aligned_edge=RIGHT)
        g.add(VGroup(lab, r))
        y -= 0.9 if i < 2 else 1.25
    return g


class Switches(Sec):
    SID = "switches"

    def body(self):
        t = title("A row of light switches")
        g = switch_table(LIST)
        n = chip("flip and flip back: XOR", PURPLE, 24).move_to([0, -2.15, 0])
        for i, m in enumerate(LIST):
            if m:
                g[2][1][i][0].set_stroke(YELLOW, width=5)
        self.add(t)
        self.L(0, FadeIn(g[0]))
        self.L(1)
        self.L(2, FadeIn(g[1]))
        self.L(3, FadeIn(g[2]))
        self.L(4, Indicate(g[1][1], color=YELLOW))
        self.L(5, FadeIn(g[3]))
        self.L(6)
        self.L(7, up(n))


class Extra(Sec):
    SID = "extra"

    def body(self):
        t = title("One extra flip")
        k = 4
        g = switch_table(LIST, extra=k)
        old = g[2][1][k]
        new = VGroup(old[0].copy().set_stroke(RED, width=6),
                     T(str(BITS[k] ^ LIST[k] ^ 1), 30, RED, mono=True).move_to(old[0]))
        bad = g[3][1][k]
        bad[0].set_stroke(RED, width=6)
        bad[1].set_color(RED)
        same = VGroup(*[c for i, c in enumerate(g[3][1]) if i != k])
        n = chip("change it here, and it changes there", RED, 24).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, [FadeIn(g[0]), FadeIn(g[2])])
        self.L(1)
        self.L(2, [FadeOut(old), FadeIn(new)])
        self.L(3)
        self.L(4)
        self.L(5, [FadeIn(g[1]), FadeIn(g[3][0]), FadeIn(same)])
        self.L(6, FadeIn(bad))
        self.L(7, up(n))
        self.L(8, Indicate(new, color=RED))


FLIP = ['data = bytearray(open(path, "rb").read())',
        'for i, (k, w) in enumerate(zip(known, wanted)):',
        '    data[off + i] ^= k ^ w',
        'open(path, "wb").write(data)']


class Known(Sec):
    SID = "known"

    def body(self):
        t = title("The form isn't a secret")
        f = row(T("TO:", 32, DIM, mono=True), box("name", 2.4, 0.8, YELLOW),
                T("AMOUNT:", 32, DIM, mono=True), box("amount", 3.2, 0.8, RED),
                T("EUR", 32, DIM, mono=True), buff=0.3)
        c = code(FLIP, 24, head="demo/flip.py (hand-written, excerpt)", language="python")
        n = chip("no key anywhere", RED, 26)
        fit(stack(f, c, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(f))
        self.L(2)
        self.L(3)
        self.L(4, Create(h := hl(f[3], RED)))
        self.L(5, FadeOut(h), FadeIn(c))
        self.L(6, Create(hl(c.lines[2])))
        self.L(7, up(n))


RUN = ["$ python3 flip.py order.enc 36 00000100 99000100",
       "$ python3 flip.py order.enc 20 alice mallo",
       "$ openssl enc -d -aes-256-ctr ... -in order.enc",
       "TO: mallo   AMOUNT: 99000100 EUR",
       "exit status 0"]


class Attack(Sec):
    SID = "attack"

    def body(self):
        t = title("Rewriting the order")
        tm = fit(term(RUN, 26, head=SHORT))
        hide(tm)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 0))
        self.L(2, show(tm, 1))
        self.L(3)
        self.L(4, show(tm, 2))
        self.L(5, show(tm, 3), Create(h := hl(tm.lines[3], RED)))
        self.L(6, [FadeOut(h), show(tm, 4)])
        self.L(7, Create(hl(tm.lines[4])))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("The cipher did its job")
        a = row(box("keep it secret", 4.6, 1.1, GREEN, size=28), T("done", 30, GREEN), buff=0.5)
        b = row(box("notice changes", 4.6, 1.1, RED, size=28), T("nobody asked", 30, RED), buff=0.5)
        g = stack(a, b, buff=0.5, aligned_edge=LEFT)
        c = chip("CBC mode: some garbage, and the amount still changes", DIM, 24)
        n = chip("we need a second tool", YELLOW, 28)
        fit(stack(g, c, n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3, FadeIn(b))
        self.L(4)
        self.L(5, up(c))
        self.L(6)
        self.L(7, up(n))


HASH = ["$ sha256sum -c order.enc.sha256",
        "order.enc: FAILED",
        "$ sha256sum order.enc > order.enc.sha256     # the attacker",
        "$ sha256sum -c order.enc.sha256",
        "order.enc: OK"]


class Checksum(Sec):
    SID = "checksum"

    def body(self):
        t = title("First idea: add a checksum")
        tm = term(HASH, 24, head=SHORT + ", comment added")
        n = row(chip("catches accidents", GREEN, 26), chip("doesn't catch a person", RED, 26), buff=0.8)
        fit(stack(tm, n, buff=0.8))
        hide(tm)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tm))
        self.L(2, show(tm, 0, 2), Create(h := hl(tm.lines[1], GREEN)))
        self.L(3)
        self.L(4)
        self.L(5, [FadeOut(h), show(tm, 2)])
        self.L(6)
        self.L(7, show(tm, 3, 5))
        self.L(8, up(n[0]))
        self.L(9, Create(hl(tm.lines[4], RED)), up(n[1]))


class Mac(Sec):
    SID = "mac"

    def body(self):
        t = title("A seal only we can make")
        f = box("encrypted file", 3.6, 1.1, BLUE, size=26)
        k = box("second key", 3.0, 1.1, YELLOW, size=26, sub="you and the bank", subsize=18)
        h = box("HMAC", 2.6, 1.1, PURPLE, size=28)
        s = box("tag", 2.6, 1.1, GREEN, size=28, sub="the seal", subsize=20)
        r = row(f, h, s, buff=1.3)
        k.next_to(h, DOWN, buff=0.9)
        n = chip("encrypt first, then seal", GREEN, 26)
        n.next_to(k, DOWN, buff=0.6)
        fit(VGroup(r, k, n))
        a1, a2, a3 = arrow(f, h, how="right"), arrow(k, h, YELLOW, how="up"), arrow(h, s, GREEN, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2)
        self.L(3, FadeIn(k))
        self.L(4)
        self.L(5, FadeIn(h), [GrowArrow(a2), GrowArrow(a3)])
        self.L(6)
        self.L(7, Indicate(h, color=PURPLE))
        self.L(8, [FadeIn(f), GrowArrow(a1)], up(n))


class MacRun(Sec):
    SID = "mac_run"

    def body(self):
        t = title("The same attack, with a seal")

        def r(lab, tag, c):
            return row(T(lab, 26, DIM), T(tag, 32, c, mono=True), buff=0.5)

        a = r("tag we sent", "ce78595b97d22610...", GREEN)
        b = r("tag of what arrived", "46f9b1d4b75227d2...", RED)
        cap = T("from the real HMAC-SHA256 run, shortened", 18, DIM)
        g = stack(a, b, buff=0.7, aligned_edge=RIGHT)
        tm = term(["MAC MISMATCH: reject, do not decrypt"], 26, head=ENV)
        n = chip("check the seal, then open the letter", YELLOW, 26)
        fit(stack(cap, g, tm, n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(cap), FadeIn(a)])
        self.L(2)
        self.L(3, FadeIn(b))
        self.L(4, Create(hl(VGroup(a[1], b[1]), RED, buff=0.15)))
        self.L(5)
        self.L(6, FadeIn(tm))
        self.L(7, up(n))


class Aead(Sec):
    SID = "aead"

    def body(self):
        t = title("Both jobs in one go")
        e = box("AEAD", 3.4, 1.3, PURPLE, size=32, sub="encrypts and seals", subsize=20)
        d = box("decrypt", 3.4, 1.3, BLUE, size=30)
        ok = box("the real message", 4.0, 1.0, GREEN, size=26)
        er = box("an error", 4.0, 1.0, RED, size=26)
        r = row(e, d, stack(ok, er, buff=0.6), buff=1.3)
        n = chip("nothing in between", YELLOW, 26)
        fit(stack(r, n, buff=0.9))
        a = arrow(e, d, how="right")
        a1, a2 = arrow(d, ok, GREEN, how="right"), arrow(d, er, RED, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(e))
        self.L(3)
        self.L(4, Indicate(e, color=PURPLE))
        self.L(5, [GrowArrow(a), FadeIn(d)])
        self.L(6, [GrowArrow(a1), FadeIn(ok)], [GrowArrow(a2), FadeIn(er)])
        self.L(7, up(n))


class Kerckhoffs(Sec):
    SID = "kerckhoffs"

    def body(self):
        t = title("Should the cipher be a secret?")
        w = T("Auguste Kerckhoffs, 1883", 26, DIM)
        d = box("the design", 4.4, 1.5, GREEN, size=30, sub="public", subsize=24)
        k = box("the key", 4.4, 1.5, RED, size=30, sub="the only secret", subsize=24)
        n1 = T("not so easy to replace", 24, FG)
        n2 = T("replaced in a minute", 24, FG)
        r = row(stack(d, n1, buff=0.35), stack(k, n2, buff=0.35), buff=1.4)
        fit(stack(w, r, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(w))
        self.L(3, FadeIn(d))
        self.L(4, FadeIn(k))
        self.L(5)
        self.L(6, Indicate(d, color=GREEN))
        self.L(7, up(n2), up(n1))


class Homebrew(Sec):
    SID = "homebrew"

    def body(self):
        t = title("A home-made cipher")
        c = code(["return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))"], 22,
                 head="demo/homebrew.py (hand-written, do not use; excerpt)", language="python")
        ks = VGroup(*[cells("K3yS3cr3", w=0.55, h=0.6, color=x) for x in (YELLOW, DIM)]).arrange(RIGHT, buff=0.15)
        tm = term(["$ python3 homebrew.py crack order.txt order.hb memo.hb",
                   "key length 8, key = b'K3yS3cr3'",
                   "second message: The payroll run moves to Friday. Keep this quiet."], 22, head=ENV)
        fit(stack(c, ks, tm, buff=0.55))
        hide(tm)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(ks[0]), FadeIn(ks[1]))
        self.L(2)
        self.L(3, FadeIn(tm), show(tm, 0))
        self.L(4, show(tm, 1), Create(h := hl(tm.lines[1])))
        self.L(5, [FadeOut(h), show(tm, 2)])
        self.L(6, Create(hl(tm.lines[2], RED)))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Worth remembering")
        g = VGroup(*[box(s, 9.6, 0.8, c, size=26) for s, c in (
            ("encryption hides, it doesn't stop changes", BLUE),
            ("a hash won't stop them, a keyed tag will", GREEN),
            ("check the tag first, then decrypt", YELLOW),
            ("the key is secret, the design isn't", RED))]).arrange(DOWN, buff=0.25)
        nx = chip("next: hash functions, and what's inside SHA-256", PURPLE, 24)
        fit(stack(g, nx, buff=0.5))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(nx))
        self.L(7)
