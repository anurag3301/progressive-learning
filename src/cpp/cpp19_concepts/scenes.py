"""cpp19 scenes. Compiler and program output is copied from real runs of
demo/run.sh on a small VPS (Ubuntu 24.04, gcc 13.3, clang 18.1); the raw
compiler output is in demo/out/*.txt. Long diagnostic lines are wrapped or
shortened by hand, and the panel heads say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, GCC 13.3, Clang 18.1)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, then place it
    under the title, centred."""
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


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def rows(items, size=24, buff=0.28):
    g = VGroup()
    for c, s in items:
        g.add(VGroup(T("■", size - 6, c), T(s, size)).arrange(RIGHT, buff=0.25))
    return g.arrange(DOWN, buff=buff, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  19", 20, BLUE, weight="BOLD")
        big = T("Concepts", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        pw = chip("templates accept any type: power, and terrible errors", DIM, 22)
        c20 = chip("C++20 concepts: named requirements, checked at the call", GREEN, 22)
        three = VGroup(*[chip(s, c, 20) for s, c in (("unconstrained", RED), ("enable_if", YELLOW), ("concept", GREEN))])
        three.arrange(RIGHT, buff=0.3)
        cmp_ = chip("one wrong argument  ·  GCC 13 vs Clang 18", PURPLE, 20)
        more = chip("writing concepts  ·  requires expressions  ·  overloading  ·  the subsumption trap", BLUE, 20)
        env = T("small VPS  ·  Ubuntu 24.04  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, pw, c20, three, cmp_, more, env).arrange(DOWN, buff=0.28)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT, run_time=0.5),
               FadeIn(pw, shift=UP * 0.2))
        self.L(1, FadeIn(c20, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in three], lag_ratio=0.3, run_time=1.2))
        self.L(3, FadeIn(cmp_, shift=UP * 0.2))
        self.L(4, FadeIn(more, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the example
ANY = ["// 1. unconstrained",
       "template <class R>",
       "std::uint32_t checksum_any(const R& r) {",
       "    std::uint32_t a = 1, b = 0;",
       "    for (auto x : r) {",
       "        a = (a + static_cast<unsigned char>(x)) % 65521;",
       "        b = (b + a) % 65521;",
       "    }",
       "    return b << 16 | a;",
       "}"]


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("The running example: Adler-32")
        c = code(ANY, 22, head="demo/checksum.hpp, lines 9-18")
        res = term(["checksum(\"Wikipedia\")  ->  11e60398"], 22, head="demo/good.cpp output (see later)")
        nb = chip("nothing in the declaration says what R must be", RED, 21)
        allg = VGroup(c, res, nb).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:8]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[8], GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[1:3], c.lines[5]), BLUE)))
        self.L(4, FadeIn(res, shift=UP * 0.2))
        self.L(5, swap(b, hl(c.lines[1], RED)), FadeIn(nb, shift=UP * 0.2))


# ---------------------------------------------------------------- silent acceptance
SIL_C = ["std::vector<int> wide{'W', 'i', 'k', 'i', 'p', 'e', 'd', 'i', 'a' + 256};",
         "std::printf(\"checksum_any(vector<int>) %08x ...\\n\", checksum_any(wide));"]
SIL_O = ["$ g++ -std=c++20 -O2 -Wall -Wextra good.cpp -o good && ./good   # shortened",
         "checksum_any(vector<int>) 11e60398   <- accepted, 'a'+256 silently truncated"]


class Silent(Sec):
    SID = "silent"

    def body(self):
        t = title("Problem 1: it accepts the wrong type")
        c = code(SIL_C, 22, head="demo/good.cpp (excerpt)")
        r = term(SIL_O, 22, head=ENV)
        cast = chip("int -> unsigned char keeps only the low 8 bits: 'a' + 256 becomes 'a'", YELLOW, 20)
        warn = chip("no error, no warning (-Wall -Wextra)", RED, 21)
        rule = chip("unconstrained = every type for which the body happens to compile", PURPLE, 21)
        allg = VGroup(c, cast, r, warn, rule).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(cast, shift=UP * 0.2))
        self.L(2, FadeIn(r, shift=UP * 0.2), Create(hl(r.lines[1], YELLOW)))
        self.L(3, FadeIn(warn, shift=UP * 0.2))
        self.L(4, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- deep error
DEEP = ["$ g++ -std=c++20 -c -DWHICH=1 bad.cpp     # checksum_any(list<string>)",
        "In file included from bad.cpp:5:",
        "checksum.hpp: In instantiation of 'uint32_t checksum_any(const R&)",
        "  [with R = std::__cxx11::list<std::__cxx11::basic_string<char> >;",
        "  uint32_t = unsigned int]':",
        "bad.cpp:10:24:   required from here",
        "checksum.hpp:14:18: error: invalid 'static_cast' from type",
        "  'std::__cxx11::basic_string<char>' to type 'unsigned char'",
        "   14 |         a = (a + static_cast<unsigned char>(x)) % 65521;",
        "      |                  ^~~~~~~~~~~~~~~~~~~~~~~~~~~~~"]


class DeepError(Sec):
    SID = "deep_error"

    def body(self):
        t = title("Problem 2: the error is inside the library")
        r = term(DEEP, 21, head=ENV + "  # 6 lines, long ones wrapped")
        where = chip("points at the implementation, never says what R should be", RED, 21)
        allg = VGroup(r, where).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[6:10]), RED)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*r.lines[2:6]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(*r.lines[6:10]), RED)), FadeIn(where, shift=UP * 0.2))
        self.L(4, Indicate(r.lines[8], color=RED))
        self.L(5, swap(b, hl(r.lines[5], PURPLE)))


# ---------------------------------------------------------------- SFINAE
SF = ["// 2. before C++20: SFINAE with enable_if",
      "template <class R,",
      "          class V = std::remove_cvref_t<",
      "              decltype(*std::begin(std::declval<const R&>()))>,",
      "          std::enable_if_t<sizeof(V) == 1 &&",
      "              (std::is_integral_v<V> || std::is_same_v<V, std::byte>),",
      "              int> = 0>",
      "std::uint32_t checksum_sfinae(const R& r) {",
      "    return checksum_any(r);",
      "}"]


class Sfinae(Sec):
    SID = "sfinae"

    def body(self):
        t = title("The old fix: SFINAE")
        c = code(SF, 22, head="demo/checksum.hpp, lines 20-26 (re-wrapped)")
        sf = chip("Substitution Failure Is Not An Error", YELLOW, 21)
        allg = VGroup(sf, c).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(sf, shift=UP * 0.2), FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[4:7]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:6]), GREEN)))
        self.L(3, swap(b, hl(c.lines[6], RED)))
        self.L(4, swap(b, hl(VGroup(*c.lines[1:7]), PURPLE)))
        self.L(5, Indicate(VGroup(*c.lines[4:6]), color=YELLOW))


# ---------------------------------------------------------------- SFINAE error
SFE = ["$ g++ -std=c++20 -c -DWHICH=2 bad.cpp     # shortened, wrapped",
       "bad.cpp:12:27: error: no matching function for call to",
       "  'checksum_sfinae(std::__cxx11::list<std::__cxx11::basic_string<char> >&)'",
       "checksum.hpp:24:15: note: candidate: 'template<class R, class V,",
       "  typename std::enable_if<((sizeof (V) == 1) && (is_integral_v<V> ||",
       "  is_same_v<V, std::byte>)), int>::type <anonymous> > uint32_t",
       "  checksum_sfinae(const R&)'",
       "checksum.hpp:24:15: note:   template argument deduction/substitution failed:",
       "checksum.hpp:23:110: error: no type named 'type' in",
       "  'struct std::enable_if<false, int>'"]


class SfinaeError(Sec):
    SID = "sfinae_error"

    def body(self):
        t = title("The SFINAE version, same mistake")
        r = term(SFE, 21, head=ENV)
        miss = chip("you learn the condition was false, not which part, or why", RED, 21)
        allg = VGroup(r, miss).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r))
        b = hl(VGroup(*r.lines[1:3]), GREEN)
        self.L(1, show(r, 1, 3), Create(b))
        self.L(2, [show(r, 3, 7), swap(b, hl(VGroup(*r.lines[3:7]), YELLOW))])
        self.L(3, [show(r, 7, 10), swap(b, hl(VGroup(*r.lines[8:10]), RED))])
        self.L(4, FadeIn(miss, shift=UP * 0.2))


# ---------------------------------------------------------------- the concept
CON = ["// 3. C++20: name the requirement",
       "template <class T>",
       "concept Byte = (std::integral<T> && sizeof(T) == 1)",
       "               || std::same_as<T, std::byte>;",
       " ",
       "template <class R>",
       "concept ByteRange = std::ranges::input_range<R>",
       "                    && Byte<std::ranges::range_value_t<R>>;",
       " ",
       "template <ByteRange R>",
       "std::uint32_t checksum(const R& r) {",
       "    return checksum_any(r);",
       "}"]


class ConceptDef(Sec):
    SID = "concept_def"

    def body(self):
        t = title("A concept")
        c = code(CON, 22, head="demo/checksum.hpp, lines 28-38 (re-wrapped)")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:4]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:8]), YELLOW)))
        self.L(4, Indicate(VGroup(*c.lines[6:8]), color=YELLOW))
        self.L(5, swap(b, hl(c.lines[9], PURPLE)))
        self.L(6, swap(b, hl(c.lines[11], DIM)))


# ---------------------------------------------------------------- four syntaxes
class Syntaxes(Sec):
    SID = "syntaxes"

    def body(self):
        t = title("Four ways to say the same thing")
        self.add(t)
        forms = [
            (BLUE, "type constraint", ["template <ByteRange R>", "std::uint32_t checksum(const R& r);"]),
            (GREEN, "requires clause", ["template <class R> requires ByteRange<R>", "std::uint32_t checksum(const R& r);"]),
            (YELLOW, "trailing requires clause", ["template <class R>", "std::uint32_t checksum(const R& r) requires ByteRange<R>;"]),
            (PURPLE, "abbreviated (no template keyword)", ["std::uint32_t checksum(const ByteRange auto& r);"]),
        ]
        panels = VGroup()
        for col, lab, src in forms:
            panels.add(VGroup(T(lab, 19, col), code(src, 20, head=None)).arrange(DOWN, buff=0.08, aligned_edge=LEFT))
        grid = VGroup(VGroup(panels[0], panels[1]).arrange(RIGHT, buff=0.5, aligned_edge=UP),
                      VGroup(panels[2], panels[3]).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        same = chip("all four constrain the template the same way: pick the shortest that reads well", DIM, 20)
        allg = VGroup(grid, same).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.4)
        self.L(0, Indicate(t, color=BLUE))
        for i in range(4):
            self.L(i + 1, FadeIn(panels[i], shift=UP * 0.2))
        self.L(5, FadeIn(same, shift=UP * 0.2))


# ---------------------------------------------------------------- concept error, GCC
CE = ["$ g++ -std=c++20 -c -DWHICH=3 bad.cpp     # shortened, wrapped",
      "bad.cpp:14:20: error: no matching function for call to",
      "  'checksum(std::__cxx11::list<std::__cxx11::basic_string<char> >&)'",
      "checksum.hpp:36:15: note: candidate: 'template<class R>  requires",
      "  ByteRange<R> uint32_t checksum(const R&)'",
      "checksum.hpp:36:15: note: constraints not satisfied",
      "checksum.hpp:30:9:   required for the satisfaction of",
      "  'Byte<std::ranges::range_value_t<_Range> >' [with R = std::__cxx11::list<...>]",
      "checksum.hpp:33:9:   required for the satisfaction of 'ByteRange<R>' [...]",
      "checksum.hpp:30:53: note: no operand of the disjunction is satisfied",
      "   30 | concept Byte = (std::integral<T> && sizeof(T) == 1) || std::same_as<T, std::byte>;",
      "      |                ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~~~"]


class ConceptError(Sec):
    SID = "concept_error"

    def body(self):
        t = title("The concept version: GCC 13")
        r = term(CE, 20, head=ENV)
        n = chip("18 lines (unconstrained: 6), but every line is about the requirement", GREEN, 20)
        allg = VGroup(r, n).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r))
        b = hl(VGroup(*r.lines[1:3]), GREEN)
        self.L(1, show(r, 1, 3), Create(b))
        self.L(2, [show(r, 3, 6), swap(b, hl(VGroup(*r.lines[3:6]), YELLOW))])
        self.L(3, [show(r, 6, 9), swap(b, hl(VGroup(*r.lines[6:9]), BLUE))])
        self.L(4, [show(r, 9, 12), swap(b, hl(VGroup(*r.lines[9:12]), RED))])
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- concept error, Clang
CL = ["$ clang++ -std=c++20 -c -DWHICH=3 bad.cpp     # notes only, wrapped",
      "error: no matching function for call to 'checksum'",
      "note: candidate template ignored: constraints not satisfied",
      "  [with R = std::list<std::string>]",
      "note: because 'std::list<std::basic_string<char>>' does not satisfy 'ByteRange'",
      "note: because '...range_value_t<list<...>>' (aka 'std::basic_string<char>')",
      "  does not satisfy 'Byte'",
      "note: because 'std::basic_string<char>' does not satisfy 'integral'",
      "note: because 'is_integral_v<std::basic_string<char> >' evaluated to false",
      "note: and 'std::same_as<std::basic_string<char>, std::byte>' evaluated to false"]


class ClangError(Sec):
    SID = "clang_error"

    def body(self):
        t = title("The concept version: Clang 18")
        r = term(CL, 21, head=ENV)
        fit(r, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r))
        b = hl(VGroup(*r.lines[1:4]), GREEN)
        self.L(1, show(r, 1, 4), Create(b))
        self.L(2, [show(r, 4, 7), swap(b, hl(VGroup(*r.lines[4:7]), YELLOW))])
        self.L(3, [show(r, 7, 10), swap(b, hl(VGroup(*r.lines[7:10]), RED))])
        self.L(4, swap(b, hl(VGroup(*r.lines[1:10]), BLUE)))


# ---------------------------------------------------------------- good types
GOOD = ["$ ./good      # shortened",
        "string           11e60398",
        "vector<byte>     11e60398",
        "array<uint8_t>   11e60398",
        "list<char>       11e60398",
        "string_view      11e60398",
        "\"Wikipedia\"      157e0398   <- a char[10]: the '\\0' counts too"]


class GoodRun(Sec):
    SID = "good_run"

    def body(self):
        t = title("The right types: same result")
        r = term(GOOD, 24, head=ENV)
        lit = VGroup(*[box(ch, 0.62, 0.62, RED if ch == "\\0" else BLUE, 20) for ch in list("Wikipedia") + ["\\0"]]).arrange(RIGHT, buff=0.05)
        lc = T("const char[10]: an array is a range", 18, DIM)
        litg = VGroup(lc, lit).arrange(DOWN, buff=0.12)
        moral = chip("satisfied, and still surprising: concepts check types, not intentions", PURPLE, 20)
        allg = VGroup(r, litg, moral).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r))
        b = hl(VGroup(*r.lines[1:6]), GREEN)
        self.L(1, show(r, 1, 6), Create(b))
        self.L(2, swap(b, hl(r.lines[4], BLUE)))
        self.L(3, [show(r, 6, 7), swap(b, hl(r.lines[6], RED))])
        self.L(4, FadeIn(litg, shift=UP * 0.2), Indicate(lit[-1], color=RED))
        self.L(5, FadeIn(moral, shift=UP * 0.2))


# ---------------------------------------------------------------- concepts as bools
BOOLS = ["$ ./good      # the last lines",
         "ByteRange<std::string>          1",
         "ByteRange<std::vector<int>>     0",
         "ByteRange<std::list<char>>      1",
         "ByteRange<int>                  0",
         "Byte<bool>                      1"]
FIX = ["template <class T>",
       "concept Byte = ((std::integral<T> && sizeof(T) == 1)",
       "                || std::same_as<T, std::byte>)",
       "               && !std::same_as<T, bool>;     // if bool is not wanted"]


class AsBools(Sec):
    SID = "as_bools"

    def body(self):
        t = title("A concept is a compile-time bool")
        r = term(BOOLS, 24, head=ENV)
        sa = code(["static_assert(ByteRange<std::string>);",
                   "static_assert(!ByteRange<std::vector<int>>);"], 22, head="the same, as tests (hand-written)")
        fx = code(FIX, 22, head="a possible fix (hand-written, not in the demo)")
        right = VGroup(sa, fx).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        allg = VGroup(r, right).arrange(RIGHT, buff=0.5)
        fit(allg, t, buff=0.5)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r), FadeIn(sa, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[1:3]), BLUE)
        self.L(1, show(r, 1, 3), Create(b))
        self.L(2, [show(r, 3, 5), swap(b, hl(VGroup(*r.lines[3:5]), BLUE))])
        self.L(3, [show(r, 5, 6), swap(b, hl(r.lines[5], RED))])
        self.L(4, Indicate(r.lines[5], color=RED))
        self.L(5, FadeIn(fx, shift=UP * 0.2))


# ---------------------------------------------------------------- the standard concepts
LIB = ["/// [concept.same], concept same_as",
       "template<typename _Tp, typename _Up>",
       "  concept same_as",
       "    = __detail::__same_as<_Tp, _Up> && __detail::__same_as<_Up, _Tp>;",
       " ",
       "template<typename _Tp>",
       "  concept integral = is_integral_v<_Tp>;"]


class StdConcepts(Sec):
    SID = "std_concepts"

    def body(self):
        t = title("The standard concepts", "header <concepts>, plus <iterator> and <ranges>")
        self.add(t)
        cats = [(BLUE, "core language", "same_as  derived_from  convertible_to  integral"),
                (GREEN, "comparison", "equality_comparable  totally_ordered"),
                (YELLOW, "object", "movable  copyable  regular"),
                (PURPLE, "callable", "invocable  predicate"),
                (RED, "iterators and ranges", "input_range  random_access_range  contiguous_range")]
        g = VGroup(*[VGroup(T(a, 20, c, weight="BOLD"), T(b, 19, FG, mono=True)).arrange(RIGHT, buff=0.35) for c, a, b in cats])
        g.arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        lib = code(LIB, 20, head="/usr/include/c++/13/concepts, lines 60-63 and 99-100 (libstdc++ 13)")
        allg = VGroup(g, lib).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.35)
        self.L(0, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(1, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(2, LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in g[2:]], lag_ratio=0.3, run_time=1.2))
        b = hl(VGroup(*lib.lines[5:7]), GREEN)
        self.L(3, FadeIn(lib, shift=UP * 0.2), Create(b))
        self.L(4, swap(b, hl(lib.lines[3], YELLOW)))
        self.L(5, Indicate(lib.lines[3], color=YELLOW))


# ---------------------------------------------------------------- requires expressions
RQ = ["template <class T>",
      "concept Sized = requires(const T& t) {",
      "    t.size();                                         // simple",
      "    { t.size() } -> std::convertible_to<std::size_t>; // compound",
      "    typename T::value_type;                           // type",
      "};",
      " ",
      "template <class T>",
      "void describe(const T& t) {",
      "    if constexpr (requires { t.data(); }) std::printf(\"  has data()...\");",
      "    else                                  std::printf(\"  no data()\\n\");",
      "}"]
RQO = ["$ ./overload    # shortened",
       "Sized<std::list<char>> 1, Sized<int> 0",
       "describe(string):",
       "  has data(): contiguous storage",
       "describe(list<char>):",
       "  no data()"]


class RequiresExpr(Sec):
    SID = "requires_expr"

    def body(self):
        t = title("requires expressions: does this compile?")
        c = code(RQ, 21, head="demo/overload.cpp (excerpt, simplified)")
        r = term(RQO, 21, head=ENV)
        allg = VGroup(c, r).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:6]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[2], GREEN)))
        self.L(3, swap(b, hl(c.lines[3], YELLOW)))
        self.L(4, swap(b, hl(c.lines[4], PURPLE)))
        self.L(5, FadeIn(r), show(r, 1, 2), swap(b, hl(r.lines[1], GREEN)))
        self.L(6, [show(r, 2, 6), swap(b, hl(VGroup(*c.lines[9:11]), RED))])


# ---------------------------------------------------------------- overloading
OV = ["template <ByteRange R>",
      "const char* which(const R&) { return \"ByteRange: one element at a time\"; }",
      " ",
      "template <ByteRange R>",
      "    requires std::ranges::contiguous_range<R>",
      "const char* which(const R&) { return \"ByteRange && contiguous: ...\"; }"]
OVO = ["$ ./overload    # first lines",
       "string        -> ByteRange && contiguous: data() and size()",
       "vector<uchar> -> ByteRange && contiguous: data() and size()",
       "list<char>    -> ByteRange: one element at a time"]


class Overloading(Sec):
    SID = "overloading"

    def body(self):
        t = title("Overloading on constraints")
        c = code(OV, 21, head="demo/overload.cpp (excerpt, second string shortened)")
        r = term(OVO, 21, head=ENV)
        sub = chip("ByteRange<R> && contiguous_range<R>  subsumes  ByteRange<R>: more constrained wins", YELLOW, 19)
        allg = VGroup(c, r, sub).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:6]), GREEN)
        self.L(1, Create(b))
        self.L(2, FadeIn(r), show(r, 1, 3), swap(b, hl(VGroup(*r.lines[1:3]), GREEN)))
        self.L(3, [show(r, 3, 4), swap(b, hl(r.lines[3], BLUE))])
        self.L(4, FadeIn(sub, shift=UP * 0.2))
        self.L(5, swap(b, hl(VGroup(*c.lines[3:6]), PURPLE)))


# ---------------------------------------------------------------- the ambiguity trap
AM = ["template <class R>",
      "    requires (sizeof(std::ranges::range_value_t<R>) == 1)",
      "int f(const R&) { return 1; }",
      " ",
      "template <class R>",
      "    requires (sizeof(std::ranges::range_value_t<R>) == 1)",
      "          && std::ranges::contiguous_range<R>",
      "int f(const R&) { return 2; }",
      " ",
      "int main() { return f(std::string(\"x\")); }"]
AMO = ["$ g++ -std=c++20 -c ambig.cpp     # shortened",
       "ambig.cpp:15:22: error: call of overloaded 'f(std::string)' is ambiguous",
       "ambig.cpp:9:5: note: candidate: 'int f(const R&) [with R = std::__cxx11::basic_string<char>]'",
       "ambig.cpp:13:5: note: candidate: 'int f(const R&) [with R = std::__cxx11::basic_string<char>]'"]


class Ambiguity(Sec):
    SID = "ambiguity"

    def body(self):
        t = title("The subsumption trap")
        c = code(AM, 21, head="demo/ambig.cpp (re-wrapped)")
        r = term(AMO, 20, head=ENV)
        rule = chip("atoms are identical only if they come from the same expression in the source", YELLOW, 19)
        fix = chip("fix: name the condition in a concept and use it in both places", GREEN, 20)
        allg = VGroup(c, r, rule, fix).arrange(DOWN, buff=0.25)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = VGroup(hl(c.lines[1], YELLOW), hl(c.lines[5], YELLOW))
        self.L(1, Create(b))
        self.L(2, FadeIn(r, shift=UP * 0.2))
        self.L(3, FadeIn(rule, shift=UP * 0.2))
        self.L(4, Indicate(b, color=RED))
        self.L(5, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- std::sort vs ranges::sort
S1 = ["$ g++ -std=c++20 -c -DWHICH=1 sort_bad.cpp   # std::sort(l.begin(), l.end())",
      "stl_algo.h: In instantiation of 'void std::__sort(...) [with ... = _List_iterator<int>; ...]':",
      "stl_algo.h:4861:18:   required from 'void std::sort(_RAIter, _RAIter) [...]'",
      "sort_bad.cpp:9:14:   required from here",
      "stl_algo.h:1948:50: error: no match for 'operator-' (operand types are",
      "  'std::_List_iterator<int>' and 'std::_List_iterator<int>')",
      " 1948 |                                 std::__lg(__last - __first) * 2,"]
S2 = ["$ g++ -std=c++20 -c -DWHICH=2 sort_bad.cpp   # std::ranges::sort(l)",
      "sort_bad.cpp:11:22: error: no match for call to",
      "  '(const std::ranges::__sort_fn) (std::__cxx11::list<int>&)'",
      "ranges_algo.h:1794:7: note: constraints not satisfied",
      "ranges_base.h:604:13:   required for the satisfaction of 'random_access_range<_Range>'",
      "  [with _Range = std::__cxx11::list<int, std::allocator<int> >&]"]


class Sort(Sec):
    SID = "sort"

    def body(self):
        t = title("std::sort vs std::ranges::sort on a list")
        a = term(S1, 20, head=ENV + "  # 24 lines; shortened, paths trimmed")
        b2 = term(S2, 20, head="# 30 lines; shortened, paths trimmed")
        allg = VGroup(a, b2).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        self.L(0, Indicate(t, color=BLUE))
        self.L(1, FadeIn(a, shift=UP * 0.2))
        b = hl(VGroup(*a.lines[4:6]), RED)
        self.L(2, Create(b))
        self.L(3, swap(b, hl(a.lines[6], RED)))
        self.L(4, FadeIn(b2, shift=UP * 0.2), swap(b, hl(VGroup(*b2.lines[4:6]), GREEN)))
        self.L(5, Indicate(a.lines[4], color=RED), Indicate(b2.lines[4], color=GREEN))
        self.L(6, swap(b, hl(VGroup(*b2.lines[1:6]), GREEN)))


# ---------------------------------------------------------------- limits
class Limits(Sec):
    SID = "limits"

    def body(self):
        t = title("What concepts do not do")
        self.add(t)
        items = rows([(YELLOW, "syntax only: 'satisfied' is checked, 'modeled' (the meaning) is not"),
                      (RED, "a bogus operator< satisfies totally_ordered, and still breaks a sort"),
                      (PURPLE, "the template body is not checked against its concept"),
                      (BLUE, "Rust: a generic body may only use what its trait bounds declare"),
                      (GREEN, "structural: any type with the operations satisfies; nobody declares it")], 22, 0.38)
        fit(items, t, buff=0.6)
        self.L(0, Indicate(t, color=BLUE))
        for i, it in enumerate(items):
            self.L(i + 1, FadeIn(it, shift=RIGHT * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = rows([(RED, "too loose (Byte accepts bool): static_assert passing and failing types"),
                      (YELLOW, "too tight: contiguous_range where input_range would do"),
                      (PURPLE, "the same condition written twice: ambiguous overloads"),
                      (BLUE, "a hand-made requires expression where a std concept exists"),
                      (GREEN, "concepts are compile time only: no run-time checks, no run-time cost")], 22, 0.38)
        fit(items, t, buff=0.6)
        self.L(0, Indicate(t, color=BLUE))
        for i, it in enumerate(items):
            self.L(i + 1, FadeIn(it, shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        self.add(t)
        items = rows([(RED, "unconstrained: accepts whatever compiles; errors from inside the body"),
                      (GREEN, "concept = named compile-time predicate; errors at the call site"),
                      (YELLOW, "requires expressions test code; more constrained overloads win"),
                      (PURPLE, "syntax, not meaning; the template body is not checked")], 22, 0.38)
        nxt = chip("next: C++ 20, variadic templates and fold expressions: a type-safe log()", BLUE, 22)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(allg, t, buff=0.6)
        self.L(0, Indicate(t, color=BLUE))
        for i, it in enumerate(items):
            self.L(i + 1, FadeIn(it, shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
