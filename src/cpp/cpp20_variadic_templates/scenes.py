"""cpp20 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
g++ 13.3, clang 18, x86-64). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, SurroundingRectangle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Transform,
    VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, clang 18)"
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


def bag(labels, w=2.0, h=0.9, size=24, col=GREEN):
    """Items in a dashed-looking frame: the pack."""
    items = row(*[box(s, w, h, c, size=size) for s, c in labels], buff=0.25)
    frame = SurroundingRectangle(items, color=DIM, buff=0.25, corner_radius=0.15)
    return VGroup(frame, items)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  20", 20, BLUE, weight="BOLD")
        big = T("As many arguments as you like", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = box("printf", 3.6, 1.1, RED, size=30, sub="can crash", subsize=19)
        b = box("our log", 3.6, 1.1, GREEN, size=30, sub="won't even compile", subsize=19)
        r = row(a, b, buff=1.8)
        fit(stack(kick, big, bar, r, buff=0.6), top=3.3)
        ar = arrow(a, b, how="right")
        b[1][1].set_opacity(0)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(a[0]), FadeIn(a[1][0]))
        self.L(1)
        self.L(2, FadeIn(a[1][1]))
        self.L(3, GrowFromEdge(bar, LEFT), [GrowArrow(ar), FadeIn(b)])
        self.L(4)
        self.L(5, b[1][1].animate.set_opacity(1))


class Crash(Sec):
    SID = "crash"

    def body(self):
        t = title("Two swapped words")
        c = code(['std::printf("x = %d, name = %s\\n", "Ada", 42);'], 27, head="demo/printf_bad.cpp (excerpt)")
        w = term(["warning: format ‘%d’ expects argument of type ‘int’,",
                  "         but argument 2 has type ‘const char*’"], 23, head="g++ -Wall  # shortened, line wrapped")
        p = term(["$ ./printf_bad", "Segmentation fault (core dumped)"], 23, head=ENV)
        fit(stack(c, w, p, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(VGroup(*c.lines[0][-10:-2]), RED)))
        self.L(3, FadeIn(w))
        self.L(4, FadeIn(p))
        self.L(5, show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(6)
        self.L(7)


class Labels(Sec):
    SID = "labels"

    def body(self):
        t = title("Parcels with no labels")
        ls = T("the list says:", 24, DIM)
        l = row(ls, chip("a number", YELLOW, 24), chip("a name", YELLOW, 24), buff=0.6)
        p1, p2 = box("?", 2.6, 1.2, DIM, size=34), box("?", 2.6, 1.2, DIM, size=34)
        ps = row(p1, p2, buff=0.9)
        belt = Line(LEFT * 5, RIGHT * 5, color=DIM, stroke_width=6)
        q = stack(ps, belt, buff=0.08)
        n = chip("42 is not the address of a text", RED, 25)
        fit(stack(l, q, n, buff=0.75))
        a, b = T("text", 28, BLUE).move_to(p1), T("int", 28, GREEN).move_to(p2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(q))
        self.L(2)
        self.L(3, FadeIn(l))
        self.L(4, p2[0].animate.set_stroke(RED))
        self.L(5, up(n))
        self.L(6, [FadeOut(p1[1]), FadeOut(p2[1]), FadeIn(a), FadeIn(b)],
               [p1[0].animate.set_stroke(BLUE), p2[0].animate.set_stroke(GREEN)])
        self.L(7)
        self.L(8)


class Goal(Sec):
    SID = "goal"

    def body(self):
        t = title("What we'd like to write")
        s = 'tl::log("x = {}, name = {}", 42, "Ada");'
        c = code([s], 29, head="demo/log.cpp (excerpt)")
        q = chip("how many arguments?", YELLOW, 26)
        b = box("a special bag", 4.4, 1.1, GREEN, size=28)
        fit(stack(c, q, b, buff=0.8))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[0][8:22]))))
        self.L(2, Transform(h, hl(VGroup(*c.lines[0][23:31]), GREEN)))
        self.L(3)
        self.L(4, FadeOut(h), up(q))
        self.L(5, FadeIn(b))


class Pack(Sec):
    SID = "pack"

    def body(self):
        t = title("A parameter pack is a bag")
        c = code(["template <class... Ts>", "void show(Ts&&... args)"], 29, head="demo/basics.cpp (excerpt)")
        b = bag([("7", BLUE), ("3.5", GREEN), ("\"abc\"", PURPLE)], size=28)
        l = T("args", 26, FG, mono=True)
        n1, n2 = chip("args[1]   doesn't work", RED, 24), chip("sizeof...(args)   works", GREEN, 24)
        fit(stack(c, row(l, b, buff=0.4), row(n1, n2, buff=0.8), buff=0.5))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, [FadeOut(h), FadeIn(l), FadeIn(b[0])])
        self.L(4)
        self.L(5, FadeIn(b[1]))
        self.L(6)
        self.L(7, up(n1))
        self.L(8, up(n2))


class Look(Sec):
    SID = "look"

    def body(self):
        t = title("Look into the bag")
        c = code(["show();", "show(42);", "show(n, 3.5, \"abc\");"], 27, head="demo/basics.cpp (excerpt)")
        p = term(["0 args: void show(Ts&& ...) [with Ts = {}]",
                  "1 args: void show(Ts&& ...) [with Ts = {int}]",
                  "3 args: void show(Ts&& ...) [with Ts = {int&, double, const char (&)[4]}]"], 23,
                 head="$ ./basics  # shortened")
        fit(stack(c, p, buff=0.6))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), FadeIn(p))
        self.L(2, Create(h := hl(c.lines[0])), show(p, 0))
        self.L(3, Transform(h, hl(c.lines[1])), show(p, 1))
        self.L(4, Transform(h, hl(c.lines[2])))
        self.L(5, show(p, 2), Create(hl(VGroup(*p.lines[2][-30:]), GREEN)))
        self.L(6)


class Dots(Sec):
    SID = "dots"

    def body(self):
        t = title("... and the same for all the others")
        c = code(["add(sq(xs)...)"], 36, head="demo/expand.cpp (excerpt)")
        b = row(*[box(str(i), 1.5, 0.85, BLUE, size=28) for i in (1, 2, 3)], buff=1.1)
        s = row(*[box(f"sq({i})", 1.9, 0.85, GREEN, size=26) for i in (1, 2, 3)], buff=0.7)
        n = chip("1 + 4 + 9 = 14", YELLOW, 28)
        fit(stack(c, b, s, n, buff=0.5))
        for x, y in zip(b, s):
            x.set_x(y.get_x())
        ars = [arrow(x, y, how="down") for x, y in zip(b, s)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(VGroup(*c.lines[0][-4:-1]))))
        self.L(2)
        self.L(3, Transform(h, hl(VGroup(*c.lines[0][4:10]))))
        self.L(4, FadeIn(b))
        self.L(5, *[[GrowArrow(a), FadeIn(y)] for a, y in zip(ars, s)])
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(s, color=GREEN))


class Recursion(Sec):
    SID = "recursion"

    def body(self):
        t = title("The old way: peel an onion")
        c = code(["template <class T, class... Rest>",
                  "void print(const T& first, const Rest&... rest) {",
                  "    std::cout << first;",
                  "    print(rest...);",
                  "}"], 23, head="demo/recursive.cpp (shortened)")
        names = ["print<int, double, char [6], char>", "print<double, char [6], char>", "print<char [6], char>", "print<char>", "print()"]
        g = VGroup(*[T(s, 21, FG, mono=True) for s in names]).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        hd = T("from nm -C recursive0, shortened and sorted", 16, DIM, mono=True)
        r = stack(hd, g, buff=0.18, aligned_edge=LEFT)
        fit(stack(c, r, buff=0.35))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[2])))
        self.L(3, Transform(h, hl(c.lines[3])))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(hd))
        self.L(6, *[FadeIn(x, run_time=0.5) for x in g[:4]])
        self.L(7, FadeIn(g[4]))
        self.L(8)
        self.L(9)


class Fold(Sec):
    SID = "fold"

    def body(self):
        t = title("A fold")
        c = code(["template <class... Ts>", "auto sum(Ts... xs) { return (xs + ...); }"], 28,
                 head="demo/folds.cpp (excerpt, line wrapped)")
        its = VGroup()
        for i in (1, 2, 3, 4):
            its.add(box(str(i), 1.1, 0.9, BLUE, size=30))
            if i < 4:
                its.add(T("+", 34, YELLOW, weight="BOLD"))
        its.arrange(RIGHT, buff=0.35)
        res = row(its, T("=", 34, FG), box("10", 1.4, 0.9, GREEN, size=30), buff=0.4)
        fit(stack(c, res, buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(VGroup(*its[::2])))
        self.L(2, FadeIn(c), Create(hl(VGroup(*c.lines[1][-10:-2]))))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(VGroup(*its[1::2])))
        self.L(6, [FadeIn(res[1]), FadeIn(res[2])])
        self.L(7)
        self.L(8)


class Empty(Sec):
    SID = "empty"

    def body(self):
        t = title("The sum of nothing")
        a = code(["return (xs + ...);"], 28, head="demo/empty_bad.cpp (excerpt)")
        p = term(["empty_bad.cpp:2:58: error: fold of empty expansion over operator+"], 22, head="g++  # shortened")
        b = code(["return (0 + ... + xs);"], 28, head="demo/folds.cpp (excerpt)")
        n = chip("sum0() = 0", GREEN, 26)
        r = row(b, n, buff=0.9)
        fit(stack(a, p, r, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5, Create(hl(VGroup(*b.lines[0][7:8]), GREEN)))
        self.L(6, up(n))


class Comma(Sec):
    SID = "comma"

    def body(self):
        t = title("The comma fold: a loop over the bag")
        c = code(["((std::cout << xs << ' '), ...);"], 31, head="demo/folds.cpp (excerpt)")
        b = row(*[box(s, 2.0, 0.9, col, size=28) for s, col in (("1", BLUE), ("two", GREEN), ("3", PURPLE), ("c", YELLOW))], buff=0.5)
        ar = Line(b.get_left(), b.get_right(), color=DIM, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2)
        p = term(["1 two 3 c"], 26, head="$ ./folds  # shortened")
        g = stack(b, ar, buff=0.25)
        fit(stack(c, g, p, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(VGroup(*c.lines[0][1:20]))))
        self.L(3, Transform(h, hl(VGroup(*c.lines[0][20:24]))))
        self.L(4, FadeOut(h), FadeIn(p))
        self.L(5, FadeIn(b))
        self.L(6)
        self.L(7, Create(ar))


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("Who goes first?")
        a = code(["consume(say(xs)...);"], 27, head="function arguments")
        b = code(["(say(xs), ...);"], 27, head="comma fold")
        hd = [T("GCC", 25, BLUE), T("Clang", 25, PURPLE)]
        cs = [chip("3 2 1", RED, 28), chip("1 2 3", GREEN, 28), chip("1 2 3", GREEN, 28), chip("1 2 3", GREEN, 28)]
        fit(stack(a, b, buff=0.9, aligned_edge=LEFT))
        VGroup(a, b).shift(LEFT * 2.9 + DOWN * 0.15)
        for i, m in enumerate(cs):
            m.move_to([2.2 + 2.6 * (i % 2), (a if i < 2 else b)[1].get_y(), 0])
        for h, x in zip(hd, (2.2, 4.8)):
            h.move_to([x, a.get_top()[1] + 0.35, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, Create(h := hl(VGroup(*a.lines[0][8:15]))))
        self.L(3)
        self.L(4, FadeIn(hd[0]), FadeIn(cs[0]))
        self.L(5, Indicate(cs[0], color=RED))
        self.L(6, FadeIn(hd[1]), FadeIn(cs[1]))
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9, FadeIn(b), [FadeIn(cs[2]), FadeIn(cs[3])])
        self.L(10)


BODY = ["auto one = [&](const auto& a) {",
        "    std::size_t hole = f.s.find(\"{}\", pos);",
        "    std::cout << f.s.substr(pos, hole - pos) << a;",
        "    pos = hole + 2;",
        "};",
        "(one(args), ...);",
        "std::cout << f.s.substr(pos) << '\\n';"]


class Body(Sec):
    SID = "body"

    def body(self):
        t = title("The heart of our log")
        c = code(BODY, 26, head="demo/log.hpp (shortened)")
        fit(c)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(VGroup(*c.lines[0:5]), BLUE)))
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4, Transform(h, hl(c.lines[3])))
        self.L(5, Transform(h, hl(c.lines[5], GREEN)))
        self.L(6)
        self.L(7, Transform(h, hl(c.lines[6])))
        self.L(8, FadeOut(h))


class Walk(Sec):
    SID = "walk"

    def body(self):
        t = title("One call, step by step")
        c = code(['tl::log("x = {}, name = {}", 42, "Ada");'], 27, head="demo/log.cpp (excerpt)")
        b = bag([("42", BLUE), ("\"Ada\"", GREEN)], size=28)
        parts = [T(s, 34, col, mono=True) for s, col in (("x =", FG), ("42", BLUE), (", name =", FG), ("Ada", GREEN))]
        o = row(*parts, buff=0.25)
        fr = SurroundingRectangle(o, color=DIM, buff=0.3, corner_radius=0.1)
        out = VGroup(fr, o)
        p = term(["user root moved to (3, 4)"], 25, head="$ ./log  # shortened")
        fit(stack(c, b, out, p, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(b))
        self.L(2, b[1][0][0].animate.set_stroke(YELLOW))
        self.L(3, Create(fr), FadeIn(parts[0]), 0.6, FadeIn(parts[1]))
        self.L(4, [b[1][0].animate.set_opacity(0.25), b[1][1][0].animate.set_stroke(YELLOW)])
        self.L(5, FadeIn(parts[2]))
        self.L(6, FadeIn(parts[3]))
        self.L(7, b[1][1].animate.set_opacity(0.25))
        self.L(8, fr.animate.set_stroke(GREEN))
        self.L(9, FadeIn(p))
        self.L(10)
        self.L(11)


class Holes(Sec):
    SID = "holes"

    def body(self):
        t = title("Two holes, one value")
        c = code(['tl::log("x = {}, y = {}", 1);'], 27, head="demo/log_bad1.cpp (excerpt)")
        k = code(["consteval fmt(const char* str) : s(str) {",
                  "    if (count_holes(s) != sizeof...(Ts))",
                  '        throw "log: number of {} does not match number of arguments";',
                  "}"], 23, head="demo/log.hpp (excerpt)")
        p = term(["log.hpp:23:13: error: expression ‘<throw-expression>’ is not a constant expression"], 21,
                 head="g++  # shortened")
        fit(stack(c, k, p, buff=0.3))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, FadeIn(k))
        self.L(4, Create(h := hl(VGroup(*k.lines[0][:9]))))
        self.L(5, Transform(h, hl(k.lines[1])))
        self.L(6)
        self.L(7, FadeIn(p))
        self.L(8, Transform(h, hl(k.lines[2], RED)))
        self.L(9)


class Secret(Sec):
    SID = "secret"

    def body(self):
        t = title("Something that can't be printed")
        c = code(["struct Secret { int key; };", "...", 'tl::log("value {}", Secret{7});'], 25, head="demo/log_bad2.cpp (excerpt)")
        k = code(["template <Printable... Ts>"], 25, head="demo/log.hpp (excerpt)")
        p = term(["log_bad2.cpp:7:12: error: no matching function for call to ‘log(const char [9], Secret)’"], 21,
                 head="g++  # shortened")
        n = chip("Secret: not printable", RED, 24)
        r = row(k, n, buff=0.9)
        fit(stack(c, p, r, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[2])))
        self.L(3, FadeOut(h), FadeIn(p))
        self.L(4, FadeIn(k), Create(hl(VGroup(*k.lines[0][9:21]))))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Real(Sec):
    SID = "real"

    def body(self):
        t = title("In real code: std::format")
        c = code(['auto s = std::format("x = {}, y = {}", 1);'], 28, head="demo/format_bad.cpp (excerpt)")
        a, b = box("our log", 4.0, 1.1, BLUE, size=28, sub="to understand it", subsize=19), box("std::format", 4.0, 1.1, GREEN, size=28, sub="to use it", subsize=19)
        n = chip("two holes, one value: doesn't compile", RED, 24)
        fit(stack(row(a, b, buff=1.4), c, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1)
        self.L(2, FadeIn(b))
        self.L(3, FadeIn(c))
        self.L(4, up(n))
        self.L(5, Indicate(b, color=GREEN))
        self.L(6)
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("a pack", "a bag, and each thing keeps its type", BLUE),
                 ("...", "and the same for all the others", YELLOW),
                 ("a comma fold", "walks through the bag, left to right", GREEN),
                 ("a check", "turns a crash into an error message", RED)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.4, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next: how exceptions really work", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5)
        self.L(6, up(nx))
