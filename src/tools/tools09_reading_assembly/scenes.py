"""tools09 scenes. Every listing is read from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, x86-64, gcc 13.3, binutils 2.42, valgrind 3.22), tabs expanded;
panels marked "shortened" leave lines out. C panels are read from the demo files."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
)

VPS = "bash  (small VPS: Ubuntu 24.04, gcc 13.3)"
TOP, BOT = 2.55, -2.5
OUT = [l.expandtabs(8) for l in Path("demo/out.txt").read_text(encoding="utf-8").splitlines()]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def cmd(prefix, nth=0):
    """The nth command starting with prefix, and its output."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or re.match(r"--- \d", l):
            break
        res.append(l)
    while not res[-1].strip():
        res.pop()
    return res


def fn(obj, name, pad=False):
    """One function from the Intel listing of obj, without padding nops and relocations."""
    k = next(i for i, l in enumerate(OUT) if l.startswith("$ objdump -d") and "-M intel" in l and f" {obj} " in l)
    s = OUT[k + 1:]
    a = next(i for i, l in enumerate(s) if l.endswith(f"<{name}>:"))
    res = []
    for l in s[a:]:
        if not l.strip():
            break
        if "R_X86" in l or ("nop" in l and not pad):
            continue
        res.append(l)
    return res


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def src(name, first=None, last=None):
    ls = Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if first is None:
        return ls
    a = at(ls, first)
    return ls[a:at(ls, last, a) + 1]


def asm(lines, size=19, head="objdump -d -M intel, gcc 13.3 -O2"):
    return code(lines, size, head=head, language="nasm")


def c_(lines, size=19, head=None):
    return code(lines, size, head=head, language="c")


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def chips(items, size=20, buff=0.25):
    return VGroup(*[chip(s, c, size) for s, c in items]).arrange(DOWN, buff=buff)


O0 = "objdump -d -M intel, gcc 13.3 -O0"


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  09", 20, BLUE, weight="BOLD")
        big = T("Reading compiler output", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = chip("read it, not write it", DIM, 21)
        q = VGroup(*[chip(s, YELLOW, 20) for s in ("inlined?", "loop removed?", "why slower?")]).arrange(RIGHT, buff=0.25)
        f = VGroup(*[chip(s, BLUE, 20) for s in ("mix: an expression", "clamp: a decision", "sum: a loop")]).arrange(RIGHT, buff=0.25)
        p = VGroup(*[chip(s, PURPLE, 20) for s in ("patterns", "vanished code", "a value loaded twice")]).arrange(RIGHT, buff=0.25)
        env = T("small VPS  ·  x86-64  ·  gcc 13.3  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, a, q, f, p, env).arrange(DOWN, buff=0.3), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT))
        self.L(1, up(a))
        self.L(2, LaggedStart(*[up(c) for c in q], lag_ratio=0.6, run_time=3.0))
        self.L(3, LaggedStart(*[up(c) for c in f], lag_ratio=0.6, run_time=3.0))
        self.L(4, LaggedStart(*[up(c) for c in p], lag_ratio=0.6, run_time=3.0))
        self.L(5, up(env))


# ---------------------------------------------------------------- two ways
class TwoWays(Sec):
    SID = "two_ways"

    def body(self):
        t = title("gcc -S and objdump -d")
        l1 = cmd("gcc -O2 -S mix.c")[1:16]
        a = asm(l1, 17, "gcc -O2 -S mix.c -o -  # shortened")
        l2 = cmd("objdump -d mix.o")
        b = asm(l2[2:], 17, "objdump -d mix.o  # shortened")
        n0 = chip(".something = directive, not code", DIM, 19)
        n1 = chip("-fno-asynchronous-unwind-tables", BLUE, 17)
        n1b = chip("-fcf-protection=none", BLUE, 17)
        n2 = chip("objdump: what is really in the file", GREEN, 19)
        right = VGroup(n0, n1, n1b, b, n2).arrange(DOWN, buff=0.22)
        fit(VGroup(a, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, up(n0), Create(h := hl(VGroup(*a.lines[0:5]), DIM)))
        i = at(l1, "leal")
        self.L(2, Transform(h, hl(VGroup(*a.lines[i:i + 3]), YELLOW)), up(n1), up(n1b))
        self.L(3, FadeOut(h), FadeIn(b))
        self.L(4, up(n2))
        self.L(5, Indicate(b, color=GREEN, scale_factor=1.03))


# ---------------------------------------------------------------- syntax
class Syntax(Sec):
    SID = "syntax"

    def body(self):
        t = title("AT&T or Intel syntax")
        l1, l2 = cmd("objdump -d mix.o"), cmd("objdump -d -M intel mix.o")
        a = asm(l1[2:], 20, "objdump -d mix.o        AT&T: source, destination")
        b = asm(l2[2:], 20, "objdump -d -M intel mix.o        Intel: destination, source")
        n = VGroup(chip("objdump -M intel", GREEN, 21), chip("gcc -S -masm=intel", GREEN, 21)).arrange(RIGHT, buff=0.3)
        eq = chip("same bytes, same instruction", YELLOW, 20)
        fit(VGroup(a, b, eq, n).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b))
        self.L(3, up(eq), Create(h := VGroup(hl(a.lines[0], YELLOW), hl(b.lines[0], YELLOW))))
        self.L(4, FadeOut(h), up(n))


# ---------------------------------------------------------------- registers
class Registers(Sec):
    SID = "registers"

    def body(self):
        t = title("Registers: the name tells the size")
        g = VGroup()
        for name, w, bits, col in (("rax", 8.0, "64 bits: long, pointers", BLUE), ("eax", 4.0, "32 bits: int", GREEN),
                                   ("ax", 2.0, "16", PURPLE), ("al", 1.0, "8", YELLOW)):
            r = Rectangle(width=w, height=0.55, color=col, fill_color=PANEL, fill_opacity=1)
            lab = T(name, 21, col, mono=True).move_to(r)
            note = T(bits, 18, DIM)
            g.add(VGroup(r, lab, note))
        for i, m in enumerate(g):
            m[0].move_to([1.0 + 4.0 - m[0].width / 2, -0.7 * i, 0])
            m[1].move_to(m[0])
            m[2].next_to(m[0], LEFT, buff=0.25)
        n1 = chip("writing eax clears the upper half of rax", YELLOW, 20)
        n2 = chip("arguments: rdi rsi rdx rcx      result: rax", GREEN, 21)
        fit(VGroup(g, n1, n2).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(g[0]))
        self.L(1, LaggedStart(*[up(m) for m in g[1:]], lag_ratio=0.6, run_time=3.5))
        self.L(2, Indicate(g[1], color=GREEN), Indicate(g[0], color=BLUE))
        self.L(3, up(n1))
        self.L(4, up(n2))


# ---------------------------------------------------------------- memory operands
class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("Memory operands")
        big = T("[ base + index * scale + constant ]", 34, YELLOW, mono=True)
        ex = asm(["mov    eax,DWORD PTR [rdi+rsi*4]    ; a[i], int array",
                  "mov    eax,DWORD PTR [rbp-0x4]      ; a local variable",
                  "movsd  xmm0,QWORD PTR [rdi+0x8]     ; a struct member"], 20, "examples (hand-written)")
        sz = VGroup(chip("BYTE = 1", DIM, 20), chip("DWORD = 4", DIM, 20), chip("QWORD = 8", DIM, 20)).arrange(RIGHT, buff=0.3)
        ls = VGroup(chip("mov reg, [mem]: load", BLUE, 20), chip("mov [mem], reg: store", RED, 20)).arrange(RIGHT, buff=0.3)
        lea = chip("lea reg, [...]: no memory access, only the address", GREEN, 21)
        fit(VGroup(big, ex, sz, ls, lea).arrange(DOWN, buff=0.32))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(big))
        self.L(2, FadeIn(ex))
        self.L(3, up(sz))
        self.L(4, up(ls))
        self.L(5, up(lea))


# ---------------------------------------------------------------- flags
class Flags(Sec):
    SID = "flags"

    def body(self):
        t = title("Decisions take two steps")
        a = box("cmp a, b", 3.6, 1.0, BLUE, size=24, sub="a - b, keep only the flags")
        f = box("flags", 2.8, 1.0, YELLOW, size=24, sub="zero, sign, overflow, carry")
        j = box("jle / jne / cmovle / sete", 4.6, 1.0, GREEN, size=22, sub="read the flags")
        row = VGroup(a, f, j).arrange(RIGHT, buff=0.5)
        te = chip("test edi, edi: compare with zero", BLUE, 21)
        s = box("signed", 5.0, 0.95, PURPLE, size=22, sub="jl  jle  jg  jge   (less, greater)")
        u = box("unsigned", 5.0, 0.95, RED, size=22, sub="jb  jbe  ja  jae   (below, above)")
        su = VGroup(s, u).arrange(RIGHT, buff=0.4)
        n = chip("jb where you expected jl? something is unsigned", YELLOW, 21)
        fit(VGroup(row, te, su, n).arrange(DOWN, buff=0.38))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(a), up(f))
        self.L(2, up(j))
        self.L(3, up(te))
        self.L(4, up(su))
        self.L(5, up(n))


# ---------------------------------------------------------------- mix
MIX_C = src("three.c", "int mix", "return a") + ["}"]


class MixO0(Sec):
    SID = "mix_o0"

    def body(self):
        t = title("mix at -O0")
        s = c_(MIX_C, 20, "demo/three.c (excerpt)")
        l = fn("three0.o", "mix")
        a = asm(l, 18, O0)
        n1 = chip("-O0: every variable lives in memory", YELLOW, 20)
        n2 = chip("a * 5 = a * 4 + a", GREEN, 20)
        n3 = chip("13 instructions", BLUE, 20)
        left = VGroup(s, n1, n2, n3).arrange(DOWN, buff=0.3)
        fit(VGroup(left, a).arrange(RIGHT, buff=0.5, aligned_edge=UP))
        R = lambda i, j, c: hl(VGroup(*a.lines[i:j]), c)
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(a))
        self.L(1, Create(h := R(1, 5, DIM)))
        self.L(2, Transform(h, R(3, 6, YELLOW)), up(n1))
        self.L(3, Transform(h, R(6, 9, GREEN)), up(n2))
        self.L(4, Transform(h, R(9, 14, BLUE)), up(n3))


class MixO2(Sec):
    SID = "mix_o2"

    def body(self):
        t = title("mix at -O2")
        s = c_(MIX_C, 21, "demo/three.c (excerpt)")
        a = asm(fn("three2.o", "mix", pad=True), 21)
        n1 = chip("rdi + rdi*4 = 5a", GREEN, 21)
        n2 = chip("5a + b - 3", GREEN, 21)
        n3 = chip("lea without a pointer = arithmetic", YELLOW, 21)
        n4 = chip("nop after ret = padding, never executed", DIM, 21)
        fit(VGroup(s, a, VGroup(n1, n2).arrange(RIGHT, buff=0.3), n3, n4).arrange(DOWN, buff=0.27))
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(a))
        self.L(1, Create(h := hl(a.lines[1], GREEN)), up(n1))
        self.L(2, Transform(h, hl(a.lines[2], GREEN)), up(n2))
        self.L(3, FadeOut(h), up(n3))
        self.L(4, up(n4), Indicate(a.lines[4], color=DIM))


# ---------------------------------------------------------------- clamp
class Clamp(Sec):
    SID = "clamp"

    def body(self):
        t = title("clamp: branch or conditional move")
        s = c_(src("three.c", "int clamp", "return x;") + ["}"], 18, "demo/three.c (excerpt)")
        l0, l2 = fn("three0.o", "clamp"), fn("three2.o", "clamp")
        a, b = asm(l0, 17, O0), asm(l2, 18)
        n1 = chip("source: >      jump: <= (skips the body)", YELLOW, 19)
        n2 = chip("mov leaves the flags alone", DIM, 19)
        n3 = chip("no branch, no misprediction", GREEN, 19)
        left = VGroup(s, b, n2, n3).arrange(DOWN, buff=0.22)
        right = VGroup(a, n1).arrange(DOWN, buff=0.22)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(s))
        k = at(l0, "cmp")
        self.L(1, FadeIn(a), Create(h := hl(VGroup(*a.lines[k:k + 5]), BLUE)))
        self.L(2, Transform(h, VGroup(hl(s.lines[1], YELLOW), hl(a.lines[k + 1], YELLOW))), up(n1))
        self.L(3, FadeOut(h), FadeIn(b), Create(g := hl(b.lines[at(l2, "cmovle")], GREEN)))
        self.L(4, Transform(g, hl(b.lines[at(l2, "mov    eax")], DIM)), up(n2))
        self.L(5, up(n3))


# ---------------------------------------------------------------- sum
SUM_C = src("three.c", "long sum", "return s;") + ["}"]


class SumO0(Sec):
    SID = "sum_o0"

    def body(self):
        t = title("sum at -O0")
        s = c_(SUM_C, 18, "demo/three.c (excerpt)")
        l = fn("three0.o", "sum")
        a = asm(l, 16, O0)
        n1 = chip("jump backwards = loop", YELLOW, 20)
        n2 = chip("i: [rbp-0x8]    s: [rbp-0x10]", BLUE, 20)
        n3 = chip("11 instructions per element", RED, 20)
        left = VGroup(s, n1, n2, n3).arrange(DOWN, buff=0.3)
        fit(VGroup(left, a).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        b, j = at(l, " 58:"), at(l, "jl ")
        R = lambda i, n, c: hl(VGroup(*a.lines[i:i + n]), c)
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(a))
        self.L(1, Create(h := VGroup(hl(a.lines[j], YELLOW), hl(a.lines[b], YELLOW))), up(n1))
        self.L(2, FadeOut(h), Create(g := R(b, 4, GREEN)))
        self.L(3, Transform(g, R(b + 4, 2, PURPLE)))
        self.L(4, Transform(g, R(b + 6, 4, BLUE)), up(n2))
        self.L(5, Transform(g, R(b, 11, RED)), up(n3))


class SumO2(Sec):
    SID = "sum_o2"

    def body(self):
        t = title("sum at -O2")
        s = c_(SUM_C, 18, "demo/three.c (excerpt)")
        l = fn("three2.o", "sum")
        a = asm(l, 19)
        names = chips([("rdi: walks through a", BLUE), ("rcx: end of the array", PURPLE), ("rax: s", GREEN)], 20, 0.18)
        n = chip("i is gone: the index became a pointer", YELLOW, 20)
        left = VGroup(s, names, n).arrange(DOWN, buff=0.28)
        fit(VGroup(left, a).arrange(RIGHT, buff=0.5, aligned_edge=UP))
        X = lambda x: a.lines[at(l, x)]
        b = at(l, "movsxd")
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(a), Create(h := hl(VGroup(*a.lines[b:b + 5]), YELLOW)))
        self.L(1, Transform(h, hl(X("lea "), PURPLE)), up(names[1]))
        self.L(2, Transform(h, hl(X("xor "), GREEN)), up(names[2]))
        self.L(3, Transform(h, hl(VGroup(*a.lines[b:b + 5]), BLUE)), up(names[0]))
        self.L(4, up(n))
        self.L(5, Transform(h, VGroup(hl(VGroup(*a.lines[1:3]), RED), hl(VGroup(*a.lines[-2:]), RED))))


# ---------------------------------------------------------------- counting
def ns(prefix):
    return [float(re.search(r"([\d.]+) ns per", l).group(1)) for l in cmd(prefix) if "ns per" in l and "total" in l]


class Counting(Sec):
    SID = "counting"

    def body(self):
        t = title("Counting is not timing", "sum() over 1000 elements, on a small VPS")
        c0, c2 = cmd("valgrind", 0), cmd("valgrind", 1)
        a = term(["$ valgrind --tool=callgrind ... ./bench0", c0[1], "$ valgrind --tool=callgrind ... ./bench2", c2[1]], 18, head=VPS + "  # commands shortened")
        t0, t2 = cmd("./bench0"), cmd("./bench2")
        b = term(t0 + t2, 18, head=VPS)
        v0, v2 = ns("./bench0")[0], ns("./bench2")[0]

        def pair(label, x0, x2, unit, k):
            g = VGroup(T(label, 18, DIM))
            for name, v, col in (("-O0", x0, RED), ("-O2", x2, GREEN)):
                r = Rectangle(width=v * k, height=0.3, color=col, fill_color=col, fill_opacity=0.7)
                lab = T(name, 17, FG, mono=True)
                r.next_to(lab, RIGHT, buff=0.15)
                g.add(VGroup(lab, r, T(f"{v:g} {unit}", 17, col).next_to(r, RIGHT, buff=0.12)))
            return g.arrange(DOWN, buff=0.12, aligned_edge=LEFT)

        ch = VGroup(pair("instructions per element", 11, 5, "", 0.3), pair("time per element (first run)", v0, v2, "ns", 3.3 / v0)).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        n1 = chip("-O0: s and i go through memory, each round waits for the previous store", YELLOW, 19)
        n2 = chip("assembly: what is asked.   profiler: what it costs", BLUE, 20)
        fit(VGroup(a, b, ch, n1, n2).arrange(DOWN, buff=0.18), top=2.2)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := VGroup(hl(a.lines[1], YELLOW), hl(a.lines[3], YELLOW))), FadeIn(ch[0]))
        self.L(2, FadeOut(h), FadeIn(b), FadeIn(ch[1]))
        self.L(3, up(n1))
        self.L(4, up(n2))


# ---------------------------------------------------------------- patterns
PAT = src("patterns.c")


class PatternsA(Sec):
    SID = "patterns_a"

    def body(self):
        t = title("Patterns: structs, widening, booleans")
        s = c_(PAT[1:at(PAT, "is_zero") + 1], 17, "demo/patterns.c (excerpt)")
        a = asm(fn("patterns.o", "price_of"), 18)
        b = asm(fn("patterns.o", "from_signed") + fn("patterns.o", "from_unsigned"), 18)
        z = asm(fn("patterns.o", "is_zero"), 18)
        n = VGroup(chip("index * 16, member at + 8", BLUE, 19), chip("movsx: signed   movzx: unsigned", PURPLE, 19), chip("sete al = (x == 0)", GREEN, 19))
        cols = VGroup(VGroup(a, n[0]).arrange(DOWN, buff=0.2), VGroup(b, n[1]).arrange(DOWN, buff=0.2),
                      VGroup(z, n[2]).arrange(DOWN, buff=0.2)).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        fit(VGroup(s, cols).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(a), up(n[0]))
        self.L(2, FadeIn(b), up(n[1]))
        self.L(3, FadeIn(z), up(n[2]))


class PatternsB(Sec):
    SID = "patterns_b"

    def body(self):
        t = title("Patterns: division, tail calls")
        d = asm(fn("patterns.o", "div10"), 20)
        n1 = chip("0xcccccccd = 2^35 / 10, rounded up;   0x23 = 35", YELLOW, 20)
        n2 = chip("magic constant + right shift = division by a constant", GREEN, 20)
        k = at(PAT, "int next")
        s2 = c_(PAT[k:k + 2], 20, "demo/patterns.c (excerpt)")
        e = asm(fn("patterns.o", "tail"), 20)
        s1 = c_([PAT[at(PAT, "div10")]], 20, "demo/patterns.c (excerpt)")
        n3 = chip("the caller's frame is gone: missing from the backtrace", RED, 20)
        L_ = VGroup(s1, d).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        R_ = VGroup(s2, e).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        fit(VGroup(VGroup(L_, R_).arrange(RIGHT, buff=0.4, aligned_edge=UP), n1, n2, n3).arrange(DOWN, buff=0.25))
        self.add(t)
        l = fn("patterns.o", "div10")
        self.L(0, FadeIn(L_))
        self.L(1, Create(h := hl(VGroup(*d.lines[at(l, "0xcccccccd"):at(l, "shr") + 1]), YELLOW)), up(n1))
        self.L(2, up(n2))
        self.L(3, FadeOut(h), FadeIn(R_), Create(hl(e.lines[2], RED)))
        self.L(4, up(n3))


# ---------------------------------------------------------------- gone
class Gone(Sec):
    SID = "gone"

    def body(self):
        t = title("What is not there")
        s = c_(src("gone.c", "int triangle", "return x;") + ["}"], 18, "demo/gone.c (excerpt)")
        a = asm(fn("gone.o", "triangle"), 20)
        b = asm(fn("gone.o", "busy"), 20)
        n1 = chip("0x13ba = 5050", GREEN, 21)
        n2 = chip("a million rounds: deleted", RED, 21)
        right = VGroup(a, n1, b, n2).arrange(DOWN, buff=0.22)
        n3 = chip("the compiler preserves what a program does, not how long it takes", YELLOW, 20)
        n4 = chip("many small benchmarks measure deleted code: look at the assembly", BLUE, 20)
        fit(VGroup(VGroup(s, right).arrange(RIGHT, buff=0.6, aligned_edge=UP), n3, n4).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(a), up(n1))
        self.L(2, FadeIn(b), up(n2))
        self.L(3, up(n3))
        self.L(4, up(n4))


# ---------------------------------------------------------------- alias
class Alias(Sec):
    SID = "alias"

    def body(self):
        t = title("Why is it loaded twice?")
        s1 = c_(src("alias.c", "void bump(", "}"), 18, "demo/alias.c (excerpt)")
        s2 = c_(src("alias.c", "void bump_r(", "}"), 18, "demo/alias.c (excerpt)")
        a, b = asm(fn("alias.o", "bump"), 19), asm(fn("alias.o", "bump_r"), 19)
        L_ = VGroup(s1, a).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        R_ = VGroup(s2, b).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        n1 = chip("x might point at *step: the store could change it", RED, 20)
        n2 = chip("restrict is a promise; a local copy, int s = *step, is safer", GREEN, 20)
        fit(VGroup(VGroup(L_, R_).arrange(RIGHT, buff=0.4, aligned_edge=UP), n1, n2).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(L_))
        self.L(1, Create(h := VGroup(hl(a.lines[1], YELLOW), hl(a.lines[3], YELLOW))))
        self.L(2, up(n1))
        self.L(3, 0.3)
        self.L(4, FadeIn(R_), FadeOut(h))
        self.L(5, up(n2))


# ---------------------------------------------------------------- tools
class Tools(Sec):
    SID = "tools"

    def body(self):
        t = title("Finding your place")
        l = cmd("objdump -S")
        a = asm(l[1:], 17, "objdump -S -M intel --disassemble=clamp three1g.o   (gcc -g -O1)")
        n1 = chip("the mapping is approximate: here it starts inside mix", YELLOW, 19)
        n2 = chip("--disassemble=NAME: one function", BLUE, 20)
        n3 = chip("gdb: disassemble /s NAME", BLUE, 20)
        n4 = chip("Compiler Explorer: godbolt.org", GREEN, 20)
        right = VGroup(n1, n2, n3, n4).arrange(DOWN, buff=0.3)
        fit(VGroup(a, right).arrange(RIGHT, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a))
        self.L(2, up(n1))
        self.L(3, up(n2), up(n3))
        self.L(4, up(n4))


# ---------------------------------------------------------------- method
class Method(Sec):
    SID = "method"

    def body(self):
        t = title("Reading an unknown function")
        g = VGroup(box("1. calls and backward jumps", 10.5, 0.8, BLUE, size=22, sub="the structure"),
                   box("2. follow the argument registers", 10.5, 0.8, BLUE, size=22, sub="rdi, rsi, rdx, rcx"),
                   box("3. memory operands", 10.5, 0.8, BLUE, size=22, sub="scale and offset tell you the types"),
                   box("4. ignore what your question does not need", 10.5, 0.8, DIM, size=22, sub="nops, prologue, most of the function"),
                   chip("always read the optimised build", YELLOW, 22)).arrange(DOWN, buff=0.22)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, up(g[k]))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("gcc -S  ·  objdump -d -M intel", 11.0, 0.85, BLUE, size=22, sub="the compiler's text, or what is in the file"),
                   box("[ ] = memory  ·  lea = arithmetic  ·  cmp / test + flags", 11.0, 0.85, GREEN, size=22, sub="most of the vocabulary you need"),
                   box("-O0: variables in memory  ·  -O2: in registers, or gone", 11.0, 0.85, PURPLE, size=22, sub="read the build you ship"),
                   box("double load: aliasing  ·  missing code: the optimiser", 11.0, 0.85, RED, size=22, sub="restrict, or a local copy; benchmarks must use their result"))
        g.arrange(DOWN, buff=0.2)
        nx = chip("Next in tools  ·  tools10: reproducible builds", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.3))
        self.add(t)
        for k in range(4):
            self.L(k, up(g[k]))
        self.L(4, up(nx))
        self.L(5, 0.3)
