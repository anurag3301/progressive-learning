"""cpp13 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS,
Ubuntu 24.04, g++ 13.3, clang 18.1.3, x86-64). Tabs became spaces; shortened or
re-wrapped output says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, CurvedArrow, DashedVMobject, FadeIn, FadeOut,
    GrowArrow, GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform,
    TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, clang 18)"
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


def note(s, color=YELLOW, size=22):
    return T(s, size, color)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  13", 20, BLUE, weight="BOLD")
        big = T("Undefined behaviour", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.2)
        bar = Line(LEFT * 3, RIGHT * 3, color=RED, stroke_width=6).next_to(card, DOWN, buff=0.3)
        o = VGroup(chip("-O0: works", GREEN, 22), chip("-O2: breaks", RED, 22)).arrange(RIGHT, buff=0.5)
        o.next_to(bar, DOWN, buff=0.35)
        blame = T("the optimizer is not broken: the program was", 24, YELLOW).next_to(o, DOWN, buff=0.3)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("what it is", "why it exists", "how optimizers use it")])
        t1.arrange(RIGHT, buff=0.25).next_to(blame, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, RED, 20) for s in ("infinite loop", "deleted overflow check", "deleted null check")])
        t2.arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        t3 = chip("caught by -fsanitize=undefined", GREEN, 20).next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  clang 18  ·  x86-64  ·  all output is real", 20, GREEN)
        env.next_to(t3, DOWN, buff=0.3)
        fit(VGroup(card, bar, o, blame, t1, t2, t3, env), top=3.5)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT),
               FadeIn(o, shift=UP * 0.2))
        self.L(1, FadeIn(blame, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(t3, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- what is UB
class WhatIs(Sec):
    SID = "what_is"

    def body(self):
        t = title("Three kinds of 'it depends'")
        self.add(t)
        k1 = box("implementation-defined", 4.1, 1.6, BLUE, size=22, sub="differs, but documented\nsizeof(int)")
        k2 = box("unspecified", 4.1, 1.6, PURPLE, size=22, sub="one of several outcomes\norder of f(a(), b()) args")
        k3 = box("undefined", 4.1, 1.6, RED, size=22, sub="no requirements\nat all")
        row = VGroup(k1, k2, k3).arrange(RIGHT, buff=0.3)
        fit(row).set_y(1.4)
        self.L(0, 0.3)
        self.L(1, FadeIn(k1, shift=UP * 0.2))
        self.L(2, FadeIn(k2, shift=UP * 0.2))
        q = T("\"behavior for which this document imposes no requirements\"", 22, FG)
        src = T("[defns.undefined], C++ working draft", 16, DIM)
        qg = VGroup(q, src).arrange(DOWN, buff=0.1).next_to(row, DOWN, buff=0.45)
        self.L(3, FadeIn(k3, shift=UP * 0.2), FadeIn(qg))
        nots = VGroup(*[chip(s, DIM, 20) for s in ("not 'it crashes'", "not 'a random value'", "not 'what the CPU does'")])
        nots.arrange(RIGHT, buff=0.25).next_to(qg, DOWN, buff=0.35)
        fit(nots, top=nots.get_top()[1]).set_x(0)
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in nots], lag_ratio=0.3, run_time=1.2))
        bar = Rectangle(width=10, height=0.35, color=GREEN, fill_color=GREEN, fill_opacity=0.35)
        bar.next_to(nots, DOWN, buff=0.45)
        lab = T("one execution", 18, DIM).next_to(bar, LEFT, buff=0.2)
        mark = Line(UP * 0.3, DOWN * 0.3, color=RED, stroke_width=6).move_to(bar).shift(RIGHT * 1.5)
        self.L(5, [FadeIn(bar), FadeIn(lab), Create(mark)],
               bar.animate.set_color(RED).set_fill(RED, opacity=0.35))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why leave holes on purpose?")
        self.add(t)
        self.L(0, 0.3)
        h = VGroup(T("history", 28, BLUE, weight="BOLD"),
                   chip("many integer formats", BLUE, 20), chip("some trap on overflow", BLUE, 20),
                   chip("so: use the native add", BLUE, 20)).arrange(DOWN, buff=0.2)
        s = VGroup(T("speed", 28, GREEN, weight="BOLD"),
                   chip("no bounds check per index", GREEN, 20),
                   chip("no overflow check per add", GREEN, 20)).arrange(DOWN, buff=0.2)
        cols = VGroup(h, s).arrange(RIGHT, buff=1.5, aligned_edge=UP)
        fit(cols).set_y(1.0)
        self.L(1, FadeIn(h[0]), LaggedStart(FadeIn(h[1]), FadeIn(h[2]), lag_ratio=0.5, run_time=1.0))
        self.L(2, FadeIn(h[3], shift=UP * 0.2))
        self.L(3, FadeIn(s[0]), LaggedStart(FadeIn(s[1]), FadeIn(s[2]), lag_ratio=0.5, run_time=1.0))
        you = box("you", 2.6, 0.9, YELLOW, size=24, sub="promise: no UB")
        cc = box("compiler", 2.6, 0.9, BLUE, size=24, sub="does not check")
        deal = VGroup(you, cc).arrange(RIGHT, buff=3.0).next_to(cols, DOWN, buff=0.5)
        a = arrow(you, cc, color=YELLOW)
        self.L(4, [FadeIn(you), FadeIn(cc)], GrowArrow(a))
        fact = T("the optimizer treats your promise as a fact", 24, RED).next_to(deal, DOWN, buff=0.3)
        self.L(5, FadeIn(fact, shift=UP * 0.2), Indicate(cc, color=RED))


# ---------------------------------------------------------------- reasoning
class Reasoning(Sec):
    SID = "reasoning"

    def body(self):
        t = title("How the optimizer reasons")
        self.add(t)
        self.L(0, 0.3)
        rows = [("signed overflow is UB", "x + 1 > x is always true"),
                ("an int counter never wraps", "64-bit index, known trip count, vectorize"),
                ("*p was already read", "p != nullptr from here on")]
        g = VGroup()
        for a_, b_ in rows:
            l = box(a_, 4.6, 0.8, YELLOW, size=20)
            r = box(b_, 6.2, 0.8, BLUE, size=20)
            VGroup(l, r).arrange(RIGHT, buff=1.0)
            g.add(VGroup(l, r))
        g.arrange(DOWN, buff=0.35)
        fit(g).set_y(1.0)
        arrs = [arrow(row[0], row[1]) for row in g]
        for i in range(3):
            self.L(i + 1, FadeIn(g[i][0], shift=RIGHT * 0.2), [GrowArrow(arrs[i]), FadeIn(g[i][1])])
        ok = chip("correct program: faster", GREEN, 22)
        bad = chip("buggy program: stranger", RED, 22)
        VGroup(ok, bad).arrange(RIGHT, buff=0.6).next_to(g, DOWN, buff=0.45)
        self.L(4, FadeIn(ok, shift=UP * 0.2))
        self.L(5, FadeIn(bad, shift=UP * 0.2))


# ---------------------------------------------------------------- loop code
LOOP_SRC = ["#include <iostream>",
            " ",
            "int main() {",
            "    for (int i = 0; i < 4; ++i)",
            "        std::cout << i * 1000000000 << '\\n';",
            "}"]


class LoopCode(Sec):
    SID = "loop_code"

    def body(self):
        t = title("Example 1: a four-pass loop")
        self.add(t)
        c = code(LOOP_SRC, 24, head="demo/loop.cpp")
        vals = VGroup()
        for i, (v, col) in enumerate((("0", GREEN), ("1000000000", GREEN), ("2000000000", GREEN),
                                       ("3000000000 ?", RED))):
            vals.add(box(f"i={i}:  {v}", 3.6, 0.6, col, size=20))
        vals.arrange(DOWN, buff=0.15)
        mx = T("INT_MAX = 2147483647", 20, YELLOW, mono=True)
        right = VGroup(mx, vals).arrange(DOWN, buff=0.25)
        VGroup(c, right).arrange(RIGHT, buff=0.6)
        fit(VGroup(c, right))
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:5]))
        self.L(1, Create(b))
        self.L(2, FadeIn(mx))
        self.L(3, LaggedStart(*[FadeIn(v, shift=LEFT * 0.2) for v in vals], lag_ratio=0.3, run_time=1.5),
               Indicate(vals[3], color=RED))
        guess = note("guess: a negative number, then the loop ends", DIM, 22)
        guess.next_to(VGroup(c, right), DOWN, buff=0.45).set_x(0)
        self.L(4, FadeOut(b), FadeIn(guess, shift=UP * 0.2))


# ---------------------------------------------------------------- loop run
O0_OUT = ["$ g++ -O0 loop.cpp -o loop && ./loop",
          "0",
          "1000000000",
          "2000000000",
          "-1294967296"]
O2_OUT = ["$ g++ -O2 loop.cpp -o loop",
          "loop.cpp:6:40: warning: iteration 3 invokes",
          "  undefined behavior [-Waggressive-loop-optimizations]",
          "$ timeout 1 ./loop | head -8",
          "0",
          "1000000000",
          "2000000000",
          "-1294967296",
          "-294967296",
          "705032704",
          "1705032704",
          "-1589934592",
          "$ timeout 2 ./loop > /dev/null; echo \"exit status $?\"",
          "exit status 124"]


class LoopRun(Sec):
    SID = "loop_run"

    def body(self):
        t = title("-O0 vs -O2")
        self.add(t)
        a = term(O0_OUT, 20, head=ENV)
        b = term(O2_OUT, 20, head="-O2  (warning re-wrapped, notes omitted)")
        VGroup(a, b).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(VGroup(a, b))
        reveal(b, 0)
        self.L(0, FadeIn(a, shift=UP * 0.2), Create(hl(a.lines[4], GREEN)))
        self.L(1, FadeIn(b), show(b, 0, 3))
        self.L(2, show(b, 3, 8))
        self.L(3, show(b, 8, 12), Create(hl(VGroup(*b.lines[8:12]), RED)))
        self.L(4, show(b, 12, 14), Create(hl(b.lines[13], RED)))
        n = note("for (int i = 0; i < 4; ++i)  never ends", RED, 24).next_to(a, DOWN, buff=0.5).align_to(a, LEFT)
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- loop asm
ASM = ["main:",
       "    ...",
       "    xorl    %ebx, %ebx",
       ".L4:",
       "    movq    %rbp, %rdi",
       "    movl    %ebx, %esi",
       "    call    _ZNSolsEi@PLT",
       "    ...",
       ".L3:",
       "    addl    $1000000000, %ebx",
       "    jmp     .L4"]


class LoopAsm(Sec):
    SID = "loop_asm"

    def body(self):
        t = title("What G++ made of it")
        self.add(t)
        c = code(ASM, 22, head="g++ -O2 -S loop.cpp  (shortened)", language="gas")
        steps = VGroup(
            box("ebx = i * 1000000000", 5.6, 0.7, BLUE, size=20),
            box("ebx += 1000000000 each pass", 5.6, 0.7, BLUE, size=20),
            box("i < 4   becomes   ebx < 4000000000", 5.6, 0.7, YELLOW, size=20),
            box("an int is always < 4000000000", 5.6, 0.7, RED, size=20),
            box("test removed: jmp, no cmp", 5.6, 0.7, RED, size=20),
        ).arrange(DOWN, buff=0.2)
        n = note("each step is valid for programs without overflow", GREEN, 22)
        top = VGroup(c, steps).arrange(RIGHT, buff=0.5)
        fit(VGroup(top, n).arrange(DOWN, buff=0.3))
        b = hl(c.lines[2])
        self.L(0, FadeIn(c, shift=UP * 0.2), [FadeIn(steps[0]), Create(b)])
        self.L(1, Transform(b, hl(c.lines[9])), FadeIn(steps[1]))
        self.L(2, FadeIn(steps[2]))
        self.L(3, FadeIn(steps[3]))
        self.L(4, Transform(b, hl(c.lines[10], RED)), FadeIn(steps[4]))
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- other compilers
OTHER_OUT = ["$ clang++ -O2 loop.cpp -o loop && ./loop",
             "0",
             "1000000000",
             "2000000000",
             "-1294967296",
             "$ g++ -O2 -fwrapv loop.cpp -o loop && ./loop",
             "0",
             "1000000000",
             "2000000000",
             "-1294967296"]


class LoopOther(Sec):
    SID = "loop_other"

    def body(self):
        t = title("Other compilers, other flags")
        self.add(t)
        tm = term(OTHER_OUT, 21, head=ENV)
        side = VGroup(chip("g++ -O2: forever", RED, 22), chip("clang -O2: 4 lines", GREEN, 22),
                      chip("both are correct", YELLOW, 22), chip("versions and flags differ too", YELLOW, 20),
                      chip("-fwrapv: 4 lines", BLUE, 22), chip("-fwrapv = a dialect", DIM, 22))
        side.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        VGroup(tm, side).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        fit(VGroup(tm, side))
        reveal(tm, 0)
        self.L(0, FadeIn(tm), show(tm, 0, 5),
               FadeIn(side[0]), FadeIn(side[1]))
        self.L(1, FadeIn(side[2], shift=LEFT * 0.2))
        self.L(2, FadeIn(side[3], shift=LEFT * 0.2))
        self.L(3, show(tm, 5, 10), FadeIn(side[4], shift=LEFT * 0.2))
        self.L(4, FadeIn(side[5], shift=LEFT * 0.2))


# ---------------------------------------------------------------- overflow check
CHECK_SRC = ["bool will_overflow(int x) {",
             "    return x + 1 < x;      // UB when x == INT_MAX",
             "}"]
CHECK_OUT = ["$ objdump -d --no-show-raw-insn -C check  # -O2",
             "0000000000001180 <will_overflow(int)>:",
             "    1180:  endbr64",
             "    1184:  xor    %eax,%eax",
             "    1186:  ret",
             "$ g++ -O0 check.cpp -o check && ./check",
             "will_overflow(INT_MAX) = 0",
             "$ g++ -O2 check.cpp -o check && ./check",
             "will_overflow(INT_MAX) = 0"]


class Check(Sec):
    SID = "check"

    def body(self):
        t = title("Example 2: an overflow check")
        self.add(t)
        c = code(CHECK_SRC, 22, head="demo/check.cpp (excerpt)")
        tm = term(CHECK_OUT, 20, head=ENV + "  (grep lines omitted)")
        wrap = note("with wrap-around: true only for INT_MAX", DIM, 22)
        assume = note("compiler: x + 1 never wraps, so never < x", RED, 22)
        notes = VGroup(wrap, assume).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        g = VGroup(c, notes, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g)
        reveal(tm, 0)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(wrap))
        self.L(2, FadeIn(assume))
        self.L(3, FadeIn(tm), show(tm, 0, 5))
        self.L(4, show(tm, 5, 9), Create(hl(VGroup(tm.lines[6], tm.lines[8]), RED)))
        self.L(5, Indicate(c.lines[1], color=RED))


# ---------------------------------------------------------------- null check
NULL_SRC = ["int read_or_default(int* p) {",
            "    int v = *p;           // if p is null, this is UB ...",
            "    if (p == nullptr)     // ... so p cannot be null here",
            "        return -1;",
            "    return v;",
            "}"]
NULL_A = ["$ g++ -O2 ...  # default",
          "<read_or_default(int*)>:",
          "  endbr64",
          "  mov    (%rdi),%eax",
          "  ret"]
NULL_B = ["$ g++ -O2 -fno-delete-null-pointer-checks ...",
          "<read_or_default(int*)>:",
          "  endbr64",
          "  test   %rdi,%rdi",
          "  mov    $0xffffffff,%eax",
          "  cmovne (%rdi),%eax",
          "  ret"]
KMAKE = ["KBUILD_CFLAGS += -fno-strict-aliasing",
         "KBUILD_CFLAGS += -fno-delete-null-pointer-checks",
         "# disable invalid \"can't wrap\" optimizations for signed / pointers",
         "KBUILD_CFLAGS += -fno-strict-overflow"]


class NullCheck(Sec):
    SID = "nullcheck"

    def body(self):
        t = title("Example 3: dereference, then check")
        self.add(t)
        c = code(NULL_SRC, 21, head="demo/nullcheck.cpp (excerpt)")
        a = term(NULL_A, 19, head="objdump (addresses trimmed)")
        b = term(NULL_B, 19, head="objdump (addresses trimmed)")
        asm = VGroup(a, b).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        g = VGroup(c, asm).arrange(DOWN, buff=0.3)
        fit(g)
        h1, h2 = hl(c.lines[1]), hl(VGroup(*c.lines[2:4]), RED)
        h3, h4 = hl(a.lines[3], RED), hl(b.lines[3], GREEN)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(h1))
        self.L(1, Create(h2))
        self.L(2, FadeIn(a, shift=UP * 0.2), Create(h3))
        self.L(3, FadeIn(b, shift=UP * 0.2), Create(h4))
        k = chip("2009: Linux tun driver, a deleted null check became exploitable", RED, 20)
        m = code(KMAKE, 20, head="linux v6.8 Makefile (excerpts, not contiguous)", language="make")
        kg = VGroup(k, m).arrange(DOWN, buff=0.3)
        fit(kg)
        self.L(4, FadeOut(VGroup(c, a, b, h1, h2, h3, h4)), FadeIn(k, shift=UP * 0.2))
        self.L(5, FadeIn(m, shift=UP * 0.2))


# ---------------------------------------------------------------- bounds
BOUNDS_SRC = ["int table[4] = {1, 2, 3, 4};",
              " ",
              "bool exists(int v) {",
              "    for (int i = 0; i <= 4; ++i)   // i == 4: out of bounds",
              "        if (table[i] == v)",
              "            return true;",
              "    return false;",
              "}"]
BOUNDS_OUT = ["$ g++ -O0 bounds.cpp -o bounds && ./bounds",
              "exists(42) = 0",
              "$ g++ -O2 bounds.cpp -o bounds && ./bounds",
              "exists(42) = 1",
              "$ objdump -d --no-show-raw-insn -C bounds",
              "0000000000001180 <exists(int)>:",
              "    1180:  endbr64",
              "    1184:  mov    $0x1,%eax",
              "    1189:  ret",
              "$ clang++ -O2 bounds.cpp -o bounds && ./bounds",
              "exists(42) = 0"]


class Bounds(Sec):
    SID = "bounds"

    def body(self):
        t = title("Example 4: one past the end")
        self.add(t)
        c = code(BOUNDS_SRC, 20, head="demo/bounds.cpp (excerpt)")
        tbl = VGroup(*[box(str(v), 0.8, 0.6, BLUE, size=20) for v in (1, 2, 3, 4)])
        ghost = DashedVMobject(Rectangle(width=0.8, height=0.6, color=RED))
        tbl.add(VGroup(ghost, T("?", 20, RED)))
        tbl.arrange(RIGHT, buff=0)
        idx = VGroup(*[T(f"[{i}]", 14, DIM, mono=True).next_to(tbl[i], DOWN, buff=0.08) for i in range(5)])
        tg = VGroup(tbl, idx)
        tm = term(BOUNDS_OUT, 19, head=ENV + "  (grep omitted)")
        left = VGroup(c, tg).arrange(DOWN, buff=0.4)
        g = VGroup(left, tm).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g)
        reveal(tm, 0)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(VGroup(*tbl[:4]), *idx[:4]), Create(hl(c.lines[3])))
        self.L(1, FadeIn(tbl[4]), FadeIn(idx[4]), Indicate(tbl[4], color=RED))
        self.L(2, FadeIn(tm), show(tm, 0, 2))
        self.L(3, show(tm, 2, 4), Create(hl(tm.lines[3], RED)))
        logic = note("reach [4] = UB, so one of [0..3] matched", RED, 20).next_to(tg, DOWN, buff=0.25)
        self.L(4, FadeIn(logic, shift=UP * 0.2))
        self.L(5, show(tm, 4, 11), Create(hl(tm.lines[7], RED)))


# ---------------------------------------------------------------- missing return
SIGN_SRC = ["int sign(int x) {",
            "    if (x > 0) return 1;",
            "    if (x < 0) return -1;",
            "    // forgot: return 0;",
            "}"]
SIGN_OUT = ["$ g++ -O0 noreturn.cpp -o noreturn",
            "noreturn.cpp:8:1: warning: control reaches end of",
            "  non-void function [-Wreturn-type]",
            "$ ./noreturn",
            "sign(5) = 1",
            "Illegal instruction (core dumped)",
            "$ g++ -O2 noreturn.cpp -o noreturn 2>/dev/null; ./noreturn",
            "sign(5) = 1",
            "sign(0) = -1",
            "$ objdump -d --no-show-raw-insn -C noreturn  # sign(int)",
            "    11d4:  xor    %eax,%eax",
            "    11d6:  test   %edi,%edi",
            "    11d8:  setg   %al",
            "    11db:  lea    -0x1(%rax,%rax,1),%eax",
            "    11df:  ret"]


class NoReturn(Sec):
    SID = "noreturn"

    def body(self):
        t = title("Example 5: falling off the end")
        self.add(t)
        c = code(SIGN_SRC, 22, head="demo/noreturn.cpp (excerpt)")
        tm = term(SIGN_OUT, 19, head=ENV + "  (re-wrapped, shortened)")
        cside = VGroup(c)
        g = VGroup(cside, tm).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g)
        reveal(tm, 0)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(hl(c.lines[3], RED)))
        self.L(1, FadeIn(tm), show(tm, 0, 3))
        self.L(2, show(tm, 3, 6), Create(hl(tm.lines[5], RED)))
        self.L(3, show(tm, 6, 9), Create(hl(tm.lines[8], RED)))
        f = note("x > 0 ? 1 : -1\n= 2 * (x > 0) - 1", YELLOW, 22)
        f.next_to(c, DOWN, buff=0.4).align_to(c, LEFT)
        self.L(4, show(tm, 9, 15), FadeIn(f, shift=UP * 0.2))
        cn = note("C: UB only if the caller\nuses the value", DIM, 20).next_to(f, DOWN, buff=0.35).align_to(c, LEFT)
        self.L(5, FadeIn(cn, shift=UP * 0.2))


# ---------------------------------------------------------------- time travel
class TimeTravel(Sec):
    SID = "time_travel"

    def body(self):
        t = title("UB reaches backwards")
        self.add(t)
        s1 = box("int v = *p;", 3.6, 0.8, YELLOW, size=22)
        s2 = box("if (p == nullptr) return -1;", 5.4, 0.8, RED, size=22)
        s3 = box("return v;", 3.0, 0.8, BLUE, size=22)
        row = VGroup(s1, s2, s3).arrange(RIGHT, buff=0.5)
        fit(row).set_y(1.6)
        a1, a2 = arrow(s1, s2), arrow(s2, s3)
        ca = CurvedArrow(s1.get_bottom() + DOWN * 0.1, s2.get_bottom() + DOWN * 0.1, color=RED, angle=1.2)
        lab = T("assumption from line 1 deletes line 2", 20, RED).next_to(ca, DOWN, buff=0.1)
        q = T("\"... not even with regard to operations\npreceding the first undefined operation\"", 22, FG)
        qs = T("C++ standard up to C++23, [intro.abstract]", 16, DIM)
        qg = VGroup(q, qs).arrange(DOWN, buff=0.1).next_to(lab, DOWN, buff=0.3)
        no = chip("not: 'it was fine up to the bad line'", RED, 20).next_to(qg, DOWN, buff=0.25)
        d = T("C++26 draft: a \"defined prefix\", then arbitrary behaviour afterwards", 20, BLUE)
        d.next_to(qg, DOWN, buff=0.3)
        far = chip("effects show up far away: in time and in code", YELLOW, 22).next_to(d, DOWN, buff=0.25)
        fit(VGroup(row, a1, a2, ca, lab, qg, no, d, far))
        self.L(0, FadeIn(row), GrowArrow(a1), GrowArrow(a2), [Create(ca), FadeIn(lab)])
        self.L(1, FadeIn(qg, shift=UP * 0.2))
        self.L(2, FadeIn(no, shift=UP * 0.2))
        self.L(3, [FadeOut(no), FadeIn(d)])
        self.L(4, FadeIn(far, shift=UP * 0.2))


# ---------------------------------------------------------------- catalogue
class Catalogue(Sec):
    SID = "catalogue"

    def body(self):
        t = title("Common undefined behaviour")
        self.add(t)
        self.L(0, 0.3)
        groups = [
            ["signed overflow", "shift < 0 or >= width"],
            ["out-of-bounds access", "null dereference"],
            ["dangling reference", "use after free", "double free"],
            ["uninitialized read", "wrong-type access (aliasing)", "data race"],
            ["missing return", "side-effect-free endless loop"],
        ]
        rows = VGroup(*[VGroup(*[chip(s, RED, 20) for s in grp]).arrange(RIGHT, buff=0.2) for grp in groups])
        uns = chip("unsigned overflow: defined, wraps mod 2^N", GREEN, 20)
        allg = VGroup(*rows, uns).arrange(DOWN, buff=0.25)
        fit(allg)
        for i, r in enumerate(rows):
            self.L(i + 1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in r], lag_ratio=0.3, run_time=1.0))
        self.L(6, FadeIn(uns, shift=UP * 0.2))


# ---------------------------------------------------------------- lifetime
LT_SRC = ["std::vector<int> v = {1, 2, 3};",
          "int* first = &v[0];",
          "v.push_back(4);          // may reallocate: first dangles",
          "std::printf(\"*first = %d\\n\", *first);"]
LT_OUT = ["$ g++ -O2 lifetime.cpp -o lifetime && ./lifetime",
          "*first = 2064295372",
          "$ g++ -O1 -g -fsanitize=address lifetime.cpp -o lifetime && ./lifetime",
          "ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010",
          "READ of size 4 at 0x502000000010 thread T0",
          "    #0 ... in main .../demo/lifetime.cpp:9",
          "freed by thread T0 here:",
          "    #4 ... in std::vector<int>::_M_realloc_insert<int>(...)",
          "           /usr/include/c++/13/bits/vector.tcc:519"]


class Lifetime(Sec):
    SID = "lifetime"

    def body(self):
        t = title("Lifetime: a pointer into a growing vector")
        self.add(t)
        c = code(LT_SRC, 20, head="demo/lifetime.cpp (excerpt)")
        old = VGroup(*[box(str(v), 0.7, 0.55, BLUE, size=20) for v in (1, 2, 3)]).arrange(RIGHT, buff=0)
        new = VGroup(*[box(str(v), 0.7, 0.55, GREEN, size=20) for v in (1, 2, 3, 4)]).arrange(RIGHT, buff=0)
        p = T("first", 20, YELLOW, mono=True)
        bufs = VGroup(old, new).arrange(RIGHT, buff=1.2)
        p.next_to(old[0], UP, buff=0.35)
        diag = VGroup(bufs, p)
        tm = term(LT_OUT, 18, head=ENV + "  (ASan shortened, frames trimmed)")
        g = VGroup(VGroup(c, diag).arrange(RIGHT, buff=0.6), tm).arrange(DOWN, buff=0.3)
        fit(g)
        pa = arrow(p, old[0], color=YELLOW, how="down")
        reveal(tm, 0)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(old), FadeIn(p), GrowArrow(pa))
        x = Line(old.get_corner(UP + LEFT), old.get_corner(DOWN + RIGHT), color=RED, stroke_width=5)
        self.L(2, TransformFromCopy(old, VGroup(*new[:3])), [FadeIn(new[3]), Create(x)])
        self.L(3, FadeIn(tm), show(tm, 0, 2))
        self.L(4, show(tm, 2, 6), Create(hl(tm.lines[3], RED)))
        self.L(5, show(tm, 6, 9), Create(hl(VGroup(*tm.lines[7:9]), YELLOW)))


# ---------------------------------------------------------------- constexpr
CE_SRC = ["constexpr int next(int x) { return x + 1; }",
          " ",
          "static_assert(next(41) == 42);        // fine",
          "static_assert(next(INT_MAX) > 0);     // overflow"]
CE_OUT = ["$ g++ -std=c++20 -c constexpr_ub.cpp -o /dev/null",
          "constexpr_ub.cpp:7:29: error: non-constant condition",
          "  for static assertion",
          "constexpr_ub.cpp:7:19:   in 'constexpr' expansion",
          "  of 'next(2147483647)'",
          "constexpr_ub.cpp:7:29: error: overflow in constant",
          "  expression [-fpermissive]"]


class Constexpr(Sec):
    SID = "constexpr"

    def body(self):
        t = title("Constant evaluation must reject UB")
        self.add(t)
        q = T("evaluation of a constant expression never exhibits\nbehavior explicitly specified as undefined", 22, FG)
        qs = T("[defns.undefined], note", 16, DIM)
        qg = VGroup(q, qs).arrange(DOWN, buff=0.1)
        c = code(CE_SRC, 22, head="demo/constexpr_ub.cpp (excerpt)")
        tm = term(CE_OUT, 20, head=ENV + "  (re-wrapped, source lines omitted)")
        g = VGroup(qg, c, tm).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(tm, 0)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(qg, shift=UP * 0.2))
        self.L(2, Create(hl(c.lines[3])))
        self.L(3, FadeIn(tm), show(tm, 0, 7), Create(hl(VGroup(*tm.lines[5:7]), RED)))
        tip = chip("constexpr tests check your inputs at compile time", GREEN, 20)
        tip.move_to(qg)
        self.L(4, [FadeOut(qg), FadeIn(tip)])


# ---------------------------------------------------------------- ubsan
UB1 = ["$ g++ -O2 -fsanitize=undefined loop.cpp -o loop && ./loop",
       "loop.cpp:6:40: runtime error: signed integer overflow:",
       "  3 * 1000000000 cannot be represented in type 'int'",
       "0",
       "1000000000",
       "2000000000",
       "-1294967296"]
UB2 = ["$ g++ -O2 -fsanitize=undefined check.cpp -o check && ./check",
       "check.cpp:6:14: runtime error: signed integer overflow:",
       "  2147483647 + 1 cannot be represented in type 'int'",
       "will_overflow(INT_MAX) = 1"]
UB3 = ["$ g++ -O2 -fsanitize=undefined bounds.cpp -o bounds && ./bounds",
       "bounds.cpp:8:20: runtime error: index 4 out of bounds",
       "  for type 'int [4]'"]
UB4 = ["$ g++ -O2 -fsanitize=undefined noreturn.cpp -o noreturn; ./noreturn",
       "sign(5) = 1",
       "noreturn.cpp:4:31: runtime error: execution reached the end",
       "  of a value-returning function without returning a value"]


class Ubsan(Sec):
    SID = "ubsan"

    def body(self):
        t = title("UBSan: -fsanitize=undefined")
        self.add(t)
        ins = VGroup(box("a + b", 2.2, 0.7, BLUE, size=22),
                     box("check: fits in int?", 3.6, 0.7, GREEN, size=20),
                     box("report file:line", 3.2, 0.7, YELLOW, size=20)).arrange(RIGHT, buff=0.6)
        fit(ins).set_y(1.9)
        a1, a2 = arrow(ins[0], ins[1]), arrow(ins[1], ins[2])
        self.L(0, FadeIn(ins[0]), [GrowArrow(a1), FadeIn(ins[1])])
        self.L(1, [GrowArrow(a2), FadeIn(ins[2])])
        head = ENV + "  (re-wrapped)"
        panels = [term(x, 20, head=head) for x in (UB1, UB2, UB3, UB4)]
        for p in panels:
            fit(p, top=1.1)
        h0 = hl(VGroup(*panels[0].lines[1:3]), RED)
        self.L(2, FadeIn(panels[0], shift=UP * 0.2), Create(h0))
        h = hl(panels[1].lines[3], YELLOW)
        self.L(3, [FadeOut(panels[0]), FadeOut(h0), FadeIn(panels[1])], Create(h))
        self.L(4, [FadeOut(panels[1]), FadeOut(h), FadeIn(panels[2])])
        self.L(5, [FadeOut(panels[2]), FadeIn(panels[3])])
        done = chip("4 bugs, 1 flag, 0 source changes", GREEN, 22).next_to(panels[3], DOWN, buff=0.3)
        self.L(6, FadeIn(done, shift=UP * 0.2))


# ---------------------------------------------------------------- ubsan in practice
REC_OUT = ["$ g++ -O2 -fsanitize=undefined -fno-sanitize-recover=all check.cpp -o check",
           "$ ./check; echo \"exit status $?\"",
           "check.cpp:6:14: runtime error: signed integer overflow:",
           "  2147483647 + 1 cannot be represented in type 'int'",
           "exit status 1"]


class UbsanUse(Sec):
    SID = "ubsan_use"

    def body(self):
        t = title("Using the sanitizers")
        self.add(t)
        d = chip("default: report and keep running", BLUE, 22)
        tm = term(REC_OUT, 20, head=ENV + "  (re-wrapped)")
        pts = VGroup(chip("only paths your tests execute", YELLOW, 20),
                     chip("slower, bigger: test builds, not release", YELLOW, 20),
                     chip("-fsanitize=address,undefined in one build", GREEN, 20))
        pts.arrange(DOWN, buff=0.2)
        g = VGroup(d, tm, pts).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(tm, 0)
        self.L(0, FadeIn(d, shift=UP * 0.2))
        self.L(1, FadeIn(tm), show(tm, 0, 5), Create(hl(tm.lines[4], RED)))
        for i in range(3):
            self.L(i + 2, FadeIn(pts[i], shift=UP * 0.2))


# ---------------------------------------------------------------- fixes
FIX_SRC = ["bool will_overflow_cmp(int x) { return x == INT_MAX; }",
           " ",
           "bool will_overflow_builtin(int x) {",
           "    int r;",
           "    return __builtin_add_overflow(x, 1, &r);",
           "}",
           " ",
           "bool will_overflow_unsigned(int x) {",
           "    return static_cast<unsigned>(x) + 1u",
           "         > static_cast<unsigned>(INT_MAX);",
           "}"]
FIX_OUT = ["$ g++ -O2 -Wall fixed.cpp -o fixed && ./fixed",
           "cmp=1 builtin=1 unsigned=1",
           "UINT_MAX + 1 = 0"]


class Fixes(Sec):
    SID = "fixes"

    def body(self):
        t = title("The overflow check, done right")
        self.add(t)
        c = code(FIX_SRC, 20, head="demo/fixed.cpp (excerpt, re-wrapped)")
        tm = term(FIX_OUT, 20, head=ENV)
        g = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g)
        reveal(tm, 0)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], GREEN)
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(*c.lines[2:6]), GREEN)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[7:11]), GREEN)))
        self.L(4, [FadeOut(b), FadeIn(tm)], show(tm, 0, 2))
        self.L(5, show(tm, 2, 3), Create(hl(tm.lines[2], GREEN)))


# ---------------------------------------------------------------- habits
class Habits(Sec):
    SID = "habits"

    def body(self):
        t = title("Habits that keep UB out")
        self.add(t)
        self.L(0, 0.3)
        items = VGroup(
            box("-Wall -Wextra, and read them", 8.5, 0.85, BLUE, size=24, sub="two of today's bugs were warned about"),
            box("UBSan + ASan in CI", 8.5, 0.85, GREEN, size=24, sub="-fsanitize=address,undefined on every change"),
            box("test on two compilers", 8.5, 0.85, PURPLE, size=24, sub="g++ and clang disagreed twice today"),
            box("'it works' proves nothing", 8.5, 0.85, RED, size=24, sub="this compiler, these flags, not yet exploited"),
        ).arrange(DOWN, buff=0.25)
        fit(items)
        for i in range(4):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        self.add(t)
        pts = ["UB: the standard places no requirements, not even a crash",
               "the optimizer assumes it never happens, and uses that",
               "infinite loop, deleted checks, exists(42) == true",
               "compilers, versions and flags differ: tests cannot prove absence",
               "warnings, sanitizers, constexpr; check before the operation"]
        cols = [BLUE, YELLOW, RED, PURPLE, GREEN]
        rows = VGroup(*[T("·  " + s, 24, c) for s, c in zip(pts, cols)]).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nxt = chip("next: cpp14  new, delete and allocators", BLUE, 22)
        g = VGroup(rows, nxt).arrange(DOWN, buff=0.5)
        fit(g)
        for i in range(5):
            self.L(i, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
