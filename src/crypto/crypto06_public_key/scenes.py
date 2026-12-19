"""crypto06 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, kernel 6.8, OpenSSL 3.0.13, Python 3.12, cryptography 41.0.7). Panels showing
part of the output say so. Code excerpts are from the demo files (condensed where marked)."""
import math

from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, Create, DashedLine, Dot, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def py(lines, size=19, head="example (hand-written)"):
    return code(lines, size, head=head, language="python")


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def m(s, size=26, color=FG):
    return T(s, size, color, mono=True)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  06", 20, BLUE, weight="BOLD")
        big = T("Public-key cryptography", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        a = box("Alice", 2.0, 0.8, GREEN, size=24)
        b = box("Bob", 2.0, 0.8, GREEN, size=24)
        VGroup(a, b).arrange(RIGHT, buff=6.0)
        wire = Line(a.get_right(), b.get_left(), color=DIM, stroke_width=4)
        eve = T("anyone can read this wire", 20, RED).next_to(wire, UP, buff=0.12)
        net = VGroup(a, b, wire, eve).next_to(bar, DOWN, buff=0.4)
        q = chip("shared key?  where from?", YELLOW, 22).next_to(net, DOWN, buff=0.3)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("Diffie-Hellman", "RSA", "elliptic curves")]).arrange(RIGHT, buff=0.25)
        t2 = VGroup(*[chip(s, GREEN, 20) for s in ("X25519 from RFC 7748", "checked vs OpenSSL", "a real key exchange")]).arrange(RIGHT, buff=0.25)
        VGroup(t1, t2).arrange(DOWN, buff=0.2).next_to(q, DOWN, buff=0.3)
        env = T("small VPS  ·  OpenSSL 3.0.13  ·  Python 3.12  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.3)
        fit(VGroup(card, bar, net, q, t1, t2, env), top=3.4)
        wire.put_start_and_end_on(a.get_right(), b.get_left())
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT),
               [FadeIn(a), FadeIn(b), Create(wire), FadeIn(eve)])
        self.L(1, FadeIn(q, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.5))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Key distribution")
        a = box("Alice", 2.2, 0.9, GREEN, size=24, sub="key K")
        b = box("Bob", 2.2, 0.9, GREEN, size=24, sub="key K")
        row = VGroup(a, b).arrange(RIGHT, buff=4.0)
        msg = chip("AES / ChaCha20 (K)", BLUE, 20)
        browser = box("browser", 2.2, 0.9, YELLOW, size=22)
        servers = VGroup(*[chip(f"server {i}", DIM, 16) for i in range(1, 6)]).arrange(DOWN, buff=0.08)
        crowd = VGroup(browser, servers).arrange(RIGHT, buff=1.6)
        pairs = T("one key per pair:  n(n-1)/2  ->  1000 people = 499,500 keys", 22, RED)
        pub = box("public key", 3.4, 1.0, GREEN, size=24, sub="anyone may see it")
        prv = box("private key", 3.4, 1.0, RED, size=24, sub="never leaves its owner")
        keys = VGroup(pub, prv).arrange(RIGHT, buff=0.6)
        ow = VGroup(T("one-way function", 24, YELLOW, weight="BOLD"),
                    T("x  -> f(x):  easy          f(x) -> x:  infeasible without the secret", 20, FG))
        ow.arrange(DOWN, buff=0.12)
        left = VGroup(row, crowd).arrange(DOWN, buff=0.4)
        g = fit(VGroup(left, pairs, keys, ow).arrange(DOWN, buff=0.3))
        msg.move_to(VGroup(a, b))
        sarrs = VGroup(*[Line(browser.get_right(), s.get_left(), color=DIM, stroke_width=2) for s in servers])
        self.add(t)
        self.L(0, FadeIn(row[0]), FadeIn(row[1]))
        self.L(1, FadeIn(msg, shift=UP * 0.2), Indicate(VGroup(a[1][1], b[1][1]), color=YELLOW))
        self.L(2, FadeIn(browser), [Create(sarrs), FadeIn(servers)])
        self.L(3, FadeIn(pairs, shift=UP * 0.2))
        self.L(4, FadeIn(pub, shift=UP * 0.2), FadeIn(prv, shift=UP * 0.2))
        self.L(5, FadeIn(ow, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- dh toy
class DhToy(Sec):
    SID = "dh_toy"

    def body(self):
        t = title("Diffie-Hellman with tiny numbers")
        pub = chip("public:  p = 23,  g = 5", BLUE, 24)
        ha, hb = T("Alice", 28, GREEN, weight="BOLD"), T("Bob", 28, GREEN, weight="BOLD")
        a1 = m("secret a = 6", 24, RED)
        a2 = m("A = 5^6 mod 23 = 8", 24)
        a3 = m("19^6 mod 23 = 2", 24)
        b1 = m("secret b = 15", 24, RED)
        b2 = m("B = 5^15 mod 23 = 19", 24)
        b3 = m("8^15 mod 23 = 2", 24)
        ca = VGroup(ha, a1, a2, a3).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        cb = VGroup(hb, b1, b2, b3).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        cols = VGroup(ca, cb).arrange(RIGHT, buff=4.2, aligned_edge=UP)
        eve = box("Eve on the wire sees:  23, 5, 8, 19", 7.4, 0.8, RED, size=22)
        g = fit(VGroup(pub, cols, eve).arrange(DOWN, buff=0.45))
        mid = (ca.get_right()[0] + cb.get_left()[0]) / 2
        s8, s19 = chip("8", YELLOW, 22), chip("19", YELLOW, 22)
        VGroup(s8, s19).arrange(DOWN, buff=0.15).move_to([mid, a2.get_y(), 0])
        ar8 = Line([a2.get_right()[0] + 0.1, s8.get_y(), 0], [s8.get_left()[0] - 0.1, s8.get_y(), 0], color=DIM)
        ar19 = Line([s19.get_right()[0] + 0.1, s19.get_y(), 0], [cb.get_left()[0] - 0.1, s19.get_y(), 0], color=DIM)
        self.add(t)
        self.L(0, FadeIn(pub, shift=DOWN * 0.2), [FadeIn(ha), FadeIn(hb)])
        self.L(1, FadeIn(a1), FadeIn(a2), [Create(ar8), FadeIn(s8)])
        self.L(2, FadeIn(b1), FadeIn(b2), [Create(ar19), FadeIn(s19)])
        self.L(3, FadeIn(a3, shift=UP * 0.2))
        self.L(4, FadeIn(b3, shift=UP * 0.2))
        h1, h2 = hl(a3, GREEN), hl(b3, GREEN)
        self.L(5, [Create(h1), Create(h2)])
        self.L(6, FadeIn(eve, shift=UP * 0.2), Indicate(VGroup(s8, s19), color=RED))
        del g


# ---------------------------------------------------------------- why
POW_OUT = ["$ python3 dh_toy.py ffdhe2048.pem   # shortened",
           "powers of 5 mod 23: [5, 2, 10, 4, 20, 8, 17, 16, 11, 9, 22, 18, 21, 13, 19, 3, 15, 6, 7, 12, 14, 1]"]


class WhyDh(Sec):
    SID = "why_dh"

    def body(self):
        t = title("Why both sides get the same number")
        l1 = m("Alice:  B^a = (g^b)^a", 26)
        l2 = m("Bob:    A^b = (g^a)^b", 26)
        e1, e2 = m("= g^(a*b)", 26, GREEN), m("= g^(a*b)", 26, GREEN)
        r1, r2 = VGroup(l1, e1).arrange(RIGHT, buff=0.3), VGroup(l2, e2).arrange(RIGHT, buff=0.3)
        rows = VGroup(r1, r2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        ev = m("Eve:    A * B = g^(a+b)   useless", 26, RED)
        dl = chip("discrete log: given g^a mod p, find a", YELLOW, 24)
        vals = [pow(5, x, 23) for x in range(1, 23)]
        xs = cells(list(range(1, 23)), w=0.55, h=0.45, color=DIM, size=15)
        ys = cells(vals, w=0.55, h=0.45, color=BLUE, size=15)
        lab = VGroup(T("x", 18, DIM, mono=True), T("5^x mod 23", 18, BLUE, mono=True))
        grid = VGroup(xs, ys).arrange(DOWN, buff=0)
        lab[0].next_to(xs, LEFT, buff=0.15)
        lab[1].next_to(ys, LEFT, buff=0.15)
        tbl = VGroup(lab, grid)
        g = fit(VGroup(rows, ev, dl, tbl).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, Indicate(t, color=YELLOW, run_time=1.0))
        self.L(1, FadeIn(l1), FadeIn(l2))
        self.L(2, FadeIn(e1, shift=LEFT * 0.2), FadeIn(e2, shift=LEFT * 0.2))
        self.L(3, FadeIn(ev, shift=UP * 0.2))
        self.L(4, FadeIn(dl, shift=UP * 0.2))
        b8, b19 = hl(VGroup(xs[5], ys[5]), YELLOW), hl(VGroup(xs[14], ys[14]), YELLOW)
        self.L(5, [FadeIn(tbl)], [Create(b8), Create(b19)])
        del g


# ---------------------------------------------------------------- dlog
DLOG_SRC = ["g = 3",
            "x = rng.randrange(p // 2, p - 1)           # the secret",
            "A = pow(g, x, p)                           # what an eavesdropper sees",
            "y, cur = 0, 1",
            "while cur != A:                            # try g^0, g^1, g^2, ...",
            "    cur = cur * g % p",
            "    y += 1"]
DLOG_OUT = ["$ python3 dlog.py",
            "16-bit p =    65521: found x =     4156 after     4156 steps,      5.5 ms  (check: g^x == A: True)",
            "20-bit p =  1048573: found x =    38703 after    38703 steps,     36.8 ms  (check: g^x == A: True)",
            "24-bit p = 16777213: found x =  1302646 after  1302646 steps,    496.0 ms  (check: g^x == A: True)",
            "2048-bit p: about 2^2048 steps this way; the best known attack (the number",
            "field sieve) is far faster; NIST rates 2048 bits at about 112-bit security"]


class Dlog(Sec):
    SID = "dlog"

    def body(self):
        t = title("Brute-forcing the discrete log")
        c = py(DLOG_SRC, 18, head="demo/dlog.py (excerpt)")
        tm = term(DLOG_OUT, 16, head=ENV)
        note = chip("4 more bits -> about 16x the work", YELLOW, 22)
        g = fit(VGroup(c, tm, note).arrange(DOWN, buff=0.25))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[4:7]))
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 1, 2), swap(b, hl(tm.lines[1])))
        self.L(3, show(tm, 2, 4), swap(b, hl(VGroup(tm.lines[2], tm.lines[3]))))
        self.L(4, FadeIn(note, shift=UP * 0.2))
        self.L(5, FadeOut(b), show(tm, 4, 6))
        del g


# ---------------------------------------------------------------- dh real
DHR_OUT = ["$ openssl genpkey -genparam -algorithm DH -pkeyopt group:ffdhe2048 -out ffdhe2048.pem",
           "$ python3 dh_toy.py ffdhe2048.pem   # shortened",
           "--- real group: ffdhe2048 (RFC 7919)",
           "p has 2048 bits, g = 2",
           "p = 0xffffffffffffffffadf85458a2bb4a9a...ffffffffffffffff",
           "A = 0x8dfe0e756c431b3722169144...  (2048 bits)",
           "B = 0xe484a52a6632784cd436fc4e...  (2048 bits)",
           "shared secrets equal: True (2045 bits)"]


class DhReal(Sec):
    SID = "dh_real"

    def body(self):
        t = title("Diffie-Hellman with a real 2048-bit group")
        tm = term(DHR_OUT, 18, head=ENV)
        same = chip("same five lines of maths, only bigger numbers", GREEN, 22)
        g = fit(VGroup(tm, same).arrange(DOWN, buff=0.4))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 4))
        b = hl(tm.lines[4])
        self.L(1, show(tm, 4, 5), Create(b))
        self.L(2, show(tm, 5, 8), swap(b, hl(tm.lines[7], GREEN)), FadeIn(same))
        del g


# ---------------------------------------------------------------- rsa idea
class RsaIdea(Sec):
    SID = "rsa_idea"

    def body(self):
        t = title("RSA: multiplying is easy, factoring is hard")
        pq = box("p, q", 2.6, 1.0, RED, size=26, sub="two secret primes")
        n = box("n = p * q", 2.8, 1.0, GREEN, size=26, sub="public")
        VGroup(pq, n).arrange(RIGHT, buff=3.2)
        up = arrow(pq, n, color=GREEN).shift(UP * 0.25)
        dn = arrow(n, pq, color=RED).shift(DOWN * 0.25)
        el = T("easy", 20, GREEN).next_to(up, UP, buff=0.05)
        hd = T("hard (as far as anyone knows)", 18, RED).next_to(dn, DOWN, buff=0.05)
        top = VGroup(pq, n, up, dn, el, hd)
        steps = VGroup(m("1. pick secret primes p, q;  publish n = p*q", 22),
                       m("2. pick public e", 22),
                       m("3. d = e^-1  mod (p-1)(q-1)     needs p and q!", 22),
                       m("public key (n, e)        private key d", 22, YELLOW)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        g = fit(VGroup(top, steps).arrange(DOWN, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(pq), FadeIn(n))
        self.L(1, [GrowArrow(up), FadeIn(el)], [GrowArrow(dn), FadeIn(hd)])
        self.L(2, FadeIn(steps[0], shift=UP * 0.2))
        self.L(3, FadeIn(steps[1], shift=UP * 0.2), FadeIn(steps[2], shift=UP * 0.2))
        b = hl(steps[2], RED)
        self.L(4, Create(b), FadeIn(steps[3]))
        del g


# ---------------------------------------------------------------- rsa toy
RSA_SRC = ["p, q = 61, 53",
           "n = p * q                      # public modulus",
           "phi = (p - 1) * (q - 1)        # secret: needs the factors",
           "e = 17                         # public exponent",
           "d = pow(e, -1, phi)            # private exponent: e*d = 1 mod phi",
           "c = pow(m, e, n)               # encrypt (m = 65)",
           "s = pow(m, d, n)               # sign"]
RSA_OUT = ["$ python3 rsa_toy.py   # first lines",
           "p = 61, q = 53, n = p*q = 3233, phi = 3120",
           "public key (n, e) = (3233, 17), private d = 2753, e*d mod phi = 1",
           "encrypt m = 65: c = m^e mod n = 2790",
           "decrypt:   c^d mod n = 65",
           "sign m = 65: s = m^d mod n = 588; verify s^e mod n = 65"]


class RsaToy(Sec):
    SID = "rsa_toy"

    def body(self):
        t = title("Textbook RSA with tiny primes")
        c = py(RSA_SRC, 18, head="demo/rsa_toy.py (excerpt, condensed)")
        tm = term(RSA_OUT, 18, head=ENV)
        g = fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(tm))
        b = hl(c.lines[4])
        self.L(1, Create(b), show(tm, 2, 3))
        self.L(2, swap(b, hl(c.lines[5])), show(tm, 3, 4))
        self.L(3, swap(b, hl(tm.lines[4], GREEN)), show(tm, 4, 5))
        self.L(4, swap(b, hl(c.lines[6], PURPLE)), show(tm, 5, 6))
        self.L(5, swap(b, hl(tm.lines[5], GREEN)))


# ---------------------------------------------------------------- factor
FAC_SRC = ["p, q = prime(bits // 2, rng), prime(bits // 2, rng)",
           "n = p * q",
           "f = 3",
           "while n % f:                  # trial division",
           "    f += 2",
           "d = pow(65537, -1, (f - 1) * (n // f - 1))"]
FAC_OUT = ["$ python3 factor.py",
           "32-bit n =      2085462839: factor    32797 found in      3.1 ms -> d = 711265337",
           "40-bit n =    470183447549: factor   547241 found in     50.9 ms -> d = 357194004353",
           "48-bit n = 178284173768431: factor 11626357 found in   1305.6 ms -> d = 61510030112249"]


class Factor(Sec):
    SID = "factor"

    def body(self):
        t = title("Breaking toy RSA by factoring n")
        c = py(FAC_SRC, 19, head="demo/factor.py (excerpt)")
        tm = term(FAC_OUT, 17, head=ENV)
        rec = chip("public record (as far as I know): RSA-250, 829 bits, 2020", YELLOW, 22)
        g = fit(VGroup(c, tm, rec).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:5]))
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 4), swap(b, hl(VGroup(*tm.lines[1:4]))))
        self.L(3, swap(b, hl(c.lines[5], GREEN)))
        self.L(4, FadeOut(b), FadeIn(rec, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- textbook
TB_OUT = ["$ python3 rsa_toy.py   # last lines",
          "--- problem 1: deterministic",
          "enc(2) = 1752  (anyone can encrypt both guesses and compare)",
          "enc(3) = 1211  (anyone can encrypt both guesses and compare)",
          "--- problem 2: malleable",
          "enc(65) * enc(2) mod n = 3017; decrypts to 130 = 65 * 2"]


class Textbook(Sec):
    SID = "textbook"

    def body(self):
        t = title("Why textbook RSA is broken")
        tm = term(TB_OUT, 19, head=ENV)
        fix = VGroup(chip("encryption: RSA-OAEP", GREEN, 22), chip("signatures: RSA-PSS", GREEN, 22),
                     chip("use a library, never raw pow", YELLOW, 22)).arrange(RIGHT, buff=0.3)
        g = fit(VGroup(tm, fix).arrange(DOWN, buff=0.5))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 2))
        b = hl(tm.lines[2], RED)
        self.L(2, show(tm, 2, 4), Create(b))
        self.L(3, show(tm, 4, 5), swap(b, hl(tm.lines[4], RED)))
        self.L(4, show(tm, 5, 6), swap(b, hl(tm.lines[5], RED)))
        self.L(5, FadeOut(b), LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in fix], lag_ratio=0.3, run_time=1.5))
        del g


# ---------------------------------------------------------------- rsa real
RR_OUT = ["$ openssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out rsa.pem",
          "$ openssl pkey -in rsa.pem -text -noout | grep ...   # shortened",
          "Private-Key: (2048 bit, 2 primes)",
          "modulus:",
          "    00:c1:39:e6:ea:fc:60:e3:d3:15:86:db:69:ae:42:",
          "publicExponent: 65537 (0x10001)",
          "$ python3 rsa_real.py rsa.pem",
          "n: 2048 bits, e = 65537",
          "p: 1024 bits, q: 1024 bits, p*q == n: True",
          "e*d mod lcm(p-1, q-1) = 1",
          "OAEP ciphertext: 256 bytes; same message twice gives same bytes: False",
          "decrypts to: b'yes'"]


class RsaReal(Sec):
    SID = "rsa_real"

    def body(self):
        t = title("A real RSA-2048 key")
        tm = term(RR_OUT, 17, head=ENV)
        bits = chip("65537 = 2^16 + 1:  only two bits set", YELLOW, 22)
        g = fit(VGroup(tm, bits).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 6))
        b = hl(tm.lines[5])
        self.L(2, Create(b), FadeIn(bits, shift=UP * 0.2))
        self.L(3, show(tm, 6, 10), swap(b, hl(VGroup(*tm.lines[8:10]), GREEN)))
        self.L(4, show(tm, 10, 12), swap(b, hl(tm.lines[10], GREEN)))
        del g


# ---------------------------------------------------------------- ec idea
TOY = [(x, y) for x in range(17) for y in range(17) if (y * y - x ** 3 - 2 * x - 2) % 17 == 0]


class EcIdea(Sec):
    SID = "ec_idea"

    def body(self):
        t = title("Elliptic curves:  y^2 = x^3 + ax + b")
        ax = Axes(x_range=[-1.6, 2.6, 1], y_range=[-3.2, 3.2, 1], x_length=5.4, y_length=4.6,
                  tips=False, axis_config={"include_numbers": False, "color": DIM})
        x0 = -1.32471795

        def f(x):
            return math.sqrt(max(0.0, x ** 3 - x + 1))
        up = ax.plot(f, x_range=[x0, 2.15, 0.01], color=BLUE)
        dn = ax.plot(lambda x: -f(x), x_range=[x0, 2.15, 0.01], color=BLUE)
        cap1 = T("over the reals: y^2 = x^3 - x + 1", 18, BLUE)
        left = VGroup(VGroup(ax, up, dn), cap1).arrange(DOWN, buff=0.15)
        frame = Rectangle(width=4.4, height=4.4, color=DIM, stroke_width=1.5)
        dots = VGroup(*[Dot(frame.get_corner(DOWN + LEFT) + RIGHT * (0.2 + x * 0.25) + UP * (0.2 + y * 0.25),
                            radius=0.06, color=YELLOW) for x, y in TOY])
        cap2 = T("mod 17: y^2 = x^3 + 2x + 2", 18, YELLOW)
        right = VGroup(VGroup(frame, dots), cap2).arrange(DOWN, buff=0.15)
        g = fit(VGroup(left, right).arrange(RIGHT, buff=1.0, aligned_edge=UP), bottom=-1.9)
        P, Q, R1, R = ax.c2p(-1, 1), ax.c2p(0, 1), ax.c2p(1, 1), ax.c2p(1, -1)
        dP, dQ = Dot(P, color=GREEN), Dot(Q, color=GREEN)
        lP, lQ = T("P", 20, GREEN).next_to(dP, UP + LEFT, buff=0.05), T("Q", 20, GREEN).next_to(dQ, UP, buff=0.08)
        line = Line(ax.c2p(-1.6, 1), ax.c2p(2.3, 1), color=PURPLE, stroke_width=3)
        dR1 = Dot(R1, color=PURPLE)
        mir = DashedLine(R1, R, color=DIM)
        dR = Dot(R, color=RED)
        lR = T("P + Q", 20, RED).next_to(dR, RIGHT, buff=0.1)
        # tangent at (1, -1): slope (3x^2 + a) / 2y = -1; meets the curve again at (-1, 1) -> 2*(1,-1) = (-1, -1)
        tan = Line(ax.c2p(-1.5, 1.5), ax.c2p(2.2, -2.2), color=YELLOW, stroke_width=3)
        d2 = Dot(ax.c2p(-1, -1), color=YELLOW)
        l2 = T("2(P+Q)", 18, YELLOW).next_to(d2, LEFT, buff=0.1)
        grp = chip("points + this addition = a group", GREEN, 22).next_to(g, DOWN, buff=0.15)
        if grp.get_bottom()[1] < BOT:
            grp.shift(UP * (BOT - grp.get_bottom()[1]))
        self.add(t)
        self.L(0, FadeIn(ax), Create(VGroup(up, dn), run_time=1.5), FadeIn(cap1))
        self.L(1, FadeIn(frame), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05, run_time=1.5), FadeIn(cap2))
        self.L(2, [FadeIn(dP), FadeIn(dQ), FadeIn(lP), FadeIn(lQ)])
        self.L(3, Create(line), FadeIn(dR1), Create(mir), [FadeIn(dR), FadeIn(lR)])
        self.L(4, [FadeOut(line), FadeOut(mir), FadeOut(dR1)], Create(tan), [FadeIn(d2), FadeIn(l2)])
        self.L(5, FadeIn(grp, shift=UP * 0.2))


# ---------------------------------------------------------------- ec toy
MULT = [(5, 1), (6, 3), (10, 6), (3, 1), (9, 16), (16, 13), (0, 6), (13, 7), (7, 6), (7, 11),
        (13, 10), (0, 11), (16, 4), (9, 1), (3, 16), (10, 11), (6, 14), (5, 16)]
EC_OUT = ["$ python3 ec_toy.py   # shortened",
          "curve y^2 = x^3 + 2x + 2 mod 17: 18 points + infinity",
          "   1G = (5, 1)",
          "   2G = (6, 3)",
          "   3G = (10, 6)",
          "  ...",
          "  18G = (5, 16)",
          "  19G = None",
          "Alice: secret 3, sends A = 3G = (10, 6)",
          "Bob:   secret 10, sends B = 10G = (7, 11)",
          "Alice: 3*B = (13, 10)   Bob: 10*A = (13, 10)"]


class EcToy(Sec):
    SID = "ec_toy"

    def body(self):
        t = title("A tiny curve, mod 17")
        S = 0.27
        frame = Rectangle(width=17 * S + 0.3, height=17 * S + 0.3, color=DIM, stroke_width=1.5)
        o = frame.get_corner(DOWN + LEFT) + RIGHT * 0.15 + UP * 0.15

        def at(x, y):
            return o + RIGHT * (x * S + S / 2) + UP * (y * S + S / 2)
        dots = VGroup(*[Dot(at(x, y), radius=0.06, color=DIM) for x, y in TOY])
        tm = term(EC_OUT, 16, head=ENV)
        plot = VGroup(frame, dots)
        g = fit(VGroup(plot, tm).arrange(RIGHT, buff=0.5), bottom=-1.85)
        s = plot.width / (17 * S + 0.3)
        o = frame.get_corner(DOWN + LEFT) + (RIGHT + UP) * 0.15 * s

        def at2(x, y):
            return o + RIGHT * (x * S + S / 2) * s + UP * (y * S + S / 2) * s
        mdots = [Dot(at2(x, y), radius=0.08, color=BLUE) for x, y in MULT]
        labs = [T(f"{k}G", 13, BLUE).next_to(d, UP, buff=0.03) for k, d in zip((1, 2, 3), mdots)]
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(plot), FadeIn(tm), show(tm, 1, 2))
        self.L(1, LaggedStart(*[FadeIn(VGroup(mdots[i], labs[i])) for i in range(3)], lag_ratio=0.5, run_time=1.8),
               show(tm, 2, 5))
        inf = chip("19G = infinity (acts as zero): order 19", YELLOW, 18).next_to(plot, DOWN, buff=0.15)
        self.L(2, LaggedStart(*[FadeIn(d) for d in mdots[3:]], lag_ratio=0.15, run_time=2.5), show(tm, 5, 8),
               FadeIn(inf))
        c1 = chip("k*G: double-and-add, ~1 step per bit", GREEN, 18).move_to(inf)
        self.L(3, FadeOut(inf), FadeIn(c1))
        c2 = chip("k*G -> k: elliptic-curve discrete log (hard)", RED, 18).move_to(inf)
        self.L(4, FadeOut(c1), FadeIn(c2))
        bA = Dot(at2(10, 6), radius=0.14, color=GREEN)
        bB = Dot(at2(7, 11), radius=0.14, color=PURPLE)
        self.L(5, FadeOut(c2), show(tm, 8, 10), [FadeIn(bA), FadeIn(bB)])
        k = Dot(at2(13, 10), radius=0.16, color=YELLOW)
        b = hl(tm.lines[10], YELLOW)
        self.L(6, show(tm, 10, 11), [FadeIn(k), Create(b)], Indicate(k, color=YELLOW))
        del g


# ---------------------------------------------------------------- why ec
SZ_OUT = ["$ wc -c < alice.pem; wc -c < rsa.pem",
          "119",
          "1704"]


class WhyEc(Sec):
    SID = "why_ec"

    def body(self):
        t = title("Why curves: same security, smaller keys")
        hdr = ["security", "RSA / finite-field DH", "elliptic curve"]
        rows = [("112 bits", "2048", "224"), ("128 bits", "3072", "256"),
                ("192 bits", "7680", "384"), ("256 bits", "15360", "512")]
        tbl = VGroup(*[VGroup(*[T(c, 22, BLUE if j == 0 else FG, mono=i > 0)
                                for i, c in enumerate(r)]) for j, r in enumerate([hdr] + rows)])
        tbl.arrange(DOWN, buff=0.25)
        for r in tbl:
            for i, c in enumerate(r):
                c.set_x(i * 4.2 - 4.2)
        src = T("key sizes in bits, roughly as in NIST SP 800-57 part 1", 16, DIM)
        gen = chip("best known EC attack ~ sqrt(group size)", YELLOW, 20)
        tm = term(SZ_OUT, 18, head=ENV)
        sizes = VGroup(tm, VGroup(chip("X25519 key file: 119 bytes", GREEN, 20),
                                  chip("RSA-2048 key file: 1704 bytes", RED, 20)).arrange(DOWN, buff=0.15)).arrange(RIGHT, buff=0.5)
        g = fit(VGroup(gen, VGroup(tbl, src).arrange(DOWN, buff=0.15), sizes).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(tbl[0]))
        self.L(1, FadeIn(gen, shift=UP * 0.2))
        b = hl(tbl[2], GREEN)
        self.L(2, FadeIn(VGroup(*tbl[1:]), shift=UP * 0.2), FadeIn(src), Create(b))
        self.L(3, Indicate(VGroup(*[r[2] for r in tbl[1:]]), color=GREEN))
        self.L(4, FadeIn(sizes, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- x25519
CLAMP_SRC = ["P = 2**255 - 19",
             "A24 = 121665",
             " ",
             "def clamp(k: bytes) -> int:",
             "    k = bytearray(k)",
             "    k[0] &= 248                  # multiple of 8 (the cofactor)",
             "    k[31] &= 127                 # below 2^255",
             "    k[31] |= 64                  # top bit set: fixed ladder length",
             "    return int.from_bytes(k, \"little\")",
             " ",
             "BASE = bytes([9]) + bytes(31)            # u = 9",
             "for t in reversed(range(255)):       # Montgomery ladder, one step per bit"]


class X25519(Sec):
    SID = "x25519"

    def body(self):
        t = title("X25519 (RFC 7748)")
        c = py(CLAMP_SRC, 19, head="demo/x25519_scratch.py (excerpt)")
        side = VGroup(chip("Curve25519: Daniel Bernstein", BLUE, 20),
                      chip("private: 32 random bytes", RED, 20),
                      chip("public: 32 bytes (u only)", GREEN, 20),
                      chip("same steps for every key bit", YELLOW, 20)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        g = fit(VGroup(c, side).arrange(RIGHT, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(side[0]), FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0])
        self.L(1, Create(b))
        self.L(2, FadeIn(side[1]), swap(b, hl(VGroup(*c.lines[3:9]))))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:8]), YELLOW)))
        self.L(4, swap(b, hl(c.lines[10], GREEN)), FadeIn(side[2]))
        self.L(5, swap(b, hl(c.lines[11], YELLOW)), FadeIn(side[3]))
        del g


# ---------------------------------------------------------------- x25519 run
XR_OUT = ["$ python3 x25519_scratch.py",
          "RFC 7748 6.1 Alice public: 8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a",
          "RFC 7748 6.1 Bob public:   de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f",
          "shared, Alice side:        4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742",
          "shared, Bob side:          4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742",
          "matches the RFC's K: True",
          "random keys where scratch == OpenSSL: 100/100"]


class X25519Run(Sec):
    SID = "x25519_run"

    def body(self):
        t = title("X25519 from scratch vs the RFC and OpenSSL")
        tm = term(XR_OUT, 18, head=ENV)
        warn = chip("teaching code: Python ints are not constant time", RED, 22)
        g = fit(VGroup(tm, warn).arrange(DOWN, buff=0.5))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 3))
        b = hl(VGroup(*tm.lines[3:6]), GREEN)
        self.L(2, show(tm, 3, 6), Create(b))
        self.L(3, show(tm, 6, 7), swap(b, hl(tm.lines[6], GREEN)))
        self.L(4, FadeOut(b), FadeIn(warn, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- exchange
EX_SRC = ["alice = X25519PrivateKey.generate()      # 32 random bytes from the OS CSPRNG",
          "bob = X25519PrivateKey.generate()",
          "s_alice = alice.exchange(bob.public_key())   # only public keys crossed the wire",
          "s_bob = bob.exchange(alice.public_key())",
          "return HKDF(algorithm=hashes.SHA256(), length=32, salt=None,",
          "            info=b\"crypto06 demo v1\").derive(shared)",
          "ct = ChaCha20Poly1305(k).encrypt(nonce, b\"meet at noon\", None)"]
EX_OUT = ["$ python3 exchange.py",
          "Alice public: a493326c0a421db1cc4897fb1cec3c5d550c0030f25eafb41a2da2804d4db83b",
          "Bob public:   5714e13862924c0e535b896f15bb14c8b00087b6729c1da43fd4072ea6aa3c25",
          "shared (Alice): 1ef9224ec609c9b0412ff7e45cf3441e359b1df613078210365cec1deb3cce0f",
          "shared (Bob):   1ef9224ec609c9b0412ff7e45cf3441e359b1df613078210365cec1deb3cce0f",
          "Alice sends: b1df152a6fedfee2a60cf1cf9bea09324c1b47c20089bf60a048dd87",
          "Bob reads:   b'meet at noon'"]


class Exchange(Sec):
    SID = "exchange"

    def body(self):
        t = title("A real X25519 exchange, then HKDF and an AEAD")
        c = py(EX_SRC, 18, head="demo/exchange.py (excerpt, condensed)")
        tm = term(EX_OUT, 17, head=ENV)
        g = fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c), FadeIn(tm), show(tm, 1, 3), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[2:4]))), show(tm, 3, 5))
        self.L(2, swap(b, hl(VGroup(*tm.lines[3:5]), RED)))
        self.L(3, swap(b, hl(VGroup(*c.lines[4:6]), GREEN)))
        self.L(4, swap(b, hl(c.lines[6], GREEN)), show(tm, 5, 7))
        del g


# ---------------------------------------------------------------- mitm
MITM_OUT = ["$ python3 mitm.py",
            "Alice sends 470ba3df7c3deb4e... -> Mallory forwards 74366e80f884475e... to Bob",
            "Bob sends   06d6e59da7e56747... -> Mallory forwards 4f9971117552b7d6... to Alice",
            "Alice's key: 0a7ef3bcb4dd2547  Mallory's copy: 0a7ef3bcb4dd2547",
            "Bob's key:   f29aed372d0ed4c2  Mallory's copy: f29aed372d0ed4c2",
            "Alice and Bob share a key: False"]


class Mitm(Sec):
    SID = "mitm"

    def body(self):
        t = title("Unauthenticated DH: the man in the middle")
        a = box("Alice", 2.2, 0.9, GREEN, size=24)
        mm = box("Mallory", 2.4, 0.9, RED, size=24)
        b = box("Bob", 2.2, 0.9, GREEN, size=24)
        row = VGroup(a, mm, b).arrange(RIGHT, buff=2.2)
        tm = term(MITM_OUT, 17, head=ENV)
        fix = chip("fix: authenticate the public keys (signatures, certificates)", YELLOW, 22)
        g = fit(VGroup(row, tm, fix).arrange(DOWN, buff=0.4))
        k1 = T("key 1", 18, RED).next_to(Line(a.get_right(), mm.get_left()), UP, buff=0.1)
        k2 = T("key 2", 18, RED).next_to(Line(mm.get_right(), b.get_left()), UP, buff=0.1)
        l1, l2 = Line(a.get_right(), mm.get_left(), color=RED), Line(mm.get_right(), b.get_left(), color=RED)
        direct = DashedLine(a.get_top(), b.get_top(), color=DIM).shift(UP * 0.0)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, FadeIn(mm, shift=DOWN * 0.2), [Create(l1), Create(l2)], FadeIn(tm), show(tm, 1, 3))
        self.L(2, [FadeIn(k1), FadeIn(k2)], show(tm, 3, 5))
        bx = hl(tm.lines[5], RED)
        self.L(3, show(tm, 5, 6), Create(bx))
        self.L(4, FadeIn(fix, shift=UP * 0.2))
        self.L(5, Indicate(fix, color=YELLOW))
        del g, direct


# ---------------------------------------------------------------- speed
SP_OUT = ["$ openssl speed -seconds 2 rsa2048 2>/dev/null | tail -2",
          "                  sign    verify    sign/s verify/s",
          "rsa 2048 bits 0.001017s 0.000024s    982.8  42390.0",
          "$ openssl speed -seconds 2 ecdhx25519 2>/dev/null | tail -2",
          "                              op      op/s",
          " 253 bits ecdh (X25519)   0.0000s  23303.5",
          "$ openssl speed -seconds 2 ffdh2048 2>/dev/null | tail -2",
          "                       op     op/s",
          "2048 bits ffdh   0.0005s   2090.8"]


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("Speed (openssl speed, measured on a small VPS)")
        tm = term(SP_OUT, 16, head=ENV)
        data = [("RSA-2048 sign", 982.8, RED), ("RSA-2048 verify", 42390.0, GREEN),
                ("ffdh 2048", 2090.8, YELLOW), ("X25519", 23303.5, BLUE)]
        bars = VGroup()
        for k, (name, v, col) in enumerate(data):
            y = -0.62 * k
            r = Rectangle(width=max(0.04, 4.0 * v / 42390.0), height=0.38, color=col, fill_color=col, fill_opacity=0.8)
            r.move_to([r.width / 2, y, 0])
            lab = T(name, 18, FG).next_to([0, y, 0], LEFT, buff=0.15)
            num = T(f"{v:,.0f} /s", 16, col, mono=True).next_to(r, RIGHT, buff=0.12)
            bars.add(VGroup(lab, r, num))
        hyb = VGroup(chip("public key: agree on a key once", PURPLE, 20), chip("AEAD: protect every byte", GREEN, 20)).arrange(RIGHT, buff=0.6)
        g = fit(VGroup(VGroup(tm, bars).arrange(RIGHT, buff=0.5), hyb).arrange(DOWN, buff=0.4))
        ha = arrow(hyb[0], hyb[1])
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 3))
        self.L(1, FadeIn(bars[0]), FadeIn(bars[1]))
        self.L(2, show(tm, 6, 9), FadeIn(bars[2]))
        self.L(3, show(tm, 3, 6), FadeIn(bars[3]))
        self.L(4, FadeIn(hyb[0]), GrowArrow(ha), FadeIn(hyb[1]))
        del g


# ---------------------------------------------------------------- today
class Today(Sec):
    SID = "today"

    def body(self):
        t = title("What the world uses today")
        tls = box("TLS 1.3 (RFC 8446)", 5.6, 1.4, BLUE, size=26,
                  sub="no RSA key transport\nfresh (EC)DHE every handshake, often X25519", subsize=17)
        fs = box("forward secrecy", 5.6, 1.4, GREEN, size=26,
                 sub="a stolen long-term key later\ndoes not decrypt recorded traffic", subsize=17)
        sig = box("signatures", 5.6, 1.4, PURPLE, size=26, sub="RSA in many certificates,\nnext to Ed25519 and ECDSA", subsize=17)
        q = box("quantum caveat", 5.6, 1.4, RED, size=26,
                sub="Shor's algorithm breaks RSA, DH, EC\nML-KEM (NIST), hybrid with X25519", subsize=17)
        grid = VGroup(VGroup(tls, fs).arrange(RIGHT, buff=0.4), VGroup(sig, q).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.4)
        g = fit(grid)
        self.add(t)
        self.L(0, Indicate(t, color=BLUE, run_time=1.0))
        self.L(1, FadeIn(tls, shift=UP * 0.2))
        self.L(2, FadeIn(fs, shift=UP * 0.2))
        self.L(3, FadeIn(sig, shift=UP * 0.2))
        self.L(4, FadeIn(q, shift=UP * 0.2))
        self.L(5, Indicate(q[1][1], color=YELLOW))
        del g


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("public key for everyone, private key never leaves", BLUE),
                 ("Diffie-Hellman: shared key in the open; hard part = discrete log", GREEN),
                 ("RSA: factoring; textbook RSA is broken -> OAEP and PSS", YELLOW),
                 ("curves: same security, small keys; X25519 = 32 bytes, ~128-bit", PURPLE),
                 ("KDF the shared secret; unauthenticated DH falls to a MITM", RED)]
        rows = VGroup(*[T("·  " + s, 24, c) for s, c in items]).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        nxt = chip("next: signatures and certificates (Ed25519, X.509, a tiny CA)", BLUE, 22)
        g = fit(VGroup(rows, nxt).arrange(DOWN, buff=0.5))
        self.add(t)
        for i, r in enumerate(rows):
            self.L(i, FadeIn(r, shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
        del g
