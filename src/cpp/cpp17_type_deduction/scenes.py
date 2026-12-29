"""cpp17 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
g++ 13.3, clang 18, x86-64). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Transform,
    VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, clang 18)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.5, -2.45


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def hide(p, start=1):
    for ln in p.lines[start:]:
        ln.set_opacity(0)


def show(p, a, b=None):
    return VGroup(*p.lines[a:b or a + 1]).animate.set_opacity(1)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  17", 20, BLUE, weight="BOLD")
        big = T("What does auto really pick?", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = code(["auto a = something;"], 32, head="example (hand-written)")
        q = chip("a = ?", YELLOW, 28)
        fit(stack(kick, big, bar, c, q, buff=0.45), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(c))
        self.L(1)
        self.L(2)
        self.L(3, up(q))
        self.L(4, q[0].animate.set_stroke(RED))
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6)


class Everywhere(Sec):
    SID = "everywhere"

    def body(self):
        t = title("The compiler plays detective")
        c = code(["max_of(1, 2);",
                  "auto it = m.find(key);",
                  "for (auto s : names) { }"], 26, head="example (hand-written)")
        a = box("what you pass in", 3.8, 1.0, BLUE, size=24, sub="1 and 2", subsize=20)
        d = box("the compiler", 3.4, 1.0, YELLOW, size=24)
        r = box("the type", 3.4, 1.0, GREEN, size=24, sub="T = int", subsize=20)
        fit(stack(c, row(a, d, r, buff=1.1), buff=0.9))
        a1, a2 = arrow(a, d, how="right"), arrow(d, r, how="right")
        hide(c)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(a), [GrowArrow(a1), FadeIn(d)], [GrowArrow(a2), FadeIn(r)])
        self.L(2, Indicate(d, color=YELLOW))
        self.L(3)
        self.L(4)
        self.L(5, show(c, 1))
        self.L(6, show(c, 2))
        self.L(7)


class Three(Sec):
    SID = "three"

    def body(self):
        t = title("Three suspects")
        x = box("27", 2.4, 1.1, BLUE, size=34)
        cx = box("27", 2.4, 1.1, RED, size=34)
        lx, lc = T("int x", 24, BLUE, mono=True), T("const int cx", 24, RED, mono=True)
        lr = chip("const int& rx", PURPLE, 24)
        g1, g2 = stack(x, lx, buff=0.2), stack(cx, lc, buff=0.2)
        r = row(g1, g2, lr, buff=1.5, aligned_edge=UP)
        lr.set_y(cx.get_y())
        c = code(["auto a = rx;"], 32, head="demo/td.cpp (excerpt)")
        q = chip("the type of a?", YELLOW, 26)
        fit(stack(r, row(c, q, buff=0.9), buff=0.9))
        ar = arrow(lr, cx, color=PURPLE, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g1))
        self.L(2, FadeIn(g2))
        self.L(3, FadeIn(lr))
        self.L(4, GrowArrow(ar))
        self.L(5, up(c))
        self.L(6, up(q))
        self.L(7)


TD_SRC = ["template <typename T> class TD;",
          "...",
          "auto a = rx;          // ?",
          "TD<decltype(a)> ta;"]
TD_A = "td.cpp:12:21: error: aggregate ‘TD<int> ta’ has incomplete type and cannot be defined"
TD_B = "td.cpp:13:21: error: aggregate ‘TD<const int&> tb’ has incomplete type and cannot be defined"
TD_CMD = "$ g++ -std=c++20 -c td.cpp 2>&1 | grep error"


class Confess(Sec):
    SID = "confess"

    def body(self):
        t = title("Make the compiler say it")
        c = code(TD_SRC, 25, head="demo/td.cpp (shortened)")
        p = term([TD_CMD, TD_A], 20, head=SHORT)
        n = chip("a is a plain int", GREEN, 28)
        fit(stack(c, p, n, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3, Transform(h, hl(c.lines[3])))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(p))
        self.L(6, show(p, 1))
        self.L(7, Create(hl(p.lines[1], GREEN)))
        self.L(8, up(n))


class Photocopy(Sec):
    SID = "photocopy"

    def body(self):
        t = title("The sign belongs to the original")
        o = box("the painting", 4.0, 2.2, YELLOW, size=28)
        k = box("your photocopy", 4.0, 2.2, BLUE, size=28)
        s = chip("do not touch", RED, 22)
        s2 = chip("draw on it, it's yours", GREEN, 22)
        l1, l2 = T("rx", 26, YELLOW, mono=True), T("auto a = rx;", 26, BLUE, mono=True)
        g1, g2 = stack(s, o, l1, buff=0.22), stack(s2, k, l2, buff=0.22)
        fit(row(g1, g2, buff=2.4))
        ar = arrow(o, k, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(o), up(s))
        self.L(2, GrowArrow(ar), FadeIn(k))
        self.L(3)
        self.L(4, up(s2))
        self.L(5, Indicate(s, color=RED))
        self.L(6, [FadeIn(l1), FadeIn(l2)])
        self.L(7)
        self.L(8)


def suspects(form, answers, col):
    """Three rows: argument, arrow, what the parameter becomes (from the ./deduce output)."""
    names = [("int x", BLUE), ("const int cx", RED), ("const int& rx", PURPLE)]
    rows = VGroup()
    for (n, c), a in zip(names, answers):
        left = box(n, 3.6, 0.72, c, size=22)
        right = box(a, 3.6, 0.72, col, size=22)
        rows.add(row(left, right, buff=2.2))
    return rows.arrange(DOWN, buff=0.25)


class ByValue(Sec):
    SID = "by_value"

    def body(self):
        t = title("By value: always a copy")
        c = code(["template <typename T> void by_value(T param);"], 24, head="demo/deduce.cpp (simplified)")
        g = suspects("f(T)", ["int", "int", "int"], GREEN)
        fit(stack(c, g, buff=0.6))
        ars = [arrow(r[0], r[1], how="right") for r in g]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        for i in range(3):
            self.L(2 + i, FadeIn(g[i][0]), GrowArrow(ars[i]), FadeIn(g[i][1]))
        self.L(5, Create(hl(VGroup(*[r[1] for r in g]), YELLOW)))
        self.L(6)


class ByRef(Sec):
    SID = "by_ref"

    def body(self):
        t = title("One more character: &")
        c = code(["template <typename T> void by_ref(T& param);"], 24, head="demo/deduce.cpp (simplified)")
        g = suspects("f(T&)", ["int&", "const int&", "const int&"], GREEN)
        n = chip("a copy drops the const, a reference keeps it", YELLOW, 24)
        fit(stack(c, g, n, buff=0.4))
        ars = [arrow(r[0], r[1], how="right") for r in g]
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, FadeIn(g[0][0]), GrowArrow(ars[0]), FadeIn(g[0][1]))
        self.L(3, FadeIn(g[1][0]), GrowArrow(ars[1]), FadeIn(g[1][1]))
        self.L(4, g[1][1][0].animate.set_stroke(RED))
        self.L(5)
        self.L(6, [FadeIn(g[2]), GrowArrow(ars[2])])
        self.L(7, up(n))
        self.L(8)


class AutoSame(Sec):
    SID = "auto_same"

    def body(self):
        t = title("auto is T with another name")
        c1 = code(["auto  a1 = rx;"], 30)
        c2 = code(["auto& a2 = rx;"], 30)
        r1, r2 = box("int", 3.6, 0.9, GREEN, size=26), box("const int&", 3.6, 0.9, RED, size=26)
        w1, w2 = T("a copy", 24, GREEN), T("the original", 24, RED)
        g1, g2 = row(c1, r1, w1, buff=0.9), row(c2, r2, w2, buff=0.9)
        n = chip("auto  =  \"a copy, please\"", YELLOW, 26)
        g = stack(g1, g2, buff=0.6, aligned_edge=LEFT)
        fit(stack(g, n, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c1), FadeIn(r1), FadeIn(w1))
        self.L(3, FadeIn(c2), FadeIn(r2), FadeIn(w2))
        self.L(4)
        self.L(5, up(n))
        self.L(6, Create(hl(c2, YELLOW)))


class Quiz(Sec):
    SID = "quiz"

    def body(self):
        t = title("A quick quiz")
        c = code(["const int cx = 42;",
                  "const int& rx = cx;",
                  "auto a = rx;          // ?",
                  "auto& b = rx;         // ?"], 26, head="demo/td.cpp (excerpt)")
        g1, g2 = chip("int", GREEN, 24), chip("const int&", RED, 24)
        p = term([TD_CMD, TD_A, TD_B], 20, head=SHORT)
        fit(stack(c, p, buff=0.5))
        for g, i in ((g1, 2), (g2, 3)):
            g.scale(0.85).next_to(c, RIGHT, buff=0.35).set_y(c.lines[i].get_y())
        g2.shift(DOWN * 0.12)
        g1.shift(UP * 0.12)
        VGroup(g1, g2).align_to(g1, LEFT)
        g2.align_to(g1, LEFT)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1], PURPLE)))
        self.L(2, Transform(h, hl(c.lines[2])))
        self.L(3, FadeIn(g1))
        self.L(4, Transform(h, hl(c.lines[3])))
        self.L(5)
        self.L(6, FadeIn(g2))
        self.L(7, FadeOut(h), FadeIn(p))
        self.L(8, show(p, 1), 0.6, show(p, 2))
        self.L(9)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("Where it bites: loops")
        c1 = code(["for (auto s : names)", "    s += '!';"], 26, head="example (hand-written)")
        c2 = code(["for (auto& s : names)", "    s += '!';"], 26, head="example (hand-written)")
        c3 = code(["for (const auto& s : names)", "    print(s);"], 26, head="example (hand-written)")
        n1, n2, n3 = chip("changes a copy", RED, 24), chip("changes the real name", GREEN, 24), chip("only looks", BLUE, 24)
        rows = [row(c, n, buff=0.8) for c, n in ((c1, n1), (c2, n2), (c3, n3))]
        fit(stack(*rows, buff=0.35, aligned_edge=LEFT))
        for n in (n2, n3):
            n.align_to(n1, LEFT)
        x = max(c.get_right()[0] for c in (c1, c2, c3)) + 0.6
        for n in (n1, n2, n3):
            n.shift(RIGHT * (x - n.get_left()[0]))
        VGroup(*rows).set_x(0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c1))
        self.L(3)
        self.L(4, up(n1))
        self.L(5, FadeIn(c2), up(n2))
        self.L(6, FadeIn(c3))
        self.L(7, up(n3))


class TwoAmps(Sec):
    SID = "two_amps"

    def body(self):
        t = title("auto&& takes anything")
        c1, c2 = code(["auto&& a3 = x;"], 30), code(["auto&& a4 = 27;"], 30)
        r1, r2 = box("int&", 3.0, 0.9, BLUE, size=26), box("int&&", 3.0, 0.9, PURPLE, size=26)
        w1, w2 = T("x itself", 24, BLUE), T("the temporary", 24, PURPLE)
        g1, g2 = row(c1, r1, w1, buff=0.9), row(c2, r2, w2, buff=0.9)
        n = chip("for generic code that passes things along", DIM, 24)
        fit(stack(stack(g1, g2, buff=0.6, aligned_edge=LEFT), n, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c1), FadeIn(r1), FadeIn(w1))
        self.L(4, FadeIn(c2), FadeIn(r2), FadeIn(w2))
        self.L(5, up(n))
        self.L(6)


FLAGS = "std::vector<bool> flags() { return {true, false, true}; }"
PX_B = "auto b = flags()[0];  b is std::_Bit_reference"
PX_C = "bool c = flags()[0];  c = 1"


class Proxy(Sec):
    SID = "proxy"

    def body(self):
        t = title("A bool that isn't a bool")
        c = code([FLAGS, "...", "auto b = flags()[0];"], 22, head="demo/ctad.cpp (excerpt)")
        p = term(["$ ./ctad", PX_B], 22, head=SHORT)
        bits = row(*[box(v, 0.8, 0.8, BLUE, size=26) for v in "101"], buff=0)
        h = box("helper object", 3.4, 0.8, PURPLE, size=22)
        fit(stack(c, p, row(h, bits, buff=1.6), buff=0.45))
        ar = arrow(h, bits, color=PURPLE, how="right")
        hide(c)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, show(c, 1, 3))
        self.L(3)
        self.L(4, FadeIn(p))
        self.L(5, show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(6, FadeIn(bits))
        self.L(7)
        self.L(8, FadeIn(h), GrowArrow(ar))


class ProxyDies(Sec):
    SID = "proxy_dies"

    def body(self):
        t = title("A note with an old address")
        b = box("b", 2.6, 1.1, PURPLE, size=30, sub="remembers a place", subsize=17)
        v = box("temporary vector", 4.4, 1.1, BLUE, size=26)
        g = row(b, v, buff=2.4)
        c1 = code(["auto b = flags()[0];"], 26, head="demo/ctad.cpp (excerpt)")
        c2 = code(["bool c = flags()[0];"], 26, head="demo/ctad.cpp (excerpt)")
        n1, n2 = chip("undefined behaviour", RED, 24), chip("c = 1", GREEN, 24)
        fit(stack(g, row(c1, n1, buff=0.8), row(c2, n2, buff=0.8), buff=0.55))
        x = c1.get_left()[0]
        c2.align_to(c1, LEFT)
        n2.align_to(n1, LEFT)
        ar = arrow(b, v, color=PURPLE, how="right")
        gone = T("gone", 28, RED, weight="BOLD").move_to(v)
        self.add(t)
        self.L(0, FadeIn(c1))
        self.L(1, FadeIn(v))
        self.L(2, [FadeOut(v[1]), v[0].animate.set_stroke(DIM, opacity=0.5), FadeIn(gone)])
        self.L(3, FadeIn(b), GrowArrow(ar))
        self.L(4)
        self.L(5, up(n1))
        self.L(6, FadeIn(c2))
        self.L(7, up(n2))
        self.L(8)


class Exact(Sec):
    SID = "exact"

    def body(self):
        t = title("Pass on exactly what you got")
        c = code(["template <typename C, typename I>",
                  "decltype(auto) at(C&& c, I i) { return std::forward<C>(c)[i]; }",
                  "...",
                  "at(v, 1) = 20;"], 23, head="demo/dangle.cpp (excerpt)")
        cs = row(*[box(v, 1.3, 1.0, BLUE, size=32) for v in "123"], buff=0)
        p = term(["$ ./dangle", "v[1]  = 20"], 23, head=SHORT)
        fit(stack(c, row(cs, p, buff=1.2), buff=0.7))
        hide(p)
        new = T("20", 32, GREEN, weight="BOLD").move_to(cs[1])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(cs), Create(h := hl(c.lines[3])))
        self.L(3)
        self.L(4, Transform(h, hl(VGroup(*c.lines[1][:14]), PURPLE)))
        self.L(5)
        self.L(6, cs[1][0].animate.set_stroke(GREEN))
        self.L(7, FadeIn(p), [FadeOut(cs[1][1]), FadeIn(new), show(p, 1)])


class Parens(Sec):
    SID = "parens"

    def body(self):
        t = title("One pair of parentheses")
        a = code(["decltype(auto) ok() {", "    int value = 42;", "    return value;", "}"], 24, head="demo/dangle.cpp (excerpt)")
        b = code(["decltype(auto) bad() {", "    int value = 42;", "    return (value);", "}"], 24, head="demo/dangle.cpp (excerpt)")
        na, nb = chip("int: a copy", GREEN, 24), chip("int&: a reference", RED, 24)
        w = chip("value dies when the function ends", RED, 24)
        g = row(stack(a, na, buff=0.3), stack(b, nb, buff=0.3), buff=0.7)
        fit(stack(g, w, buff=0.5))
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)])
        self.L(1)
        self.L(2, Create(hl(a.lines[2], GREEN)), up(na))
        self.L(3, Create(hl(b.lines[2], RED)))
        self.L(4)
        self.L(5, up(nb))
        self.L(6, Indicate(b.lines[1], color=YELLOW))
        self.L(7, up(w))


class Crash(Sec):
    SID = "crash"

    def body(self):
        t = title("One bug, two compilers")
        g = term(["$ ./dangle", "ok()  = 42", "Segmentation fault (core dumped)"], 21, head="built with g++  # shortened")
        k = term(["$ ./dangle_clang", "ok()  = 42", "bad() = 42"], 21, head="built with clang++  # shortened")
        r = row(g, k, buff=0.6, aligned_edge=UP)
        w = term(["dangle.cpp:13:13: warning: reference to local variable ‘value’ returned"],
                 20, head="g++  # shortened")
        fit(stack(r, w, buff=0.8))
        hide(g)
        hide(k)
        self.add(t)
        self.L(0, FadeIn(g), show(g, 1))
        self.L(1, show(g, 2), Create(hl(g.lines[2], RED)))
        self.L(2, FadeIn(k))
        self.L(3, show(k, 1, 3), Create(hl(k.lines[2], YELLOW)))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(w))
        self.L(8)


class Advice(Sec):
    SID = "advice"

    def body(self):
        t = title("In real life")
        q = box("Do I want a copy?", 5.2, 1.0, YELLOW, size=28)
        y, n = box("auto", 3.8, 1.0, GREEN, size=30, sub="yes", subsize=18), box("auto&", 3.8, 1.0, BLUE, size=30, sub="no", subsize=18)
        r = row(y, n, buff=1.6)
        l = row(chip("not sure?  TD<decltype(a)>", PURPLE, 22), chip("it matters?  write the type", GREEN, 22), buff=0.6)
        fit(stack(q, r, l, buff=0.8))
        a1, a2 = arrow(q, y, how="down"), arrow(q, n, how="down")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(q), GrowArrow(a1), FadeIn(y))
        self.L(3, GrowArrow(a2), FadeIn(n))
        self.L(4, up(l[0]))
        self.L(5)
        self.L(6, up(l[1]))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("auto", "a copy: no const, no reference", GREEN), ("auto&", "the original, and the const stays", BLUE),
                 ("vector<bool>", "hands you a helper, not a bool", YELLOW),
                 ("decltype(auto)", "exact, so no parentheses around a local", RED)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.4, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next: work done before the program starts", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5)
        self.L(6, up(nx))
