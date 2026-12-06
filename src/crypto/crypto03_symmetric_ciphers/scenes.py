"""crypto03 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12). Shortened output says so
in the panel head. The padlock images in assets/ are written by demo/run.sh."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, Group, GrowArrow, GrowFromEdge,
    ImageMobject, Indicate, LaggedStart, Line, Transform, VGroup, Write,
)
from manim import RESAMPLING_ALGORITHMS

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12)"
ENVK = "bash  (K, IV, CTR = public test values from NIST SP 800-38A)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, centred under it."""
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


def show(tm, a, b, **kw):
    return VGroup(*tm.lines[a:b]).animate(**kw).set_opacity(1)


def py(lines, size=20, head=None, **kw):
    return code(lines, size, head=head, language="python", **kw)


def img(name, h=3.0, label=None, color=FG):
    im = ImageMobject(f"assets/{name}.png")
    try:
        im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    except Exception:  # noqa: BLE001
        pass
    im.set_height(h)
    g = Group(im)
    if label:
        g.add(T(label, 22, color).next_to(im, DOWN, buff=0.15))
    return g


def bullets(items, size=24, color=FG, mark=BLUE):
    g = VGroup()
    for s in items:
        row = VGroup(T("•", size, mark), T(s, size, color))
        row.arrange(RIGHT, buff=0.2, aligned_edge=UP)
        g.add(row)
    return g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)


def hexgrid(hexstr, size=20, w=0.75, h=0.55, color=BLUE):
    """4x4 AES state, column-major: byte i goes to row i%4, column i//4."""
    b = [hexstr[i:i + 2] for i in range(0, 32, 2)]
    g = VGroup()
    for r in range(4):
        for c in range(4):
            g.add(cells([b[r + 4 * c]], w, h, color, size)[0])
    g.arrange_in_grid(rows=4, cols=4, buff=0)
    return g


def regrid(grid, hexstr, size=20, w=0.75, h=0.55, color=BLUE):
    new = hexgrid(hexstr, size, w, h, color).move_to(grid)
    new.scale_to_fit_width(grid.width)
    return new


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  03", 20, BLUE, weight="BOLD")
        big = T("Symmetric encryption", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        prev = VGroup(chip("crypto01: tampering went unnoticed", DIM, 20),
                      chip("crypto02: hash functions", DIM, 20)).arrange(RIGHT, buff=0.3)
        key = chip("one shared secret key", YELLOW, 24)
        aes = chip("AES from scratch  vs  FIPS 197 test vector", GREEN, 22)
        modes = VGroup(*[chip(s, c, 22) for s, c in (("ECB", RED), ("CBC", BLUE), ("CTR", PURPLE))])
        modes.arrange(RIGHT, buff=0.4)
        env = T("small VPS  ·  Ubuntu 24.04  ·  OpenSSL 3.0.13  ·  Python 3.12  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, prev, key, aes, modes, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(prev))
        self.L(1, FadeIn(key, shift=UP * 0.2))
        self.L(2, FadeIn(aes, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in modes], lag_ratio=0.3, run_time=1.4))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- symmetric
class Symmetric(Sec):
    SID = "symmetric"

    def body(self):
        t = title("Symmetric encryption", "the same key on both sides")
        self.add(t)
        p = box("plaintext", 2.6, 1.0, FG, 24)
        e = box("Encrypt", 2.4, 1.0, BLUE, 26)
        c = box("ciphertext", 2.6, 1.0, PURPLE, 24)
        d = box("Decrypt", 2.4, 1.0, BLUE, 26)
        p2 = box("plaintext", 2.6, 1.0, GREEN, 24)
        top = VGroup(p, e, c).arrange(RIGHT, buff=0.9)
        bot = VGroup(p2, d).arrange(RIGHT, buff=0.9)
        k1 = chip("key K", YELLOW, 22)
        k2 = chip("key K", YELLOW, 22)
        brute = chip("128-bit key: 2^128 possible keys", GREEN, 22)
        goal = chip("goal: confidentiality (only the length leaks)", PURPLE, 22)
        g = VGroup(top, bot, VGroup(brute, goal).arrange(DOWN, buff=0.25)).arrange(DOWN, buff=1.0)
        bot.align_to(top, RIGHT)
        d.align_to(c, LEFT)
        fit(g, t, buff=0.9)
        k1.next_to(e, UP, buff=0.25)
        k2.next_to(d, RIGHT, buff=0.35)
        a1, a2 = arrow(p, e), arrow(e, c)
        a3 = arrow(c, d, how="down")
        a4 = arrow(d, p2)
        self.L(0, FadeIn(p), FadeIn(k1), [GrowArrow(a1), FadeIn(e)], [GrowArrow(a2), FadeIn(c)])
        self.L(1, [GrowArrow(a3), FadeIn(d)], [GrowArrow(a4), FadeIn(p2)])
        self.L(2, FadeIn(k2), [Indicate(k1, color=YELLOW), Indicate(k2, color=YELLOW)])
        self.L(3, FadeIn(brute, shift=UP * 0.2))
        self.L(4, FadeIn(goal, shift=UP * 0.2))


# ---------------------------------------------------------------- block cipher
class BlockCipher(Sec):
    SID = "blockcipher"

    def body(self):
        t = title("A block cipher", "one fixed-size block in, one block out")
        self.add(t)
        inp = cells(["00", "11", "22", "33", "44", "55", "66", "77", "88", "99", "aa", "bb", "cc", "dd", "ee", "ff"], 0.62, 0.5, BLUE, 18)
        e = box("AES  (key K)", 3.4, 0.9, YELLOW, 24)
        out = cells(["69", "c4", "e0", "d8", "6a", "7b", "04", "30", "d8", "cd", "b7", "80", "70", "b4", "c5", "5a"], 0.62, 0.5, PURPLE, 18)
        lab = T("16 bytes = 128 bits", 22, DIM)
        perm = chip("fixed K: a permutation, every block maps to exactly one block", GREEN, 20)
        prp = chip("without K: indistinguishable from a random permutation", PURPLE, 20)
        alone = chip("but only ONE block: messages need a mode", RED, 20)
        col = VGroup(inp, e, out, lab, perm, prp, alone).arrange(DOWN, buff=0.3)
        fit(col, t, buff=0.4)
        a1 = arrow(inp, e, how="down")
        a2 = arrow(e, out, how="down")
        self.L(0, FadeIn(inp), GrowArrow(a1), FadeIn(e), GrowArrow(a2), FadeIn(out))
        self.L(1, FadeIn(lab), [Indicate(inp, color=BLUE), Indicate(out, color=PURPLE)])
        self.L(2, FadeIn(perm, shift=UP * 0.2))
        self.L(3, FadeIn(prp, shift=UP * 0.2))
        self.L(4, FadeIn(alone, shift=UP * 0.2))


# ---------------------------------------------------------------- AES facts
class Aes(Sec):
    SID = "aes"

    def body(self):
        t = title("AES: the Advanced Encryption Standard")
        self.add(t)
        hist = VGroup(
            chip("1997-2000: open NIST competition", BLUE, 22),
            chip("winner: Rijndael (Joan Daemen, Vincent Rijmen)", YELLOW, 22),
            chip("FIPS 197, published 2001", GREEN, 22),
        ).arrange(DOWN, buff=0.25)
        head = VGroup(T("variant", 22, DIM), T("block", 22, DIM), T("key", 22, DIM), T("rounds", 22, DIM))
        rows = [("AES-128", "128 bits", "128 bits", "10"),
                ("AES-192", "128 bits", "192 bits", "12"),
                ("AES-256", "128 bits", "256 bits", "14")]
        tab = VGroup(head, *[VGroup(*[T(x, 24, FG, mono=True) for x in r]) for r in rows])
        for row in tab:
            for i, m in enumerate(row):
                m.move_to([i * 2.8, 0, 0])
        tab.arrange(DOWN, buff=0.25)
        for row in tab:
            for i, m in enumerate(row):
                m.set_x(-4.2 + i * 2.8)
        g = VGroup(hist, tab).arrange(DOWN, buff=0.6)
        fit(g, t, buff=0.5)
        blk = VGroup(*[r[1] for r in tab[1:]])
        keys = VGroup(*[r[2] for r in tab[1:]])
        rnd = VGroup(*[r[3] for r in tab[1:]])
        self.L(0, FadeIn(hist[0], shift=UP * 0.2))
        self.L(1, FadeIn(hist[1], shift=UP * 0.2))
        self.L(2, FadeIn(hist[2], shift=UP * 0.2))
        self.L(3, FadeIn(head), FadeIn(VGroup(*[r[0] for r in tab[1:]]), blk, keys))
        b = hl(rnd, YELLOW)
        self.L(4, FadeIn(rnd), Create(b))


# ---------------------------------------------------------------- one round
class Round(Sec):
    SID = "round"

    def body(self):
        t = title("One AES round", "round 1 of the FIPS 197 C.1 example")
        self.add(t)
        grid = hexgrid("00102030405060708090a0b0c0d0e0f0", 22, 0.9, 0.65)
        lab = T("state (filled column by column)", 20, DIM)
        steps = VGroup(*[chip(s, c, 22) for s, c in (
            ("1  SubBytes: S-box on every byte  (confusion)", YELLOW),
            ("2  ShiftRows: row r rotates left by r", BLUE),
            ("3  MixColumns: each column times a fixed matrix", PURPLE),
            ("4  AddRoundKey: XOR with round key 1", GREEN))])
        for s in steps:
            s[1].align_to(s[0], LEFT).shift(RIGHT * 0.25)
        steps.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        left = VGroup(grid, lab).arrange(DOWN, buff=0.2)
        row = VGroup(left, steps).arrange(RIGHT, buff=0.7)
        diff = chip("ShiftRows + MixColumns = diffusion: 2 rounds, every byte depends on every byte", DIM, 18)
        extra = chip("plus an initial AddRoundKey; round 10 has no MixColumns: 11 round keys", RED, 18)
        g = VGroup(row, diff, extra).arrange(DOWN, buff=0.35)
        fit(g, t, buff=0.4)
        s1 = regrid(grid, "63cab7040953d051cd60e0e7ba70e18c", 22, 0.9, 0.65, YELLOW)
        s2 = regrid(grid, "6353e08c0960e104cd70b751bacad0e7", 22, 0.9, 0.65, BLUE)
        s3 = regrid(grid, "5f72641557f5bc92f7be3b291db9f91a", 22, 0.9, 0.65, PURPLE)
        s4 = regrid(grid, "89d810e8855ace682d1843d8cb128fe4", 22, 0.9, 0.65, GREEN)
        self.L(0, FadeIn(grid), FadeIn(lab))
        self.L(1, FadeIn(steps[0], shift=LEFT * 0.2), Transform(grid, s1))
        self.L(2, FadeIn(steps[1], shift=LEFT * 0.2), Transform(grid, s2))
        self.L(3, FadeIn(steps[2], shift=LEFT * 0.2), Transform(grid, s3))
        self.L(4, FadeIn(steps[3], shift=LEFT * 0.2), Transform(grid, s4))
        self.L(5, FadeIn(diff, shift=UP * 0.2))
        self.L(6, FadeIn(extra, shift=UP * 0.2))


# ---------------------------------------------------------------- S-box
SBOX_CODE = [
    "def make_sbox():",
    "    box = []",
    "    for x in range(256):",
    "        # multiplicative inverse in GF(2^8)",
    "        inv = next((y for y in range(1, 256)",
    "                    if gmul(x, y) == 1), 0)",
    "        s = inv          # affine map:",
    "        for i in range(1, 5):",
    "            s ^= rotl8(inv, i)",
    "        box.append(s ^ 0x63)",
    "    return box",
]


class Sbox(Sec):
    SID = "sbox"

    def body(self):
        t = title("The S-box is computed, not random")
        self.add(t)
        c = py(SBOX_CODE, 22, head="demo/aes.py  (simplified: rotl8 written inline there)")
        field = chip("a byte = an element of GF(2^8), mod x^8+x^4+x^3+x+1", BLUE, 20)
        r = term(["$ python3 aes.py 000102...0f 00112233...ff   # shortened",
                  "S-box[0x00]=63 S-box[0x53]=ed"], 20, head=ENV)
        fips = chip("FIPS 197 example: S-box(53) = ed", GREEN, 20)
        right = VGroup(field, r, fips).arrange(DOWN, buff=0.35)
        g = VGroup(c, right).arrange(RIGHT, buff=0.4)
        fit(g, t, buff=0.4)
        reveal(c, 0)
        self.add(c)
        self.L(0, show(c, 0, 3))
        self.L(1, FadeIn(field, shift=UP * 0.2))
        self.L(2, show(c, 3, 11, run_time=1.5))
        self.L(3, FadeIn(r), FadeIn(fips, shift=UP * 0.2))


# ---------------------------------------------------------------- the code
AES_CODE = [
    "def key_expansion(key):    # 16 bytes -> 11 round keys",
    "    ...  # RotWord, SubWord, XOR round constant",
    " ",
    "def encrypt_block(key, block, trace=False):",
    "    rk = key_expansion(key)",
    "    s = add_round_key(list(block), rk[0])",
    "    for r in range(1, 11):",
    "        if trace:",
    "            print(f\"round[{r:2}].start  {bytes(s).hex()}\")",
    "        s = shift_rows(sub_bytes(s))",
    "        if r != 10:        # the last round has no MixColumns",
    "            s = mix_columns(s)",
    "        s = add_round_key(s, rk[r])",
    "    return bytes(s)",
]


class Code(Sec):
    SID = "code"

    def body(self):
        t = title("AES-128 in Python", "teaching code: slow, not constant time")
        self.add(t)
        c = py(AES_CODE, 22, head="demo/aes.py  (excerpt, key expansion shortened)")
        fit(c, t, buff=0.35)
        L = c.lines
        b1 = hl(VGroup(L[0], L[1]), YELLOW)
        b2 = hl(VGroup(L[5], L[6]), BLUE)
        b3 = hl(VGroup(L[9], L[12]), GREEN)
        b4 = hl(VGroup(L[10], L[11]), RED)
        b5 = hl(VGroup(L[7], L[8]), PURPLE)
        self.L(0, FadeIn(c))
        self.L(1, Create(b1))
        self.L(2, FadeOut(b1), Create(b2))
        self.L(3, FadeOut(b2), Create(b3))
        self.L(4, FadeOut(b3), Create(b4))
        self.L(5, FadeOut(b4), Create(b5))


# ---------------------------------------------------------------- run
RUN = ["$ python3 aes.py 000102030405060708090a0b0c0d0e0f \\",
       "                 00112233445566778899aabbccddeeff",
       "key     000102030405060708090a0b0c0d0e0f",
       "input   00112233445566778899aabbccddeeff",
       "round[ 1].start  00102030405060708090a0b0c0d0e0f0",
       "round[ 2].start  89d810e8855ace682d1843d8cb128fe4",
       "round[ 3].start  4915598f55e5d7a0daca94fa1f0a63f7",
       "...",
       "round[10].start  bd6e7c3df2b5779e0b61216e8b10b689",
       "output  69c4e0d86a7b0430d8cdb78070b4c55a",
       "$ printf '00112233...eeff' | xxd -r -p | openssl enc \\",
       "    -aes-128-ecb -K 000102...0f -nopad | xxd -p",
       "69c4e0d86a7b0430d8cdb78070b4c55a"]


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Check against FIPS 197, appendix C.1")
        self.add(t)
        r = term(RUN, 20, head=ENV + "  # shortened")
        fips = chip("FIPS 197 C.1 output: 69c4e0d86a7b0430d8cdb78070b4c55a", GREEN, 20)
        g = VGroup(r, fips).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, show(r, 0, 2))
        self.L(1, show(r, 2, 4))
        self.L(2, show(r, 4, 9, run_time=2))
        b = hl(L[9], GREEN)
        self.L(3, show(r, 9, 10), FadeIn(fips), Create(b))
        b2 = hl(L[12], GREEN)
        self.L(4, show(r, 10, 13), Create(b2))


# ---------------------------------------------------------------- modes
class Modes(Sec):
    SID = "modes"

    def body(self):
        t = title("Modes of operation", "a block cipher -> a cipher for any length")
        self.add(t)
        msg = cells(["P1", "P2", "P3", "P4", "P5"], 1.3, 0.8, FG, 24)
        q = T("how do we combine AES with blocks P1 ... Pn?", 24, DIM)
        modes = VGroup(*[chip(s, c, 24) for s, c in (("ECB", RED), ("CBC", BLUE), ("CFB", DIM), ("OFB", DIM), ("CTR", PURPLE))])
        modes.arrange(RIGHT, buff=0.35)
        src = T("NIST SP 800-38A (2001)", 20, DIM)
        key = term(["K  = 2b7e151628aed2a6abf7158809cf4f3c   # public test key",
                    "IV = 000102030405060708090a0b0c0d0e0f",
                    "CTR = f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff"], 20, head="SP 800-38A test values: never use them for real data")
        g = VGroup(VGroup(msg, q).arrange(DOWN, buff=0.25), VGroup(modes, src).arrange(DOWN, buff=0.2), key).arrange(DOWN, buff=0.5)
        fit(g, t, buff=0.4)
        self.L(0, FadeIn(msg), FadeIn(q))
        self.L(1, LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in modes], lag_ratio=0.2, run_time=1.4), FadeIn(src))
        self.L(2, FadeIn(key))


# ---------------------------------------------------------------- ECB
ECB = ["$ xxd -c 16 blocks.txt",
       "00000000: 4154 5441 434b 2041 5420 4441 574e 2121  ATTACK AT DAWN!!",
       "00000010: 4154 5441 434b 2041 5420 4441 574e 2121  ATTACK AT DAWN!!",
       "00000020: 5245 5452 4541 5420 4154 204e 4f4f 4e21  RETREAT AT NOON!",
       "$ openssl enc -aes-128-ecb -K $K -nopad -in blocks.txt | xxd -c 16 -p",
       "541ff0c92b9251ae06c624c4a8ab2a85",
       "541ff0c92b9251ae06c624c4a8ab2a85",
       "806c4044830798bf4226d7a3cccdc951"]


def mode_diagram(kind, n=3):
    """Small block diagram: P_i on top, cipher boxes, C_i below."""
    g = VGroup()
    ps = VGroup(*[box(f"P{i + 1}", 1.2, 0.6, FG, 22) for i in range(n)]).arrange(RIGHT, buff=1.3)
    es = VGroup(*[box("E_K", 1.2, 0.7, YELLOW, 22) for _ in range(n)])
    cs = VGroup(*[box(f"C{i + 1}", 1.2, 0.6, PURPLE, 22) for i in range(n)])
    for p, e, c in zip(ps, es, cs):
        e.next_to(p, DOWN, buff=0.55)
        c.next_to(e, DOWN, buff=0.55)
    g.add(ps, es, cs)
    return g


class Ecb(Sec):
    SID = "ecb"

    def body(self):
        t = title("ECB: electronic codebook")
        self.add(t)
        d = mode_diagram("ecb")
        ps, es, cs = d
        arrs = VGroup()
        for p, e, c in zip(ps, es, cs):
            arrs.add(arrow(p, e, how="down"), arrow(e, c, how="down"))
        diag = VGroup(d, arrs)
        r = term(ECB, 20, head=ENVK)
        det = chip("deterministic: same block -> same ciphertext", RED, 20)
        g = VGroup(VGroup(diag, det).arrange(DOWN, buff=0.3), r).arrange(RIGHT, buff=0.5)
        fit(g, t, buff=0.4)
        # rebuild arrows after fitting (scaled with the group, but keep handles)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, FadeIn(ps), FadeIn(es), FadeIn(cs), FadeIn(arrs))
        self.L(1, LaggedStart(*[Indicate(e, color=YELLOW) for e in es], lag_ratio=0.2, run_time=1.2))
        self.L(2, FadeIn(det, shift=UP * 0.2))
        self.L(3, show(r, 0, 4))
        b = hl(VGroup(L[6], L[7]), RED)
        self.L(4, show(r, 4, 8), Create(b))
        self.L(5, Indicate(VGroup(L[6], L[7]), color=RED))


# ---------------------------------------------------------------- penguin
class Penguin(Sec):
    SID = "penguin"

    def body(self):
        t = title("The ECB picture", "192 x 128 gray pixels, 1 byte each, drawn for this demo")
        self.add(t)
        a = img("lock_raw", 3.4, "plaintext pixels", FG)
        b = img("lock_ecb", 3.4, "AES-128-ECB", RED)
        pics = Group(a, b).arrange(RIGHT, buff=0.8)
        r = term(["$ python3 img.py blocks lock.raw",
                  "lock.raw: 1536 blocks, 44 distinct",
                  "$ python3 img.py blocks lock.ecb",
                  "lock.ecb: 1536 blocks, 44 distinct"], 20, head=ENVK)
        note = chip("the classic demo uses the Linux penguin; any image works", DIM, 18)
        g = Group(pics, r, note).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.3)
        reveal(r, 0)
        self.add(r)
        self.L(0, FadeIn(a))
        self.L(1, show(r, 0, 2))
        self.L(2, FadeIn(b[1]))
        self.L(3, FadeIn(b[0], run_time=1.5))
        self.L(4, show(r, 2, 4))
        self.L(5, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- CBC
class Cbc(Sec):
    SID = "cbc"

    def body(self):
        t = title("CBC: cipher block chaining")
        self.add(t)
        ps = VGroup(*[box(f"P{i + 1}", 1.1, 0.55, FG, 20) for i in range(3)]).arrange(RIGHT, buff=1.4)
        xs = VGroup(*[box("XOR", 0.9, 0.5, BLUE, 16) for _ in range(3)])
        es = VGroup(*[box("E_K", 1.1, 0.6, YELLOW, 20) for _ in range(3)])
        cs = VGroup(*[box(f"C{i + 1}", 1.1, 0.55, PURPLE, 20) for i in range(3)])
        for p, x, e, c in zip(ps, xs, es, cs):
            x.next_to(p, DOWN, buff=0.35)
            e.next_to(x, DOWN, buff=0.35)
            c.next_to(e, DOWN, buff=0.35)
        iv = box("IV", 1.0, 0.55, GREEN, 20).next_to(xs[0], LEFT, buff=0.9)
        formula = T("C_i = E_K(P_i XOR C_i-1),   C_0 = IV", 22, FG, mono=True)
        dec = T("P_i = D_K(C_i) XOR C_i-1", 22, DIM, mono=True)
        diag = VGroup(ps, xs, es, cs, iv)
        a = img("lock_raw", 2.4, "plaintext", FG)
        b = img("lock_cbc", 2.4, "AES-128-CBC: 1536 distinct", BLUE)
        pics = Group(a, b).arrange(DOWN, buff=0.25)
        left = VGroup(diag, formula, dec).arrange(DOWN, buff=0.3)
        seq = chip("encrypt: sequential  ·  decrypt: parallel", DIM, 18)
        ivr = chip("IV: fresh and unpredictable per message", RED, 18)
        left.add(seq, ivr)
        seq.next_to(dec, DOWN, buff=0.25)
        ivr.next_to(seq, DOWN, buff=0.2)
        g = Group(left, pics).arrange(RIGHT, buff=0.5)
        fit(g, t, buff=0.3)
        down = VGroup()
        for p, x, e, c in zip(ps, xs, es, cs):
            down.add(arrow(p, x, how="down"), arrow(x, e, how="down"), arrow(e, c, how="down"))
        chain = VGroup()
        for i in range(2):
            chain.add(arrow(cs[i], xs[i + 1], color=PURPLE, how="right"))
        aiv = arrow(iv, xs[0], color=GREEN, how="right")
        self.L(0, FadeIn(ps), FadeIn(es), FadeIn(cs))
        self.L(1, FadeIn(xs), FadeIn(down), LaggedStart(*[GrowArrow(c) for c in chain], lag_ratio=0.3, run_time=1))
        self.L(2, FadeIn(iv), GrowArrow(aiv), FadeIn(formula))
        self.L(3, FadeIn(dec, shift=UP * 0.2))
        self.L(4, FadeIn(seq, shift=UP * 0.2))
        self.L(5, FadeIn(a), FadeIn(b))
        self.L(6, FadeIn(ivr, shift=UP * 0.2))


# ---------------------------------------------------------------- IV
IVRUN = ["$ cat order.txt",
         "pay 100 EUR to alice",
         "$ openssl enc -aes-128-cbc -K $K -iv $IV -in order.txt | xxd -p",
         "15c98d8c67fe4f1bfad73ff01edaf64d02ea658bb62793bf7d2e951dd0cc",
         "40fd",
         "$ openssl enc -aes-128-cbc -K $K -iv 0f0e0d0c0b0a09080706050403020100 \\",
         "    -in order.txt | xxd -p",
         "c85c301985e667ce1be3a6e4c9aca51702a70950d626e74161be2cde2899",
         "9ca0"]


class Iv(Sec):
    SID = "iv"

    def body(self):
        t = title("The IV randomizes CBC")
        self.add(t)
        r = term(IVRUN, 20, head=ENVK)
        n = chip("21 bytes of message -> 32 bytes of ciphertext (2 blocks)", YELLOW, 20)
        g = VGroup(r, n).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.4)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, show(r, 0, 2))
        self.L(1, show(r, 2, 9, run_time=2))
        b1 = hl(VGroup(L[3], L[4]), BLUE)
        b2 = hl(VGroup(L[7], L[8]), PURPLE)
        self.L(2, Create(b1), Create(b2))
        self.L(3, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- padding
PAD = ["$ printf 'hello' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c",
       "16",
       "$ printf '0123456789abcdef' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c",
       "32",
       "$ printf 'hello' | openssl enc -aes-128-cbc -K $K -iv $IV \\",
       "    | openssl enc -d -aes-128-cbc -K $K -iv $IV -nopad | xxd",
       "00000000: 6865 6c6c 6f0b 0b0b 0b0b 0b0b 0b0b 0b0b  hello..........."]


class Padding(Sec):
    SID = "padding"

    def body(self):
        t = title("Padding: PKCS#7")
        self.add(t)
        rule = chip("n bytes missing -> append n bytes of value n", YELLOW, 22)
        blk = cells(["h", "e", "l", "l", "o"] + ["0b"] * 11, 0.62, 0.55, BLUE, 18)
        for c in blk[5:]:
            c[0].set_stroke(YELLOW)
        r = term(PAD, 20, head=ENVK)
        oracle = chip("observable padding errors = a padding oracle (Vaudenay, 2002)", RED, 20)
        g = VGroup(rule, blk, r, oracle).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, FadeIn(rule))
        self.L(1, FadeIn(blk[:5]), LaggedStart(*[FadeIn(c) for c in blk[5:]], lag_ratio=0.1, run_time=1.2))
        self.L(2, show(r, 0, 2), show(r, 4, 7))
        self.L(3, show(r, 2, 4), Indicate(L[3], color=YELLOW))
        b = hl(oracle, RED)
        self.L(4, FadeIn(oracle))
        self.L(5, Create(b))


# ---------------------------------------------------------------- CBC bit flip
FLIP = ["$ cat memo.txt",
        "To: bank, ref 7",
        "pay 100 EUR to alice",
        "$ openssl enc -aes-128-cbc -K $K -iv $IV -in memo.txt -out memo.cbc",
        "$ python3 xor.py flip memo.cbc 4 08      # attacker: no key",
        "$ openssl enc -d -aes-128-cbc -K $K -iv $IV -in memo.cbc | xxd",
        "00000000: c14e c1ae fbc3 58f3 564f 3db8 3746 f94e  .N....X.VO=.7F.N",
        "00000010: 7061 7920 3930 3020 4555 5220 746f 2061  pay 900 EUR to a",
        "00000020: 6c69 6365 0a                             lice."]


class CbcFlip(Sec):
    SID = "cbcflip"

    def body(self):
        t = title("Attacking CBC: flip a bit", "confidentiality is not integrity")
        self.add(t)
        r = term(FLIP, 20, head=ENVK)
        eq = T("P2 = D_K(C2) XOR C1     flip C1[4] by 0x08:  '1' -> '9'", 22, YELLOW, mono=True)
        g = VGroup(r, eq).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, Indicate(r[0], color=YELLOW))
        self.L(1, show(r, 0, 3))
        self.L(2, FadeIn(eq))
        self.L(3, show(r, 3, 5))
        b1 = hl(L[6], RED)
        b2 = hl(L[7], GREEN)
        self.L(4, show(r, 5, 9), Create(b1), Create(b2))
        self.L(5, Indicate(L[7], color=GREEN))


# ---------------------------------------------------------------- CTR
CTRRUN = ["$ printf 'hello' | openssl enc -aes-128-ctr -K $K -iv $CTR | wc -c",
          "5",
          "$ printf '6bc1bee22e409f96e93d7e117393172a' | xxd -r -p \\",
          "    | openssl enc -aes-128-ctr -K $K -iv $CTR | xxd -p",
          "874d6191b620e3261bef6864990db6ce"]


class Ctr(Sec):
    SID = "ctr"

    def body(self):
        t = title("CTR: counter mode")
        self.add(t)
        ns = VGroup(*[box(f"nonce | {i}", 1.9, 0.55, BLUE, 18) for i in range(3)]).arrange(RIGHT, buff=0.35)
        es = VGroup(*[box("E_K", 1.2, 0.55, YELLOW, 20) for _ in range(3)])
        ks = VGroup(*[box(f"keystream {i + 1}", 1.9, 0.55, YELLOW, 16) for i in range(3)])
        xs = VGroup(*[box(f"P{i + 1} XOR", 1.9, 0.55, FG, 18) for i in range(3)])
        cs = VGroup(*[box(f"C{i + 1}", 1.2, 0.55, PURPLE, 20) for i in range(3)])
        for n, e, k, x, c in zip(ns, es, ks, xs, cs):
            e.next_to(n, DOWN, buff=0.3)
            k.next_to(e, DOWN, buff=0.3)
            x.next_to(k, DOWN, buff=0.3)
            c.next_to(x, DOWN, buff=0.3)
        diag = VGroup(ns, es, ks, xs, cs)
        same = chip("decrypt = the same XOR", DIM, 18)
        par = chip("parallel both ways, random access", GREEN, 18)
        left = VGroup(diag, same, par).arrange(DOWN, buff=0.25)
        r = term(CTRRUN, 18, head=ENVK)
        sp = chip("SP 800-38A F.5.1: 874d6191b620e3261bef6864990db6ce", GREEN, 18)
        pic = img("lock_ctr", 1.9, "AES-128-CTR", PURPLE)
        right = Group(r, sp, pic).arrange(DOWN, buff=0.25)
        g = Group(left, right).arrange(RIGHT, buff=0.4)
        fit(g, t, buff=0.3)
        arrs = VGroup()
        for n, e, k, x, c in zip(ns, es, ks, xs, cs):
            arrs.add(arrow(n, e, how="down"), arrow(e, k, how="down"), arrow(k, x, how="down"), arrow(x, c, how="down"))
        reveal(r, 0)
        self.add(r)
        self.L(0, FadeIn(es))
        self.L(1, FadeIn(ns), FadeIn(VGroup(*[arrs[4 * i] for i in range(3)])))
        self.L(2, FadeIn(ks), FadeIn(xs), FadeIn(cs), FadeIn(VGroup(*[a for i, a in enumerate(arrs) if i % 4])))
        self.L(3, FadeIn(same, shift=UP * 0.2))
        self.L(4, show(r, 0, 2))
        self.L(5, FadeIn(par, shift=UP * 0.2))
        self.L(6, show(r, 2, 5), FadeIn(sp), FadeIn(pic))


# ---------------------------------------------------------------- CTR bit flip
CFLIP = ["$ openssl enc -aes-128-ctr -K $K -iv $CTR -in order.txt -out order.ctr",
         "$ python3 xor.py flip order.ctr 4 08      # attacker: no key",
         "$ openssl enc -d -aes-128-ctr -K $K -iv $CTR -in order.ctr",
         "pay 900 EUR to alice"]


class CtrFlip(Sec):
    SID = "ctrflip"

    def body(self):
        t = title("Attacking CTR: flip a bit")
        self.add(t)
        eq = T("C = P XOR keystream   =>   (C XOR d) decrypts to (P XOR d)", 22, YELLOW, mono=True)
        r = term(CFLIP, 20, head=ENVK)
        m = chip("no garbage, no error: CTR is fully malleable", RED, 22)
        g = VGroup(eq, r, m).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.5)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, Indicate(r[0], color=YELLOW, run_time=0.8))
        self.L(1, FadeIn(eq))
        self.L(2, show(r, 0, 2))
        b = hl(L[3], GREEN)
        self.L(3, show(r, 2, 4), Create(b))
        self.L(4, FadeIn(m, shift=UP * 0.2))


# ---------------------------------------------------------------- nonce reuse
REUSE = ["$ cat secret.txt",
         "meet at gate 9, bring the key",
         "$ openssl enc -aes-128-ctr -K $K -iv $CTR -in order.txt -out c1",
         "$ openssl enc -aes-128-ctr -K $K -iv $CTR -in secret.txt -out c2",
         "$ python3 xor.py xor c1 c2 order.txt   # attacker knows order.txt",
         "meet at gate 9, bring"]


class Reuse(Sec):
    SID = "reuse"

    def body(self):
        t = title("CTR nonce reuse", "the two-time pad")
        self.add(t)
        rule = chip("never reuse (key, nonce): every counter block must be unique", RED, 22)
        e1 = T("C1 = P1 XOR KS        C2 = P2 XOR KS", 22, FG, mono=True)
        e2 = T("C1 XOR C2 = P1 XOR P2", 24, YELLOW, mono=True)
        r = term(REUSE, 20, head=ENVK)
        n = chip("21 known bytes reveal 21 secret bytes", DIM, 20)
        g = VGroup(rule, e1, e2, r, n).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, FadeIn(rule))
        self.L(1, FadeIn(e1))
        self.L(2, FadeIn(e2))
        self.L(3, show(r, 0, 4))
        b = hl(L[5], RED)
        self.L(4, show(r, 4, 6), Create(b))
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- speed
SPEED = ["$ grep -o -m1 -w aes /proc/cpuinfo",
         "aes",
         "$ openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-ctr | tail -1",
         "AES-128-CTR    3950305.28k",
         "$ OPENSSL_ia32cap=\"~0x200000200000000\" openssl speed -elapsed \\",
         "    -seconds 2 -bytes 16384 -evp aes-128-ctr | tail -1",
         "AES-128-CTR     373710.85k"]


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("How fast is AES?", "measured on a small VPS (Xeon E5-2680 v4, 1 core)")
        self.add(t)
        r = term(SPEED, 20, head=ENV + "  (k = 1000 bytes/s)")
        bars = VGroup()
        for lab, v, c in (("AES-NI", 3950.3, GREEN), ("software", 373.7, RED)):
            bar = Line(LEFT * 0, RIGHT * (v / 3950.3 * 7), color=c, stroke_width=26)
            row = VGroup(T(lab, 22, c), bar, T(f"{v / 1000:.2f} GB/s" if v > 1000 else f"{v:.0f} MB/s", 22, FG))
            row.arrange(RIGHT, buff=0.3)
            bars.add(row)
        bars.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        for row in bars:
            row[1].align_to(bars[0][1], LEFT)
            row[2].next_to(row[1], RIGHT, buff=0.3)
        x10 = chip("about 10.6 x slower without AES-NI", YELLOW, 20)
        leak = chip("table-based software AES can leak the key via cache timing", RED, 20)
        g = VGroup(r, bars, VGroup(x10, leak).arrange(DOWN, buff=0.2)).arrange(DOWN, buff=0.35)
        fit(g, t, buff=0.35)
        reveal(r, 0)
        self.add(r)
        self.L(0, show(r, 0, 2))
        self.L(1, show(r, 2, 4), FadeIn(bars[0][0]), GrowFromEdge(bars[0][1], LEFT), FadeIn(bars[0][2]))
        self.L(2, show(r, 4, 7), FadeIn(bars[1][0]), GrowFromEdge(bars[1][1], LEFT), FadeIn(bars[1][2]))
        self.L(3, FadeIn(x10, shift=UP * 0.2))
        self.L(4, FadeIn(leak, shift=UP * 0.2))


# ---------------------------------------------------------------- choose
class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("So which mode?")
        self.add(t)
        hdr = VGroup(*[T(s, 22, DIM) for s in ("mode", "hides content", "integrity", "notes")])
        data = [("ECB", "no", "no", "leaks equal blocks", RED),
                ("CBC", "yes", "no", "random IV, padding", BLUE),
                ("CTR", "yes", "no", "unique nonce, malleable", PURPLE),
                ("AEAD", "yes", "yes", "AES-GCM, ChaCha20-Poly1305", GREEN)]
        rows = VGroup(hdr)
        for m, a, b, n, c in data:
            rows.add(VGroup(T(m, 24, c, mono=True), T(a, 22, GREEN if a == "yes" else RED),
                            T(b, 22, GREEN if b == "yes" else RED), T(n, 20, FG)))
        xs = (-5.2, -2.6, -0.2, 3.3)
        rows.arrange(DOWN, buff=0.32)
        for row in rows:
            for x, m in zip(xs, row):
                m.set_x(x)
        note = chip("openssl enc has no AEAD modes (its man page): use libsodium or OpenSSL EVP", DIM, 18)
        flip = chip("100 -> 900 in CBC and CTR: encryption is not authentication", RED, 20)
        g = VGroup(rows, flip, note).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.45)
        self.L(0, FadeIn(hdr))
        self.L(1, LaggedStart(*[FadeIn(r) for r in rows[1:4]], lag_ratio=0.3, run_time=1.5))
        self.L(2, FadeIn(flip, shift=UP * 0.2))
        b = hl(rows[4], GREEN)
        self.L(3, FadeIn(rows[4]), Create(b))
        self.L(4, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = [("ECB mode (often an old API's default)", "never, for real data"),
                 ("fixed or predictable CBC IV", "random, fresh per message"),
                 ("nonce reuse in CTR or GCM", "leaks P1 XOR P2"),
                 ("encryption without integrity", "rewritable, padding oracles: use AEAD")]
        g = VGroup()
        for i, (a, fix) in enumerate(items):
            row = VGroup(box(str(i + 1), 0.6, 0.6, RED, size=22), T(a, 24, FG), T("->  " + fix, 22, GREEN))
            row[1].next_to(row[0], RIGHT, buff=0.3)
            row[2].next_to(row[1], DOWN, buff=0.08, aligned_edge=LEFT)
            g.add(row)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, t, buff=0.5)
        self.L(0, 0.5)
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = bullets([
            "block cipher = keyed permutation; AES: 16-byte blocks, 10/12/14 rounds",
            "ECB: independent blocks, leaks every repeat (the padlock)",
            "CBC: random IV + padding  ·  CTR: keystream, nonce must never repeat",
            "both malleable: 100 -> 900 without the key",
        ], 24)
        nxt = chip("next: crypto04  MACs and AEAD (HMAC, AES-GCM, ChaCha20-Poly1305)", GREEN, 22)
        g = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(g, t, buff=0.6)
        self.L(0, FadeIn(t, run_time=0.5))
        for i in range(4):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
