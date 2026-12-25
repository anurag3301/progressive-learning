"""crypto09 scenes. Code excerpts are read from demo/*.py; terminal panels are taken from
demo/out.txt (real run on a small VPS: Ubuntu 24.04, Python 3.12, OpenSSL 3.0.13).
Long digests are cut with '..' where the panel head says 'shortened'."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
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


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def lines(c, a, b=None):
    return VGroup(*c.lines[a:(a + 1 if b is None else b)])


def rise(m):
    return FadeIn(m, shift=UP * 0.2)


def py(name, first, last, size=20, note=""):
    """Lines of demo/<name> from the one containing `first` to the next containing `last`
    (or, if `last` is a number, that many lines)."""
    src = Path("demo", name).read_text(encoding="utf-8").splitlines()
    a = next(i for i, l in enumerate(src) if first in l)
    b = a + last - 1 if isinstance(last, int) else next(i for i in range(a, len(src)) if last in src[i])
    ls = [re.sub(r"(\S)\s{3,}#", r"\1  #", l) for l in src[a:b + 1]]
    ind = min(len(l) - len(l.lstrip()) for l in ls if l.strip())
    return code([l[ind:] for l in ls], size, head=f"demo/{name}, lines {a + 1}-{b + 1}{note}", language="python")


OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def out(cmd, a=0, b=None):
    """The command line plus output lines [a:b) after it (up to the next command)."""
    i = next(k for k, l in enumerate(OUT) if l.startswith("$ " + cmd))
    j = next((k for k in range(i + 1, len(OUT)) if OUT[k].startswith("$ ")), len(OUT))
    body = OUT[i + 1:j]
    while body and not body[-1].strip():
        body.pop()
    return [OUT[i]] + body[a:b]


def cut(ls, n=16):
    """Shorten long hex strings and base64 fields to n characters and '..'."""
    return [re.sub(r"\b([0-9a-f]{%d})[0-9a-f]{12,}\b" % n, r"\1..", l) for l in ls]


def tpanel(ls, size=20, head=ENV):
    return term(ls, size, head=head)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  09", 20, BLUE, weight="BOLD")
        big = T("Password hashing", 60, weight="BOLD")
        sub = T("what a server should do with your password", 28, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        a = VGroup(chip("never store it", RED, 21), chip("a plain hash is nearly as bad", RED, 21)).arrange(RIGHT, buff=0.3).next_to(bar, DOWN, buff=0.35)
        b = VGroup(*[chip(s, c, 20) for s, c in (("break it", RED), ("salt", YELLOW), ("PBKDF2", BLUE), ("scrypt", BLUE), ("Argon2", GREEN))]).arrange(RIGHT, buff=0.25).next_to(a, DOWN, buff=0.3)
        env = T("small VPS  ·  Python 3.12  ·  OpenSSL 3.0  ·  invented users  ·  all output is real", 20, GREEN).next_to(b, DOWN, buff=0.35)
        fit(VGroup(card, bar, a, b, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(sub))
        self.L(2, LaggedStart(rise(a[0]), rise(a[1]), lag_ratio=1, run_time=2.5))
        self.L(3, LaggedStart(*[rise(x) for x in b], lag_ratio=0.3, run_time=2))
        self.L(4, rise(env))


class Threat(Sec):
    SID = "threat"

    def body(self):
        t = title("Assume the database leaks")
        db = box("user database", 3.0, 1.2, BLUE, size=22, sub="name, stored password")
        lk = box("leak", 3.0, 1.2, RED, size=22, sub="injection, backup, insider")
        at = box("offline guessing", 3.0, 1.2, RED, size=22, sub="attacker's own hardware")
        row = VGroup(db, lk, at).arrange(RIGHT, buff=1.2)
        no = VGroup(*[chip(s, DIM, 20) for s in ("no login form", "no rate limit", "no lockout")]).arrange(RIGHT, buff=0.3)
        ru = chip("reused passwords open other accounts too", YELLOW, 21)
        q = chip("how expensive can we make each guess?", GREEN, 24)
        fit(VGroup(row, no, ru, q).arrange(DOWN, buff=0.55))
        a1, a2 = arrow(db, lk, how="right"), arrow(lk, at, how="right")
        self.add(t)
        self.L(0, rise(db), GrowArrow(a1), rise(lk))
        self.L(1, GrowArrow(a2), rise(at))
        self.L(2, LaggedStart(*[rise(x) for x in no], lag_ratio=0.5, run_time=2))
        self.L(3, rise(ru))
        self.L(4, rise(q))


class PlainHash(Sec):
    SID = "plain_hash"

    def body(self):
        t = title("Idea 1: store a hash")
        flow = VGroup(box("password", 2.4, 0.8, YELLOW, size=22), box("SHA-256", 2.4, 0.8, BLUE, size=22), box("digest", 2.4, 0.8, GREEN, size=22, sub="stored")).arrange(RIGHT, buff=1.0)
        lg = chip("login: hash what was typed, compare", BLUE, 20)
        tm = tpanel(out("cat plain.txt"), 19)
        fit(VGroup(flow, lg, tm).arrange(DOWN, buff=0.4))
        a = [arrow(flow[0], flow[1], how="right"), arrow(flow[1], flow[2], how="right")]
        self.add(t)
        self.L(0, FadeIn(flow), [GrowArrow(x) for x in a])
        self.L(1, rise(lg))
        self.L(2, rise(tm))
        self.L(3, Create(b := VGroup(hl(tm.lines[1], RED), hl(tm.lines[3], RED))))
        self.L(4, swap(b, VGroup(hl(tm.lines[4], YELLOW), hl(tm.lines[4], YELLOW))))


class Dictionary(Sec):
    SID = "dictionary"

    def body(self):
        t = title("Guess, and go forwards")
        row = VGroup(*[box(s, 2.6, 0.95, c, size=22, sub=u) for s, c, u in (
            ("summer", BLUE, "a word"), ("Summer", BLUE, "a capital"), ("Summer2024", YELLOW, "a year"), ("Summer2024!", RED, "a symbol"))]).arrange(RIGHT, buff=0.6)
        c = py("wordlist.py", "for end in endings", "yield", 20)
        tm = tpanel(out("python3 wordlist.py"), 18)
        back = chip("digest to password: impossible.   guess to digest: easy", YELLOW, 21)
        fit(VGroup(back, row, c, tm).arrange(DOWN, buff=0.3))
        ars = [arrow(row[i], row[i + 1], how="right") for i in range(3)]
        self.add(t)
        self.L(0, rise(back))
        self.L(1, rise(row[0]), *[x for i in range(3) for x in ([GrowArrow(ars[i], run_time=0.6), FadeIn(row[i + 1], run_time=0.6)],)])
        self.L(2, rise(c), rise(tm))
        self.L(3, Indicate(tm.lines[1]))


class CrackPlain(Sec):
    SID = "crack_plain"

    def body(self):
        t = title("Attack 1: one hash tests everybody")
        c = py("crack.py", "for g in guesses():", 4, 19)
        tm = tpanel(out("python3 crack.py plain"), 20)
        r = chip("Summer2024!  upper case, digits, symbol: and still in a tiny list", YELLOW, 20)
        fit(VGroup(c, tm, r).arrange(DOWN, buff=0.35))
        reveal(tm, 1)
        self.add(t)
        self.L(0, rise(c), FadeIn(tm))
        self.L(1, Create(b := hl(lines(c, 2, 4), YELLOW)))
        self.L(2, show(tm, 1, 8), swap(b, hl(tm.lines[7], RED)))
        self.L(3, rise(r), swap(b, hl(tm.lines[1], YELLOW)))
        self.L(4, swap(b, hl(tm.lines[6], GREEN)))


class Tables(Sec):
    SID = "tables"

    def body(self):
        t = title("Work done once, used forever")
        a = box("huge word list", 3.2, 1.1, BLUE, size=22, sub="hashed in advance, sorted")
        lk = VGroup(*[box(f"leak {i}", 2.2, 0.75, RED, size=20) for i in (1, 2, 3)]).arrange(DOWN, buff=0.3)
        row = VGroup(a, lk).arrange(RIGHT, buff=2.4)
        rb = chip("rainbow table: more computing, much less storage", PURPLE, 21)
        fl = chip("the flaw: equal passwords give equal hashes, everywhere", RED, 22)
        fit(VGroup(row, rb, fl).arrange(DOWN, buff=0.5))
        ars = [arrow(a, x, how="right") for x in lk]
        self.add(t)
        self.L(0, rise(a))
        self.L(1, LaggedStart(*[FadeIn(x) for x in lk], lag_ratio=0.4, run_time=1.2), [GrowArrow(x) for x in ars])
        self.L(2, rise(rb))
        self.L(3, rise(fl))


class Salt(Sec):
    SID = "salt"

    def body(self):
        t = title("Repair 1: a salt per user")
        flow = VGroup(box("16 random bytes", 3.0, 0.85, PURPLE, size=20, sub="the salt, stored in clear"), T("+", 30), box("password", 2.4, 0.85, YELLOW, size=20),
                      T("->", 26, DIM, mono=True), box("SHA-256", 2.4, 0.85, BLUE, size=20)).arrange(RIGHT, buff=0.35)
        tm = tpanel(cut(out("cat salted.txt")), 21, head=ENV + "  # digits shortened with ..")
        n1 = chip("a table in advance would need one copy per salt", GREEN, 20)
        n2 = chip("not the user name, not one salt for the whole site", RED, 20)
        fit(VGroup(flow, tm, VGroup(n1, n2).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(flow))
        self.L(1, rise(tm), Indicate(flow[0]))
        self.L(2, Create(b := VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[3], GREEN))))
        self.L(3, FadeOut(b), rise(n1))
        self.L(4, rise(n2))


class CrackSalted(Sec):
    SID = "crack_salted"

    def body(self):
        t = title("Attack 2: salted SHA-256")
        c = py("crack.py", "for user, salt, digest in rows", 7, 18)
        tm = tpanel(out("python3 crack.py salted"), 19)
        two = VGroup(chip("salt: no shared work between users", GREEN, 20), chip("salt: a guess is as cheap as before", RED, 20)).arrange(RIGHT, buff=0.35)
        fit(VGroup(VGroup(c, tm).arrange(RIGHT, buff=0.35), two).arrange(DOWN, buff=0.45))
        reveal(tm, 1)
        self.add(t)
        self.L(0, rise(c), FadeIn(tm))
        self.L(1, Create(b := hl(c.lines[0], YELLOW)))
        self.L(2, show(tm, 1, 8), swap(b, hl(tm.lines[7], RED)))
        self.L(3, FadeOut(b), rise(two[0]), rise(two[1]))
        self.L(4, Indicate(two[1], color=RED))


class Fast(Sec):
    SID = "fast"

    def body(self):
        t = title("The real problem: SHA-256 is fast")
        rows = [("Python, one core", 1.6, BLUE, "0.5 million/s  (measured, small VPS)"),
                ("OpenSSL, one core", 2.1, BLUE, "2 million/s  (measured, small VPS)"),
                ("RTX 4090", 6.4, RED, "20 billion/s  (published hashcat)")]
        g = VGroup()
        for n, w, c, l in rows:
            lab = T(n, 20)
            b = box("", w, 0.55, c)
            v = T(l, 18, c)
            r = VGroup(lab, b, v)
            b.move_to([w / 2 - 3.2, 0, 0])
            lab.next_to([-3.4, 0, 0], LEFT, buff=0)
            v.next_to(b, RIGHT, buff=0.2)
            g.add(r)
        for i, r in enumerate(g):
            r.shift(DOWN * 0.85 * i)
        cap = T("guesses per second, bars on a log scale", 16, DIM)
        tm = tpanel(out("openssl speed"), 18)
        k = chip("8 characters a-z 0-9:  36^8 / 20 billion per second = 141 seconds", YELLOW, 21)
        s = chip("make each check slow, on purpose", GREEN, 22)
        fit(VGroup(VGroup(cap, g).arrange(DOWN, buff=0.2), tm, k, s).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(cap))
        self.L(1, rise(g[0]), rise(tm), rise(g[1]))
        self.L(2, rise(g[2]))
        self.L(3, rise(k))
        self.L(4, rise(s))


class Pbkdf2(Sec):
    SID = "pbkdf2"

    def body(self):
        t = title("PBKDF2: do it many times")
        c = py("pbkdf2.py", "def pbkdf2_block", "return result", 19)
        us = VGroup(*[box(s, 1.7, 0.7, BLUE, size=20) for s in ("U1", "U2", "U3", "...")]).arrange(RIGHT, buff=0.8)
        x = box("xor of all: the key", 6.0, 0.6, GREEN, size=20)
        ch = VGroup(us, x).arrange(DOWN, buff=0.45)
        tm = tpanel(out("python3 pbkdf2.py"), 18)
        fit(VGroup(c, ch, tm).arrange(DOWN, buff=0.28))
        ars = [arrow(us[i], us[i + 1], how="right") for i in range(3)]
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(c), LaggedStart(*[FadeIn(u) for u in us], lag_ratio=0.4, run_time=1.5), FadeIn(x))
        self.L(2, [GrowArrow(a) for a in ars])
        self.L(3, rise(tm))
        self.L(4, Create(hl(c.lines[3], YELLOW)))


class Pbkdf2Weak(Sec):
    SID = "pbkdf2_weak"

    def body(self):
        t = title("What PBKDF2 costs, and whom")
        tm = tpanel(out("python3 cost.py", 0, 4), 19, head=ENV + "  # shortened")
        pay = chip("user: once per login.   attacker: for every guess", GREEN, 21)
        grid = VGroup(*[box("", 0.36, 0.36, RED) for _ in range(48)]).arrange_in_grid(4, 12, buff=0.08)
        gl = T("a GPU: thousands of small cores,\neach with its own PBKDF2", 20, DIM)
        need = chip("no memory needed: cheap to run in parallel", RED, 21)
        fit(VGroup(tm, pay, need, VGroup(grid, gl).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, rise(tm), Create(b := VGroup(hl(tm.lines[1], BLUE), hl(tm.lines[4], YELLOW))))
        self.L(1, FadeOut(b), rise(pay))
        self.L(2, rise(need))
        self.L(3, LaggedStart(*[FadeIn(x) for x in grid], lag_ratio=0.04, run_time=2), FadeIn(gl))
        self.L(4, 0.3)


class Scrypt(Sec):
    SID = "scrypt"

    def body(self):
        t = title("scrypt: make it need memory")
        arr = cells([f"V{i}" for i in range(12)], w=0.95, h=0.75, color=BLUE, size=18)
        s1 = T("1. fill: each block is computed from the one before", 21, BLUE)
        s2 = T("2. jump: the data decides which block is read next", 21, YELLOW)
        keep = VGroup(box("keep the array", 4.6, 0.95, GREEN, size=21, sub="one read per jump"),
                      box("throw it away", 4.6, 0.95, RED, size=21, sub="compute blocks again, every time")).arrange(RIGHT, buff=0.5)
        gpu = chip("thousands of cores x 16 MiB each: out of memory first", GREEN, 21)
        fit(VGroup(s1, arr, s2, keep, gpu).arrange(DOWN, buff=0.38))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(s1), LaggedStart(*[FadeIn(x, shift=RIGHT * 0.1) for x in arr], lag_ratio=0.3, run_time=2.5))
        b = hl(arr[7], YELLOW, buff=0.02)
        self.L(2, FadeIn(s2), Create(b, run_time=0.5), *[b.animate(run_time=0.5).move_to(arr[i]) for i in (2, 10, 5, 0, 8)])
        self.L(3, rise(keep[0]), rise(keep[1]))
        self.L(4, rise(gpu))


class ScryptParams(Sec):
    SID = "scrypt_params"

    def body(self):
        t = title("N, r and p")
        ps = VGroup(box("N", 3.4, 0.95, BLUE, size=24, sub="number of blocks"), box("r", 3.4, 0.95, BLUE, size=24, sub="size of a block"),
                    box("p", 3.4, 0.95, PURPLE, size=24, sub="repetitions")).arrange(RIGHT, buff=0.4)
        f = T("memory = 128 * N * r = 128 * 16384 * 8 = 16 MiB", 24, YELLOW, mono=True)
        o = out("python3 cost.py")
        tm = tpanel([o[0]] + o[5:], 19, head=ENV + "  # shortened: scrypt rows")
        ow = chip("OWASP: N=2^17 p=1 (128 MiB) ... N=2^14 p=5 (16 MiB), all r=8", GREEN, 20)
        fit(VGroup(ps, f, tm, ow).arrange(DOWN, buff=0.32))
        self.add(t)
        self.L(0, LaggedStart(*[rise(x) for x in ps], lag_ratio=0.6, run_time=3))
        self.L(1, FadeIn(f))
        self.L(2, rise(tm), Create(b := hl(lines(tm, 1, 5), BLUE)))
        self.L(3, rise(ow))
        self.L(4, swap(b, hl(tm.lines[5], GREEN)))


class Verify(Sec):
    SID = "verify"

    def body(self):
        t = title("Check against the RFC")
        a = tpanel(["$ openssl kdf -keylen 32 -kdfopt pass:password -kdfopt salt:NaCl \\", "    -kdfopt n:1024 -kdfopt r:8 -kdfopt p:16 SCRYPT"] + out("openssl kdf")[1:2], 18, head=ENV + "  # command wrapped")
        p = out("python3 -c 'import hashlib")
        b_ = tpanel(["$ python3 -c '... hashlib.scrypt(b\"password\", salt=b\"NaCl\", n=1024, r=8, p=16, ...)'", p[1]], 18, head="# command shortened")
        k = chip("same bytes: FDBABE1C...  (RFC 7914, section 12)", GREEN, 21)
        w = chip("a wrong parameter gives no error, only a different hash", RED, 21)
        fit(VGroup(a, b_, k, w).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(a), rise(b_))
        self.L(2, [Create(hl(a.lines[2], GREEN)), Create(hl(b_.lines[1], GREEN))], rise(k))
        self.L(3, rise(w))


class CrackScrypt(Sec):
    SID = "crack_scrypt"

    def body(self):
        t = title("Attack 3: scrypt")
        tm = tpanel(out("python3 crack.py scrypt"), 20)
        cmpb = VGroup(box("SHA-256", 4.4, 1.0, RED, size=22, sub="whole list: under 1 second per user"), box("scrypt", 4.4, 1.0, GREEN, size=22, sub="whole list: about 41 hours per user")).arrange(RIGHT, buff=0.5)
        fit(VGroup(tm, cmpb).arrange(DOWN, buff=0.5))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 8), Create(b := hl(tm.lines[7], GREEN)))
        self.L(2, show(tm, 8, 9), swap(b, hl(tm.lines[8], GREEN)), rise(cmpb))
        self.L(3, swap(b, hl(tm.lines[4], RED)))
        self.L(4, Indicate(tm.lines[4], color=RED))


class Argon2(Sec):
    SID = "argon2"

    def body(self):
        t = title("Argon2id", "RFC 9106, not run here")
        ps = VGroup(box("m", 3.2, 0.95, BLUE, size=24, sub="memory in KiB"), box("t", 3.2, 0.95, YELLOW, size=24, sub="passes over the memory"),
                    box("p", 3.2, 0.95, PURPLE, size=24, sub="parallel lanes")).arrange(RIGHT, buff=0.4)
        idv = chip("Argon2id = resists side channels + resists GPUs", GREEN, 21)
        rows = VGroup(T("OWASP minimum      m = 19 MiB   t = 2   p = 1", 20, FG, mono=True),
                      T("RFC 9106, first    m =  2 GiB   t = 1   p = 4", 20, FG, mono=True),
                      T("RFC 9106, second   m = 64 MiB   t = 3   p = 4", 20, FG, mono=True)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        lib = chip("needs OpenSSL 3.2+ or, for example, libsodium", YELLOW, 20)
        bc = chip("bcrypt: old systems only; reads 72 bytes at most", DIM, 20)
        fit(VGroup(ps, idv, rows, VGroup(lib, bc).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.4), top=2.2)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(*[rise(x) for x in ps], lag_ratio=0.6, run_time=3))
        self.L(2, rise(idv))
        self.L(3, FadeIn(rows))
        self.L(4, rise(lib))
        self.L(5, rise(bc))


class Record(Sec):
    SID = "record"

    def body(self):
        t = title("One line that explains itself")
        o = out("python3 store.py", 0, 3)
        tm = tpanel(o, 18, head=ENV + "  # shortened")
        rec = o[1].split()[1].split("$")
        parts = VGroup(*[box(s, w, 1.0, c, size=20, sub=u) for s, w, c, u in (
            (rec[1], 2.0, BLUE, "algorithm"), (rec[2], 3.0, YELLOW, "parameters"), (rec[3][:10] + "..", 2.8, PURPLE, "salt"),
            (rec[4][:10] + "..", 2.8, GREEN, "hash"))]).arrange(RIGHT, buff=0.25)
        sh = tpanel(["$ openssl passwd -6 -salt Zk3nQ8sVt1 Summer2024!", out("openssl passwd")[1][:44] + ".."], 18, head="# output shortened with ..")
        ys = chip("Ubuntu 24.04 default: $y$ = yescrypt", BLUE, 20)
        ck = chip("check: read the parameters, compute again, compare", GREEN, 20)
        fit(VGroup(tm, parts, sh, VGroup(ys, ck).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, rise(tm))
        self.L(1, LaggedStart(*[rise(x) for x in parts], lag_ratio=0.6, run_time=3))
        self.L(2, Create(hl(parts[1], YELLOW)))
        self.L(3, rise(sh), rise(ys))
        self.L(4, rise(ck))


class Login(Sec):
    SID = "login"

    def body(self):
        t = title("Three details of a login")
        c = py("store.py", "def login", 9, 18)
        k = py("store.py", "good = hmac", 1, 18)
        tm = tpanel(out("python3 store.py", 3, 8), 18, head=ENV + "  # shortened")
        fit(VGroup(k, c, tm).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, rise(c))
        self.L(1, rise(k), Create(b := hl(k.lines[0], YELLOW)))
        self.L(2, rise(tm), swap(b, VGroup(hl(c.lines[2], BLUE), hl(tm.lines[3], BLUE))))
        self.L(3, Indicate(tm.lines[3], color=RED))
        self.L(4, swap(b, VGroup(hl(lines(c, 5, 8), GREEN), hl(tm.lines[4], GREEN))))
        self.L(5, swap(b, VGroup(hl(c.lines[6], GREEN), hl(tm.lines[5], GREEN))))


class Around(Sec):
    SID = "around"

    def body(self):
        t = title("Around the hash")
        its = [("pepper: one secret key, kept outside the database", PURPLE, "only the database leaks: guessing cannot even start"),
               ("limit the login rate", YELLOW, "a slow hash costs your server memory and CPU, too"),
               ("no symbol rules, no forced changes", BLUE, "NIST SP 800-63B-4: check against a list of known bad passwords"),
               ("allow long passwords", GREEN, "NIST: at least 15 characters if it is the only factor")]
        g = VGroup(*[box(a, 10.0, 1.0, c, size=23, sub=s) for a, c, s in its]).arrange(DOWN, buff=0.25)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for k in range(4):
            self.L(k + 1, rise(g[k]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        its = [("a leak means offline guessing: SHA-256 lost 5 of 6 in under a second", RED),
               ("salt: every hash unique, no tables, no shared work", YELLOW),
               ("slow: PBKDF2 costs time; scrypt and Argon2 cost time and memory", BLUE),
               ("new code: Argon2id, parameters in the record, upgrade at login", GREEN),
               ("next: crypto10, secure boot chains", PURPLE)]
        g = VGroup(*[chip(s, c, 23) for s, c in its]).arrange(DOWN, buff=0.35)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, rise(g[k]))
