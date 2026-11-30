"""cpp07 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, libstdc++ 13). Long compiler lines are
shortened or wrapped and the panel says so. libstdc++ excerpts: tabs -> spaces."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, libstdc++ 13)"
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


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  07", 20, BLUE, weight="BOLD")
        big = T("Perfect forwarding", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.2)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        flow = VGroup(box("caller", 2.0, 0.8, BLUE, size=22), box("wrapper", 2.2, 0.8, YELLOW, size=22),
                      box("constructor", 2.6, 0.8, GREEN, size=22)).arrange(RIGHT, buff=1.0)
        flow.next_to(bar, DOWN, buff=0.45)
        a1, a2 = arrow(flow[0], flow[1]), arrow(flow[1], flow[2])
        self.L(1, FadeIn(flow), GrowArrow(a1), GrowArrow(a2))
        same = T("copies stay copies, moves stay moves", 26, YELLOW).next_to(flow, DOWN, buff=0.35)
        self.L(2, FadeIn(same, shift=UP * 0.2))
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "T&&", "reference collapsing", "std::forward", "make_logged", "emplace_back", "4 mistakes")])
        topics.arrange(RIGHT, buff=0.2).next_to(same, DOWN, buff=0.35)
        fit(topics)
        topics.next_to(same, DOWN, buff=0.35)
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics[:4]], lag_ratio=0.25, run_time=1.4))
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  libstdc++  ·  all output is real", 20, GREEN)
        env.next_to(topics, DOWN, buff=0.3)
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics[4:]], lag_ratio=0.3, run_time=1.0), FadeIn(env))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("The problem: pass arguments through")
        goal = code(["template <class T, class... Args>",
                     "std::unique_ptr<T> make_logged(/* ??? */ args) {",
                     '    log("constructing");',
                     "    return std::unique_ptr<T>(new T(/* args, unchanged */));",
                     "}"], 20, head="the goal (hand-written)")
        like = chip("std::make_unique and emplace_back do exactly this", BLUE, 20)
        lv = VGroup(T("lvalue in", 22, YELLOW), T("->  T copies it", 22, FG)).arrange(RIGHT, buff=0.25)
        rv = VGroup(T("rvalue in", 22, GREEN), T("->  T can move from it", 22, FG)).arrange(RIGHT, buff=0.25)
        io = VGroup(lv, rv).arrange(RIGHT, buff=1.0)
        tries = VGroup(*[VGroup(T(a, 20, FG, mono=True), T(b, 20, RED)).arrange(RIGHT, buff=0.3) for a, b in (
            ("Args args       ", "by value: an extra move"),
            ("const Args& args", "cannot move from it"),
            ("Args& args      ", "cannot bind a temporary"))]).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        ov = chip("overload const& + && for each: 2^N overloads for N parameters", RED, 20)
        fit(VGroup(goal, like, io, tries, ov).arrange(DOWN, buff=0.28), t)
        self.add(t)
        self.L(0, FadeIn(goal, shift=UP * 0.2))
        self.L(1, FadeIn(like, shift=UP * 0.2))
        self.L(2, FadeIn(lv, shift=UP * 0.2))
        self.L(3, FadeIn(rv, shift=UP * 0.2))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in tries], lag_ratio=0.4, run_time=1.5))
        self.L(5, FadeIn(ov, shift=UP * 0.2))


# ---------------------------------------------------------------- forwarding reference
class FwdRef(Sec):
    SID = "fwd_ref"

    def body(self):
        t = title("Forwarding references")
        c = code(["template <class T>",
                  "void f(T&& x);          // forwarding reference",
                  " ",
                  "f(a);                   // lvalue: OK",
                  "f(std::string(\"tmp\"));  // rvalue: OK",
                  "f(ca);                  // const lvalue: OK",
                  " ",
                  "auto&& r = anything;    // also a forwarding reference"], 21, head="example (hand-written)")
        reveal(c, 3)
        names = VGroup(chip("Meyers: \"universal reference\"", DIM, 20),
                       chip("C++17 standard: \"forwarding reference\"", BLUE, 20)).arrange(RIGHT, buff=0.3)
        rule = VGroup(chip("exactly  T&&", YELLOW, 22), chip("T deduced for this call", YELLOW, 22)).arrange(RIGHT, buff=0.3)
        fit(VGroup(c, names, rule).arrange(DOWN, buff=0.3), t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:2]), YELLOW)
        self.L(1, Create(b))
        self.L(2, show(c, 3, 6))
        self.L(3, FadeIn(names, shift=UP * 0.2))
        self.L(4, FadeIn(rule, shift=UP * 0.2))
        self.L(5, show(c, 7, 8), swap(b, hl(c.lines[7], YELLOW)))


# ---------------------------------------------------------------- deduction
COL_SRC = ["template <class T>",
           "void show(T&&) { std::puts(__PRETTY_FUNCTION__); }",
           " ",
           "show(a);              // lvalue int",
           "show(c);              // lvalue const int",
           "show(3);              // prvalue",
           "show(std::move(a));   // xvalue"]
COL_OUT = ["$ g++ -std=c++20 -O2 -Wall collapse.cpp -o collapse && ./collapse",
           "void show(T&&) [with T = int&]",
           "void show(T&&) [with T = const int&]",
           "void show(T&&) [with T = int]",
           "void show(T&&) [with T = int]",
           "all four collapsing rules hold"]


class Deduction(Sec):
    SID = "deduction"

    def body(self):
        t = title("What T becomes")
        c = code(COL_SRC, 20, head="demo/collapse.cpp (excerpt)")
        tm = term(COL_OUT[:5], 20, head=ENV)
        sm = chip("lvalue -> T is a reference;  rvalue -> T is a plain type", PURPLE, 22)
        fit(VGroup(c, tm, sm).arrange(DOWN, buff=0.3), t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        pairs = [(3, 1, YELLOW), (4, 2, YELLOW), (5, 3, GREEN), (6, 4, GREEN)]
        b = None
        for k, (ci, ti, col) in enumerate(pairs, start=1):
            nb = VGroup(hl(c.lines[ci], col), hl(tm.lines[ti], col))
            if b is None:
                b = nb
                self.L(k, show(tm, ti, ti + 1), Create(b))
            else:
                self.L(k, show(tm, ti, ti + 1), swap(b, nb))
        self.L(5, FadeOut(b), FadeIn(sm, shift=UP * 0.2))


# ---------------------------------------------------------------- collapsing
class Collapsing(Sec):
    SID = "collapsing"

    def body(self):
        t = title("Reference collapsing")
        q = T("T = int&   so   T&&  =  int& &&  ?", 30, YELLOW, mono=True)
        rows = VGroup(*[VGroup(T(a, 26, FG, mono=True), T("->", 26, DIM, mono=True), T(r, 26, col, mono=True)).arrange(RIGHT, buff=0.4)
                        for a, r, col in (("&  & ", "& ", YELLOW), ("&  &&", "& ", YELLOW), ("&& & ", "& ", YELLOW), ("&& &&", "&&", GREEN))])
        rows.arrange(DOWN, buff=0.15)
        c = code(["using L = int&;",
                  "using R = int&&;",
                  "static_assert(std::is_same_v<L&,  int&>);    // &  &  -> &",
                  "static_assert(std::is_same_v<L&&, int&>);    // &  && -> &",
                  "static_assert(std::is_same_v<R&,  int&>);    // && &  -> &",
                  "static_assert(std::is_same_v<R&&, int&&>);   // && && -> &&"], 18, head="demo/collapse.cpp (excerpt): compiles")
        res = VGroup(chip("lvalue arg: x is int&", YELLOW, 20), chip("rvalue arg: x is int&&", GREEN, 20)).arrange(RIGHT, buff=0.4)
        mid = VGroup(rows, c).arrange(RIGHT, buff=0.6)
        fit(VGroup(q, mid, res).arrange(DOWN, buff=0.35), t)
        self.add(t)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        self.L(1, FadeIn(c, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(r) for r in rows[:3]], lag_ratio=0.3, run_time=1.2))
        self.L(3, FadeIn(rows[3]), Indicate(rows[3], color=GREEN))
        b = hl(VGroup(*c.lines[2:6]), GREEN)
        self.L(4, Create(b))
        self.L(5, FadeOut(b), FadeIn(res, shift=UP * 0.2))


# ---------------------------------------------------------------- named lvalue
class NamedLvalue(Sec):
    SID = "named_lvalue"

    def body(self):
        t = title("Inside the function, x is an lvalue")
        c = code(["template <class T>",
                  "void wrapper(T&& x) {",
                  "    log(x);          // first use",
                  "    take(x);         // x has a name: lvalue, so take() copies",
                  "}"], 22, head="example (hand-written)")
        tv = VGroup(VGroup(T("type of x", 22, DIM), T("int&&", 28, GREEN, mono=True)).arrange(DOWN, buff=0.1),
                    VGroup(T("value category of  x", 22, DIM), T("lvalue", 28, YELLOW, mono=True)).arrange(DOWN, buff=0.1)
                    ).arrange(RIGHT, buff=1.5)
        why = chip("on purpose: a first use must not empty x for the second", BLUE, 20)
        need = chip("needed: restore rvalue-ness, only if it was an rvalue = std::forward", PURPLE, 20)
        fit(VGroup(c, tv, why, need).arrange(DOWN, buff=0.32), t)
        self.add(t)
        b = hl(c.lines[1])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(tv[1], shift=UP * 0.2))
        self.L(2, FadeIn(tv[0], shift=UP * 0.2))
        self.L(3, swap(b, hl(VGroup(*c.lines[2:4]), BLUE)), FadeIn(why))
        self.L(4, swap(b, hl(c.lines[3], RED)))
        self.L(5, FadeIn(need, shift=UP * 0.2))


# ---------------------------------------------------------------- forward demo
FW_SRC = ["void take(Tracer t) { (void)t; }    // by value: we see a copy or a move",
          "template <class T> void no_forward(T&& x)   { take(x); }",
          "template <class T> void with_forward(T&& x) { take(std::forward<T>(x)); }",
          "template <class T> void always_move(T&& x)  { take(std::move(x)); }"]
FW_OUT = ["$ ./forward",
          "  ctor(a)",
          "no_forward(a):",
          "  copy(a)",
          'no_forward(Tracer("t1")):',
          "  ctor(t1)",
          "  copy(t1)",
          "with_forward(a):",
          "  copy(a)",
          'with_forward(Tracer("t2")):',
          "  ctor(t2)",
          "  move(t2)",
          "always_move(a):",
          "  move(a)",
          'a.name is now ""']


class ForwardDemo(Sec):
    SID = "forward_demo"

    def body(self):
        t = title("Three wrappers")
        c = code(FW_SRC, 18, head="demo/forward.cpp (excerpt, templates joined onto one line)")
        a = term(FW_OUT[:7], 18, head=ENV)
        b_ = term(["$ ./forward   (continued)"] + FW_OUT[7:], 18, head=" ")
        low = VGroup(a, b_).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        fit(VGroup(c, low).arrange(DOWN, buff=0.3), t)
        reveal(a, 1)
        reveal(b_, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(a), FadeIn(b_), show(a, 1, 2))
        h = VGroup(hl(c.lines[1], RED), hl(VGroup(*a.lines[2:7]), RED))
        self.L(1, show(a, 2, 7), Create(h))
        self.L(2, show(b_, 1, 6), swap(h, VGroup(hl(c.lines[2], GREEN), hl(VGroup(*b_.lines[1:6]), GREEN))))
        self.L(3, Indicate(b_.lines[5], color=GREEN))
        self.L(4, show(b_, 6, 8), swap(h, VGroup(hl(c.lines[3], RED), hl(VGroup(*b_.lines[6:8]), RED))))
        self.L(5, show(b_, 8, 9), swap(h, hl(b_.lines[8], RED)))


# ---------------------------------------------------------------- forward impl
class ForwardImpl(Sec):
    SID = "forward_impl"

    def body(self):
        t = title("std::forward is one static_cast")
        c = code(["  template<typename _Tp>",
                  "    _GLIBCXX_NODISCARD",
                  "    constexpr _Tp&&",
                  "    forward(typename std::remove_reference<_Tp>::type& __t) noexcept",
                  "    { return static_cast<_Tp&&>(__t); }"], 20,
                 head="/usr/include/c++/13/bits/move.h:68 (template line from the line above)")
        l1 = VGroup(T("T = int&", 24, YELLOW, mono=True), T("static_cast<int& &&>  =  static_cast<int&>", 24, FG, mono=True),
                    T("lvalue", 24, YELLOW)).arrange(RIGHT, buff=0.4)
        l2 = VGroup(T("T = int ", 24, GREEN, mono=True), T("static_cast<int&&>                       ", 24, FG, mono=True),
                    T("rvalue", 24, GREEN)).arrange(RIGHT, buff=0.4)
        rows = VGroup(l1, l2).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        must = chip("write std::forward<T>(x): T cannot be deduced here, on purpose", RED, 20)
        info = chip("the caller's value category lives only in T", PURPLE, 20)
        fit(VGroup(c, rows, must, info).arrange(DOWN, buff=0.32), t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[4], YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeIn(l1, shift=UP * 0.2))
        self.L(3, FadeIn(l2, shift=UP * 0.2))
        self.L(4, swap(b, hl(c.lines[3], RED)), FadeIn(must))
        self.L(5, FadeOut(b), FadeIn(info, shift=UP * 0.2))


# ---------------------------------------------------------------- move vs forward
class MoveVsForward(Sec):
    SID = "move_vs_forward"

    def body(self):
        t = title("std::move vs std::forward")
        mv = VGroup(T("std::move(x)", 30, BLUE, mono=True), T("always an rvalue", 22, FG),
                    T("on what you own and are done with:\nT&& parameters (T fixed), locals", 20, DIM)).arrange(DOWN, buff=0.15)
        fw = VGroup(T("std::forward<T>(x)", 30, GREEN, mono=True), T("rvalue only if it was one", 22, FG),
                    T("on forwarding references:\nT&& with T deduced, auto&&", 20, DIM)).arrange(DOWN, buff=0.15)
        cols = VGroup(mv, fw).arrange(RIGHT, buff=1.4, aligned_edge=UP)
        w1 = chip("move on a forwarding reference: steals from lvalues", RED, 20)
        w2 = chip("forward on a plain rvalue reference: works, misleads the reader", YELLOW, 20)
        fit(VGroup(cols, w1, w2).arrange(DOWN, buff=0.35), t)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(mv, shift=UP * 0.2))
        self.L(2, FadeIn(fw, shift=UP * 0.2))
        self.L(3, FadeIn(w1, shift=UP * 0.2))
        self.L(4, FadeIn(w2, shift=UP * 0.2))


# ---------------------------------------------------------------- variadic
ML_SRC = ["template <class T, class... Args>",
          "std::unique_ptr<T> make_logged(Args&&... args) {",
          '    std::printf("%s\\n", __PRETTY_FUNCTION__);',
          "    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));",
          "}"]


class Variadic(Sec):
    SID = "variadic"

    def body(self):
        t = title("make_logged: variadic forwarding")
        c = code(ML_SRC, 22, head="demo/make_logged.cpp")
        exp = VGroup(T("std::forward<Args>(args)...   expands to", 22, DIM),
                     T("std::forward<A1>(a1), std::forward<A2>(a2), ...", 24, YELLOW, mono=True)).arrange(DOWN, buff=0.15)
        mu = chip("= std::make_unique, plus one log line", GREEN, 22)
        fit(VGroup(c, exp, mu).arrange(DOWN, buff=0.4), t)
        self.add(t)
        b = hl(c.lines[0])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(c.lines[1], YELLOW)))
        self.L(2, Indicate(c.lines[1], color=YELLOW))
        self.L(3, swap(b, hl(VGroup(*c.lines[2:4]), GREEN)))
        self.L(4, FadeIn(exp, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(mu, shift=UP * 0.2))


# ---------------------------------------------------------------- make_logged run
OR_SRC = ["struct Order {",
          "    Tracer customer;",
          "    std::vector<int> items;",
          "    Order(Tracer c, std::vector<int> i) : customer(std::move(c)), items(std::move(i)) {...}",
          "};",
          "auto a = make_logged<Order>(ada, v);                                    // lvalues",
          'auto b = make_logged<Order>(Tracer("linus"), std::vector<int>{7, 7, 2, 9});  // rvalues',
          'auto t = make_logged<Tracer>("direct");                                 // const char[7]']
ML_OUT = ["$ ./make_logged      # std::vector<int, std::allocator<int> > shortened to vector<int>",
          "  ctor(ada)",
          "... make_logged(Args&& ...) [with T = Order; Args = {Tracer&, vector<int>&}]",
          "  copy(ada)",
          "  move(ada)",
          "  Order(ada, 2 items)",
          "  ctor(linus)",
          "... make_logged(Args&& ...) [with T = Order; Args = {Tracer, vector<int>}]",
          "  move(linus)",
          "  move(linus)",
          "  Order(linus, 4 items)",
          "... make_logged(Args&& ...) [with T = Tracer; Args = {const char (&)[7]}]",
          "  ctor(direct)"]


class LoggedRun(Sec):
    SID = "logged_run"

    def body(self):
        t = title("make_logged, live")
        c = code(OR_SRC, 16, head="demo/make_logged.cpp (excerpt)")
        tm = term(ML_OUT, 16, head=ENV + "  (std::unique_ptr<_Tp> shortened to ...)")
        fit(VGroup(c, tm).arrange(DOWN, buff=0.22), t, buff=0.2)
        reveal(tm, 1)
        self.add(t)
        b = hl(c.lines[3])
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(1, show(tm, 1, 3), swap(b, VGroup(hl(c.lines[5], YELLOW), hl(tm.lines[2], YELLOW))))
        self.L(2, show(tm, 3, 6), swap(b, hl(VGroup(*tm.lines[3:5]), YELLOW)))
        self.L(3, show(tm, 6, 8), swap(b, VGroup(hl(c.lines[6], GREEN), hl(tm.lines[7], GREEN))))
        self.L(4, show(tm, 8, 11), swap(b, hl(VGroup(*tm.lines[8:10]), GREEN)))
        self.L(5, show(tm, 11, 13), swap(b, VGroup(hl(c.lines[7], BLUE), hl(VGroup(*tm.lines[11:13]), BLUE))))


# ---------------------------------------------------------------- unforwarded
class Unforwarded(Sec):
    SID = "unforwarded"

    def body(self):
        t = title("Forget std::forward, and pay a copy")
        c = code(["template <class T, class... Args>",
                  "std::unique_ptr<T> make_unforwarded(Args&&... args) {",
                  "    return std::unique_ptr<T>(new T(args...));    // the bug",
                  "}",
                  'auto c = make_unforwarded<Order>(Tracer("grace"), std::vector<int>{5});'], 19,
                 head="demo/make_logged.cpp (excerpt)")
        tm = term(['$ ./make_logged      # last lines',
                   'make_unforwarded<Order>(Tracer("grace"), ...):',
                   "  ctor(grace)",
                   "  copy(grace)",
                   "  move(grace)",
                   "  Order(grace, 1 items)"], 19, head=ENV)
        silent = chip("no warning, right result, just slower", YELLOW, 20)
        big = chip("for a big buffer: an allocation + a full copy", RED, 20)
        notes = VGroup(silent, big).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        fit(VGroup(c, VGroup(tm, notes).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.3), t)
        reveal(tm, 1)
        self.add(t)
        b = hl(c.lines[2], RED)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(1, swap(b, hl(c.lines[4])))
        self.L(2, show(tm, 1, 6), swap(b, hl(tm.lines[3], RED)))
        self.L(3, FadeIn(silent, shift=LEFT * 0.2))
        self.L(4, FadeIn(big, shift=LEFT * 0.2))


# ---------------------------------------------------------------- make_unique
class MakeUnique(Sec):
    SID = "make_unique"

    def body(self):
        t = title("The real thing: std::make_unique")
        c = code(["    inline __detail::__unique_ptr_t<_Tp>",
                  "    make_unique(_Args&&... __args)",
                  "    { return unique_ptr<_Tp>(new _Tp(std::forward<_Args>(__args)...)); }"], 20,
                 head="/usr/include/c++/13/bits/unique_ptr.h:1068")
        same = chip("= make_logged without the log line", GREEN, 22)
        users = VGroup(*[chip(s, BLUE, 20) for s in ("make_shared", "std::thread", "std::bind", "std::invoke", "emplace_back")]).arrange(RIGHT, buff=0.2)
        rule = T("a library takes your arguments to construct or call something: perfect forwarding", 22, FG)
        fit(VGroup(c, same, users, rule).arrange(DOWN, buff=0.4), t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:3]), YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeIn(same, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(u, shift=UP * 0.2) for u in users], lag_ratio=0.2, run_time=1.4))
        self.L(4, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- emplace idea
EB_SRC = ["      vector<_Tp, _Alloc>::",
          "      emplace_back(_Args&&... __args)",
          "      {",
          "        if (this->_M_impl._M_finish != this->_M_impl._M_end_of_storage)",
          "          {",
          "            _GLIBCXX_ASAN_ANNOTATE_GROW(1);",
          "            _Alloc_traits::construct(this->_M_impl, this->_M_impl._M_finish,",
          "                                     std::forward<_Args>(__args)...);",
          "            ++this->_M_impl._M_finish;",
          "            _GLIBCXX_ASAN_ANNOTATE_GREW(1);",
          "          }",
          "        else",
          "          _M_realloc_insert(end(), std::forward<_Args>(__args)...);"]


class EmplaceIdea(Sec):
    SID = "emplace_idea"

    def body(self):
        t = title("emplace_back: construct in place")
        sig = VGroup(T("push_back(const T&)   push_back(T&&)", 22, BLUE, mono=True),
                     T("emplace_back(Args&&... args)", 22, GREEN, mono=True)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        c = code(EB_SRC, 17, head="/usr/include/c++/13/bits/vector.tcc:111 (excerpt)")
        fit(VGroup(sig, c).arrange(DOWN, buff=0.3), t)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(sig[0], shift=UP * 0.2))
        self.L(2, FadeIn(sig[1], shift=UP * 0.2))
        self.L(3, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[6:8]), GREEN)
        self.L(4, Create(b))
        self.L(5, swap(b, hl(c.lines[12], YELLOW)))


# ---------------------------------------------------------------- emplace run
EM_OUT = ["$ ./emplace          # v.reserve(8) first",
          'push_back(Tracer("a")):',
          "  ctor(a)",
          "  move(a)",
          'emplace_back("b"):',
          "  ctor(b)",
          'Tracer c("c"):',
          "  ctor(c)"]
EM_OUT2 = ["$ ./emplace          (continued)",
           "push_back(c):",
           "  copy(c)",
           "emplace_back(c):",
           "  copy(c)",
           "emplace_back(std::move(c)):",
           "  move(c)",
           'push_back("e"):',
           "  ctor(e)",
           "  move(e)"]


class EmplaceRun(Sec):
    SID = "emplace_run"

    def body(self):
        t = title("push_back vs emplace_back, counted")
        a = term(EM_OUT, 20, head=ENV)
        b_ = term(EM_OUT2, 20, head=" ")
        fit(VGroup(a, b_).arrange(RIGHT, buff=0.6, aligned_edge=UP), t)
        reveal(a, 1)
        reveal(b_, 1)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b_))
        h = hl(VGroup(*a.lines[1:4]), YELLOW)
        self.L(1, show(a, 1, 4), Create(h))
        self.L(2, show(a, 4, 6), swap(h, hl(VGroup(*a.lines[4:6]), GREEN)))
        self.L(3, show(a, 6, 8), show(b_, 1, 5), swap(h, hl(VGroup(*b_.lines[1:5]), YELLOW)))
        self.L(4, show(b_, 5, 7), swap(h, hl(VGroup(*b_.lines[5:7]), BLUE)))
        self.L(5, show(b_, 7, 10), swap(h, hl(VGroup(*b_.lines[7:10]), GREEN)))


# ---------------------------------------------------------------- emplace when
class EmplaceWhen(Sec):
    SID = "emplace_when"

    def body(self):
        t = title("When to use emplace_back")
        r1 = chip("you have constructor arguments: emplace_back(args...)", GREEN, 22)
        r2 = chip("you have an object: push_back(obj) or push_back(std::move(obj))", BLUE, 22)
        c = code(["std::vector<std::vector<int>> vv;",
                  "vv.emplace_back(10);        // explicit vector(size_type): ten zeros",
                  "vv.push_back(10);           // only with -DPUSH"], 19, head="demo/explicit.cpp (excerpt)")
        tm = term(["$ ./explicit",
                   "vv[0].size() = 10, vv[0][9] = 0",
                   "$ g++ -std=c++20 -fsyntax-only -DPUSH explicit.cpp      # shortened",
                   "explicit.cpp:10:17: error: no matching function for call to",
                   "    'std::vector<std::vector<int> >::push_back(int)'"], 19, head=ENV)
        fit(VGroup(r1, r2, c, tm).arrange(DOWN, buff=0.28), t)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(r1, shift=UP * 0.2))
        self.L(2, FadeIn(r2, shift=UP * 0.2))
        b = hl(c.lines[1], YELLOW)
        self.L(3, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(4, swap(b, VGroup(hl(c.lines[1], RED), hl(tm.lines[1], RED))))


# ---------------------------------------------------------------- pitfall 1
class PitNotFwd(Sec):
    SID = "pit_not_fwd"

    def body(self):
        t = title("Mistake 1: T&& that does not forward")
        c = code(["template <class T>",
                  "struct Box {",
                  "    T value;",
                  "    void set(T&& x) { value = std::move(x); }   // T fixed by Box<T>",
                  "};",
                  "Box<std::string> b;",
                  'b.set(std::string("temp"));   // OK: rvalue',
                  "b.set(s);                     // error: s is an lvalue"], 19, head="demo/not_forwarding.cpp (excerpt)")
        tm = term(["$ g++ -std=c++20 -fsyntax-only not_forwarding.cpp     # shortened, wrapped",
                   "not_forwarding.cpp:16:11: error: cannot bind rvalue reference of type",
                   "    'std::__cxx11::basic_string<char>&&' to lvalue of type 'std::string'"], 18, head=ENV)
        nots = T("not forwarding:   const T&&     std::vector<T>&&     T&& in a class template member", 18, RED, mono=True)
        fix = chip("fix: template <class U> void set(U&& x)  -- the member gets its own T", GREEN, 20)
        fit(VGroup(c, tm, nots, fix).arrange(DOWN, buff=0.25), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[3], RED)))
        self.L(3, FadeIn(tm), show(tm, 0, 3), swap(b, VGroup(hl(VGroup(*c.lines[6:8])), hl(VGroup(*tm.lines[1:3]), RED))))
        self.L(4, FadeOut(b), FadeIn(nots, shift=UP * 0.2))
        self.L(5, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- pitfall 2
class PitTwice(Sec):
    SID = "pit_twice"

    def body(self):
        t = title("Mistake 2: forwarding twice")
        c = code(["template <class S>",
                  "void record(S&& s) {",
                  "    names.push_back(std::forward<S>(s));   // may move from s",
                  "    audit.push_back(std::forward<S>(s));   // bug: s may be moved-from now",
                  "}",
                  "record(n);                                // lvalue",
                  'record(std::string("another long name, on the heap"));'], 19, head="demo/twice.cpp (excerpt)")
        tm = term(["$ ./twice            # wrapped",
                   'names[0] = "a name long enough for the heap"',
                   '    audit[0] = "a name long enough for the heap"',
                   'names[1] = "another long name, on the heap"',
                   '    audit[1] = ""'], 19, head=ENV)
        rule = chip("forward once, at the last use", GREEN, 22)
        fit(VGroup(c, tm, rule).arrange(DOWN, buff=0.28), t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[2:4]))
        self.L(1, Create(b))
        self.L(2, show(tm, 1, 3), swap(b, VGroup(hl(c.lines[5]), hl(VGroup(*tm.lines[1:3]), GREEN))))
        self.L(3, show(tm, 3, 5), swap(b, VGroup(hl(c.lines[6], RED), hl(tm.lines[4], RED))))
        self.L(4, FadeOut(b), FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- pitfall 3
class PitHijack(Sec):
    SID = "pit_hijack"

    def body(self):
        t = title("Mistake 3: hijacked copy constructor")
        c = code(["struct Person {",
                  "    std::string name;",
                  "    template <class S>",
                  "        requires (!std::is_same_v<std::remove_cvref_t<S>, Person>)  // -DFIXED only",
                  "    explicit Person(S&& n) : name(std::forward<S>(n)) {}",
                  "    Person(const Person&) = default;",
                  "};",
                  "Person ok(cp);   // const Person: copy constructor, exact match",
                  "Person bad(p);   // Person: template with S = Person& wins"], 18,
                 head="demo/hijack.cpp (excerpt, #ifdef FIXED lines removed)")
        tm = term(["$ g++ -std=c++20 -fsyntax-only hijack.cpp      # shortened",
                   "hijack.cpp:13:30: error: no matching function for call to",
                   "    'std::__cxx11::basic_string<char>::basic_string(Person&)'",
                   "$ g++ -std=c++20 -fsyntax-only -DFIXED hijack.cpp && echo ...",
                   "hijack.cpp -DFIXED: compiles"], 18, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25), t)
        c.lines[3].set_opacity(0)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[4:6]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[7], GREEN)))
        self.L(3, swap(b, hl(c.lines[8], RED)))
        self.L(4, FadeIn(tm), show(tm, 0, 3), swap(b, hl(VGroup(*tm.lines[1:3]), RED)))
        self.L(5, c.lines[3].animate.set_opacity(1), show(tm, 3, 5), swap(b, VGroup(hl(c.lines[3], GREEN), hl(tm.lines[4], GREEN))))


# ---------------------------------------------------------------- pitfall 4
class PitBraced(Sec):
    SID = "pit_braced"

    def body(self):
        t = title("Mistake 4: braced lists cannot be forwarded")
        c = code(["auto ok  = std::make_unique<std::vector<int>>(std::initializer_list<int>{1, 2, 3});",
                  "auto bad = std::make_unique<std::vector<int>>({1, 2, 3});"], 18, head="demo/braced.cpp (excerpt)")
        tm = term(["$ g++ -std=c++20 -fsyntax-only braced.cpp      # shortened, wrapped",
                   "braced.cpp:8:50: error: no matching function for call to",
                   "    'make_unique<std::vector<int, std::allocator<int> > >",
                   "    (<brace-enclosed initializer list>)'"], 18, head=ENV)
        why = chip("{1, 2, 3} has no type: Args cannot be deduced", YELLOW, 22)
        also = chip("same for emplace_back and every forwarding function", DIM, 20)
        fit(VGroup(c, tm, why, also).arrange(DOWN, buff=0.3), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1], RED)
        self.L(1, Create(b), FadeIn(tm), show(tm, 0, 4))
        self.L(2, FadeIn(why, shift=UP * 0.2), swap(b, hl(VGroup(*tm.lines[1:4]), RED)))
        self.L(3, swap(b, hl(c.lines[0], GREEN)))
        self.L(4, FadeIn(also, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("T&&, T deduced", "a forwarding reference (so is auto&&)", YELLOW),
                ("collapsing", "lvalue: T = U&, param U&;  rvalue: T = U, param U&&", BLUE),
                ("std::forward<T>", "restores the category: one static_cast", GREEN),
                ("Args&&...", "make_unique, make_shared, emplace_back; forward once", PURPLE),
                ("watch out", "hijacked copy constructors, braced lists", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.2, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  cpp08: std::unique_ptr inside out", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4), t, buff=0.35)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
