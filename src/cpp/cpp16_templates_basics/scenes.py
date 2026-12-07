"""cpp16 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS,
Ubuntu 24.04, g++ 13.3, clang 18, binutils, x86-64). Shortened or trimmed output
says so in the panel head (long std::string names are abbreviated there)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, binutils)"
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


MAX_SRC = ["template <typename T>",
           "T max_of(T a, T b) {",
           "    return a < b ? b : a;",
           "}"]


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  16", 20, BLUE, weight="BOLD")
        big = T("Templates", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("cpp15: std::vector internals", DIM, 20), chip("+ the mechanism behind it", GREEN, 20))
        prev.arrange(RIGHT, buff=0.3).next_to(bar, DOWN, buff=0.4)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("function + class templates", "instantiation in nm", "weak symbols")])
        t1.arrange(RIGHT, buff=0.25).next_to(prev, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("specialization", "why headers", "two-phase lookup")])
        t2.arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  clang 18  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, Indicate(big, color=BLUE))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.4))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.4))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("One body, many types")
        fs = [code([f"{ty} max_of({ty} a, {ty} b) {{ return a < b ? b : a; }}"], 19, head=None)
              for ty in ("int", "double", "std::string")]
        bad = VGroup(chip("copy per type", RED, 20), chip("#define MAX(a, b)", RED, 20), chip("void* + casts", RED, 20)).arrange(RIGHT, buff=0.3)
        tpl = code(MAX_SRC, 20, head="example (hand-written): the template")
        g = VGroup(VGroup(*fs).arrange(DOWN, buff=0.12, aligned_edge=LEFT), bad, tpl).arrange(DOWN, buff=0.35)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(fs[0], shift=UP * 0.2))
        self.L(1, FadeIn(fs[1], shift=UP * 0.2), FadeIn(fs[2], shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in bad], lag_ratio=0.3, run_time=1.2))
        b = VGroup(*[hl(f[-1].code_lines[0], YELLOW, buff=0.03) for f in fs])
        self.L(3, Create(b))
        self.L(4, FadeOut(b), FadeIn(tpl, shift=UP * 0.2))


# ---------------------------------------------------------------- function template
class FuncTemplate(Sec):
    SID = "func_template"

    def body(self):
        t = title("A function template")
        c = code(MAX_SRC, 24, head="demo/inst.cpp (excerpt)")
        recipe = chip("a recipe: no machine code yet", YELLOW, 22)
        outs = VGroup(*[box(s, 3.9, 0.75, GREEN, size=19) for s in (
            "int max_of<int>(int, int)", "double max_of<double>(...)", "string max_of<string>(...)")]).arrange(RIGHT, buff=0.25)
        g = VGroup(c, recipe, outs).arrange(DOWN, buff=0.45)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[1], YELLOW)))
        self.L(3, FadeOut(b), FadeIn(recipe, shift=UP * 0.2))
        self.L(4, TransformFromCopy(c, outs[0]))
        self.L(5, TransformFromCopy(c, outs[1]), TransformFromCopy(c, outs[2]))


# ---------------------------------------------------------------- deduction
DD_SRC = ["int i = max_of(3, 7);                // T = int, deduced",
          "max_of(1, 2.5);                      // int or double?",
          "max_of<double>(1, 2.5);              // T named: 1 converts to 1.0"]
DD_OUT = ["$ g++ -std=c++20 deduce.cpp      # error lines only",
          "deduce.cpp:6:18: error: no matching function for call to ‘max_of(int, double)’",
          "deduce.cpp:3:3: note: candidate: ‘template<class T> T max_of(T, T)’",
          "deduce.cpp:3:3: note:   template argument deduction/substitution failed:",
          "deduce.cpp:6:18: note:   deduced conflicting types for parameter ‘T’ (‘int’ and ‘double’)"]


class Deduce(Sec):
    SID = "deduce"

    def body(self):
        t = title("Template argument deduction")
        c = code(DD_SRC, 20, head="example (hand-written; line 2 is demo/deduce.cpp)")
        tm = term(DD_OUT, 18, head=ENV)
        nx = chip("references, const, forwarding: cpp17", PURPLE, 20)
        fit(VGroup(c, tm, nx).arrange(DOWN, buff=0.3))
        reveal(c, 1)
        self.add(t)
        self.L(0, FadeIn(c))
        b = hl(c.lines[0], GREEN)
        self.L(1, Create(b))
        self.L(2, show(c, 1, 2), swap(b, hl(c.lines[1], RED)))
        self.L(3, FadeIn(tm), swap(b, hl(tm.lines[4], RED)))
        self.L(4, show(c, 2, 3), swap(b, hl(c.lines[2], GREEN)))
        self.L(5, FadeOut(b), FadeIn(nx, shift=UP * 0.2))


# ---------------------------------------------------------------- class template
CT_SRC = ["template <typename T>",
          "struct Box {",
          "    T value;",
          "    T get() const { return value; }",
          "    void set(T v) { value = v; }",
          "    void twice() { value = value + value; }   // never called",
          "};",
          " ",
          "template <std::size_t N>",
          "struct Buf {",
          "    char data[N];",
          "};"]


class ClassTemplate(Sec):
    SID = "class_template"

    def body(self):
        t = title("Class templates")
        c = code(CT_SRC, 19, head="demo/inst.cpp (excerpt)")
        two = VGroup(box("Box<int>", 2.6, 0.7, BLUE, size=20), box("Box<std::string>", 3.2, 0.7, PURPLE, size=20)).arrange(DOWN, buff=0.25)
        un = T("two unrelated\nclasses", 20, DIM).next_to(two, DOWN, buff=0.2)
        tm = term(["$ ./inst      # last line", "sizeof(Buf<16>) = 16, sizeof(Buf<100>) = 100"], 18, head=ENV)
        ctad = chip("C++17: Box b{42}; deduces Box<int>", DIM, 18)
        right = VGroup(VGroup(two, un), ctad).arrange(DOWN, buff=0.5)
        top = VGroup(c, right).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        fit(VGroup(top, tm).arrange(DOWN, buff=0.3))
        self.add(t)
        b = hl(VGroup(*c.lines[0:7]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(two), FadeIn(un))
        self.L(2, swap(b, hl(VGroup(*c.lines[8:12]), YELLOW)))
        self.L(3, FadeIn(tm, shift=UP * 0.2), swap(b, hl(tm.lines[1], YELLOW)))
        self.L(4, FadeOut(b), FadeIn(ctad, shift=UP * 0.2))


# ---------------------------------------------------------------- nm -C
NM_OUT = ["$ g++ -std=c++20 -O0 -c inst.cpp -o inst.o",
          "$ nm -C inst.o | grep ' W ' | grep -E 'max_of|Box' | sort -k3   # string shortened",
          "0000000000000000 W Box<int>::get() const",
          "0000000000000000 W Box<int>::set(int)",
          "0000000000000000 W Box<std::string>::~Box()",
          "0000000000000000 W Box<std::string>::~Box()",
          "0000000000000000 W Box<std::string>::get() const",
          "0000000000000000 W double max_of<double>(double, double)",
          "0000000000000000 W int max_of<int>(int, int)",
          "0000000000000000 W std::string max_of<std::string>(std::string, std::string)"]


class InstNm(Sec):
    SID = "inst_nm"

    def body(self):
        t = title("Instantiations, seen with nm -C")
        tm = term(NM_OUT, 19, head=ENV + "  (std::__cxx11::basic_string<...> written as std::string)")
        n1 = chip("no Box<int>::twice: never called", RED, 20)
        n2 = chip("no Buf symbols: no member functions", DIM, 20)
        notes = VGroup(n1, n2).arrange(RIGHT, buff=0.3)
        fit(VGroup(tm, notes).arrange(DOWN, buff=0.3))
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[7:10]), GREEN)
        self.L(1, show(tm, 7, 10), Create(b))
        self.L(2, show(tm, 2, 7), swap(b, hl(VGroup(*tm.lines[2:7]), BLUE)))
        self.L(3, swap(b, hl(VGroup(*tm.lines[2:4]), RED)), FadeIn(n1, shift=UP * 0.2))
        self.L(4, FadeOut(b), FadeIn(n2, shift=UP * 0.2))
        w = chip("W = weak symbol (every line above)", YELLOW, 20).move_to(notes)
        self.L(5, [FadeOut(n1), FadeOut(n2), FadeIn(w)], Indicate(VGroup(*tm.lines[2:10]), color=YELLOW, scale_factor=1.02))


# ---------------------------------------------------------------- mangled
MG_OUT = ["$ nm inst.o | grep max_of",
          "0000000000000000 W _Z6max_ofIdET_S0_S0_",
          "0000000000000000 W _Z6max_ofIiET_S0_S0_",
          "0000000000000000 W _Z6max_ofINSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEET_S6_S6_"]


class Mangled(Sec):
    SID = "mangled"

    def body(self):
        t = title("The mangled names")
        tm = term(MG_OUT, 18, head=ENV)
        parts = [("_Z", "C++ name", DIM), ("6max_of", "length + name", BLUE), ("I i E", "template args: int", YELLOW),
                 ("T_", "return: 1st template param", GREEN), ("S0_ S0_", "params: back-references", PURPLE)]
        bx = VGroup(*[VGroup(box(p, 2.3, 0.7, c, size=22), T(d, 16, c)).arrange(DOWN, buff=0.12) for p, d, c in parts])
        bx.arrange(RIGHT, buff=0.2)
        abi = chip("Itanium C++ ABI (GCC and clang on Linux); c++filt decodes", DIM, 20)
        fit(VGroup(tm, bx, abi).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(VGroup(*tm.lines[1:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(tm.lines[2], YELLOW)), FadeIn(bx[0]), FadeIn(bx[1]))
        self.L(3, FadeIn(bx[2]), swap(b, VGroup(hl(tm.lines[1], YELLOW), hl(tm.lines[2], YELLOW))))
        self.L(4, FadeIn(bx[3]), FadeIn(bx[4]))
        self.L(5, FadeOut(b), FadeIn(abi, shift=UP * 0.2))


# ---------------------------------------------------------------- lazy
LZ_SRC = ["template <typename T>",
          "struct Box {",
          "    T value;",
          "    T get() const { return value; }",
          "    void twice() { value = value + value; }",
          "};",
          "struct NoPlus { int n; };",
          " ",
          "Box<NoPlus> b{{5}};",
          "#ifdef CALL_TWICE",
          "    b.twice();",
          "#endif"]
LZ_OUT = ["$ g++ -std=c++20 lazy.cpp -o lazy && ./lazy && echo \"lazy: compiled and ran\"",
          "lazy: compiled and ran",
          "$ g++ -std=c++20 -DCALL_TWICE lazy.cpp -o lazy      # error lines only",
          "lazy.cpp: In instantiation of ‘void Box<T>::twice() [with T = NoPlus]’:",
          "lazy.cpp:16:12:   required from here",
          "lazy.cpp:8:34: error: no match for ‘operator+’ (operand types are ‘NoPlus’ and ‘NoPlus’)"]


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("Members are instantiated only when used")
        c = code(LZ_SRC, 18, head="demo/lazy.cpp (excerpt)")
        tm = term(LZ_OUT, 17, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        std = chip("[temp.inst]", DIM, 18).next_to(c, RIGHT, buff=0.3).align_to(c, UP)
        if std.get_right()[0] > 6.9:
            std.shift(LEFT * (std.get_right()[0] - 6.9))
        self.L(1, FadeIn(std))
        b = VGroup(hl(c.lines[4], RED), hl(c.lines[6], RED))
        self.L(2, Create(b))
        self.L(3, FadeIn(tm), show(tm, 0, 2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(4, show(tm, 2, 6), swap(b, hl(VGroup(*tm.lines[3:6]), RED)))
        self.L(5, swap(b, hl(tm.lines[4], YELLOW)))


# ---------------------------------------------------------------- weak
WK_OUT = ["$ nm -C tu_a.o | grep max_of",
          "0000000000000000 W int max_of<int>(int, int)",
          "$ nm -C tu_b.o | grep max_of",
          "0000000000000000 W int max_of<int>(int, int)",
          "$ g++ tu_a.o tu_b.o -o tu && nm -C tu | grep max_of && ./tu",
          "0000000000001169 W int max_of<int>(int, int)",
          "10 20",
          "$ readelf -SW tu_a.o | grep -E 'group|max_of'      # shortened",
          "  [ 1] .group            GROUP     ...",
          "  [ 6] .text._Z6max_ofIiET_S0_S0_ PROGBITS  ...  AXG ..."]


class Weak(Sec):
    SID = "weak"

    def body(self):
        t = title("Same instantiation, two files")
        files = VGroup(box("tu_a.cpp", 2.6, 0.65, BLUE, size=20), box("maxof.h", 2.6, 0.65, YELLOW, size=20),
                       box("tu_b.cpp", 2.6, 0.65, BLUE, size=20)).arrange(RIGHT, buff=0.7)
        tm = term(WK_OUT, 18, head=ENV)
        fit(VGroup(files, tm).arrange(DOWN, buff=0.3))
        a1, a2 = arrow(files[1], files[0], color=YELLOW), arrow(files[1], files[2], color=YELLOW)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(files))
        self.L(1, GrowArrow(a1), GrowArrow(a2))
        b = VGroup(hl(tm.lines[1]), hl(tm.lines[3]))
        self.L(2, FadeIn(tm), show(tm, 0, 4), Create(b))
        self.L(3, Indicate(VGroup(tm.lines[1], tm.lines[3]), color=YELLOW, scale_factor=1.03))
        self.L(4, show(tm, 4, 7), swap(b, hl(tm.lines[5], GREEN)))
        self.L(5, show(tm, 7, 10), swap(b, hl(VGroup(*tm.lines[8:10]), PURPLE)))


# ---------------------------------------------------------------- bloat
BL_OUT = ["$ g++ -std=c++20 -O2 -c inst.cpp -o inst.o && nm -C inst.o | grep -E 'max_of|Box' | cut -c1-90",
          "0000000000000000 W std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator"]


class Bloat(Sec):
    SID = "bloat"

    def body(self):
        t = title("Every instantiation is code")
        tm = term(BL_OUT, 18, head=ENV)
        gone = VGroup(chip("max_of<int>: inlined", GREEN, 20), chip("max_of<double>: inlined", GREEN, 20),
                      chip("max_of<std::string>: still a function", YELLOW, 20)).arrange(RIGHT, buff=0.25)
        costs = VGroup(*[chip(s, RED, 20) for s in ("more code", "longer compiles", "bigger binaries")]).arrange(RIGHT, buff=0.3)
        again = chip("each file compiles its instantiations again; the linker drops copies", DIM, 20)
        ext = chip("tool for that: extern template", BLUE, 20)
        fit(VGroup(tm, gone, costs, again, ext).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        self.L(1, FadeIn(gone[0]), FadeIn(gone[1]))
        self.L(2, FadeIn(gone[2]), Create(hl(tm.lines[1], YELLOW)))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in costs], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(again, shift=UP * 0.2))
        self.L(5, FadeIn(ext, shift=UP * 0.2))


# ---------------------------------------------------------------- header rule
SPH = ["// split.h", "template <typename T>", "T twice(T x);"]
SPC = ["// split.cpp", '#include "split.h"', "template <typename T>", "T twice(T x) { return x + x; }"]
SPU = ["// use_split.cpp", '#include "split.h"', 'std::printf("%d\\n", twice(21));']
SP_OUT = ["$ g++ -std=c++20 split.cpp use_split.cpp -o split      # error lines only",
          "use_split.cpp:(.text+0xe): undefined reference to `int twice<int>(int)'",
          "collect2: error: ld returned 1 exit status",
          "$ g++ -std=c++20 -c split.cpp && echo \"split.o symbols: [$(nm -C split.o)]\"",
          "split.o symbols: []"]


class HeaderRule(Sec):
    SID = "header_rule"

    def body(self):
        t = title("Why templates live in headers")
        cs = VGroup(code(SPH, 18), code(SPC, 18), code(SPU, 18)).arrange(RIGHT, buff=0.25, aligned_edge=UP)
        tm = term(SP_OUT, 18, head=ENV)
        fit(VGroup(cs, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(cs[0]), FadeIn(cs[1]))
        self.L(2, FadeIn(cs[2]))
        b = hl(tm.lines[1], RED)
        self.L(3, FadeIn(tm), show(tm, 0, 3), Create(b))
        self.L(4, show(tm, 3, 5), swap(b, VGroup(hl(tm.lines[4], RED), hl(cs[1], YELLOW))))
        self.L(5, swap(b, hl(cs[2], YELLOW)))


# ---------------------------------------------------------------- explicit instantiation
EX_SRC = ["// end of split.cpp: explicit instantiation definition",
          "template int twice<int>(int);",
          " ",
          "// tu_b.cpp: explicit instantiation declaration",
          "extern template int max_of<int>(int, int);"]
EX_OUT = ["$ g++ -std=c++20 -DEXPLICIT split.cpp use_split.cpp -o split && ./split",
          "42",
          "$ g++ -std=c++20 -DEXPLICIT -c split.cpp && nm -C split.o",
          "0000000000000000 W int twice<int>(int)",
          "$ g++ -std=c++20 -O0 -DEXTERN -c tu_b.cpp && nm -C tu_b.o | grep max_of",
          "                 U int max_of<int>(int, int)"]


class ExplicitInst(Sec):
    SID = "explicit_inst"

    def body(self):
        t = title("Explicit instantiation and extern template")
        opt = chip("usual fix: the whole template in the header", GREEN, 20)
        c = code(EX_SRC, 20, head="demo/split.cpp and demo/tu_b.cpp (excerpts, under #ifdef)")
        tm = term(EX_OUT, 18, head=ENV)
        fit(VGroup(opt, c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(opt, shift=UP * 0.2))
        b = hl(c.lines[1], YELLOW)
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(2, Indicate(c.lines[1], color=YELLOW))
        self.L(3, FadeIn(tm), show(tm, 0, 4), swap(b, VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[3], GREEN))))
        self.L(4, swap(b, hl(c.lines[4], BLUE)))
        self.L(5, show(tm, 4, 6), swap(b, hl(tm.lines[5], BLUE)))


# ---------------------------------------------------------------- specialization
SC_SRC = ["template <typename T>",
          "struct Describe {                    // primary template",
          '    static const char* what() { return "some type"; }',
          "};",
          "template <>",
          "struct Describe<bool> {              // full specialization",
          '    static const char* what() { return "bool, specialized"; }',
          "};",
          "template <typename T>",
          "struct Describe<T*> {                // partial: any pointer",
          '    static const char* what() { return "a pointer"; }',
          "};"]
SC_OUT = ["$ ./spec      # first 4 lines",
          "Describe<int>:    some type",
          "Describe<bool>:   bool, specialized",
          "Describe<char*>:  a pointer",
          "Describe<int**>:  a pointer"]


class Specialize(Sec):
    SID = "specialize"

    def body(self):
        t = title("Specialization")
        c = code(SC_SRC, 18, head="demo/spec.cpp (excerpt)")
        tm = term(SC_OUT, 18, head=ENV)
        vb = chip("std::vector<bool> (cpp15) is a full specialization", PURPLE, 20)
        right = VGroup(tm, vb).arrange(DOWN, buff=0.4)
        fit(VGroup(c, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[0:4]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:8]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[8:12]), GREEN)))
        self.L(4, show(tm, 1, 5), swap(b, hl(VGroup(*tm.lines[1:5]), GREEN)))
        self.L(5, FadeOut(b), FadeIn(vb, shift=UP * 0.2))


# ---------------------------------------------------------------- function specialization
FS_SRC = ["template <typename T>",
          'const char* kind(T) { return "generic"; }',
          "template <>",
          'const char* kind<double>(double) { return "double, specialized"; }',
          'const char* kind(int) { return "plain overload for int"; }'
          ]
FS_OUT = ["$ ./spec      # last 3 lines",
          "kind('x'):  generic",
          "kind(2.0):  double, specialized",
          "kind(7):    plain overload for int"]


class FuncSpec(Sec):
    SID = "func_spec"

    def body(self):
        t = title("Function templates: prefer overloads")
        no = chip("no partial specialization for function templates", RED, 20)
        c = code(FS_SRC, 19, head="demo/spec.cpp (excerpt)")
        tm = term(FS_OUT, 19, head=ENV)
        rule = chip("a specialization is used only after its primary template wins", YELLOW, 20)
        fit(VGroup(no, c, tm, rule).arrange(DOWN, buff=0.28))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(no, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[2:4]), YELLOW)
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(2, swap(b, hl(c.lines[4], GREEN)))
        self.L(3, FadeIn(tm), show(tm, 1, 4), swap(b, hl(VGroup(*tm.lines[1:4]), BLUE)))
        self.L(4, swap(b, VGroup(hl(tm.lines[3], GREEN), hl(c.lines[4], GREEN))))
        self.L(5, FadeOut(b), FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- two-phase
class TwoPhase(Sec):
    SID = "two_phase"

    def body(self):
        t = title("Two-phase lookup")
        p1 = box("phase 1: at the definition", 5.6, 1.5, BLUE, size=24,
                 sub="syntax; names that do NOT depend on T", subsize=19)
        p2 = box("phase 2: at instantiation", 5.6, 1.5, GREEN, size=24,
                 sub="T is known; names that depend on T", subsize=19)
        row = VGroup(p1, p2).arrange(RIGHT, buff=0.9)
        src = chip("[temp.res]", DIM, 18)
        n = chip("demo/twophase.cpp: 3 cases, no template ever instantiated", YELLOW, 20)
        fit(VGroup(src, row, n).arrange(DOWN, buff=0.45))
        a = arrow(p1, p2)
        self.add(t)
        self.L(0, FadeIn(src))
        self.L(1, Indicate(t, color=BLUE))
        self.L(2, FadeIn(p1, shift=UP * 0.2))
        self.L(3, GrowArrow(a), FadeIn(p2, shift=UP * 0.2))
        self.L(4, Indicate(p1, color=BLUE), Indicate(p2, color=GREEN))
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- case 1
C1_SRC = ["template <typename T>",
          "void f(T x) {",
          "    helper();    // non-dependent: looked up now, at the definition",
          "    use(x);      // dependent: looked up later, at instantiation",
          "}"]
C1_OUT = ["$ g++ -std=c++20 -DCASE=1 -c twophase.cpp -o /dev/null      # long lines wrapped",
          "twophase.cpp:8:5: error: there are no arguments to ‘helper’ that depend on",
          "    a template parameter, so a declaration of ‘helper’ must be available [-fpermissive]"]


class CaseHelper(Sec):
    SID = "case_helper"

    def body(self):
        t = title("Case 1: a non-dependent name")
        c = code(C1_SRC, 20, head="demo/twophase.cpp, CASE 1 (excerpt)")
        tm = term(C1_OUT, 18, head=ENV)
        n = chip("older MSVC (before /permissive-) accepted this; do not rely on it", DIM, 20)
        fit(VGroup(c, tm, n).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2], RED)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 3), swap(b, hl(VGroup(*tm.lines[1:3]), RED)))
        self.L(3, Indicate(c.lines[0], color=YELLOW))
        self.L(4, swap(b, hl(c.lines[3], GREEN)))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- case 2
C2_SRC = ["template <typename T>",
          "struct Base { void g() {} };",
          " ",
          "template <typename T>",
          "struct Derived : Base<T> {",
          "    void h() { g(); }          // g lives in a dependent base",
          "};"]
C2_OUT = ["$ g++ -std=c++20 -DCASE=2 -c twophase.cpp -o /dev/null      # long line wrapped",
          "twophase.cpp:19:16: error: there are no arguments to ‘g’ that depend on",
          "    a template parameter, so a declaration of ‘g’ must be available [-fpermissive]"]
C2_FIX = ["void h() { this->g(); }         // CASE 4: dependent through this",
          "void h() { Base<T>::g(); }      // also works",
          "using Base<T>::g;               // or bring it into scope"]


class CaseBase(Sec):
    SID = "case_base"

    def body(self):
        t = title("Case 2: members of a dependent base")
        c = code(C2_SRC, 20, head="demo/twophase.cpp, CASE 2 (excerpt)")
        tm = term(C2_OUT, 18, head=ENV)
        fx = code(C2_FIX, 19, head="fixes (line 1 is demo/twophase.cpp CASE 4; 2-3 hand-written)")
        fit(VGroup(c, tm, fx).arrange(DOWN, buff=0.25))
        reveal(fx, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[4:6]), YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), swap(b, hl(VGroup(*tm.lines[1:3]), RED)))
        self.L(3, swap(b, hl(c.lines[4], RED)))
        self.L(4, FadeIn(fx), show(fx, 0, 1), swap(b, hl(fx.lines[0], GREEN)))
        self.L(5, show(fx, 1, 3), swap(b, hl(VGroup(*fx.lines[1:3]), GREEN)))


# ---------------------------------------------------------------- case 3
C3_SRC = ["template <typename C>",
          "void first(const C& c) {",
          "    C::const_iterator it = c.begin();     // a type, or a value?",
          "}"]
C3_OUT = ["$ g++ -std=c++20 -DCASE=3 -c twophase.cpp -o /dev/null      # first line",
          "twophase.cpp:28:5: error: need ‘typename’ before ‘C::const_iterator’ because ‘C’ is a dependent scope",
          "$ clang++ -std=c++20 -DCASE=3 -c twophase.cpp -o /dev/null   # first line",
          "twophase.cpp:28:5: error: missing 'typename' prior to dependent type name 'C::const_iterator'",
          "$ g++ -std=c++20 -DCASE=4 twophase.cpp -o twophase && ./twophase && echo ...",
          "case 4 (fixed): compiles and runs"]
C3_FIX = ["    typename C::const_iterator it = c.begin();   // CASE 4"]


class CaseTypename(Sec):
    SID = "case_typename"

    def body(self):
        t = title("Case 3: dependent types need typename")
        c = code(C3_SRC, 20, head="demo/twophase.cpp, CASE 3 (excerpt)")
        tm = term(C3_OUT, 17, head="bash  (small VPS: g++ 13.3, clang 18)")
        fx = code(C3_FIX, 20, head="the fix")
        fit(VGroup(c, tm, fx).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        b = hl(c.lines[2], YELLOW)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Indicate(c.lines[2], color=YELLOW))
        self.L(2, FadeIn(tm), show(tm, 0, 2), swap(b, hl(tm.lines[1], RED)))
        self.L(3, show(tm, 2, 4), swap(b, hl(tm.lines[3], RED)))
        self.L(4, FadeIn(fx, shift=UP * 0.2), swap(b, hl(fx.lines[0], GREEN)))
        self.L(5, show(tm, 4, 6), swap(b, hl(tm.lines[5], GREEN)))


# ---------------------------------------------------------------- checklist
class Checklist(Sec):
    SID = "checklist"

    def body(self):
        t = title("Practical rules")
        items = [("define templates in headers, or explicitly instantiate in the .cpp", BLUE),
                 ("mixed argument types: name T, or convert an argument", YELLOW),
                 ("functions: overload; classes: full or partial specialization", GREEN),
                 ("this->member for dependent bases, typename for dependent types", PURPLE),
                 ("long error? find the \"required from here\" line", RED)]
        g = VGroup(*[VGroup(T("•", 28, col), T(s, 23, FG)).arrange(RIGHT, buff=0.25) for s, col in items])
        fit(g.arrange(DOWN, buff=0.32, aligned_edge=LEFT))
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("template", "a recipe; instantiation makes real code", BLUE),
                ("instantiation", "own mangled name; members only when used", YELLOW),
                ("duplicates", "weak COMDAT symbols; the linker keeps one", GREEN),
                ("headers", "body needed where it is instantiated", PURPLE),
                ("two phases", "non-dependent at definition, dependent later", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.8, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  cpp17: type deduction (templates, auto, decltype)", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
