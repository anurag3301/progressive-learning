"""crypto01 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12). The salt is random, so
hex dumps and tags differ per run; the ones shown are from one run. Long
commands are shortened and the panel head says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, then place it
    under the title, centred."""
    if g.width > w:
        g.scale_to_fit_width(w)
    top = (t.get_bottom()[1] - buff) if t is not None else 3.3
    if g.height > top - bottom:
        g.scale_to_fit_height(top - bottom)
    g.move_to([0, top - g.height / 2, 0])
    return g


def reveal(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def py(lines, size=18, head=None, **kw):
    return code(lines, size, head=head, language="python", **kw)


def rows(items, bw=3.0, size=22, bsize=22):
    g = VGroup()
    for n, d, col in items:
        r = VGroup(box(n, bw, 0.7, col, size=bsize), T(d, size, FG))
        r[1].next_to(r[0], RIGHT, buff=0.35)
        g.add(r)
    return g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)


def side_note(n, ref, gap=0.3):
    """Place chip n right of ref, bottom-aligned, pulled inside the frame."""
    n.next_to(ref, RIGHT, buff=gap).align_to(ref, DOWN)
    if n.get_right()[0] > 6.9:
        n.shift(LEFT * (n.get_right()[0] - 6.9))
    return n


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  01", 20, BLUE, weight="BOLD")
        big = T("What crypto actually protects", 54, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.0)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        q = T("encryption keeps data secret ... and then?", 26, FG).next_to(bar, DOWN, buff=0.45)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(q))
        one = chip("secrecy is one goal of three", YELLOW, 22).next_to(q, DOWN, buff=0.35)
        self.L(1, FadeIn(one, shift=UP * 0.2))
        topics = VGroup(*[chip(s, BLUE, 20) for s in ("confidentiality · integrity · authenticity",
                                                       "threat models", "Kerckhoffs's principle")])
        topics.arrange(RIGHT, buff=0.25).next_to(one, DOWN, buff=0.35)
        if topics.width > 13.2:
            topics.scale_to_fit_width(13.2)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.2))
        d1 = T("demo: AES-encrypted payment order, edited without the key", 22, RED)
        d2 = T("fix: a MAC  ·  then: break a home-made secret cipher", 22, GREEN)
        env = T("small VPS  ·  Ubuntu 24.04  ·  OpenSSL 3.0.13  ·  Python 3.12  ·  all output is real", 20, DIM)
        VGroup(d1, d2, env).arrange(DOWN, buff=0.25).next_to(topics, DOWN, buff=0.35)
        fit(VGroup(card, bar, q, one, topics, d1, d2, env))
        self.L(3, FadeIn(d1, shift=UP * 0.2))
        self.L(4, FadeIn(d2, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- goals
class Goals(Sec):
    SID = "goals"

    def body(self):
        t = title("Three goals crypto can give you")
        self.add(t)
        g = rows([("confidentiality", "only key holders can read it", BLUE),
                  ("integrity", "changes cannot go unnoticed", YELLOW),
                  ("authenticity", "only a key holder could have made it", GREEN)], bw=3.6, size=24)
        link = chip("integrity without a key proves nothing: they come as a pair", YELLOW, 20)
        extra = VGroup(
            VGroup(box("availability", 3.0, 0.7, DIM, size=20), T("not crypto: packets can be dropped", 20, DIM)),
            VGroup(box("non-repudiation", 3.0, 0.7, PURPLE, size=20), T("needs signatures (crypto07)", 20, DIM)))
        for e in extra:
            e[1].next_to(e[0], RIGHT, buff=0.3)
        extra.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        allg = VGroup(g, link, extra).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.4)
        self.L(0, 0.3)
        for i in range(3):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        b = hl(VGroup(g[1], g[2]))
        self.L(4, Create(b), FadeIn(link, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(extra[0], shift=UP * 0.2))
        self.L(6, FadeIn(extra[1], shift=UP * 0.2))


# ---------------------------------------------------------------- RFC 4949
class Rfc(Sec):
    SID = "rfc"

    def body(self):
        t = title("The definitions", "RFC 4949, Internet Security Glossary, Version 2 (2007)")
        self.add(t)
        defs = [("data confidentiality", "\"The property that data is not disclosed to system entities\nunless they have been authorized to know the data.\"", BLUE),
                ("data integrity", "\"The property that data has not been changed, destroyed,\nor lost in an unauthorized or accidental manner.\"", YELLOW),
                ("data origin authentication", "\"The corroboration that the source of data received\nis as claimed.\"", GREEN)]
        g = VGroup()
        for n, d, c in defs:
            g.add(VGroup(T(n, 24, c, weight="BOLD"), T(d, 22, FG)).arrange(DOWN, buff=0.12, aligned_edge=LEFT))
        g.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        n1 = chip("encryption is a tool for the first one only", PURPLE, 20)
        allg = VGroup(g, n1).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.4)
        self.L(0, 0.3)
        for i in range(3):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(4, FadeIn(n1, shift=UP * 0.2), Indicate(g[0][0], color=BLUE))
        b = hl(VGroup(g[1], g[2]), RED)
        self.L(5, Create(b))


# ---------------------------------------------------------------- threat model
class Threat(Sec):
    SID = "threat"

    def body(self):
        t = title("The threat model")
        self.add(t)
        q = VGroup(*[chip(s, BLUE, 22) for s in ("who is the attacker?", "what can they do?", "what do we protect?")])
        q.arrange(RIGHT, buff=0.3)
        rfc = T("RFC 4949: a threat is \"a potential for violation of security\"", 20, DIM)
        a = box("Alice", 1.8, 0.8, GREEN, size=22)
        bb = box("Bob", 1.8, 0.8, GREEN, size=22)
        VGroup(a, bb).arrange(RIGHT, buff=6.0)
        wire = Line(a.get_right(), bb.get_left(), color=DIM, stroke_width=4)
        ev = box("passive: reads", 3.0, 0.8, BLUE, size=20, sub="encryption alone targets this")
        mal = box("active: changes, replays, drops, injects", 5.4, 0.8, RED, size=20,
                  sub="routers, Wi-Fi, storage servers")
        att = VGroup(ev, mal).arrange(RIGHT, buff=0.4)
        net = VGroup(VGroup(a, bb, wire), att).arrange(DOWN, buff=0.6)
        n = chip("design for the active attacker", RED, 22)
        allg = VGroup(q, rfc, net, n).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.35)
        ea = arrow(ev, wire, color=BLUE, how="up")
        ma = arrow(mal, wire, color=RED, how="up")
        self.L(0, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in q], lag_ratio=0.3, run_time=1.2))
        self.L(1, FadeIn(rfc))
        self.L(2, [FadeIn(a), FadeIn(bb), Create(wire)])
        self.L(3, FadeIn(ev, shift=UP * 0.2), GrowArrow(ea))
        self.L(4, FadeIn(mal, shift=UP * 0.2), GrowArrow(ma))
        self.L(5, FadeIn(n, shift=UP * 0.2), Indicate(mal, color=RED))


# ---------------------------------------------------------------- attacker powers
class Powers(Sec):
    SID = "powers"

    def body(self):
        t = title("What the attacker knows")
        self.add(t)
        g = rows([("ciphertext only", "sees encrypted data, nothing else", DIM),
                  ("known plaintext", "also knows some plaintext / ciphertext pairs", YELLOW),
                  ("chosen plaintext", "can make you encrypt messages of their choice", BLUE),
                  ("chosen ciphertext", "can make you decrypt (or react to) their messages", RED)],
                 bw=3.6, size=22)
        ex = T("file headers, protocol greetings, form layouts: all known plaintext", 20, YELLOW)
        n = chip("a modern cipher must resist all four  ·  our home-made one fails at #2", GREEN, 20)
        allg = VGroup(g, ex, n).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.45)
        ex.next_to(g[1], DOWN, buff=0.08).align_to(g[1][1], LEFT)
        g[2].shift(DOWN * 0.35)
        g[3].shift(DOWN * 0.35)
        self.L(0, 0.3)
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(ex, shift=UP * 0.2))
        self.L(4, FadeIn(g[2], shift=RIGHT * 0.2), FadeIn(g[3], shift=RIGHT * 0.2))
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- Kerckhoffs
class Kerckhoffs(Sec):
    SID = "kerckhoffs"

    def body(self):
        t = title("Kerckhoffs's principle (1883)", "La cryptographie militaire, requirement 2 (paraphrased)")
        self.add(t)
        quote = chip("the system must not require secrecy; it can fall into enemy hands without harm", BLUE, 22)
        modern = VGroup(box("algorithm", 2.8, 0.9, GREEN, size=24, sub="public"),
                        box("key", 2.8, 0.9, RED, size=24, sub="the only secret")).arrange(RIGHT, buff=1.0)
        shannon = T("Shannon (1949):  \"the enemy knows the system\"", 24, YELLOW)
        why = rows([("algorithms leak", "binaries, firmware dumps, former employees", PURPLE),
                    ("keys rotate", "a new key in a minute; a new algorithm in years", BLUE),
                    ("public review", "AES was attacked in the open for years first", GREEN)], bw=3.2, size=20, bsize=20)
        n = chip("a secret algorithm usually means nobody has looked at it", RED, 20)
        allg = VGroup(quote, modern, shannon, why, n).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.35)
        self.L(0, 0.3)
        self.L(1, FadeIn(quote, shift=UP * 0.2))
        self.L(2, FadeIn(modern, shift=UP * 0.2))
        self.L(3, FadeIn(shannon, shift=UP * 0.2))
        self.L(4, FadeIn(why[0], shift=RIGHT * 0.2), FadeIn(why[1], shift=RIGHT * 0.2))
        self.L(5, FadeIn(why[2], shift=RIGHT * 0.2))
        self.L(6, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- the order
ORDER = ["$ cat order.txt",
         "TO: alice   AMOUNT: 00000100 EUR",
         "$ od -An -c order.txt | head -2",
         "   T   O   :       a   l   i   c   e               A   M   O   U",
         "   N   T   :       0   0   0   0   0   1   0   0       E   U   R"]
PLAIN = "TO: alice   AMOUNT: 00000100 EUR"


def byte_rows(s, colors):
    """Two rows of 16 byte cells with their offsets above."""
    out = VGroup()
    for r in range(2):
        chunk = s[r * 16:(r + 1) * 16]
        cs = cells([c if c != " " else "·" for c in chunk], w=0.62, h=0.6, size=20)
        for i, cell in enumerate(cs):
            col = colors.get(r * 16 + i)
            if col:
                cell[0].set_stroke(col, width=4)
        idx = VGroup(*[T(str(r * 16 + i), 13, DIM).next_to(cs[i], UP, buff=0.06) for i in range(len(chunk))])
        out.add(VGroup(idx, cs))
    return out.arrange(DOWN, buff=0.25, aligned_edge=LEFT)


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("The running example: a payment order")
        tm = term(ORDER, 20, head=ENV)
        cols = {i: YELLOW for i in range(4, 9)}
        cols.update({i: RED for i in range(20, 28)})
        br = byte_rows(PLAIN, cols)
        n = chip("the attacker knows the format, not the file", BLUE, 20)
        allg = VGroup(tm, br, n).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[1])
        self.L(1, Create(b))
        self.L(2, show(tm, 2, 5), FadeIn(br), swap(b, VGroup(hl(VGroup(*br[0][1][4:9]), YELLOW),
                                                          hl(VGroup(*br[1][1][4:12]), RED))))
        self.L(3, FadeIn(n, shift=UP * 0.2))
        n2 = chip("invoice formats, JSON field names, protocol headers: public", BLUE, 20).move_to(n)
        self.L(4, [FadeOut(n), FadeIn(n2)])


# ---------------------------------------------------------------- encrypt
ENC = ["$ openssl enc -aes-256-ctr -pbkdf2 -pass pass:correct-horse -in order.txt -out order.enc",
       "$ wc -c order.txt order.enc",
       "33 order.txt",
       "49 order.enc",
       "82 total",
       "$ xxd order.enc",
       "00000000: 5361 6c74 6564 5f5f 93be 9523 86c6 3d5f  Salted__...#..=_",
       "00000010: ce32 d169 c3b1 06f3 6358 0136 fe3c db0b  .2.i....cX.6.<..",
       "00000020: 96a5 149e 1010 e4dd 08f2 853d 630b ceef  ...........=c...",
       "00000030: 5e                                       ^"]


class Encrypt(Sec):
    SID = "encrypt"

    def body(self):
        t = title("Encrypt it: AES-256-CTR with openssl enc")
        tm = term(ENC, 20, head=ENV)
        lay = VGroup(box("Salted__", 2.4, 0.7, DIM, size=20, sub="8 bytes"),
                     box("salt", 2.0, 0.7, PURPLE, size=20, sub="8 random bytes"),
                     box("ciphertext", 5.0, 0.7, BLUE, size=20, sub="33 bytes, 1:1 with plaintext")).arrange(RIGHT, buff=0)
        offs = VGroup(T("0", 16, DIM).next_to(lay[0], DOWN, buff=0.08).align_to(lay[0], LEFT),
                      T("16", 16, DIM).next_to(lay[2], DOWN, buff=0.08).align_to(lay[2], LEFT),
                      T("49", 16, DIM).next_to(lay[2], DOWN, buff=0.08).align_to(lay[2], RIGHT))
        layout = VGroup(lay, offs)
        n = chip("-pbkdf2: 10000 iterations by default (openssl-enc man page)", PURPLE, 20)
        n2 = chip("passive attacker learns the length only: confidentiality done", GREEN, 20)
        allg = VGroup(tm, layout, n2).arrange(DOWN, buff=0.3)
        fit(allg, t)
        n.move_to(n2)
        reveal(tm, 1)
        self.add(t)
        b = hl(tm.lines[0])
        self.L(0, FadeIn(tm), Create(b))
        self.L(1, FadeIn(n, shift=UP * 0.2))
        self.L(2, FadeOut(n), show(tm, 1, 5), swap(b, hl(VGroup(*tm.lines[2:4]), YELLOW)))
        self.L(3, show(tm, 5, 10), swap(b, hl(tm.lines[6], PURPLE)), FadeIn(layout, shift=UP * 0.2))
        self.L(4, swap(b, hl(VGroup(*tm.lines[7:10]), BLUE)), Indicate(lay[2], color=BLUE))
        self.L(5, FadeOut(b), FadeIn(n2, shift=UP * 0.2))


# ---------------------------------------------------------------- CTR mode
class Ctr(Sec):
    SID = "ctr"

    def body(self):
        t = title("How CTR mode works")
        self.add(t)
        ctrs = VGroup(*[box(f"counter {i}", 2.2, 0.6, DIM, size=18) for i in range(3)]).arrange(RIGHT, buff=0.5)
        aes = VGroup(*[box("AES(key)", 2.2, 0.6, BLUE, size=18) for _ in range(3)]).arrange(RIGHT, buff=0.5)
        ks = box("keystream: looks random", 7.6, 0.6, BLUE, size=18)
        top = VGroup(ctrs, aes, ks).arrange(DOWN, buff=0.45)
        vals = [("'0'  0x30", FG), ("0x20  (unknown to attacker)", BLUE), ("0x10", FG),
                ("0x10 xor 0x09 = 0x19   ('0' xor '9' = 0x09)", RED), ("0x19 xor 0x20 = 0x39 = '9'", YELLOW)]
        tab = VGroup()
        for (v, c), h in zip(vals, ("plaintext", "keystream", "ciphertext", "attacker", "decrypted")):
            r = VGroup(T(h, 20, DIM), T(v, 20, c, mono=True))
            r[1].next_to(r[0], RIGHT, buff=0.3)
            r[1].set_x(r[0].get_left()[0] + 2.0 + r[1].width / 2)
            tab.add(r)
        tab.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        cap = T("byte 20 of our order (file offset 36), real values from the xxd dump", 16, DIM)
        bot = VGroup(cap, tab).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        mal = chip("malleable: flip a ciphertext bit, the same plaintext bit flips", RED, 20)
        allg = VGroup(top, bot, mal).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.3)
        a1 = VGroup(*[arrow(ctrs[i], aes[i], how="down") for i in range(3)])
        a2 = VGroup(*[arrow(aes[i], ks, how="down") for i in range(3)])
        self.L(0, 0.3)
        self.L(1, FadeIn(ctrs), Create(a1), FadeIn(aes), Create(a2), FadeIn(ks))
        self.L(2, FadeIn(cap), FadeIn(tab[0]), FadeIn(tab[1]), FadeIn(tab[2]))
        self.L(3, Indicate(tab[2], color=YELLOW))
        self.L(4, FadeIn(tab[3], shift=RIGHT * 0.2), FadeIn(tab[4], shift=RIGHT * 0.2))
        b = hl(tab[3], RED)
        self.L(5, Create(b))
        self.L(6, FadeOut(b), FadeIn(mal, shift=UP * 0.2))


# ---------------------------------------------------------------- flip.py
FLIP = ['path, off, known, wanted = sys.argv[1], int(sys.argv[2]),',
        '                           sys.argv[3].encode(), sys.argv[4].encode()',
        'assert len(known) == len(wanted)',
        'data = bytearray(open(path, "rb").read())',
        'for i, (k, w) in enumerate(zip(known, wanted)):',
        '    data[off + i] ^= k ^ w',
        'open(path, "wb").write(data)']


class Flip(Sec):
    SID = "flip"

    def body(self):
        t = title("The attacker's tool")
        c = py(FLIP, 20, head="demo/flip.py (hand-written, excerpt, first line wrapped)")
        offs = VGroup(chip("amount: byte 20 + 16 = offset 36", RED, 20),
                      chip("name: byte 4 + 16 = offset 20", YELLOW, 20)).arrange(RIGHT, buff=0.4)
        allg = VGroup(c, offs).arrange(DOWN, buff=0.4)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:2]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:6]), RED)))
        n = chip("no key, no decryption", GREEN, 20)
        side_note(n, c, 0.2)
        n.align_to(c, UP).shift(DOWN * 0.5)
        self.L(3, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))
        self.L(4, LaggedStart(*[FadeIn(o, shift=UP * 0.2) for o in offs], lag_ratio=0.4, run_time=1.2))


# ---------------------------------------------------------------- the attack
FLIP_RUN = ["$ cp order.enc order.orig.enc",
            "$ python3 flip.py order.enc 36 00000100 99000100",
            "flipped 8 bytes at offset 36: '00000100' -> '99000100'",
            "$ python3 flip.py order.enc 20 alice mallo",
            "flipped 5 bytes at offset 20: 'alice' -> 'mallo'",
            "$ cmp -l order.orig.enc order.enc | wc -l",
            "7",
            "$ openssl enc -d -aes-256-ctr -pbkdf2 -pass pass:correct-horse -in order.enc; echo \"exit status $?\"",
            "TO: mallo   AMOUNT: 99000100 EUR",
            "exit status 0"]


class FlipRun(Sec):
    SID = "flip_run"

    def body(self):
        t = title("Tampering without the key")
        tm = term(FLIP_RUN, 20, head=ENV)
        fit(tm, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 3))
        b = hl(VGroup(*tm.lines[1:3]), RED)
        self.add(b)
        self.L(1, show(tm, 3, 5), swap(b, hl(VGroup(*tm.lines[3:5]), YELLOW)))
        self.L(2, show(tm, 5, 7), swap(b, hl(tm.lines[6])))
        self.L(3, show(tm, 7, 8), swap(b, hl(tm.lines[7], BLUE)))
        self.L(4, show(tm, 8, 10), swap(b, hl(tm.lines[8], RED)))
        n = chip("decryption cannot know: confidentiality, and nothing else", RED, 22)
        n.next_to(tm, DOWN, buff=0.25)
        if n.get_bottom()[1] < BOTTOM:
            n.move_to(tm).align_to(tm, DOWN).align_to(tm, RIGHT).shift(UP * 0.2 + LEFT * 0.2)
        self.L(5, swap(b, hl(tm.lines[9], RED)), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- CBC
CBC_RUN = ["$ openssl enc -aes-256-cbc -pbkdf2 -pass pass:correct-horse -in order.txt -out cbc.enc",
           "$ python3 flip.py cbc.enc 20 0 9",
           "flipped 1 bytes at offset 20: '0' -> '9'",
           "$ openssl enc -d -aes-256-cbc ... -in cbc.enc | od -An -c; echo \"exit status $?\"   # shortened",
           " 271 373 273   R   { 177 307 325 177 277   O 347 352   4 367 206",
           "   N   T   :       9   0   0   0   0   1   0   0       E   U   R",
           "  \\n",
           "exit status 0"]


class Cbc(Sec):
    SID = "cbc"

    def body(self):
        t = title("CBC is not better")
        c = VGroup(*[box(f"C{i}", 1.8, 0.6, BLUE, size=20) for i in range(3)]).arrange(RIGHT, buff=1.2)
        d = VGroup(*[box("AES decrypt", 1.8, 0.6, DIM, size=16) for _ in range(2)])
        p = VGroup(box("P1: garbage", 2.4, 0.6, RED, size=18), box("P2: same bit flipped", 3.0, 0.6, YELLOW, size=18))
        for i in range(2):
            d[i].next_to(c[i + 1], DOWN, buff=0.4)
            p[i].next_to(d[i], DOWN, buff=0.4)
        diag = VGroup(c, d, p)
        tm = term(CBC_RUN, 19, head=ENV)
        n = chip("padding checks that leak: padding oracle attacks (later)", PURPLE, 20)
        allg = VGroup(diag, tm, n).arrange(DOWN, buff=0.3)
        fit(allg, t)
        reveal(tm, 0)
        ad = VGroup(*[arrow(c[i + 1], d[i], how="down") for i in range(2)])
        ap = VGroup(*[arrow(d[i], p[i], how="down") for i in range(2)])
        xr = VGroup(arrow(c[0], p[0], color=PURPLE), arrow(c[1], p[1], color=PURPLE))
        xlab = T("xor", 16, PURPLE).next_to(xr[0], UP, buff=0.02)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(d), Create(ad), Create(ap), FadeIn(p), Create(xr), FadeIn(xlab))
        b = hl(c[1], RED)
        self.L(2, Create(b), Indicate(p[0], color=RED), Indicate(p[1], color=YELLOW))
        self.L(3, FadeIn(tm), show(tm, 0, 3), swap(b, hl(tm.lines[1], RED)))
        self.L(4, show(tm, 3, 7), swap(b, VGroup(hl(tm.lines[4], RED), hl(tm.lines[5], YELLOW))))
        self.L(5, show(tm, 7, 8), swap(b, hl(tm.lines[7], RED)))
        self.L(6, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- plain hash
HASH_RUN = ["$ sha256sum order.enc > order.enc.sha256                # the sender",
            "$ python3 flip.py order.enc 36 00000100 99000100        # the attacker",
            "flipped 8 bytes at offset 36: '00000100' -> '99000100'",
            "$ sha256sum -c order.enc.sha256",
            "order.enc: FAILED",
            "sha256sum: WARNING: 1 computed checksum did NOT match",
            "$ sha256sum order.enc > order.enc.sha256                # the attacker again",
            "$ sha256sum -c order.enc.sha256",
            "order.enc: OK"]


class Hash(Sec):
    SID = "hash"

    def body(self):
        t = title("A plain hash does not help")
        tm = term(HASH_RUN, 20, head=ENV + "  (comments added)")
        n = chip("a hash catches accidents, not attackers: anyone can compute it", YELLOW, 22)
        allg = VGroup(tm, n).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 0, 1))
        b = hl(VGroup(*tm.lines[4:6]), GREEN)
        self.L(2, show(tm, 1, 6), Create(b))
        self.L(3, show(tm, 6, 7), swap(b, hl(tm.lines[6], RED)))
        self.L(4, [show(tm, 7, 9), swap(b, hl(tm.lines[8], RED))])   # parallel: sentence is 1.56 s
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- HMAC
class Hmac(Sec):
    SID = "hmac"

    def body(self):
        t = title("A MAC: a checksum only key holders can compute")
        self.add(t)
        pl = box("order.txt", 2.2, 0.8, FG, size=20)
        enc = box("AES-256-CTR", 2.6, 0.8, BLUE, size=20, sub="encryption key")
        ct = box("ciphertext", 2.2, 0.8, BLUE, size=20)
        mac = box("HMAC-SHA256", 2.6, 0.8, GREEN, size=20, sub="separate MAC key")
        tag = box("tag", 1.4, 0.8, GREEN, size=20, sub="32 bytes")
        flow = VGroup(pl, enc, ct, mac, tag).arrange(RIGHT, buff=0.35)
        rfc = T("HMAC: RFC 2104  ·  a hash function plus a secret key", 22, DIM)
        etm = chip("encrypt-then-MAC: authenticate the ciphertext", GREEN, 22)
        g = rows([("no MAC key", "cannot make a valid tag for a changed file", RED),
                  ("one key per job", "never reuse the cipher key as the MAC key", YELLOW)], bw=3.2, size=20, bsize=20)
        allg = VGroup(rfc, flow, etm, g).arrange(DOWN, buff=0.45)
        fit(allg, t, buff=0.4)
        arr = VGroup(*[arrow(flow[i], flow[i + 1]) for i in range(4)])
        self.L(0, FadeIn(pl), GrowArrow(arr[0]), FadeIn(enc), GrowArrow(arr[1]), FadeIn(ct))
        self.L(1, FadeIn(rfc))
        self.L(2, GrowArrow(arr[2]), FadeIn(mac), GrowArrow(arr[3]), FadeIn(tag))
        self.L(3, FadeIn(etm, shift=UP * 0.2))
        self.L(4, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(5, FadeIn(g[1], shift=RIGHT * 0.2), Indicate(mac, color=YELLOW))


# ---------------------------------------------------------------- HMAC run
HMAC_RUN = ["$ MK=6d61632d6b65792d...2121       # demo MAC key, 32 bytes (shortened)",
            "$ openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc | tee order.enc.mac",
            "HMAC-SHA2-256(order.enc)= ce78595b97d22610000ff920aa063513",
            "                          745c7ca37d7e327db2daad98685d7b23",
            "$ python3 flip.py order.enc 36 00000100 99000100",
            "flipped 8 bytes at offset 36: '00000100' -> '99000100'",
            "$ openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc",
            "HMAC-SHA2-256(order.enc)= 46f9b1d4b75227d2eb9343b5aa09b2b8",
            "                          8567558b9010b7a8cced0959631590ca",
            "$ openssl dgst ... order.enc | cmp -s - order.enc.mac && echo \"MAC ok\" \\",
            "    || echo \"MAC MISMATCH: reject, do not decrypt\"",
            "MAC MISMATCH: reject, do not decrypt"]


class HmacRun(Sec):
    SID = "hmac_run"

    def body(self):
        t = title("Encrypt-then-MAC catches the edit")
        tm = term(HMAC_RUN, 19, head=ENV + "  (shortened, tags wrapped)")
        n = chip("real code: compare tags in constant time (CRYPTO_memcmp, sodium_memcmp)", PURPLE, 20)
        allg = VGroup(tm, n).arrange(DOWN, buff=0.3)
        fit(allg, t)
        reveal(tm, 4)
        self.add(t)
        b = hl(VGroup(*tm.lines[2:4]), GREEN)
        self.L(0, FadeIn(tm), Create(b))
        self.L(1, show(tm, 4, 6), swap(b, hl(tm.lines[4], RED)))
        self.L(2, show(tm, 6, 9), swap(b, hl(VGroup(*tm.lines[7:9]), RED)))
        self.L(3, show(tm, 9, 12), swap(b, hl(tm.lines[11], YELLOW)))
        n0 = chip("verify first, decrypt second", YELLOW, 22)
        side_note(n0, tm.lines[11], 0.6)
        self.L(4, FadeIn(n0, shift=LEFT * 0.2))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- AEAD
GCM_RUN = ["$ openssl enc -aes-256-gcm -pbkdf2 -pass pass:correct-horse -in order.txt -out gcm.enc; echo \"exit status $?\"",
           "enc: AEAD ciphers not supported",
           "enc: Use -help for summary.",
           "exit status 1"]
MAN = ("\"This command does not support authenticated encryption modes like CCM\n"
       "and GCM, and will not support such modes in the future. This is due to\n"
       "having to begin streaming output (e.g., to standard output when -out is\n"
       "not used) before the authentication tag could be validated.\"")


class Aead(Sec):
    SID = "aead"

    def body(self):
        t = title("AEAD: encryption and MAC in one primitive")
        self.add(t)
        iface = VGroup(box("encrypt(key, nonce, data)", 4.2, 0.7, BLUE, size=20),
                       box("decrypt: plaintext, or FAIL", 4.2, 0.7, GREEN, size=20)).arrange(RIGHT, buff=0.8)
        rfc = T("authenticated encryption with associated data  ·  interface: RFC 5116", 20, DIM)
        algs = VGroup(chip("AES-GCM", BLUE, 22), chip("ChaCha20-Poly1305", PURPLE, 22),
                      T("both used by TLS 1.3", 20, DIM)).arrange(RIGHT, buff=0.4)
        tm = term(GCM_RUN, 19, head=ENV)
        man = VGroup(T("openssl-enc(1), OpenSSL 3.0", 16, DIM), T(MAN, 18, FG)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        allg = VGroup(VGroup(rfc, iface).arrange(DOWN, buff=0.2), algs, tm, man).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.3)
        ar = arrow(iface[0], iface[1])
        self.L(0, FadeIn(iface[0]), GrowArrow(ar), FadeIn(iface[1]))
        self.L(1, FadeIn(rfc))
        self.L(2, FadeIn(algs, shift=UP * 0.2))
        b = hl(tm.lines[1], RED)
        self.L(3, FadeIn(tm, shift=UP * 0.2), Create(b))
        self.L(4, FadeIn(man, shift=UP * 0.2), swap(b, hl(man[1], YELLOW)))
        self.L(5, Indicate(man[1], color=GREEN))
        n = chip("AEAD in depth: crypto04, with libsodium", BLUE, 20)
        n.move_to(algs[2], aligned_edge=LEFT)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(6, [FadeOut(b), FadeOut(algs[2]), FadeIn(n)])


# ---------------------------------------------------------------- homebrew cipher
HB_SRC = ["def xor(data, key):",
          "    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))"]
HB_RUN = ["$ python3 homebrew.py enc K3yS3cr3 order.txt order.hb",
          "$ python3 homebrew.py enc K3yS3cr3 memo.txt memo.hb",
          "$ xxd memo.hb | head -2",
          "00000000: 1f5b 1c73 4302 0b41 245f 1573 4116 1c13  .[.sC..A$_.sA...",
          "00000010: 265c 0f36 4043 065c 6b75 0b3a 5702 0b1d  &\\.6@C.\\ku.:W..."]


class Homebrew(Sec):
    SID = "homebrew"

    def body(self):
        t = title("A home-made \"secret\" cipher")
        c = py(HB_SRC, 20, head="demo/homebrew.py (hand-written, do not use; excerpt)")
        tm = term(HB_RUN, 20, head=ENV)
        n = chip("the algorithm leaks  +  the order format is known  =  one known plaintext", YELLOW, 20)
        allg = VGroup(c, tm, n).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1], RED)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 2), swap(b, hl(VGroup(*tm.lines[0:2]))))
        self.L(3, show(tm, 2, 5), swap(b, hl(VGroup(*tm.lines[3:5]), BLUE)))
        self.L(4, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- crack it
CRACK = ["$ python3 homebrew.py crack order.txt order.hb memo.hb",
         "key length 8, key = b'K3yS3cr3'",
         "second message: The payroll run moves to Friday. Keep this quiet."]


class HomebrewRun(Sec):
    SID = "homebrew_run"

    def body(self):
        t = title("One known plaintext breaks it")
        self.add(t)
        steps = VGroup(box("plain xor cipher", 3.4, 0.8, YELLOW, size=20, sub="= the key, repeated"),
                       box("shortest period", 3.0, 0.8, BLUE, size=20, sub="8 bytes"),
                       box("xor second file", 3.2, 0.8, RED, size=20, sub="with those 8 bytes")).arrange(RIGHT, buff=0.6)
        tm = term(CRACK, 20, head=ENV)
        n1 = chip("one known message exposes everything under that key", RED, 20)
        n2 = chip("AES-CTR is xor too: the keystream must never repeat", GREEN, 20)
        notes = VGroup(n1, n2).arrange(DOWN, buff=0.2)
        allg = VGroup(steps, tm, notes).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.4)
        reveal(tm, 1)
        sa = VGroup(arrow(steps[0], steps[1]), arrow(steps[1], steps[2]))
        self.L(0, FadeIn(steps[0], shift=RIGHT * 0.2))
        self.L(1, GrowArrow(sa[0]), FadeIn(steps[1]))
        self.L(2, GrowArrow(sa[1]), FadeIn(steps[2]))
        b = hl(VGroup(*tm.lines[1:3]), RED)
        self.L(3, FadeIn(tm), show(tm, 1, 3), Create(b))
        self.L(4, FadeOut(b), FadeIn(n1, shift=UP * 0.2))
        self.L(5, FadeIn(n2, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        g = rows([("1", "encryption treated as integrity (plain CBC / CTR)", RED),
                  ("2", "a plain hash as the tamper check", RED),
                  ("3", "decrypt or parse before verifying; memcmp on tags", YELLOW),
                  ("4", "secret algorithms; keys stored next to the data", YELLOW),
                  ("5", "reused keys or nonces (repeated keystream)", PURPLE),
                  ("6", "no threat model: no way to judge a design", BLUE)], bw=0.8, size=22, bsize=22)
        fit(g, t, buff=0.45)
        self.L(0, 0.3)
        for i in range(6):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = rows([("goals", "confidentiality, integrity, authenticity (not availability)", BLUE),
                  ("threat model", "active attacker, known plaintext, knows the algorithm", YELLOW),
                  ("malleable", "AES-CTR order edited without the key; decrypt said OK", RED),
                  ("MAC / AEAD", "HMAC encrypt-then-MAC or AES-GCM; verify first", GREEN)],
                 bw=2.8, size=22)
        nx = chip("Next  ·  crypto02: hash functions, SHA-256 and length extension", BLUE, 22)
        allg = VGroup(g, nx).arrange(DOWN, buff=0.45)
        fit(allg, t, buff=0.4)
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
