"""cpp20 scenes. Compiler and program output is copied from real runs of
demo/run.sh on a small VPS (Ubuntu 24.04, g++ 13.3, clang 18, libstdc++ 13);
the raw run is in demo/out/run.txt and full errors in demo/out/*.txt. Long
diagnostic lines are wrapped by hand, and the panel heads say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, chip, code, hl, term,
    title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, libstdc++ 13)"
CXX = "g++ -std=c++20 -O2 -Wall -Wextra"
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
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  20", 20, BLUE, weight="BOLD")
        big = T("Variadic templates", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        any_ = chip("any number of arguments, of any types", GREEN, 22)
        users = VGroup(*[chip(s, DIM, 20) for s in ("make_unique", "emplace_back", "std::tuple", "std::format")]).arrange(RIGHT, buff=0.25)
        parts = VGroup(*[chip(s, PURPLE, 20) for s in ("parameter packs", "expansion", "recursion", "fold expressions")]).arrange(RIGHT, buff=0.25)
        ex = T('tl::log("x = {}, name = {}", 42, "Ada");', 26, YELLOW, mono=True)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  clang 18  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, any_, users, parts, ex, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT, run_time=0.5))
        self.L(1, FadeIn(any_, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in users], lag_ratio=0.25, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in parts], lag_ratio=0.25, run_time=1.2))
        self.L(4, FadeIn(ex, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- printf
PF_C = ['std::printf("x = %d, name = %s\\n", "Ada", 42);   // swapped by mistake']
PF_O = [f"$ {CXX} printf_bad.cpp -o printf_bad",
        "printf_bad.cpp:5:23: warning: format ‘%d’ expects argument of type ‘int’,",
        "    but argument 2 has type ‘const char*’ [-Wformat=]",
        "printf_bad.cpp:5:34: warning: format ‘%s’ expects argument of type ‘char*’,",
        "    but argument 3 has type ‘int’ [-Wformat=]",
        "$ ./printf_bad; echo \"exit status $?\"",
        "Segmentation fault (core dumped)",
        "exit status 139"]


class Printf(Sec):
    SID = "printf"

    def body(self):
        t = title("printf: any count, but no types")
        c = code(PF_C, 22, head="demo/printf_bad.cpp")
        raw = chip("C varargs: raw bytes; only the format string says what they are", PURPLE, 20)
        tm = term(PF_O, 19, head=ENV + "  (long lines wrapped)")
        own = chip("your own varargs function: the compiler checks nothing", RED, 21)
        allg = VGroup(c, raw, tm, own).arrange(DOWN, buff=0.25)
        fit(allg, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(raw, shift=UP * 0.2))
        b = hl(c.lines[0], YELLOW)
        self.L(2, Create(b))
        self.L(3, FadeIn(tm), show(tm, 0, 5), swap(b, hl(VGroup(*tm.lines[1:5]), YELLOW)))
        self.L(4, show(tm, 5, 8), swap(b, hl(VGroup(*tm.lines[6:8]), RED)))
        self.L(5, FadeOut(b), FadeIn(own, shift=UP * 0.2))


# ---------------------------------------------------------------- goal
GOAL_C = ['tl::log("starting");',
          'tl::log("x = {}, name = {}", 42, "Ada");',
          'tl::log("user {} moved to {}", std::string("root"), Point{3, 4});',
          'tl::log("value {}", Secret{7});     // no operator<<: compile error',
          'tl::log("x = {}, y = {}", 1);       // 2 holes, 1 arg: compile error']


class Goal(Sec):
    SID = "goal"

    def body(self):
        t = title("What we want: a type-safe log")
        c = code(GOAL_C, 22, head="the goal (calls from demo/log.cpp, log_bad1.cpp, log_bad2.cpp)")
        need = chip("needs: packs + a fold + a consteval constructor + a concept", BLUE, 22)
        allg = VGroup(c, need).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.5)
        reveal(c, 0)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, show(c, 0, 2))
        self.L(2, show(c, 2, 3), Create(hl(c.lines[2], GREEN)))
        self.L(3, show(c, 3, 4))
        self.L(4, show(c, 4, 5))
        self.L(5, FadeIn(need, shift=UP * 0.2))


# ---------------------------------------------------------------- packs
PACK_C = ["template <class... Ts>          // template parameter pack: types",
          "void show(Ts&&... args) {       // function parameter pack: values",
          '    std::printf("%zu args: %s\\n", sizeof...(args), __PRETTY_FUNCTION__);',
          "}"]


class Packs(Sec):
    SID = "packs"

    def body(self):
        t = title("Parameter packs")
        c = code(PACK_C, 22, head="demo/basics.cpp")
        n1 = chip("not a list: no loop, no args[i]", RED, 22)
        n2 = chip("expand it: pattern ...", GREEN, 22)
        n3 = chip("sizeof...(args): how many, at compile time", BLUE, 22)
        allg = VGroup(c, n1, n2, n3).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0])
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[1], GREEN)))
        self.L(3, FadeOut(b), FadeIn(n1, shift=UP * 0.2))
        self.L(4, FadeIn(n2, shift=UP * 0.2))
        self.L(5, FadeIn(n3, shift=UP * 0.2), Create(hl(c.lines[2], BLUE)))


# ---------------------------------------------------------------- basics run
BAS_C = ["show();",
         "show(42);",
         'show(n, 3.5, "abc");       // int n = 7;',
         "show(s, 'x', nullptr);     // const std::string s = \"hi\";"]
BAS_O = [f"$ {CXX} basics.cpp -o basics && ./basics",
         "0 args: void show(Ts&& ...) [with Ts = {}]",
         "1 args: void show(Ts&& ...) [with Ts = {int}]",
         "3 args: void show(Ts&& ...) [with Ts = {int&, double, const char (&)[4]}]",
         "3 args: void show(Ts&& ...) [with Ts = {const std::__cxx11::basic_string<char,",
         "    std::char_traits<char>, std::allocator<char> >&, char, std::nullptr_t}]"]


class BasicsRun(Sec):
    SID = "basics_run"

    def body(self):
        t = title("What the compiler deduces")
        c = code(BAS_C, 21, head="demo/basics.cpp, main()")
        tm = term(BAS_O, 19, head=ENV + "  (last line wrapped)")
        fr = chip("lvalue n  ->  int&   (forwarding references, video 07)", YELLOW, 20)
        allg = VGroup(c, tm, fr).arrange(DOWN, buff=0.3)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[0]), hl(tm.lines[1]))
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 3), swap(b, VGroup(hl(c.lines[1]), hl(tm.lines[2]))))
        self.L(3, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[2]), hl(tm.lines[3]))))
        self.L(4, swap(b, hl(tm.lines[3], YELLOW)), FadeIn(fr, shift=UP * 0.2))
        self.L(5, show(tm, 4, 6), swap(b, VGroup(hl(c.lines[3]), hl(VGroup(*tm.lines[4:6])))))


# ---------------------------------------------------------------- expansion
EXP_C = ["add(sq(xs)...)          // add(sq(1), sq(2), sq(3))",
         "add(xs * 10 ...)        // add(1*10, 2*10, 3*10)",
         "add(sq(xs...))          // sq(1, 2, 3): ONE call, three arguments",
         "count(xs..., xs...)     // six arguments",
         "int arr[] = {xs...};    // {1, 2, 3}"]
EXP_O = ["$ ./expand          # xs = 1, 2, 3; first 4 lines",
         "add(sq(xs)...)   = 14   // add(sq(1), sq(2), sq(3))",
         "add(xs * 10 ...) = 60   // add(1*10, 2*10, 3*10)",
         "count(xs..., xs...) = 6",
         "arr has 3 elements, last 3"]


class Expand(Sec):
    SID = "expand"

    def body(self):
        t = title("Expansion: the pattern before the dots")
        c = code(EXP_C, 21, head="patterns (hand-written summary; lines 1, 2, 4, 5 run in demo/expand.cpp)")
        tm = term(EXP_O, 20, head=ENV)
        allg = VGroup(c, tm).arrange(DOWN, buff=0.35)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[0]), hl(tm.lines[1]))
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 3), swap(b, VGroup(hl(c.lines[1]), hl(tm.lines[2]))))
        self.L(3, swap(b, hl(c.lines[2], RED)))
        self.L(4, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[3]), hl(tm.lines[3]))))
        self.L(5, show(tm, 4, 5), swap(b, VGroup(hl(c.lines[4]), hl(tm.lines[4]))))


# ---------------------------------------------------------------- recursion
REC_C = ["void print() { std::cout << '\\n'; }          // base case: empty pack",
         " ",
         "template <class T, class... Rest>",
         "void print(const T& first, const Rest&... rest) {",
         "    std::cout << first;",
         "    if (sizeof...(rest) > 0) std::cout << \", \";",
         "    print(rest...);                          // one argument fewer",
         "}",
         " ",
         "print(1, 2.5, \"three\", 'c');"]
REC_O = [f"$ {CXX} recursive.cpp -o recursive && ./recursive",
         "1, 2.5, three, c"]


class Recursion(Sec):
    SID = "recursion"

    def body(self):
        t = title("Before C++17: peel one off, recurse")
        c = code(REC_C, 20, head="demo/recursive.cpp")
        tm = term(REC_O, 20, head=ENV)
        inst = chip("every step = one more instantiation", YELLOW, 21)
        allg = VGroup(c, tm, inst).arrange(DOWN, buff=0.3)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[2:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:7]))))
        self.L(3, swap(b, hl(c.lines[0], GREEN)))
        self.L(4, show(tm, 1, 2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(5, FadeOut(b), FadeIn(inst, shift=UP * 0.2))


# ---------------------------------------------------------------- recursion cost
NM_O = ["$ g++ -std=c++20 -O0 recursive.cpp -o recursive0",
        "$ nm -C recursive0 | grep ' print'          # addresses cut",
        "W void print<char [6], char>(char const (&) [6], char const&)",
        "W void print<char>(char const&)",
        "W void print<double, char [6], char>(double const&, char const (&) [6], char const&)",
        "W void print<int, double, char [6], char>(int const&, double const&,",
        "      char const (&) [6], char const&)",
        "T print()"]


class RecursionCost(Sec):
    SID = "recursion_cost"

    def body(self):
        t = title("What the recursion leaves behind")
        tm = term(NM_O, 19, head=ENV + "  (last template wrapped)")
        n1 = chip("one call: 4 instantiations + the base case", YELLOW, 21)
        n2 = chip("20 arguments = 20 functions (inlined at -O2, but compile time pays)", PURPLE, 20)
        n3 = chip("C++17: fold expressions", GREEN, 22)
        allg = VGroup(tm, n1, n2, n3).arrange(DOWN, buff=0.28)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(VGroup(*tm.lines[5:7], tm.lines[4], tm.lines[2], tm.lines[3]))
        self.L(1, Create(b))
        self.L(2, FadeIn(n1, shift=UP * 0.2))
        self.L(3, FadeIn(n2, shift=UP * 0.2))
        self.L(4, FadeOut(b), FadeIn(n3, shift=UP * 0.2))


# ---------------------------------------------------------------- folds
FORMS = [("(xs op ...)", "unary right", "x1 op (x2 op x3)", BLUE),
         ("(... op xs)", "unary left", "(x1 op x2) op x3", GREEN),
         ("(init op ... op xs)", "binary left", "((init op x1) op x2) op x3", YELLOW),
         ("(xs op ... op init)", "binary right", "x1 op (x2 op (x3 op init))", PURPLE)]


class Folds(Sec):
    SID = "folds"

    def body(self):
        t = title("C++17 fold expressions")
        one = chip("one expression over the whole pack, no recursion", GREEN, 22)
        paren = T("the parentheses are part of the syntax", 20, DIM)
        rws = VGroup()
        for f, name, mean, col in FORMS:
            r = VGroup(T(f, 24, col, mono=True), T(name, 22, FG), T(mean, 22, DIM, mono=True))
            r[0].move_to([-6.2 + r[0].width / 2, 0, 0])
            r[1].move_to([-1.0 + r[1].width / 2, 0, 0])
            r[2].move_to([1.8 + r[2].width / 2, 0, 0])
            rws.add(r)
        rws.arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ops = chip("op: + - * / % ^ & | << >> && || , == < = += ...", BLUE, 20)
        allg = VGroup(one, paren, rws, ops).arrange(DOWN, buff=0.35)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(one, shift=UP * 0.2))
        self.L(1, FadeIn(paren))
        self.L(2, FadeIn(rws[0], shift=RIGHT * 0.2))
        self.L(3, FadeIn(rws[1], shift=RIGHT * 0.2))
        self.L(4, FadeIn(rws[2], shift=RIGHT * 0.2), FadeIn(rws[3], shift=RIGHT * 0.2))
        self.L(5, FadeIn(ops, shift=UP * 0.2))


# ---------------------------------------------------------------- folds run
FOLD_C = ["template <class... Ts> auto sum(Ts... xs)  { return (xs + ...); }",
          "template <class... Ts> auto sum0(Ts... xs) { return (0 + ... + xs); }",
          "template <class... Ts> auto rsub(Ts... xs) { return (xs - ...); }",
          "template <class... Ts> auto lsub(Ts... xs) { return (... - xs); }"]
FOLD_O = [f"$ {CXX} folds.cpp -o folds && ./folds    # first 5 lines",
          "sum(1, 2, 3, 4)  = 10",
          "sum(1, 2.5)      = 3.5",
          "sum0()           = 0",
          "rsub(1, 2, 3)    = 2   // 1 - (2 - 3)",
          "lsub(1, 2, 3)    = -4  // (1 - 2) - 3"]


class FoldsRun(Sec):
    SID = "folds_run"

    def body(self):
        t = title("Folds, running")
        c = code(FOLD_C, 21, head="demo/folds.cpp (excerpt)")
        tm = term(FOLD_O, 21, head=ENV)
        dirn = chip("non-associative operator: choose the direction on purpose", YELLOW, 21)
        allg = VGroup(c, tm, dirn).arrange(DOWN, buff=0.3)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, [FadeIn(c, shift=UP * 0.2), FadeIn(tm)])
        b = VGroup(hl(c.lines[0]), hl(VGroup(*tm.lines[1:3])))
        self.L(1, show(tm, 1, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[1]), hl(tm.lines[3]))))
        self.L(3, show(tm, 4, 5), swap(b, VGroup(hl(c.lines[2], BLUE), hl(tm.lines[4], BLUE))))
        self.L(4, show(tm, 5, 6), swap(b, VGroup(hl(c.lines[3], GREEN), hl(tm.lines[5], GREEN))))
        self.L(5, FadeOut(b), FadeIn(dirn, shift=UP * 0.2))


# ---------------------------------------------------------------- empty packs
EMP_O = ["$ ./folds                                   # lines 6-8",
         "all() = 1, any() = 0",
         "all_same<int, int, int>  = 1",
         "all_same<int, int, long> = 0",
         f"$ {CXX} -c empty_bad.cpp       # return sum();",
         "empty_bad.cpp:2:58: error: fold of empty expansion over operator+"]
SAME_C = ["template <class T, class... Us>",
          "constexpr bool all_same = (std::is_same_v<T, Us> && ...);"]


class Empty(Sec):
    SID = "empty"

    def body(self):
        t = title("Empty packs")
        ok = VGroup(chip("&&  ->  true", GREEN, 22), chip("||  ->  false", GREEN, 22),
                    chip(",  ->  void()", GREEN, 22), chip("+ * ...  ->  error", RED, 22)).arrange(RIGHT, buff=0.3)
        tm = term(EMP_O, 20, head=ENV)
        tip = chip("may be empty? binary fold: (0 + ... + xs)", YELLOW, 21)
        c = code(SAME_C, 21, head="demo/folds.cpp: a fold over types")
        allg = VGroup(ok, tm, tip).arrange(DOWN, buff=0.3)
        fit(allg, t)
        room = tm.get_bottom()[1] - 0.25 - BOTTOM
        if c.height > room:
            c.scale_to_fit_height(room)
        c.next_to(tm, DOWN, buff=0.25).set_x(0)
        reveal(tm, 0)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in ok[:3]], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(tm), show(tm, 0, 2))
        self.L(3, FadeIn(ok[3], shift=UP * 0.2), show(tm, 4, 6), Create(hl(tm.lines[5], RED)))
        self.L(4, FadeIn(tip, shift=UP * 0.2))
        self.L(5, [FadeOut(tip), FadeIn(c)], show(tm, 2, 4))


# ---------------------------------------------------------------- comma fold
COM_C = ["template <class... Ts>",
         "void print_all(const Ts&... xs) {",
         "    ((std::cout << xs << ' '), ...);                // comma fold",
         "    std::cout << '\\n';",
         "}",
         "template <class... Ts>",
         "void print_sep(const Ts&... xs) {",
         "    int i = 0;",
         "    ((std::cout << (i++ ? \", \" : \"\") << xs), ...);",
         "    std::cout << '\\n';",
         "}"]
COM_O = ["$ ./folds          # last 2 lines: print_all / print_sep(1, \"two\", 3.0, 'c')",
         "1 two 3 c ",
         "1, two, 3, c"]


class Comma(Sec):
    SID = "comma"

    def body(self):
        t = title("The comma fold: a loop over the pack")
        c = code(COM_C, 20, head="demo/folds.cpp (excerpt)")
        tm = term(COM_O, 20, head=ENV)
        n1 = chip("one function, no recursion", GREEN, 21)
        n2 = chip("evaluated strictly left to right", YELLOW, 21)
        notes = VGroup(n1, n2).arrange(RIGHT, buff=0.4)
        allg = VGroup(c, tm, notes).arrange(DOWN, buff=0.3)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[2]), hl(tm.lines[1]))
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 3), swap(b, VGroup(hl(VGroup(*c.lines[7:9])), hl(tm.lines[2]))))
        self.L(3, FadeOut(b), FadeIn(n1, shift=UP * 0.2))
        self.L(4, FadeIn(n2, shift=UP * 0.2))


# ---------------------------------------------------------------- order
ORD_C = ['int say(int x) { std::printf("%d ", x); return x; }',
         "consume(say(xs)...);          // function arguments",
         "(say(xs), ...);               // comma fold",
         "int seq[] = {say(xs)...};     // braced init list"]
ORD_G = ["$ ./expand          # g++ 13.3, last 3 lines",
         "function arguments: 3 2 1",
         "comma fold:         1 2 3",
         "braced init list:   1 2 3"]
ORD_L = ["$ clang++ -std=c++20 -O2 expand.cpp -o expand_clang && ./expand_clang | tail -3",
         "function arguments: 1 2 3",
         "comma fold:         1 2 3",
         "braced init list:   1 2 3"]


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("A trap: the order of evaluation")
        c = code(ORD_C, 20, head="demo/expand.cpp, order(1, 2, 3) (excerpt)")
        g = term(ORD_G, 20, head=ENV)
        lc = term(ORD_L, 20, head="bash  (small VPS: Ubuntu 24.04, clang 18)")
        terms = VGroup(g, lc).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        un = chip("function argument order: unspecified", RED, 21)
        rule = chip("side effects in order? a comma fold, never a function call", GREEN, 21)
        allg = VGroup(c, terms, un).arrange(DOWN, buff=0.3)
        fit(allg, t)
        rule.move_to(un)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:4]))
        self.L(1, Create(b))
        bg = hl(g.lines[1], RED)
        self.L(2, FadeOut(b), FadeIn(g, shift=UP * 0.2), Create(bg))
        bl = hl(lc.lines[1], BLUE)
        self.L(3, FadeIn(lc, shift=UP * 0.2), Create(bl))
        self.L(4, FadeIn(un, shift=UP * 0.2))
        self.L(5, [FadeOut(bg), FadeOut(bl)],
               [Create(hl(VGroup(*g.lines[2:4]), GREEN)), Create(hl(VGroup(*lc.lines[2:4]), GREEN))])
        self.L(6, [FadeOut(un), FadeIn(rule)])


# ---------------------------------------------------------------- log: fmt
FMT_C = ["consteval std::size_t count_holes(std::string_view s);   // counts {}",
         " ",
         "template <class... Ts>",
         "struct fmt {",
         "    std::string_view s;",
         "    consteval fmt(const char* str) : s(str) {",
         "        if (count_holes(s) != sizeof...(Ts))",
         "            throw \"log: number of {} does not match number of arguments\";",
         "    }",
         "};"]


class LogFmt(Sec):
    SID = "log_fmt"

    def body(self):
        t = title("log, part 1: a format string checked at compile time")
        c = code(FMT_C, 21, head="demo/log.hpp, lines 11-26 (count_holes body omitted)")
        n = chip("std::format uses the same trick", BLUE, 21)
        allg = VGroup(c, n).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[2:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[5], PURPLE)))
        self.L(3, swap(b, VGroup(hl(c.lines[6], YELLOW), hl(c.lines[0], YELLOW))))
        self.L(4, swap(b, hl(c.lines[7], RED)))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- log: signature
SIG_C = ["template <class T>",
         "concept Printable = requires(std::ostream& os, const T& v) { os << v; };",
         " ",
         "template <Printable... Ts>",
         "void log(fmt<std::type_identity_t<Ts>...> f, const Ts&... args);"]
SIG_O = ["$ grep -n 'using format_string =' /usr/include/c++/13/format",
         "130:    using format_string = basic_format_string<char, type_identity_t<_Args>...>;"]


class LogSig(Sec):
    SID = "log_sig"

    def body(self):
        t = title("log, part 2: the signature")
        c = code(SIG_C, 21, head="demo/log.hpp, lines 28-32 (declaration only)")
        n1 = chip("type_identity_t: Ts is NOT deduced from the string literal", YELLOW, 20)
        n2 = chip("Ts comes from the arguments; the literal converts through the consteval constructor", GREEN, 19)
        tm = term(SIG_O, 19, head=ENV)
        allg = VGroup(c, n1, n2, tm).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[4], YELLOW)))
        self.L(3, FadeIn(n1, shift=UP * 0.2))
        self.L(4, FadeIn(n2, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(tm, shift=UP * 0.2))


# ---------------------------------------------------------------- log: body
BODY_C = ["template <Printable... Ts>",
          "void log(fmt<std::type_identity_t<Ts>...> f, const Ts&... args) {",
          "    std::size_t pos = 0;",
          "    [[maybe_unused]] auto one = [&](const auto& a) {",
          "        std::size_t hole = f.s.find(\"{}\", pos);",
          "        std::cout << f.s.substr(pos, hole - pos) << a;",
          "        pos = hole + 2;",
          "    };",
          "    (one(args), ...);                     // fold over the comma operator",
          "    std::cout << f.s.substr(pos) << '\\n';",
          "}"]


class LogBody(Sec):
    SID = "log_body"

    def body(self):
        t = title("log, part 3: the body")
        c = code(BODY_C, 20, head="demo/log.hpp, lines 30-40")
        w = term(["log.hpp:33:10: warning: variable ‘one’ set but not used [-Wunused-but-set-variable]"],
                 18, head="g++ 13.3, log(\"starting\") with Ts = {}, before [[maybe_unused]] was added")
        n = chip("about a dozen lines: no recursion, no varargs", GREEN, 21)
        allg = VGroup(c, w).arrange(DOWN, buff=0.3)
        fit(allg, t)
        n.move_to(w)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:8]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[8], GREEN)))
        self.L(3, swap(b, hl(c.lines[9])))
        self.L(4, swap(b, hl(c.lines[3], YELLOW)), FadeIn(w, shift=UP * 0.2))
        self.L(5, FadeOut(b), [FadeOut(w), FadeIn(n)])


# ---------------------------------------------------------------- log: run
MAIN_C = ['tl::log("starting");',
          'tl::log("x = {}, name = {}", 42, "Ada");',
          "tl::log(\"pi is about {}, and {} is a char\", 3.14159, 'c');",
          'tl::log("user {} moved to {}", std::string("root"), Point{3, 4});']
RUN_O = [f"$ {CXX} log.cpp -o log && ./log",
         "starting",
         "x = 42, name = Ada",
         "pi is about 3.14159, and c is a char",
         "user root moved to (3, 4)"]
NMLOG = ["$ g++ -std=c++20 -O0 log.cpp -o log0 && nm -C log0 | grep ' tl::log<' | grep -v lambda",
         "#   (addresses cut; std::string and fmt<...> abbreviated)",
         "W void tl::log<double, char>(fmt<...>, double const&, char const&)",
         "W void tl::log<>(tl::fmt<>)",
         "W void tl::log<int, char [4]>(fmt<...>, int const&, char const (&) [4])",
         "W void tl::log<std::string, Point>(fmt<...>, std::string const&, Point const&)",
         "$ grep -c 'tl::log<.*lambda'          # lambda instances",
         "6"]


class LogRun(Sec):
    SID = "log_run"

    def body(self):
        t = title("log, running")
        c = code(MAIN_C, 21, head="demo/log.cpp, main()")
        tm = term(RUN_O, 21, head=ENV)
        nm = term(NMLOG, 19, head=ENV)
        allg = VGroup(c, tm, nm).arrange(DOWN, buff=0.3)
        fit(allg, t)
        reveal(tm, 1)
        reveal(nm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        self.L(1, show(tm, 1, 4))
        b = VGroup(hl(c.lines[3], GREEN), hl(tm.lines[4], GREEN))
        self.L(2, show(tm, 4, 5), Create(b))
        self.L(3, FadeOut(b), FadeIn(nm), show(nm, 0, 2))
        self.L(4, show(nm, 2, 6), Create(hl(VGroup(*nm.lines[2:6]), YELLOW)))
        self.L(5, show(nm, 6, 8))


# ---------------------------------------------------------------- log: errors
E1 = [f"$ {CXX} -c log_bad1.cpp     # tl::log(\"x = {{}}, y = {{}}\", 1);",
      "log_bad1.cpp:5:12:   in ‘constexpr’ expansion of",
      "      ‘tl::fmt<int>(((const char*)\"x = {}, y = {}\"))’",
      "log.hpp:23:13: error: expression ‘<throw-expression>’ is not a constant expression",
      "   23 |   throw \"log: number of {} does not match number of arguments\";"]
E2 = [f"$ {CXX} -c log_bad2.cpp     # tl::log(\"value {{}}\", Secret{{7}});",
      "log_bad2.cpp:7:12: error: no matching function for call to ‘log(const char [9], Secret)’",
      "log.hpp:31:6: note:   template argument deduction/substitution failed:",
      "log.hpp:31:6: note: constraints not satisfied",
      "log.hpp:30:24: note: the expression ‘(... && Printable<Ts>) [with Ts = {Secret}]’",
      "      evaluated to ‘false’"]


class LogErrors(Sec):
    SID = "log_errors"

    def body(self):
        t = title("log, misused: compile errors, not crashes")
        e1 = term(E1, 18, head=ENV + "  (wrapped, shortened; full text in demo/out/log_bad1.txt)")
        e2 = term(E2, 18, head=ENV + "  (wrapped, shortened; full text in demo/out/log_bad2.txt)")
        allg = VGroup(e1, e2).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(e1, 1)
        reveal(e2, 1)
        self.add(t)
        self.L(0, FadeIn(e1, shift=UP * 0.2))
        b = hl(VGroup(*e1.lines[1:4]), RED)
        self.L(1, show(e1, 1, 5), Create(b))
        self.L(2, swap(b, hl(e1.lines[4], YELLOW)))
        self.L(3, FadeIn(e2, shift=UP * 0.2), FadeOut(b))
        b2 = hl(VGroup(*e2.lines[4:6]), YELLOW)
        self.L(4, show(e2, 1, 6), Create(b2))
        self.L(5, Indicate(e2.lines[4], color=GREEN))


# ---------------------------------------------------------------- std::format
FB_C = ['auto s = std::format("x = {}, y = {}", 1);']
FB_O = [f"$ {CXX} -c format_bad.cpp       # error lines only",
        "format_bad.cpp:5:25:   in ‘constexpr’ expansion of",
        "      ‘std::basic_format_string<char, int>(\"x = {}, y = {}\")’",
        "/usr/include/c++/13/format:232:56: error: call to non-‘constexpr’ function",
        "      ‘void std::__format::__invalid_arg_id_in_format_string()’"]
LIB_C = ["consteval",
         "basic_format_string<_CharT, _Args...>::",
         "basic_format_string(const _Tp& __s)",
         ": _M_str(__s)",
         "{",
         "  __format::_Checking_scanner<_CharT, remove_cvref_t<_Args>...>",
         "    __scanner(_M_str);",
         "  __scanner._M_scan();",
         "}"]


class StdFormat(Sec):
    SID = "std_format"

    def body(self):
        t = title("std::format does the same")
        c = code(FB_C, 21, head="demo/format_bad.cpp")
        tm = term(FB_O, 18, head=ENV + "  (wrapped)")
        lib = code(LIB_C, 18, head="/usr/include/c++/13/format, lines 3744-3752")
        use = chip("real code: std::format, or C++23 std::print where your library has it", GREEN, 20)
        left = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        allg = VGroup(left, lib, use).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(tm, shift=UP * 0.2))
        self.L(2, FadeIn(lib, shift=UP * 0.2), Create(hl(lib.lines[0], PURPLE)))
        self.L(3, Create(hl(lib.lines[5], YELLOW)))
        self.L(4, FadeIn(use, shift=UP * 0.2))


# ---------------------------------------------------------------- stdlib
STD_C = ["// bits/unique_ptr.h, line 1069",
         "make_unique(_Args&&... __args)",
         "{ return unique_ptr<_Tp>(new _Tp(std::forward<_Args>(__args)...)); }",
         " ",
         "// bits/vector.tcc, lines 112-123 (excerpt)",
         "emplace_back(_Args&&... __args)",
         "  ...     std::forward<_Args>(__args)...);",
         "  ... _M_realloc_insert(end(), std::forward<_Args>(__args)...);"]


class Stdlib(Sec):
    SID = "stdlib"

    def body(self):
        t = title("Packs in the standard library")
        c = code(STD_C, 21, head="libstdc++ 13 (/usr/include/c++/13)")
        lock = chip("one pattern, two packs: _Args and __args walked in lockstep", YELLOW, 20)
        more = VGroup(*[chip(s, DIM, 19) for s in ("std::tuple<Ts...>", "std::variant<Ts...>",
                                                     "std::function<R(Args...)>", "std::thread(f, args...)")]).arrange(RIGHT, buff=0.2)
        allg = VGroup(c, lock, more).arrange(DOWN, buff=0.35)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:3]), GREEN)
        self.L(1, Create(b))
        self.L(2, FadeIn(lock, shift=UP * 0.2), Indicate(c.lines[2], color=YELLOW))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:8]), BLUE)))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in more], lag_ratio=0.25, run_time=1.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = rows([(RED, "forgot the dots: 'parameter packs not expanded with ...'"),
                      (RED, "recursion where a fold would do: one instantiation per step"),
                      (RED, "(xs + ...) on a pack that can be empty: use (0 + ... + xs)"),
                      (RED, "f(g(xs)...) for ordered side effects: use a comma fold"),
                      (RED, "args[i]: no pack indexing before C++26; use a fold or a tuple")], 23, buff=0.4)
        src = T("message from g++ 13.3 on demo/noexpand_bad.cpp", 16, DIM)
        allg = VGroup(items, src).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.6)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(items[0], shift=RIGHT * 0.2), FadeIn(src))
        for k in range(1, 5):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = rows([(BLUE, "class... Ts: a pack of types; Ts... args: a pack of values; sizeof... counts"),
                      (GREEN, "pattern... repeats the pattern; where the dots go decides what repeats"),
                      (YELLOW, "C++17 folds replace recursion; only &&, || and , allow an empty pack"),
                      (RED, "function arguments: no order; comma folds and braced lists: left to right"),
                      (PURPLE, "consteval constructor + type_identity_t: format checked at compile time")], 22, buff=0.38)
        nxt = chip("next in C++: how exceptions work", GREEN, 24)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.55)
        fit(allg, t, buff=0.5)
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
