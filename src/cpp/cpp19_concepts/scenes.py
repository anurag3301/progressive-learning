"""cpp19 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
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
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  19", 20, BLUE, weight="BOLD")
        big = T("Templates that say what they need", 50, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = box("one tiny mistake", 4.0, 1.1, YELLOW, size=26)
        b = box("a wall of errors", 4.0, 1.1, RED, size=26)
        r = row(a, b, buff=1.8)
        n = chip("concepts", GREEN, 28)
        fit(stack(kick, big, bar, r, n, buff=0.5), top=3.3)
        ar = arrow(a, b, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(a))
        self.L(2, GrowArrow(ar), FadeIn(b))
        self.L(3)
        self.L(4, GrowFromEdge(bar, LEFT))
        self.L(5)
        self.L(6, up(n))


class Blender(Sec):
    SID = "blender"

    def body(self):
        t = title("A blender with no label")
        a, f = box("banana", 2.8, 1.0, GREEN, size=26), box("fork", 2.8, 1.0, RED, size=26)
        b = box("blender", 4.2, 2.6, BLUE, size=34)
        g = row(stack(a, f, buff=0.6), b, buff=2.4)
        fit(g, top=1.9)
        s = chip("food only", YELLOW, 24).next_to(b, UP, buff=0.12)
        a1 = arrow(a, b, how="right", max_stroke_width_to_length_ratio=9)
        a2 = arrow(f, b, how="right", max_stroke_width_to_length_ratio=9)
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1, FadeIn(a), GrowArrow(a1))
        self.L(2, FadeIn(f), GrowArrow(a2))
        self.L(3)
        self.L(4, b[0].animate.set_stroke(RED))
        self.L(5, b[0].animate.set_stroke(BLUE))
        self.L(6)
        self.L(7, up(s))
        self.L(8)


class Checksum(Sec):
    SID = "checksum"

    def body(self):
        t = title("Our blender: a checksum")
        a = box("Wikipedia", 3.4, 1.2, BLUE, size=28, sub="nine bytes", subsize=19)
        m = box("checksum", 3.2, 1.2, YELLOW, size=28, sub="two running sums", subsize=19)
        r = box("11e60398", 3.4, 1.2, GREEN, size=30)
        g = row(a, m, r, buff=1.2)
        n = chip("the right answer today: 11e6...", GREEN, 26)
        fit(stack(g, n, buff=1.0))
        a1, a2 = arrow(a, m, how="right"), arrow(m, r, how="right")
        self.add(t)
        self.L(0, FadeIn(m))
        self.L(1, [FadeIn(a[0]), GrowArrow(a1)], [GrowArrow(a2), FadeIn(r[0])])
        self.L(2, Indicate(m, color=YELLOW))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(a[1]))
        self.L(8, FadeIn(r[1]), up(n))
        self.L(9)


ANY = ["template <class R>",
       "std::uint32_t checksum_any(const R& r) {",
       "    std::uint32_t a = 1, b = 0;",
       "    for (auto x : r) {",
       "        a = (a + static_cast<unsigned char>(x)) % 65521;",
       "        b = (b + a) % 65521;",
       "    }",
       "    return b << 16 | a;",
       "}"]


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("Inside the blender")
        c = code(ANY, 24, head="demo/checksum.hpp (excerpt)")
        q = chip("what may R be?", RED, 26)
        fit(stack(c, q, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, Transform(h, hl(c.lines[3])))
        self.L(3, Transform(h, hl(VGroup(*c.lines[4:6]))))
        self.L(4, Transform(h, hl(c.lines[0], RED)))
        self.L(5, up(q))
        self.L(6)
        self.L(7)
        self.L(8, Transform(h, hl(c.lines[4])))


class Silent(Sec):
    SID = "silent"

    def body(self):
        t = title("The quiet mistake")
        c = code(["std::vector<int> wide{'W', 'i', 'k', 'i', 'p',",
                  "                      'e', 'd', 'i', 'a' + 256};",
                  "checksum_any(wide);"], 25, head="demo/good.cpp (excerpt, line wrapped)")
        p = term(["string           11e60398", "checksum_any(vector<int>) 11e60398"], 25, head="$ ./good  # shortened")
        n = chip("no error, no warning", RED, 26)
        fit(stack(c, p, n, buff=0.4))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[1])))
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4)
        self.L(5, FadeOut(h), up(n))
        self.L(6, FadeIn(p), show(p, 0, 2))
        self.L(7)
        self.L(8, Create(hl(VGroup(*p.lines[0:2]), RED)))
        self.L(9)
        self.L(10)


LOUD = ["checksum.hpp:14:18: error: invalid ‘static_cast’ from type",
        "    ‘std::__cxx11::basic_string<char>’ to type ‘unsigned char’"]


class Loud(Sec):
    SID = "loud"

    def body(self):
        t = title("The loud mistake")
        c = code(['std::list<std::string> names{"alice", "bob"};', "...", "return checksum_any(names);"], 25,
                 head="demo/bad.cpp (excerpt)")
        p = term(LOUD, 23, head="g++  # shortened, line wrapped")
        n = chip("line 14 of the library, not of our file", RED, 24)
        fit(stack(c, p, n, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[2])))
        self.L(3, FadeOut(h), FadeIn(p))
        self.L(4, Create(h := hl(VGroup(*p.lines[0][:19]), RED)))
        self.L(5)
        self.L(6, up(n))
        self.L(7, Transform(h, hl(p.lines[1])))
        self.L(8)
        self.L(9)
        self.L(10)


class Inside(Sec):
    SID = "inside"

    def body(self):
        t = title("Looking for the rule")
        b = [box("your call", 5.2, 0.8, BLUE, size=25), box("a library function", 5.2, 0.8, DIM, size=25),
             box("another one", 5.2, 0.8, DIM, size=25), box("the error is here", 5.2, 0.8, RED, size=25)]
        fit(stack(*b, buff=0.6))
        ars = [arrow(x, y, how="down") for x, y in zip(b, b[1:])]
        self.add(t)
        self.L(0, FadeIn(b[0]))
        self.L(1, GrowArrow(ars[0]), FadeIn(b[1]))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, [GrowArrow(ars[1]), FadeIn(b[2])], [GrowArrow(ars[2]), FadeIn(b[3])])
        self.L(6)
        self.L(7)


OLD = ["template <class R,",
       "          class V = std::remove_cvref_t<decltype(*std::begin(",
       "              std::declval<const R&>()))>,",
       "          std::enable_if_t<sizeof(V) == 1 &&",
       "              (std::is_integral_v<V> || std::is_same_v<V, std::byte>),",
       "              int> = 0>",
       "std::uint32_t checksum_sfinae(const R& r)"]


class OldWay(Sec):
    SID = "old_way"

    def body(self):
        t = title("The old trick")
        c = code(OLD, 23, head="demo/checksum.hpp (excerpt, lines wrapped)")
        n = chip("somewhere in here: bytes only", YELLOW, 24)
        fit(stack(c, n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3)
        self.L(4, up(n))
        self.L(5, Create(hl(VGroup(*c.lines[3:5]))))
        self.L(6)


BYTE = ["template <class T>",
        "concept Byte = (std::integral<T> && sizeof(T) == 1)",
        "               || std::same_as<T, std::byte>;"]
RNG = ["template <class R>",
       "concept ByteRange = std::ranges::input_range<R>",
       "               && Byte<std::ranges::range_value_t<R>>;"]
HEAD = "demo/checksum.hpp (excerpt, line wrapped)"


class Concept(Sec):
    SID = "concept"

    def body(self):
        t = title("A question with a name")
        c = code(BYTE, 26, head=HEAD)
        rows = [row(box(n, 3.6, 0.7, BLUE, size=23), box(a, 1.6, 0.7, col, size=23), buff=0.6)
                for n, a, col in (("char", "yes", GREEN), ("std::byte", "yes", GREEN), ("std::string", "no", RED))]
        g = stack(*rows, buff=0.2)
        fit(stack(c, g, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[1][:11]))))
        self.L(2)
        self.L(3, Transform(h, hl(VGroup(*c.lines[1][12:]))))
        self.L(4, Transform(h, hl(c.lines[2])))
        self.L(5, FadeOut(h))
        self.L(6, FadeIn(rows[0]), FadeIn(rows[1]), FadeIn(rows[2]))
        self.L(7)
        self.L(8)


class Door(Sec):
    SID = "door"

    def body(self):
        t = title("The sign on the lid")
        c = code(RNG, 24, head=HEAD)
        a = code(["template <class R>", "std::uint32_t checksum_any(const R& r)"], 24, head="before")
        b = code(["template <ByteRange R>", "std::uint32_t checksum(const R& r)"], 24, head="after")
        r = row(a, b, buff=0.5)
        fit(stack(c, r, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[1][:16]))))
        self.L(2, Transform(h, hl(VGroup(*c.lines[1][17:]))), 0.8, Transform(h, hl(c.lines[2])))
        self.L(3)
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(a), FadeIn(b))
        self.L(6, Create(hl(b.lines[0], GREEN)))
        self.L(7)
        self.L(8)
        self.L(9)


class Again(Sec):
    SID = "again"

    def body(self):
        t = title("The same mistake, with a sign")
        p = term(["bad.cpp:14:20: error: no matching function for call to ‘checksum(...)’",
                  "...",
                  "checksum.hpp:36:15: note: constraints not satisfied"], 23, head="g++  # shortened, type names cut")
        a = row(box("list of names", 4.0, 0.85, BLUE, size=24), box("not a ByteRange", 4.0, 0.85, RED, size=24), buff=1.4)
        b = row(box("vector of int", 4.0, 0.85, BLUE, size=24), box("not a ByteRange", 4.0, 0.85, RED, size=24), buff=1.4)
        fit(stack(p, stack(a, b, buff=0.35), buff=0.7))
        a1, a2 = arrow(a[0], a[1], how="right"), arrow(b[0], b[1], how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, Create(h := hl(VGroup(*p.lines[0][:14]), GREEN)))
        self.L(4)
        self.L(5)
        self.L(6, show(p, 1, 3), Transform(h, hl(p.lines[2], YELLOW)))
        self.L(7, FadeIn(a), GrowArrow(a1))
        self.L(8, FadeIn(b), GrowArrow(a2))
        self.L(9)


class Because(Sec):
    SID = "because"

    def body(self):
        t = title("Clang tells you why")
        p = term(["note: because 'std::list<std::basic_string<char>>' does not satisfy 'ByteRange'",
                  "note: because ... (aka 'std::basic_string<char>') does not satisfy 'Byte'",
                  "note: because 'std::basic_string<char>' does not satisfy 'integral'"], 23, head="clang++  # shortened")
        w = row(*[chip(s, c, 24) for s, c in (("not a ByteRange", BLUE), ("not a Byte", YELLOW), ("not a whole number", RED))], buff=0.9)
        fit(stack(p, w, buff=1.0))
        a1, a2 = arrow(w[0], w[1], how="right"), arrow(w[1], w[2], how="right")
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 0), up(w[0]))
        self.L(3)
        self.L(4, show(p, 1), [GrowArrow(a1), FadeIn(w[1])])
        self.L(5)
        self.L(6, show(p, 2), [GrowArrow(a2), FadeIn(w[2])])
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


GOOD = ["$ ./good", "string           11e60398", "vector<byte>     11e60398", "array<uint8_t>   11e60398",
        "list<char>       11e60398"]


class Good(Sec):
    SID = "good"

    def body(self):
        t = title("The right things still work")
        p = term(GOOD, 27, head=SHORT)
        n = chip("checked while compiling, free when it runs", GREEN, 24)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 1), 0.5, show(p, 2))
        self.L(3, show(p, 3, 5))
        self.L(4, Create(hl(VGroup(*[x for l in p.lines[1:5] for x in l[-8:]]), GREEN)))
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class Zero(Sec):
    SID = "zero"

    def body(self):
        t = title("The sign says yes, but...")
        p = term(["$ ./good", "string           11e60398", "\"Wikipedia\"      157e0398"], 26, head=SHORT)
        cs = row(*[box(ch, 0.95, 0.95, BLUE, size=28) for ch in "Wikipedia"], box("0", 0.95, 0.95, RED, size=28), buff=0.08)
        n = chip("a concept checks the type, not what you meant", YELLOW, 25)
        fit(stack(p, cs, n, buff=0.55))
        hide(p, 2)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 2))
        self.L(2, Create(hl(VGroup(*p.lines[2][-8:]), RED)))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(VGroup(*cs[:9])))
        self.L(6, FadeIn(cs[9]))
        self.L(7)
        self.L(8, up(n))


class Bool(Sec):
    SID = "bool"

    def body(self):
        t = title("Test your concepts")
        p = term(["$ ./good", "ByteRange<std::string>          1", "ByteRange<std::vector<int>>     0",
                  "Byte<bool>                      1"], 26, head=SHORT)
        c = code(["static_assert(ByteRange<std::string>);", "static_assert(!ByteRange<std::vector<int>>);"], 24,
                 head="example (hand-written)")
        fit(stack(p, c, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1), 1.0, show(p, 2))
        self.L(3)
        self.L(4, [show(p, 3), Create(hl(p.lines[3], RED))])
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(c))
        self.L(9)


class Requires(Sec):
    SID = "requires"

    def body(self):
        t = title("Can I do this with it?")
        c = code(["template <class T>",
                  "concept Sized = requires(const T& t) {",
                  "    t.size();",
                  "};"], 27, head="demo/overload.cpp (shortened)")
        p = term(["Sized<std::list<char>> 1, Sized<int> 0"], 25, head="$ ./overload  # shortened")
        n = chip("nothing runs: it only checks if this would compile", YELLOW, 24)
        fit(stack(c, n, p, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(hl(c.lines[2])))
        self.L(3, up(n))
        self.L(4, FadeIn(p))
        self.L(5)
        self.L(6)


class TwoDoors(Sec):
    SID = "two_doors"

    def body(self):
        t = title("The more exact sign wins")
        a = box("ByteRange", 5.2, 1.1, BLUE, size=27, sub="one element at a time", subsize=19)
        b = box("ByteRange, in one piece", 5.2, 1.1, GREEN, size=27, sub="the special one", subsize=19)
        l, s = box("list<char>", 3.4, 1.1, BLUE, size=26), box("string", 3.4, 1.1, GREEN, size=26)
        g1, g2 = row(l, a, buff=2.0), row(s, b, buff=2.0)
        p = term(["string        -> ByteRange && contiguous: data() and size()",
                  "list<char>    -> ByteRange: one element at a time"], 23, head="$ ./overload  # shortened")
        fit(stack(g2, g1, p, buff=0.5))
        a1, a2 = arrow(l, a, how="right"), arrow(s, b, how="right")
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(s), GrowArrow(a2), [FadeIn(p), show(p, 0)])
        self.L(6, FadeIn(l), GrowArrow(a1), show(p, 1))
        self.L(7, b[0].animate.set_stroke(YELLOW))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("a plain template", "takes anything, complains from the inside", RED),
                 ("a concept", "a question with a name, on the lid", GREEN),
                 ("the error", "at your call, and it tells you the rule", BLUE),
                 ("but", "it checks types, not intentions", YELLOW)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.6, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next: as many arguments as you like", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5)
        self.L(6, up(nx))
