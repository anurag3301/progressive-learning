"""cpp18 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, g++ 13.3, clang 18, x86-64). Panels that show a subset of the output say
so in their head; very long compiler lines are wrapped (head says "wrapped"), never edited."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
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


def same_slot(ref, *alts):
    """Give each alternate panel ref's font scale and its top-left corner. Panels are
    built at the same size with heads starting with ENV, so equal head heights mean
    equal font sizes."""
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


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  18", 20, BLUE, weight="BOLD")
        big = T("Compile-time computation", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("cpp17: type deduction", DIM, 20), chip("now: the compiler runs our code", GREEN, 20)).arrange(RIGHT, buff=0.3)
        prev.next_to(bar, DOWN, buff=0.4)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("constexpr", "consteval", "constinit", "if constexpr")]).arrange(RIGHT, buff=0.25)
        t1.next_to(prev, DOWN, buff=0.35)
        crc = chip("running example: a CRC-32 table built by the compiler", BLUE, 20)
        crc.next_to(t1, DOWN, buff=0.2)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("UB caught", "limits", "std::vector at compile time")]).arrange(RIGHT, buff=0.25)
        t2.next_to(crc, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  clang 18  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, crc, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev[0])])
        self.L(1, FadeIn(prev[1], shift=LEFT * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.6))
        self.L(3, FadeIn(crc, shift=UP * 0.2))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why compute at compile time?")
        tabs = VGroup(*[chip(s, BLUE, 20) for s in ("CRC tables", "sine tables", "parser state machines", "bit-trick tables")]).arrange(RIGHT, buff=0.25)
        opts = VGroup(box("fill at run time", 4.0, 1.2, RED, size=22, sub="every process pays at startup;\nfill it before the first use"),
                      box("global constructor", 4.0, 1.2, RED, size=22, sub="static initialization order:\nanother global may be first"),
                      box("paste a generated table", 4.0, 1.2, RED, size=22, sub="256 magic numbers\nnobody can review")).arrange(RIGHT, buff=0.3)
        good = box("write the generator in C++, let the compiler run it", 9.0, 0.9, GREEN, size=24)
        fit(VGroup(tabs, opts, good).arrange(DOWN, buff=0.5))
        self.L(0, FadeIn(t))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in tabs], lag_ratio=0.3, run_time=1.5))
        self.L(2, FadeIn(opts[0], shift=UP * 0.2))
        self.L(3, FadeIn(opts[1], shift=UP * 0.2))
        self.L(4, FadeIn(opts[2], shift=UP * 0.2))
        self.L(5, FadeIn(good, shift=UP * 0.2))


# ---------------------------------------------------------------- crc idea
class CrcIdea(Sec):
    SID = "crc_idea"

    def body(self):
        t = title("CRC-32 in one slide")
        msg = cells(list("hello"), w=0.7, h=0.7, size=24)
        div = box("divide by a fixed polynomial", 4.6, 1.0, BLUE, size=22, sub="0x04C11DB7  (reflected: 0xEDB88320)")
        rem = box("32-bit remainder", 3.2, 1.0, GREEN, size=22, sub="3610a686")
        row = VGroup(msg, div, rem).arrange(RIGHT, buff=0.9)
        bits = chip("bit by bit: 8 x (shift, xor) per byte", YELLOW, 22)
        tab = VGroup(cells(["t[0]", "t[1]", "t[2]", "...", "t[255]"], w=1.3, h=0.6, color=PURPLE, size=18),
                     T("one entry per possible byte value", 20, DIM)).arrange(DOWN, buff=0.15)
        per = chip("table-driven: c = t[(c ^ byte) & 0xFF] ^ (c >> 8)", GREEN, 22)
        size = chip("256 entries x 32 bits = 1024 bytes", BLUE, 22)
        fit(VGroup(row, bits, tab, per, size).arrange(DOWN, buff=0.35))
        a1, a2 = arrow(msg, div), arrow(div, rem)
        self.add(t)
        self.L(0, FadeIn(msg, shift=UP * 0.2))
        self.L(1, GrowArrow(a1), FadeIn(div), GrowArrow(a2), FadeIn(rem))
        self.L(2, FadeIn(bits, shift=UP * 0.2))
        self.L(3, FadeIn(tab, shift=UP * 0.2))
        self.L(4, FadeIn(per, shift=UP * 0.2))
        self.L(5, FadeIn(size, shift=UP * 0.2))


# ---------------------------------------------------------------- crc code
GEN = ["constexpr std::array<std::uint32_t, 256> make_table() {",
       "    std::array<std::uint32_t, 256> t{};",
       "    for (std::uint32_t i = 0; i < 256; ++i) {",
       "        std::uint32_t c = i;",
       "        for (int k = 0; k < 8; ++k)",
       "            c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;",
       "        t[i] = c;",
       "    }",
       "    return t;",
       "}",
       " ",
       "constexpr auto table = make_table();          // computed by the compiler"]
USE = ["constexpr std::uint32_t crc32(std::string_view s) {",
       "    std::uint32_t c = 0xFFFFFFFFu;",
       "    for (unsigned char ch : s)",
       "        c = table[(c ^ ch) & 0xFF] ^ (c >> 8);",
       "    return c ^ 0xFFFFFFFFu;",
       "}",
       " ",
       "static_assert(table[1] == 0x77073096);        // the well-known first entries",
       "static_assert(crc32(\"123456789\") == 0xCBF43926);   // the standard check value"]


class CrcCode(Sec):
    SID = "crc_code"

    def body(self):
        t = title("The table, generated by the compiler")
        g = code(GEN, 20, head="demo/crc.cpp (excerpt)")
        u = code(USE, 20, head="demo/crc.cpp (excerpt, continued)")
        fit(g)
        fit(u)
        no = chip("a failing static_assert = no program at all", RED, 22)
        no.next_to(u, DOWN, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2))
        b = hl(VGroup(*g.lines[2:7]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(g.lines[11], GREEN)))
        self.L(3, Indicate(g.lines[11], color=GREEN))
        self.L(4, FadeOut(b), [FadeOut(g), FadeIn(u)])
        b = hl(VGroup(*u.lines[7:9]), GREEN)
        self.L(5, Create(b))
        self.L(6, FadeIn(no, shift=UP * 0.2))


# ---------------------------------------------------------------- crc run
RUN = ["$ g++ -std=c++20 -O2 -Wall crc.cpp -o crc && ./crc 123456789 hello",
       "check   cbf43926",
       "123456789 cbf43926",
       "hello   3610a686",
       "$ python3 -c 'import zlib; print(\"%08x\" % zlib.crc32(b\"hello\"))'",
       "3610a686"]
MAIN = ["int main(int argc, char** argv) {",
        "    constexpr std::uint32_t check = crc32(\"123456789\");   // compile time",
        "    std::printf(\"check   %08x\\n\", check);",
        "    for (int i = 1; i < argc; ++i)                        // run time, same function",
        "        std::printf(\"%-7s %08x\\n\", argv[i], crc32(argv[i]));",
        "}"]


class CrcRun(Sec):
    SID = "crc_run"

    def body(self):
        t = title("Run it")
        m = code(MAIN, 19, head="demo/crc.cpp (excerpt)")
        tm = term(RUN, 20, head=ENV)
        one = chip("one function: used by the compiler and by the program", GREEN, 22)
        fit(VGroup(m, tm, one).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(m), FadeIn(tm))
        b = VGroup(hl(m.lines[1], GREEN), hl(tm.lines[1], GREEN))
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 3), swap(b, VGroup(hl(VGroup(*m.lines[3:5]), YELLOW), hl(tm.lines[2], YELLOW))))
        self.L(3, show(tm, 3, 4), swap(b, hl(tm.lines[3], YELLOW)))
        self.L(4, show(tm, 4, 6), swap(b, VGroup(hl(tm.lines[3], GREEN), hl(tm.lines[5], GREEN))))
        self.L(5, FadeOut(b), FadeIn(one, shift=UP * 0.2))


# ---------------------------------------------------------------- crc in the binary
BIN = ["$ nm -C -S crc | grep ' table'",
       "0000000000002020 0000000000000400 r table",
       "$ objdump -s -j .rodata --start-address=0x2020 --stop-address=0x2040 crc | tail -2",
       " 2020 00000000 96300777 2c610eee ba510999  .....0.w,a...Q..",
       " 2030 19c46d07 8ff46a70 35a563e9 a395649e  ..m...jp5.c...d.",
       "$ nm -C -S crc_rt | grep ' table'          # the run-time version",
       "0000000000004040 0000000000000400 B table",
       "$ objdump -d --no-show-raw-insn crc | grep cbf43926",
       "    1088:   mov    $0xcbf43926,%edx",
       "$ g++ -std=c++20 -O0 crc.cpp -o crc0 && nm -C -S crc0 | grep ' table'",
       "0000000000002020 0000000000000400 r table"]


class CrcBinary(Sec):
    SID = "crc_binary"

    def body(self):
        t = title("Where the table went")
        tm = term(BIN, 18, head=ENV + "  (comment added after crc_rt)")
        notes = [chip("size 0x400 = 1024 bytes  ·  r = read-only data, local symbol", BLUE, 20),
                 chip("bytes 96 30 07 77 = 0x77073096, little-endian", PURPLE, 20),
                 chip("B = .bss: zero-filled, written by make_table() at startup", RED, 20),
                 chip("the check value is an immediate: no CRC code runs for it", GREEN, 20),
                 chip("-O0: still read-only data: the value must be computed by the compiler", GREEN, 20)]
        fit(VGroup(tm, notes[0]).arrange(DOWN, buff=0.3))
        for n in notes[1:]:
            n.move_to(notes[0])
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(tm.lines[1], BLUE)
        self.L(1, show(tm, 1, 2), Create(b), FadeIn(notes[0], shift=UP * 0.2))
        self.L(2, show(tm, 2, 5), swap(b, hl(VGroup(*tm.lines[3:5]), PURPLE)))
        self.L(3, swap(b, hl(tm.lines[3], PURPLE)), [FadeOut(notes[0]), FadeIn(notes[1])])
        self.L(4, show(tm, 5, 7), swap(b, hl(tm.lines[6], RED)), [FadeOut(notes[1]), FadeIn(notes[2])])
        self.L(5, show(tm, 7, 9), swap(b, hl(tm.lines[8], GREEN)), [FadeOut(notes[2]), FadeIn(notes[3])])
        self.L(6, show(tm, 9, 11), swap(b, hl(tm.lines[10], GREEN)), [FadeOut(notes[3]), FadeIn(notes[4])])


# ---------------------------------------------------------------- constexpr variables
class CxVar(Sec):
    SID = "cx_var"

    def body(self):
        t = title("constexpr variables")
        c = code(["constexpr auto table = make_table();   // a constant expression, or no program",
                  "table[0] = 1;                          // error: table is const",
                  "constexpr int n = std::rand();         // error: rand() is not constexpr"],
                 20, head="example (hand-written)")
        rules = VGroup(box("constant initializer required", 6.0, 0.75, BLUE, size=21),
                       box("implicitly const", 6.0, 0.75, BLUE, size=21),
                       box("namespace scope: internal linkage (nm: r)", 6.0, 0.75, BLUE, size=21),
                       box("a literal type", 6.0, 1.1, BLUE, size=21,
                           sub="scalars, references, arrays of them, classes with\na constexpr constructor and a trivial or constexpr destructor",
                           subsize=15)).arrange(DOWN, buff=0.18)
        ok = VGroup(chip("std::array<std::uint32_t, 256>: ok", GREEN, 20), chip("std::string_view: ok", GREEN, 20)).arrange(DOWN, buff=0.2)
        side = VGroup(rules, ok).arrange(RIGHT, buff=0.5)
        fit(VGroup(c, side).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c[0]), FadeIn(c[1]))
        b = hl(c.lines[0], GREEN)
        self.L(1, Create(b), FadeIn(rules[0], shift=RIGHT * 0.2))
        self.L(2, swap(b, hl(c.lines[1], RED)), FadeIn(rules[1], shift=RIGHT * 0.2))
        self.L(3, FadeOut(b), FadeIn(rules[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(rules[3], shift=RIGHT * 0.2))
        self.L(5, LaggedStart(*[FadeIn(x, shift=LEFT * 0.2) for x in ok], lag_ratio=0.5, run_time=1.2))


# ---------------------------------------------------------------- constexpr functions
class CxFn(Sec):
    SID = "cx_fn"

    def body(self):
        t = title("constexpr functions")
        may = chip("constexpr function: MAY be evaluated at compile time", BLUE, 24)
        rt = code(["crc32(argv[i]);        // run-time argument: an ordinary call"], 20, head="from demo/crc.cpp")
        c11 = code(["constexpr int fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }"], 19,
                   head="C++11 style (hand-written)")
        eras = VGroup(box("C++11", 3.9, 1.2, DIM, size=22, sub="little more than\none return statement"),
                      box("C++14", 3.9, 1.2, BLUE, size=22, sub="local variables, loops,\nseveral statements"),
                      box("C++20", 3.9, 1.2, PURPLE, size=22, sub="try, virtual calls, unions,\nnew / delete (freed in time)")).arrange(RIGHT, buff=0.3)
        rule = chip("during constant evaluation: only constexpr calls, no UB", RED, 22)
        fit(VGroup(may, rt, c11, eras, rule).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(may, shift=UP * 0.2))
        self.L(1, FadeIn(rt, shift=UP * 0.2))
        self.L(2, FadeIn(eras[0]), FadeIn(c11))
        self.L(3, FadeIn(eras[1], shift=RIGHT * 0.2))
        self.L(4, FadeIn(eras[2], shift=RIGHT * 0.2))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- when
WHEN = ["constexpr int fib(int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); }",
        " ",
        "int main() {",
        "    int a = fib(25);                 // allowed at run time: a plain call at -O0",
        "    constexpr int b = fib(25);       // required at compile time: a constant",
        "    std::printf(\"%d %d\\n\", a, b);",
        "}"]
W_GCC = ["$ g++ -std=c++20 -O0 when.cpp -o when && ./when",
         "75025 75025",
         "$ objdump -d --no-show-raw-insn -C when | grep -A12 '<main>:' | grep -E 'call|0x12511'",
         "    1155:   movl   $0x12511,-0x8(%rbp)",
         "    115c:   movl   $0x12511,-0x4(%rbp)",
         "    1166:   mov    $0x12511,%edx"]
W_CLANG = ["$ clang++ -std=c++20 -O0 when.cpp -o when && ./when",
           "75025 75025",
           "$ objdump -d --no-show-raw-insn -C when | grep -A12 '<main>:' | grep -E 'call|0x12511|0x19'",
           "    1148:   mov    $0x19,%edi",
           "    114d:   call   1180 <fib(int)>",
           "    1155:   movl   $0x12511,-0x8(%rbp)",
           "    1166:   mov    $0x12511,%edx",
           "    116d:   call   1030 <printf@plt>"]


class When(Sec):
    SID = "when"

    def body(self):
        t = title("Allowed vs required")
        c = code(WHEN, 19, head="demo/when.cpp")
        g = term(W_GCC, 18, head=ENV)
        k = term(W_CLANG, 18, head=ENV)
        fit(VGroup(c, k).arrange(DOWN, buff=0.3))
        same_slot(k, g)
        ctx = VGroup(*[chip(s, GREEN, 19) for s in ("constexpr variable", "template argument", "array bound", "static_assert")]).arrange(RIGHT, buff=0.2)
        both = chip("both conform: a constant is required only where one is needed", YELLOW, 21)
        fit(VGroup(both, ctx).arrange(DOWN, buff=0.25), top=k.get_top()[1])
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[3], YELLOW)
        self.L(1, Create(b), Indicate(c.lines[4], color=GREEN))
        self.L(2, swap(b, hl(c.lines[4], GREEN)))
        self.L(3, FadeIn(g), swap(b, hl(VGroup(*g.lines[3:6]), GREEN)))
        self.L(4, [FadeOut(g), FadeIn(k)], swap(b, hl(VGroup(*k.lines[3:5]), YELLOW)))
        self.L(5, FadeOut(b), FadeOut(k), FadeIn(both, shift=UP * 0.2))
        self.L(6, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in ctx], lag_ratio=0.3, run_time=1.5))


# ---------------------------------------------------------------- consteval
IMM = ["constexpr int sq_cx(int x) { return x * x; }",
       "consteval int sq_ce(int x) { return x * x; }",
       " ",
       "int main(int argc, char**) {",
       "    int a = sq_cx(argc);             // fine: constexpr can run at run time",
       "    int b = sq_ce(7);                // fine: 49 is computed by the compiler",
       "    int c = sq_ce(argc);             // error: argc is not a constant",
       "    return a + b + c;",
       "}"]
IMM_OUT = ["$ g++ -std=c++20 -c immediate.cpp -o /dev/null 2>&1 | grep -E 'error|note' | head -4",
           "immediate.cpp:8:18: error: ‘argc’ is not a constant expression",
           "    8 |     int c = sq_ce(argc);             // error: argc is not a constant"]


class Consteval(Sec):
    SID = "consteval"

    def body(self):
        t = title("consteval: compile time only (C++20)")
        c = code(IMM, 19, head="demo/immediate.cpp")
        tm = term(IMM_OUT, 18, head=ENV)
        imm = chip("immediate function: every call must be a constant, where it appears", PURPLE, 21)
        uses = VGroup(chip("std::format: the format string is checked by a consteval constructor", BLUE, 19),
                      chip("e.g. hash a string literal into an id", GREEN, 19)).arrange(DOWN, buff=0.15)
        fit(VGroup(imm, c, tm).arrange(DOWN, buff=0.3))
        uses.move_to(tm)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1], PURPLE)
        self.L(1, Create(b), FadeIn(imm, shift=UP * 0.2))
        self.L(2, swap(b, hl(VGroup(*c.lines[0:2]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[4:6]), GREEN)))
        self.L(4, FadeIn(tm), swap(b, hl(c.lines[6], RED)))
        self.L(5, FadeOut(b), [FadeOut(tm), FadeIn(uses[0])])
        self.L(6, FadeIn(uses[1], shift=UP * 0.2))


# ---------------------------------------------------------------- UB
UB = ["constexpr int next(int x) { return x + 1; }",
      "constexpr int third(const int* p) { return p[3]; }",
      " ",
      "int main() {",
      "    constexpr int a = next(INT_MAX);         // signed overflow",
      "    constexpr int arr[3] = {1, 2, 3};",
      "    constexpr int b = third(arr);            // reads past the end",
      "    return a + b;",
      "}"]
UB_GCC = ["$ g++ -std=c++20 -c ub.cpp -o /dev/null 2>&1 | grep -E 'error|in .constexpr. expansion'",
          "ub.cpp:8:27:   in ‘constexpr’ expansion of ‘next(2147483647)’",
          "ub.cpp:8:35: error: overflow in constant expression [-fpermissive]",
          "ub.cpp:10:28:   in ‘constexpr’ expansion of ‘third(((const int*)(& arr)))’",
          "ub.cpp:5:47: error: array subscript value ‘3’ is outside the bounds",
          "    of array ‘arr’ of type ‘const int [3]’"]
UB_CLANG = ["$ clang++ -std=c++20 -c ub.cpp -o /dev/null 2>&1 | grep -E 'error|note'",
            "ub.cpp:8:19: error: constexpr variable 'a' must be initialized by a constant expression",
            "ub.cpp:4:38: note: value 2147483648 is outside the range of representable values of type 'int'",
            "ub.cpp:8:23: note: in call to 'next(2147483647)'",
            "ub.cpp:10:19: error: constexpr variable 'b' must be initialized by a constant expression",
            "ub.cpp:5:44: note: read of dereferenced one-past-the-end pointer is not allowed",
            "    in a constant expression",
            "ub.cpp:10:23: note: in call to 'third(&arr[0])'"]


class Ub(Sec):
    SID = "ub"

    def body(self):
        t = title("Undefined behaviour becomes a compile error")
        c = code(UB, 19, head="demo/ub.cpp (includes omitted)")
        g = term(UB_GCC, 17, head=ENV + "  (long lines wrapped, head -6 dropped)")
        k = term(UB_CLANG, 17, head=ENV + "  (long lines wrapped, head -6 dropped)")
        fit(VGroup(c, k).arrange(DOWN, buff=0.25))
        same_slot(k, g)
        rt = chip("at run time: silent UB (see cpp13)", YELLOW, 21)
        std = chip("[expr.const]: an operation with undefined behaviour is not a constant expression", BLUE, 19)
        free = chip("static_assert tests = a free sanitizer, for the inputs you test", GREEN, 21)
        notes = VGroup(std, free).arrange(DOWN, buff=0.25)
        fit(notes, top=k.get_top()[1])
        rt.move_to(k)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = VGroup(hl(c.lines[4], RED), hl(c.lines[6], RED))
        self.L(1, Create(b))
        self.L(2, FadeIn(rt, shift=UP * 0.2))
        self.L(3, [FadeOut(rt), FadeIn(g)])
        self.L(4, [FadeOut(g), FadeIn(k)])
        self.L(5, FadeOut(b), [FadeOut(k), FadeIn(std)])
        self.L(6, FadeIn(free, shift=UP * 0.2))


# ---------------------------------------------------------------- constinit
INIT = ["int slow() { return 42; }                    // not constexpr",
        "constexpr int fast() { return 42; }",
        " ",
        "constinit int counter = fast();              // OK: initialized at compile time",
        "constinit int bad = slow();                  // error: needs a run-time call",
        " ",
        "int main() {",
        "    ++counter;                               // OK: constinit does not mean const",
        "    return counter;",
        "}"]
INIT_OUT = ["$ g++ -std=c++20 -c init.cpp -o /dev/null 2>&1 | grep error   # source lines dropped",
            "init.cpp:6:15: error: ‘constinit’ variable ‘bad’ does not have a constant initializer",
            "init.cpp:6:25: error: call to non-‘constexpr’ function ‘int slow()’",
            "$ clang++ -std=c++20 -c init.cpp -o /dev/null 2>&1 | grep -E 'error|note'   # same",
            "init.cpp:6:15: error: variable does not have a constant initializer",
            "init.cpp:6:1: note: required by 'constinit' specifier here"]


class Constinit(Sec):
    SID = "constinit"

    def body(self):
        t = title("constinit (C++20)")
        a = box("a.cpp", 4.2, 1.2, BLUE, size=24, sub="Logger log;", subsize=20)
        bb = box("b.cpp", 4.2, 1.2, BLUE, size=24, sub="Config cfg = log.read();", subsize=20)
        fiasco = VGroup(a, bb).arrange(RIGHT, buff=2.4).move_to([0, 0.6, 0])
        ar = arrow(bb, a, color=RED)
        q = T("which runs first?\nunspecified", 20, RED).next_to(ar, UP, buff=0.1)
        c = code([l for l in INIT if l.strip()], 19, head="demo/init.cpp (blank lines removed)")
        tm = term(INIT_OUT, 17, head=ENV)
        rule = chip("static or thread storage: must be initialized at compile time", PURPLE, 20)
        fit(VGroup(rule, c, tm).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(fiasco[0]), FadeIn(fiasco[1]))
        self.L(1, GrowArrow(ar), FadeIn(q))
        self.L(2, [FadeOut(fiasco), FadeOut(ar), FadeOut(q)], [FadeIn(rule), FadeIn(c)])
        b = VGroup(hl(c.lines[2], GREEN), hl(c.lines[3], RED))
        self.L(3, Create(b))
        self.L(4, FadeIn(tm, shift=UP * 0.2))
        self.L(5, swap(b, hl(c.lines[5], GREEN)))


# ---------------------------------------------------------------- compare
class Compare(Sec):
    SID = "compare"

    def body(self):
        t = title("Four keywords side by side")
        rows = [("constexpr variable", "computed at compile time", "const", BLUE),
                ("constexpr function", "compile time or run time", "-", BLUE),
                ("consteval function", "compile time only", "-", PURPLE),
                ("constinit variable", "initialized at compile time", "mutable", GREEN),
                ("if constexpr", "chooses which code is compiled", "-", YELLOW)]
        hdr = VGroup(T("keyword", 20, DIM), T("when", 20, DIM), T("const?", 20, DIM))
        g = VGroup()
        for n, w, cst, col in rows:
            g.add(VGroup(box(n, 3.8, 0.75, col, size=21), T(w, 22), T(cst, 22, DIM)))
        tbl = VGroup(hdr, *g).arrange(DOWN, buff=0.25)
        for r in [hdr, *g]:
            r[0].set_x(-4.3)
            r[1].set_x(-2.3 + r[1].width / 2)
            r[2].set_x(4.2 + r[2].width / 2)
        fit(tbl)
        self.add(t)
        self.L(0, FadeIn(hdr))
        for k in range(5):
            self.L(k + 1, FadeIn(g[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- if constexpr
IFC = ["template <typename T>",
       "std::size_t length(const T& x) {",
       "#ifdef PLAIN",
       "    if (std::is_integral_v<T>)               // a normal if: both branches compiled",
       "#else",
       "    if constexpr (std::is_integral_v<T>)     // the false branch is discarded",
       "#endif",
       "        return std::to_string(x).size();",
       "    else",
       "        return x.size();",
       "}",
       "...",
       "    std::printf(\"%zu %zu\\n\", length(12345), length(std::string(\"hello\")));"]
IFC_OUT = ["$ g++ -std=c++20 -DPLAIN -c ifc.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3",
           "ifc.cpp:15:18: error: request for member ‘size’ in ‘x’, which is of non-class type ‘const int’",
           "ifc.cpp:13:30: error: no matching function for call to",
           "    ‘to_string(const std::__cxx11::basic_string<char>&)’",
           "$ g++ -std=c++20 -O2 -Wall ifc.cpp -o ifc && ./ifc",
           "5 5"]


class IfConstexpr(Sec):
    SID = "if_constexpr"

    def body(self):
        t = title("if constexpr (C++17)")
        c = code(IFC, 19, head="demo/ifc.cpp (excerpt)")
        tm = term(IFC_OUT[:4], 17, head=ENV + "  (long line wrapped)")
        ok = term(IFC_OUT[4:], 17, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25))
        same_slot(tm, ok)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[7:10]), YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), swap(b, hl(c.lines[3], RED)))
        self.L(3, show(tm, 1, 4), swap(b, hl(VGroup(*tm.lines[1:4]), RED)))
        self.L(4, Indicate(VGroup(*c.lines[7:10]), color=RED, scale_factor=1.02))
        self.L(5, swap(b, hl(c.lines[5], GREEN)))
        self.L(6, [FadeOut(tm), FadeIn(ok)], swap(b, hl(ok.lines[1], GREEN)))


# ---------------------------------------------------------------- limits
LIM = ["constexpr long sum(long n) {",
       "    long s = 0;",
       "    for (long i = 0; i < n; ++i) s += i;",
       "    return s;",
       "}",
       " ",
       "constexpr long ok = sum(100000);",
       "constexpr long too_much = sum(1000000);"]
LIM_OUT = ["$ g++ -std=c++20 -c limit.cpp -o /dev/null 2>&1 | grep -E 'error' | head -3",
           "limit.cpp:4:5: error: ‘constexpr’ loop iteration count exceeds limit of 262144",
           "    (use ‘-fconstexpr-loop-limit=’ to increase the limit)",
           "$ g++ -std=c++20 -fconstexpr-loop-limit=2000000 -c limit.cpp -o /dev/null 2>&1 | grep -E 'error'",
           "$"]


class Limits(Sec):
    SID = "limits"

    def body(self):
        t = title("Limits")
        slow = chip("the compiler interprets your code: much slower than running it", YELLOW, 21)
        c = code([l for l in LIM if l.strip()], 20, head="demo/limit.cpp (excerpt)")
        tm = term(LIM_OUT, 17, head=ENV + "  (long line wrapped)")
        flags = VGroup(chip("g++: -fconstexpr-depth  -fconstexpr-ops-limit", BLUE, 19),
                       chip("clang: -fconstexpr-depth  -fconstexpr-steps", PURPLE, 19)).arrange(RIGHT, buff=0.3)
        if flags.width > 13:
            flags.scale_to_fit_width(13)
        fit(VGroup(slow, c, tm).arrange(DOWN, buff=0.25))
        flags.move_to(slow)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(slow, shift=UP * 0.2))
        self.L(1, FadeIn(c), FadeIn(tm))
        b = hl(c.lines[6], RED)
        self.L(2, show(tm, 1, 3), Create(b))
        self.L(3, show(tm, 3, 5), swap(b, hl(tm.lines[3], GREEN)))
        self.L(4, FadeOut(b), [FadeOut(slow), FadeIn(flags[0], shift=UP * 0.2)])
        self.L(5, FadeIn(flags[1], shift=UP * 0.2))


# ---------------------------------------------------------------- vector
VEC = ["constexpr int sum_squares(int n) {",
       "    std::vector<int> v;                      // allocates at compile time",
       "    for (int i = 1; i <= n; ++i) v.push_back(i * i);",
       "    int s = 0;",
       "    for (int x : v) s += x;",
       "    return s;                                // v is freed here",
       "}",
       "static_assert(sum_squares(10) == 385);",
       " ",
       "#ifdef KEEP",
       "constexpr std::vector<int> kept{1, 2, 3};    // the allocation would outlive it",
       "#endif",
       " ",
       "int main() { return sum_squares(3); }"]
VEC_OUT = ["$ g++ -std=c++20 -O2 -Wall vec.cpp -o vec && ./vec; echo \"exit code $?\"",
           "exit code 14",
           "$ g++ -std=c++20 -DKEEP -c vec.cpp -o /dev/null 2>&1 | grep -E 'error' | head -2",
           "/usr/include/c++/13/bits/allocator.h:195:52: error: ‘std::vector<int>(std::initializer_list<int>",
           "    {((const int*)(& const int [3]{1, 2, 3})), 3}, std::allocator<int>())’ is not a constant",
           "    expression because it refers to a result of ‘operator new’"]


class Vector(Sec):
    SID = "vector"

    def body(self):
        t = title("std::vector at compile time (C++20)")
        c = code([l for l in VEC if l.strip()], 19, head="demo/vec.cpp (excerpt, blank lines removed)")
        ta = term(VEC_OUT[:2], 17, head=ENV)
        tb = term(VEC_OUT[2:], 17, head=ENV + "  (long line wrapped)")
        fit(VGroup(c, tb).arrange(DOWN, buff=0.25))
        same_slot(tb, ta)
        rule = chip("transient allocation: free it before the evaluation ends", PURPLE, 21)
        arr = chip("need the data? copy it into a std::array first", GREEN, 21)
        rule.move_to(tb)
        arr.move_to(tb)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:6]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[7], GREEN)))
        self.L(3, FadeIn(ta), swap(b, VGroup(hl(c.lines[11], GREEN), hl(ta.lines[1], GREEN))))
        self.L(4, [FadeOut(ta), FadeIn(rule, shift=UP * 0.2)], swap(b, hl(c.lines[5], PURPLE)))
        self.L(5, [FadeOut(rule), FadeIn(tb)],swap(b, VGroup(hl(c.lines[9], RED), hl(VGroup(*tb.lines[1:4]), RED))))
        self.L(6, FadeOut(b), [FadeOut(tb), FadeIn(arr, shift=UP * 0.2)])


# ---------------------------------------------------------------- is_constant_evaluated
POP = ["constexpr int popcount(unsigned x) {",
       "    if (std::is_constant_evaluated()) {      // during constant evaluation",
       "        int n = 0;",
       "        for (; x; x &= x - 1) ++n;           // plain loop: always allowed",
       "        return n;",
       "    } else {",
       "        return __builtin_popcount(x);        // run time: may become one instruction",
       "    }",
       "}"]
WRONG = ["constexpr int wrong(unsigned x) {",
         "    if constexpr (std::is_constant_evaluated())  // a mistake: always true here",
         "        return 1;",
         "    else",
         "        return 0;",
         "}"]
EV_OUT = ["$ g++ -std=c++20 -O2 -Wall eval.cpp -o eval 2>&1 | grep -E 'warning'",
          "eval.cpp:16:45: warning: ‘std::is_constant_evaluated’ always evaluates to true",
          "    in ‘if constexpr’ [-Wtautological-compare]",
          "$ ./eval",
          "8 8 1",
          "$ g++ -std=c++20 -O2 -march=x86-64-v2 eval.cpp -S -o - | grep popcnt",
          "        popcntl %ecx, %ecx"]


class Eval(Sec):
    SID = "eval"

    def body(self):
        t = title("std::is_constant_evaluated (C++20)")
        rto = chip("builtins, inline assembly: run time only", YELLOW, 21)
        c = code(POP, 18, head="demo/eval.cpp (excerpt)")
        w = code(WRONG, 18, head="demo/eval.cpp (excerpt)")
        tm = term(EV_OUT[3:], 17, head=ENV)
        wt = term(EV_OUT[:3], 17, head=ENV + "  (long line wrapped)")
        c23 = chip("C++23: if consteval { ... } cannot make this mistake", GREEN, 21)
        fit(VGroup(c, tm, c23).arrange(DOWN, buff=0.25))
        same_slot(c, w)
        same_slot(tm, wt)
        rto.move_to(tm)
        self.add(t)
        self.L(0, FadeIn(rto, shift=UP * 0.2))
        self.L(1, FadeIn(c), Create(b := hl(c.lines[1], PURPLE)))
        self.L(2, swap(b, VGroup(hl(VGroup(*c.lines[2:5]), GREEN), hl(c.lines[6], YELLOW))))
        self.L(3, [FadeOut(rto), FadeIn(tm)], swap(b, VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[3], YELLOW))))
        self.L(4, FadeOut(b), [FadeOut(c), FadeIn(w)])
        b = VGroup(hl(w.lines[1], RED), hl(VGroup(*wt.lines[1:3]), RED))
        self.L(5, [FadeOut(tm), FadeIn(wt)], Create(b), FadeIn(c23, shift=UP * 0.2))


# ---------------------------------------------------------------- advice
class Advice(Sec):
    SID = "advice"

    def body(self):
        t = title("Practical rules")
        rows = [("mark small pure functions constexpr", "math, literal parsing, table generators", BLUE),
                ("need compile time? force it", "a constexpr variable, not the optimizer", GREEN),
                ("static_assert next to constexpr code", "runs every build, catches UB too", YELLOW),
                ("constinit for mutable globals", "no dependence on startup order", PURPLE),
                ("consteval only when run time is a bug", "and keep compile-time work small", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 5.6, 0.75, col, size=21), T(d, 20, DIM))
            r[1].next_to(r[0], RIGHT, buff=0.3)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        fit(g)
        self.L(0, FadeIn(t))
        for k in range(5):
            self.L(k + 1, FadeIn(g[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("constexpr variable", "computed by the compiler; our CRC table: 1 KiB of .rodata", BLUE),
                ("constexpr function", "compile time or run time; a constant context forces it", GREEN),
                ("consteval / constinit", "compile time only / constant init, still mutable", PURPLE),
                ("if constexpr", "discards the branch that does not apply (templates)", YELLOW),
                ("constant evaluation", "UB is an error; C++20: transient new, std::vector", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.6, 0.7, col, size=20), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  cpp19: concepts and requires clauses", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(g[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
