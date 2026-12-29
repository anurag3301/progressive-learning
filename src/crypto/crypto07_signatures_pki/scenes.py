"""crypto07 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, OpenSSL 3.0.13); long commands are cut with ... and the head says so.
The wax seal, the ID card and Mallory's message are drawings, labelled on screen."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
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

def ladder(w=4.2, h=0.95, buff=0.75):
    """root / intermediate / server, top to bottom."""
    return stack(box("Tiny Root CA", w, h, GREEN, size=24, sub="the root", subsize=17),
                 box("Tiny Intermediate CA", w, h, YELLOW, size=24, sub="the intermediate", subsize=17),
                 box("server.test", w, h, BLUE, size=24, sub="our server", subsize=17), buff=buff)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  07", 20, BLUE, weight="BOLD")
        big = T("Who are you, really?", 56, weight="BOLD")
        sub = T("signatures and certificates", 28, DIM)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, q = box("you", 3.0, 1.1, BLUE, size=26), box("?", 3.0, 1.1, RED, size=40)
        r = row(a, q, buff=3.4)
        tp = row(chip("build it", GREEN, 24), chip("cheat it", RED, 24), buff=0.6)
        fit(stack(kick, big, sub, bar, r, tp, buff=0.4), top=3.3)
        l = Line(a.get_right(), q.get_left(), color=GREEN, stroke_width=5)
        s = T("shared secret", 20, GREEN).next_to(l, UP, buff=0.12)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(q), Create(l), FadeIn(s)])
        self.L(1)
        self.L(2, Indicate(q, color=RED))
        self.L(3)
        self.L(4, GrowFromEdge(bar, LEFT))
        self.L(5, FadeIn(sub))
        self.L(6, up(tp[0]))
        self.L(7, up(tp[1]))


class Seal(Sec):
    SID = "seal"

    def body(self):
        t = title("A letter with a seal")
        paper = Rectangle(width=4.6, height=2.7, color=FG, stroke_width=3)
        lines = stack(*[Line(LEFT * 1.8, RIGHT * 1.8, color=DIM, stroke_width=4) for _ in range(3)], buff=0.35)
        lines.move_to(paper).shift(UP * 0.4)
        wax = Circle(radius=0.48, color=RED, fill_color=RED, fill_opacity=0.55, stroke_width=4)
        wax.move_to(paper.get_corner(DOWN + RIGHT) + LEFT * 0.8 + UP * 0.65)
        letter = VGroup(paper, lines, wax)
        k = box("the king", 3.0, 1.0, RED, size=24, sub="can make the seal", subsize=18)
        e = box("everyone", 3.0, 1.0, GREEN, size=24, sub="can check it", subsize=18)
        r = row(k, letter, e, buff=1.0)
        n = chip("digital signature", YELLOW, 28)
        d = T("it depends on every letter of the message", 23, FG)
        note = only_picture("just a picture")
        fit(stack(r, note, n, d, buff=0.32))
        self.add(t)
        self.L(0, FadeIn(letter), FadeIn(note))
        self.L(1, FadeIn(k))
        self.L(2, FadeIn(e))
        self.L(3)
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7, up(d), Indicate(lines, color=YELLOW))


class Keys(Sec):
    SID = "keys"

    def body(self):
        t = title("Two keys instead of one ring")
        a = box("private key", 4.0, 1.2, RED, size=27, sub="makes signatures", subsize=20)
        b = box("public key", 4.0, 1.2, GREEN, size=27, sub="checks signatures", subsize=20)
        r = row(a, b, buff=1.2)
        m = box("MAC: one shared key", 6.0, 1.1, YELLOW, size=24, sub="whoever can check, can also make", subsize=19)
        n = chip("one can sign, millions can check", GREEN, 27)
        fit(stack(r, m, n, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b))
        self.L(3, FadeIn(m))
        self.L(4)
        self.L(5, Indicate(m, color=YELLOW))
        self.L(6)
        self.L(7, tint(m, DIM))
        self.L(8, up(n))


SIGN = ["$ echo 'pay bob 10 euros' > msg.txt",
        "$ openssl pkeyutl -sign -inkey alice.key ... -out msg.sig"]
WC = "wc -c < msg.sig"
VER = "$ openssl pkeyutl -verify -pubin -inkey alice.pub ... -sigfile msg.sig"


class Sign(Sec):
    SID = "sign"

    def body(self):
        t = title("Alice signs a message")
        w = run(WC)
        l = SIGN + ["$ wc -c < msg.sig; od -An -tx1 msg.sig | head -2"] + w + [VER] + run("openssl pkeyutl -verify", 0)
        p = term(l, 22, head=SHORT)
        n = chip("private key signs, public key checks", GREEN, 27)
        fit(stack(p, n, buff=0.6))
        hide(p)
        p.lines[0].set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0))
        self.L(2, show(p, 1))
        self.L(3, show(p, 2, 4), Create(h := hl(p.lines[3], YELLOW)))
        self.L(4, FadeOut(h), show(p, 4, 6))
        self.L(5)
        self.L(6, show(p, 6))
        self.L(7, show(p, 7), Create(hl(p.lines[7], GREEN)))
        self.L(8)
        self.L(9, up(n))


class Change(Sec):
    SID = "change"

    def body(self):
        t = title("What if we change the message?")
        l = ["$ echo 'pay bob 99 euros' > msg.txt", VER] + run("openssl pkeyutl -verify", 1)
        p = term(l, 22, head=SHORT)
        m = box("pay bob 99 euros", 4.6, 1.0, RED, size=25)
        s = box("signature", 4.6, 1.0, YELLOW, size=25, sub="made for 10 euros", subsize=18)
        r = row(m, s, buff=1.6)
        n = chip("nobody can change it unnoticed", GREEN, 26)
        fit(stack(p, r, n, buff=0.5))
        x = T("does not fit", 18, RED).move_to([(m.get_right()[0] + s.get_left()[0]) / 2, m.get_y(), 0])
        hide(p)
        p.lines[0].set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0), FadeIn(m))
        self.L(2, FadeIn(s))
        self.L(3, show(p, 1))
        self.L(4, show(p, 2), Create(hl(p.lines[2], RED), run_time=0.5))
        self.L(5, FadeIn(x))
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Whose(Sec):
    SID = "whose"

    def body(self):
        t = title("But whose key is it?")
        you, m = box("you", 3.0, 1.2, BLUE, size=28), box("Mallory", 3.0, 1.2, RED, size=28)
        r = row(you, m, buff=5.0)
        ok = chip("signature: valid", GREEN, 26)
        wrong = chip("person: wrong", RED, 26)
        c = row(ok, wrong, buff=0.8)
        n = T("a signature proves which key was used, not who owns it", 25, FG)
        note = only_picture("an invented example")
        fit(stack(r, c, n, note, buff=0.55))
        a = arrow(m, you, RED, how="right")
        s1 = T("\"hi, I'm Alice, here's my key\"", 20, RED).next_to(a, UP, buff=0.12)
        s2 = T("a message, signed with that key", 20, FG).next_to(a, DOWN, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(you))
        self.L(2)
        self.L(3, Indicate(you, color=YELLOW))
        self.L(4, [FadeIn(m), FadeIn(note)], [GrowArrow(a), FadeIn(s1)])
        self.L(5, FadeIn(s2))
        self.L(6, up(ok))
        self.L(7, up(wrong))
        self.L(8, up(n))


class IdCard(Sec):
    SID = "id_card"

    def body(self):
        t = title("An ID card for a key")

        def card(head, l1, l2, foot, c):
            r = Rectangle(width=5.2, height=2.9, color=c, stroke_width=3)
            g = stack(T(head, 24, c, weight="BOLD"), T(l1, 25), T(l2, 25), T(foot, 20, DIM), buff=0.28).move_to(r)
            return VGroup(r, g)

        a = card("ID CARD", "name", "face", "issued by: the city", BLUE)
        b = card("CERTIFICATE", "name", "public key", "signed by: someone we trust", GREEN)
        r = row(a, b, buff=1.0)
        note = only_picture("just a picture")
        n = chip("certificate = a signed note: this name has this key", GREEN, 25)
        fit(stack(r, note, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a), FadeIn(note))
        self.L(3, Create(h := hl(VGroup(a[1][1], a[1][2]), YELLOW)))
        self.L(4, Transform(h, hl(a[1][3], YELLOW)))
        self.L(5, FadeOut(h), FadeIn(b[0]))
        self.L(6, FadeIn(b[1][1]), FadeIn(b[1][2]))
        self.L(7, FadeIn(b[1][3]))
        self.L(8, FadeIn(b[1][0]), up(n))


TXT = run("openssl x509 -in leaf.crt -noout -text")


class Certificate(Sec):
    SID = "certificate"

    def body(self):
        t = title("The certificate of server.test")
        keep = ["Issuer:", "Not Before", "Not After", "Subject: CN", "Public Key Algorithm", "Signature Value"]
        l = [next(y for y in TXT if k in y).strip() for k in keep]
        p = term(l, 26, head="openssl x509 -in leaf.crt -noout -text  # shortened to a few lines")
        n = T("the signature covers everything above it", 24, YELLOW)
        fit(stack(p, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(h := hl(p.lines[3], BLUE)))
        self.L(2, FadeOut(h))
        self.L(3, Create(h := hl(p.lines[3], BLUE)))
        self.L(4, Transform(h, hl(p.lines[4], GREEN)))
        self.L(5, Transform(h, hl(p.lines[0], YELLOW)))
        self.L(6, Transform(h, hl(VGroup(p.lines[1], p.lines[2]), PURPLE)))
        self.L(7, Transform(h, hl(p.lines[5], YELLOW)))
        self.L(8, up(n))


class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("Climbing up to a root")
        g = ladder()
        side = stack(box("already on your computer", 5.0, 1.0, GREEN, size=23, sub="the list of trusted roots", subsize=18),
                     chip("146 roots on our small server", GREEN, 22), buff=0.35)
        fit(g)
        g.set_x(-3.3)
        side.move_to([3.3, g[0].get_y() - 0.35, 0])
        a1, a2 = arrow(g[1], g[0], YELLOW, how="up"), arrow(g[2], g[1], BLUE, how="up")
        s1 = T("signed by", 18, DIM).next_to(a1, RIGHT, buff=0.15)
        s2 = T("signed by", 18, DIM).next_to(a2, RIGHT, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(g[2]))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(g[1]), [GrowArrow(a2), FadeIn(s2)])
        self.L(5, Indicate(g[1], color=YELLOW))
        self.L(6, FadeIn(g[0]), [GrowArrow(a1), FadeIn(s1)])
        self.L(7)
        self.L(8, Indicate(g[0], color=GREEN))
        self.L(9, FadeIn(side[0]))
        self.L(10, up(side[1]))
        self.L(11)


V_CH = "openssl verify -CAfile root.crt -untrusted inter.crt -show_chain leaf.crt"
V_NO = "openssl verify -CAfile root.crt leaf.crt"


class Check(Sec):
    SID = "check"

    def body(self):
        t = title("Checking our server")
        c = code(["openssl verify", "    -CAfile root.crt         # the root we trust",
                  "    -untrusted inter.crt     # the helper", "    -show_chain leaf.crt     # our server"],
                 23, head="the command, wrapped, with comments added", language="bash")
        o = run(V_CH)
        p = term(o, 23, head=ENV)
        n = chip("trust one root, the rest follows", GREEN, 26)
        fit(stack(c, p, n, buff=0.35))
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1], GREEN)))
        self.L(2, Transform(h, hl(c.lines[2], YELLOW)))
        self.L(3, FadeOut(h, run_time=0.4), FadeIn(p, run_time=0.4), show(p, 0))
        self.L(4)
        self.L(5, show(p, 1, 5))
        self.L(6, Create(h := hl(VGroup(*p.lines[2:5]), YELLOW)))
        self.L(7)
        self.L(8, Transform(h, hl(p.lines[2], BLUE)))
        self.L(9, Transform(h, hl(p.lines[4], GREEN)), up(n))
        self.L(10)


class Missing(Sec):
    SID = "missing"

    def body(self):
        t = title("A missing step")
        g = ladder(3.8, 0.7, 0.35)
        o = ["$ " + V_NO] + run(V_NO)
        p = term(o, 22, head=ENV)
        fit(stack(g, p, buff=0.45))
        self.add(t)
        gap = T("?", 40, RED, weight="BOLD").move_to(g[1])
        self.L(0, FadeIn(g))
        self.L(1, FadeOut(g[1]))
        self.L(2, FadeIn(p), Create(h := hl(p.lines[2], RED)))
        self.L(3, Indicate(g[2], color=BLUE))
        self.L(4, FadeIn(gap))
        self.L(5)
        self.L(6)
        self.L(7, Indicate(gap, color=RED))


class Name(Sec):
    SID = "name"

    def body(self):
        t = title("Is it the right name?")
        pre = "$ openssl verify ... -verify_hostname "
        h1 = run("openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname server.test")
        h2 = run("openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname bank.example")
        p = term([pre + "server.test leaf.crt"] + h1 + [pre + "bank.example leaf.crt"] + h2, 23, head=SHORT)
        q = row(chip("is it real?", GREEN, 27), chip("is it the right one?", YELLOW, 27), buff=0.8)
        fit(stack(p, q, buff=0.7))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 0, 2), Create(h := hl(p.lines[1], GREEN)))
        self.L(3, FadeOut(h), show(p, 2))
        self.L(4, show(p, 3, 6), Create(hl(p.lines[4], RED), run_time=0.6))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(q[0]))
        self.L(10, up(q[1]))


class AttackEdit(Sec):
    SID = "attack_edit"

    def body(self):
        t = title("Attack 1: edit the name")
        a, b = box("server.test", 4.0, 1.0, GREEN, size=27), box("server.tesu", 4.0, 1.0, RED, size=27)
        r = row(a, b, buff=2.0)
        o = run("openssl verify -CAfile root.crt -untrusted inter.crt evil.crt")
        p = term(["$ python3 tamper.py leaf.crt evil.crt"] + run("python3 tamper.py")
                 + ["$ openssl verify -CAfile root.crt -untrusted inter.crt evil.crt"] + o[:3], 21, head=SHORT)
        n = chip("you can't edit it, only ask for a new one", GREEN, 25)
        fit(stack(r, p, n, buff=0.45))
        ar = arrow(a, b, how="right")
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, [GrowArrow(ar), FadeIn(b)], FadeIn(p), show(p, 0, 2))
        self.L(3, show(p, 2))
        self.L(4, show(p, 3, 6), Create(hl(p.lines[4], RED), run_time=0.6))
        self.L(5)
        self.L(6)
        self.L(7, up(n))


class AttackRoot(Sec):
    SID = "attack_root"

    def body(self):
        t = title("Attack 2: a root of our own")
        a = box("Tiny Root CA", 4.4, 1.1, GREEN, size=26, sub="the real one", subsize=19)
        b = box("Tiny Root CA", 4.4, 1.1, RED, size=26, sub="made by Mallory", subsize=19)
        r = row(a, b, buff=1.4)
        l = row(T("on our list", 21, GREEN), T("same name, different key", 21, RED), buff=1.4)
        cm = "openssl verify -CAfile root.crt fake_leaf.crt"
        p = term(["$ " + cm] + run(cm), 22, head=ENV)
        n = chip("we trust the key, not the name", GREEN, 26)
        fit(stack(r, l, p, n, buff=0.35))
        for x, y in zip(l, r):
            x.set_x(y.get_x())
        hide(p)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(b))
        self.L(2, FadeIn(p))
        self.L(3)
        self.L(4)
        self.L(5, show(p, 1, 4), Create(hl(p.lines[2], RED)))
        self.L(6, Indicate(b, color=RED))
        self.L(7, FadeIn(l[1]), up(n))
        self.L(8, FadeIn(l[0]))
        self.L(9)


class AttackServer(Sec):
    SID = "attack_server"

    def body(self):
        t = title("Attack 3: sign with our own key")
        a = box("server.test", 4.0, 1.0, BLUE, size=26, sub="our real certificate", subsize=18)
        b = box("bank.example", 4.0, 1.0, RED, size=26, sub="signed with our key", subsize=18)
        r = row(a, b, buff=2.0)
        k = at(TXT, "Basic Constraints")
        c = term([x.strip() for x in TXT[k:k + 2]], 23, head="inside our certificate (leaf.crt)")
        o = run("cat inter.crt leaf.crt > untrusted.pem")
        p = term(["$ openssl verify ... bank.crt"] + [o[at(o, "error 79")], o[-1]], 22, head=SHORT)
        n = chip("your ID card can't issue other ID cards", GREEN, 25)
        fit(stack(r, p, c, n, buff=0.35))
        ar = arrow(a, b, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, [GrowArrow(ar), FadeIn(b)])
        self.L(4, FadeIn(p))
        self.L(5, show(p, 1, 3))
        self.L(6, FadeIn(c), Create(hl(c.lines[1], YELLOW)))
        self.L(7)
        self.L(8, up(n))
        self.L(9)
        self.L(10, Indicate(b, color=RED))


class Real(Sec):
    SID = "real"

    def body(self):
        t = title("If you run a server")
        g = stack(*[box(s, 9.6, 0.95, c, size=25) for s, c in (
            ("keep the private key private", RED),
            ("renew certificates automatically", BLUE),
            ("never switch the check off", YELLOW))], buff=0.4)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, Indicate(g[0], color=RED))
        self.L(4, up(g[1]))
        self.L(5)
        self.L(6, up(g[2]))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("one can sign, everyone can check", GREEN),
            ("a signature doesn't say whose key it is", RED),
            ("certificate: a signed note with a name and a key", YELLOW),
            ("follow the notes up to a root you already trust", BLUE))], buff=0.25)
        n = T("Next: crypto 08, the TLS 1.3 handshake", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)
