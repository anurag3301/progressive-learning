"""arch09 scenes. Terminal and assembly panels are copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, gcc 13.3, clang 18.1, Xeon E5-2680 v4); code panels
are excerpts of the demo files. The lane pictures are drawn by hand to explain the idea."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term,
    title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3, Xeon E5-2680 v4)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = [l.expandtabs(4) for l in Path("demo/out.txt").read_text(encoding="utf-8").splitlines()]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def full(prefix):
    return next(l[2:] for l in OUT if l.startswith("$ " + prefix))


def run(prefix):
    """Output of the first command in demo/out.txt that starts with prefix."""
    k = next(i for i, l in enumerate(OUT) if l.startswith("$ " + prefix))
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res and res[-1] == "":
        res.pop()
    return res


def cmd(prefix):
    return ["$ " + full(prefix)] + run(prefix)


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def func(name, src="kernels.c"):
    """One whole function of a demo file."""
    ls = Path("demo/" + src).read_text(encoding="utf-8").splitlines()
    a = next(i for i, l in enumerate(ls) if name + "(" in l and not l.startswith(" "))
    return ls[a:next(i for i in range(a, len(ls)) if ls[i] == "}") + 1]


def c_(lines, name="kernels.c", size=20):
    return code(lines, size, head=f"demo/{name} (excerpt)", language="c")


def tm(lines, size=18, head=ENV):
    return term(lines, size, head=head)


def asm(lines, head, size=18):
    return code(lines, size, head=head, language="text")


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def stack(*ms, buff=0.25, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def bench(prefix):
    res = {}
    for l in run(prefix):
        m = re.match(r"(\w+)\s+(\d+)$", l)
        if m:
            res[m.group(1)] = int(m.group(2))
    return res


B0 = bench("gcc -O2 -fno-tree-vectorize bench.c")
B2 = bench("gcc -O2 bench.c")
B3 = bench("gcc -O3 bench.c")
BA = bench("gcc -O3 -mavx2 bench.c")
FAST = bench("gcc -O3 -mavx2 -ffast-math bench.c")["sum_float"]
assert B0["add"] == 630 and B3["add"] == 165 and BA["add"] == 98 and FAST == 138


def bars(rows, scale, h=0.36, size=18, lab=2.9):
    """rows: (label, value, colour). One horizontal bar per row, width = value * scale."""
    g = VGroup()
    for name, v, col in rows:
        t = T(name, size, FG)
        r = Rectangle(width=max(0.04, v * scale), height=h, color=col, fill_color=col, fill_opacity=0.7, stroke_width=1)
        n = T(f"{v}", size, col)
        t.move_to([-lab / 2, 0, 0]).align_to([0, 0, 0], RIGHT)
        r.next_to([0, 0, 0], RIGHT, buff=0.2)
        n.next_to(r, RIGHT, buff=0.15)
        g.add(VGroup(t, r, n))
    for i, r in enumerate(g):
        r.shift(DOWN * i * (h + 0.16))
    return g


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE & OS  ·  09", 20, BLUE, weight="BOLD")
        big = T("SIMD basics", 62, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = c_(func("add"), size=19)
        b = bars([("one at a time", B0["add"], RED), ("eight at a time", BA["add"], GREEN)], 0.0075)
        u = T("ns per 1000 elements", 16, DIM)
        a = chip("single instruction, multiple data", YELLOW, 21)
        d = chip("why does the compiler sometimes refuse?  six reasons", PURPLE, 21)
        env = T("small VPS  ·  gcc 13.3  ·  Xeon E5-2680 v4  ·  all output is real", 20, GREEN)
        fit(stack(kick, big, bar, c, stack(b, u, buff=0.1), a, d, env, buff=0.2), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT), FadeIn(c))
        self.L(1, FadeIn(b[0]), FadeIn(b[1]), FadeIn(u))
        self.L(2, up(a))
        self.L(3, Indicate(a, color=YELLOW))
        self.L(4, up(d))
        self.L(5, up(env))


# ---------------------------------------------------------------- the idea
class Idea(Sec):
    SID = "idea"

    def body(self):
        t = title("One instruction, several lanes")
        s = VGroup(cells([1], w=0.9, h=0.65, color=BLUE), T("+", 30), cells([10], w=0.9, h=0.65, color=PURPLE), T("=", 30),
                   cells([11], w=0.9, h=0.65, color=GREEN)).arrange(RIGHT, buff=0.3)
        sl = T("scalar", 20, DIM)
        srow = VGroup(sl, s).arrange(RIGHT, buff=0.6)
        A = cells(range(1, 9), w=0.9, h=0.65, color=BLUE)
        B = cells(range(10, 90, 10), w=0.9, h=0.65, color=PURPLE)
        C = cells([i + 10 * i for i in range(1, 9)], w=0.9, h=0.65, color=GREEN)
        lanes = VGroup(*[T(f"lane {i}", 13, DIM) for i in range(8)])
        v = stack(A, B, C, buff=0.3)
        for i, l in enumerate(lanes):
            l.next_to(A[i], UP, buff=0.1)
        plus = T("+", 30).next_to(B, LEFT, buff=0.3)
        eq = T("=", 30).next_to(C, LEFT, buff=0.3)
        vec = VGroup(lanes, v, plus, eq)
        n1 = chip("fetched once, decoded once, about the same latency", BLUE, 20)
        n2 = chip("not more instructions per second: more work per instruction", GREEN, 20)
        n3 = chip("the lanes must be independent", YELLOW, 20)
        fit(stack(srow, vec, n1, n2, n3, buff=0.24))
        self.add(t)
        self.L(0, FadeIn(srow))
        self.L(1, [FadeIn(A), FadeIn(B), FadeIn(plus)],
               [FadeIn(eq), *[TransformFromCopy(VGroup(A[i], B[i]), C[i]) for i in range(8)]])
        self.L(2, LaggedStart(*[FadeIn(l) for l in lanes], lag_ratio=0.2, run_time=1.5), Indicate(VGroup(A[0], B[0], C[0])), Indicate(VGroup(A[1], B[1], C[1])))
        self.L(3, up(n1))
        self.L(4, up(n2))
        self.L(5, up(n3))


class Registers(Sec):
    SID = "registers"

    def body(self):
        t = title("How many lanes?")
        U = 0.36                       # width of one 32-bit lane

        def reg(name, n, col, note):
            c = cells([""] * n, w=U, h=0.42, color=col, size=10)
            return VGroup(T(name, 20, col, mono=True), c, T(note, 17, DIM))

        rows = [reg("xmm", 4, BLUE, "128 bits, SSE: 4 floats, on every x86-64"),
                reg("ymm", 8, GREEN, "256 bits, AVX: 8 floats"),
                reg("zmm", 16, DIM, "512 bits, AVX-512: 16 floats, not on this CPU")]
        g = VGroup()
        for i, r in enumerate(rows):
            r[0].move_to([-6.0, -i * 0.65, 0])
            r[1].next_to([-5.4, -i * 0.65, 0], RIGHT, buff=0)
            r[2].next_to(r[1], RIGHT, buff=0.3)
            g.add(r)
        types = VGroup(box("8 x float", 2.9, 0.65, GREEN, size=20), box("4 x double", 2.9, 0.65, GREEN, size=20),
                       box("32 x uint8_t", 2.9, 0.65, GREEN, size=20)).arrange(RIGHT, buff=0.3)
        tl = T("one ymm register:", 18, DIM)
        ty = VGroup(tl, types).arrange(RIGHT, buff=0.35)
        arm = chip("ARM: NEON, 128 bits;  SVE, the width is up to the chip", PURPLE, 20)
        a = tm(cmd("grep -owE"), 18)
        fit(stack(g, ty, arm, a, buff=0.28))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(g[0]))
        self.L(2, FadeIn(g[1]), FadeIn(g[2]))
        self.L(3, FadeIn(tl), LaggedStart(*[up(x) for x in types], lag_ratio=0.5, run_time=2.0))
        self.L(4, up(arm))
        self.L(5, FadeIn(a))


# ---------------------------------------------------------------- assembly
S_ASM = run("objdump -d --no-show-raw-insn --disassemble=add scalar.o")
V_ASM = run("objdump -d --no-show-raw-insn --disassemble=add avx2.o")


class ScalarAsm(Sec):
    SID = "scalar_asm"

    def body(self):
        t = title("The scalar loop")
        c = c_(func("add"), size=19)
        a = asm(S_ASM, "objdump: add(), gcc -O2 -fno-tree-vectorize", 19)
        fit(VGroup(c, a).arrange(RIGHT, buff=0.5))
        L = lambda s, st=0: a.lines[at(S_ASM, s, st)]
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(a))
        self.L(1, Create(h := hl(L("movss  (%rsi"))))
        self.L(2, Transform(h, hl(L("addss"), GREEN)), Transform(h, hl(L("movss  %xmm0"), PURPLE)))
        self.L(3, Transform(h, hl(VGroup(L("add    $0x4"), L("jne")), BLUE)))


class VectorAsm(Sec):
    SID = "vector_asm"

    def body(self):
        t = title("The vector loop", "gcc -O3 -mavx2")
        a = asm(V_ASM, "objdump: add(), first 17 lines", 18)
        n = VGroup(box("setup", 4.6, 0.8, BLUE, size=21, sub="n / 8 rounds; is n at least 8?"),
                   box("vector loop", 4.6, 0.8, GREEN, size=21, sub="8 floats per round"),
                   box("leftovers", 4.6, 0.8, PURPLE, size=21, sub="n = 20: 8 + 8, then 4 more")).arrange(DOWN, buff=0.45)
        w = T("short arrays: the setup may cost more", 18, YELLOW)
        fit(VGroup(a, stack(n, w, buff=0.35)).arrange(RIGHT, buff=0.8), top=2.2)
        ar = VGroup(arrow(n[0], n[1], how="down"), arrow(n[1], n[2], how="down"))
        i0 = at(V_ASM, "vmovups (%rsi")
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(VGroup(*a.lines[i0:i0 + 3]), GREEN)), up(n[1]))
        self.L(2, Transform(h, hl(a.lines[i0 + 3])))
        self.L(3, Transform(h, hl(VGroup(*a.lines[1:i0]), BLUE)), [up(n[0]), GrowArrow(ar[0])])
        self.L(4, FadeOut(h), [up(n[2]), GrowArrow(ar[1])])
        self.L(5, FadeIn(w))


# ---------------------------------------------------------------- timing
NAMES = ["add", "add_u8", "sum_int", "clamp", "sum_float", "find"]


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Measured", "ns per 1000 elements, 2048 elements in L1, small VPS")
        xs = [-4.6, -1.4, 1.2, 3.8]
        head = VGroup(*[T(s, 20, DIM).move_to([x, 0, 0]) for s, x in zip(["loop", "scalar", "-O3 (SSE)", "-O3 -mavx2"], xs)])
        tab = VGroup(head)
        for i, n in enumerate(NAMES):
            y = -0.58 * (i + 1)
            col = lambda v: GREEN if v < 0.5 * B0[n] else RED
            tab.add(VGroup(T(n, 23, FG, mono=True).move_to([xs[0], y, 0]), T(str(B0[n]), 23, FG, mono=True).move_to([xs[1], y, 0]),
                           T(str(B3[n]), 23, col(B3[n]), mono=True).move_to([xs[2], y, 0]),
                           T(str(BA[n]), 23, col(BA[n]), mono=True).move_to([xs[3], y, 0])))
        fit(tab, top=1.95)
        self.add(t)
        self.L(0, FadeIn(head), [FadeIn(r[0:2]) for r in tab[1:]])
        self.L(1, [FadeIn(tab[1][2:]), Create(h := hl(tab[1], GREEN))])
        self.L(2, [FadeIn(tab[2][2:]), Transform(h, hl(tab[2], GREEN))])
        self.L(3, [FadeIn(tab[3][2:]), Transform(h, hl(tab[3], GREEN))])
        self.L(4, [FadeIn(r[2:]) for r in tab[4:]], Transform(h, hl(VGroup(*tab[4:]), RED)))
        self.L(5, Indicate(VGroup(*[r[0] for r in tab[4:]]), color=YELLOW))


class O2(Sec):
    SID = "o2"

    def body(self):
        t = title("-O2: very cheap")
        b = bars([("add, no vectors", B0["add"], RED), ("add, -O2", B2["add"], RED), ("add, -O3", B3["add"], GREEN)], 0.009, h=0.34)
        n = VGroup(box("-O2", 8.0, 0.9, BLUE, size=22, sub="cost model very-cheap: no leftovers, no run-time checks"),
                   box("-O3", 8.0, 0.9, GREEN, size=22, sub="cost model dynamic: both allowed"))
        a = tm(cmd("gcc -O2 -fopt-info-vec"), 18)
        c = c_(func("void add1024"), size=18)
        fit(stack(b, n[0], buff=0.5))
        fit(stack(a, c, n[1], buff=0.35))
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1, up(n[0]))
        self.L(2, Indicate(n[0], color=BLUE))
        self.L(3, [FadeOut(b), FadeOut(n[0])], FadeIn(a))
        self.L(4, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(5, FadeOut(h), up(n[1]))


class Report(Sec):
    SID = "report"

    def body(self):
        t = title("Ask the compiler")
        l = [x for x in cmd("gcc -O3 -fopt-info-vec -c") if "8 byte" not in x]
        a = tm(l, 16, head=SHORT + ": 8-byte lines")
        m = cmd("gcc -O3 -fopt-info-vec-missed")
        b = tm(m, 16)
        cl = cmd("clang -O2 -Rpass-analysis")
        d = tm(["$ clang -O2 -Rpass-analysis=loop-vectorize -c kernels.c ..."] + cl[1:], 16, head=SHORT + ": command and remarks")
        fit(a)
        fit(stack(b, d, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeOut(a), FadeIn(b))
        self.L(2, FadeIn(d))
        self.L(3, Create(h := hl(d.lines[1])), Transform(h, hl(d.lines[2]), run_time=0.7), 1.0, Transform(h, hl(d.lines[3]), run_time=0.7), 1.0, Transform(h, hl(d.lines[4]), run_time=0.7))
        self.L(4, FadeOut(h))


# ---------------------------------------------------------------- the reasons
class Dep(Sec):
    SID = "dep"

    def body(self):
        t = title("Reason 1: a real dependency")
        c = c_(func("prefix"))
        A = cells([1, 2, 3, 4, 5, 6], w=1.0, h=0.65, color=BLUE)
        B = cells([1, 3, 6, 10, 15, 21], w=1.0, h=0.65, color=GREEN)
        for i, x in enumerate(B):
            x.move_to(A[i].get_center() + DOWN * 1.35)
        ar = VGroup(*[arrow(A[i], B[i], how="down", color=BLUE) for i in range(6)])
        dg = VGroup(*[Line(B[i].get_right() + DOWN * 0.0 + LEFT * 0.12, B[i + 1].get_left() + RIGHT * 0.12, color=RED, stroke_width=7) for i in range(5)])
        pic = VGroup(A, B, ar, dg)
        n = chip("the lanes are not independent: no option changes that", RED, 21)
        n2 = chip("a different algorithm (shift and add in the register) can help", GREEN, 21)
        fit(stack(c, pic, n, n2, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, [FadeIn(A), FadeIn(ar)], LaggedStart(*[FadeIn(b) for b in B], lag_ratio=0.8, run_time=3.0))
        self.L(2, LaggedStart(*[Create(d) for d in dg], lag_ratio=0.6, run_time=2.0))
        self.L(3, up(n))
        self.L(4, up(n2))


class Alias(Sec):
    SID = "alias"

    def body(self):
        t = title("Reason 2: the arrays might overlap")
        c = c_(func("mul"))
        mem = cells(["m0", "m1", "m2", "m3", "m4", "m5"], w=1.0, h=0.55, color=DIM, size=17)
        la = T("a = m + 1", 17, BLUE).next_to(mem[1], UP, buff=0.12)
        lb = T("b = m", 17, RED).next_to(mem[0], DOWN, buff=0.12)
        pic = VGroup(mem, la, lb)
        o = tm([l for l in cmd("gcc -O3 -fopt-info-vec -c") if ":23:23" in l and "8 byte" not in l], 17, head="gcc -O3 -fopt-info-vec, line 23")
        n = chip("restrict: you promise no overlap (broken promise = undefined behaviour)", GREEN, 20)
        n2 = chip("#pragma GCC ivdep: no dependency between iterations of this loop", PURPLE, 20)
        fit(stack(VGroup(c, pic).arrange(RIGHT, buff=0.6), o, n, n2, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(pic))
        self.L(2, Indicate(VGroup(mem[0], mem[1]), color=RED))
        self.L(3, FadeIn(o), Create(h := hl(o.lines[1])))
        self.L(4, FadeOut(h))
        self.L(5, up(n))
        self.L(6, up(n2))


class Cond(Sec):
    SID = "cond"

    def body(self):
        t = title("Reason 3: a conditional store")
        a, b = c_(func("void clamp"), size=19), c_(func("void clamp_all"), size=19)
        vals = cells([1, 7, 3, 9], w=0.8, h=0.5, color=BLUE, size=18)
        mask = cells(["-", "x", "-", "x"], w=0.8, h=0.5, color=YELLOW, size=18)
        res = cells([1, 5, 3, 5], w=0.8, h=0.5, color=GREEN, size=18)
        row = VGroup(vals, T("> 5 ?", 20, YELLOW), mask, T("select", 20, GREEN), res).arrange(RIGHT, buff=0.3)

        def tab(n):
            return bars([("scalar", B0[n], RED), ("SSE", B3[n], RED if B3[n] > 500 else GREEN), ("AVX2", BA[n], GREEN)], 0.0042, h=0.36, size=18, lab=1.1)

        ta, tb = tab("clamp"), tab("clamp_all")
        ra, rb = VGroup(a, ta).arrange(RIGHT, buff=0.5), VGroup(b, tb).arrange(RIGHT, buff=0.5)
        fit(stack(ra, rb, buff=0.35, aligned_edge=LEFT))
        row.move_to([0, b.get_y(), 0])
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(vals), [FadeIn(row[1]), FadeIn(mask)], [FadeIn(row[3]), FadeIn(res)])
        self.L(2, Create(h := hl(VGroup(*a.lines[2:4]), RED)))
        self.L(3, FadeOut(h), FadeIn(ta))
        self.L(4, FadeOut(row), FadeIn(b), Create(g := hl(b.lines[2], GREEN)))
        self.L(5, FadeOut(g), FadeIn(tb))


class Find(Sec):
    SID = "find"

    def body(self):
        t = title("Reasons 4 and 5: early exit, unknown call")
        a, b = c_(func("int find"), size=19), c_(func("void apply"), size=19)
        pg = cells([4, 8, 7, 2, "?", "?", "?", "?"], w=0.72, h=0.6, color=BLUE, size=18)
        for x in pg[4:]:
            x[0].set_stroke(RED)
        lab = T("found here", 16, GREEN).next_to(pg[2], UP, buff=0.12)
        lab2 = T("next page: may not exist", 16, RED).next_to(VGroup(*pg[4:]), UP, buff=0.12)
        pic = VGroup(pg, lab, lab2)
        n1 = chip(f"GCC 13: {B0['find']}, {B3['find']}, {BA['find']}: never vectorized", RED, 20)
        n2 = chip("GCC 14: early breaks, under conditions (release notes)", BLUE, 20)
        n3 = chip("memchr: by hand, with aligned loads that never cross a page", GREEN, 20)
        fit(stack(VGroup(a, pic).arrange(RIGHT, buff=0.5), n1, n2, n3, buff=0.35))
        b.move_to([0, a.get_y(), 0])
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(pg), FadeIn(lab), FadeIn(lab2))
        self.L(2, up(n1))
        self.L(3, up(n2))
        self.L(4, up(n3))
        self.L(5, [FadeOut(a), FadeOut(pic)], FadeIn(b), Create(hl(b.lines[2], RED)))


# ---------------------------------------------------------------- floats
class FloatOrder(Sec):
    SID = "float_order"

    def body(self):
        t = title("Reason 6: the order of float additions")
        b = bars([("sum_int, scalar", B0["sum_int"], RED), ("sum_int, AVX2", BA["sum_int"], GREEN),
                  ("sum_float, scalar", B0["sum_float"], RED), ("sum_float, AVX2", BA["sum_float"], RED)], 0.0042, h=0.28, size=17)
        L8 = VGroup(*[box(f"s{i}", 0.95, 0.55, BLUE, size=18) for i in range(8)]).arrange(RIGHT, buff=0.15)
        plus = T("eight partial sums, added at the end", 18, DIM)
        ps = stack(L8, plus, buff=0.12)
        l = cmd("gcc -O3 order.c")
        a = tm(l[:3], 19, head=SHORT)
        note = T("x = 1e8, y = -1e8, z = 1", 18, YELLOW)
        n = chip("the rules of the language keep your order", RED, 21)
        fit(stack(b, ps, a, note, n, buff=0.24))
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1, FadeIn(ps))
        self.L(2, Indicate(L8, color=YELLOW))
        self.L(3, FadeIn(a), FadeIn(note), Create(h := hl(a.lines[1], GREEN)), Transform(h, hl(a.lines[2], RED)))
        self.L(4, FadeOut(h), up(n))


class FloatAsm(Sec):
    SID = "float_asm"

    def body(self):
        t = title("\"Vectorized\", but not faster")
        rep = [x for x in run("gcc -O3 -fopt-info-vec -c") if ":47:" in x]
        r = tm(rep, 18, head="gcc -O3 -fopt-info-vec, line 47")
        l = run("objdump -d --no-show-raw-insn --disassemble=sum_float")
        i0, i1 = at(l, "addss"), at(l, "jne")
        a = asm(l[i0:i1 + 1], "objdump: sum_float(), gcc -O3, the loop", 20)
        b = bars([("scalar", B0["sum_float"], RED), ("-O3", B3["sum_float"], RED)], 0.0022, h=0.4, lab=1.2)
        n = chip("each addss waits for the one before: about 3 cycles each", BLUE, 20)
        n2 = chip("always measure", YELLOW, 21)
        fit(stack(r, VGroup(a, b).arrange(RIGHT, buff=0.5), n, n2, buff=0.35))
        ad = [i for i, x in enumerate(l[i0:i1 + 1]) if "addss" in x]
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, FadeIn(a), Create(h := hl(VGroup(*[a.lines[i] for i in ad]), RED)))
        self.L(2, FadeIn(b))
        self.L(3, FadeOut(h), up(n))
        self.L(4, up(n2))


class FastMath(Sec):
    SID = "fast_math"

    def body(self):
        t = title("Giving permission: -ffast-math")
        b = bars([("strict", BA["sum_float"], RED), ("-ffast-math", FAST, GREEN)], 0.005, h=0.34)
        l1, l2 = cmd("gcc -O3 order.c"), cmd("gcc -O3 -ffast-math order.c")
        a = tm([l1[0], l1[3], "", l2[0], l2[3]], 17, head=SHORT)
        ex = T("exact: 104857.6", 19, YELLOW, mono=True)
        n = chip("also assumes: no infinities, no NaN", RED, 21)
        n2 = chip("-fassociative-math -fno-signed-zeros -fno-trapping-math", BLUE, 20)
        fit(stack(b, a, ex, n, n2, buff=0.28))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(b))
        self.L(2, FadeIn(a), FadeIn(ex))
        self.L(3, Create(h := hl(a.lines[1], RED)), Transform(h, hl(a.lines[4], GREEN)))
        self.L(4, FadeOut(h), up(n))
        self.L(5, up(n2))


class Hand(Sec):
    SID = "hand"

    def body(self):
        t = title("By hand: intrinsics")
        l = func("static float sum_avx2", "hand.c")
        c = c_(l, "hand.c", 17)
        o = tm(run("gcc -O2 -Wall hand.c"), 17, head="./hand")
        s = asm(run("objdump -d --no-show-raw-insn --disassemble=sum_avx2"), "objdump: the loop", 17)
        n = chip("x86 only, and yours to maintain", YELLOW, 19)
        right = stack(o, s, n, buff=0.35)
        fit(VGroup(c, right).arrange(RIGHT, buff=0.35))
        L = lambda x: c.lines[at(l, x)]
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[at(l, "v0 = _mm256_setzero"):at(l, "v1 = _mm256_setzero") + 1]))))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "for (; i + 16"):at(l, "a + i + 8") + 1]), GREEN)))
        self.L(3, Transform(h, hl(VGroup(*c.lines[at(l, "float part"):at(l, "return s")]), PURPLE)))
        self.L(4, FadeOut(h), FadeIn(o), FadeIn(s))
        self.L(5, up(n))


# ---------------------------------------------------------------- memory, dispatch
class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("When memory is the limit", "add(), ns per 1000 elements, small VPS")

        def rows(p):
            return [(int(m[0]), int(m[1])) for m in (re.findall(r"\d+", x) for x in run(p))]

        s, v = rows("gcc -O2 -fno-tree-vectorize sizes.c"), rows("gcc -O3 -mavx2 sizes.c")
        xs = [-4.6, -1.6, 1.0, 3.6]
        tab = VGroup(VGroup(*[T(h, 20, DIM).move_to([x, 0, 0]) for h, x in zip(["all arrays", "scalar", "AVX2", "ratio"], xs)]))
        for i, ((kb, a), (_, b)) in enumerate(zip(s, v)):
            y = -0.55 * (i + 1)
            tab.add(VGroup(*[T(q, 22, col, mono=True).move_to([x, y, 0]) for q, col, x in
                             zip([f"{kb} KB", str(a), str(b), f"{a / b:.1f}x"], [FG, RED, GREEN, YELLOW], xs)]))
        n = chip("wider registers do not make the memory faster", RED, 21)
        n2 = chip("first small, contiguous data.  Then vectors.", GREEN, 21)
        fit(stack(tab, n, n2, buff=0.3), top=2.0)
        self.add(t)
        self.L(0, FadeIn(tab))
        self.L(1, Create(h := hl(tab[1], GREEN)))
        self.L(2, Transform(h, hl(tab[-1], RED)))
        self.L(3, FadeOut(h), up(n))
        self.L(4, up(n2))


class Dispatch(Sec):
    SID = "dispatch"

    def body(self):
        t = title("The right code for the right CPU")
        a = tm(["$ " + full("gcc -O3 -mavx512f")] + cmd("./b_512"), 16)
        n = chip("same trap: -march=native here, an older CPU there", RED, 19)
        n0 = chip("distributions: baseline x86-64, only SSE2 is guaranteed", DIM, 19)
        c1 = code(["if (__builtin_cpu_supports(\"avx2\"))"], 17, head="demo/hand.c (excerpt)", language="c")
        ls = Path("demo/clones.c").read_text(encoding="utf-8").splitlines()
        k = at(ls, "target_clones")
        c2 = code(ls[k:k + 5], 17, head="demo/clones.c (excerpt)", language="c")
        b = tm(cmd("nm clones"), 16)
        low = VGroup(stack(c1, c2, buff=0.2, aligned_edge=LEFT), b).arrange(RIGHT, buff=0.4)
        fit(stack(a, n, n0, buff=0.45))
        fit(low)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a), Create(h := hl(a.lines[2], RED)))
        self.L(2, FadeOut(h), up(n))
        self.L(3, up(n0))
        self.L(4, [FadeOut(a), FadeOut(n), FadeOut(n0)], FadeIn(c1))
        self.L(5, FadeIn(c2), FadeIn(b), Create(g := hl(VGroup(*b.lines[2:5]), GREEN)))
        self.L(6, FadeOut(g))


class Checklist(Sec):
    SID = "checklist"

    def body(self):
        t = title("Checklist for a hot loop")
        r = VGroup(box("plain arrays, simple counter, calls inlined", 11.5, 0.7, BLUE, size=22),
                   box("small element types: more lanes", 11.5, 0.7, BLUE, size=22),
                   box("restrict;  a select instead of a conditional store", 11.5, 0.7, GREEN, size=22),
                   box("float sums: does the order matter?  decide", 11.5, 0.7, YELLOW, size=22),
                   box("-O3, -fopt-info-vec, look for ps and ymm, then measure", 11.5, 0.7, RED, size=22))
        fit(r.arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, up(r[k]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("one instruction, several lanes", 11.5, 0.85, BLUE, size=22, sub="4 floats with SSE, 8 with AVX2, or 32 bytes"),
                   box("the compiler does it when it can prove independence", 11.5, 0.85, GREEN, size=22),
                   box("it gives up on", 11.5, 0.85, RED, size=22, sub="dependencies, aliasing, conditional stores, early exits, unknown calls, float order"),
                   box("-O2 skips most loops", 11.5, 0.85, YELLOW, size=22, sub="and \"vectorized\" does not always mean faster"))
        nx = chip("Next in architecture  ·  arch10: cache coherence (MESI)", BLUE, 21)
        fit(stack(*g, nx, buff=0.24))
        self.add(t)
        for k in range(4):
            self.L(k, up(g[k]))
        self.L(4, up(nx))
        self.L(5, 0.3)
