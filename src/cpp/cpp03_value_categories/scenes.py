"""cpp03 scenes. Terminal text is copied from real runs of demo/run.sh
(WSL2 Ubuntu 24.04, g++ 13.3). Shortened panels say so in the head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, g++ 13.3)"


def hide(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def fit_below(g, t, buff=0.3, bottom=-2.5):
    """Place g under t; shrink it if it would reach the subtitle area."""
    g.next_to(t, DOWN, buff=buff)
    if g.get_bottom()[1] < bottom:
        g.scale_to_fit_height(t.get_bottom()[1] - buff - bottom)
        g.next_to(t, DOWN, buff=buff)
    if g.width > 13.6:
        g.scale_to_fit_width(13.6)
        g.next_to(t, DOWN, buff=buff)
    return g


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  03", 20, BLUE, weight="BOLD")
        big = T("lvalues, prvalues, xvalues", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).to_edge(UP, buff=0.5)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.25)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        ex = T("std::move(w)", 32, YELLOW, mono=True)
        ty = box("type", 2.8, 0.85, BLUE, size=24, sub="Widget&&", subsize=18)
        ca = box("value category", 3.2, 0.85, PURPLE, size=24, sub="xvalue", subsize=18)
        VGroup(ty, ca).arrange(RIGHT, buff=1.6)
        grp = VGroup(ex, VGroup(ty, ca)).arrange(DOWN, buff=0.6).next_to(bar, DOWN, buff=0.3)
        a1, a2 = arrow(ex, ty, how="down"), arrow(ex, ca, how="down")
        self.L(1, FadeIn(ex), [GrowArrow(a1), FadeIn(ty)], [GrowArrow(a2), FadeIn(ca)])
        chips = VGroup(*[chip(s, c, 22) for s, c in (("lvalue", BLUE), ("prvalue", GREEN), ("xvalue", PURPLE))])
        chips.arrange(RIGHT, buff=0.4).next_to(grp, DOWN, buff=0.35)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.3, run_time=1.4))
        ov = T("f(T&)    f(const T&)    f(T&&)", 26, YELLOW, mono=True).next_to(chips, DOWN, buff=0.3)
        self.L(3, FadeIn(ov, shift=UP * 0.2))
        env = T("g++ 13.3  ·  Ubuntu 24.04 (WSL 2)  ·  -std=c++17  ·  all output is real", 20, GREEN)
        env.move_to(ov)
        self.L(4, [FadeOut(ov), FadeIn(env)])


class History(Sec):
    SID = "history"

    def body(self):
        t = title("Where the words come from", "CPL (1960s)  ->  C  ->  C++")
        self.add(t[0])
        lhs = box("x", 2.2, 1.0, BLUE, size=34, sub="left: lvalue")
        eq = T("=", 48)
        rhs = box("x + 1", 2.6, 1.0, GREEN, size=34, sub="right: rvalue")
        row = VGroup(lhs, eq, rhs).arrange(RIGHT, buff=0.5).next_to(t, DOWN, buff=0.5)
        self.L(0, FadeIn(t[1]))
        self.L(1, LaggedStart(FadeIn(lhs), FadeIn(eq), FadeIn(rhs), lag_ratio=0.4, run_time=1.4))
        bad = T("x + 1 = 5;     // error: lvalue required", 26, RED, mono=True).next_to(row, DOWN, buff=0.45)
        self.L(2, FadeIn(bad, shift=UP * 0.2))
        ci = T("const int c = 1;\nc = 2;          // lvalue, but not assignable", 26, YELLOW, mono=True)
        ci.next_to(bad, DOWN, buff=0.35).align_to(bad, LEFT)
        self.L(3, FadeIn(ci, shift=UP * 0.2))
        std = T("C: an lvalue is an expression that designates an object", 24, FG).next_to(ci, DOWN, buff=0.4)
        self.L(4, FadeIn(std, shift=UP * 0.2))
        tip = chip("lvalue  ~  has a location:  &x works", GREEN, 22).next_to(std, DOWN, buff=0.3)
        self.L(5, FadeIn(tip, shift=UP * 0.2))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why C++11 needed more than two")
        self.add(t)
        c = code(["void f(T& x);        // lvalues only",
                  "void f(const T& x);  // anything, temporaries too"], 22, head="C++98")
        c.next_to(t, DOWN, buff=0.4)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1])
        self.L(1, Create(b))
        tmp = box("temporary", 3.2, 1.0, GREEN, size=26, sub="dies at the ;")
        var = box("variable", 3.2, 1.0, BLUE, size=26, sub="still used later")
        VGroup(tmp, var).arrange(RIGHT, buff=2.5).next_to(c, DOWN, buff=0.5)
        q = T("?", 44, RED).move_to(VGroup(tmp, var))
        self.L(2, [FadeOut(b), FadeIn(tmp), FadeIn(var)], FadeIn(q))
        st = T("may steal its buffer", 20, GREEN).next_to(tmp, DOWN, buff=0.15)
        nst = T("must keep its buffer", 20, BLUE).next_to(var, DOWN, buff=0.15)
        self.L(3, [FadeIn(st), FadeIn(nst)])
        add = T("C++11:  void f(T&& x);   // rvalue reference, move semantics", 22, YELLOW, mono=True)
        add.next_to(VGroup(st, nst), DOWN, buff=0.4)
        self.L(4, [FadeOut(q), FadeIn(add, shift=UP * 0.2)])
        three = VGroup(*[chip(s, c, 22) for s, c in (("lvalue", BLUE), ("xvalue", PURPLE), ("prvalue", GREEN))])
        three.arrange(RIGHT, buff=0.4).next_to(add, DOWN, buff=0.3)
        self.L(5, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in three], lag_ratio=0.3, run_time=1.2))


class Props(Sec):
    SID = "props"

    def body(self):
        t = title("Two questions: identity, movable")
        self.add(t)
        W, H = 3.6, 1.25
        grid = VGroup(*[Rectangle(width=W, height=H, color=DIM, fill_color=PANEL, fill_opacity=1) for _ in range(4)])
        grid.arrange_in_grid(2, 2, buff=0).next_to(t, DOWN, buff=0.9).shift(RIGHT * 1.0)
        c_mov = T("movable", 24, YELLOW).next_to(grid[0], UP, buff=0.15)
        c_not = T("not movable", 24, YELLOW).next_to(grid[1], UP, buff=0.15)
        r_id = T("identity", 24, BLUE).next_to(grid[0], LEFT, buff=0.25)
        r_no = T("no identity", 24, BLUE).next_to(grid[2], LEFT, buff=0.25)
        self.L(0, FadeIn(grid))
        self.L(1, [FadeIn(r_id), FadeIn(r_no)], Indicate(r_id, color=BLUE))
        self.L(2, [FadeIn(c_mov), FadeIn(c_not)], Indicate(c_mov, color=YELLOW))

        def cell(i, name, ex, col):
            g = VGroup(T(name, 28, col, weight="BOLD"), T(ex, 18, DIM, mono=True)).arrange(DOWN, buff=0.1)
            return g.move_to(grid[i])
        lv = cell(1, "lvalue", "x", BLUE)
        xv = cell(0, "xvalue", "std::move(x)", PURPLE)
        pv = cell(2, "prvalue", "42   make()", GREEN)
        nu = cell(3, "(unused)", "", DIM)
        self.L(3, FadeIn(lv, scale=1.1))
        self.L(4, FadeIn(xv, scale=1.1))
        self.L(5, FadeIn(pv, scale=1.1))
        self.L(6, FadeIn(nu))


class Tree(Sec):
    SID = "tree"

    def body(self):
        t = title("The taxonomy tree", "[basic.lval] in the standard; cppreference: value categories")
        self.add(t)
        expr = box("expression", 3.0, 0.75, FG, size=24)
        gl = box("glvalue", 3.0, 0.75, YELLOW, size=24, sub="has identity")
        rv = box("rvalue", 3.0, 0.75, YELLOW, size=24, sub="can be moved from")
        lv = box("lvalue", 2.6, 0.75, BLUE, size=24)
        xv = box("xvalue", 2.6, 0.75, PURPLE, size=24)
        pv = box("prvalue", 2.6, 0.75, GREEN, size=24)
        expr.next_to(t, DOWN, buff=0.35)
        VGroup(gl, rv).arrange(RIGHT, buff=2.4).next_to(expr, DOWN, buff=0.6)
        VGroup(lv, xv, pv).arrange(RIGHT, buff=1.0).next_to(VGroup(gl, rv), DOWN, buff=0.7)
        self.L(0, FadeIn(expr), [FadeIn(lv), FadeIn(xv), FadeIn(pv)])
        a = [arrow(expr, gl, how="down"), arrow(gl, lv, how="down"), arrow(gl, xv, how="down")]
        self.L(1, FadeIn(gl), *[GrowArrow(x) for x in a])
        b = [arrow(expr, rv, how="down"), arrow(rv, xv, how="down"), arrow(rv, pv, how="down")]
        self.L(2, FadeIn(rv), *[GrowArrow(x) for x in b])
        self.L(3, Indicate(xv, color=PURPLE, scale_factor=1.2))
        note = T("categories belong to expressions, not to objects", 24, YELLOW).next_to(VGroup(lv, pv), DOWN, buff=0.35)
        self.L(4, FadeIn(note, shift=UP * 0.2))


PROBE = ["template <class T> struct cat      { ... name = \"prvalue\"; };",
         "template <class T> struct cat<T&>  { ... name = \"lvalue\"; };",
         "template <class T> struct cat<T&&> { ... name = \"xvalue\"; };",
         "",
         "#define SHOW(e) std::printf(\"%-24s %s\\n\", #e, \\",
         "                            cat<decltype((e))>::name)"]


class Probe(Sec):
    SID = "probe"

    def body(self):
        t = title("Asking the compiler: decltype((e))")
        self.add(t)
        rule = VGroup(*[T(a, 24, c, mono=True) for a, c in (("lvalue   ->  T&", BLUE),
                                                             ("xvalue   ->  T&&", PURPLE),
                                                             ("prvalue  ->  T", GREEN))])
        rule.arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(t, DOWN, buff=0.35)
        self.L(0, FadeIn(rule[0]))
        self.L(1, LaggedStart(FadeIn(rule[1]), FadeIn(rule[2]), lag_ratio=0.5, run_time=1.0))
        par = T("int x;   decltype(x) is int    decltype((x)) is int&", 22, YELLOW, mono=True)
        par.next_to(rule, DOWN, buff=0.3)
        self.L(2, FadeIn(par, shift=UP * 0.2))
        c = code(PROBE, 20, head="demo/category.cpp (excerpt, bodies shortened)")
        c.next_to(t, DOWN, buff=0.35)
        self.L(3, [FadeOut(rule), FadeOut(par)], FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[0:3]))))
        self.L(4, Transform(b, hl(VGroup(*c.lines[4:6]))))
        run = T("$ g++ -std=c++17 category.cpp -o category && ./category", 20, GREEN, mono=True)
        run.next_to(c, DOWN, buff=0.4)
        self.L(5, FadeOut(b), FadeIn(run, shift=UP * 0.2))


OUT1 = ["$ ./category        # first 7 of 16 lines",
        "x                        lvalue",
        "42                       prvalue",
        "x + 1                    prvalue",
        "++x                      lvalue",
        "x++                      prvalue",
        "a[0]                     lvalue",
        "\"hi\"                     lvalue"]


class ProbeOut1(Sec):
    SID = "probe_out1"

    def body(self):
        t = title("Results: simple expressions")
        tm = term(OUT1, 22, head=ENV).next_to(t, DOWN, buff=0.35).shift(LEFT * 2.0)
        hide(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[1:3]))
        self.L(1, show(tm, 1, 3), Create(b))
        n1 = T("computed value,\nno object", 22, GREEN).next_to(tm, RIGHT, buff=0.6).align_to(tm.lines[3], UP)
        self.L(2, [show(tm, 3, 4), Transform(b, hl(tm.lines[3])), FadeIn(n1)])
        n2 = T("++x returns x itself\nx++ returns a copy", 22, BLUE).move_to(n1, aligned_edge=LEFT)
        self.L(3, [show(tm, 4, 6), Transform(b, hl(VGroup(*tm.lines[4:6]))), FadeOut(n1), FadeIn(n2)])
        self.L(4, [show(tm, 6, 7), Transform(b, hl(tm.lines[6])), FadeOut(n2)])
        n3 = T("const char[3] with\nstatic storage", 22, YELLOW).next_to(tm, RIGHT, buff=0.6).align_to(tm.lines[7], DOWN)
        self.L(5, [show(tm, 7, 8), Transform(b, hl(tm.lines[7], YELLOW)), FadeIn(n3)])


OUT2 = ["$ ./category        # last 9 of 16 lines",
        "val()                    prvalue",
        "ref()                    lvalue",
        "rref()                   xvalue",
        "std::move(x)             xvalue",
        "static_cast<int&&>(x)    xvalue",
        "s.m                      lvalue",
        "S{}.m                    xvalue",
        "std::move(s).m           xvalue",
        "r                        lvalue"]
FUNCS = ["int   val();     // by value",
         "int&  ref();     // lvalue ref",
         "int&& rref();    // rvalue ref",
         "S s{};",
         "int&& r = 5;"]


class ProbeOut2(Sec):
    SID = "probe_out2"

    def body(self):
        t = title("Results: calls, casts, members")
        tm = term(OUT2, 20, head=ENV)
        fc = code(FUNCS, 20, head="demo/category.cpp (excerpt)")
        both = VGroup(tm, fc).arrange(RIGHT, buff=0.5, aligned_edge=UP).next_to(t, DOWN, buff=0.3).set_x(0)
        hide(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), FadeIn(fc))
        b = hl(VGroup(*tm.lines[1:3]))
        self.L(1, show(tm, 1, 3), Create(b))
        self.L(2, show(tm, 3, 5), Transform(b, hl(VGroup(*tm.lines[3:5]), PURPLE)))
        self.L(3, show(tm, 5, 6), Transform(b, hl(tm.lines[5], PURPLE)))
        self.L(4, show(tm, 6, 9), Transform(b, hl(VGroup(*tm.lines[6:9]))))
        self.L(5, show(tm, 9, 10), Transform(b, hl(tm.lines[9], RED)), Create(hl(fc.lines[4], RED)))


class StdMove(Sec):
    SID = "stdmove"

    def body(self):
        t = title("std::move is a cast")
        src = term(["$ grep -n -B3 -A1 'move(_Tp&& __t)' /usr/include/c++/13/bits/move.h",
                    "94-  template<typename _Tp>",
                    "95-    _GLIBCXX_NODISCARD",
                    "96-    constexpr typename std::remove_reference<_Tp>::type&&",
                    "97:    move(_Tp&& __t) noexcept",
                    "98-    { return static_cast<typename std::remove_reference<_Tp>::type&&>(__t); }"],
                   19, head=ENV)
        src.next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(src, shift=UP * 0.2))
        b = hl(src.lines[4])
        self.L(1, Create(b), Transform(b, hl(src.lines[5])))
        lv = box("x", 2.2, 0.8, BLUE, size=26, sub="lvalue")
        xv = box("std::move(x)", 3.2, 0.8, PURPLE, size=24, sub="xvalue")
        VGroup(lv, xv).arrange(RIGHT, buff=3.4).next_to(src, DOWN, buff=0.7)
        a = arrow(lv, xv, color=FG)
        lab = T("cast only, no code runs", 18, DIM).next_to(a, UP, buff=0.12)
        self.L(2, FadeIn(lv), [GrowArrow(a), FadeIn(lab)], FadeIn(xv))
        mc = chip("move happens in  T(T&&)  or  f(T&&)", GREEN, 22).next_to(VGroup(lv, xv), DOWN, buff=0.35)
        self.L(3, FadeIn(mc, shift=UP * 0.2))
        nm = T("\"rvalue_cast\" would be a more honest name", 24, YELLOW).move_to(mc)
        self.L(4, [FadeOut(mc), FadeIn(nm)])


class Binding(Sec):
    SID = "binding"

    def body(self):
        t = title("What each reference binds to")
        self.add(t)
        hdr = ["", "lvalue", "const lvalue", "xvalue", "prvalue"]
        rows = [("T&", ["yes", "no", "no", "no"]),
                ("const T&", ["yes", "yes", "yes", "yes"]),
                ("T&&", ["no", "no", "yes", "yes"])]
        cw = [2.4, 2.1, 2.5, 2.0, 2.0]
        top = VGroup(*[T(h, 22, YELLOW) for h in hdr])
        grid = VGroup()
        y0 = 1.5
        x = -5.3
        xs = []
        for w in cw:
            xs.append(x + w / 2)
            x += w
        for j, h in enumerate(top):
            h.move_to([xs[j], y0, 0])
        for i, (name, vals) in enumerate(rows):
            r = VGroup(T(name, 26, FG, mono=True).move_to([xs[0], y0 - 0.85 * (i + 1), 0]))
            for j, v in enumerate(vals):
                r.add(T(v, 24, GREEN if v == "yes" else RED).move_to([xs[j + 1], y0 - 0.85 * (i + 1), 0]))
            grid.add(r)
        line = Line([-5.3, y0 - 0.4, 0], [5.7, y0 - 0.4, 0], color=DIM)
        self.L(0, FadeIn(top), Create(line))
        self.L(1, FadeIn(grid[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(grid[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(grid[2], shift=RIGHT * 0.2))
        tie = T("tie-break ([over.ics.rank]):  rvalue -> prefers T&&    non-const lvalue -> prefers T&", 20, PURPLE)
        tie.next_to(grid, DOWN, buff=0.5).set_x(0.2)
        self.L(4, FadeIn(tie, shift=UP * 0.2))


class BadBind(Sec):
    SID = "badbind"

    def body(self):
        t = title("T& refuses temporaries")
        c = code(["struct Widget { int id = 0; };", "void h(Widget&) {}",
                  "int main() {", "    h(Widget{});", "}"], 22, head="demo/bad_bind.cpp (blank lines removed)")
        note = T("writing to a temporary\nthat dies at the ;\nis almost always a bug", 24, YELLOW)
        top = VGroup(c, note).arrange(RIGHT, buff=0.8)
        err = term(["$ g++ -std=c++17 bad_bind.cpp -o bad_bind      # shortened",
                    "bad_bind.cpp:7:7: error: cannot bind non-const lvalue reference",
                    "  of type 'Widget&' to an rvalue of type 'Widget'",
                    "    7 |     h(Widget{});",
                    "      |       ^~~~~~~~"], 20, head=ENV + "  (error line wrapped)")
        fit_below(VGroup(top, err).arrange(DOWN, buff=0.35), t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(c.lines[1], c.lines[3]))
        self.L(1, Create(b))
        self.L(2, FadeOut(b), FadeIn(err, shift=UP * 0.2), Create(hl(VGroup(*err.lines[1:3]), RED)))
        self.L(3, FadeIn(note, shift=LEFT * 0.2))


OVL = ["void f(Widget&)       { std::puts(\"  -> f(Widget&)\"); }",
       "void f(const Widget&) { std::puts(\"  -> f(const Widget&)\"); }",
       "void f(Widget&&)      { std::puts(\"  -> f(Widget&&)\"); }",
       "",
       "Widget w;  const Widget cw;",
       "f(w); f(cw); f(Widget{}); f(make());",
       "f(std::move(w)); f(std::move(cw));",
       "",
       "void sink(Widget&& w) { f(w); f(std::move(w)); }"]


class Overloads(Sec):
    SID = "overloads"

    def body(self):
        t = title("The demo: three overloads")
        c = code(OVL, 21, head="demo/overloads.cpp (excerpt, condensed)").next_to(t, DOWN, buff=0.35)
        self.add(t)
        b = hl(VGroup(*c.lines[0:3]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Indicate(VGroup(*c.lines[0:3]), color=YELLOW, scale_factor=1.03))
        self.L(2, Transform(b, hl(VGroup(*c.lines[4:7]))))
        self.L(3, Transform(b, hl(c.lines[8])))


TABLE = [("f(w)", "lvalue", "f(Widget&)", BLUE),
         ("f(cw)", "const lvalue", "f(const Widget&)", BLUE),
         ("f(Widget{})", "prvalue", "f(Widget&&)", GREEN),
         ("f(make())", "prvalue", "f(Widget&&)", GREEN),
         ("f(std::move(w))", "xvalue", "f(Widget&&)", PURPLE),
         ("f(std::move(cw))", "const xvalue", "f(const Widget&)", RED)]


def table_rows():
    g = VGroup()
    for i, (call, cat, pick, col) in enumerate(TABLE):
        r = VGroup(T(call, 22, FG, mono=True), T(cat, 22, col), T(pick, 22, YELLOW, mono=True))
        for j, x in enumerate((-5.6, -1.2, 1.9)):
            r[j].move_to([x, 1.55 - 0.62 * i, 0], aligned_edge=LEFT)
        g.add(r)
    return g


class Table(Sec):
    SID = "table"

    def body(self):
        t = title("./overloads: who gets called")
        hd = VGroup(T("call", 20, DIM), T("category", 20, DIM), T("chosen (real output)", 20, DIM))
        for j, x in enumerate((-5.6, -1.2, 1.9)):
            hd[j].move_to([x, 2.2, 0], aligned_edge=LEFT)
        rows = table_rows()
        self.add(t)
        self.L(0, FadeIn(hd))
        for i in range(5):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        b = hl(VGroup(*[rows[i][1] for i in (2, 3, 4)]), GREEN)
        self.L(6, Create(b))


class ConstMove(Sec):
    SID = "constmove"

    def body(self):
        t = title("./overloads: who gets called")
        hd = VGroup(T("call", 20, DIM), T("category", 20, DIM), T("chosen (real output)", 20, DIM))
        for j, x in enumerate((-5.6, -1.2, 1.9)):
            hd[j].move_to([x, 2.2, 0], aligned_edge=LEFT)
        rows = table_rows()
        for r in rows[:5]:
            r.set_opacity(0.35)
        self.add(t, hd, *rows[:5])
        b = hl(rows[5], RED)
        self.L(0, FadeIn(rows[5], shift=RIGHT * 0.2), Create(b))
        ty = T("std::move(cw) has type  const Widget&&", 22, FG, mono=True).next_to(rows, DOWN, buff=0.35).set_x(0)
        self.L(1, FadeIn(ty, shift=UP * 0.2))
        fb = T("Widget&& cannot bind it  ->  falls back to const Widget&", 22, YELLOW).next_to(ty, DOWN, buff=0.2)
        self.L(2, FadeIn(fb, shift=UP * 0.2))
        w = chip("std::move on const = silent copy", RED, 22).move_to(VGroup(ty, fb))
        self.L(3, [FadeOut(ty), FadeOut(fb)], FadeIn(w, scale=1.1))


class Pair(Sec):
    SID = "pair"

    def body(self):
        t = title("The usual pair: copy or move")
        c = code(["void g(const Widget&) { puts(\"  -> g(const Widget&)  (copy)\"); }",
                  "void g(Widget&&)      { puts(\"  -> g(Widget&&)       (move)\"); }"],
                 20, head="demo/two.cpp (excerpt)")
        pb = T("std::vector<T>:   void push_back(const T& value);\n                  void push_back(T&& value);", 22, PURPLE, mono=True)
        out = term(["$ ./two", "g(w)", "  -> g(const Widget&)  (copy)", "g(Widget{})",
                    "  -> g(Widget&&)       (move)", "g(std::move(w))", "  -> g(Widget&&)       (move)"],
                   20, head=ENV)
        k = T("the argument's category\npicks copy or move,\nat compile time", 26, YELLOW)
        low = VGroup(out, k).arrange(RIGHT, buff=0.8)
        fit_below(VGroup(c, low).arrange(DOWN, buff=0.35), t)
        pb.move_to(low)
        hide(out, 3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(pb, shift=UP * 0.2))
        b = hl(VGroup(*out.lines[1:3]), BLUE)
        self.L(2, FadeOut(pb), FadeIn(out), Create(b))
        self.L(3, show(out, 3, 7), Transform(b, hl(VGroup(*out.lines[3:7]), GREEN)))
        self.L(4, FadeIn(k, shift=LEFT * 0.2))


class Named(Sec):
    SID = "named"

    def body(self):
        t = title("A named rvalue reference is an lvalue")
        c = code(["void sink(Widget&& w) {",
                  "    f(w);             // w has a name: it is an lvalue",
                  "    f(std::move(w));",
                  "}",
                  "sink(Widget{});"], 22, head="demo/overloads.cpp (excerpt, puts lines removed)")
        out = term(["$ ./overloads        # last 4 lines",
                    "inside sink: f(w)", "  -> f(Widget&)",
                    "inside sink: f(std::move(w))", "  -> f(Widget&&)"], 22, head=ENV)
        why = T("only the last use\nshould move", 26, YELLOW)
        tc = VGroup(T("type:      Widget&&", 26, BLUE, mono=True), T("category:  lvalue", 26, PURPLE, mono=True))
        tc.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        low = VGroup(out, VGroup(why, tc).arrange(DOWN, buff=0.5, aligned_edge=LEFT)).arrange(RIGHT, buff=0.7)
        fit_below(VGroup(c, low).arrange(DOWN, buff=0.35, aligned_edge=LEFT), t)
        tc.move_to(why, aligned_edge=UP + LEFT)
        hide(out, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(c.lines[0], c.lines[4]))
        self.L(1, Create(b))
        self.L(2, FadeIn(out), show(out, 1, 3), Transform(b, VGroup(hl(c.lines[1], RED), hl(out.lines[2], RED))))
        self.L(3, show(out, 3, 5), Transform(b, VGroup(hl(c.lines[2], GREEN), hl(out.lines[4], GREEN))))
        self.L(4, FadeIn(why, shift=LEFT * 0.2))
        self.L(5, [FadeOut(why), FadeIn(tc)])


PIN = ["struct Pinned {",
       "    Pinned()              { std::puts(\"Pinned()\"); }",
       "    Pinned(const Pinned&) = delete;",
       "    Pinned(Pinned&&)      = delete;",
       "    ~Pinned()             { std::puts(\"~Pinned()\"); }",
       "    int v = 7;",
       "};",
       "Pinned make() { return Pinned{}; }",
       "",
       "Pinned p = make();",
       "Pinned q = Pinned(Pinned(Pinned()));",
       "const Pinned& r = Pinned{};   // lifetime extended"]


class Elision(Sec):
    SID = "elision"

    def body(self):
        t = title("C++17: guaranteed copy elision")
        self.add(t)
        old = box("C++11/14 prvalue", 4.0, 1.0, DIM, size=24, sub="a temporary object", subsize=18)
        new = box("C++17 prvalue", 5.4, 1.0, GREEN, size=24, sub="an initializer for the result object", subsize=18)
        VGroup(old, new).arrange(RIGHT, buff=1.2).next_to(t, DOWN, buff=0.8)
        oa = arrow(old, new)
        self.L(0, FadeIn(old), [GrowArrow(oa), FadeIn(new)])
        self.L(1, Indicate(new, color=GREEN))
        c = code(PIN, 19, head="demo/elision.cpp (excerpt)").next_to(t, DOWN, buff=0.3)
        b = hl(VGroup(c.lines[2], c.lines[3]), RED)
        self.L(2, [FadeOut(old), FadeOut(new), FadeOut(oa)], FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(3, Transform(b, VGroup(hl(c.lines[7], GREEN), hl(VGroup(c.lines[9], c.lines[10]), GREEN))))
        err = term(["$ g++ -std=c++14 elision.cpp -o elision14      # shortened",
                    "elision.cpp:12:24: error: use of deleted function 'Pinned::Pinned(Pinned&&)'",
                    "elision.cpp:15:21: error: use of deleted function 'Pinned::Pinned(Pinned&&)'",
                    "elision.cpp:16:38: error: use of deleted function 'Pinned::Pinned(Pinned&&)'"],
                   18, head=ENV)
        ok = T("$ g++ -std=c++17 elision.cpp -o elision      (no output: it compiles)", 18, GREEN, mono=True)
        grp = VGroup(ok, err).arrange(DOWN, aligned_edge=LEFT, buff=0.25).next_to(t, DOWN, buff=0.4)
        self.L(4, [FadeOut(c), FadeOut(b)], FadeIn(ok), FadeIn(err, shift=UP * 0.2))
        rule = chip("C++14: elision optional, move ctor must exist.   C++17: guaranteed.", YELLOW, 20)
        rule.next_to(grp, DOWN, buff=0.45)
        self.L(5, FadeIn(rule, shift=UP * 0.2))


class ElisionOut(Sec):
    SID = "elision_out"

    def body(self):
        t = title("./elision: one object each")
        out = term(["$ ./elision", "Pinned()", "Pinned()", "p.v = 7", "Pinned()",
                    "r.v = 7, then main ends", "~Pinned()", "~Pinned()", "~Pinned()"], 22, head=ENV)
        out.next_to(t, DOWN, buff=0.3).to_edge(LEFT, buff=0.8)
        src = VGroup(*[T(s, 22, c, mono=True) for s, c in (("<- Pinned p = make();", BLUE),
                                                           ("<- Pinned q = Pinned(Pinned(Pinned()));", PURPLE),
                                                           ("<- const Pinned& r = Pinned{};", YELLOW))])
        xr = out.get_right()[0] + 0.4
        for i, ln in zip(range(3), (1, 2, 4)):
            src[i].move_to([xr, out.lines[ln].get_y(), 0], aligned_edge=LEFT)
        hide(out, 1)
        self.add(t)
        self.L(0, FadeIn(out))
        self.L(1, show(out, 1, 2), FadeIn(src[0], shift=LEFT * 0.2))
        self.L(2, show(out, 2, 4), FadeIn(src[1], shift=LEFT * 0.2))
        self.L(3, show(out, 4, 6), FadeIn(src[2], shift=LEFT * 0.2))
        b = hl(VGroup(*out.lines[6:9]), GREEN)
        note = T("r, q, p destroyed at the end of main\n(reverse order of construction)", 22, GREEN)
        note.move_to([xr, VGroup(*out.lines[6:9]).get_y(), 0], aligned_edge=LEFT)
        self.L(4, show(out, 6, 9), Create(b), FadeIn(note))


class Materialize(Sec):
    SID = "materialize"

    def body(self):
        t = title("Temporary materialization", "prvalue  ->  xvalue  ([conv.rval])")
        self.add(t)
        pv = box("prvalue", 2.6, 0.8, GREEN, size=24, sub="initializer")
        xv = box("xvalue", 2.6, 0.8, PURPLE, size=24, sub="real object")
        VGroup(pv, xv).arrange(RIGHT, buff=3.5).next_to(t, DOWN, buff=0.5)
        a = arrow(pv, xv, color=FG)
        self.L(0, FadeIn(pv), GrowArrow(a), FadeIn(xv))
        cases = VGroup(T("1.  bind to a reference:     const Pinned& r = Pinned{};", 22, FG, mono=True),
                       T("2.  access a member:         S{}.m            // xvalue", 22, FG, mono=True),
                       T("3.  discard the result:      make();", 22, FG, mono=True))
        cases.arrange(DOWN, aligned_edge=LEFT, buff=0.3).next_to(VGroup(pv, xv), DOWN, buff=0.6)
        for i in range(3):
            self.L(i + 1, FadeIn(cases[i], shift=RIGHT * 0.2))
        self.L(4, Indicate(xv, color=PURPLE, scale_factor=1.2))


class Pessimize(Sec):
    SID = "pessimize"

    def body(self):
        t = title("Mistake: return std::move(local)")
        c = code(["std::string build() {",
                  "    std::string s = \"a fairly long string, no small-string buffer\";",
                  "    return std::move(s);",
                  "}"], 20, head="demo/pessimize.cpp (excerpt)")
        xv = T("std::move(s) is an xvalue, not the name s", 24, PURPLE)
        nr = T("NRVO (build s in the caller) works only for  return s;", 24, FG)
        mid = VGroup(xv, nr).arrange(DOWN, buff=0.2)
        w = term(["$ g++ -std=c++17 -Wall -c pessimize.cpp -o pessimize.o",
                  "pessimize.cpp:7:21: warning: moving a local object in a return",
                  "  statement prevents copy elision [-Wpessimizing-move]",
                  "pessimize.cpp:7:21: note: remove 'std::move' call"],
                 19, head=ENV + "  (shortened, warning line wrapped)")
        fix = chip("write  return s;  (implicit move if no elision)", GREEN, 22)
        fit_below(VGroup(c, w, fix).arrange(DOWN, buff=0.3), t)
        mid.move_to(VGroup(w, fix))
        self.add(t)
        b = hl(c.lines[2], RED)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(xv, shift=UP * 0.2))
        self.L(2, FadeIn(nr, shift=UP * 0.2))
        self.L(3, FadeOut(mid), FadeIn(w, shift=UP * 0.2))
        self.L(4, FadeIn(fix, shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("categories", "lvalue, xvalue, prvalue: identity x movable", BLUE),
                ("tools", "decltype((e)) prints it; std::move only casts to xvalue", PURPLE),
                ("binding", "T& lvalues, const T& all, T&& rvalues; named T&& is an lvalue", YELLOW),
                ("C++17", "prvalue = initializer: return by value needs no copy or move", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.4, 0.75, c, size=22), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.28, aligned_edge=LEFT).next_to(t, DOWN, buff=0.4)
        if g.width > 13.4:
            g.scale_to_fit_width(13.4)
        g.set_x(0)
        self.L(0, FadeIn(t, run_time=0.5))
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp04: references and const correctness", BLUE, 22).next_to(g, DOWN, buff=0.4)
        self.L(5, FadeIn(nx, shift=UP * 0.2))
