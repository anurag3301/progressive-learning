"""crypto04 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, Python 3.12, cryptography 41.0.7 on OpenSSL 3.0.13). Panels that show part
of a run say so in their head. The libsodium snippet is hand-written and was not compiled
(libsodium is not installed on the VPS); its head says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code,
    hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, Python 3.12, OpenSSL 3.0.13)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def same_slot(ref, *alts):
    """Give alternate panels ref's font scale (equal-size heads) and its top-left corner."""
    for a in alts:
        a.scale(ref[0].height / a[0].height)
        a.move_to(ref, aligned_edge=UP + LEFT)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def rows(items, w=5.6, size=21, dsize=20, h=0.72):
    """Recap-style rows: coloured box + description."""
    g = VGroup()
    for n, d, col in items:
        r = VGroup(box(n, w, h, col, size=size), T(d, dsize, FG))
        r[1].next_to(r[0], RIGHT, buff=0.3)
        g.add(r)
    return g.arrange(DOWN, buff=0.2, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  04", 20, BLUE, weight="BOLD")
        big = T("MACs and authenticated encryption", 54, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("crypto03: 100 EUR -> 900 EUR, no error", RED, 20),
                      chip("today: detect every change", GREEN, 20)).arrange(RIGHT, buff=0.3)
        prev.next_to(bar, DOWN, buff=0.4)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("MAC", "HMAC", "encrypt-then-MAC", "AEAD: AES-GCM, ChaCha20-Poly1305")]).arrange(RIGHT, buff=0.2)
        t1.next_to(prev, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("GCM tag from raw AES", "Poly1305 from scratch", "tampering rejected")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  Python 3.12  ·  OpenSSL 3.0.13  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev[0])])
        self.L(1, FadeIn(prev[1], shift=LEFT * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.6))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Encryption alone does not protect integrity")
        snd = box("sender", 2.4, 0.9, BLUE, size=22)
        ct = cells(["b6", "74", "bd", "1e", "7c", "83", "80", "..."], w=0.62, h=0.6, color=PURPLE, size=18)
        rcv = box("bank", 2.4, 0.9, BLUE, size=22)
        row = VGroup(snd, ct, rcv).arrange(RIGHT, buff=0.8)
        conf = chip("confidentiality: yes, nobody can read it", GREEN, 20)
        atk = box("attacker on the path", 4.0, 0.8, RED, size=20, sub="XOR 08 into byte 4", subsize=16)
        pt0 = cells(list("pay 100"), w=0.55, h=0.6, size=22)
        pt1 = cells(list("pay 900"), w=0.55, h=0.6, color=RED, size=22)
        lab0, lab1 = T("sent", 18, DIM), T("received", 18, DIM)
        p0 = VGroup(lab0, pt0).arrange(RIGHT, buff=0.3)
        p1 = VGroup(lab1, pt1).arrange(RIGHT, buff=0.3)
        pts = VGroup(p0, p1).arrange(RIGHT, buff=1.0)
        bad = chip("no error, no warning: encryption is not integrity", RED, 22)
        fit(VGroup(atk, row, conf, pts, bad).arrange(DOWN, buff=0.4))
        a1, a2 = arrow(snd, ct), arrow(ct, rcv)
        a3 = arrow(atk, ct[4], color=RED, how="down")
        self.add(t)
        self.L(0, FadeIn(row), GrowArrow(a1), GrowArrow(a2), FadeIn(conf, shift=UP * 0.2))
        self.L(1, FadeIn(atk, shift=DOWN * 0.2), GrowArrow(a3))
        self.L(2, FadeIn(pts), Indicate(ct[4], color=RED), Create(hl(pt1[5], RED)))
        self.L(3, FadeIn(bad, shift=UP * 0.2))


# ---------------------------------------------------------------- MAC definition
class MacDef(Sec):
    SID = "mac_def"

    def body(self):
        t = title("Message authentication codes")
        key = chip("key K", YELLOW, 22)
        msg = chip("message m", BLUE, 22)
        ins = VGroup(key, msg).arrange(DOWN, buff=0.3)
        mac = box("MAC", 2.2, 1.2, PURPLE, size=30)
        tag = chip("tag (e.g. 16 or 32 bytes)", PURPLE, 22)
        top = VGroup(ins, mac, tag).arrange(RIGHT, buff=1.0)
        rc = box("receiver: same K, recompute tag, compare", 7.6, 0.8, GREEN, size=22, sub="equal: authentic   ·   different: reject", subsize=18)
        goal = chip("unforgeable: after tags for chosen messages, still no valid tag for a new one", BLUE, 19)
        h1 = chip("hash(m) is not a MAC: no key, anyone recomputes it", RED, 20)
        h2 = chip("SHA-256(K || m) is forgeable: length extension (crypto02)", RED, 20)
        fit(VGroup(top, rc, goal, h1, h2).arrange(DOWN, buff=0.35))
        a1, a2, a3 = arrow(key, mac), arrow(msg, mac), arrow(mac, tag)
        self.add(t)
        self.L(0, FadeIn(mac))
        self.L(1, FadeIn(ins), GrowArrow(a1), GrowArrow(a2), GrowArrow(a3), FadeIn(tag))
        self.L(2, FadeIn(rc, shift=UP * 0.2))
        self.L(3, FadeIn(goal, shift=UP * 0.2))
        self.L(4, FadeIn(h1, shift=UP * 0.2))
        self.L(5, FadeIn(h2, shift=UP * 0.2))


# ---------------------------------------------------------------- HMAC
HM = ["def my_hmac(key: bytes, msg: bytes) -> bytes:",
      "    if len(key) > B:",
      "        key = hashlib.sha256(key).digest()",
      "    key = key.ljust(B, b\"\\x00\")",
      "    ipad = bytes(k ^ 0x36 for k in key)",
      "    opad = bytes(k ^ 0x5C for k in key)",
      "    inner = hashlib.sha256(ipad + msg).digest()",
      "    return hashlib.sha256(opad + inner).digest()"]
HM_OUT = ["$ python3 hmac_check.py      # first two lines",
          "mine     5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843",
          "hmac     5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843",
          "$ printf 'what do ya want for nothing?' | openssl dgst -sha256 -hmac Jefe",
          "SHA2-256(stdin)= 5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"]


class Hmac(Sec):
    SID = "hmac"

    def body(self):
        t = title("HMAC (RFC 2104)")
        f = T("HMAC(K, m) = SHA-256( (K ^ opad) || SHA-256( (K ^ ipad) || m ) )", 22, YELLOW, mono=True)
        c = code(HM, 19, head="demo/hmac_check.py (excerpt; B = 64)", language="python")
        tm = term(HM_OUT, 17, head=ENV)
        fit(VGroup(f, c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(f, shift=UP * 0.2))
        self.L(1, FadeIn(c), Create(b := hl(c.lines[3], BLUE)))
        self.L(2, swap(b, hl(VGroup(c.lines[4], c.lines[6]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(c.lines[5], c.lines[7]), GREEN)))
        self.L(4, FadeIn(tm), show(tm, 1, 2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(5, show(tm, 2, 5), swap(b, hl(VGroup(*tm.lines[1:5]), GREEN)))


# ---------------------------------------------------------------- verify
VF = ["tag = my_hmac(MACKEY, ORDER)",
      "forged = ORDER.replace(b\"100\", b\"900\")",
      "ok = hmac.compare_digest(my_hmac(MACKEY, forged), tag)   # constant-time compare"]
VF_OUT = ["$ python3 hmac_check.py      # last two lines",
          "order    pay 100 EUR to alice   tag e96ea09354c88f631681162d...",
          "forged   pay 900 EUR to alice   verify: REJECTED"]


class Verify(Sec):
    SID = "verify"

    def body(self):
        t = title("Verifying a tag")
        c = code(VF, 19, head="demo/hmac_check.py (excerpt)", language="python")
        tm = term(VF_OUT, 18, head=ENV)
        guess = cells(["e9", "6e", "a0", "93", "11", "22"], w=0.75, h=0.6, size=20)
        real = cells(["e9", "6e", "a0", "93", "54", "c8"], w=0.75, h=0.6, color=GREEN, size=20)
        lg, lr = T("guess", 18, DIM), T("real tag", 18, DIM)
        cmpg = VGroup(VGroup(lg, guess).arrange(RIGHT, buff=0.3), VGroup(lr, real).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.15, aligned_edge=RIGHT)
        stop = T("== stops here: the time leaks 4 correct bytes", 20, RED)
        diag = VGroup(cmpg, stop).arrange(RIGHT, buff=0.4)
        ct = chip("compare_digest: same time wherever the difference is", GREEN, 21)
        fit(VGroup(c, tm, diag, ct).arrange(DOWN, buff=0.35))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(tm), show(tm, 1, 2), Create(b := hl(c.lines[0], GREEN)))
        self.L(1, swap(b, hl(c.lines[1], RED)))
        self.L(2, show(tm, 2, 3), swap(b, hl(tm.lines[2], RED)))
        self.L(3, swap(b, hl(c.lines[2], YELLOW)))
        self.L(4, FadeIn(cmpg), LaggedStart(*[Indicate(VGroup(guess[i], real[i]), color=YELLOW) for i in range(4)], lag_ratio=0.5, run_time=2),
               [Create(hl(VGroup(guess[4], real[4]), RED)), FadeIn(stop)])
        self.L(5, FadeIn(ct, shift=UP * 0.2))


# ---------------------------------------------------------------- compose
def flow(name, steps, who, color):
    hd = box(name, 3.9, 0.75, color, size=22)
    st = VGroup(*[T(s, 20, FG, mono=True) for s in steps]).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
    w = T(who, 18, DIM)
    return VGroup(hd, st, w).arrange(DOWN, buff=0.3)


class Compose(Sec):
    SID = "compose"

    def body(self):
        t = title("Combining encryption and a MAC")
        em = flow("encrypt-and-MAC", ["C = Enc(Ke, m)", "T = MAC(Km, m)", "send C, T"], "SSH (original design)", YELLOW)
        mte = flow("MAC-then-encrypt", ["T = MAC(Km, m)", "C = Enc(Ke, m || T)", "send C"], "SSL, TLS <= 1.2 with CBC", YELLOW)
        etm = flow("encrypt-then-MAC", ["C = Enc(Ke, m)", "T = MAC(Km, C)", "send C, T"], "IPsec ESP", GREEN)
        cols = VGroup(em, mte, etm).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        bn = chip("Bellare & Namprempre, 2000: only encrypt-then-MAC is secure in general", GREEN, 20)
        oth = chip("the other two: secure only with specific ciphers; a history of attacks", YELLOW, 20)
        fit(VGroup(cols, bn, oth).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(c[0]) for c in cols], lag_ratio=0.3, run_time=1.2))
        self.L(1, FadeIn(em[1]), FadeIn(em[2]))
        self.L(2, FadeIn(mte[1]), FadeIn(mte[2]))
        self.L(3, FadeIn(etm[1]), FadeIn(etm[2]))
        self.L(4, FadeIn(bn, shift=UP * 0.2), Create(hl(etm, GREEN)))
        self.L(5, FadeIn(oth, shift=UP * 0.2))


# ---------------------------------------------------------------- why the order matters
class ComposeWhy(Sec):
    SID = "compose_why"

    def body(self):
        t = title("Why the order matters")
        steps = VGroup(box("decrypt", 2.3, 0.75, YELLOW, size=22), box("remove padding", 2.9, 0.75, YELLOW, size=22),
                       box("check tag", 2.3, 0.75, YELLOW, size=22)).arrange(RIGHT, buff=0.7)
        lab = T("MAC-then-encrypt, receiver side:", 20, DIM)
        mte = VGroup(lab, steps).arrange(DOWN, buff=0.2)
        ar = VGroup(arrow(steps[0], steps[1]), arrow(steps[1], steps[2]))
        red = chip("attacker-chosen bytes are processed before they are authenticated", RED, 20)
        po = chip("errors or timing differ  ->  a padding oracle", RED, 20)
        l13 = chip("Lucky Thirteen (2013): TLS plaintext recovered from timing alone", RED, 20)
        eam = chip("encrypt-and-MAC: deterministic tag on the plaintext  ->  repeats are visible", YELLOW, 20)
        etm = chip("encrypt-then-MAC: check the tag on C first; a forgery is never decrypted", GREEN, 20)
        rule = box("verify, then decrypt", 5.0, 0.9, GREEN, size=30)
        fit(VGroup(mte, red, po, l13, eam, etm, rule).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(mte), GrowArrow(ar[0]), GrowArrow(ar[1]))
        self.L(1, FadeIn(red, shift=UP * 0.2), FadeIn(po, shift=UP * 0.2))
        self.L(2, FadeIn(l13, shift=UP * 0.2))
        self.L(3, FadeIn(eam, shift=UP * 0.2))
        self.L(4, FadeIn(etm, shift=UP * 0.2))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- encrypt-then-MAC demo
ETM = ["def seal(pt: bytes) -> bytes:",
       "    enc = Cipher(algorithms.AES(KEY16), modes.CTR(CTR0)).encryptor()",
       "    ct = enc.update(pt) + enc.finalize()",
       "    tag = hmac.new(MACKEY, CTR0 + ct, hashlib.sha256).digest()",
       "    return ct + tag",
       " ",
       "def open_(blob: bytes) -> bytes:",
       "    ct, tag = blob[:-32], blob[-32:]",
       "    want = hmac.new(MACKEY, CTR0 + ct, hashlib.sha256).digest()",
       "    if not hmac.compare_digest(tag, want):",
       "        raise ValueError(\"bad tag: message rejected, nothing decrypted\")",
       "    dec = Cipher(algorithms.AES(KEY16), modes.CTR(CTR0)).decryptor()",
       "    return dec.update(ct) + dec.finalize()"]
ETM_OUT = ["$ python3 etm.py",
           "sealed    21 bytes -> 53 bytes (ciphertext + 32-byte tag)",
           "opened    pay 100 EUR to alice",
           "forged    bad tag: message rejected, nothing decrypted"]


class EtmDemo(Sec):
    SID = "etm_demo"

    def body(self):
        t = title("Encrypt-then-MAC, by hand")
        c = code(ETM[:5], 19, head="demo/etm.py (excerpt)", language="python")
        o = code(ETM[6:], 19, head="demo/etm.py (excerpt)", language="python")
        tm = term(ETM_OUT, 18, head=ENV)
        fit(VGroup(o, tm).arrange(DOWN, buff=0.3))
        same_slot(o, c)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(tm), Create(b := hl(VGroup(*c.lines[0:5]), BLUE)))
        self.L(1, swap(b, VGroup(hl(c.lines[1], YELLOW), hl(c.lines[3], PURPLE))))
        self.L(2, swap(b, hl(c.lines[3], PURPLE)))
        self.L(3, [FadeOut(c), FadeIn(o)], swap(b, hl(VGroup(*o.lines[2:5]), GREEN)))
        self.L(4, show(tm, 1, 3), swap(b, hl(VGroup(*tm.lines[1:3]), GREEN)))
        self.L(5, show(tm, 3, 4), swap(b, hl(tm.lines[3], RED)))


# ---------------------------------------------------------------- pitfalls
class EtmPitfalls(Sec):
    SID = "etm_pitfalls"

    def body(self):
        t = title("Everything we had to get right")
        items = VGroup(*[chip(s, YELLOW, 22) for s in (
            "1. separate keys for the cipher and the MAC",
            "2. the MAC covers the nonce",
            "3. ... and every header that matters, with lengths",
            "4. constant-time tag comparison",
            "5. verify before decrypting, never after")]).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        aead = box("AEAD: one interface, hard to misuse", 8.0, 0.95, GREEN, size=28)
        fit(VGroup(items, aead).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, Indicate(t, color=YELLOW))
        self.L(1, LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in items[0:3]], lag_ratio=0.4, run_time=2.0))
        self.L(2, LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in items[3:5]], lag_ratio=0.4, run_time=1.4))
        self.L(3, FadeIn(aead, shift=UP * 0.2))


# ---------------------------------------------------------------- AEAD interface
class Aead(Sec):
    SID = "aead"

    def body(self):
        t = title("AEAD", "authenticated encryption with associated data  ·  RFC 5116")
        rfc = chip("RFC 5116 interface", BLUE, 20)
        ins = VGroup(chip("key", YELLOW, 20), chip("nonce", YELLOW, 20), chip("plaintext", BLUE, 20),
                     chip("associated data", PURPLE, 20)).arrange(DOWN, buff=0.15)
        enc = box("Encrypt", 2.4, 1.2, GREEN, size=26)
        out = VGroup(cells(["ciphertext: |P| bytes"], w=3.6, h=0.65, color=BLUE, size=18),
                     cells(["tag: 16"], w=1.4, h=0.65, color=GREEN, size=18)).arrange(RIGHT, buff=0)
        r1 = VGroup(ins, enc, out).arrange(RIGHT, buff=0.8)
        adn = T("e.g. a header: \"to: bank, ref 7\"  (readable, but bound to the message)", 18, PURPLE)
        din = chip("key, nonce, ciphertext + tag, same AD", YELLOW, 20)
        dec = box("Decrypt", 2.4, 1.0, GREEN, size=26)
        res = VGroup(chip("plaintext", GREEN, 20), chip("FAIL (nothing else)", RED, 20)).arrange(DOWN, buff=0.15)
        r2 = VGroup(din, dec, res).arrange(RIGHT, buff=0.8)
        nn = chip("nonce: not secret, not necessarily random, but never repeated under one key", YELLOW, 19)
        two = VGroup(chip("AES-GCM", BLUE, 22), chip("ChaCha20-Poly1305", PURPLE, 22), T("both in TLS 1.3", 20, DIM)).arrange(RIGHT, buff=0.3)
        fit(VGroup(r1, adn, r2, nn).arrange(DOWN, buff=0.3), top=2.3)
        two.move_to(nn)
        a_in = VGroup(*[arrow(x, enc) for x in ins])
        a_out = arrow(enc, out)
        a_d1, a_d2 = arrow(din, dec), arrow(dec, res)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(ins), FadeIn(enc), LaggedStart(*[GrowArrow(a) for a in a_in], lag_ratio=0.2, run_time=1.2))
        self.L(2, GrowArrow(a_out), FadeIn(out))
        self.L(3, FadeIn(adn), Indicate(ins[3], color=PURPLE))
        self.L(4, FadeIn(din), FadeIn(dec), GrowArrow(a_d1), GrowArrow(a_d2), FadeIn(res))
        self.L(5, FadeIn(nn, shift=UP * 0.2))
        self.L(6, [FadeOut(nn), FadeIn(two, shift=UP * 0.2)])


# ---------------------------------------------------------------- AEAD demo
AD_SRC = ["blob = aead.encrypt(NONCE12, ORDER, HEADER)       # HEADER = b\"to: bank, ref 7\"",
          "attempt(\"genuine\", aead, NONCE12, blob, HEADER)",
          "attempt(\"ciphertext 1 -> 9\", aead, NONCE12, flip(blob, 4, 0x08), HEADER)",
          "attempt(\"header ref 7 -> 8\", aead, NONCE12, blob, HEADER.replace(b\"7\", b\"8\"))",
          "attempt(\"tag bit flipped\", aead, NONCE12, flip(blob, len(blob) - 1, 0x01), HEADER)",
          "attempt(\"other nonce\", aead, flip(NONCE12, 11, 0x01), blob, HEADER)"]
CC_OUT = ["$ python3 aead.py      # the ChaCha20-Poly1305 part",
          "== ChaCha20-Poly1305  order: 21 bytes, sealed: 37 bytes",
          "genuine                pay 100 EUR to alice",
          "ciphertext 1 -> 9      InvalidTag: rejected",
          "header ref 7 -> 8      InvalidTag: rejected",
          "tag bit flipped        InvalidTag: rejected",
          "other nonce            InvalidTag: rejected"]
GCM_OUT = ["$ python3 aead.py      # the AES-256-GCM part",
           "== AES-256-GCM  order: 21 bytes, sealed: 37 bytes",
           "genuine                pay 100 EUR to alice",
           "ciphertext 1 -> 9      InvalidTag: rejected",
           "header ref 7 -> 8      InvalidTag: rejected",
           "tag bit flipped        InvalidTag: rejected",
           "other nonce            InvalidTag: rejected"]


class AeadDemo(Sec):
    SID = "aead_demo"

    def body(self):
        t = title("Tampering with a sealed order")
        c = code(AD_SRC, 18, head="demo/aead.py (excerpt; the same loop runs for both AEADs)", language="python")
        tm = term(CC_OUT, 18, head=ENV)
        g = term(GCM_OUT, 18, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        same_slot(tm, g)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(tm), Create(b := hl(c.lines[0], BLUE)))
        self.L(1, show(tm, 1, 2), swap(b, hl(tm.lines[1], BLUE)))
        self.L(2, show(tm, 2, 3), swap(b, VGroup(hl(c.lines[1], GREEN), hl(tm.lines[2], GREEN))))
        self.L(3, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[2], RED), hl(tm.lines[3], RED))))
        self.L(4, show(tm, 4, 5), swap(b, VGroup(hl(c.lines[3], RED), hl(tm.lines[4], RED))))
        self.L(5, show(tm, 5, 7), swap(b, VGroup(hl(VGroup(*c.lines[4:6]), RED), hl(VGroup(*tm.lines[5:7]), RED))))
        self.L(6, FadeOut(b), [FadeOut(tm), FadeIn(g)])


# ---------------------------------------------------------------- GCM structure
class Gcm(Sec):
    SID = "gcm"

    def body(self):
        t = title("Inside AES-GCM")
        src = chip("Galois/Counter Mode  ·  McGrew & Viega  ·  NIST SP 800-38D", BLUE, 20)
        W, X = 3.0, [-4.6, -1.3, 2.0, 5.1]
        cnt = [None, box("N || 2", W, 0.7, BLUE, size=20), box("N || 3 ...", W, 0.7, BLUE, size=20),
               box("N || 1  (for the tag)", W, 0.7, YELLOW, size=19)]
        aes = [box("H = AES_K(0^128)", W, 0.75, PURPLE, size=19), box("AES_K", W, 0.7, BLUE, size=20),
               box("AES_K", W, 0.7, BLUE, size=20), box("AES_K", W, 0.7, YELLOW, size=20)]
        xr = [None, box("xor P1 -> C1", W, 0.7, BLUE, size=20), box("xor P2 -> C2", W, 0.7, BLUE, size=20), None]
        gh = box("GHASH_H(A, C, lengths): a polynomial in H", 6.3, 0.8, GREEN, size=19)
        tag = box("tag = GHASH xor AES_K(N||1)", W, 0.8, GREEN, size=17)
        for i in range(4):
            if cnt[i]:
                cnt[i].move_to([X[i], 1.2, 0])
            if xr[i]:
                xr[i].move_to([X[i], -0.9, 0])
        for i in (1, 2, 3):
            aes[i].move_to([X[i], 0.15, 0])
        aes[0].move_to([X[0], -2.0, 0])
        gh.move_to([(X[1] + X[2]) / 2, -2.0, 0])
        tag.move_to([X[3], -2.0, 0])
        diag = VGroup(*[m for m in cnt + aes + xr if m is not None], gh, tag)
        safe = chip("= encrypt-then-MAC over the ciphertext and the associated data", GREEN, 20)
        whole = VGroup(src, diag, safe)
        src.next_to(diag, UP, buff=0.35)
        safe.move_to(src)
        fit(whole)
        ar = {i: arrow(cnt[i], aes[i], how="down") for i in (1, 2, 3)}
        ax = {i: arrow(aes[i], xr[i], how="down") for i in (1, 2)}
        xg = [arrow(xr[i], gh, how="down") for i in (1, 2)]
        hg = arrow(aes[0], gh, how="right")
        at = arrow(aes[3], tag, how="down")
        gt = arrow(gh, tag, how="right")
        self.add(t)
        self.L(0, FadeIn(src))
        self.L(1, [FadeIn(cnt[1]), FadeIn(cnt[2]), FadeIn(cnt[3])])
        self.L(2, [Indicate(cnt[3], color=YELLOW), FadeIn(aes[1]), FadeIn(aes[2]), GrowArrow(ar[1]), GrowArrow(ar[2])],
               [FadeIn(xr[1]), FadeIn(xr[2]), GrowArrow(ax[1]), GrowArrow(ax[2])])
        self.L(3, FadeIn(aes[0]))
        self.L(4, [FadeIn(gh), GrowArrow(hg), GrowArrow(xg[0]), GrowArrow(xg[1])])
        self.L(5, [FadeIn(aes[3]), GrowArrow(ar[3])], [GrowArrow(at), GrowArrow(gt), FadeIn(tag)])
        self.L(6, [FadeOut(src), FadeIn(safe)])


# ---------------------------------------------------------------- GCM rebuilt
GP = ["j0 = NONCE12 + b\"\\x00\\x00\\x00\\x01\"                 # 96-bit nonce || counter 1",
      "ctr = Cipher(algorithms.AES(KEY16), modes.CTR(NONCE12 + b\"\\x00\\x00\\x00\\x02\")).encryptor()",
      "ct = ctr.update(ORDER) + ctr.finalize()            # encryption is plain CTR from counter 2",
      "h = int.from_bytes(aes(bytes(16)), \"big\")          # the GHASH key H = AES_K(0^128)",
      "tag = (ghash(h, HEADER, ct) ^ int.from_bytes(aes(j0), \"big\")).to_bytes(16, \"big\")"]
GP_OUT = ["$ python3 gcm_parts.py      # all but the last two lines",
          "== AES-128-GCM from the library",
          "ct       b674bd1e7c8380d8748464f5637b7aa313fcfd9b5a",
          "tag      d699b0867f974b72c2268c85976db285",
          "== rebuilt from raw AES: CTR from counter 2, tag = GHASH_H(A, C) xor AES_K(J0)",
          "ct       b674bd1e7c8380d8748464f5637b7aa313fcfd9b5a",
          "tag      d699b0867f974b72c2268c85976db285",
          "same?    True"]


class GcmDemo(Sec):
    SID = "gcm_demo"

    def body(self):
        t = title("GCM rebuilt from raw AES")
        c = code(GP, 18, head="demo/gcm_parts.py (excerpt; ghash() is SP 800-38D algorithm 1)", language="python")
        tm = term(GP_OUT, 18, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 4))
        self.L(1, FadeIn(c), Create(b := hl(VGroup(*c.lines[1:3]), BLUE)))
        self.L(2, swap(b, hl(VGroup(*c.lines[3:5]), GREEN)))
        self.L(3, show(tm, 4, 7), swap(b, VGroup(hl(VGroup(*tm.lines[2:4]), YELLOW), hl(VGroup(*tm.lines[5:7]), YELLOW))))
        self.L(4, show(tm, 7, 8), swap(b, hl(tm.lines[7], GREEN)))


# ---------------------------------------------------------------- ChaCha20-Poly1305
class Chacha(Sec):
    SID = "chacha"

    def body(self):
        t = title("ChaCha20-Poly1305 (RFC 8439)")
        who = chip("two designs by Daniel J. Bernstein", BLUE, 20)
        arx = chip("ChaCha20: 32-bit add, rotate, xor only: no tables, constant time", PURPLE, 20)
        W, X = 3.0, [-4.6, -1.3, 2.0, 5.1]
        cnt = [box("block 0", W, 0.7, YELLOW, size=20), box("block 1", W, 0.7, BLUE, size=20),
               box("block 2 ...", W, 0.7, BLUE, size=20)]
        cc = [box("ChaCha20(K, N)", W, 0.7, c, size=19) for c in (YELLOW, BLUE, BLUE)]
        xr = [None, box("xor P1 -> C1", W, 0.7, BLUE, size=20), box("xor P2 -> C2", W, 0.7, BLUE, size=20)]
        otk = box("one-time key r, s", W, 0.75, YELLOW, size=19)
        pl = box("Poly1305(A, C, lengths)", 6.3, 0.8, GREEN, size=20)
        tag = box("tag (16 bytes)", W, 0.8, GREEN, size=20)
        cols = [X[3], X[1], X[2]]
        for i in range(3):
            cnt[i].move_to([cols[i], 1.2, 0])
            cc[i].move_to([cols[i], 0.15, 0])
            if xr[i]:
                xr[i].move_to([cols[i], -0.9, 0])
        otk.move_to([X[3], -2.0, 0])
        pl.move_to([(X[1] + X[2]) / 2, -2.0, 0])
        tag.move_to([X[0], -2.0, 0])
        diag = VGroup(*cnt, *cc, xr[1], xr[2], otk, pl, tag)
        head = VGroup(who, arx).arrange(DOWN, buff=0.15)
        users = VGroup(*[chip(s, GREEN, 20) for s in ("TLS 1.3", "WireGuard", "OpenSSH")]).arrange(RIGHT, buff=0.3)
        head.next_to(diag, UP, buff=0.3)
        fit(VGroup(head, diag))
        users.move_to(head)
        a_c = [arrow(cnt[i], cc[i], how="down") for i in range(3)]
        a_x = [arrow(cc[i], xr[i], how="down") for i in (1, 2)]
        a_k = arrow(cc[0], otk, how="down")
        a_p = [arrow(xr[i], pl, how="down") for i in (1, 2)]
        a_kp = arrow(otk, pl, how="right")
        a_t = arrow(pl, tag, how="right")
        self.add(t)
        self.L(0, FadeIn(who))
        self.L(1, FadeIn(arx, shift=UP * 0.2))
        self.L(2, FadeIn(pl))
        self.L(3, [FadeIn(cnt[0]), FadeIn(cc[0]), GrowArrow(a_c[0])], [GrowArrow(a_k), FadeIn(otk), GrowArrow(a_kp)])
        self.L(4, [FadeIn(cnt[1]), FadeIn(cnt[2]), FadeIn(cc[1]), FadeIn(cc[2]), GrowArrow(a_c[1]), GrowArrow(a_c[2])],
               [FadeIn(xr[1]), FadeIn(xr[2]), GrowArrow(a_x[0]), GrowArrow(a_x[1])],
               [GrowArrow(a_p[0]), GrowArrow(a_p[1]), GrowArrow(a_t), FadeIn(tag)])
        self.L(5, [FadeOut(head), FadeIn(users)])


# ---------------------------------------------------------------- Poly1305
PL = ["P = (1 << 130) - 5                                 # the prime that names it",
      " ",
      "def poly1305(key: bytes, msg: bytes) -> bytes:",
      "    r = int.from_bytes(key[:16], \"little\")",
      "    r &= 0x0ffffffc0ffffffc0ffffffc0fffffff         # \"clamp\" r",
      "    s = int.from_bytes(key[16:], \"little\")",
      "    acc = 0",
      "    for i in range(0, len(msg), 16):",
      "        block = msg[i:i + 16] + b\"\\x01\"             # append a 1 byte to each block",
      "        n = int.from_bytes(block, \"little\")",
      "        acc = (acc + n) * r % P                    # evaluate the polynomial at r",
      "    return ((acc + s) % (1 << 128)).to_bytes(16, \"little\")"]
PL_OUT = ["$ python3 poly1305.py",
          "mine      a8061dc1305136c6c22b8baf0c0127a9",
          "openssl   a8061dc1305136c6c22b8baf0c0127a9",
          "rfc 8439  a8061dc1305136c6c22b8baf0c0127a9"]
RFC_OUT = ["$ python3 aead.py      # first four lines",
           "== RFC 8439 2.8.2: 114 bytes in, 130 bytes out",
           "ct       d31a8d34648e60db7b86afbc53ef7ec2...",
           "tag      1ae10b594f09e26a7e902ecbd0600691",
           "rfc tag  1ae10b594f09e26a7e902ecbd0600691"]


class Poly(Sec):
    SID = "poly"

    def body(self):
        t = title("Poly1305 from scratch")
        c = code(PL, 18, head="demo/poly1305.py (excerpt)", language="python")
        tm = term(PL_OUT, 18, head=ENV)
        r2 = term(RFC_OUT, 18, head=ENV)
        fit(c)
        fit(r2, top=1.5)
        same_slot(r2, tm)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c), Create(b := hl(VGroup(*c.lines[3:6]), YELLOW)))
        self.L(1, swap(b, hl(VGroup(*c.lines[8:10]), BLUE)))
        self.L(2, swap(b, VGroup(hl(c.lines[10], GREEN), hl(c.lines[0], GREEN))))
        self.L(3, swap(b, hl(c.lines[11], PURPLE)))
        self.L(4, FadeOut(b), [FadeOut(c), FadeIn(tm)], show(tm, 1, 4), Create(b := hl(VGroup(*tm.lines[1:4]), GREEN)))
        self.L(5, FadeOut(b), [FadeOut(tm), FadeIn(r2)], Create(hl(VGroup(*r2.lines[3:5]), GREEN)))


# ---------------------------------------------------------------- nonce reuse
RU = ["c1 = AESGCM(KEY16).encrypt(NONCE12, ORDER, b\"\")",
      "c2 = AESGCM(KEY16).encrypt(NONCE12, SECRET, b\"\")",
      "x = bytes(a ^ b ^ c for a, b, c in zip(c1, c2, ORDER))   # attacker knows ORDER"]
RU_OUT = ["$ python3 gcm_parts.py      # last two lines",
          "== nonce reuse: two messages, same key, same nonce",
          "c1 ^ c2 ^ order = meet at gate 9, bring"]


class Reuse(Sec):
    SID = "reuse"

    def body(self):
        t = title("The one deadly rule")
        rule = box("never reuse a nonce under the same key", 8.6, 0.9, RED, size=28)
        eq = T("same key + same nonce = same keystream:   C1 xor C2 = P1 xor P2", 22, YELLOW, mono=True)
        c = code(RU, 18, head="demo/gcm_parts.py (excerpt)", language="python")
        tm = term(RU_OUT, 18, head=ENV)
        mid = VGroup(c, tm).arrange(DOWN, buff=0.25)
        notes = VGroup(chip("GCM: two tags, same nonce -> solve for H -> forge any tag (\"forbidden attack\")", RED, 19),
                       chip("ChaCha20-Poly1305: same one-time Poly1305 key twice -> forgeries", RED, 19),
                       chip("NIST: random 96-bit GCM nonces, at most 2^32 messages per key", YELLOW, 19),
                       chip("XChaCha20-Poly1305 (libsodium): 192-bit nonce, safe to pick at random", GREEN, 19)).arrange(DOWN, buff=0.18)
        fit(VGroup(rule, eq, mid).arrange(DOWN, buff=0.3))
        notes.move_to(mid)
        if notes.width > 13.2:
            notes.scale_to_fit_width(13.2)
        self.add(t)
        self.L(0, FadeIn(rule, shift=UP * 0.2))
        self.L(1, FadeIn(eq, shift=UP * 0.2))
        self.L(2, FadeIn(mid), Create(b := hl(tm.lines[2], RED)))
        self.L(3, FadeOut(b), [FadeOut(mid), FadeIn(notes[0])])
        self.L(4, FadeIn(notes[1], shift=UP * 0.2))
        self.L(5, FadeIn(notes[2], shift=UP * 0.2))
        self.L(6, FadeIn(notes[3], shift=UP * 0.2))


# ---------------------------------------------------------------- speed
SP_OUT = ["$ openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-gcm 2>/dev/null | tail -1",
          "AES-128-GCM    3418406.91k",
          "$ ... -evp aes-256-gcm ...",
          "AES-256-GCM    2327314.43k",
          "$ ... -evp chacha20-poly1305 ...",
          "ChaCha20-Poly1305  1293524.99k",
          "$ OPENSSL_ia32cap=\"~0x200000200000000\" openssl speed ... -evp aes-128-gcm ...",
          "AES-128-GCM     185647.10k"]


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("Speed (measured on a small VPS)")
        tm = term(SP_OUT, 17, head=ENV + "  (repeated options shortened to ...; k = 1000 bytes/s)")
        data = [("AES-128-GCM", 3.42, BLUE), ("AES-256-GCM", 2.33, BLUE), ("ChaCha20-Poly1305", 1.29, PURPLE),
                ("AES-128-GCM, no AES-NI / PCLMULQDQ", 0.186, RED)]
        bars = VGroup()
        for name, v, col in data:
            lab = T(name, 19, FG)
            r = Rectangle(width=max(0.05, v / 3.42 * 5.5), height=0.42, color=col, fill_color=col, fill_opacity=0.8, stroke_width=0)
            val = T(f"{v:.2f} GB/s" if v > 1 else f"{v * 1000:.0f} MB/s", 19, col)
            bars.add(VGroup(lab, r, val))
        for b in bars:
            b[0].move_to([-3.2, 0, 0], aligned_edge=RIGHT)
            b[1].move_to([-3.0, 0, 0], aligned_edge=LEFT)
            b[2].next_to(b[1], RIGHT, buff=0.2)
        bars.arrange(DOWN, buff=0.18)
        for b in bars:
            b[0].set_x(-3.2 - b[0].width / 2)
            b[1].set_x(-3.0 + b[1].width / 2)
            b[2].next_to(b[1], RIGHT, buff=0.2)
        why = chip("no AES instructions? ChaCha20 is fast and constant time in plain software", PURPLE, 20)
        fit(VGroup(tm, bars, why).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 4), FadeIn(bars[0]), FadeIn(bars[1]))
        self.L(2, show(tm, 4, 6), FadeIn(bars[2]))
        self.L(3, show(tm, 6, 8), FadeIn(bars[3]), Indicate(bars[3][2], color=RED))
        self.L(4, FadeIn(why, shift=UP * 0.2))


# ---------------------------------------------------------------- libsodium
SOD = ["#include <sodium.h>",
       "if (sodium_init() < 0) abort();",
       "unsigned char key[crypto_aead_xchacha20poly1305_ietf_KEYBYTES];      // 32",
       "unsigned char nonce[crypto_aead_xchacha20poly1305_ietf_NPUBBYTES];   // 24",
       "crypto_aead_xchacha20poly1305_ietf_keygen(key);",
       "randombytes_buf(nonce, sizeof nonce);",
       "crypto_aead_xchacha20poly1305_ietf_encrypt(c, &clen, msg, msg_len,",
       "                                           ad, ad_len, NULL, nonce, key);",
       "if (crypto_aead_xchacha20poly1305_ietf_decrypt(m, &mlen, NULL, c, clen,",
       "                                               ad, ad_len, nonce, key) != 0) {",
       "    /* forged or corrupted: reject, do not use m */",
       "}"]


class Libsodium(Sec):
    SID = "libsodium"

    def body(self):
        t = title("In C and C++: libsodium")
        c = code(SOD, 18, head="example (hand-written, NOT compiled: libsodium is not installed on this VPS)", language="c")
        note = chip("our runs used OpenSSL, through Python's cryptography package", YELLOW, 20)
        evp = chip("OpenSSL EVP: plaintext streams out before EVP_DecryptFinal_ex checks the tag", RED, 20)
        fit(VGroup(c, note).arrange(DOWN, buff=0.35))
        evp.move_to(note)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[6:8]), BLUE)))
        self.L(2, swap(b, hl(VGroup(*c.lines[8:12]), GREEN)))
        self.L(3, FadeOut(b), FadeIn(note, shift=UP * 0.2), Indicate(c[0], color=YELLOW))
        self.L(4, [FadeOut(note), FadeIn(evp, shift=UP * 0.2)])


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        g = rows([("1. no authentication", "CBC and CTR alone are malleable", RED),
                  ("2. decrypt before verify", "MAC-then-encrypt: padding oracles", RED),
                  ("3. tag == tag", "timing leaks; use a constant-time compare", YELLOW),
                  ("4. nonce reuse", "leaks plaintext, enables forgeries", RED),
                  ("5. home-made constructions", "use AES-GCM or ChaCha20-Poly1305 from a library", GREEN)], w=5.0)
        fit(g)
        self.L(0, FadeIn(t))
        for k in range(5):
            self.L(k + 1, FadeIn(g[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = rows([("MAC", "key + message -> tag; HMAC builds one from a hash", BLUE),
                  ("encrypt-then-MAC", "verify, then decrypt", GREEN),
                  ("AEAD", "key, nonce, P, AD -> C + 16-byte tag; plaintext or FAIL", PURPLE),
                  ("GCM / ChaCha20-Poly1305", "CTR + GHASH / stream + Poly1305: both rebuilt", YELLOW),
                  ("tampering vs nonce reuse", "every forgery rejected; a repeated nonce breaks both", RED)], w=4.6, size=20)
        nx = chip("Next  ·  crypto05: randomness, getrandom(), and why rand() is not crypto", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(g[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
