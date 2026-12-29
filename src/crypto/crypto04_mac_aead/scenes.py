"""crypto04 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
Python 3.12, cryptography 41.0.7 on OpenSSL 3.0.13); code panels are excerpts of the demo files.
The letter, seal and parcel pictures are illustrations."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, Python 3.12, OpenSSL 3.0.13)"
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


def envelope(w=3.4, color=BLUE):
    """A closed envelope: body plus the two flap lines."""
    h = w * 0.6
    r = Rectangle(width=w, height=h, color=color, fill_color=PANEL, fill_opacity=1, stroke_width=3)
    m = r.get_center() + DOWN * h * 0.08
    return VGroup(r, Line(r.get_corner(UP + LEFT), m, color=color, stroke_width=3),
                  Line(r.get_corner(UP + RIGHT), m, color=color, stroke_width=3))


def wax(r=0.38, s="seal", size=17):
    c = Circle(radius=r, color=RED, fill_color=RED, fill_opacity=0.9, stroke_width=3)
    return VGroup(c, T(s, size, "#14161b", weight="BOLD").move_to(c))


def sketch():
    """Marks a picture that is not demo data."""
    return T("(illustration)", 16, DIM).move_to([5.9, 2.75, 0])


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  04", 20, BLUE, weight="BOLD")
        big = T("A seal for your messages", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = box("pay 100 EUR to alice", 5.0, 0.95, GREEN, size=26)
        b = box("pay 900 EUR to alice", 5.0, 0.95, RED, size=26)
        r = row(a, b, buff=1.6)
        n = T("no error, no warning", 24, RED)
        g = T("today: it won't open once somebody touched it", 26, GREEN)
        fit(stack(kick, big, bar, r, n, g, buff=0.42), top=3.3)
        ar = arrow(a, b, RED, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, GrowArrow(ar), FadeIn(b))
        self.L(4, Indicate(b, color=RED))
        self.L(5, FadeIn(n))
        self.L(6, GrowFromEdge(bar, LEFT))
        self.L(7, up(g))


class Seal(Sec):
    SID = "seal"

    def body(self):
        t = title("An old letter")
        e = envelope(5.0).move_to([0, 0.75, 0])
        w = wax(0.55, size=22).move_to(e[1].get_end())
        l = chip("envelope: hides what's inside", BLUE, 24).move_to([-3.3, -1.75, 0])
        r = chip("seal: shows if someone was there", RED, 24).move_to([3.3, -1.75, 0])
        self.add(t, sketch())
        self.L(0, FadeIn(e), FadeIn(w))
        self.L(1, up(l))
        self.L(2, up(r))
        self.L(3)
        self.L(4)
        self.L(5, [FadeOut(w), r.animate.set_opacity(0.25)], Indicate(l, color=BLUE))
        self.L(6)
        self.L(7, [FadeIn(w), r.animate.set_opacity(1)])


class Mac(Sec):
    SID = "mac"

    def body(self):
        t = title("A tag: the seal for data")
        m = box("message", 2.8, 0.9, BLUE, size=24)
        k = box("secret key", 2.8, 0.9, YELLOW, size=24)
        f = box("MAC", 2.2, 1.3, PURPLE, size=30)
        g = box("tag", 1.8, 0.9, RED, size=26)
        left = stack(m, k, buff=0.5)
        top = row(left, f, g, buff=1.5)
        bank = box("bank: same key, makes the tag again", 7.6, 0.9, BLUE, size=24)
        same, diff = chip("equal: fine", GREEN, 24), chip("different: no", RED, 24)
        fit(stack(top, bank, row(same, diff, buff=1.0), buff=0.55))
        a = [arrow(m, f, how="right"), arrow(k, f, how="right"), arrow(f, g, how="right")]
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1, FadeIn(m), FadeIn(k))
        self.L(2, [FadeIn(f), GrowArrow(a[0]), GrowArrow(a[1])], GrowArrow(a[2]))
        self.L(3, Indicate(VGroup(m, g), color=FG))
        self.L(4, up(bank))
        self.L(5, up(same))
        self.L(6, up(diff))
        self.L(7)
        self.L(8, Indicate(f, color=PURPLE))


class WhyKey(Sec):
    SID = "why_key"

    def body(self):
        t = title("Why do we need a key?")
        a = box("pay 100 EUR to alice", 5.4, 0.95, BLUE, size=26)
        h = box("its hash", 2.6, 0.95, BLUE, size=26)
        b = box("pay 900 EUR to alice", 5.4, 0.95, RED, size=26)
        h2 = box("a new hash", 2.6, 0.95, RED, size=26)
        r1, r2 = row(a, h, buff=0.4), row(b, h2, buff=0.4)
        ok = T("bank: they fit together, all good", 25, YELLOW)
        n = chip("anyone can make a hash; only you have the key", GREEN, 25)
        fit(stack(r1, r2, ok, n, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(h))
        self.L(2, FadeIn(a))
        self.L(3, FadeIn(b))
        self.L(4, FadeIn(h2))
        self.L(5, FadeIn(ok))
        self.L(6, Indicate(h2, color=RED))
        self.L(7)
        self.L(8, up(n))


V_OUT = ["$ python3 hmac_check.py      # last two lines",
         "order    pay 100 EUR to alice   tag e96ea09354c88f631681162d...",
         "forged   pay 900 EUR to alice   verify: REJECTED"]


class Verify(Sec):
    SID = "verify"

    def body(self):
        t = title("HMAC: a MAC made from a hash")
        k, m = chip("key", YELLOW, 26), chip("message", BLUE, 26)
        h, g = box("HMAC", 2.6, 1.1, PURPLE, size=30), chip("tag", RED, 26)
        top = row(row(k, m, buff=0.3), h, g, buff=1.1)
        p = term(V_OUT, 22, SHORT)
        n = T("no key, no new tag", 28, GREEN)
        fit(stack(top, p, n, buff=0.6))
        a1, a2 = arrow(m, h, how="right"), arrow(h, g, how="right")
        hide(p)
        self.add(t)
        self.L(0, FadeIn(h))
        self.L(1, [FadeIn(k), FadeIn(m), GrowArrow(a1)], [GrowArrow(a2), FadeIn(g)])
        self.L(2)
        self.L(3, FadeIn(p))
        self.L(4, Indicate(k, color=YELLOW))
        self.L(5, show(p, 1))
        self.L(6)
        self.L(7)
        self.L(8, show(p, 2), Create(hl(p.lines[2], RED)))
        self.L(9, FadeIn(n))


class Compare(Sec):
    SID = "compare"

    def body(self):
        t = title("Comparing two tags")
        gs = cells(["e9", "6e", "a0", "93", "11", "22"], w=1.0, h=0.8, size=26)
        rl = cells(["e9", "6e", "a0", "93", "54", "c8"], w=1.0, h=0.8, color=GREEN, size=26)
        lg, lr = T("a guess (made up)", 20, DIM), T("start of the real tag", 20, DIM)
        g = stack(gs, rl, buff=0.35)
        st = T("a normal compare may stop here", 23, RED)
        ok = chip("hmac.compare_digest: always the same time", GREEN, 25)
        fit(stack(g, st, ok, buff=0.65))
        lg.next_to(gs, LEFT, buff=0.3)
        lr.next_to(rl, LEFT, buff=0.3)
        cols = [VGroup(gs[i], rl[i]) for i in range(6)]
        b = hl(cols[0], YELLOW)
        self.add(t)
        self.L(0, [FadeIn(gs), FadeIn(rl), FadeIn(lg), FadeIn(lr)])
        self.L(1, Create(b), Transform(b, hl(cols[1], YELLOW)), Transform(b, hl(cols[2], YELLOW)))
        self.L(2, Transform(b, hl(cols[4], RED)), FadeIn(st))
        self.L(3, Indicate(VGroup(*cols[:4]), color=YELLOW, scale_factor=1.05))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(ok))
        self.L(8)


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("Which one comes first?")
        ea, eb = envelope(3.8), envelope(3.8, GREEN)
        VGroup(ea, eb).arrange(RIGHT, buff=2.8).move_to([0, 0.95, 0])
        inner = Rectangle(width=2.2, height=1.1, color=FG, fill_color=PANEL, fill_opacity=1, stroke_width=2).move_to(ea[0])
        wa, wb = wax(0.33, size=15).move_to(inner), wax(0.45, size=18).move_to(eb[1].get_end())
        la = T("seal inside", 25, BLUE).next_to(ea, DOWN, buff=0.25)
        lb = T("seal outside", 25, GREEN).next_to(eb, DOWN, buff=0.25)
        n = chip("must open it before it can check", RED, 24)
        n.move_to([ea.get_x(), -1.7, 0])
        self.add(t, sketch())
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, [FadeIn(ea), FadeIn(la)], [FadeIn(inner), FadeIn(wa)])
        self.L(4, [FadeIn(eb), FadeIn(lb)], FadeIn(wb))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)
        self.L(10)
        self.L(11, ea[0].animate.set_stroke(RED))


class Outside(Sec):
    SID = "outside"

    def body(self):
        t = title("Seal on the outside")
        a, b = box("check the tag", 3.8, 1.1, RED, size=27), box("decrypt", 3.8, 1.1, BLUE, size=27)
        s1, s2 = box("encrypt", 3.8, 1.1, BLUE, size=27), box("make the tag", 3.8, 1.1, RED, size=27)
        bin_ = chip("broken: into the bin", DIM, 22)
        ls, lr = T("sender", 24, DIM), T("bank", 24, DIM)
        r1, r2 = row(s1, s2, buff=1.6), row(a, b, buff=1.6)
        g = stack(r2, bin_, r1, buff=0.45)
        rule = T("check first, then decrypt", 34, GREEN, weight="BOLD")
        fit(stack(g, rule, buff=0.45), w=10.5)
        lr.next_to(r2, LEFT, buff=0.4)
        ls.next_to(r1, LEFT, buff=0.4)
        bin_.set_x(a.get_x())
        a1, a2 = arrow(a, b, how="right"), arrow(s1, s2, how="right")
        self.add(t)
        self.L(0, FadeIn(lr))
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(bin_))
        self.L(3)
        self.L(4)
        self.L(5, [FadeIn(ls), FadeIn(s1)], [GrowArrow(a2), FadeIn(s2)])
        self.L(6, Indicate(lr, color=FG))
        self.L(7, [GrowArrow(a1), FadeIn(b)])
        self.L(8, up(rule))


OPEN = ["def open_(blob: bytes) -> bytes:",
        "    ct, tag = blob[:-32], blob[-32:]",
        "    want = hmac.new(MACKEY, CTR0 + ct, hashlib.sha256).digest()",
        "    if not hmac.compare_digest(tag, want):",
        "        raise ValueError(\"bad tag: message rejected, nothing decrypted\")",
        "    dec = Cipher(algorithms.AES(KEY16), modes.CTR(CTR0)).decryptor()",
        "    return dec.update(ct) + dec.finalize()"]


class ByHand(Sec):
    SID = "by_hand"

    def body(self):
        t = title("The bank's side, by hand")
        c = code(OPEN, 22, head="demo/etm.py (excerpt)", language="python")
        s = row(chip("split", BLUE, 24), chip("compute the tag", PURPLE, 24), chip("compare", YELLOW, 24),
                chip("decrypt", GREEN, 24), buff=0.6)
        fit(stack(c, s, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(b := hl(c.lines[0], BLUE)))
        self.L(2, Transform(b, hl(c.lines[1], BLUE)), up(s[0]))
        self.L(3, Transform(b, hl(c.lines[2], PURPLE)), up(s[1]))
        self.L(4, Transform(b, hl(c.lines[3])), up(s[2]))
        self.L(5, Transform(b, hl(c.lines[4], RED)))
        self.L(6, VGroup(*c.lines[5:7]).animate.set_opacity(0.3))
        self.L(7, VGroup(*c.lines[5:7]).animate.set_opacity(1), [Transform(b, hl(c.lines[6], GREEN)), up(s[3])])
        self.L(8, FadeOut(b))


H_OUT = ["$ python3 etm.py",
         "sealed    21 bytes -> 53 bytes (ciphertext + 32-byte tag)",
         "opened    pay 100 EUR to alice",
         "forged    bad tag: message rejected, nothing decrypted"]


class ByHandRun(Sec):
    SID = "by_hand_run"

    def body(self):
        t = title("The same attack again")
        p = term(H_OUT, 24, ENV)
        a, b = chip("last time: 900 EUR, no error", RED, 24), chip("today: rejected", GREEN, 24)
        fit(stack(p, row(a, b, buff=0.9), buff=0.9))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3)
        self.L(4, show(p, 3), Create(hl(p.lines[3], RED)))
        self.L(5)
        self.L(6, up(a))
        self.L(7, up(b))


class Box(Sec):
    SID = "box"

    def body(self):
        t = title("One box that does it all")
        old = row(chip("two keys", YELLOW, 23), chip("right order", YELLOW, 23), chip("careful compare", YELLOW, 23), buff=0.5)
        k, m = box("key", 3.0, 0.75, YELLOW, size=23), box("message", 3.0, 0.75, BLUE, size=23)
        nn = box("nonce: use once", 3.0, 0.75, PURPLE, size=21)
        ins = stack(k, m, nn, buff=0.25)
        bx = box("the box", 2.8, 2.0, GREEN, size=30)
        out = box("sealed message", 3.4, 0.95, BLUE, size=24, sub="tag attached", subsize=17)
        mid = row(ins, bx, out, buff=1.3)
        res = row(T("open it:", 24, DIM), chip("your message", GREEN, 24), T("or", 24, DIM), chip("an error", RED, 24), buff=0.35)
        fit(stack(old, mid, res, buff=0.45))
        a = [arrow(x, bx, how="right") for x in ins]
        ao = arrow(bx, out, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, LaggedStart(*[up(x) for x in old], lag_ratio=0.5, run_time=2.4))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(bx))
        self.L(6, [FadeIn(k), GrowArrow(a[0])], [FadeIn(m), GrowArrow(a[1])], [FadeIn(nn), GrowArrow(a[2])])
        self.L(7, Indicate(nn, color=PURPLE))
        self.L(8, GrowArrow(ao), FadeIn(out))
        self.L(9, FadeIn(res))
        self.L(10)


class Label(Sec):
    SID = "label"

    def body(self):
        t = title("A label everyone can read")
        r = Rectangle(width=7.4, height=3.0, color=YELLOW, fill_color=PANEL, fill_opacity=1, stroke_width=3)
        lab = box("to: bank, ref 7", 4.4, 0.85, FG, size=26)
        msg = box("the order, encrypted", 4.4, 0.85, BLUE, size=24)
        inner = stack(lab, msg, buff=0.4).move_to(r).shift(LEFT * 0.9)
        w = wax(0.5, size=20).move_to([r.get_right()[0] - 1.0, r.get_y(), 0])
        pic = VGroup(r, inner, w)
        n = chip("AEAD: authenticated encryption with associated data", PURPLE, 24)
        fit(stack(pic, n, buff=0.6))
        l1 = T("readable", 20, DIM).next_to(r, LEFT, buff=0.3).set_y(lab.get_y())
        l2 = T("hidden", 20, DIM).next_to(r, LEFT, buff=0.3).set_y(msg.get_y())
        self.add(t, sketch())
        self.L(0)
        self.L(1, FadeIn(r))
        self.L(2, FadeIn(lab), FadeIn(l1))
        self.L(3)
        self.L(4, FadeIn(msg), FadeIn(l2))
        self.L(5, FadeIn(w), Create(b := hl(inner, RED)))
        self.L(6)
        self.L(7, FadeOut(b), Indicate(lab, color=FG))
        self.L(8, up(n))
        self.L(9)


T_OUT = ["$ python3 aead.py      # the AES-256-GCM part",
         "== AES-256-GCM  order: 21 bytes, sealed: 37 bytes",
         "genuine                pay 100 EUR to alice",
         "ciphertext 1 -> 9      InvalidTag: rejected",
         "header ref 7 -> 8      InvalidTag: rejected",
         "tag bit flipped        InvalidTag: rejected",
         "other nonce            InvalidTag: rejected"]


class Tamper(Sec):
    SID = "tamper"

    def body(self):
        t = title("Let's try to break it")
        p = term(T_OUT, 26, SHORT)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2), Create(b := hl(p.lines[2], GREEN)))
        self.L(3, show(p, 3), Transform(b, hl(p.lines[3], RED)))
        self.L(4, show(p, 4))
        self.L(5, Transform(b, hl(p.lines[4], RED)))
        self.L(6, show(p, 5), Transform(b, hl(p.lines[5], RED)))
        self.L(7, show(p, 6), Transform(b, hl(p.lines[6], RED)))
        self.L(8, Transform(b, hl(p.lines[2], GREEN)))
        self.L(9)


class Names(Sec):
    SID = "names"

    def body(self):
        t = title("Two boxes you'll meet everywhere")
        a = row(box("AES", 3.6, 1.0, BLUE, size=28), box("GCM", 3.6, 1.0, RED, size=28), buff=0.15)
        b = row(box("ChaCha20", 3.6, 1.0, BLUE, size=28), box("Poly1305", 3.6, 1.0, RED, size=28), buff=0.15)
        l = row(T("the envelope", 23, BLUE), T("the seal", 23, RED), buff=2.0)
        n = T("encrypt first, then make the tag", 26, GREEN)
        s = chip("AES-128-GCM: over 3 GB per second on our small VPS", YELLOW, 23)
        fit(stack(a, b, l, n, s, buff=0.4))
        l[0].set_x(a[0].get_x())
        l[1].set_x(a[1].get_x())
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), FadeIn(b))
        self.L(2)
        self.L(3, FadeIn(l[0]), FadeIn(l[1]))
        self.L(4)
        self.L(5, up(n))
        self.L(6, up(s))
        self.L(7)
        self.L(8)


RU = ["c1 = AESGCM(KEY16).encrypt(NONCE12, ORDER, b\"\")",
      "c2 = AESGCM(KEY16).encrypt(NONCE12, SECRET, b\"\")",
      "x = bytes(a ^ b ^ c for a, b, c in zip(c1, c2, ORDER))"]
RU_OUT = ["$ python3 gcm_parts.py      # last line",
          "c1 ^ c2 ^ order = meet at gate 9, bring"]


class Reuse(Sec):
    SID = "reuse"

    def body(self):
        t = title("Never use a nonce twice")
        c = code(RU, 22, head="demo/gcm_parts.py (excerpt)", language="python")
        p = term(RU_OUT, 22, SHORT)
        n = chip("new message, new nonce", GREEN, 27)
        fit(stack(c, p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(b := hl(VGroup(*c.lines[0:2]), RED)))
        self.L(3, Transform(b, hl(c.lines[0], BLUE)))
        self.L(4, Transform(b, hl(c.lines[1], PURPLE)))
        self.L(5, Transform(b, hl(c.lines[2])))
        self.L(6, FadeIn(p), show(p, 1))
        self.L(7, Transform(b, hl(p.lines[1], RED)))
        self.L(8)
        self.L(9)
        self.L(10, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("encryption is the envelope, the tag is the seal", BLUE),
            ("check the tag first, then decrypt", RED),
            ("use an AEAD from a good library", GREEN),
            ("a new nonce for every message", PURPLE))], buff=0.25)
        n = T("Next: crypto 05, randomness", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)
