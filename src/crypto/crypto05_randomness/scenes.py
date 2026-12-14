"""crypto05 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, kernel 6.8, gcc/g++ 13.3, glibc 2.39, Python 3.12). Panels showing part of
the output say so. Code excerpts are from the demo files (condensed where marked)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, glibc 2.39)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def c_(lines, size=19, head="example (hand-written)", lang="c"):
    return code(lines, size, head=head, language=lang)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  05", 20, BLUE, weight="BOLD")
        big = T("Randomness", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        uses = VGroup(*[chip(s, DIM, 20) for s in ("keys", "nonces", "session tokens", "reset links")]).arrange(RIGHT, buff=0.25)
        uses.next_to(bar, DOWN, buff=0.4)
        warn = T("predictable randomness = no security", 28, RED).next_to(uses, DOWN, buff=0.35)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("crack a time seed", "predict rand()", "clone mt19937")]).arrange(RIGHT, buff=0.25)
        t1.next_to(warn, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, GREEN, 20) for s in ("getrandom()", "/dev/urandom", "libraries", "2 classic mistakes")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  kernel 6.8  ·  glibc 2.39  ·  Python 3.12  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, uses, warn, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT),
               LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in uses], lag_ratio=0.3, run_time=1.4))
        self.L(1, FadeIn(warn, shift=UP * 0.2))
        self.L(2, Indicate(big, color=BLUE, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.5))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- two kinds
class TwoKinds(Sec):
    SID = "two_kinds"

    def body(self):
        t = title("Two kinds of random number generator")
        st = box("state", 1.8, 1.0, BLUE, size=24)
        f = box("step()", 1.8, 1.0, PURPLE, size=24)
        o = box("output", 1.8, 1.0, GREEN, size=24)
        flow = VGroup(st, f, o).arrange(RIGHT, buff=1.0)
        seed = T("same seed -> same sequence (replayable)", 22, YELLOW)
        stat = box("statistical PRNG", 5.6, 1.5, YELLOW, size=24, sub="rand(), mt19937, Python random\npasses statistical tests", subsize=17)
        cs = box("CSPRNG", 5.6, 1.5, GREEN, size=24, sub="output gives no clue about the next bit\n(+ a leaked state hides earlier output)", subsize=17)
        row = VGroup(stat, cs).arrange(RIGHT, buff=0.5)
        fit(VGroup(flow, seed, row).arrange(DOWN, buff=0.45))
        a1, a2 = arrow(st, f), arrow(f, o)

        self.add(t)
        self.L(0, FadeIn(st), GrowArrow(a1), FadeIn(f), GrowArrow(a2), FadeIn(o))
        self.L(1, FadeIn(seed, shift=UP * 0.2))
        self.L(2, FadeIn(stat, shift=UP * 0.2))
        self.L(3, FadeIn(cs, shift=UP * 0.2))
        self.L(4, Indicate(cs[1][1], color=GREEN))
        cross = Line(stat.get_corner(UP + LEFT), stat.get_corner(DOWN + RIGHT), color=RED, stroke_width=5)
        self.L(5, Create(cross))



# ---------------------------------------------------------------- token bug
TOKEN_SRC = ["static void token(char *out) {",
             "    sprintf(out, \"%08x%08x%08x%08x\", rand(), rand(), rand(), rand());",
             "}",
             "int main(void) {",
             "    srand((unsigned)time(NULL));   // the seed is the current second",
             "    char t[40];",
             "    token(t);",
             "    printf(\"reset token for alice: %s\\n\", t);   // alice sees her own token",
             "    token(t);",
             "    printf(\"reset token for admin: %s\\n\", t);   // the admin's token stays secret",
             "    ..."]


class TokenBug(Sec):
    SID = "token_bug"

    def body(self):
        t = title("A token from rand(), seeded with the time")
        c = c_(TOKEN_SRC, 18, head="demo/token.c (excerpt)")
        n1 = chip("looks like 128 bits ...", YELLOW, 20)
        n2 = chip("... but only as many tokens as seeds", RED, 20)
        n3 = chip("seed = time(NULL): known to a few seconds", RED, 20)
        notes = VGroup(n1, n2, n3).arrange(RIGHT, buff=0.25)
        fit(VGroup(c, notes).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[4], RED)
        self.L(1, Create(b), Indicate(c.lines[1], color=YELLOW))
        self.L(2, swap(b, hl(VGroup(*c.lines[6:10]), YELLOW)))
        self.L(3, FadeIn(n1), FadeIn(n2))
        self.L(4, swap(b, hl(c.lines[4], RED)), FadeIn(n3))


# ---------------------------------------------------------------- crack
CRACK_SRC = ["// try every second of the last 24 hours as the seed",
             "for (unsigned s = now; s > now - 86400; --s) {",
             "    tries++;",
             "    srand(s);",
             "    token(t);",
             "    if (strcmp(t, argv[1]) == 0) {",
             "        token(t);   // the next token from the same generator",
             "        ..."]
CRACK_OUT = ["$ ./token | tee tokens.txt",
             "reset token for alice: 7abf8fc509f8b5552ce1163b2f91a4f1",
             "reset token for admin: 74353a0d17cf0dc077562b106dcbae60",
             "$ ./crack $(sed -n 's/.*alice: //p' tokens.txt)",
             "seed found: 1797289039 (0 seconds ago, 1 tries)",
             "predicted admin token:  74353a0d17cf0dc077562b106dcbae60",
             "$ ./crack 00000000000000000000000000000000",
             "not found: tried all 86400 seeds of the last 24 hours in 161 ms"]


class TokenCrack(Sec):
    SID = "token_crack"

    def body(self):
        t = title("Cracking it: try every second")
        c = c_(CRACK_SRC, 18, head="demo/crack.c (excerpt)")
        tm = term(CRACK_OUT, 18, head=ENV)
        deb = chip("2008, Debian OpenSSL: the PID was practically the only seed -> ~32k keys per type", YELLOW, 18)
        fit(VGroup(c, tm, deb).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        b = hl(c.lines[1])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[3:6]))))
        self.L(2, FadeOut(b), FadeIn(tm), show(tm, 0, 5))
        b2 = VGroup(hl(tm.lines[2], GREEN), hl(tm.lines[5], GREEN))
        self.L(3, show(tm, 5, 6), Create(b2))
        self.L(4, FadeOut(b2), show(tm, 6, 8), Create(b2 := hl(tm.lines[7], RED)))
        self.L(5, FadeIn(deb, shift=UP * 0.2))


# ---------------------------------------------------------------- glibc rand
GL_SRC = ["srand((unsigned)time(NULL) ^ 0x5eed);   // the attacker never learns this",
          "for (int i = 0; i < N; i++)",
          "    o[i] = rand();",
          "for (int i = 31; i < N; i++) {",
          "    int guess = (o[i - 31] + o[i - 3]) & 0x7fffffff;",
          "    if (guess == o[i]) exact++;",
          "    else if (((guess + 1) & 0x7fffffff) == o[i]) off_by_one++;",
          "    else wrong++;",
          "}"]
GL_OUT = ["$ ./glibc_next",
          "predicted 969 outputs: 713 exact, 256 off by one, 0 wrong",
          "o[40] = 507173021, guess = 507173021"]


class GlibcRand(Sec):
    SID = "glibc_rand"

    def body(self):
        t = title("glibc rand() leaks its own state")
        seq = cells(["...", "o[i-31]", "...", "o[i-3]", "o[i-2]", "o[i-1]", "o[i]"], w=1.35, h=0.65, size=18)
        for k in (1, 3):
            seq[k][0].set_stroke(YELLOW)
        seq[6][0].set_stroke(GREEN)
        form = T("o[i] = o[i-31] + o[i-3]   (mod 2^31, maybe +1)", 24, GREEN, mono=True)
        c = c_(GL_SRC, 18, head="demo/glibc_next.c (excerpt)")
        tm = term(GL_OUT, 19, head=ENV)
        fit(VGroup(VGroup(seq, form).arrange(DOWN, buff=0.25), c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(seq))
        self.L(1, Indicate(seq[1], color=YELLOW), Indicate(seq[3], color=YELLOW), FadeIn(form))
        self.L(2, Indicate(form, color=YELLOW))
        b = hl(VGroup(*c.lines[0:3]))
        self.L(3, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(4, swap(b, hl(c.lines[4], GREEN)))
        self.L(5, FadeOut(b), FadeIn(tm), show(tm, 0, 3))
        two = chip("after 31 outputs: every next value is one of 2 candidates", RED, 19)
        two.move_to(c)
        self.L(6, FadeOut(c), FadeIn(two))


# ---------------------------------------------------------------- mt intro
class MtIntro(Sec):
    SID = "mt_intro"

    def body(self):
        t = title("std::mt19937, the Mersenne Twister")
        per = T("period 2^19937 - 1", 26, GREEN)
        words = cells(["x0", "x1", "x2", "x3", "...", "x622", "x623"], w=1.2, h=0.65, size=18)
        wl = T("state: 624 words x 32 bits", 20, DIM).next_to(words, UP, buff=0.12)
        temper = box("temper(x)", 3.2, 0.9, PURPLE, size=22, sub="shifts, masks, XORs")
        out = box("output", 2.0, 0.9, GREEN, size=22)
        tw = chip("all 624 used -> twist: 624 new words", YELLOW, 20)
        pipe = VGroup(temper, out).arrange(RIGHT, buff=0.9)
        inv = chip("every tempering step is invertible", RED, 22)
        leak = chip("each output = one full state word", RED, 22)
        fit(VGroup(per, VGroup(wl, words), pipe, tw, VGroup(inv, leak).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.35))
        a1 = arrow(words[0], temper, how="down")
        a2 = arrow(temper, out)
        self.add(t)
        self.L(0, FadeIn(per, shift=UP * 0.2))
        self.L(1, Indicate(per, color=GREEN))
        self.L(2, FadeIn(wl), FadeIn(words), GrowArrow(a1), FadeIn(temper), GrowArrow(a2), FadeIn(out))
        self.L(3, FadeIn(tw, shift=UP * 0.2))
        self.L(4, FadeIn(inv, shift=UP * 0.2))
        self.L(5, FadeIn(leak, shift=UP * 0.2))


# ---------------------------------------------------------------- untemper
UT_SRC = ["// mt19937 tempers each state word before returning it:",
          "//   y ^= y >> 11;  y ^= (y << 7) & 0x9d2c5680;",
          "//   y ^= (y << 15) & 0xefc60000;  y ^= y >> 18;",
          "static uint32_t untemper(uint32_t y) {",
          "    y ^= y >> 18;",
          "    y ^= (y << 15) & 0xefc60000u;",
          "    uint32_t x = y;",
          "    for (int i = 0; i < 4; ++i)          // 7 more correct bits per round",
          "        x = y ^ ((x << 7) & 0x9d2c5680u);",
          "    x ^= x >> 11;",
          "    x ^= x >> 22;",
          "    return x;",
          "}"]


class Untemper(Sec):
    SID = "untemper"

    def body(self):
        t = title("Undoing the tempering")
        c = c_(UT_SRC, 20, head="demo/mt_predict.cpp (excerpt, comment condensed)", lang="cpp")
        alg = chip("no key, no brute force: just algebra", GREEN, 22)
        fit(VGroup(c, alg).arrange(DOWN, buff=0.3))
        self.add(t)
        b = hl(VGroup(*c.lines[3:13]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(c.lines[4], GREEN)))
        self.L(2, swap(b, hl(c.lines[5], GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[6:9]), PURPLE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[9:11]), BLUE)))
        self.L(5, FadeOut(b), FadeIn(alg, shift=UP * 0.2))


# ---------------------------------------------------------------- clone
CL_SRC = ["std::random_device rd;",
          "std::mt19937 victim(rd());          // seed unknown",
          "uint32_t seen[624];                 // what the attacker sees",
          "for (auto& v : seen) v = victim();",
          "std::stringstream state;",
          "for (uint32_t v : seen) state << untemper(v) << ' ';",
          "state << 624;                       // libstdc++: position",
          "std::mt19937 clone;",
          "state >> clone;"]
CL_OUT = ["$ ./mt_predict",
          "observed: d206d811 7870bbf6 35bfa20b ... (624 outputs)",
          "state loaded: yes",
          "predicted b98182be   actual b98182be   match",
          "predicted 92490dc8   actual 92490dc8   match",
          "predicted f81b6e15   actual f81b6e15   match",
          "predicted f7b0cf07   actual f7b0cf07   match",
          "predicted 7fbc64db   actual 7fbc64db   match"]


class MtClone(Sec):
    SID = "mt_clone"

    def body(self):
        t = title("Cloning a std::mt19937 from 624 outputs")
        c = c_(CL_SRC, 19, head="demo/mt_predict.cpp (excerpt, condensed)", lang="cpp")
        tm = term(CL_OUT, 19, head="bash  (small VPS: Ubuntu 24.04, g++ 13.3, libstdc++ 13)")
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[2:4]))))
        self.L(2, swap(b, hl(c.lines[5], PURPLE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[6:9]), YELLOW)))
        self.L(4, FadeOut(b), FadeIn(tm), show(tm, 0, 8))
        self.L(5, Create(hl(VGroup(*tm.lines[3:8]), GREEN)))


# ---------------------------------------------------------------- python
PY_SRC = ["victim = random.Random(secrets.randbits(64))          # unknown seed",
          "seen = [victim.getrandbits(32) for _ in range(624)]   # observed",
          "clone = random.Random()",
          "clone.setstate((3, tuple(untemper(v) for v in seen) + (624,), None))"]
PY_OUT = ["$ python3 mt_predict.py",
          "predicted: ['e3898168', 'febdf02d', 'fcf6159b', '276c496c', 'b565db45']",
          "actual:    ['e3898168', 'febdf02d', 'fcf6159b', '276c496c', 'b565db45']",
          "next randint(1, 6) rolls, predicted: [4, 4, 2, 6, 3, 6, 1, 6, 3, 3]",
          "next randint(1, 6) rolls, actual:    [4, 4, 2, 6, 3, 6, 1, 6, 3, 3]"]


class MtPython(Sec):
    SID = "mt_python"

    def body(self):
        t = title("Python's random is a Mersenne Twister too")
        c = code(PY_SRC, 19, head="demo/mt_predict.py (excerpt)", language="python")
        tm = term(PY_OUT, 19, head="bash  (small VPS: Python 3.12)")
        doc = chip("Python docs: random \"should not be used for security purposes\" -> use secrets", YELLOW, 19)
        fit(VGroup(c, tm, doc).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:4]))
        self.L(1, Create(b))
        self.L(2, [FadeOut(b), FadeIn(tm), show(tm, 0, 3)])
        self.L(3, show(tm, 3, 5), Create(hl(VGroup(*tm.lines[3:5]), GREEN)))
        self.L(4, FadeIn(doc, shift=UP * 0.2))


# ---------------------------------------------------------------- csprng
class Csprng(Sec):
    SID = "csprng"

    def body(self):
        t = title("The kernel's CSPRNG (simplified)")
        src = VGroup(*[chip(s, DIM, 19) for s in ("interrupt timing", "disk / input events", "RDRAND / RDSEED")]).arrange(DOWN, buff=0.2)
        pool = box("entropy pool", 3.0, 1.2, BLUE, size=22, sub="mixed with a hash")
        crng = box("ChaCha20-based CRNG", 3.6, 1.2, GREEN, size=22, sub="since kernel 4.8")
        outs = VGroup(*[chip(s, YELLOW, 19) for s in ("getrandom()", "/dev/urandom", "/dev/random")]).arrange(DOWN, buff=0.2)
        row = VGroup(src, pool, crng, outs).arrange(RIGHT, buff=0.7)
        n1 = chip("output does not reveal the key: that would break the cipher", PURPLE, 19)
        n2 = chip("reseeded over time; old keys erased", PURPLE, 19)
        fit(VGroup(row, n1, n2).arrange(DOWN, buff=0.4))
        a1 = VGroup(*[arrow(s, pool) for s in src])
        a2 = arrow(pool, crng, color=GREEN)
        a3 = VGroup(*[arrow(crng, o, color=YELLOW) for o in outs])
        self.add(t)
        self.L(0, FadeIn(crng))
        self.L(1, LaggedStart(*[FadeIn(s) for s in src], lag_ratio=0.3, run_time=1.2), [GrowArrow(a) for a in a1])
        self.L(2, FadeIn(pool), GrowArrow(a2), Indicate(crng, color=GREEN))
        self.L(3, FadeIn(n1, shift=UP * 0.2))
        self.L(4, FadeIn(n2, shift=UP * 0.2))
        self.L(5, [GrowArrow(a) for a in a3], FadeIn(outs))


# ---------------------------------------------------------------- interfaces
class Interfaces(Sec):
    SID = "interfaces"

    def body(self):
        t = title("Three ways to ask the kernel")
        g = box("getrandom(buf, n, 0)", 4.0, 1.5, GREEN, size=22, sub="Linux 3.17+; urandom source;\nblocks only until seeded at boot", subsize=16)
        u = box("/dev/urandom", 4.0, 1.5, BLUE, size=22, sub="everywhere;\nnever blocks", subsize=16)
        r = box("/dev/random", 4.0, 1.5, DIM, size=22, sub="old advice: \"blocks when\nentropy is low, more secure\"", subsize=16)
        row = VGroup(g, u, r).arrange(RIGHT, buff=0.3)
        man = code(["Since Linux 5.6, the O_NONBLOCK flag is ignored as /dev/random",
                    "will no longer block except during early boot ..."], 19,
                   head="man 4 random (Linux man-pages 6.7), quoted", language="text")
        pref = chip("prefer getrandom(): no fd, never returns unseeded output", GREEN, 20)
        fit(VGroup(row, man, pref).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(g, shift=UP * 0.2))
        self.L(2, FadeIn(u, shift=UP * 0.2))
        self.L(3, FadeIn(r, shift=UP * 0.2))
        self.L(4, FadeIn(man, shift=UP * 0.2))
        self.L(5, FadeIn(pref, shift=UP * 0.2), Indicate(g, color=GREEN))


# ---------------------------------------------------------------- getrandom
GR_SRC = ["unsigned char key[32];",
          "// flags 0: the urandom source; blocks only until the pool is initialized at boot.",
          "// Requests of up to 256 bytes are never partial once it is.",
          "ssize_t n = getrandom(key, sizeof key, 0);",
          "if (n != (ssize_t)sizeof key) {",
          "    perror(\"getrandom\");",
          "    return 1;",
          "}"]
GR_OUT = ["$ ./getrandom",
          "got 32 bytes: aab2a7703817ab62105f610994a6f1ccde98693f7db1c615967a99ca90455cb9",
          "$ strace -e trace=getrandom ./getrandom",
          "getrandom(\"\\xf1\\xcd\\x11\\xda\\x97 ... \\x0e\\xa0\", 32, 0) = 32",
          "getrandom(\"\\x5c\\x12\\xbb\\xff\\x47\\x5c\\x2a\\x29\", 8, GRND_NONBLOCK) = 8",
          "got 32 bytes: f1cd11da97dbb09d6d0e5b1cae6ac53e374ef5ce9162b4a0ece2db8bf7200ea0",
          "$ head -c 16 /dev/urandom | od -An -tx1",
          " 07 4c 3f 06 4c 59 20 7f 3b 14 fe 85 cb cd ac ee"]


class GetRandom(Sec):
    SID = "getrandom"

    def body(self):
        t = title("getrandom(): a 256-bit key")
        c = c_(GR_SRC, 18, head="demo/getrandom.c (excerpt)")
        tm = term(GR_OUT, 17, head=ENV + "  (first strace line shortened: ...)")
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[3], GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[1:3]), YELLOW)), Indicate(VGroup(*c.lines[4:8]), color=YELLOW))
        self.L(3, FadeIn(tm), show(tm, 0, 4), swap(b, hl(tm.lines[3], GREEN)))
        self.L(4, show(tm, 4, 6), swap(b, hl(tm.lines[4], DIM)))
        self.L(5, show(tm, 6, 8), swap(b, hl(tm.lines[7], BLUE)))


# ---------------------------------------------------------------- entropy
EN_OUT = ["$ cat /proc/sys/kernel/random/entropy_avail /proc/sys/kernel/random/poolsize",
          "256",
          "256"]


class Entropy(Sec):
    SID = "entropy"

    def body(self):
        t = title("Does randomness run out?")
        tm = term(EN_OUT, 20, head=ENV)
        old = box("old advice: watch entropy_avail, wait when low", 8.6, 0.8, DIM, size=20)
        no = box("seeded once -> output never runs out", 8.6, 0.8, GREEN, size=20)
        risk = box("real risk: early boot, freshly cloned VMs", 8.6, 1.1, RED, size=20, sub="getrandom() waits; /dev/urandom does not")
        rule = chip("random(7): no primitive needs more than 256 bits of seed per key", BLUE, 19)
        fit(VGroup(tm, old, no, risk, rule).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 3))
        self.L(1, FadeIn(old, shift=UP * 0.2))
        self.L(2, FadeIn(no, shift=UP * 0.2))
        self.L(3, FadeIn(risk, shift=UP * 0.2))
        self.L(4, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- libraries
LIB_OUT = ["$ strace -e trace=getrandom python3 -c 'import secrets; print(secrets.token_hex(16))' 2>&1 | tail -3",
           "getrandom(\"\\xd5\\x44\\xb6\\xea\\xa6\\x6e\\x76\\x50\\x8e\\x2d\\x5d\\xd4\\x0a\\x26\\xc7\\x73\", 16, 0) = 16",
           "d544b6eaa66e76508e2d5dd40a26c773",
           "$ strace -f -e trace=getrandom,openat ./rd 2>&1 | grep -v -E 'ld.so|/lib/'",
           "getrandom(\"\\x6f\\x96\\x8f\\x30\\x41\\x6f\\x1b\\xf4\", 8, GRND_NONBLOCK) = 8",
           "random_device: bfe572be 1fe66017, entropy() = 32",
           "$ grep -o -w -E 'rdrand|rdseed' /proc/cpuinfo | sort | uniq -c",
           "      2 rdrand",
           "      2 rdseed",
           "$ strace -f -e trace=getrandom,openat ./rd /dev/urandom 2>&1 | grep -v -E 'ld.so|/lib/'",
           "getrandom(\"\\xf7\\xa8\\xd4\\x4e\\x13\\x3d\\x03\\x26\", 8, GRND_NONBLOCK) = 8",
           "openat(AT_FDCWD, \"/dev/urandom\", O_RDONLY) = 3",
           "random_device: 9058572e af78d062, entropy() = 32"]


class Libraries(Sec):
    SID = "libraries"

    def body(self):
        t = title("What the libraries use")
        tm = term(LIB_OUT, 16, head=ENV + "  (exit lines left out)")
        note = chip("random_device: for seeds; may be deterministic on some platforms", YELLOW, 19)
        fit(VGroup(tm, note).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[2], GREEN))
        self.L(1, show(tm, 0, 3), Create(b))
        self.L(2, show(tm, 3, 6), swap(b, hl(tm.lines[4], DIM)))
        self.L(3, show(tm, 6, 9), swap(b, hl(VGroup(*tm.lines[7:9]), YELLOW)))
        self.L(4, show(tm, 9, 13), swap(b, hl(tm.lines[11], BLUE)))
        self.L(5, FadeOut(b), FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- seed mistake
class SeedMistake(Sec):
    SID = "seed_mistake"

    def body(self):
        t = title("Mistake 1: \"mt19937 + random_device = secure\"")
        c = code(["std::random_device rd;", "std::mt19937 g(rd());   // ONE 32-bit seed"], 24, head="example (hand-written)")
        big = box("2^19937 possible states", 5.6, 0.9, BLUE, size=22)
        small = box("2^32 reachable (about 4.3 billion)", 5.6, 0.9, RED, size=22)
        states = VGroup(big, small).arrange(DOWN, buff=0.3)
        n1 = chip("search all seeds from a few outputs: feasible on a laptop", RED, 20)
        n2 = chip("perfect seed? 624 outputs still clone it", RED, 20)
        fix = chip("fix: a CSPRNG for anything an attacker must not guess", GREEN, 22)
        fit(VGroup(c, states, n1, n2, fix).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(hl(c.lines[1], RED)))
        self.L(2, FadeIn(big), FadeIn(small))
        self.L(3, FadeIn(n1, shift=UP * 0.2))
        self.L(4, FadeIn(n2, shift=UP * 0.2))
        self.L(5, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- bias
BIAS_OUT = ["$ ./bias",
            "byte % 100, 10000000 draws:      0..55 avg 117220   56..99 avg 78084",
            "rejection (b < 200), 10000000:  0..55 avg 99967   56..99 avg 100042",
            "uniform would be 100000 per value"]


class Bias(Sec):
    SID = "bias"

    def body(self):
        t = title("Mistake 2: modulo bias")
        expr = T("value = byte % 100", 28, FG, mono=True)
        lo = Rectangle(width=56 * 0.1, height=0.6, color=YELLOW, fill_color=YELLOW, fill_opacity=0.35)
        hi = Rectangle(width=44 * 0.1, height=0.6, color=BLUE, fill_color=BLUE, fill_opacity=0.35)
        bar = VGroup(lo, hi).arrange(RIGHT, buff=0)
        lo_l = T("0..55: 3 bytes each\n(e.g. 5, 105, 205)", 18, YELLOW).next_to(lo, DOWN, buff=0.12)
        hi_l = T("56..99: 2 bytes each\n(e.g. 60, 160)", 18, BLUE).next_to(hi, DOWN, buff=0.12)
        diag = VGroup(bar, lo_l, hi_l)
        tm = term(BIAS_OUT, 18, head=ENV)
        rej = code(["do b = next_byte(); while (b >= 200);   // 200 = largest multiple of 100 <= 256"], 18, head="demo/bias.c (excerpt)", language="c")
        fit(VGroup(expr, diag, tm, rej).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(expr, shift=UP * 0.2))
        self.L(2, FadeIn(bar), FadeIn(lo_l), FadeIn(hi_l))
        b = hl(tm.lines[1], RED)
        self.L(3, FadeIn(tm), show(tm, 0, 2), show(tm, 3, 4), Create(b))
        self.L(4, FadeIn(rej, shift=UP * 0.2))
        self.L(5, show(tm, 2, 3), swap(b, hl(tm.lines[2], GREEN)))


# ---------------------------------------------------------------- speed
SPEED_OUT = ["$ ./speed",
             "mt19937           873 MiB/s",
             "getrandom()       233 MiB/s",
             "/dev/urandom      234 MiB/s",
             "$ ./speed",
             "mt19937           788 MiB/s",
             "getrandom()       216 MiB/s",
             "/dev/urandom      237 MiB/s"]


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("Is a CSPRNG too slow?")
        tm = term(SPEED_OUT, 20, head="bash  (measured on a small VPS; 64 MiB each)")
        bars = VGroup()
        for name, v, col in (("mt19937", 873, YELLOW), ("getrandom()", 233, GREEN), ("/dev/urandom", 234, BLUE)):
            r = Rectangle(width=v / 150, height=0.5, color=col, fill_color=col, fill_opacity=0.45)
            bars.add(VGroup(T(name, 18, FG, mono=True), r, T(f"{v} MiB/s", 18, col, mono=True)))
        for row in bars:
            row.arrange(RIGHT, buff=0.2)
        bars.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        for row in bars:
            row[1].align_to(bars[0][1], LEFT)
            row[2].next_to(row[1], RIGHT, buff=0.2)
        blab = T("first run", 16, DIM).next_to(bars, UP, buff=0.1).align_to(bars, LEFT)
        key = chip("a key is 32 bytes", BLUE, 20)
        rule = VGroup(chip("simulations, games, tests: fast PRNG", YELLOW, 20),
                      chip("anything worth guessing: CSPRNG", GREEN, 20)).arrange(RIGHT, buff=0.3)
        fit(VGroup(VGroup(tm, VGroup(blab, bars, key).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(RIGHT, buff=0.5), rule).arrange(DOWN, buff=0.4))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 2), show(tm, 4, 6), FadeIn(blab), FadeIn(bars[0]))
        self.L(2, show(tm, 2, 4), show(tm, 6, 8), FadeIn(bars[1]), FadeIn(bars[2]))
        self.L(3, Indicate(bars[1], color=GREEN))
        self.L(4, FadeIn(key, shift=UP * 0.2))
        self.L(5, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in rule], lag_ratio=0.4, run_time=1.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [
            ("rand(), mt19937: statistical; reproducible and predictable", YELLOW),
            ("time seed: a full day of seeds in 161 ms", RED),
            ("rand() predicts itself; mt19937 clones from 624 outputs", RED),
            ("Linux: getrandom() or /dev/urandom (/dev/random: no better since 5.6)", GREEN),
            ("secrets, randombytes_buf, RAND_bytes; rejection sampling for ranges", BLUE),
        ]
        rows = VGroup(*[T("·  " + s, 22, c) for s, c in items]).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- next
class Next(Sec):
    SID = "next"

    def body(self):
        kick = T("NEXT IN THE CRYPTO TRACK  ·  CRYPTO 06", 20, BLUE, weight="BOLD")
        big = T("Public-key cryptography", 52, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        ch = VGroup(*[chip(s, c, 22) for s, c in (("Diffie-Hellman", GREEN), ("RSA intuition", PURPLE), ("elliptic curves", YELLOW))]).arrange(RIGHT, buff=0.3)
        demo = T("demo: an X25519 key exchange with libsodium", 24, YELLOW)
        page = T("code, commands and real output: on the course page", 22, GREEN)
        fit(VGroup(card, ch, demo, page).arrange(DOWN, buff=0.5), top=3.2)
        self.L(0, FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ch], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(demo, shift=UP * 0.2))
        self.L(3, FadeIn(page, shift=UP * 0.2))
        self.L(4, 0.3)
