"""cpp17 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, g++ 13.3, clang 18, x86-64). Panels that show a subset of the output say
so in their head; no output line is edited except where a head says "cut with ...". """
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart,
    Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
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


def swap(b, new):
    return Transform(b, new)


# ./deduce output, verbatim (demo/out.txt)
DED = {
    "int x": ["  f(T)         T = int                    param = int",
              "  f(T&)        T = int                    param = int&",
              "  f(const T&)  T = int                    param = const int&",
              "  f(T&&)       T = int&                   param = int&"],
    "const int cx": ["  f(T)         T = int                    param = int",
                     "  f(T&)        T = const int              param = const int&",
                     "  f(const T&)  T = int                    param = const int&",
                     "  f(T&&)       T = const int&             param = const int&"],
    "const int& rx": ["  f(T)         T = int                    param = int",
                      "  f(T&)        T = const int              param = const int&",
                      "  f(const T&)  T = int                    param = const int&",
                      "  f(T&&)       T = const int&             param = const int&"],
    "27 (a prvalue; f(T&) cannot take it)": [
        "  f(T)         T = int                    param = int",
        "  f(const T&)  T = int                    param = const int&",
        "  f(T&&)       T = int                    param = int&&"],
    "const char name[13]": ["  f(T)         T = const char*            param = const char*",
                            "  f(T&)        T = const char [13]        param = const char (&)[13]",
                            "  f(const T&)  T = char [13]              param = const char (&)[13]",
                            "  f(T&&)       T = const char (&)[13]     param = const char (&)[13]"],
    "void func(int, double)": ["  f(T)         T = void (*)(int, double)  param = void (*)(int, double)",
                               "  f(T&)        T = void(int, double)      param = void (&)(int, double)",
                               "  f(const T&)  T = void(int, double)      param = void (&)(int, double)",
                               "  f(T&&)       T = void (&)(int, double)  param = void (&)(int, double)"],
}


def ded(form, labels):
    """The ./deduce lines for one parameter form (label line + matching row)."""
    out = ["$ ./deduce      # only the " + form + " rows"]
    for lab in labels:
        rows = [r for r in DED[lab] if r.split()[0] == form]
        if rows:
            out += [lab, rows[0]]
    return out


SIGS = ["template <typename T> void by_value(T param);",
        "template <typename T> void by_ref(T& param);",
        "template <typename T> void by_cref(const T& param);",
        "template <typename T> void by_fwd(T&& param);"]


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  17", 20, BLUE, weight="BOLD")
        big = T("Type deduction", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("cpp16: templates", DIM, 20), chip("max_of(1, 2)  ->  T = int", GREEN, 20)).arrange(RIGHT, buff=0.3)
        prev.next_to(bar, DOWN, buff=0.4)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("template deduction", "auto", "decltype", "decltype(auto)")]).arrange(RIGHT, buff=0.25)
        t1.next_to(prev, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("types in error messages", "a dangling reference", "not a bool")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  clang 18  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev[0])])
        self.L(1, FadeIn(prev[1], shift=LEFT * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.6))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.6))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Deduction is everywhere")
        uses = code(["max_of(1, 2);                     // function template call",
                     "auto it = m.find(key);            // auto variable",
                     "auto add = [](auto a, auto b) { return a + b; };",
                     "for (const auto& e : v) { }       // range-for",
                     "std::vector v{1, 2, 3};           // class template (C++17)"],
                    20, head="example (hand-written)")
        bad = VGroup(*[chip(s, RED, 20) for s in ("a copy, not a reference", "a reference to the dead",
                                                  "a proxy, not a bool")]).arrange(RIGHT, buff=0.3)
        good = chip("one small set of rules: learn the template rules, auto follows", GREEN, 22)
        fit(VGroup(uses, bad, good).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(uses[0]), FadeIn(uses[1]))
        self.L(1, Create(hl(VGroup(*uses.lines), YELLOW)))
        self.L(2, FadeIn(bad[0], shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in bad[1:]], lag_ratio=0.5, run_time=1.5))
        self.L(4, FadeIn(good, shift=UP * 0.2))


# ---------------------------------------------------------------- TD trick
TD_SRC = ["template <typename T> class TD;    // declared, never defined",
          "int main() {",
          "    const int cx = 42;",
          "    const int& rx = cx;",
          "    auto a = rx;",
          "    auto& b = rx;",
          "    auto&& c = cx;",
          "    auto&& d = 42;",
          "    TD<decltype(a)> ta;               // error shows the type",
          "    TD<decltype(b)> tb;",
          "    TD<decltype(c)> tc;",
          "    TD<decltype(d)> td;",
          "}"]
TD_GCC = ["$ g++ -std=c++20 -c td.cpp 2>&1 | grep error",
          "td.cpp:12:21: error: aggregate ‘TD<int> ta’ has incomplete type and cannot be defined",
          "td.cpp:13:21: error: aggregate ‘TD<const int&> tb’ has incomplete type and cannot be defined",
          "td.cpp:14:21: error: aggregate ‘TD<const int&> tc’ has incomplete type and cannot be defined",
          "td.cpp:15:21: error: aggregate ‘TD<int&&> td’ has incomplete type and cannot be defined"]
TD_CLANG = ["$ clang++ -std=c++20 -c td.cpp 2>&1 | grep error",
            "td.cpp:12:21: error: implicit instantiation of undefined template 'TD<int>'",
            "td.cpp:13:21: error: implicit instantiation of undefined template 'TD<const int &>'",
            "td.cpp:14:21: error: implicit instantiation of undefined template 'TD<const int &>'",
            "td.cpp:15:21: error: implicit instantiation of undefined template 'TD<int &&>'",
            "4 errors generated."]


class TdTrick(Sec):
    SID = "td_trick"

    def body(self):
        t = title("Make the compiler tell you")
        c = code(TD_SRC, 18, head="demo/td.cpp (comments shortened)")
        g = term(TD_GCC, 17, head=ENV)
        k = term(TD_CLANG, 17, head=ENV)
        fit(VGroup(c, k).arrange(DOWN, buff=0.25))      # the clang panel is the taller one
        g.scale(k[1].width / g[1].width if g[1].width > k[1].width else 1.0)
        if g.height > k.height:
            g.scale_to_fit_height(k.height)
        g.move_to(k, aligned_edge=UP + LEFT)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0])
        self.L(1, Create(b), swap(b, hl(VGroup(*c.lines[8:12]), YELLOW)))
        self.L(2, FadeIn(g, shift=UP * 0.2))
        self.L(3, swap(b, VGroup(hl(c.lines[4], GREEN), hl(g.lines[1], GREEN))))
        self.L(4, swap(b, VGroup(hl(VGroup(*c.lines[5:8]), GREEN), hl(VGroup(*g.lines[2:5]), GREEN))))
        self.L(5, FadeOut(b), [FadeOut(g), FadeIn(k)])


# ---------------------------------------------------------------- model
class Model(Sec):
    SID = "model"

    def body(self):
        t = title("The model: T and ParamType")
        c = code(["template <typename T>",
                  "void f(ParamType param);    // ParamType is written using T",
                  " ",
                  "f(expr);                    // deduce T and ParamType from expr"], 22, head="pseudo-code (Meyers' notation)")
        ex = VGroup(T("template <typename T> void f(const T& param);   f(x);   // int x", 20, FG, mono=True),
                    T("T = int        ParamType = const int&", 24, YELLOW, mono=True)).arrange(DOWN, buff=0.15)
        cases = VGroup(box("1. reference or pointer", 4.0, 0.9, BLUE, size=20, sub="T&   const T&   T*", subsize=16),
                       box("2. forwarding reference", 4.0, 0.9, PURPLE, size=20, sub="T&&  (T deduced)", subsize=16),
                       box("3. by value", 4.0, 0.9, GREEN, size=20, sub="T", subsize=16)).arrange(RIGHT, buff=0.25)
        fit(VGroup(c, ex, cases).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(hl(c.lines[1], YELLOW)))
        self.L(1, Indicate(c.lines[3], color=YELLOW))
        self.L(2, FadeIn(ex, shift=UP * 0.2))
        self.L(3, FadeIn(cases[0]))
        self.L(4, FadeIn(cases[1]), FadeIn(cases[2]))


# ---------------------------------------------------------------- case: T&
class CaseRef(Sec):
    SID = "case_ref"

    def body(self):
        t = title("Case 1: ParamType is T&")
        rule = chip("ignore the argument's reference, then pattern-match; const is kept", BLUE, 20)
        c = code(SIGS, 18, head="demo/deduce.cpp (excerpt; each one prints T and param)")
        tm = term(ded("f(T&)", ["int x", "const int cx", "const int& rx"]), 19, head=ENV)
        fit(VGroup(rule, c, tm).arrange(DOWN, buff=0.25))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(hl(c.lines[1], BLUE)))
        self.L(1, FadeIn(rule, shift=UP * 0.2))
        self.L(2, FadeIn(tm), Indicate(c, color=YELLOW, scale_factor=1.02))
        b = hl(VGroup(*tm.lines[1:3]), GREEN)
        self.L(3, show(tm, 1, 3), Create(b))
        self.L(4, show(tm, 3, 5), swap(b, hl(VGroup(*tm.lines[3:5]), YELLOW)))
        self.L(5, show(tm, 5, 7), swap(b, hl(VGroup(*tm.lines[5:7]), YELLOW)))


# ---------------------------------------------------------------- case: const T&
class CaseCref(Sec):
    SID = "case_cref"

    def body(self):
        t = title("Case 1b: ParamType is const T&")
        tm = term(ded("f(const T&)", ["int x", "const int cx", "const int& rx",
                                      "27 (a prvalue; f(T&) cannot take it)"]), 19, head=ENV)
        note = chip("T& cannot bind 27: a non-const lvalue reference needs an lvalue", RED, 20)
        fit(VGroup(tm, note).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[1:7]), GREEN)
        self.L(1, show(tm, 1, 7), Create(b))
        self.L(2, Indicate(VGroup(*tm.lines[1:7]), color=YELLOW, scale_factor=1.02))
        self.L(3, show(tm, 7, 9), swap(b, hl(VGroup(*tm.lines[7:9]), BLUE)))
        self.L(4, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- case: by value
class CaseValue(Sec):
    SID = "case_value"

    def body(self):
        t = title("Case 3: by value, ParamType is T")
        tm = term(ded("f(T)", ["int x", "const int cx", "const int& rx"]), 19, head=ENV)
        steps = VGroup(chip("1. drop the reference", GREEN, 20), chip("2. drop top-level const / volatile", GREEN, 20)).arrange(RIGHT, buff=0.3)
        ex = code(["template <typename T> void f(T param);",
                   'const char* const p = "fun";   // const pointer to const chars',
                   "f(p);    // T = const char*: the pointer copy may change,",
                   "         // the chars it points to are still const"], 19, head="example (hand-written)")
        fit(VGroup(steps, tm, ex).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, Indicate(tm.lines[0], color=YELLOW))
        self.L(2, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in steps], lag_ratio=0.5, run_time=1.5))
        b = hl(VGroup(*tm.lines[1:7]), GREEN)
        self.L(3, show(tm, 1, 7), Create(b))
        self.L(4, FadeOut(b), FadeIn(ex, shift=UP * 0.2))
        self.L(5, Create(hl(VGroup(*ex.lines[2:4]), YELLOW)))


# ---------------------------------------------------------------- case: T&&
class CaseFwd(Sec):
    SID = "case_fwd"

    def body(self):
        t = title("Case 2: ParamType is T&& (forwarding)")
        tm = term(ded("f(T&&)", ["int x", "const int cx", "const int& rx",
                                 "27 (a prvalue; f(T&) cannot take it)"]), 19, head=ENV)
        rule = chip("lvalue argument: T = X&   ·   int& && collapses to int&", PURPLE, 20)
        fw = chip("std::forward<T> reads T later: & means lvalue, plain means rvalue", BLUE, 20)
        fit(VGroup(rule, tm, fw).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, FadeIn(rule, shift=UP * 0.2))
        b = hl(VGroup(*tm.lines[1:3]), PURPLE)
        self.L(2, show(tm, 1, 3), Create(b))
        self.L(3, show(tm, 3, 7), swap(b, hl(VGroup(*tm.lines[3:7]), PURPLE)))
        self.L(4, show(tm, 7, 9), swap(b, hl(VGroup(*tm.lines[7:9]), GREEN)))
        self.L(5, FadeIn(fw, shift=UP * 0.2))


# ---------------------------------------------------------------- arrays and functions
AF_OUT = ["$ ./deduce      # last two blocks",
          "const char name[13]"] + DED["const char name[13]"] + ["void func(int, double)"] + DED["void func(int, double)"]


class ArraysFuncs(Sec):
    SID = "arrays_funcs"

    def body(self):
        t = title("Arrays and functions: decay")
        c = code(['const char name[] = "J. P. Briggs";   // 12 chars + the 0 byte',
                  "void func(int, double);"], 19, head="demo/deduce.cpp (excerpt)")
        tm = term(AF_OUT, 18, head=ENV)
        sz = code(["template <typename T, std::size_t N>",
                   "constexpr std::size_t size(const T (&)[N]) noexcept { return N; }"],
                  18, head="std::size for built-in arrays (simplified)")
        fit(VGroup(c, tm, sz).arrange(DOWN, buff=0.25))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(tm.lines[2], YELLOW)
        self.L(1, show(tm, 1, 3), Create(b))
        self.L(2, show(tm, 3, 6), swap(b, hl(VGroup(*tm.lines[3:6]), GREEN)))
        self.L(3, FadeIn(sz, shift=UP * 0.2))
        self.L(4, show(tm, 6, 11), swap(b, VGroup(hl(tm.lines[7], YELLOW), hl(VGroup(*tm.lines[8:10]), GREEN))))
        self.L(5, swap(b, hl(tm.lines[10], PURPLE)))


# ---------------------------------------------------------------- auto
AU_SRC = ["int x = 27;",
          "const int cx = x;",
          "const int& rx = cx;",
          "auto a1 = rx;      // by value",
          "auto& a2 = rx;     // reference",
          "auto&& a3 = x;     // forwarding, lvalue",
          "auto&& a4 = 27;    // forwarding, rvalue",
          "auto a5 = &cx;     // pointer to const"]
AU_OUT = ["$ ./autos      # first block",
          "auto",
          "  decltype(a1)               int",
          "  decltype(a2)               const int&",
          "  decltype(a3)               int&",
          "  decltype(a4)               int&&",
          "  decltype(a5)               const int*"]


class AutoRules(Sec):
    SID = "auto_rules"

    def body(self):
        t = title("auto is T")
        c = code(AU_SRC, 19, head="demo/autos.cpp (excerpt)")
        tm = term(AU_OUT, 19, head=ENV)
        row = VGroup(c, tm).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        tip = chip("auto drops references: want one? write auto& or const auto&", YELLOW, 20)
        fit(VGroup(row, tip).arrange(DOWN, buff=0.35))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[3]), hl(tm.lines[2]))
        self.L(1, show(tm, 1, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[4]), hl(tm.lines[3]))))
        self.L(3, show(tm, 4, 6), swap(b, VGroup(hl(VGroup(*c.lines[5:7]), PURPLE), hl(VGroup(*tm.lines[4:6]), PURPLE))))
        self.L(4, show(tm, 6, 7), swap(b, VGroup(hl(c.lines[7], GREEN), hl(tm.lines[6], GREEN))))
        self.L(5, FadeOut(b), FadeIn(tip, shift=UP * 0.2))


# ---------------------------------------------------------------- braces
BR_OUT = ["$ ./autos      # second block",
          "braces",
          "  decltype(b1)               std::initializer_list<int>",
          "  decltype(b2)               int",
          "  decltype(b3)               std::initializer_list<int>"]
BR_ERR = ["$ g++ -std=c++20 -c braced.cpp 2>&1 | grep -E 'error|note' | head -5",
          "braced.cpp:10:6: error: no matching function for call to ‘f(<brace-enclosed initializer list>)’",
          "   10 |     f({1, 2, 3});         // error: T cannot be deduced from a braced list",
          "braced.cpp:4:28: note: candidate: ‘template<class T> void f(T)’",
          "braced.cpp:4:28: note:   template argument deduction/substitution failed:",
          "braced.cpp:10:6: note:   couldn’t deduce template parameter ‘T’"]


class Braces(Sec):
    SID = "braces"

    def body(self):
        t = title("The one difference: braces")
        c = code(["auto b1 = {27};      // std::initializer_list<int>",
                  "auto b2{27};         // int (since C++17)",
                  "auto b3 = {1, 2};    // std::initializer_list<int>"], 19, head="demo/autos.cpp (excerpt)")
        tm = term(BR_OUT, 19, head=ENV)
        row = VGroup(c, tm).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        er = term(BR_ERR, 17, head=ENV)
        fix = code(["template <typename T> void g(std::initializer_list<T> param);",
                    "g({1, 2, 3});        // OK: T = int"], 18, head="demo/braced.cpp (excerpt)")
        fit(VGroup(row, er, fix).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[0]), hl(tm.lines[2]))
        self.L(1, show(tm, 1, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[1], GREEN), hl(tm.lines[3], GREEN))))
        self.L(3, show(tm, 4, 5), swap(b, VGroup(hl(c.lines[2]), hl(tm.lines[4]))))
        self.L(4, FadeOut(b), FadeIn(er, shift=UP * 0.2), Create(hl(er.lines[5], RED)))
        self.L(5, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- decltype
DT_OUT = ["$ ./autos      # third block",
          "decltype",
          "  decltype(x)                int",
          "  decltype((x))              int&",
          "  decltype(rx)               const int&",
          "  decltype(x + 1)            int",
          "  decltype(std::move(x))     int&&",
          "  decltype(cp.x)             int",
          "  decltype((cp.x))           const int&"]


class Decltype(Sec):
    SID = "decltype"

    def body(self):
        t = title("decltype: names and expressions")
        rules = VGroup(chip("a name: its declared type", BLUE, 20),
                       chip("an expression: lvalue T&,  xvalue T&&,  prvalue T", PURPLE, 20)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        c = code(["struct Point { int x; int y; };",
                  "Point pt{1, 2};",
                  "const Point& cp = pt;"], 19, head="demo/autos.cpp (excerpt)")
        left = VGroup(rules, c).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        tm = term(DT_OUT, 19, head=ENV)
        fit(VGroup(left, tm).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = VGroup(hl(tm.lines[2]), hl(tm.lines[4]))
        self.L(1, FadeIn(rules[0]), show(tm, 1, 3), show(tm, 4, 5), Create(b))
        self.L(2, FadeIn(rules[1], shift=UP * 0.2))
        self.L(3, show(tm, 5, 7), swap(b, hl(VGroup(*tm.lines[5:7]), PURPLE)))
        self.L(4, show(tm, 3, 4), swap(b, hl(tm.lines[3], RED)))
        self.L(5, FadeIn(c, shift=UP * 0.2), show(tm, 7, 8), swap(b, hl(tm.lines[7], BLUE)))
        self.L(6, show(tm, 8, 9), swap(b, hl(tm.lines[8], RED)))


# ---------------------------------------------------------------- decltype(auto)
DA_OUT = ["$ ./autos      # last block",
          "decltype(auto)",
          "  decltype(d1)               const int&",
          "  decltype(d2)               int&",
          "  decltype(d3)               int"]


class DecltypeAuto(Sec):
    SID = "decltype_auto"

    def body(self):
        t = title("decltype(auto): decltype rules, deduced")
        c = code(["decltype(auto) d1 = rx;      // compare: auto a1 = rx; is int",
                  "decltype(auto) d2 = (x);",
                  "decltype(auto) d3 = x + 1;",
                  " ",
                  "static_assert(std::is_same_v<decltype(a1), int>);",
                  "static_assert(std::is_same_v<decltype(b1), std::initializer_list<int>>);",
                  "static_assert(std::is_same_v<decltype((x)), int&>);"], 19, head="demo/autos.cpp (excerpt)")
        tm = term(DA_OUT, 19, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[0]), hl(tm.lines[2]))
        self.L(1, show(tm, 1, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[1], RED), hl(tm.lines[3], RED))))
        self.L(3, show(tm, 4, 5), swap(b, VGroup(hl(c.lines[2], GREEN), hl(tm.lines[4], GREEN))))
        self.L(4, swap(b, hl(VGroup(*c.lines[4:7]), BLUE)))


# ---------------------------------------------------------------- return types
DG_SRC = ["decltype(auto) ok() {",
          "    int value = 42;",
          "    return value;          // decltype(value) = int: returned by value",
          "}",
          "decltype(auto) bad() {",
          "    int value = 42;",
          "    return (value);        // decltype((value)) = int&: a dangling reference",
          "}",
          "template <typename C, typename I>",
          "decltype(auto) at(C&& c, I i) { return std::forward<C>(c)[i]; }",
          "...",
          "at(v, 1) = 20;                              // int&: assignable"]


class Returns(Sec):
    SID = "returns"

    def body(self):
        t = title("Deduced return types")
        rules = VGroup(chip("auto f()  ->  by-value rules: never a reference", GREEN, 20),
                       chip("decltype(auto) f()  ->  exactly the expression's type", PURPLE, 20)).arrange(RIGHT, buff=0.3)
        c = code(DG_SRC, 18, head="demo/dangle.cpp (excerpt)")
        fit(VGroup(rules, c).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(rules[0], shift=UP * 0.2))
        self.L(2, FadeIn(rules[1], shift=UP * 0.2))
        b = hl(VGroup(c.lines[9], c.lines[11]), PURPLE)
        self.L(3, Create(b))
        self.L(4, swap(b, VGroup(hl(c.lines[2], YELLOW), hl(c.lines[6], YELLOW))))
        self.L(5, swap(b, VGroup(hl(VGroup(*c.lines[0:4]), GREEN), hl(VGroup(*c.lines[4:8]), RED))))


# ---------------------------------------------------------------- dangling run
DR_OUT = ["$ g++ -std=c++20 -O0 -Wall dangle.cpp -o dangle && ./dangle",
          "dangle.cpp:13:13: warning: reference to local variable ‘value’ returned [-Wreturn-local-addr]",
          "dangle.cpp:12:9: note: declared here",
          "v[1]  = 20",
          "ok()  = 42",
          "Segmentation fault (core dumped)",
          "$ clang++ -std=c++20 -O0 dangle.cpp -o dangle_clang && ./dangle_clang",
          "dangle.cpp:13:13: warning: reference to stack memory associated with local variable 'value' returned [-Wreturn-stack-address]",
          "1 warning generated.",
          "v[1]  = 20",
          "ok()  = 42",
          "bad() = 42"]


class DangleRun(Sec):
    SID = "dangle_run"

    def body(self):
        t = title("One bug, two compilers")
        tm = term(DR_OUT, 18, head=ENV + "  (commands as in run.sh, grep omitted)")
        ub = chip("undefined behaviour: a crash, or a plausible answer", RED, 22)
        fit(VGroup(tm, ub).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*tm.lines[1:3]), YELLOW)
        self.L(0, FadeIn(tm), show(tm, 1, 3), Create(b))
        self.L(1, show(tm, 3, 6), swap(b, hl(tm.lines[5], RED)))
        self.L(2, Indicate(tm.lines[5], color=RED))
        self.L(3, show(tm, 6, 9), swap(b, hl(tm.lines[7], YELLOW)))
        self.L(4, show(tm, 9, 12), swap(b, hl(tm.lines[11], GREEN)))
        self.L(5, FadeIn(ub, shift=UP * 0.2))


# ---------------------------------------------------------------- typeid
TI_SRC = ["template <typename T> void f(const T& param) {",
          '    printf("typeid: T = %-4s param = %-4s   ", typeid(T).name(), typeid(param).name());',
          "    ... type_name<T>(), type_name<decltype(param)>() ...",
          "}",
          "const int* p = nullptr;",
          "f(p);",
          "f(42);"]
TI_OUT = ["$ ./typeid",
          "typeid: T = PKi  param = PKi    compiler: T = const int*, param = const int* const&",
          "typeid: T = i    param = i      compiler: T = int, param = const int&",
          "$ echo PKi | c++filt -t",
          "int const*"]


class Typeid(Sec):
    SID = "typeid"

    def body(self):
        t = title("Why not typeid(T).name()?")
        c = code(TI_SRC, 18, head="demo/typeid.cpp (simplified excerpt)")
        tm = term(TI_OUT, 18, head=ENV)
        why = chip("typeid strips references and top-level const, like pass-by-value", YELLOW, 20)
        fit(VGroup(c, tm, why).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*tm.lines[3:5]))
        self.L(1, show(tm, 1, 2), show(tm, 3, 5), Create(b))
        self.L(2, show(tm, 2, 3), swap(b, hl(tm.lines[2], RED)))
        self.L(3, FadeIn(why, shift=UP * 0.2))
        self.L(4, swap(b, hl(c.lines[2], GREEN)))


# ---------------------------------------------------------------- CTAD
CT_SRC = ["std::vector v{1, 2, 3};",
          "std::vector w{v};               // a copy: vector<int>",
          "std::vector ww{v, v};           // two elements",
          "std::pair p{1, 2.5};",
          'Wrapper s{"text"};',
          "std::mutex m;",
          "std::lock_guard lock{m};",
          "...",
          "Wrapper(const char*) -> Wrapper<std::string_view>;   // a deduction guide"]
CT_OUT = ["$ ./ctad      # one long line cut with ...",
          "  v      std::vector<int, std::allocator<int> >",
          "  w      std::vector<int, std::allocator<int> >",
          "  ww     std::vector<std::vector<int, std::allocator<int> >, std::allocator<...",
          "  p      std::pair<int, double>",
          "  s      Wrapper<std::basic_string_view<char> >",
          "  lock   std::lock_guard<std::mutex>"]


class Ctad(Sec):
    SID = "ctad"

    def body(self):
        t = title("C++17: class template argument deduction")
        c = code(CT_SRC, 18, head="demo/ctad.cpp (excerpt)")
        tm = term(CT_OUT, 18, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[0]), hl(c.lines[3]))
        self.L(1, show(tm, 1, 2), show(tm, 4, 5), Create(b))
        self.L(2, show(tm, 6, 7), swap(b, VGroup(hl(VGroup(*c.lines[5:7])), hl(tm.lines[6]))))
        self.L(3, show(tm, 2, 3), swap(b, VGroup(hl(c.lines[1], YELLOW), hl(tm.lines[2], YELLOW))))
        self.L(4, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[2], PURPLE), hl(tm.lines[3], PURPLE))))
        self.L(5, show(tm, 5, 6), swap(b, VGroup(hl(c.lines[8], GREEN), hl(tm.lines[5], GREEN))))


# ---------------------------------------------------------------- proxy
PX_SRC = ["std::vector<bool> flags() { return {true, false, true}; }",
          "...",
          "auto b = flags()[0];            // not bool!",
          "bool c = flags()[0];"]
PX_OUT = ["$ ./ctad      # last two lines",
          "auto b = flags()[0];  b is std::_Bit_reference",
          "bool c = flags()[0];  c = 1"]


class Proxy(Sec):
    SID = "proxy"

    def body(self):
        t = title("auto and proxy types")
        c = code(PX_SRC, 19, head="demo/ctad.cpp (excerpt)")
        tm = term(PX_OUT, 20, head=ENV)
        life = VGroup(box("temporary vector<bool>", 4.4, 0.9, BLUE, size=20, sub="dies at the ;"),
                      box("b: _Bit_reference", 4.0, 0.9, RED, size=20, sub="still points into it")).arrange(RIGHT, buff=1.0)
        fit(VGroup(c, tm, life).arrange(DOWN, buff=0.35))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = VGroup(hl(c.lines[2], RED))
        self.L(1, FadeIn(tm), show(tm, 1, 2), Create(b))
        self.L(2, FadeIn(life, shift=UP * 0.2), life[0][0].animate.set_stroke(DIM))
        self.L(3, Indicate(life[1], color=RED))
        self.L(4, show(tm, 2, 3), swap(b, VGroup(hl(c.lines[3], GREEN), hl(tm.lines[2], GREEN))))


# ---------------------------------------------------------------- advice
AD_SRC = ["auto it = m.find(key);            // long, unhelpful type: auto",
          "for (const auto& s : names) { }   // read, no copies",
          "for (auto& s : names) { s += '!'; }  // modify in place",
          "for (auto s : names) { }          // copies every string",
          "template <typename F> void call(F&& f) { std::forward<F>(f)(); }",
          "bool first = flags()[0];          // say the type you need",
          "auto n = static_cast<int>(f());   // or make it explicit"]


class Advice(Sec):
    SID = "advice"

    def body(self):
        t = title("Practical rules")
        c = code(AD_SRC, 19, head="example (hand-written)")
        last = chip("decltype(auto): forwarding returns only; no return (local)", PURPLE, 20)
        fit(VGroup(c, last).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(c))
        b = hl(c.lines[0], GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, VGroup(hl(VGroup(*c.lines[1:3]), GREEN), hl(c.lines[3], RED))))
        self.L(3, swap(b, hl(c.lines[4], PURPLE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[5:7]), YELLOW)))
        self.L(5, FadeOut(b), FadeIn(last, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("templates", "T&: keeps const · T: drops & and const · T&&: T = X& for lvalues", BLUE),
                ("decay", "by value: arrays and functions become pointers", GREEN),
                ("auto", "template rules; auto x = {..} is an initializer_list", YELLOW),
                ("decltype", "names: declared type · (x): an expression, int&", PURPLE),
                ("decltype(auto)", "exact forwarding; return (local) dangles", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.0, 0.7, col, size=21), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  cpp18: constexpr, consteval, constinit", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(g[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
