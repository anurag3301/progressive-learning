"""cpp14 scenes. Terminal text is read from demo/out.txt (the real run of demo/run.sh on a small VPS:
Ubuntu 24.04, g++ 13.3, libstdc++ 13, x86-64). Code panels are excerpts; shortened ones say so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Polygon,
    Rectangle, RoundedRectangle, Transform, TransformFromCopy, VGroup, Write,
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


OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def out(prefix, n=1):
    """n lines of demo/out.txt from the first one that starts with prefix."""
    i = next(k for k, l in enumerate(OUT) if l.startswith(prefix))
    return OUT[i:i + n]


def land(w=2.6, h=0.28, c=GREEN):
    return Rectangle(width=w, height=h, color=c, fill_color=c, fill_opacity=0.35, stroke_width=2)


def house(on, s=1.0, c=YELLOW):
    """A small house standing on a piece of land."""
    b = Rectangle(width=1.3 * s, height=0.85 * s, color=c, fill_color=PANEL, fill_opacity=1, stroke_width=3)
    r = Polygon([-0.85 * s, 0, 0], [0.85 * s, 0, 0], [0, 0.6 * s, 0], color=c, fill_color=PANEL, fill_opacity=1,
                stroke_width=3).next_to(b, UP, buff=0)
    return VGroup(b, r).next_to(on, UP, buff=0.02)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card(14, "What does new really do?", 52)
        c = code(["std::list<int> l;", "for (int i = 0; i < 1000; ++i) l.push_back(i);"], 23, head="demo/count.cpp (excerpt)")
        q = T("how many allocations?", 30, YELLOW)
        two = row(chip("1  get memory", GREEN, 25), chip("2  build the object", YELLOW, 25), buff=0.6)
        fit(stack(kick, big, bar, c, q, two, buff=0.4), top=3.4)
        self.L(0, FadeIn(c))
        self.L(1, up(q))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, [FadeIn(kick), Write(big, run_time=1.4)], GrowFromEdge(bar, LEFT))
        self.L(6, FadeIn(two[0]), FadeIn(two[1]))
        self.L(7)


class Land(Sec):
    SID = "land"

    def body(self):
        t = title("First the land, then the house")
        g = land(5.0, 0.4).move_to([0, -0.7, 0])
        h = house(g, 1.7)
        a, b = T("memory", 27, GREEN).next_to(g, DOWN, buff=0.2), T("object", 27, YELLOW).next_to(h, RIGHT, buff=0.4)
        n = T("new: land, house      delete: house, land", 27, FG).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g))
        self.L(2)
        self.L(3, FadeIn(h, shift=DOWN * 0.3))
        self.L(4, FadeIn(a), FadeIn(b))
        self.L(5)
        self.L(6, [FadeOut(h), FadeOut(b)])
        self.L(7, [FadeOut(g), FadeOut(a)])
        self.L(8, up(n), [FadeIn(g), FadeIn(h)])


class Watch(Sec):
    SID = "watch"

    def body(self):
        t = title("A class that shows both steps")
        c = code(["explicit Widget(int i) : id(i) {", "    std::printf(\"  Widget(%d) at %p\\n\", i, ...);", "}", " ",
                  "static void* operator new(std::size_t n) {", "    void* p = std::malloc(n);",
                  "    std::printf(\"  Widget::operator new(%zu) -> %p\\n\", n, p);", "    return p;", "}"],
                 22, head="demo/new_expr.cpp  # shortened")
        g = row(chip("constructor: the builder", YELLOW, 23), chip("operator new: the land", GREEN, 23), buff=0.6)
        fit(stack(c, g, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(VGroup(*c.lines[0:3]))), up(g[0]))
        self.L(3, Transform(h, hl(VGroup(*c.lines[4:9]), GREEN)), up(g[1]))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[6], GREEN)))
        self.L(6, Transform(h, hl(c.lines[5], GREEN)))
        self.L(7)


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("One new, two steps")
        p = term(["$ ./new_expr"] + out("new Widget(1)", 6), 24, head=SHORT)
        fit(p)
        hide(p)
        self.add(t, p)
        self.L(0, show(p, 1, 4))
        self.L(1)
        self.L(2, Create(h := hl(p.lines[2], GREEN)))
        self.L(3)
        self.L(4, Transform(h, hl(p.lines[3], YELLOW)))
        self.L(5)
        self.L(6, [FadeOut(h), show(p, 4)])
        self.L(7, show(p, 5, 7))
        self.L(8, Create(hl(VGroup(*p.lines[5:7]), BLUE)))


class Fails(Sec):
    SID = "fails"

    def body(self):
        t = title("When the builder gives up")
        c = code(["if (i < 0) throw std::invalid_argument(\"negative id\");"], 22, head="demo/new_expr.cpp: inside the constructor")
        q = T("who gives the memory back?", 27, YELLOW)
        p = term(["$ ./new_expr"] + out("new Widget(-1)", 5), 22, head=SHORT)
        fit(stack(c, q, p, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, up(q))
        self.L(4, FadeIn(p))
        self.L(5, show(p, 1, 4))
        self.L(6, show(p, 4, 6), Create(hl(p.lines[4], GREEN)))
        self.L(7)
        self.L(8)


class Inside(Sec):
    SID = "inside"

    def body(self):
        t = title("Inside the standard operator new")
        c = code(["while ((p = malloc (sz)) == 0)", "  {", "    new_handler handler = std::get_new_handler ();", "    if (! handler)",
                  "      _GLIBCXX_THROW_OR_ABORT(bad_alloc());", "    handler ();", "  }", "return p;"], 23,
                 head="libsupc++/new_op.cc  (GCC 13.3, excerpt)")
        n = chip("mostly malloc, with better manners", GREEN, 26)
        fit(stack(c, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[0], GREEN)))
        self.L(4, Transform(h, hl(c.lines[7], GREEN)))
        self.L(5)
        self.L(6, Transform(h, hl(VGroup(*c.lines[3:5]), RED)))
        self.L(7)
        self.L(8, FadeOut(h), up(n))


class Replace(Sec):
    SID = "replace"

    def body(self):
        t = title("Our own operator new, with a counter")
        c = code(["void* operator new(std::size_t n) {", "    ++g_allocs;", "    g_bytes += n;", "    if (void* p = std::malloc(n ? n : 1))",
                  "        return p;", "    throw std::bad_alloc{};", "}",
                  "void operator delete(void* p) noexcept { std::free(p); }"], 23, head="demo/count.cpp (excerpt)")
        fit(c)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3)
        self.L(4, Transform(h, hl(VGroup(*c.lines[1:3]))))
        self.L(5, Transform(h, hl(VGroup(*c.lines[3:5]), GREEN)))
        self.L(6, Transform(h, hl(c.lines[7], BLUE)))
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9)


class Strings(Sec):
    SID = "strings"

    def body(self):
        t = title("Fifteen characters, or sixteen?")
        p = term(["$ ./count"] + out("string, 15", 2), 23, head=SHORT)
        s = box("string object", 4.6, 1.5, BLUE, size=22, sub=" ", subsize=26)
        s[1][0].move_to([s.get_x(), s.get_top()[1] - 0.35, 0])
        heap = box("heap", 3.4, 1.0, GREEN, size=22, sub="16 characters + the end", subsize=16)
        pic = row(s, heap, buff=1.6)
        fit(stack(p, pic, buff=0.8))
        pocket = chip("pocket: up to 15", YELLOW, 20).move_to([s.get_x(), s.get_bottom()[1] + 0.45, 0])
        a = arrow(s, heap, GREEN, how="right")
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2)
        self.L(3, show(p, 2), Create(h := hl(p.lines[2])))
        self.L(4)
        self.L(5, FadeIn(s), FadeIn(pocket))
        self.L(6)
        self.L(7, FadeOut(h), [GrowArrow(a), FadeIn(heap)])
        self.L(8)


class Vector(Sec):
    SID = "vector"

    def body(self):
        t = title("A vector and a thousand numbers")
        p = term(["$ ./count"] + out("vector<int>: 1000", 1), 23, head=SHORT)
        b = [Rectangle(width=0.55 * 2 ** i, height=0.42, color=BLUE, fill_color=BLUE, fill_opacity=0.3, stroke_width=2) for i in range(4)]
        g = stack(*b, buff=0.2, aligned_edge=LEFT)
        lab = T("1, 2, 4, 8 ... up to 1024", 26, BLUE)
        fit(stack(p, row(g, lab, buff=1.2), buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, [show(p, 1), Create(hl(p.lines[1]))])
        self.L(3)
        self.L(4, FadeIn(b[0]))
        self.L(5, TransformFromCopy(b[0], b[1]))
        self.L(6, TransformFromCopy(b[1], b[2]), TransformFromCopy(b[2], b[3]), up(lab))
        self.L(7)
        self.L(8)


class Reserve(Sec):
    SID = "reserve"

    def body(self):
        t = title("Tell it before you start")
        c = code(["std::vector<int> v;", "v.reserve(1000);", "for (int i = 0; i < 1000; ++i) v.push_back(i);"], 24, head="demo/count.cpp (excerpt)")
        p = term(["$ ./count"] + out("vector<int>: 1000", 2), 23, head=SHORT)
        fit(stack(c, p, buff=0.7))
        hide(p, 2)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(hl(c.lines[1])))
        self.L(4, FadeIn(p), show(p, 2), Create(hl(p.lines[2], GREEN)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)


class ListScene(Sec):
    SID = "list"

    def body(self):
        t = title("A list and a thousand numbers")
        p = term(["$ ./count"] + out("list<int>", 2), 23, head=SHORT)
        n = [box(str(v), 1.7, 0.9, GREEN, size=24, sub="+ pointers", subsize=14) for v in (0, 1, 2, 3)]
        g = row(*n, buff=1.0)
        fit(stack(p, g, buff=1.1))
        for m, dy in zip(n, (0.25, -0.3, 0.3, -0.2)):
            m.shift(UP * dy)
        a = [Line(n[i].get_right(), n[i + 1].get_left(), color=DIM, stroke_width=4) for i in range(3)]
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(3, FadeIn(n[0]))
        self.L(4, FadeIn(VGroup(*n[1:])))
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7, Create(VGroup(*a)))
        self.L(8, show(p, 2))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Every allocation is an errand")
        li = T("list", 26, GREEN)
        ns = VGroup(*[box(str(i), 0.7, 0.6, GREEN, size=20).move_to([x, y, 0]) for i, (x, y) in
                      enumerate(((-3.6, 0.5), (0.2, -0.4), (-1.6, 0.6), (3.0, 0.3), (1.4, 0.7), (4.4, -0.5)))])
        ve = T("vector", 26, BLUE)
        vs = row(*[box(str(i), 0.7, 0.6, BLUE, size=20) for i in range(6)], buff=0)
        n = chip("must be fast? count the allocations", YELLOW, 25)
        ns.move_to([0.6, 1.3, 0])
        vs.move_to([0.6, -0.7, 0])
        li.move_to([-5.2, 1.3, 0])
        ve.move_to([-5.2, -0.7, 0])
        n.move_to([0, -2.0, 0])
        path = VGroup(*[Line(ns[i].get_center(), ns[i + 1].get_center(), color=DIM, stroke_width=3) for i in range(5)])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(li), FadeIn(ns))
        path.set_z_index(-1)
        self.L(5, Create(path, run_time=2.0))
        self.L(6, FadeIn(ve), FadeIn(vs))
        self.L(7)
        self.L(8, up(n))


class Placement(Sec):
    SID = "placement"

    def body(self):
        t = title("Building on land you already have")
        c = code(["alignas(Point) std::byte buf[sizeof(Point)];", "Point* p = new (buf) Point(1.5, 2.5);", "p->~Point();"], 24,
                 head="demo/placement.cpp (excerpt)")
        g = land(4.0, 0.35)
        g.move_to([0, -1.9, 0])
        h = house(g, 1.2)
        c.move_to([0, 1.3, 0])
        lb = T("buf", 24, GREEN, mono=True).next_to(g, RIGHT, buff=0.3)
        lp = T("Point", 24, YELLOW, mono=True).next_to(h, RIGHT, buff=0.4)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g))
        self.L(2)
        self.L(3, FadeIn(c), Create(b := hl(c.lines[0], GREEN)), FadeIn(lb))
        self.L(4, Transform(b, hl(c.lines[1])))
        self.L(5, FadeIn(h, shift=DOWN * 0.3), FadeIn(lp))
        self.L(6, Transform(b, hl(c.lines[2], BLUE)), [FadeOut(h), FadeOut(lp)])
        self.L(7)


class Spare(Sec):
    SID = "spare"

    def body(self):
        t = title("A vector does exactly this")
        c = code(["std::vector<std::string> v;", "v.reserve(4);"], 23, head="demo/placement.cpp (excerpt)")
        p = term(["$ ./placement"] + out("size=0", 1), 23, head=SHORT)
        r = row(c, p, buff=0.7)
        fit(r).move_to([0, 1.5, 0])
        ls = row(*[land(2.2, 0.35) for _ in range(4)], buff=0.25).move_to([0, -1.8, 0])
        h = house(ls[0], 1.1)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, FadeIn(p), show(p, 1))
        self.L(4, FadeIn(ls))
        self.L(5, FadeIn(h, shift=DOWN * 0.3))
        self.L(6)
        self.L(7)


class Pmr(Sec):
    SID = "pmr"

    def body(self):
        t = title("Bring your own land")
        c = code(["std::byte buf[16384];", "std::pmr::monotonic_buffer_resource pool(buf, sizeof buf);", "std::pmr::vector<int> v(&pool);",
                  "for (int i = 0; i < 1000; ++i) v.push_back(i);"], 22, head="demo/count.cpp (excerpt)")
        p = term(["$ ./count"] + out("pmr::vector", 1), 22, head=SHORT)
        fit(stack(c, p, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := hl(c.lines[0], GREEN)))
        self.L(3, Transform(h, hl(VGroup(*c.lines[1:3]))))
        self.L(4, Transform(h, hl(c.lines[3], BLUE)), [FadeIn(p), show(p, 1)])
        self.L(5, Create(hl(p.lines[1], GREEN)))
        self.L(6)
        self.L(7)
        self.L(8)


class Advice(Sec):
    SID = "advice"

    def body(self):
        t = title("Should you write new yourself?")
        c = code(["int* a = new int[10];", "delete a;                         // wrong: should be delete[] a"], 22, head="demo/mismatch.cpp (excerpt)")
        p = term(["warning: 'void operator delete(void*, std::size_t)' called on", "  pointer returned from a mismatched allocation function"], 21,
                 head="g++ -Wall mismatch.cpp  # shortened, re-wrapped")
        n = row(*[chip(s, GREEN, 24) for s in ("vector", "string", "make_unique", "make_shared")], buff=0.4)
        fit(stack(c, p, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c), Create(hl(c.lines[1], RED)))
        self.L(4, FadeIn(p))
        self.L(5, up(n))
        self.L(6)
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        r, n = recap(self, ["new: get memory, then build", "delete: the same, backwards", "operator new can be replaced and counted",
                            "list: one allocation per element", "know the size? reserve it"], "next: inside std::vector")
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, FadeIn(r[i], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7, up(n))
