"""crypto02 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, coreutils 9.4, OpenSSL 3.0.13, Python 3.12).
Shortened output says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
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


def py(lines, size=20, head=None, **kw):
    return code(lines, size, head=head, language="python", **kw)


def stack(*mobs, buff=0.25):
    return VGroup(*mobs).arrange(DOWN, buff=buff, aligned_edge=LEFT)


def below(n, g, buff=0.25):
    n.next_to(g, DOWN, buff=buff)
    if n.get_bottom()[1] < BOTTOM:
        n.shift(UP * (BOTTOM - n.get_bottom()[1]))
    return n


def rows_list(items, color=RED, size=22):
    g = VGroup()
    for i, (a, fix) in enumerate(items):
        row = VGroup(box(str(i + 1), 0.6, 0.6, color, size=22), T(a, size, FG), T("->  " + fix, size - 2, GREEN))
        row[1].next_to(row[0], RIGHT, buff=0.3)
        row[2].next_to(row[1], DOWN, buff=0.08, aligned_edge=LEFT)
        g.add(row)
    return g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  02", 20, BLUE, weight="BOLD")
        big = T("Hash functions", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        prev = chip("crypto01: a plain hash does not protect a file", DIM, 22)
        q = T("what does a hash promise?", 26, FG)
        topics = VGroup(*[chip(s, YELLOW, 20) for s in ("3 properties", "their cost", "SHA-256 inside", "length extension")])
        topics.arrange(RIGHT, buff=0.3)
        how = T("sha256sum  ·  SHA-256 from scratch  ·  a forged tag without the key", 22, FG)
        env = T("small VPS  ·  Ubuntu 24.04  ·  OpenSSL 3.0.13  ·  Python 3.12  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, prev, q, topics, how, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(prev))
        self.L(1, FadeIn(q, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.4))
        self.L(3, FadeIn(how, shift=UP * 0.2))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- what is a hash
class What(Sec):
    SID = "what"

    def body(self):
        t = title("A cryptographic hash function")
        self.add(t)
        inp = box("any input", 3.0, 1.6, BLUE, 26, sub="0 bytes ... 2^64 - 1 bits")
        h = box("SHA-256", 2.6, 1.1, YELLOW, 28)
        out = box("digest", 3.0, 1.1, GREEN, 26, sub="256 bits = 64 hex chars")
        row = VGroup(inp, h, out).arrange(RIGHT, buff=1.0)
        props = VGroup(*[chip(s, c, 20) for s, c in
                         (("deterministic", BLUE), ("public, no key", RED), ("looks like a random function", PURPLE))])
        props.arrange(RIGHT, buff=0.3)
        fp = chip("a fingerprint: short, fixed size, in practice unique", GREEN, 22)
        g = VGroup(row, props, fp).arrange(DOWN, buff=0.6)
        fit(g, t, buff=0.6)
        a1 = arrow(inp, h)
        a2 = arrow(h, out)
        self.L(0, FadeIn(inp), GrowArrow(a1), FadeIn(h), GrowArrow(a2), FadeIn(out))
        self.L(1, Indicate(out, color=GREEN))
        self.L(2, FadeIn(props[0], shift=UP * 0.2))
        self.L(3, FadeIn(props[1], shift=UP * 0.2))
        self.L(4, FadeIn(props[2], shift=UP * 0.2))
        self.L(5, FadeIn(fp, shift=UP * 0.2))


# ---------------------------------------------------------------- sha256sum
SUM = ["$ cat order.txt",
       "pay 100 EUR to alice",
       "$ sha256sum order.txt",
       "02d442291398a9e337df70ada77491c894253bed6d7f13a8b8066f890df88cb1  order.txt",
       "$ printf 'pay 100 EUR to alice\\n' | sha256sum",
       "02d442291398a9e337df70ada77491c894253bed6d7f13a8b8066f890df88cb1  -",
       "$ head -c 100000000 /dev/zero | sha256sum",
       "a993f8c574e0fea8c1cdcbcd9408d9e2e107ee6e4d120edcfa11decd53fa0cae  -",
       "$ printf '' | sha256sum",
       "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  -",
       "$ openssl dgst -sha256 order.txt",
       "SHA2-256(order.txt)= 02d442291398a9e337df70ada77491c894253bed6d7f13a8b8066f890df88cb1"]


class Sum(Sec):
    SID = "sum"

    def body(self):
        t = title("sha256sum", "coreutils 9.4 and OpenSSL 3.0.13")
        r = term(SUM, 20, head=ENV)
        n = chip("infinitely many inputs, 2^256 outputs: collisions must exist", YELLOW, 20)
        g = VGroup(r, n).arrange(DOWN, buff=0.3)
        fit(g, t)
        reveal(r, 4)
        self.add(t)
        b = hl(r.lines[3], GREEN)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(b))
        self.L(1, show(r, 4, 6), swap(b, hl(VGroup(r.lines[3], r.lines[5]), GREEN)))
        self.L(2, show(r, 6, 8), swap(b, hl(r.lines[7], BLUE)))
        self.L(3, show(r, 8, 10), swap(b, hl(r.lines[9], PURPLE)))
        self.L(4, show(r, 10, 12), swap(b, hl(r.lines[11], GREEN)))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- avalanche
AV = ["$ python3 avalanche.py 'pay 100 EUR to alice'",
      "'pay 100 EUR to alice'   744f935ce1d0f599db2b5476b9d805e715f8fa77045c2653ebfa7e69e17e0e94",
      "'pay 100 EUR to alicd'   dc5c8d481b96261f8e51ba26e2b2e19004838576d9b07e49fc944999e45a93a4",
      "input bits changed : 1 of 160",
      "output bits changed: 127 of 256",
      "10,000 random single-bit flips: mean 128.05, min 97, max 157"]


class Avalanche(Sec):
    SID = "avalanche"

    def body(self):
        t = title("The avalanche effect")
        ed = VGroup(T("'e' = 0x65 = 0110 0101", 24, BLUE, mono=True),
                    T("'d' = 0x64 = 0110 0100", 24, RED, mono=True)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        r = term(AV, 19, head=ENV + "  (demo/avalanche.py, hand-written)")
        half = chip("about half the bits flip, and which half looks random", GREEN, 22)
        g = VGroup(ed, r, half).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.4)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(ed, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[1:3]), YELLOW)
        self.L(1, FadeIn(r), show(r, 1, 3), Create(b))
        self.L(2, show(r, 3, 5), swap(b, hl(r.lines[4], GREEN)))
        self.L(3, show(r, 5, 6), swap(b, hl(r.lines[5], BLUE)))
        self.L(4, Indicate(r.lines[5], color=GREEN))
        self.L(5, FadeOut(b), FadeIn(half, shift=UP * 0.2))


# ---------------------------------------------------------------- properties
class Props(Sec):
    SID = "props"

    def body(self):
        t = title("Three security properties")
        self.add(t)
        defs = [("preimage resistance", "given h, find any m with H(m) = h", BLUE),
                ("second preimage resistance", "given m1, find m2 != m1 with H(m2) = H(m1)", YELLOW),
                ("collision resistance", "find any m1 != m2 with H(m1) = H(m2)   (attacker picks both)", RED)]
        g = VGroup()
        for name, d, c in defs:
            g.add(VGroup(box(name, 4.6, 0.75, c, 22), T(d, 22, FG, mono=False)).arrange(RIGHT, buff=0.4))
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        imp = chip("second preimages => collisions, not the other way round", PURPLE, 20)
        u1 = chip("download checked against a published digest: second preimage resistance", YELLOW, 20)
        u2 = chip("signing a contract someone else wrote: collision resistance", RED, 20)
        allg = VGroup(g, imp, u1, u2).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.4)
        self.L(0, 0.3)
        for i in range(3):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(4, FadeIn(imp, shift=UP * 0.2))
        self.L(5, FadeIn(u1, shift=UP * 0.2))
        self.L(6, FadeIn(u2, shift=UP * 0.2))


# ---------------------------------------------------------------- generic costs
class Costs(Sec):
    SID = "costs"

    def body(self):
        t = title("What each attack costs (ideal n-bit hash)")
        self.add(t)
        hdr = VGroup(T("attack", 22, DIM), T("tries", 22, DIM), T("SHA-256 (n = 256)", 22, DIM))
        r1 = VGroup(T("preimage, second preimage", 24, FG), T("2^n", 26, BLUE, mono=True), T("2^256", 26, BLUE, mono=True))
        r2 = VGroup(T("collision", 24, FG), T("2^(n/2)", 26, RED, mono=True), T("2^128", 26, RED, mono=True))
        table = VGroup(hdr, r1, r2)
        for row in table:
            row[0].move_to([-3.6, 0, 0], aligned_edge=LEFT)
            row[1].move_to([1.2, 0, 0])
            row[2].move_to([4.4, 0, 0])
        hdr.shift(UP * 0.8)
        r2.shift(DOWN * 0.8)
        bday = T("23 people: P(two share a birthday) > 1/2", 24, YELLOW)
        pairs = T("k inputs -> about k^2 / 2 pairs, each colliding with probability 2^-n  =>  k ~ 2^(n/2)", 20, FG)
        lvl = chip("256-bit digest = 128-bit security against collisions", GREEN, 22)
        g = VGroup(table, bday, pairs, lvl).arrange(DOWN, buff=0.45)
        fit(g, t, buff=0.5)
        self.L(0, FadeIn(hdr))
        self.L(1, FadeIn(VGroup(r1[0], r1[1]), shift=RIGHT * 0.2))
        self.L(2, FadeIn(VGroup(r2[0], r2[1]), shift=RIGHT * 0.2))
        self.L(3, FadeIn(bday, shift=UP * 0.2))
        self.L(4, FadeIn(pairs, shift=UP * 0.2))
        self.L(5, FadeIn(r1[2]), FadeIn(r2[2]), FadeIn(lvl, shift=UP * 0.2))


# ---------------------------------------------------------------- birthday demo
BD_SRC = ["def h(i, n):   # SHA-256 of an 8-byte counter, first n bits only",
          "    d = hashlib.sha256(i.to_bytes(8, \"big\")).digest()",
          "    return int.from_bytes(d, \"big\") >> (256 - n)",
          " ",
          "def preimage(target, n):        # try until one matches",
          "    i = 0",
          "    while True:",
          "        i += 1",
          "        if h(i, n) == target: return i",
          " ",
          "def collision(n, start):        # stop at the first repeat",
          "    seen = {}",
          "    ...  # for each i: if h(i, n) in seen: return; else remember it"]
BD_RUN = ["$ python3 birthday.py 16 20 24",
          "bits  preimage tries        2^n  collision tries   2^(n/2)",
          "  16          27,912     65,536               94       256   (preimage 0.0 s)",
          "  20         288,486  1,048,576              852     1,024   (preimage 0.4 s)",
          "  24       1,409,102 16,777,216            5,076     4,096   (preimage 1.8 s)"]


class Birthday(Sec):
    SID = "birthday"

    def body(self):
        t = title("The birthday bound, live", "SHA-256 cut down to n bits")
        c = py(BD_SRC, 18, head="demo/birthday.py (excerpt, hand-written)")
        r = term(BD_RUN, 18, head=ENV)
        g = stack(c, r, buff=0.2)
        fit(g, t)
        reveal(r, 2)
        self.add(t)
        b = hl(VGroup(*c.lines[0:3]), BLUE)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[4:9]), BLUE)))
        self.L(2, swap(b, hl(VGroup(*c.lines[10:13]), RED)))
        self.L(3, FadeIn(r), show(r, 2, 5), swap(b, VGroup(hl(r.lines[2], RED), hl(r.lines[4], RED))))
        self.L(4, swap(b, hl(r.lines[4], BLUE)))
        self.L(5, FadeOut(b), Indicate(VGroup(*r.lines[2:5]), color=YELLOW))


# ---------------------------------------------------------------- broken hashes
class Broken(Sec):
    SID = "broken"

    def body(self):
        t = title("Broken = faster than the generic bound")
        self.add(t)
        rows = [("MD5", "128-bit", "collisions should cost 2^64", "2004: practical collisions (Wang et al.)", RED),
                ("MD5", "", "", "2008: chosen-prefix collision -> rogue CA certificate", RED),
                ("SHA-1", "160-bit", "collisions should cost 2^80", "2017: SHAttered, two PDFs, one digest", RED)]
        g = VGroup()
        for name, bits, gen, ev, c in rows:
            g.add(VGroup(chip(name, c, 22), T(bits, 20, DIM), T(gen, 20, DIM), T(ev, 20, FG)))
        for row in g:
            row[1].next_to(row[0], RIGHT, buff=0.3)
            row[2].next_to(row[1], RIGHT, buff=0.3)
            row[3].next_to(row[0], DOWN, buff=0.12, aligned_edge=LEFT).shift(RIGHT * 0.3)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        what = chip("what broke: collision resistance (preimages still hold in practice)", YELLOW, 20)
        use = chip("new work: SHA-256, SHA-512, SHA-3.  Never MD5 or SHA-1 for security.", GREEN, 20)
        allg = VGroup(g, what, use).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.5)
        self.L(0, 0.3)
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(what, shift=UP * 0.2))
        self.L(5, FadeIn(use, shift=UP * 0.2))


# ---------------------------------------------------------------- uses
class Uses(Sec):
    SID = "uses"

    def body(self):
        t = title("Where hashes are used")
        self.add(t)
        items = [("integrity", "with a digest from a trusted place (an HTTPS page, a signed list)", GREEN),
                 ("signatures", "sign H(document), not the document", BLUE),
                 ("content addressing", "Git object ids: SHA-1 + collision detection, now a SHA-256 mode", PURPLE),
                 ("building blocks", "HMAC, HKDF", YELLOW),
                 ("passwords: not alone", "fast = billions of guesses per second (crypto09)", RED)]
        g = VGroup()
        for a, d, c in items:
            g.add(VGroup(box(a, 4.0, 0.7, c, 22), T(d, 21, FG)).arrange(RIGHT, buff=0.35))
        g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        fit(g, t, buff=0.5)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- Merkle-Damgard picture
class Md(Sec):
    SID = "md"

    def body(self):
        t = title("The Merkle-Damgard construction")
        self.add(t)
        msg = VGroup(*[box(s, 2.3, 0.7, BLUE, 20) for s in ("block 1", "block 2", "block 3 + pad")]).arrange(RIGHT, buff=1.2)
        iv = box("IV", 1.2, 0.8, DIM, 22)
        fs = VGroup(*[box("f", 1.0, 1.0, YELLOW, 28) for _ in range(3)])
        dg = box("digest", 1.9, 0.8, GREEN, 22)
        chain = VGroup(iv, fs[0], fs[1], fs[2], dg).arrange(RIGHT, buff=0.95)
        for f, m in zip(fs, msg):
            m.next_to(f, UP, buff=0.8)
        fdef = chip("f: 256-bit chaining value + 512-bit block -> 256-bit chaining value", YELLOW, 20)
        thm = chip("f collision resistant + length in the padding  =>  H collision resistant", PURPLE, 20)
        pic = VGroup(msg, chain)
        g = VGroup(fdef, pic, thm).arrange(DOWN, buff=0.5)
        fit(g, t, buff=0.4)
        ins = VGroup(*[arrow(m, f, BLUE, how="down") for m, f in zip(msg, fs)])
        links = VGroup(arrow(iv, fs[0]), arrow(fs[0], fs[1]), arrow(fs[1], fs[2]), arrow(fs[2], dg, GREEN))
        self.L(0, FadeIn(fs[0]))
        self.L(1, FadeIn(fdef, shift=UP * 0.2), Indicate(fs[0], color=YELLOW))
        self.L(2, LaggedStart(*[FadeIn(m, shift=DOWN * 0.2) for m in msg], lag_ratio=0.3, run_time=1.2))
        self.L(3, FadeIn(iv), GrowArrow(links[0]))
        self.L(4, [FadeIn(fs[1]), FadeIn(fs[2])],
               LaggedStart(*[GrowArrow(a) for a in ins], GrowArrow(links[1]), GrowArrow(links[2]), lag_ratio=0.25, run_time=1.6))
        self.L(5, GrowArrow(links[3]), FadeIn(dg))
        self.L(6, FadeIn(thm, shift=UP * 0.2))


# ---------------------------------------------------------------- padding
class Padding(Sec):
    SID = "padding"

    def body(self):
        t = title("Padding", "FIPS 180-4, section 5.1.1")
        self.add(t)
        parts = VGroup(box("message", 3.4, 0.8, BLUE, 22), box("80", 1.0, 0.8, YELLOW, 22, sub="1 bit, then 0s"),
                       box("00 00 ... 00", 3.6, 0.8, DIM, 22), box("length in bits", 3.0, 0.8, GREEN, 22, sub="64-bit big endian"))
        parts.arrange(RIGHT, buff=0)
        brace = T("total: a multiple of 64 bytes (512 bits)", 20, DIM)
        ex = term(["$ python3 sha256.py 'abc'",
                   "message      : 3 bytes",
                   "padding      : 61 bytes = 80, 52 x 00, length 0000000000000018 (24 bits)",
                   "blocks       : 1 x 64 bytes",
                   "$ python3 sha256.py 'pay 100 EUR to alice, and this line is long enough for two blocks'",
                   "message      : 65 bytes",
                   "padding      : 63 bytes = 80, 54 x 00, length 0000000000000208 (520 bits)",
                   "blocks       : 2 x 64 bytes"], 19, head=ENV + "  # shortened")
        g = VGroup(VGroup(parts, brace).arrange(DOWN, buff=0.2), ex).arrange(DOWN, buff=0.5)
        fit(g, t, buff=0.4)
        reveal(ex, 0)
        self.L(0, FadeIn(parts[0]), FadeIn(brace))
        self.L(1, FadeIn(parts[1], shift=LEFT * 0.2))
        self.L(2, FadeIn(parts[2], shift=LEFT * 0.2))
        self.L(3, FadeIn(parts[3], shift=LEFT * 0.2))
        b = hl(ex.lines[2], YELLOW)
        self.L(4, FadeIn(ex), show(ex, 0, 4), Create(b))
        self.L(5, show(ex, 4, 8), swap(b, hl(ex.lines[6], YELLOW)))


# ---------------------------------------------------------------- compression function
class Compress(Sec):
    SID = "compress"

    def body(self):
        t = title("Inside the compression function")
        self.add(t)
        st = VGroup(*[box(c, 0.85, 0.75, YELLOW, 24) for c in "abcdefgh"]).arrange(RIGHT, buff=0)
        stl = T("state: eight 32-bit words", 20, DIM)
        sched = chip("16 block words -> schedule of 64 words (shifts, rotations, additions)", BLUE, 20)
        rounds = chip("64 rounds: + schedule word + constant K[t], rotations, Ch (choose), Maj (majority)", PURPLE, 20)
        consts = chip("K: cube roots of the first 64 primes;  IV: square roots of the first 8", DIM, 20)
        ff = chip("feed-forward: add the input chaining value back, word by word", GREEN, 20)
        hw = chip("all 32-bit add, rotate, logic: fast; SHA extensions on x86 and ARM", YELLOW, 20)
        g = VGroup(VGroup(stl, st).arrange(DOWN, buff=0.15), sched, rounds, consts, ff, hw).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.4)
        self.L(0, FadeIn(g[0], shift=UP * 0.2))
        self.L(1, FadeIn(sched, shift=UP * 0.2))
        self.L(2, FadeIn(rounds, shift=UP * 0.2), LaggedStart(*[Indicate(s, color=PURPLE) for s in st], lag_ratio=0.1, run_time=1.2))
        self.L(3, FadeIn(consts, shift=UP * 0.2))
        self.L(4, FadeIn(ff, shift=UP * 0.2))
        self.L(5, FadeIn(hw, shift=UP * 0.2))


# ---------------------------------------------------------------- the Python code
CODE = ["def pad(msg_len):",
        "    zeros = (55 - msg_len) % 64",
        "    return b\"\\x80\" + b\"\\x00\" * zeros + struct.pack(\">Q\", msg_len * 8)",
        " ",
        "def compress(h, block):",
        "    w = list(struct.unpack(\">16I\", block))",
        "    ...                      # expand w to 64 words",
        "    a, b, c, d, e, f, g, hh = h",
        "    for t in range(64): ...  # one round per schedule word",
        "    return [(x + y) & M32 for x, y in zip(h, [a, b, c, d, e, f, g, hh])]",
        " ",
        "def sha256(msg, h=None, prefix_len=0, trace=False):",
        "    h = list(IV if h is None else h)",
        "    data = msg + pad(prefix_len + len(msg))",
        "    for i in range(0, len(data), 64):",
        "        h = compress(h, data[i:i + 64])",
        "    return struct.pack(\">8I\", *h)"]


class Code(Sec):
    SID = "code"

    def body(self):
        t = title("SHA-256 in 60 lines of Python")
        c = py(CODE, 19, head="demo/sha256.py (excerpt, hand-written, teaching only)")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:3]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:10]), PURPLE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[11:17]), GREEN)))
        self.L(4, swap(b, hl(VGroup(c.lines[11], c.lines[12], c.lines[13]), RED)))
        self.L(5, Indicate(c.lines[11], color=RED))


# ---------------------------------------------------------------- run it
RUN = ["$ python3 sha256.py 'abc'",
       "chain 0 (IV) : 6a09e667 bb67ae85 3c6ef372 a54ff53a 510e527f 9b05688c 1f83d9ab 5be0cd19",
       "chain 1      : ba7816bf 8f01cfea 414140de 5dae2223 b00361a3 96177a9c b410ff61 f20015ad",
       "digest       : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
       "hashlib      : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
       "$ python3 sha256.py 'pay 100 EUR to alice, and this line is long enough for two blocks'",
       "chain 0 (IV) : 6a09e667 bb67ae85 3c6ef372 a54ff53a 510e527f 9b05688c 1f83d9ab 5be0cd19",
       "chain 1      : 512a3655 60bc7a31 4b8c1ab6 de4b266e 76e06ca3 c2b49968 e0136718 ec52d1a1",
       "chain 2      : cf765b05 9f2d66ae 866a1679 ca318364 79405a88 bcd71928 71d6ccd2 f0cbb559",
       "digest       : cf765b059f2d66ae866a1679ca31836479405a88bcd7192871d6ccd2f0cbb559",
       "hashlib      : cf765b059f2d66ae866a1679ca31836479405a88bcd7192871d6ccd2f0cbb559"]


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Chaining values, printed")
        r = term(RUN, 18, head=ENV + "  # padding lines omitted")
        n = chip("digest = the full internal state after the last block", RED, 22)
        g = VGroup(r, n).arrange(DOWN, buff=0.3)
        fit(g, t)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        self.L(1, show(r, 1, 2))
        b = hl(VGroup(*r.lines[2:5]), GREEN)
        self.L(2, show(r, 2, 5), Create(b))
        self.L(3, show(r, 5, 11), swap(b, hl(VGroup(r.lines[8], r.lines[9]), GREEN)))
        self.L(4, FadeIn(n, shift=UP * 0.2), swap(b, hl(VGroup(r.lines[8], r.lines[9]), RED)))
        self.L(5, Indicate(n, color=RED))


# ---------------------------------------------------------------- length extension idea
class LenExtIdea(Sec):
    SID = "lenext_idea"

    def body(self):
        t = title("Length extension")
        self.add(t)
        tagdef = chip("naive MAC:  tag = SHA-256(secret || message)", BLUE, 24)
        srv = VGroup(box("secret", 2.0, 0.8, RED, 22), box("message", 2.4, 0.8, BLUE, 22),
                     box("glue (padding)", 2.6, 0.8, DIM, 22)).arrange(RIGHT, buff=0)
        tg = box("tag = state", 2.4, 0.8, GREEN, 22)
        ext = box("extra text", 2.4, 0.8, PURPLE, 22)
        ftag = box("forged tag", 2.4, 0.8, YELLOW, 22)
        row1 = VGroup(srv, tg).arrange(RIGHT, buff=0.8)
        row2 = VGroup(ext, ftag).arrange(RIGHT, buff=0.8)
        row2.next_to(row1, DOWN, buff=1.0).align_to(tg, RIGHT)
        forged = T("forged message = message || glue || extra text", 24, FG)
        need = chip("needed: the secret's LENGTH only (try 1, 2, 3, ...)", RED, 20)
        g = VGroup(tagdef, VGroup(row1, row2), forged, need).arrange(DOWN, buff=0.45)
        fit(g, t, buff=0.4)
        a1 = arrow(srv, tg)
        a2 = arrow(tg, ftag, how="down")
        a3 = arrow(ext, ftag)
        self.L(0, 0.3)
        self.L(1, FadeIn(tagdef, shift=UP * 0.2))
        self.L(2, FadeIn(srv), GrowArrow(a1), FadeIn(tg))
        self.L(3, FadeIn(ext), GrowArrow(a3), GrowArrow(a2), FadeIn(ftag))
        self.L(4, FadeIn(forged, shift=UP * 0.2), Indicate(srv[2], color=YELLOW))
        self.L(5, FadeIn(need, shift=UP * 0.2))


# ---------------------------------------------------------------- the attack code
LE = ["SECRET = b\"k3y-only-the-server-knows\"   # demo value; 25 bytes",
      "def naive_tag(msg): return hashlib.sha256(SECRET + msg).hexdigest()",
      "def hmac_tag(msg):  return hmac.new(SECRET, msg, hashlib.sha256).hexdigest()",
      " ",
      "msg = b\"to=alice&amount=100\"           # what the attacker sees",
      "tag = naive_tag(msg)",
      " ",
      "extra = b\"&to=mallory&amount=1000000\"",
      "key_len = len(SECRET)    # in practice: try 1, 2, 3, ... until accepted",
      "glue = pad(key_len + len(msg))",
      "state = list(struct.unpack(\">8I\", bytes.fromhex(tag)))",
      "forged_tag = sha256(extra, h=state,",
      "                    prefix_len=key_len + len(msg) + len(glue)).hex()",
      "forged_msg = msg + glue + extra"]


class LenExtCode(Sec):
    SID = "lenext_code"

    def body(self):
        t = title("The forgery", "demo/length_ext.py")
        c = py(LE, 19, head="demo/length_ext.py (excerpt, hand-written)")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:3]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:6]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[8:11]), YELLOW)))
        self.L(4, swap(b, hl(VGroup(c.lines[7], c.lines[11], c.lines[12]), PURPLE)))
        self.L(5, swap(b, hl(c.lines[13], RED)))


# ---------------------------------------------------------------- the attack run
LR = ["$ python3 length_ext.py",
      "observed message : to=alice&amount=100",
      "observed tag     : cfceedfbdd51126888231657932a6d7139197cd2b45be1a3fe2efa0cd2ad4077",
      "glue padding     : 8000000000000000000000000000000000000160  (20 bytes)",
      "forged message   : b'to=alice&amount=100\\x80\\x00\\x00 ... \\x00\\x01`&to=mallory&amount=1000000'",
      "forged tag       : 8386cca205981c26b4c6053fb16dcba3c7627acbe61614d452867e195a324dda",
      "naive server     : ACCEPTED",
      "HMAC server      : rejected"]


class LenExtRun(Sec):
    SID = "lenext_run"

    def body(self):
        t = title("ACCEPTED")
        r = term(LR, 19, head=ENV + "  # zero bytes shortened")
        calc = T("0x160 = 352 bits = 44 bytes = 25 (secret) + 19 (message)", 22, YELLOW, mono=True)
        g = VGroup(r, calc).arrange(DOWN, buff=0.4)
        fit(g, t)
        reveal(r, 3)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(r.lines[3], YELLOW)
        self.L(1, show(r, 3, 4), Create(b), FadeIn(calc, shift=UP * 0.2))
        self.L(2, show(r, 4, 6), swap(b, hl(r.lines[4], PURPLE)))
        self.L(3, show(r, 6, 7), swap(b, hl(r.lines[6], RED)))
        self.L(4, Indicate(r.lines[4], color=RED))
        self.L(5, show(r, 7, 8), swap(b, hl(r.lines[7], GREEN)))


# ---------------------------------------------------------------- defenses
class Defenses(Sec):
    SID = "defenses"

    def body(self):
        t = title("Defenses")
        self.add(t)
        hm = chip("HMAC (RFC 2104):  H( (K xor opad) || H( (K xor ipad) || m ) )", GREEN, 22)
        inner = T("inner hash: key + message    outer hash: key + inner digest", 22, FG)
        why = T("extending the inner hash is useless: the outer hash needs the key", 22, FG)
        sp = chip("SHA-3 (FIPS 202): a sponge, never outputs its whole state", BLUE, 22)
        tr = term(["$ openssl dgst -sha3-256 order.txt",
                   "SHA3-256(order.txt)= af459d9d797f014fae2b45547d6a65cc4a3ea5c4b97664e61208c95af1d76451",
                   "$ openssl dgst -sha512-256 order.txt",
                   "SHA2-512/256(order.txt)= 4423a0f9ecb272d0c4d1acfac8c1c6749ede76a09f859067286f59c005be69b2"],
                  18, head=ENV)
        rule = chip("do not invent MACs from hashes: HMAC, or an AEAD mode", RED, 22)
        g = VGroup(hm, inner, why, sp, tr, rule).arrange(DOWN, buff=0.28)
        fit(g, t, buff=0.4)
        self.L(0, FadeIn(hm, shift=UP * 0.2))
        self.L(1, FadeIn(inner, shift=UP * 0.2))
        self.L(2, FadeIn(why, shift=UP * 0.2))
        self.L(3, FadeIn(sp, shift=UP * 0.2))
        self.L(4, FadeIn(tr, shift=UP * 0.2))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        g = rows_list([("a hash as a MAC", "no key: anyone recomputes it"),
                       ("SHA-256(secret || message) as a MAC", "length extension: use HMAC"),
                       ("MD5 or SHA-1 where collisions matter", "signatures, certificates: SHA-256 or better"),
                       ("a digest from the same place as the file", "get it from a trusted channel"),
                       ("fast hashes for passwords", "slow, salted KDFs (crypto09)")])
        fit(g, t, buff=0.4)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        self.add(t)
        items = [("any input -> fixed digest; deterministic, public, keyless, avalanche", BLUE),
                 ("preimage 2^n, second preimage 2^n, collision 2^(n/2)", YELLOW),
                 ("SHA-256: Merkle-Damgard, length padding, digest = final state", PURPLE),
                 ("SHA-256(secret || msg) is forgeable: use HMAC", RED)]
        g = VGroup(*[chip(s, c, 22) for s, c in items]).arrange(DOWN, buff=0.3)
        nxt = T("Next in this track: symmetric encryption, AES and its modes  (crypto03)", 24, FG)
        allg = VGroup(g, nxt).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.4)
        self.L(0, 0.2)
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
