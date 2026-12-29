"""cpp18 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
g++ 13.3, clang 18, x86-64). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Rectangle, SurroundingRectangle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Transform,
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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  18", 20, BLUE, weight="BOLD")
        big = T("Work done before the start", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = box("your code", 3.0, 1.1, BLUE, size=26)
        b = box("the compiler", 3.4, 1.1, YELLOW, size=26)
        c = box("your program", 3.4, 1.1, GREEN, size=26)
        r = row(a, b, c, buff=1.2)
        n = chip("256 numbers, already there", GREEN, 26)
        fit(stack(kick, big, bar, r, n, buff=0.5), top=3.3)
        a1, a2 = arrow(a, b, how="right"), arrow(b, c, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(r), GrowArrow(a1), GrowArrow(a2)])
        self.L(1, Indicate(b, color=YELLOW))
        self.L(2)
        self.L(3)
        self.L(4, GrowFromEdge(bar, LEFT))
        self.L(5, up(n))


class CheatSheet(Sec):
    SID = "cheat_sheet"

    def body(self):
        t = title("The card on your desk")
        q = box("7 x 8 = ?", 3.4, 1.2, YELLOW, size=34)
        w = box("work it out", 3.4, 1.2, RED, size=26, sub="every time", subsize=20)
        rows = VGroup(*[T(s, 30, FG, mono=True) for s in ("7 x 6 = 42", "7 x 7 = 49", "7 x 8 = 56", "7 x 9 = 63")])
        rows.arrange(DOWN, buff=0.25)
        card = VGroup(SurroundingRectangle(rows, color=GREEN, buff=0.4, corner_radius=0.12), rows)
        fit(row(stack(q, w, buff=0.7), card, buff=2.2))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(q))
        self.L(2, FadeIn(w))
        self.L(3, FadeIn(card))
        self.L(4, Create(hl(rows[2], YELLOW)))
        self.L(5)
        self.L(6)
        self.L(7)


class Checksum(Sec):
    SID = "checksum"

    def body(self):
        t = title("A checksum: CRC-32")
        a = box("data", 2.6, 1.1, BLUE, size=28, sub="hello", subsize=20)
        f = box("CRC-32", 2.8, 1.1, YELLOW, size=28)
        r = box("3610a686", 3.2, 1.1, GREEN, size=28)
        g = row(a, f, r, buff=1.3)
        s = row(*[box(str(i + 1), 0.8, 0.7, RED, size=22) for i in range(8)], buff=0.12)
        sl = T("8 small steps for every byte", 24, RED)
        n = chip("a byte has 256 values: do each one once", GREEN, 24)
        fit(stack(g, stack(sl, s, buff=0.2), n, buff=0.6))
        a1, a2 = arrow(a, f, how="right"), arrow(f, r, how="right")
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1, [FadeIn(a), GrowArrow(a1)], [GrowArrow(a2), FadeIn(r)])
        self.L(2, Indicate(r, color=RED))
        self.L(3)
        self.L(4, FadeIn(sl), FadeIn(s))
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class Choices(Sec):
    SID = "choices"

    def body(self):
        t = title("Who fills in the card?")
        o = [box(a, 3.9, 1.5, c, size=25, sub=b, subsize=18) for a, b, c in (
            ("at the start", "every start pays", RED), ("paste the numbers", "nobody can check them", RED),
            ("the compiler", "runs our code", GREEN))]
        r = row(*o, buff=0.4)
        nums = code(["00000000 77073096 ... 256 of these"], 26, head="the pasted table  # shortened")
        fit(stack(r, nums, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(o[0]))
        self.L(2)
        self.L(3, FadeIn(o[1]))
        self.L(4, up(nums))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(nums))
        self.L(8, FadeIn(o[2]))


TABLE = ["constexpr std::array<std::uint32_t, 256> make_table() {",
         "    std::array<std::uint32_t, 256> t{};",
         "    for (std::uint32_t i = 0; i < 256; ++i) {",
         "        std::uint32_t c = i;",
         "        for (int k = 0; k < 8; ++k)",
         "            c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;",
         "        t[i] = c;",
         "    }",
         "    return t;",
         "}"]


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("The code that makes the card")
        c = code(TABLE, 23, head="demo/crc.cpp (excerpt)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[2])))
        self.L(2, Transform(h, hl(VGroup(*c.lines[4:6]))))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[6], GREEN)))
        self.L(5, Transform(h, hl(VGroup(*c.lines[0][:9]), PURPLE)))
        self.L(6)


class OneLine(Sec):
    SID = "one_line"

    def body(self):
        t = title("The line where it happens")
        c = code(["constexpr auto table = make_table();"], 32, head="demo/crc.cpp (excerpt)")
        a = box("the compiler", 3.8, 1.2, YELLOW, size=26, sub="runs the loops", subsize=19)
        b = box("table", 3.8, 1.2, GREEN, size=28, sub="256 finished numbers", subsize=19)
        n = chip("must be ready now, and can't be changed", PURPLE, 24)
        fit(stack(c, row(a, b, buff=1.8), n, buff=0.65))
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(hl(VGroup(*c.lines[0][:9]), PURPLE)))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(a), [GrowArrow(ar), FadeIn(b)])
        self.L(5)
        self.L(6, up(n))


class Use(Sec):
    SID = "use"

    def body(self):
        t = title("Using the card")
        ls = row(*[box(ch, 1.0, 1.0, BLUE, size=32) for ch in "hello"], buff=0.15)
        m = box("so far", 3.0, 1.1, YELLOW, size=26)
        tb = VGroup(*[Rectangle(width=2.6, height=0.36, color=DIM, stroke_width=2) for _ in range(6)]).arrange(DOWN, buff=0)
        tl = T("the table (just a picture)", 20, GREEN)
        tg = stack(tb, tl, buff=0.15)
        g = row(stack(ls, m, buff=1.1), tg, buff=2.6)
        n = chip("5 letters, 5 looks", GREEN, 26)
        fit(stack(g, n, buff=0.5))
        ar = arrow(m, tb, how="right")
        spots = [1, 4, 0, 3, 2]                     # illustration only, not real indexes
        self.add(t)
        self.L(0, FadeIn(tg))
        self.L(1, FadeIn(ls))
        self.L(2, ls[0][0].animate.set_stroke(YELLOW))
        self.L(3, FadeIn(m))
        self.L(4, GrowArrow(ar), FadeIn(d := hl(tb[spots[0]], GREEN, 0)))
        self.L(5, Indicate(m, color=GREEN))
        self.L(6, [ls[0][0].animate.set_stroke(DIM), ls[1][0].animate.set_stroke(YELLOW)])
        self.L(7, Transform(d, hl(tb[spots[1]], GREEN, 0)), Indicate(m, color=GREEN))
        self.L(8, up(n), [x[0].animate.set_stroke(DIM) for x in ls[1:]])
        self.L(9)


class Checks(Sec):
    SID = "checks"

    def body(self):
        t = title("A test that can't be forgotten")
        c = code(['static_assert(crc32("123456789") == 0xCBF43926);'], 27, head="demo/crc.cpp (excerpt)")
        a = box("right", 3.6, 1.1, GREEN, size=28, sub="the program builds", subsize=19)
        b = box("wrong", 3.6, 1.1, RED, size=28, sub="no program at all", subsize=19)
        fit(stack(c, row(a, b, buff=1.6), buff=1.1))
        a1, a2 = arrow(c[1], a, how="down"), arrow(c[1], b, how="down")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(VGroup(*c.lines[0][14:32]))))
        self.L(3, Transform(h, hl(VGroup(*c.lines[0][34:44]))))
        self.L(4, FadeOut(h), FadeIn(a), GrowArrow(a1))
        self.L(5, FadeIn(b), GrowArrow(a2))
        self.L(6)


RUN = ["$ ./crc 123456789 hello",
       "check   cbf43926",
       "123456789 cbf43926",
       "hello   3610a686",
       "$ python3 -c 'import zlib; print(\"%08x\" % zlib.crc32(b\"hello\"))'",
       "3610a686"]


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Run it")
        p = term(RUN, 23, head=ENV)
        a, b = chip("the compiler did this one", YELLOW, 22), chip("the program did this one", BLUE, 22)
        fit(stack(p, row(a, b, buff=0.8), buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), [Create(hl(p.lines[1], YELLOW)), FadeIn(a)])
        self.L(2, show(p, 2, 4))
        self.L(3, [Create(hl(p.lines[3], BLUE)), FadeIn(b)])
        self.L(4, show(p, 4))
        self.L(5, show(p, 5), Create(hl(p.lines[5], GREEN)))
        self.L(6)
        self.L(7)


class Where(Sec):
    SID = "where"

    def body(self):
        t = title("Look inside the file")
        a = term(["$ nm -C -S crc | grep ' table'", "0000000000002020 0000000000000400 r table"], 23, head=ENV)
        b = term(["$ nm -C -S crc_rt | grep ' table'", "0000000000004040 0000000000000400 B table"], 23,
                 head="the version that fills the table at startup")
        na, nb = chip("r: read-only data, a finished card", GREEN, 24), chip("B: empty space, a blank card", RED, 24)
        fit(stack(stack(a, na, buff=0.2), stack(b, nb, buff=0.2), buff=0.45))
        hide(a)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, show(a, 1), Create(hl(a.lines[1], GREEN)))
        self.L(3, up(na))
        self.L(4, FadeIn(b))
        self.L(5, Create(hl(b.lines[1], RED)))
        self.L(6)
        self.L(7, up(nb))


class May(Sec):
    SID = "may"

    def body(self):
        t = title("Must, or may?")
        a = code(["constexpr auto table = make_table();"], 25, head="on a variable")
        b = code(["constexpr int fib(int n)"], 25, head="on a function")
        na, nb = chip("must", GREEN, 32), chip("may", YELLOW, 32)
        x = stack(row(a, na, buff=0.9), row(b, nb, buff=0.9), buff=0.5, aligned_edge=LEFT)
        f = box("\"I can cook tonight\"", 5.0, 1.0, PURPLE, size=26)
        fit(stack(x, f, buff=0.7))
        nb.align_to(na, LEFT)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), up(na))
        self.L(2, FadeIn(b), up(nb))
        self.L(3)
        self.L(4, up(f))
        self.L(5)
        self.L(6)


class When(Sec):
    SID = "when"

    def body(self):
        t = title("Asked twice, answered twice")
        c = code(["int a = fib(25);", "constexpr int b = fib(25);"], 27, head="demo/when.cpp (excerpt)")
        hd = [T(s, 24, DIM) for s in ("first", "second")]
        g = [box("GCC", 2.4, 0.8, BLUE, size=26), box("early", 2.8, 0.8, GREEN, size=24), box("early", 2.8, 0.8, GREEN, size=24)]
        k = [box("Clang", 2.4, 0.8, PURPLE, size=26), box("a normal call", 2.8, 0.8, YELLOW, size=22), box("early", 2.8, 0.8, GREEN, size=24)]
        rg, rk = row(*g, buff=0.6), row(*k, buff=0.6)
        rows = stack(rg, rk, buff=0.3)
        for h, m in zip(hd, g[1:]):
            h.next_to(m, UP, buff=0.18)
        tab = VGroup(rows, *hd)
        fit(stack(c, tab, buff=0.6))
        nt = T("built with -O0", 20, DIM).next_to(rg[0], UP, buff=0.18)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h1 := hl(c.lines[0])), Transform(h1, hl(c.lines[1])))
        self.L(3, FadeOut(h1), [FadeIn(g[0]), FadeIn(k[0]), FadeIn(nt), *[FadeIn(h) for h in hd]])
        self.L(4, [FadeIn(g[1]), FadeIn(g[2])])
        self.L(5, FadeIn(k[2]))
        self.L(6, FadeIn(k[1]))
        self.L(7)
        self.L(8, Create(h := hl(c.lines[0])))
        self.L(9)
        self.L(10, Transform(h, hl(c.lines[1], GREEN)))


class Only(Sec):
    SID = "only"

    def body(self):
        t = title("consteval: early, or not at all")
        c = code(["consteval int sq_ce(int x) { return x * x; }",
                  "...",
                  "int b = sq_ce(7);",
                  "int c = sq_ce(argc);"], 24, head="demo/immediate.cpp (excerpt)")
        p = term(["immediate.cpp:8:18: error: ‘argc’ is not a constant expression"], 21, head="g++  # shortened")
        w = row(chip("must", GREEN, 26), chip("may", YELLOW, 26), chip("only early", PURPLE, 26), buff=0.6)
        fit(stack(c, p, w, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[2], GREEN)))
        self.L(3, Transform(h, hl(c.lines[3], RED)))
        self.L(4, FadeIn(p))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(w[0]), FadeIn(w[1]), FadeIn(w[2]))
        self.L(8)


class Safety(Sec):
    SID = "safety"

    def body(self):
        t = title("Mistakes can't hide here")
        c = code(["constexpr int third(const int* p) { return p[3]; }",
                  "...",
                  "constexpr int arr[3] = {1, 2, 3};",
                  "constexpr int b = third(arr);"], 24, head="demo/ub.cpp (excerpt)")
        p = term(["ub.cpp:5:47: error: array subscript value ‘3’ is outside the bounds of array ‘arr’"], 20,
                 head="g++  # shortened")
        n = chip("only the values you try are checked", YELLOW, 24)
        fit(stack(c, p, n, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[3])))
        self.L(6, Transform(h, hl(c.lines[3], RED)))
        self.L(7, FadeIn(p))
        self.L(8)
        self.L(9)
        self.L(10, up(n))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("It isn't free")
        c = code(["constexpr long ok = sum(100000);", "constexpr long too_much = sum(1000000);"], 26,
                 head="demo/limit.cpp (excerpt)")
        p = term(["limit.cpp:4:5: error: ‘constexpr’ loop iteration count exceeds limit of 262144"], 20, head="g++  # shortened")
        a, b = chip("small tables, small checks", GREEN, 24), chip("big calculations", RED, 24)
        fit(stack(c, p, row(a, b, buff=0.8), buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(c), Create(h := hl(c.lines[0], GREEN)))
        self.L(5, Transform(h, hl(c.lines[1], RED)))
        self.L(6, FadeIn(p))
        self.L(7)
        self.L(8, FadeIn(a), 1.0, FadeIn(b))


def length(word):
    return ["template <typename T>",
            "std::size_t length(const T& x) {",
            f"    {word} (std::is_integral_v<T>)",
            "        return std::to_string(x).size();",
            "    else",
            "        return x.size();",
            "}"]


class TwoKinds(Sec):
    SID = "two_kinds"

    def body(self):
        t = title("The length of anything")
        c = code(length("if"), 24, head="demo/ifc.cpp (excerpt)")
        p = term(["ifc.cpp:15:18: error: request for member ‘size’ in ‘x’, which is of non-class type ‘const int’"],
                 20, head="g++  # shortened")
        fit(stack(c, p, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[3])), 1.2, Transform(h, hl(c.lines[5])))
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4, FadeIn(p))
        self.L(5, Transform(h, hl(c.lines[5], RED)))
        self.L(6)
        self.L(7)


class IfConstexpr(Sec):
    SID = "if_constexpr"

    def body(self):
        t = title("Skip the page that doesn't fit")
        c = code(length("if constexpr"), 24, head="demo/ifc.cpp (excerpt)")
        p = term(["$ ./ifc", "5 5"], 24, head=ENV)
        w = chip("inside a template only", YELLOW, 24)
        fit(stack(c, row(p, w, buff=0.7), buff=0.45))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[2], GREEN)))
        self.L(2)
        self.L(3, FadeOut(h), VGroup(*c.lines[4:6]).animate.set_opacity(0.25))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(p), show(p, 1))
        self.L(7)
        self.L(8, up(w))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("constexpr variable", "ready before the start", GREEN), ("constexpr function", "may run early, so ask for it", YELLOW),
                 ("undefined behaviour", "can't hide from the compiler here", RED),
                 ("if constexpr", "skips the page that doesn't fit", BLUE)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 4.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next: templates that say what they need", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5)
        self.L(6, up(nx))
