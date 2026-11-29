"""cpp05 scenes. Terminal text is copied from real runs of demo/run.sh
(WSL2 Ubuntu 24.04, g++ 13.3 -std=c++20, strace 6.8). strace output starts at the
program's first open of /dev/null (run.sh filters it with sed) and says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, g++ 13.3, strace 6.8)"
ST = "    # shortened"
ENVS = ENV + "  (strace lines start at the first open of /dev/null)"


def fit_below(g, above, buff=0.3, bottom=-2.55):
    """Place g under `above`; shrink it if it would reach the subtitle area."""
    g.next_to(above, DOWN, buff=buff)
    room = above.get_bottom()[1] - buff - bottom
    if g.height > room:
        g.scale(room / g.height).next_to(above, DOWN, buff=buff)
    return g


def reveal(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def note(s, color=YELLOW, size=22):
    return T(s, size, color)


def slot(name, val, color=BLUE, w=1.6):
    """A named variable with its value in a cell: name above, value box below."""
    v = box(val, w, 0.7, color, size=24)
    n = T(name, 20, DIM, mono=True).next_to(v, UP, buff=0.1)
    return VGroup(n, v)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  05", 20, BLUE, weight="BOLD")
        big = T("RAII and the rule of 0 / 3 / 5", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        qs = VGroup(*[chip(s, c, 22) for s, c in (("what the compiler generates", BLUE),
                                                    ("when to write your own", YELLOW),
                                                    ("why most types write none", GREEN))])
        qs.arrange(RIGHT, buff=0.3)
        if qs.width > 12.8:
            qs.scale_to_fit_width(12.8)
        qs.next_to(bar, DOWN, buff=0.45)
        self.L(1, LaggedStart(*[FadeIn(q, shift=UP * 0.2) for q in qs], lag_ratio=0.3, run_time=1.6))
        ways = VGroup(*[box(a, 3.3, 1.0, c, size=24, sub=b) for a, b, c in
                        (("rule of three", "destructor + copies", YELLOW),
                         ("rule of five", "+ noexcept moves", PURPLE),
                         ("rule of zero", "unique_ptr + deleter", GREEN))])
        ways.arrange(RIGHT, buff=0.5).next_to(qs, DOWN, buff=0.45)
        fd = T("one running example: a wrapper around a Linux file descriptor", 20, DIM).next_to(ways, DOWN, buff=0.2)
        self.L(2, LaggedStart(*[FadeIn(w, shift=UP * 0.2) for w in ways], lag_ratio=0.3, run_time=1.6), FadeIn(fd))
        tools = T("strace  ·  real compiler errors  ·  type traits", 22, PURPLE).next_to(fd, DOWN, buff=0.3)
        self.L(3, FadeIn(tools, shift=UP * 0.2))
        env = T("Ubuntu 24.04 on WSL 2  ·  g++ 13.3  ·  -std=c++20  ·  all output is real", 20, GREEN)
        env.next_to(tools, DOWN, buff=0.3)
        self.L(4, FadeIn(env, shift=UP * 0.2))


class Raii(Sec):
    SID = "raii"

    def body(self):
        t = title("RAII: resource acquisition is initialization")
        ctor = box("constructor", 3.2, 1.0, GREEN, sub="acquire")
        life = box("object lifetime", 3.6, 1.0, BLUE, sub="use the resource")
        dtor = box("destructor", 3.2, 1.0, RED, sub="release")
        row = VGroup(ctor, life, dtor).arrange(RIGHT, buff=0.8).next_to(t, DOWN, buff=0.5)
        a1, a2 = arrow(ctor, life), arrow(life, dtor)
        self.add(t)
        self.L(0, FadeIn(row[0]))
        self.L(1, GrowArrow(a1), FadeIn(life), GrowArrow(a2), FadeIn(dtor))
        exits = VGroup(*[chip(s, YELLOW, 20) for s in ("normal return", "early return", "exception unwinding")])
        exits.arrange(RIGHT, buff=0.3).next_to(row, DOWN, buff=0.4).align_to(dtor, RIGHT)
        self.L(2, LaggedStart(*[FadeIn(e, shift=UP * 0.2) for e in exits], lag_ratio=0.3, run_time=1.4),
               Indicate(dtor, color=RED))
        fdv = slot("int fd", "3", BLUE)
        kern = box("kernel: open file", 3.6, 0.9, PURPLE, size=22, sub="/dev/null")
        pair = VGroup(fdv, kern).arrange(RIGHT, buff=1.6).next_to(exits, DOWN, buff=0.45).set_x(-1.5)
        ka = arrow(fdv[1], kern, color=PURPLE)
        self.L(3, FadeIn(fdv), GrowArrow(ka), FadeIn(kern))
        rule = chip("close it exactly once", RED, 24).next_to(pair, RIGHT, buff=0.6)
        self.L(4, FadeIn(rule, scale=1.15))
        q = T("... even when the object is copied or moved", 22, DIM).next_to(rule, DOWN, buff=0.2).align_to(rule, RIGHT)
        self.L(5, FadeIn(q, shift=UP * 0.2))


SIX = ["class Fd {",
       "public:",
       "    Fd();                           // default constructor",
       "    ~Fd();                          // destructor",
       "    Fd(const Fd&);                  // copy constructor",
       "    Fd& operator=(const Fd&);       // copy assignment",
       "    Fd(Fd&&) noexcept;              // move constructor   (C++11)",
       "    Fd& operator=(Fd&&) noexcept;   // move assignment    (C++11)",
       "};"]


class Six(Sec):
    SID = "six"

    def body(self):
        t = title("The six special members")
        c = code(SIX, 20, head="example (hand-written)").next_to(t, DOWN, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2])
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(c.lines[3])))
        self.L(3, Transform(b, hl(VGroup(*c.lines[4:6]))))
        self.L(4, Transform(b, hl(VGroup(*c.lines[6:8]), PURPLE)))
        m = T("implicit = memberwise:  copy each member  ·  move each member  ·  destroy each member", 20, GREEN)
        m.next_to(c, DOWN, buff=0.3)
        self.L(5, FadeOut(b), FadeIn(m, shift=UP * 0.2))
        w = T("int fd_  ->  memberwise copy copies the number, not the open file", 22, RED)
        w.move_to(m)
        self.L(6, FadeOut(m), FadeIn(w, shift=UP * 0.2))


class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("What you declare changes what you get")
        hdr = ["you declare", "default ctor", "copy ctor / copy=", "move ctor / move="]
        rows = [["nothing", ("declared", GREEN), ("declared", GREEN), ("declared", GREEN)],
                ["any constructor", ("not declared", DIM), ("declared", GREEN), ("declared", GREEN)],
                ["a destructor", ("declared", GREEN), ("deprecated", YELLOW), ("not declared", RED)],
                ["a copy constructor", ("not declared", DIM), ("copy= deprecated", YELLOW), ("not declared", RED)],
                ["a move constructor", ("not declared", DIM), ("deleted", RED), ("move= not declared", DIM)]]
        widths = [3.6, 2.9, 3.4, 3.6]

        def mkrow(vals, head=False):
            g = VGroup()
            for v, w in zip(vals, widths):
                s, col = (v, FG) if isinstance(v, str) else v
                if head:
                    col = BLUE
                cell = VGroup(Line(LEFT * w / 2, RIGHT * w / 2, stroke_opacity=0),
                              T(s, 24, col, weight="BOLD" if head else "NORMAL"))
                g.add(cell)
            g.arrange(RIGHT, buff=0.1)
            return g
        H = mkrow(hdr, True)
        R = [mkrow(r) for r in rows]
        tab = VGroup(H, *R).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        if tab.width > 13.4:
            tab.scale_to_fit_width(13.4)
        tab.next_to(t, DOWN, buff=0.45).set_x(0)
        sep = Line(LEFT * 6.7, RIGHT * 6.7, color=DIM, stroke_width=2).next_to(H, DOWN, buff=0.16)
        src = T("source: C++ standard [class.default.ctor], [class.copy.ctor], [class.copy.assign]", 16, DIM)
        src.next_to(tab, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(H), Create(sep), FadeIn(src))
        self.L(1, FadeIn(R[0], shift=UP * 0.15))
        self.L(2, FadeIn(R[1], shift=UP * 0.15), Indicate(R[1][1], color=YELLOW))
        b = hl(VGroup(R[2][3], R[3][3]), RED)
        self.L(3, [FadeIn(R[2], shift=UP * 0.15), FadeIn(R[3], shift=UP * 0.15)], Create(b))
        self.L(4, FadeIn(R[4], shift=UP * 0.15), Transform(b, hl(R[4][2], RED)))
        self.L(5, Transform(b, hl(VGroup(R[2][2], R[3][2]), YELLOW)))
        ask = chip("let's ask the compiler instead", GREEN, 22).next_to(src, DOWN, buff=0.15)
        self.L(6, FadeOut(b), FadeIn(ask, shift=UP * 0.2))


TRAITS_SRC = ["struct Plain   { std::string s; };                  // declares nothing",
              "struct HasDtor { std::string s; ~HasDtor() {} };    // destructor",
              "struct HasMove { std::string s; HasMove() = default;",
              "                 HasMove(HasMove&&) = default; };   // move ctor",
              "struct HasUnique { std::unique_ptr<int> p; };       // move-only member"]
TRAITS_OUT = ["$ ./traits",
              "Plain      copy 1  move 1  nothrow-move 1  copy= 1  move= 1",
              "HasDtor    copy 1  move 1  nothrow-move 0  copy= 1  move= 1",
              "HasMove    copy 0  move 1  nothrow-move 1  copy= 0  move= 0",
              "HasUnique  copy 0  move 1  nothrow-move 1  copy= 0  move= 1"]


class Traits(Sec):
    SID = "traits"

    def body(self):
        t = title("Ask the compiler: type traits")
        c = code(TRAITS_SRC, 19, head="demo/traits.cpp (excerpt, condensed)")
        tm = term(TRAITS_OUT, 20, head=ENV)
        leg = T("copy / move = is_copy / is_move_constructible  ·  copy= / move= = ..._assignable", 16, DIM)
        grp = VGroup(c, tm, leg).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        fit_below(grp, t, 0.25).set_x(0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm, shift=UP * 0.2), FadeIn(leg))
        b = hl(tm.lines[1], GREEN)
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(tm.lines[2], YELLOW)))
        self.L(3, Transform(b, hl(tm.lines[2], RED)), Indicate(tm.lines[2], color=RED))
        self.L(4, Transform(b, hl(tm.lines[3], PURPLE)))
        self.L(5, Transform(b, hl(tm.lines[4], BLUE)))


class Fallback(Sec):
    SID = "fallback"

    def body(self):
        t = title("A destructor quietly turns moves into copies")
        bind = VGroup(T("std::move(d)", 26, YELLOW, mono=True), T("is a  HasDtor&&", 24, FG),
                      T("binds to", 24, DIM), T("HasDtor(const HasDtor&)", 26, BLUE, mono=True))
        bind.arrange(RIGHT, buff=0.3).next_to(t, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(bind, shift=UP * 0.2))
        c = code(["Plain   p2 = std::move(p);",
                  "HasDtor d2 = std::move(d);   // copy ctor!"],
                 20, head="demo/traits.cpp (excerpt)")
        out = term(["$ ./traits            # last two lines",
                    "Plain   after move: source size 0",
                    "HasDtor after move: source size 40"], 20, head=ENV)
        w = term(["$ g++ -std=c++20 -Wdeprecated-copy-dtor -c traits.cpp    # shortened",
                  "traits.cpp:35:29: warning: implicitly-declared",
                  "  ‘constexpr HasDtor::HasDtor(const HasDtor&)’ is deprecated",
                  "  [-Wdeprecated-copy-dtor]",
                  "traits.cpp:9:33: note: because ‘HasDtor’ has user-provided",
                  "  ‘HasDtor::~HasDtor()’"],
                 18, head=ENV + "  (long lines wrapped)")
        top = VGroup(c, out).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        col = VGroup(top, w).arrange(DOWN, buff=0.3)
        if col.width > 13.2:
            col.scale_to_fit_width(13.2)
        fit_below(col, bind, 0.35).set_x(0)
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(hl(c.lines[1], BLUE)))
        b = hl(out.lines[1], GREEN)
        self.L(2, FadeIn(out), Create(b))
        self.L(3, Transform(b, hl(out.lines[2], RED)))
        self.L(4, FadeIn(w, shift=UP * 0.2), Transform(b, hl(VGroup(*w.lines[4:6]), YELLOW)))
        self.L(5, FadeOut(b), Indicate(bind[3], color=RED))


class Deleted(Sec):
    SID = "deleted"

    def body(self):
        t = title("Copying a type that declared a move")
        c = code(["#ifdef TRY_COPY", "    HasMove m1;",
                  "    HasMove m2 = m1;   // copy of a type that declared a move ctor", "#endif"],
                 19, head="demo/traits.cpp (excerpt)")
        e = term(["$ g++ -std=c++20 -DTRY_COPY traits.cpp -o traits_err    # shortened",
                  "traits.cpp:41:18: error: use of deleted function",
                  "  ‘constexpr HasMove::HasMove(const HasMove&)’",
                  "traits.cpp:10:8: note: ‘constexpr HasMove::HasMove(const HasMove&)’",
                  "  is implicitly declared as deleted because ‘HasMove’ declares",
                  "  a move constructor or move assignment operator"],
                 18, head=ENV + "  (long lines wrapped)")
        VGroup(c, e).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(t, DOWN, buff=0.3).set_x(0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(e, shift=UP * 0.2))
        b = hl(VGroup(*e.lines[1:3]), RED)
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(*e.lines[3:6]), YELLOW)))
        e2 = e.copy().next_to(t, DOWN, buff=0.3).set_x(0)
        d = chip("deleted = declared, but selecting it is an error", RED, 22).next_to(e2, DOWN, buff=0.4)
        self.L(3, [FadeOut(b), FadeOut(c)], e.animate.move_to(e2), FadeIn(d, shift=UP * 0.2))
        g = T("custom move logic?  the compiler will not guess the copy", 22, GREEN).next_to(d, DOWN, buff=0.2)
        self.L(4, FadeIn(g, shift=UP * 0.2))


NAIVE = ["class Fd {",
         "public:",
         "    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}",
         "    ~Fd() {",
         "        if (::close(fd_) != 0)",
         '            std::printf("close(%d) failed: %s\\n", fd_, std::strerror(errno));',
         "    }",
         "    int get() const { return fd_; }",
         "private:",
         "    int fd_;",
         "};   // no copy members written: the compiler generates them"]
NAIVE_MAIN = ["int main(int argc, char**) {",
              "    {",
              '        Fd a("/dev/null");',
              "        {",
              "            Fd b = a;                // implicit copy: b.fd_ = a.fd_",
              '            std::printf("a=%d b=%d\\n", a.get(), b.get());',
              "        }                            // ~b closes fd 3",
              "        // (\"reuse\" mode opens another file here)",
              "    }                                // ~a closes fd 3 again",
              "}"]


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("Attempt 1: a destructor and nothing else")
        c = code(NAIVE, 19, head="demo/fd_naive.cpp (excerpt)").next_to(t, DOWN, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2])
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(*c.lines[3:7]))))
        self.L(3, Transform(b, hl(c.lines[10], RED)))
        m = code(NAIVE_MAIN, 19, head="demo/fd_naive.cpp (excerpt, simplified)").next_to(t, DOWN, buff=0.3)
        self.L(4, [FadeOut(c), FadeOut(b)], FadeIn(m, shift=UP * 0.2), Create(hl(m.lines[4], RED)))


class DoubleClose(Sec):
    SID = "double_close"

    def body(self):
        t = title("The double close")
        tm = term(["$ ./fd_naive",
                   "a=3 b=3",
                   "close(3) failed: Bad file descriptor",
                   "$ strace -e trace=openat,close ./fd_naive" + ST,
                   'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                   "close(3)                                = 0",
                   "close(3)                                = -1 EBADF (Bad file descriptor)",
                   "+++ exited with 0 +++"], 20, head=ENVS).next_to(t, DOWN, buff=0.35)
        reveal(tm, 2)
        self.add(t)
        b = hl(tm.lines[1], YELLOW)
        self.L(0, FadeIn(tm), Create(b))
        self.L(1, show(tm, 2, 3), Transform(b, hl(tm.lines[2], RED)))
        self.L(2, show(tm, 3, 8), Transform(b, hl(tm.lines[5], GREEN)))
        la = T("<- ~a", 22, RED, mono=True).next_to(tm.lines[6], RIGHT, buff=0.3)
        lb = T("<- ~b", 22, GREEN, mono=True).next_to(tm.lines[5], RIGHT, buff=0.3).align_to(la, LEFT)
        self.L(3, Transform(b, hl(tm.lines[6], RED)), [FadeIn(lb), FadeIn(la)])
        luck = chip("lucky: loud error, and nobody reused fd 3", YELLOW, 22).next_to(tm, DOWN, buff=0.4)
        self.L(4, FadeIn(luck, shift=UP * 0.2))


class Reuse(Sec):
    SID = "reuse"

    def body(self):
        t = title("Worse: closing someone else's file")
        tm = term(["$ ./fd_naive reuse",
                   "a=3 b=3",
                   "other file got fd 3",
                   "read(other) failed: Bad file descriptor",
                   "$ strace -e trace=openat,close,read ./fd_naive reuse" + ST,
                   'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                   "close(3)                                = 0",
                   'openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 3',
                   "close(3)                                = 0",
                   "read(3, 0x7ffffdd527a0, 1)              = -1 EBADF (Bad file descriptor)",
                   "+++ exited with 0 +++"], 19, head=ENVS).next_to(t, DOWN, buff=0.3)
        self.add(t)
        b = hl(VGroup(*tm.lines[5:7]), YELLOW)
        self.L(0, FadeIn(tm, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, VGroup(hl(tm.lines[2], BLUE), hl(tm.lines[7], BLUE))))
        self.L(2, Transform(b, hl(tm.lines[8], RED)))
        self.L(3, Transform(b, VGroup(hl(tm.lines[3], RED), hl(tm.lines[9], RED))))
        th = chip("with threads, another thread can grab fd 3 in between", YELLOW, 22).next_to(tm, DOWN, buff=0.3)
        self.L(4, FadeOut(b), FadeIn(th, shift=UP * 0.2))


THREE = ["class Fd {",
         "public:",
         "    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}",
         "    ~Fd() { if (fd_ >= 0) ::close(fd_); }",
         "    Fd(const Fd& o) : fd_(o.fd_ >= 0 ? ::dup(o.fd_) : -1) {}   // deep copy",
         "    Fd& operator=(Fd o) noexcept {      // copy-and-swap: o is already a copy",
         "        std::swap(fd_, o.fd_);",
         "        return *this;",
         "    }                                   // ~o closes our old fd",
         "    int get() const { return fd_; }",
         "private:",
         "    int fd_;",
         "};"]


class Three(Sec):
    SID = "three"

    def body(self):
        t = title("Attempt 2: the rule of three")
        r = VGroup(chip("destructor", RED, 22), chip("copy constructor", YELLOW, 22),
                   chip("copy assignment", YELLOW, 22), T("need one?  write all three", 22, FG))
        r.arrange(RIGHT, buff=0.25).next_to(t, DOWN, buff=0.3)
        c = fit_below(code(THREE, 19, head="demo/fd_three.cpp (excerpt)"), r, 0.3)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in r], lag_ratio=0.25, run_time=1.4))
        self.L(1, Indicate(r[0], color=RED), FadeIn(c, shift=UP * 0.2))
        dup = T("dup(fd): the kernel gives a new fd for the same open file", 24, PURPLE).move_to(r)
        self.L(2, FadeOut(r), FadeIn(dup, shift=UP * 0.1))
        b = hl(c.lines[4], YELLOW)
        self.L(3, Create(b))
        self.L(4, Transform(b, hl(c.lines[3], GREEN)))


class Swap(Sec):
    SID = "swap"

    def body(self):
        t = title("Copy assignment with copy-and-swap")
        c = code(THREE[5:9], 21, head="demo/fd_three.cpp (excerpt)").next_to(t, DOWN, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        me = slot("*this (c)", "5", BLUE)
        o = slot("o (copy of a)", "6", PURPLE)
        VGroup(me, o).arrange(RIGHT, buff=2.4).next_to(c, DOWN, buff=0.45).shift(LEFT * 1.5)
        b = hl(c.lines[0], YELLOW)
        made = T("dup(3) = 6, made at the call", 20, PURPLE).next_to(o, RIGHT, buff=0.3).shift(UP * 0.25)
        self.add(me)
        me.set_opacity(0)
        self.L(1, Create(b), me.animate.set_opacity(1), FadeIn(o), FadeIn(made))
        v1, v2 = me[1][1], o[1][1]
        n1 = T("6", 24).move_to(v1)
        n2 = T("5", 24).move_to(v2)
        self.L(2, Transform(b, hl(c.lines[1], YELLOW)), [Transform(v1, n1), Transform(v2, n2)])
        cl = T("~o:  close(5)", 22, RED, mono=True).next_to(made, DOWN, buff=0.2).align_to(made, LEFT)
        self.L(3, Transform(b, hl(c.lines[3], RED)), FadeIn(cl), o.animate.set_opacity(0.35))
        g1 = chip("copy fails?  it fails before *this changes: strong guarantee", GREEN, 20)
        g1.next_to(VGroup(me, o), DOWN, buff=0.4).set_x(0)
        self.L(4, FadeOut(b), FadeIn(g1, shift=UP * 0.2))
        g2 = T("self-assignment: a dup of yourself is swapped in, the old fd closed", 20, DIM).next_to(g1, DOWN, buff=0.15)
        self.L(5, FadeIn(g2, shift=UP * 0.2))


class ThreeTrace(Sec):
    SID = "three_trace"

    def body(self):
        t = title("The rule of three under strace")
        c = code(['Fd a("/dev/null");',
                  "Fd b = a;                  // copy ctor: dup",
                  'Fd c("/etc/hostname");',
                  "c = a;                     // copy assignment"], 19, head="demo/fd_three.cpp (excerpt)")
        tm = term(["$ ./fd_three",
                   "a=3 b=4 c=6",
                   "$ strace -e trace=openat,dup,close ./fd_three" + ST,
                   'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                   "dup(3)                                  = 4",
                   'openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 5',
                   "dup(3)                                  = 6",
                   "close(5)                                = 0",
                   "close(6)                                = 0",
                   "close(4)                                = 0",
                   "close(3)                                = 0"], 19, head=ENVS)
        both = VGroup(c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT).next_to(t, DOWN, buff=0.25).set_x(0)
        if both.get_bottom()[1] < -2.6:
            both.scale((both.get_top()[1] + 2.6) / both.height).next_to(t, DOWN, buff=0.25).set_x(0)
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(tm.lines[1], GREEN)
        self.L(1, FadeIn(tm), Create(b))
        self.L(2, show(tm, 2, 11), Transform(b, hl(tm.lines[4], YELLOW)))
        self.L(3, Transform(b, hl(VGroup(*tm.lines[6:8]), YELLOW)))
        self.L(4, Transform(b, hl(VGroup(*tm.lines[8:11]), GREEN)))


FIVE = ["Fd(Fd&& o) noexcept : fd_(std::exchange(o.fd_, -1)) {}",
        "Fd& operator=(Fd&& o) noexcept {",
        "    if (this != &o) { reset(); fd_ = std::exchange(o.fd_, -1); }",
        "    return *this;",
        "}",
        "",
        "void reset() { if (fd_ >= 0) ::close(fd_); fd_ = -1; }"]


class Five(Sec):
    SID = "five"

    def body(self):
        t = title("Attempt 3: the rule of five")
        p = chip("rule of three: no move members, so every move is a dup", YELLOW, 22).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(p, shift=UP * 0.2))
        why = T("a user-declared copy ctor or destructor  ->  no implicit moves", 22, DIM).next_to(p, DOWN, buff=0.25)
        self.L(1, FadeIn(why, shift=UP * 0.2))
        c = code(FIVE, 20, head="demo/fd_five.cpp (excerpt; noexcept is a macro there)").next_to(why, DOWN, buff=0.35)
        self.L(2, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], GREEN)
        self.L(3, Create(b))
        self.L(4, Transform(b, hl(VGroup(*c.lines[1:5]), GREEN)), Indicate(c.lines[2], color=YELLOW))
        n = T("noexcept: stealing an int cannot fail", 22, PURPLE).next_to(c, DOWN, buff=0.2)
        self.L(5, Transform(b, hl(VGroup(c.lines[0], c.lines[1]), PURPLE)), FadeIn(n))


class MovedFrom(Sec):
    SID = "moved_from"

    def body(self):
        t = title("The moved-from state")
        tm = term(["$ ./fd_five", "nothrow move: 1", "after move: a=-1 b=3", "v[0]=3 v[1]=4"], 20, head=ENV)
        a = slot("a (moved from)", "-1", DIM)
        bb = slot("b", "3", GREEN)
        own = T("owns nothing", 20, DIM).next_to(a, DOWN, buff=0.15)
        row = VGroup(a, bb).arrange(RIGHT, buff=1.2, aligned_edge=UP)
        own.next_to(a, DOWN, buff=0.15)
        top = VGroup(tm, VGroup(row, own)).arrange(RIGHT, buff=1.2).next_to(t, DOWN, buff=0.35).set_x(0)
        self.add(t)
        b = hl(tm.lines[2], YELLOW)
        self.L(0, FadeIn(tm, shift=UP * 0.2), Create(b))
        self.L(1, FadeOut(b), FadeIn(row), FadeIn(own))
        r = code([FIVE[6]], 22, head="demo/fd_five.cpp (excerpt)").next_to(top, DOWN, buff=0.4)
        self.L(2, FadeIn(r, shift=UP * 0.2), Create(hl(r.lines[0], GREEN)))
        s = T("std types: valid but unspecified", 24, BLUE)
        ok = VGroup(chip("destroy it", GREEN, 22), chip("assign it a new value", GREEN, 22))
        ok.arrange(RIGHT, buff=0.3)
        VGroup(s, ok).arrange(RIGHT, buff=0.6).next_to(r, DOWN, buff=0.4).set_x(0)
        self.L(3, FadeIn(s, shift=UP * 0.2))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in ok], lag_ratio=0.4))


class Noexcept(Sec):
    SID = "noexcept"

    def body(self):
        t = title("Why noexcept matters: vector growth")
        c = code(["std::vector<Fd> v;",
                  "v.push_back(std::move(b));          // capacity 1",
                  'v.emplace_back("/etc/hostname");    // grows: move or copy v[0]?'],
                 20, head="demo/fd_five.cpp (excerpt)").next_to(t, DOWN, buff=0.3)
        self.add(t)
        b = hl(c.lines[1], YELLOW)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hl(c.lines[2], YELLOW)))
        t1 = term(["$ strace -e trace=openat,dup,close ./fd_five" + ST,
                   'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                   'openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 4',
                   "close(3)                                = 0",
                   "close(4)                                = 0"], 18, head="g++ 13.3, strace 6.8  ·  noexcept moves  ·  strace from the 1st open of /dev/null")
        t2 = term(["$ g++ -std=c++20 -DMOVE_NOEXCEPT= fd_five.cpp -o fd_five_throwing",
                   "$ ./fd_five_throwing",
                   "nothrow move: 0",
                   "after move: a=-1 b=3",
                   "v[0]=5 v[1]=4",
                   "$ strace -e trace=openat,dup,close ./fd_five_throwing" + ST,
                   'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                   'openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 4',
                   "dup(3)                                  = 5",
                   "close(3)                                = 0",
                   "close(5)                                = 0",
                   "close(4)                                = 0"], 17, head="g++ 13.3, strace 6.8  ·  moves NOT noexcept  ·  strace from the 1st open of /dev/null")
        t1.next_to(c, DOWN, buff=0.3)
        t2.next_to(t, DOWN, buff=0.25)
        if t2.get_bottom()[1] < -2.6:
            t2.scale((t2.get_top()[1] + 2.6) / t2.height).next_to(t, DOWN, buff=0.25)
        ok = T("no dup: v[0] was moved", 22, GREEN).next_to(t1, DOWN, buff=0.25)
        self.L(2, FadeOut(b), FadeIn(t1, shift=UP * 0.2), FadeIn(ok))
        b2 = hl(VGroup(t2.lines[2], t2.lines[4]), RED)
        self.L(3, [FadeOut(c), FadeOut(t1), FadeOut(ok)], FadeIn(t2, shift=UP * 0.2), Create(b2))
        self.L(4, Transform(b2, hl(VGroup(*t2.lines[8:10]), RED)))
        w = T("move_if_noexcept: a throwing move could lose elements, so vector copies", 20, YELLOW)
        w.next_to(t2, DOWN, buff=0.2)
        if w.get_bottom()[1] < -2.6:
            w.move_to(t2.get_corner(DOWN + RIGHT) + UP * 0.9 + LEFT * 3.6)
        self.L(5, FadeOut(b2), FadeIn(w, shift=UP * 0.2))


ZERO = ["struct FdCloser {",
        "    struct pointer {                   // unique_ptr stores this, not int*",
        "        int fd = -1;",
        "        pointer(std::nullptr_t = nullptr) {}",
        "        pointer(int f) : fd(f) {}",
        "        explicit operator bool() const { return fd >= 0; }",
        "        friend bool operator==(pointer, pointer) = default;",
        "    };",
        "    void operator()(pointer p) const noexcept { ::close(p.fd); }",
        "};",
        "using UniqueFd = std::unique_ptr<int, FdCloser>;",
        "",
        "struct Logger {                        // rule of zero: nothing declared",
        "    UniqueFd fd;",
        "    std::string name;",
        "};"]


class Zero(Sec):
    SID = "zero"

    def body(self):
        t = title("Attempt 4: the rule of zero")
        rule = T("resource classes manage one resource; every other class declares nothing", 22, GREEN)
        rule.next_to(t, DOWN, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(rule, shift=UP * 0.2))
        c = fit_below(code(ZERO, 18, head="demo/fd_zero.cpp (excerpt)"), rule, 0.25)
        b = hl(c.lines[10], BLUE)
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(2, Transform(b, hl(c.lines[8], RED)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[1:3]), YELLOW)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[3:7]), YELLOW)))
        self.L(5, Transform(b, hl(VGroup(*c.lines[12:16]), GREEN)))


class ZeroDemo(Sec):
    SID = "zero_demo"

    def body(self):
        t = title("The rule of zero in action")
        tm = term(["$ ./fd_zero",
                   "a.fd=-1 b.fd=3",
                   "sizeof(UniqueFd)=4 sizeof(int)=4",
                   "$ strace -e trace=openat,close ./fd_zero" + ST,
                   'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                   "close(3)                                = 0",
                   "+++ exited with 0 +++"], 20, head=ENVS).next_to(t, DOWN, buff=0.3)
        reveal(tm, 2)
        self.add(t)
        b = hl(tm.lines[1], GREEN)
        self.L(0, FadeIn(tm), Create(b))
        self.L(1, show(tm, 3, 7), Transform(b, hl(VGroup(*tm.lines[4:6]), GREEN)))
        self.L(2, show(tm, 2, 3), Transform(b, hl(tm.lines[2], YELLOW)))
        sa = code(["static_assert(!std::is_copy_constructible_v<Logger>);",
                   "static_assert(std::is_nothrow_move_constructible_v<Logger>);"],
                  20, head="demo/fd_zero.cpp (excerpt)").next_to(tm, DOWN, buff=0.35)
        self.L(3, FadeOut(b), FadeIn(sa, shift=UP * 0.2))
        e = term(["$ g++ -std=c++20 -DTRY_COPY fd_zero.cpp -o fd_zero_err    # shortened",
                  "fd_zero.cpp:37:16: error: use of deleted function ‘Logger::Logger(const Logger&)’",
                  "fd_zero.cpp:24:8: note: ‘Logger::Logger(const Logger&)’ is implicitly deleted",
                  "  because the default definition would be ill-formed:",
                  "fd_zero.cpp:24:8: error: use of deleted function",
                  "  ‘std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&)",
                  "  [with _Tp = int; _Dp = FdCloser]’",
                  "/usr/include/c++/13/bits/unique_ptr.h:522:7: note: declared here"],
                 18, head=ENV + "  (long lines wrapped)").next_to(t, DOWN, buff=0.3)
        b = hl(VGroup(*e.lines[1:4]), RED)
        self.L(4, [FadeOut(tm), FadeOut(sa)], FadeIn(e, shift=UP * 0.2), Create(b))
        self.L(5, Transform(b, hl(VGroup(*e.lines[4:8]), YELLOW)))


DD = ["class Widget {                              // example (hand-written)",
      "public:",
      "    Widget(const Widget&) = default;        // still user-declared:",
      "    Widget& operator=(const Widget&) = default;   // no implicit moves!",
      "};",
      "",
      "// libstdc++ bits/std_mutex.h:257-258, class lock_guard",
      "      lock_guard(const lock_guard&) = delete;",
      "      lock_guard& operator=(const lock_guard&) = delete;",
      "",
      "struct Base {                               // example (hand-written)",
      "    Base() = default;",
      "    virtual ~Base() = default;              // suppresses the moves...",
      "    Base(const Base&) = default;             Base(Base&&) = default;",
      "    Base& operator=(const Base&) = default;  Base& operator=(Base&&) = default;",
      "};"]


class DefaultDelete(Sec):
    SID = "default_delete"

    def body(self):
        t = title("= default and = delete")
        c = fit_below(code(DD, 18, head="example (hand-written) + libstdc++ 13 excerpt", max_h=6), t, 0.25)
        self.add(t)
        b = hl(VGroup(*c.lines[2:4]), GREEN)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Indicate(VGroup(*c.lines[2:4]), color=GREEN))
        self.L(2, Transform(b, hl(VGroup(*c.lines[6:9]), RED)))
        self.L(3, Transform(b, hl(c.lines[3], YELLOW)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[13:15]), BLUE)))
        self.L(5, Transform(b, hl(c.lines[12], PURPLE)))


class Guide(Sec):
    SID = "guide"

    def body(self):
        t = title("When to write special members yourself")
        self.add(t)
        q = T("Almost never.", 30, YELLOW, weight="BOLD").next_to(t, DOWN, buff=0.35)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        own = box("resource owner", 3.6, 1.1, BLUE, sub="Fd, a lock, a mapped region")
        lib = box("unique_ptr + deleter", 3.6, 1.1, GREEN, sub="or a std container")
        rest = box("everything else", 3.6, 1.1, GREEN, sub="declares nothing")
        row = VGroup(own, lib, rest).arrange(RIGHT, buff=0.7).next_to(q, DOWN, buff=0.4)
        self.L(1, FadeIn(own, shift=UP * 0.2))
        self.L(2, FadeIn(lib, shift=UP * 0.2), GrowArrow(arrow(own, lib)), FadeIn(rest), GrowArrow(arrow(lib, rest)))
        cg = T("C++ Core Guidelines C.20: “If you can avoid defining default operations, do”", 21, PURPLE)
        cg.next_to(row, DOWN, buff=0.35)
        self.L(3, FadeIn(cg, shift=UP * 0.2))
        ms = VGroup(*[chip(s, RED, 19) for s in ("destructor + implicit copy", "move that leaves the source owning",
                                                  "moves not noexcept")])
        ms.arrange(RIGHT, buff=0.25).next_to(cg, DOWN, buff=0.3)
        if ms.width > 13.2:
            ms.scale_to_fit_width(13.2)
        self.L(4, LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in ms], lag_ratio=0.3, run_time=1.4))
        ask = T("not sure?  static_assert(std::is_nothrow_move_constructible_v<T>)", 21, GREEN, mono=True)
        ask.next_to(ms, DOWN, buff=0.25)
        self.L(5, FadeIn(ask, shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("six members", "declaring one changes which others you get", BLUE),
                ("rule of three", "a dtor alone closes twice: write the copies, or delete them", YELLOW),
                ("rule of five", "add noexcept moves and a moved-from state", PURPLE),
                ("rule of zero", "wrap the resource once; everything else declares nothing", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.8, 0.75, c, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(t, DOWN, buff=0.4)
        if g.width > 13.2:
            g.scale_to_fit_width(13.2)
        g.set_x(0)
        self.add(t)
        for i in range(4):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp06: move semantics", BLUE, 22).next_to(g, DOWN, buff=0.45)
        self.L(4, FadeIn(nx, shift=UP * 0.2))
