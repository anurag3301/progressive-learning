"""cpp16 scenes. Terminal text is copied from demo/out.txt (the real run of demo/run.sh on a small VPS:
Ubuntu 24.04, g++ 13.3, binutils, x86-64). Code panels are excerpts; shortened or re-wrapped ones say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Circle, RoundedRectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def cross(m, color=RED):
    return Line(m.get_corner(UP + LEFT), m.get_corner(DOWN + RIGHT), color=color, stroke_width=6)


def intro_card(n, big, size=56):
    kick = T(f"SYSTEMS PROGRAMMING  ·  C++  ·  {n}", 20, BLUE, weight="BOLD")
    name = T(big, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    return kick, name, bar


def recap(sec, lines, nxt):
    """One line per sentence from sentence 1 on; the last sentence shows the next video."""
    cols = [BLUE, YELLOW, RED, GREEN, PURPLE]
    rows = stack(*[T(s, 28, c) for s, c in zip(lines, cols)], buff=0.42, aligned_edge=LEFT)
    n = chip(nxt, BLUE, 24)
    fit(stack(rows, n, buff=0.6))
    return rows, n


MAX = ["template <typename T>", "T max_of(T a, T b) {", "    return a < b ? b : a;", "}"]


def cutter(s="T", c=DIM, r=0.75):
    """The cookie cutter: an empty outline."""
    o = Circle(radius=r, color=c, stroke_width=9)
    return VGroup(o, T(s, 30, c).move_to(o))


def cookie(s, c, r=0.75):
    """A cookie: the same shape, filled."""
    o = Circle(radius=r, color=c, fill_color=c, fill_opacity=0.35, stroke_width=4)
    t = T(s, 24)
    if t.width > 1.7 * r:
        t.scale_to_fit_width(1.7 * r)
    return VGroup(o, t.move_to(o))


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card(16, "Templates: write it once", 52)
        c = [code([f"{x} max_of({x} a, {x} b) {{", "    return a < b ? b : a;", "}"], 22, head="hand-written example")
             for x in ("int", "double", "string")]
        r = row(*c, buff=0.4)
        fit(stack(kick, big, bar, r, buff=0.65), top=3.3)
        self.L(0)
        self.L(1, FadeIn(c[0]))
        self.L(2, FadeIn(c[1]))
        self.L(3, FadeIn(c[2]))
        self.L(4, Create(h := hl(VGroup(c[0].lines[1], c[1].lines[1], c[2].lines[1]))))
        self.L(5, Transform(h, hl(VGroup(c[0].lines[1], c[1].lines[1], c[2].lines[1]), RED)))
        self.L(6, FadeOut(h))
        self.L(7, [FadeIn(kick), Write(big, run_time=1.4)], GrowFromEdge(bar, LEFT))


class Cutter(Sec):
    SID = "cutter"

    def body(self):
        t = title("A cookie cutter")
        k = cutter(" ", r=0.95).move_to([-4.0, 0.6, 0])
        a = cookie("chocolate", PURPLE, 0.95).move_to([0.6, 0.6, 0])
        b = cookie("ginger", YELLOW, 0.95).move_to([4.2, 0.6, 0])
        ar = arrow(k, a, how="right")
        lk = T("template", 27, BLUE).next_to(k, DOWN, buff=0.35)
        ld = T("dough = a type", 27, YELLOW).move_to([2.4, 2.1, 0])
        lc = T("real functions", 27, GREEN).next_to(VGroup(a, b), DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(k))
        self.L(1)
        self.L(2, GrowArrow(ar))
        self.L(3)
        self.L(4, FadeIn(a))
        self.L(5, FadeIn(b))
        self.L(6, up(lk))
        self.L(7, up(ld))
        self.L(8, up(lc))


class Template(Sec):
    SID = "template"

    def body(self):
        t = title("The larger of two, as a template")
        c = code(MAX, 28, head="demo/inst.cpp (excerpt)")
        k = cutter()
        n = T("only the cutter: no function yet", 25, DIM)
        g = row(k, n, buff=0.6)
        fit(stack(c, g, buff=0.55))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2)
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[1], BLUE)))
        self.L(5)
        self.L(6, Transform(h, hl(c.lines[2], GREEN)))
        self.L(7, FadeOut(h), FadeIn(k))
        self.L(8, up(n))
        self.L(9)


class Use(Sec):
    SID = "use"

    def body(self):
        t = title("Three kinds of dough")
        c = code(["max_of(3, 7)", "max_of(2.5, 1.5)", "max_of(std::string(\"pear\"), std::string(\"apple\"))"], 23, head="demo/inst.cpp (excerpts)")
        k = [cookie(s, col) for s, col in (("int", GREEN), ("double", BLUE), ("string", PURPLE))]
        r = row(cutter(), *k, buff=0.9)
        n = chip("instantiation: make me a real one", YELLOW, 25)
        fit(stack(c, r, n, buff=0.5))
        hide(c)
        c.lines[0].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), show(c, 0))
        self.L(2, show(c, 1))
        self.L(3, show(c, 2))
        self.L(4)
        self.L(5, FadeIn(r[0]), *[FadeIn(m, run_time=0.7) for m in k])
        self.L(6, up(n))
        self.L(7)


class Symbols(Sec):
    SID = "symbols"

    def body(self):
        t = title("Looking at the cookies")
        p = term(["$ nm -C inst.o | grep max_of", "0000000000000000 W int max_of<int>(int, int)",
                  "0000000000000000 W double max_of<double>(double, double)"], 23, head="g++ -O0 inst.cpp  # shortened, string version left out")
        k = row(*[cookie(s, col, 0.85) for s, col in (("int", GREEN), ("double", BLUE), ("string", PURPLE))], buff=1.0)
        fit(stack(p, k, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, show(p, 1))
        self.L(4, show(p, 2))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(k))
        self.L(8)
        self.L(9)


class Deduce(Sec):
    SID = "deduce"

    def body(self):
        t = title("How does it know T?")
        a = row(chip("max_of(1, 2)", BLUE, 26), T("T = int", 27, GREEN), buff=0.7)
        b = row(chip("max_of(1, 2.5)", BLUE, 26), T("int?  double?", 27, RED), buff=0.7)
        p = term(["error: no matching function for call to 'max_of(int, double)'",
                  "note: deduced conflicting types for parameter 'T' ('int' and 'double')"], 21, head="g++ deduce.cpp  # shortened")
        f = chip("max_of<double>(1, 2.5)", GREEN, 26)
        fit(stack(a, b, p, f, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a[0]), up(a[1]))
        self.L(3, FadeIn(b[0]))
        self.L(4, up(b[1]))
        self.L(5, FadeIn(p))
        self.L(6, Create(hl(p.lines[1], RED)))
        self.L(7)
        self.L(8, up(f))


class Box(Sec):
    SID = "box"

    def body(self):
        t = title("A class can be a template")
        c = code(["template <typename T>", "struct Box {", "    T value;", "    T get() const { return value; }", "    void set(T v) { value = v; }", "};"],
                 23, head="demo/inst.cpp  # shortened")
        r = stack(row(chip("Box<int>", GREEN, 25), chip("Box<string>", PURPLE, 25), buff=0.5),
                  row(chip("vector<int>", GREEN, 25), chip("vector<string>", PURPLE, 25), buff=0.5), buff=0.7)
        fit(row(c, r, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(2, up(r[0][0]))
        self.L(3, FadeOut(h), up(r[0][1]))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(r[1][0]), up(r[1][1]))
        self.L(8)
        self.L(9)


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("You only get what you ask for")
        c = code(["void twice() { value = value + value; }"], 23, head="demo/lazy.cpp: inside Box")
        d = code(["struct NoPlus { int n; };", "Box<NoPlus> b{{5}};"], 23, head="demo/lazy.cpp (excerpts)")
        p = term(["$ g++ -std=c++20 lazy.cpp -o lazy && ./lazy && echo \"lazy: compiled and ran\"", "lazy: compiled and ran"], 20, head=ENV)
        fit(stack(c, d, p, buff=0.5))
        hide(d)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2)
        self.L(3, FadeOut(h), FadeIn(d))
        self.L(4, show(d, 1))
        self.L(5, FadeIn(p))
        self.L(6, show(p, 1), Create(hl(p.lines[1], GREEN)))
        self.L(7, c.animate.set_opacity(0.3))
        self.L(8)
        self.L(9)


class Error(Sec):
    SID = "error"

    def body(self):
        t = title("Reading a template error")
        c = code(["b.twice();"], 24, head="demo/lazy.cpp, line 16")
        p = term(["In instantiation of 'void Box<T>::twice() [with T = NoPlus]':", "lazy.cpp:16:12:   required from here",
                  "lazy.cpp:8:34: error: no match for 'operator+'"], 22, head="g++ -DCALL_TWICE lazy.cpp  # shortened")
        n = chip("look for: required from here", GREEN, 26)
        fit(stack(c, p, n, buff=0.65))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, Create(h := hl(p.lines[2], RED)))
        self.L(4, Transform(h, hl(p.lines[0], BLUE)))
        self.L(5, Transform(h, hl(p.lines[1], GREEN)))
        self.L(6)
        self.L(7, Create(hl(c.lines[0], GREEN)))
        self.L(8)
        self.L(9, up(n))


class Header(Sec):
    SID = "header"

    def body(self):
        t = title("The classic mistake")
        a = code(["template <typename T>", "T twice(T x);"], 20, head="split.h")
        b = code(["template <typename T>", "T twice(T x) {", "    return x + x;", "}"], 20, head="split.cpp (excerpt)")
        d = code(["#include \"split.h\"", "...", "twice(21)"], 20, head="use_split.cpp  # shortened")
        r = row(a, b, d, buff=0.5, aligned_edge=UP)
        p = term(["$ g++ -std=c++20 split.cpp use_split.cpp -o split", "undefined reference to `int twice<int>(int)'"], 22, head=SHORT)
        fit(stack(r, p, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(a))
        self.L(4, FadeIn(b))
        self.L(5, FadeIn(d))
        self.L(6)
        self.L(7, FadeIn(p), show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(8)
        self.L(9)


def room(name, x):
    r = RoundedRectangle(width=5.0, height=3.0, corner_radius=0.15, color=DIM, stroke_width=3).move_to([x, 0.7, 0])
    return VGroup(r, T(name, 23, DIM, mono=True).next_to(r, UP, buff=0.12))


class HeaderWhy(Sec):
    SID = "header_why"

    def body(self):
        t = title("They never met")
        a, b = room("split.cpp", -3.2), room("use_split.cpp", 3.2)
        k = cutter(r=0.8).move_to([-3.2, 0.9, 0])
        d = VGroup(T("dough: int", 27, YELLOW), T("one cookie, please", 21, DIM)).arrange(DOWN, buff=0.2).move_to([3.2, 0.9, 0])
        e = term(["$ echo \"split.o symbols: [$(nm -C split.o)]\"", "split.o symbols: []"], 20, head=ENV)
        fit(e, top=-1.0)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, FadeIn(k))
        self.L(2)
        self.L(3, FadeIn(e), Create(h := hl(e.lines[1], RED)))
        self.L(4, FadeIn(d))
        self.L(5, Indicate(k, color=DIM))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9)
        self.L(10)


class HeaderFix(Sec):
    SID = "header_fix"

    def body(self):
        t = title("Keep the cutter in the header")
        a = chip("whole template in the header", GREEN, 28)
        c = code(["template int twice<int>(int);"], 25, head="or: the last line of split.cpp")
        p = term(["$ g++ -std=c++20 -DEXPLICIT split.cpp use_split.cpp -o split && ./split", "42"], 21, head=ENV)
        fit(stack(a, c, p, buff=0.75))
        hide(p)
        self.add(t)
        self.L(0, up(a))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(c))
        self.L(6, Create(hl(c.lines[0])))
        self.L(7, FadeIn(p), show(p, 1))


class Twice(Sec):
    SID = "twice"

    def body(self):
        t = title("Two files, the same cookie")
        s = " W int max_of<int>(int, int)"
        p = term(["$ nm -C tu_a.o | grep max_of", "0000000000000000" + s, "$ nm -C tu_b.o | grep max_of", "0000000000000000" + s,
                  "$ g++ tu_a.o tu_b.o -o tu && nm -C tu | grep max_of", "0000000000001169" + s], 23, head=SHORT)
        k = row(cookie("int", GREEN, 0.6), cookie("int", GREEN, 0.6), buff=0.7)
        fit(stack(p, k, buff=0.5))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, show(p, 0, 2))
        self.L(4, show(p, 2, 4))
        self.L(5, FadeIn(k))
        self.L(6, [Create(h := hl(p.lines[1][17:18], buff=0.05)), Create(h2 := hl(p.lines[3][17:18], buff=0.05))])
        self.L(7)
        self.L(8, [FadeOut(h), FadeOut(h2)], show(p, 4, 6), Create(hl(p.lines[5], GREEN)))
        self.L(9)
        self.L(10, FadeOut(k[1], shift=RIGHT * 0.8))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("Who does the baking?")
        a = box("while you compile", 5.2, 1.5, YELLOW, size=27, sub="one function per type, per file", subsize=19)
        b = box("while it runs", 5.2, 1.5, GREEN, size=27, sub="nothing left to do", subsize=19)
        fit(row(a, b, buff=1.2))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b), FadeIn(a))
        self.L(2, Indicate(a, color=YELLOW, scale_factor=1.05))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)


class Special(Sec):
    SID = "special"

    def body(self):
        t = title("An extra cutter")
        c = code(["template <typename T> struct Describe     { ... };", "template <> struct Describe<bool>         { ... };",
                  "template <typename T> struct Describe<T*> { ... };"], 23, head="demo/spec.cpp  # bodies left out")
        p = term(["$ ./spec", "Describe<int>:    some type", "Describe<bool>:   bool, specialized", "Describe<char*>:  a pointer"], 23, head=SHORT)
        fit(stack(c, p, buff=0.6))
        hide(c)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, show(c, 1), Create(h := hl(c.lines[1])))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[0], BLUE)))
        self.L(6, show(c, 2), Transform(h, hl(c.lines[2], GREEN)))
        self.L(7, FadeIn(p))
        self.L(8, show(p, 1), show(p, 2), show(p, 3))
        self.L(9, FadeOut(h))


class Typename(Sec):
    SID = "typename"

    def body(self):
        t = title("Trust me, it's a type")
        c = code(["template <typename C>", "void first(const C& c) {", "    C::const_iterator it = c.begin();", "}"], 23, head="demo/twophase.cpp  # shortened")
        p = term(["error: need 'typename' before 'C::const_iterator'", "  because 'C' is a dependent scope"], 21, head="g++  # shortened, re-wrapped")
        f = code(["    typename C::const_iterator it = c.begin();"], 23, head="fixed")
        fit(stack(c, p, f, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(2, FadeIn(p))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[2][4:21], RED)))
        self.L(5)
        self.L(6, FadeIn(f), Create(hl(f.lines[0][4:12], GREEN)))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        r, n = recap(self, ["a template is a cutter, not a cookie", "one real function per type",
                            "only what you ask for", "templates live in headers", "long error? \"required from here\""],
                     "next: type deduction")
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, FadeIn(r[i], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7, up(n))
