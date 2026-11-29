"""cpp06 scenes. Terminal text is copied from real runs of demo/run.sh
(WSL2 Ubuntu 24.04, g++ 13.3, libstdc++ 13). Shortened output says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, g++ 13.3, libstdc++ 13)"


def reveal(tm, upto):
    """Hide terminal lines with index >= upto (revealed later with show())."""
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def fit(g, w=13.2):
    if g.width > w:
        g.scale_to_fit_width(w)
    return g


def swap(b, new):
    """Move highlight b onto a new target."""
    return Transform(b, new)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  06", 20, BLUE, weight="BOLD")
        big = T("Copy vs move", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 1.7)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        five = VGroup(*[chip(s, c, 20) for s, c in (
            ("destructor", DIM), ("copy ctor", DIM), ("copy assign", DIM),
            ("move ctor", GREEN), ("move assign", GREEN))]).arrange(RIGHT, buff=0.25)
        five.next_to(bar, DOWN, buff=0.5)
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in five], lag_ratio=0.2, run_time=1.6))
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "steal the pointer", "moved-from state", "std::move", "noexcept + vector", "copy elision")])
        topics.arrange(RIGHT, buff=0.25).next_to(five, DOWN, buff=0.45)
        fit(topics)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics[:2]], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics[2:]], lag_ratio=0.3, run_time=1.2),
               Indicate(topics[3], color=YELLOW))
        env = T("Ubuntu 24.04 on WSL 2  ·  g++ 13.3  ·  libstdc++  ·  x86-64  ·  all output is real", 20, GREEN)
        env.next_to(topics, DOWN, buff=0.45)
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Deep copy vs move")
        a = box("a", 1.5, 0.9, YELLOW, size=26, sub="data_, len_")
        bufa = cells(list("hello"), w=0.75, h=0.7, color=BLUE, size=24)
        VGroup(a, bufa).arrange(RIGHT, buff=1.4).move_to(UP * 1.2 + LEFT * 2.6)
        aa = arrow(a, bufa)
        heap = T("heap", 18, DIM).next_to(bufa, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(a), GrowArrow(aa), [FadeIn(bufa), FadeIn(heap)])
        b = box("b", 1.5, 0.9, YELLOW, size=26, sub="data_, len_").move_to(a).shift(DOWN * 2.0)
        bufb = cells(list("hello"), w=0.75, h=0.7, color=PURPLE, size=24).move_to(bufa).shift(DOWN * 2.0)
        ab = arrow(b, bufb)
        lab = T("copy: new[] + every byte", 22, PURPLE).next_to(bufb, RIGHT, buff=0.4)
        self.L(1, FadeIn(b), [GrowArrow(ab), TransformFromCopy(bufa, bufb)], FadeIn(lab))
        dying = T("a is a temporary,\nor a local we return", 22, YELLOW).next_to(bufa, RIGHT, buff=0.4)
        self.L(2, FadeIn(dying, shift=LEFT * 0.2), Indicate(a, color=YELLOW))
        waste = T("copy, then free the original = waste", 24, RED).next_to(VGroup(b, bufb), DOWN, buff=0.4).set_x(0)
        self.L(3, FadeIn(waste, shift=UP * 0.2))
        c = box("c", 1.5, 0.9, GREEN, size=26, sub="data_, len_").move_to(b)
        ac = arrow(c, bufa, color=GREEN)
        mv = T("move: take the pointer", 22, GREEN).move_to(lab, aligned_edge=LEFT)
        self.L(4, [FadeOut(b), FadeOut(bufb), FadeOut(ab), FadeOut(lab), FadeOut(waste)],
               [FadeIn(c), GrowArrow(ac), FadeIn(mv)])
        null = T("data_ = nullptr", 18, RED, mono=True).next_to(a, DOWN, buff=0.15)
        gain = chip("no allocation, no byte copied", GREEN, 22).next_to(VGroup(c, mv), DOWN, buff=0.5).set_x(0)
        self.L(5, [FadeOut(aa), FadeIn(null)], FadeIn(gain, shift=UP * 0.2))


# ---------------------------------------------------------------- cost
COST_SRC = ["std::vector<std::string> src;   // 1,000,000 heap strings",
            "...",
            "std::vector<std::string> copy = src;              // deep copy",
            "std::vector<std::string> moved = std::move(src);  // move"]
COST_OUT = ["$ ./cost && ./cost && ./cost",
            "copy:   70.701 ms  (1000000 strings)",
            "move:    0.000 ms  (1000000 strings, source now 0)",
            "copy:   51.837 ms  (1000000 strings)",
            "move:    0.000 ms  (1000000 strings, source now 0)",
            "copy:   69.516 ms  (1000000 strings)",
            "move:    0.000 ms  (1000000 strings, source now 0)"]


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What a deep copy costs")
        c = code(COST_SRC, 18, head="demo/cost.cpp (excerpt)")
        tm = term(COST_OUT, 17, head=ENV)
        VGroup(c, tm).arrange(DOWN, buff=0.2, aligned_edge=LEFT).next_to(t, DOWN, buff=0.2).to_edge(LEFT, buff=0.5)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2])
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 1, 7), swap(b, VGroup(hl(tm.lines[1]), hl(tm.lines[3]), hl(tm.lines[5]))))
        self.L(3, swap(b, VGroup(hl(tm.lines[2], GREEN), hl(tm.lines[4], GREEN), hl(tm.lines[6], GREEN))))
        ptrs = VGroup(*[box(s, 1.5, 0.6, GREEN, size=18) for s in ("begin", "end", "cap end")]).arrange(RIGHT, buff=0.1)
        cap = T("a vector object is 3 pointers", 20, GREEN).next_to(ptrs, UP, buff=0.12)
        pg = VGroup(cap, ptrs).next_to(tm, RIGHT, buff=0.4).align_to(tm, UP).shift(DOWN * 0.4)
        if pg.get_right()[0] > 6.9:
            pg.shift(LEFT * (pg.get_right()[0] - 6.9))
        self.L(4, FadeOut(b), FadeIn(pg, shift=LEFT * 0.2))
        o1 = box("constant time,\nwhatever the size", 3.6, 1.1, YELLOW, size=22).next_to(pg, DOWN, buff=0.4)
        self.L(5, FadeIn(o1, shift=UP * 0.2))


# ---------------------------------------------------------------- values
class Values(Sec):
    SID = "values"

    def body(self):
        t = title("lvalues and rvalues")
        self.add(t)
        self.L(0, 0.3)
        lv = VGroup(T("lvalue", 28, YELLOW, weight="BOLD"),
                    T("has a name, you can take its address", 18, DIM),
                    T("a      v[0]      *p", 24, FG, mono=True)).arrange(DOWN, buff=0.15)
        rv = VGroup(T("rvalue", 28, GREEN, weight="BOLD"),
                    T("a temporary, about to die", 18, DIM),
                    T("a + b      f()      Str(\"x\")", 24, FG, mono=True)).arrange(DOWN, buff=0.15)
        VGroup(lv, rv).arrange(RIGHT, buff=2.0).next_to(t, DOWN, buff=0.4)
        self.L(1, FadeIn(lv, shift=UP * 0.2))
        self.L(2, FadeIn(rv, shift=UP * 0.2))
        c = code(["Str&& r1 = Str(\"x\");     // OK: binds to a temporary",
                  "Str&& r2 = a;            // error: a is an lvalue",
                  " ",
                  "Str(const Str& o);       // copy constructor",
                  "Str(Str&& o) noexcept;   // move constructor",
                  " ",
                  "v.push_back(a);          // lvalue: copy",
                  "v.push_back(Str(\"tmp\")); // rvalue: move"], 21, head="example (hand-written)")
        c.next_to(VGroup(lv, rv), DOWN, buff=0.4).set_x(0)
        reveal(c, 0)
        self.L(3, FadeIn(c), show(c, 0, 2))
        self.L(4, show(c, 3, 5))
        self.L(5, show(c, 6, 8), Create(hl(c.lines[7], GREEN)))


# ---------------------------------------------------------------- Str class
STR_SRC = ["class Str {",
           "    char* data_;",
           "    std::size_t len_;",
           "public:",
           "    ~Str() { delete[] data_; }",
           "    // copy: allocate a new buffer and copy every byte",
           "    Str(const Str& o) : data_(new char[o.len_ + 1]), len_(o.len_) {",
           "        std::memcpy(data_, o.data_, len_ + 1);",
           "        std::puts(\"copy ctor\");",
           "    }",
           "    // move: steal the pointer, leave the source empty",
           "    Str(Str&& o) noexcept : data_(o.data_), len_(o.len_) {",
           "        o.data_ = nullptr;",
           "        o.len_ = 0;",
           "        std::puts(\"move ctor\");",
           "    }"]


class StrClass(Sec):
    SID = "str_class"

    def body(self):
        t = title("A tiny string class: Str")
        c = code(STR_SRC, 18, head="demo/mystr.cpp (excerpt)").next_to(t, DOWN, buff=0.25)
        self.add(t)
        b = hl(VGroup(*c.lines[0:3]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[6:9]), PURPLE)))
        self.L(2, swap(b, hl(c.lines[11], GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[12:14]), GREEN)))
        n1 = chip("delete[] nullptr does nothing", BLUE, 20)
        n1.move_to(c.get_corner(UP + RIGHT) + LEFT * (n1.width / 2 + 0.3) + DOWN * 1.0)
        self.L(4, swap(b, hl(c.lines[4], BLUE)), FadeIn(n1))
        n2 = chip("skip it: both delete the same buffer", RED, 20).move_to(n1, aligned_edge=RIGHT)
        self.L(5, [FadeOut(n1), FadeIn(n2)], swap(b, hl(VGroup(*c.lines[12:14]), RED)))
        n3 = chip("noexcept: stealing cannot fail", YELLOW, 20).move_to(n2, aligned_edge=RIGHT)
        self.L(6, [FadeOut(n2), FadeIn(n3)], swap(b, hl(c.lines[11], YELLOW)))


# ---------------------------------------------------------------- Str run
MAIN_SRC = ['Str a("hello, move semantics");',
            "Str b = a;               // lvalue: copy",
            "Str c = std::move(a);    // rvalue: move",
            "b = std::move(c);        // move assignment",
            "a = b;                   // copy assignment"]
MYSTR_OUT = ["$ ./mystr",
             "a: buf=0x57faee9cd2b0 len=21",
             "copy ctor",
             "b: buf=0x57faee9ce2e0 len=21",
             "move ctor",
             "c: buf=0x57faee9cd2b0 len=21",
             "a: buf=(nil) len=0",
             "move assign",
             "b: buf=0x57faee9cd2b0 len=21",
             "c: buf=(nil) len=0",
             "copy ctor",
             "copy assign",
             "a: buf=0x57faee9ce2e0 len=21"]


class StrRun(Sec):
    SID = "str_run"

    def body(self):
        t = title("Copy and move, live")
        c = code(MAIN_SRC, 19, head="demo/mystr.cpp main() (printf lines omitted)")
        tm = term(MYSTR_OUT[:7], 20, head=ENV)
        VGroup(c, tm).arrange(RIGHT, buff=0.5, aligned_edge=UP).next_to(t, DOWN, buff=0.35)
        fit(VGroup(c, tm)).set_x(0)
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[0:3]))
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(1, show(tm, 1, 2), swap(b, hl(tm.lines[1])))
        self.L(2, show(tm, 2, 4), swap(b, hl(tm.lines[3], PURPLE)))
        self.L(3, show(tm, 4, 6), swap(b, VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[5], GREEN))))
        self.L(4, show(tm, 6, 7), swap(b, hl(tm.lines[6], RED)))
        n = chip("moved: 2 words (pointer + length), not 21 bytes", GREEN, 22)
        n.next_to(c, DOWN, buff=0.5).align_to(c, LEFT)
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- move assign
MA_SRC = ["Str& operator=(Str&& o) noexcept {",
          "    if (this != &o) {",
          "        delete[] data_;         // free what we own",
          "        data_ = std::exchange(o.data_, nullptr);",
          "        len_ = std::exchange(o.len_, 0);",
          "    }",
          '    std::puts("move assign");',
          "    return *this;",
          "}"]
CA_SRC = ["Str& operator=(const Str& o) {",
          "    if (this != &o) {",
          "        Str tmp(o);             // copy first (may throw)",
          "        std::swap(data_, tmp.data_);",
          "        std::swap(len_, tmp.len_);",
          "    }",
          '    std::puts("copy assign");',
          "    return *this;",
          "}"]


class MoveAssign(Sec):
    SID = "move_assign"

    def body(self):
        t = title("Move assignment")
        ma = code(MA_SRC, 20, head="demo/mystr.cpp (excerpt)").next_to(t, DOWN, buff=0.35)
        ca = code(CA_SRC, 20, head="demo/mystr.cpp (excerpt)").next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(ma, shift=UP * 0.2))
        b = hl(VGroup(*ma.lines[2:5]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*ma.lines[3:5]), GREEN)))
        self.L(3, swap(b, hl(ma.lines[1], RED)))
        b2 = hl(VGroup(*ca.lines[2:5]), PURPLE)
        self.L(4, [FadeOut(ma), FadeOut(b), FadeIn(ca)], Create(b2))
        tm = term(["$ ./mystr      # second half of the output"] + MYSTR_OUT[7:], 20, head=ENV)
        tm.next_to(t, DOWN, buff=0.35)
        b3 = VGroup(hl(VGroup(*tm.lines[1:4]), GREEN), hl(VGroup(*tm.lines[4:7]), PURPLE))
        self.L(5, [FadeOut(ca), FadeOut(b2), FadeIn(tm)], Create(b3))


# ---------------------------------------------------------------- moved-from
class MovedFrom(Sec):
    SID = "moved_from"

    def body(self):
        t = title("The moved-from state")
        self.add(t)
        q = T("What is left in the source?", 30, FG).next_to(t, DOWN, buff=0.4)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        ours = VGroup(T("our Str:", 24, YELLOW), T("data_ = nullptr,  len_ = 0", 24, FG, mono=True)).arrange(RIGHT, buff=0.3)
        ours.next_to(q, DOWN, buff=0.4)
        self.L(1, FadeIn(ours, shift=UP * 0.2))
        std = box("", 11.0, 1.0, BLUE)
        stdt = VGroup(T("C++ standard, [lib.types.movedfrom]:", 18, DIM),
                      T("\"valid but unspecified state\"", 26, BLUE)).arrange(DOWN, buff=0.08).move_to(std)
        VGroup(std, stdt).next_to(ours, DOWN, buff=0.4)
        stdt.move_to(std)
        self.L(2, FadeIn(std), FadeIn(stdt))
        ok = VGroup(T("valid: you may", 22, GREEN, weight="BOLD"),
                    T("destroy it\nassign to it\nsize(), empty(), clear()", 20, FG, mono=True)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        no = VGroup(T("unspecified: do not", 22, RED, weight="BOLD"),
                    T("rely on its value\nfront(), back(), [0]\nwithout checking", 20, FG, mono=True)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        VGroup(ok, no).arrange(RIGHT, buff=1.6, aligned_edge=UP).next_to(std, DOWN, buff=0.35).shift(LEFT * 1.6)
        self.L(3, FadeIn(ok, shift=UP * 0.2))
        self.L(4, FadeIn(no, shift=UP * 0.2))
        up = chip("unique_ptr: guaranteed null", PURPLE, 20).next_to(VGroup(ok, no), RIGHT, buff=0.6)
        if up.get_right()[0] > 6.9:
            up.shift(LEFT * (up.get_right()[0] - 6.9))
        VGroup(ok, no).shift(LEFT * max(0, no.get_right()[0] - up.get_left()[0] + 0.3))
        self.L(5, FadeIn(up, shift=LEFT * 0.2))


MF_SRC = ['std::string shortS = "hi";       // fits in the SSO buffer',
          'std::string longS = "this string is too long for SSO";',
          "std::string t1 = std::move(shortS);",
          "std::string t2 = std::move(longS);",
          "std::vector<int> w = std::move(v);",
          "auto q = std::move(p);        // std::unique_ptr<int>",
          "int j = std::move(i);         // int i = 7",
          'longS = "reused";']
MF_OUT = ["$ g++ -std=c++20 -O2 -Wall moved_from.cpp -o moved_from",
          "$ ./moved_from",
          'short after move: size=0 ""',
          'long  after move: size=0 ""',
          "vector after move: size=0",
          "unique_ptr after move: null",
          "int after move: i=7 j=7",
          'reassigned: "reused"']


class MovedFromRun(Sec):
    SID = "moved_from_run"

    def body(self):
        t = title("What libstdc++ leaves behind")
        c = code(MF_SRC, 18, head="demo/moved_from.cpp (excerpt, printf lines omitted)")
        tm = term(MF_OUT, 20, head=ENV)
        VGroup(c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT).next_to(t, DOWN, buff=0.25)
        g = VGroup(c, tm)
        if g.height > 5.6:
            g.scale_to_fit_height(5.6)
        g.next_to(t, DOWN, buff=0.25).set_x(0)
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[2]), hl(tm.lines[2]))
        self.L(1, show(tm, 2, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[3]), hl(tm.lines[3]))))
        self.L(3, show(tm, 4, 6), swap(b, VGroup(hl(VGroup(*c.lines[4:6])), hl(VGroup(*tm.lines[4:6])))))
        self.L(4, show(tm, 6, 7), swap(b, VGroup(hl(c.lines[6]), hl(tm.lines[6]))))
        self.L(5, show(tm, 7, 8), swap(b, VGroup(hl(c.lines[7], GREEN), hl(tm.lines[7], GREEN))))
        n = chip("libstdc++ behaviour, not a promise", YELLOW, 20)
        n.next_to(tm, RIGHT, buff=0.3).align_to(tm, UP).shift(DOWN * 0.5)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(6, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- std::move
NM_SRC = ['std::string s = "a string that lives on the heap!";',
          "static_assert(std::is_same_v<decltype(std::move(s)), std::string&&>);",
          "std::move(s);                         // a cast, result discarded",
          "std::string&& r = std::move(s);       // binds a reference, no move",
          "std::string t = std::move(s);         // the move ctor does the work",
          'const std::string cs = "a const string can never be moved from";',
          "std::string u = std::move(cs);        // const string&& -> copy ctor"]
NM_OUT = ["$ g++ -std=c++20 -O2 -Wall nomove.cpp -o nomove      # shortened",
          "nomove.cpp:11:14: warning: ignoring return value of ‘... std::move(_Tp&&) ...’,",
          "    declared with attribute ‘nodiscard’ [-Wunused-result]",
          "$ ./nomove",
          "after std::move(s);      s.size() = 32",
          "after string&& r = ...;  s.size() = 32",
          "after string t = ...;    s.size() = 0, t.size() = 32",
          "const source:            cs.size() = 38, u.size() = 38"]


class StdMove(Sec):
    SID = "std_move"

    def body(self):
        t = title("std::move does not move")
        c = code(NM_SRC, 18, head="demo/nomove.cpp (excerpt)")
        tm = term(NM_OUT, 18, head=ENV)
        g = VGroup(c, tm).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        if g.height > 5.65:
            g.scale_to_fit_height(5.65)
        g.next_to(t, DOWN, buff=0.22).set_x(0)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1])
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 5), swap(b, VGroup(hl(c.lines[2]), hl(VGroup(*tm.lines[1:3]), RED))))
        self.L(3, show(tm, 5, 6), swap(b, VGroup(hl(c.lines[3]), hl(tm.lines[5]))))
        self.L(4, show(tm, 6, 7), swap(b, VGroup(hl(c.lines[4], GREEN), hl(tm.lines[6], GREEN))))
        self.L(5, show(tm, 7, 8), swap(b, VGroup(hl(VGroup(*c.lines[5:7]), RED), hl(tm.lines[7], RED))))


# ---------------------------------------------------------------- implicit
class Implicit(Sec):
    SID = "implicit"

    def body(self):
        t = title("When the compiler writes the move for you")
        self.add(t)
        self.L(0, 0.3)
        hd = T("an implicit move constructor exists only if the class user-declares none of:", 22, FG)
        ch = VGroup(*[chip(s, RED, 20) for s in ("copy ctor", "copy assign", "move assign", "destructor")]).arrange(RIGHT, buff=0.3)
        r5 = T("the rule of five, seen from the other side", 20, DIM)
        c = code(["struct Plain    { Member m; };                  // rule of zero",
                  "struct WithDtor { Member m; ~WithDtor() {} };   // no implicit move"],
                 20, head="demo/dtor.cpp (excerpt)")
        tm = term(["$ g++ -std=c++20 -O2 -Wall dtor.cpp -o dtor && ./dtor",
                   "Plain     1000 emplace_backs: 0 copies, 1023 moves",
                   "WithDtor  1000 emplace_backs: 1023 copies, 0 moves"], 20, head=ENV)
        allg = VGroup(hd, ch, r5, c, tm).arrange(DOWN, buff=0.22)
        r5.next_to(ch, DOWN, buff=0.12)
        avail = t.get_bottom()[1] - 0.25 + 2.55
        if allg.height > avail:
            allg.scale_to_fit_height(avail)
        allg.next_to(t, DOWN, buff=0.25).set_x(0)
        self.L(1, FadeIn(hd), LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in ch], lag_ratio=0.2, run_time=1.2))
        self.L(2, FadeIn(r5))
        b = hl(c.lines[0], GREEN)
        self.L(3, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(4, swap(b, hl(c.lines[1], RED)), Indicate(ch[3], color=RED))
        self.L(5, FadeIn(tm, shift=UP * 0.2), swap(b, VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[2], RED))))


# ---------------------------------------------------------------- growth
class Growth(Sec):
    SID = "growth"

    def body(self):
        t = title("How a vector grows")
        old = cells(list("ABCD"), w=0.9, h=0.75, color=BLUE, size=26)
        old.move_to(UP * 1.7).align_to(LEFT * 2.6, LEFT)
        ol = T("old buffer, capacity 4 (full)", 20, DIM).next_to(old, LEFT, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(old), FadeIn(ol))
        new = cells([" "] * 8, w=0.9, h=0.75, color=GREEN, size=26).next_to(old, DOWN, buff=0.8).align_to(old, LEFT)
        nl = T("new buffer, capacity 8", 20, DIM).next_to(new, LEFT, buff=0.3).align_to(ol, RIGHT)
        pb = chip("push_back(E)", YELLOW, 22).next_to(old, RIGHT, buff=0.5)
        self.L(1, FadeIn(pb), FadeIn(new), FadeIn(nl))
        moved = VGroup(*[T(ch, 26, FG, mono=True).move_to(new[i]) for i, ch in enumerate("ABCD")])
        e = T("E", 26, YELLOW, mono=True).move_to(new[4])
        self.L(2, LaggedStart(*[TransformFromCopy(old[i][1], moved[i]) for i in range(4)], lag_ratio=0.2, run_time=1.4),
               [old.animate.set_opacity(0.3), TransformFromCopy(pb[1], e)])
        bad = VGroup(new[2][0].copy().set_stroke(RED, 5))
        thr = T("move of C throws!", 22, RED).next_to(new, DOWN, buff=0.3).align_to(new[2], LEFT)
        self.L(3, [FadeOut(moved[2]), FadeOut(moved[3]), FadeOut(e), old.animate.set_opacity(1)],
               [Create(bad), FadeIn(thr)])
        gut = VGroup(*[T("?", 26, RED, mono=True).move_to(old[i]) for i in range(2)])
        gl = T("A and B already moved out:\nno way to restore the old buffer", 20, RED).next_to(old, RIGHT, buff=0.5)
        self.L(4, [FadeOut(old[0][1]), FadeOut(old[1][1]), FadeIn(gut)], [FadeOut(pb), FadeIn(gl)])
        g1 = chip("push_back: strong exception guarantee", BLUE, 22)
        g2 = chip("so: move only if it cannot throw, else copy", GREEN, 22)
        VGroup(g1, g2).arrange(DOWN, buff=0.2).next_to(thr, DOWN, buff=0.35).set_x(0)
        self.L(5, FadeIn(g1, shift=UP * 0.2))
        self.L(6, FadeIn(g2, shift=UP * 0.2))


# ---------------------------------------------------------------- libstdc++
VT_SRC = ["if _GLIBCXX17_CONSTEXPR (_S_use_relocate())",
          "    __new_finish = _S_relocate(__old_start, __position.base(),",
          "                               __new_start, _M_get_Tp_allocator());",
          "else",
          "    __new_finish = std::__uninitialized_move_if_noexcept_a",
          "        (__old_start, __position.base(),",
          "         __new_start, _M_get_Tp_allocator());"]
IT_SRC = ["template<typename _Tp, typename _ReturnType",
          "  = __conditional_t<__move_if_noexcept_cond<_Tp>::value,",
          "                    const _Tp*, move_iterator<_Tp*>>>",
          "  __make_move_if_noexcept_iterator(_Tp* __i)"]
MV_SRC = ["struct __move_if_noexcept_cond",
          ": public __and_<__not_<is_nothrow_move_constructible<_Tp>>,",
          "                is_copy_constructible<_Tp>>::type { };"]


class Libstdcxx(Sec):
    SID = "libstdcxx"

    def body(self):
        t = title("Inside libstdc++: _M_realloc_insert")
        vt = code(VT_SRC, 19, head="/usr/include/c++/13/bits/vector.tcc:478 (excerpt, braces removed)")
        vt.next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(vt, shift=UP * 0.2))
        b = hl(VGroup(*vt.lines[0:3]), GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*vt.lines[3:7]), YELLOW)))
        it = code(IT_SRC, 16, head="/usr/include/c++/13/bits/stl_iterator.h:1828 (excerpt)")
        mv = code(MV_SRC, 16, head="/usr/include/c++/13/bits/move.h:102 (excerpt)")
        VGroup(it, mv).arrange(DOWN, buff=0.2, aligned_edge=LEFT).next_to(t, DOWN, buff=0.25)
        b2 = hl(VGroup(*it.lines[1:3]), YELLOW)
        self.L(3, [FadeOut(vt), FadeOut(b), FadeIn(it)], Create(b2))
        self.L(4, FadeIn(mv, shift=UP * 0.2), swap(b2, hl(mv.lines[1], YELLOW)))
        mo = chip("move-only types (unique_ptr) still move", PURPLE, 20)
        pub = chip("public version: std::move_if_noexcept", BLUE, 20)
        VGroup(mo, pub).arrange(RIGHT, buff=0.4).next_to(mv, DOWN, buff=0.2).set_x(0)
        self.L(5, swap(b2, hl(mv.lines[2], PURPLE)), FadeIn(mo, shift=UP * 0.2))
        self.L(6, FadeIn(pub, shift=UP * 0.2))


# ---------------------------------------------------------------- counted
CNT_SRC = ["template <bool NoExcept>",
           "struct Counted {",
           "    static inline Stats st;",
           "    int v;",
           "    Counted(int x) : v(x) {}",
           "    Counted(const Counted& o) : v(o.v) { ++st.copies; }",
           "    Counted(Counted&& o) noexcept(NoExcept) : v(o.v) { ++st.moves; }",
           "};",
           "...",
           "    auto cap = v.capacity();",
           "    Stats before = C::st;",
           "    v.push_back(C(i));          // the new element itself is moved in",
           "    if (verbose && v.capacity() != cap)",
           "        std::printf(..., C::st.copies - before.copies,",
           "                    C::st.moves - before.moves - 1);"]


class Counted(Sec):
    SID = "counted"

    def body(self):
        t = title("A type that counts")
        c = code(CNT_SRC, 18, head="demo/growth.cpp (excerpt)").next_to(t, DOWN, buff=0.25)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[5:7]))))
        self.L(2, swap(b, hl(c.lines[6], YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:7]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[9:15]), BLUE)))
        self.L(5, swap(b, VGroup(hl(c.lines[11], PURPLE), hl(c.lines[14], PURPLE))))


# ---------------------------------------------------------------- growth run
GA = ["$ ./growth          # first half of the output",
      "move ctor noexcept  (is_nothrow_move_constructible = 1)",
      "  push  1: capacity  0 ->  1, old elements: 0 copied, 0 moved",
      "  push  2: capacity  1 ->  2, old elements: 0 copied, 1 moved",
      "  push  3: capacity  2 ->  4, old elements: 0 copied, 2 moved",
      "  push  5: capacity  4 ->  8, old elements: 0 copied, 4 moved",
      "  push  9: capacity  8 -> 16, old elements: 0 copied, 8 moved",
      "  push 17: capacity 16 -> 32, old elements: 0 copied, 16 moved",
      "  total for 17 push_backs: 0 copies, 48 moves"]
GB = ["$ ./growth          # second half of the output",
      "move ctor may throw  (is_nothrow_move_constructible = 0)",
      "  push  1: capacity  0 ->  1, old elements: 0 copied, 0 moved",
      "  push  2: capacity  1 ->  2, old elements: 1 copied, 0 moved",
      "  push  3: capacity  2 ->  4, old elements: 2 copied, 0 moved",
      "  push  5: capacity  4 ->  8, old elements: 4 copied, 0 moved",
      "  push  9: capacity  8 -> 16, old elements: 8 copied, 0 moved",
      "  push 17: capacity 16 -> 32, old elements: 16 copied, 0 moved",
      "  total for 17 push_backs: 31 copies, 17 moves"]


class GrowthRun(Sec):
    SID = "growth_run"

    def body(self):
        t = title("Counting during growth: 17 push_backs")
        ta = term(GA, 20, head=ENV).next_to(t, DOWN, buff=0.3)
        tb = term(GB, 20, head=ENV).next_to(t, DOWN, buff=0.3)
        self.add(t)
        b = hl(ta.lines[1], GREEN)
        self.L(0, FadeIn(ta, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*ta.lines[2:8]), BLUE)))
        self.L(2, swap(b, hl(ta.lines[8], GREEN)))
        b2 = hl(tb.lines[1], RED)
        self.L(3, [FadeOut(ta), FadeOut(b), FadeIn(tb)], Create(b2))
        self.L(4, swap(b2, hl(VGroup(*tb.lines[2:8]), RED)))
        n = chip("31 copies vs 0, same code", RED, 22).next_to(tb, DOWN, buff=0.3).align_to(tb, RIGHT)
        self.L(5, swap(b2, hl(tb.lines[8], RED)), FadeIn(n, shift=UP * 0.2))


class GrowthBig(Sec):
    SID = "growth_big"

    def body(self):
        t = title("One million push_backs")
        tm = term(["$ ./growth big",
                   "move ctor noexcept  (is_nothrow_move_constructible = 1)",
                   "  total for 1000000 push_backs: 0 copies, 2048575 moves",
                   "move ctor may throw  (is_nothrow_move_constructible = 0)",
                   "  total for 1000000 push_backs: 1048575 copies, 1000000 moves"], 20, head=ENV)
        tm.next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[2], GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(tm.lines[4], RED)))
        m = T("1048575  =  1 + 2 + 4 + ... + 524288  =  2^20 - 1", 26, YELLOW, mono=True).next_to(tm, DOWN, buff=0.45)
        self.L(3, FadeIn(m, shift=UP * 0.2))
        s = T("for Str, each copy = new[] + memcpy", 24, PURPLE).next_to(m, DOWN, buff=0.35)
        self.L(4, FadeIn(s, shift=UP * 0.2))
        w = chip("worse than a slow move: a move that is not noexcept", RED, 22).next_to(s, DOWN, buff=0.35)
        self.L(5, FadeIn(w, shift=UP * 0.2))


# ---------------------------------------------------------------- rules
NX_SRC = ["class Buffer {",
          "    std::string name_;",
          "    std::vector<char> data_;",
          "    std::unique_ptr<int> extra_;",
          "    // no special members: rule of zero",
          "};",
          "static_assert(std::is_nothrow_move_constructible_v<Buffer>);"]


class NoexceptRules(Sec):
    SID = "noexcept_rules"

    def body(self):
        t = title("What to do")
        own = code(["Str(Str&& o) noexcept;",
                    "Str& operator=(Str&& o) noexcept;"], 19, head="example (hand-written): if you write your own")
        nx = code(NX_SRC, 19, head="demo/nothrow.cpp (excerpt)")
        tm = chip("g++ 13: compiles, static_assert passes", GREEN, 18)
        g = VGroup(own, nx).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        g.next_to(t, DOWN, buff=0.3).set_x(0)
        tm.next_to(own, RIGHT, buff=0.5)
        if tm.get_right()[0] > 6.8:
            tm.shift(LEFT * (tm.get_right()[0] - 6.8))
        self.add(t)
        self.L(0, 0.2)
        b1 = hl(VGroup(*own.lines[0:2]), YELLOW)
        self.L(1, FadeIn(own, shift=UP * 0.2), Create(b1))
        b2 = hl(VGroup(*nx.lines[0:6]), GREEN)
        self.L(2, FadeOut(b1), FadeIn(nx, shift=UP * 0.2), Create(b2))
        b3 = hl(VGroup(*nx.lines[1:4]), BLUE)
        self.L(3, FadeOut(b2), Create(b3))
        b4 = hl(nx.lines[6], YELLOW)
        self.L(4, FadeOut(b3), Create(b4), FadeIn(tm, shift=UP * 0.2))
        self.L(5, Indicate(tm, color=GREEN))


# ---------------------------------------------------------------- elision
EL_SRC = ["Tracer make_prvalue() { return Tracer(); }            // RVO: guaranteed since C++17",
          "Tracer make_named() { Tracer t; return t; }           // NRVO: allowed, GCC does it",
          "Tracer make_moved() { Tracer t; return std::move(t); } // blocks NRVO: forces a move",
          "Tracer make_two(bool b) { Tracer x, y; if (b) return x; return y; }",
          "Tracer make_cond(bool b) { Tracer x, y; return b ? x : y; }"]


def el_code():
    return code(EL_SRC, 18, head="demo/elision.cpp (excerpt; make_two and make_cond joined onto one line)")


def panel(lines, head=None):
    return term(lines, 17, head=head)


class Elision(Sec):
    SID = "elision"

    def body(self):
        t = title("Copy elision: no copy, no move")
        c = el_code().next_to(t, DOWN, buff=0.25)
        p = panel(["$ ./elision      # first 4 lines", "make_prvalue:", "    default ctor",
                   "make_named:", "    default ctor"], head=ENV)
        p.next_to(c, DOWN, buff=0.25).align_to(c, LEFT)
        reveal(p, 3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], GREEN)
        frame = VGroup(box("caller's  Tracer a", 3.4, 0.8, GREEN, size=20))
        frame.next_to(p, RIGHT, buff=0.8).align_to(p, UP)
        fl = T("built here directly", 18, GREEN).next_to(frame, DOWN, buff=0.12)
        self.L(1, Create(b), [FadeIn(frame), FadeIn(fl)])
        self.L(2, FadeIn(p), Indicate(p.lines[2], color=GREEN))
        self.L(3, swap(b, hl(c.lines[1], BLUE)))
        self.L(4, show(p, 3, 5), Indicate(p.lines[4], color=BLUE))
        n = chip("C++17: no copy or move ctor needed", YELLOW, 20).next_to(fl, DOWN, buff=0.3)
        n.align_to(frame, LEFT)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(5, swap(b, hl(c.lines[0], GREEN)), FadeIn(n, shift=UP * 0.2))


class Pessimizing(Sec):
    SID = "pessimizing"

    def body(self):
        t = title("Do not write return std::move(local)")
        c = el_code().next_to(t, DOWN, buff=0.25)
        pm = panel(["make_moved:", "    default ctor", "    move ctor"], head="./elision  (output, part)")
        pt = panel(["make_two:", "    default ctor", "    default ctor", "    move ctor"], head="(part)")
        pc = panel(["make_cond:", "    default ctor", "    default ctor", "    copy ctor"], head="(part)")
        VGroup(pm, pt, pc).arrange(RIGHT, buff=0.5, aligned_edge=UP).next_to(c, DOWN, buff=0.25).set_x(0)
        w = term(["$ g++ -std=c++20 -O2 -Wall elision.cpp -o elision      # long line wrapped",
                  "elision.cpp:14:49: warning: moving a local object in a return statement",
                  "    prevents copy elision [-Wpessimizing-move]",
                  "elision.cpp:14:49: note: remove ‘std::move’ call"], 18, head=ENV)
        w.next_to(c, DOWN, buff=0.35).align_to(c, LEFT)
        self.add(t)
        b = hl(c.lines[2], RED)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        hm = hl(pm.lines[2], RED)
        self.L(1, FadeIn(pm, shift=UP * 0.2), Create(hm))
        self.L(2, [FadeOut(pm), FadeOut(hm)], FadeIn(w, shift=UP * 0.2))
        self.L(3, FadeOut(w), swap(b, hl(c.lines[3], BLUE)), [FadeIn(pm), FadeIn(pt)])
        self.L(4, Create(hl(pt.lines[3], GREEN)))
        self.L(5, swap(b, hl(c.lines[4], YELLOW)), FadeIn(pc), Create(hl(pc.lines[3], RED)))


NE = [("make_prvalue:", "default ctor", "move ctor", "move ctor"),
      ("make_named:", "default ctor", "move ctor", "move ctor"),
      ("make_moved:", "default ctor", "move ctor", "move ctor"),
      ("make_two:", "default ctor", "default ctor", "move ctor", "move ctor"),
      ("make_cond:", "default ctor", "default ctor", "copy ctor", "move ctor")]


class NoElide(Sec):
    SID = "no_elide"

    def body(self):
        t = title("Turning elision off")
        self.add(t)
        self.L(0, 0.2)
        cmd = term(["$ g++ -std=c++14 -O2 -fno-elide-constructors elision.cpp -o elision14 && ./elision14"],
                   18, head=ENV + "  (output below, split into columns)")
        cmd.next_to(t, DOWN, buff=0.35)
        ps = VGroup(*[term([r[0]] + ["    " + x for x in r[1:]], 18, head=None) for r in NE])
        ps.arrange(RIGHT, buff=0.25, aligned_edge=UP)
        fit(ps, 13.4)
        ps.next_to(cmd, DOWN, buff=0.35).set_x(0)
        self.L(1, FadeIn(cmd, shift=UP * 0.2))
        b = VGroup(*[hl(VGroup(*p.lines[-2:]), YELLOW, buff=0.03) for p in ps[:4]])
        self.L(2, LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in ps], lag_ratio=0.15, run_time=1.4), Create(b))
        self.L(3, Create(hl(VGroup(*ps[4].lines[3:5]), RED, buff=0.03)))
        n = chip("C++17 and later: prvalue cases are elided even with this flag", BLUE, 20)
        n.next_to(ps, DOWN, buff=0.4)
        self.L(4, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- when to move
WM_SRC = ["std::vector<std::string> names;",
          "std::string line = read_line();",
          "names.push_back(std::move(line));        // line is not used again",
          " ",
          "struct Person {",
          "    std::string name_;",
          "    explicit Person(std::string name) : name_(std::move(name)) {}",
          "};",
          " ",
          "Tracer make() { Tracer t; return t; }    // no std::move here",
          'const std::string cs = "x";',
          "std::string s = std::move(cs);           // silently copies"]


class WhenMove(Sec):
    SID = "when_move"

    def body(self):
        t = title("When to write std::move")
        c = code(WM_SRC, 19, head="example (hand-written)").next_to(t, DOWN, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:3]), GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:8]), GREEN)))
        self.L(3, swap(b, hl(c.lines[9], RED)))
        self.L(4, swap(b, hl(VGroup(*c.lines[10:12]), RED)))
        n = chip("after a move: assign, clear, or destroy", YELLOW, 20)
        n.next_to(c, DOWN, buff=0.3)
        self.L(5, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("copy vs move", "duplicate resources, or transfer them", YELLOW),
                ("std::move", "only a cast to an rvalue reference", BLUE),
                ("implicit move", "lost when you declare a destructor or copy", PURPLE),
                ("vector growth", "moves only if the move is noexcept, else copies", GREEN),
                ("copy elision", "beats both: never return std::move(local)", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.0, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(1, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[3], shift=RIGHT * 0.2))
        self.L(4, FadeIn(g[4], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp07: forwarding references and std::forward", BLUE, 22).next_to(g, DOWN, buff=0.4)
        self.L(5, FadeIn(nx, shift=UP * 0.2))
