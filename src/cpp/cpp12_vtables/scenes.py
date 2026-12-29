"""cpp12 scenes. Terminal panels are read from demo/out.txt (the real run of demo/run.sh in WSL
Ubuntu 24.04, g++ 13.3, gdb 15.1, x86-64); code panels are excerpts read from the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Circle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def out(a, b=None, start=0):
    """Real lines of demo/out.txt, from the one containing a to the next one containing b."""
    i = next(k for k in range(start, len(OUT)) if a in OUT[k])
    j = i if b is None else next(k for k in range(i, len(OUT)) if b in OUT[k])
    return OUT[i:j + 1]


def part(name, a, b=None, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = i if b is None else next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def src(lines, name, size=22, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}")


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def num(where, v, color=FG, size=44, dy=0.0):
    """A big value drawn on top of a box."""
    return T(str(v), size, color, weight="BOLD").move_to([where.get_x(), where.get_y() + dy, 0])


def swap(a, b):
    return [FadeOut(a), FadeIn(b)]


def intro(n, name, size=52):
    k = T(f"SYSTEMS PROGRAMMING  ·  C++  ·  {n}", 20, BLUE, weight="BOLD")
    b = T(name, size, weight="BOLD")
    return k, b, Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)


def recap(sec, items, nxt, first=1):
    """Recap boxes; items = [(text, colour)]. Returns (title, boxes, next line), already placed."""
    t = title("What to remember")
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.25)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.4))
    sec.add(t)
    return g, n


def obj(name, rows, color, w=3.2, h=0.72):
    """An object in memory: its fields from top to bottom, with a name above."""
    f = VGroup()
    for s, c in rows:
        r = Rectangle(width=w, height=h, color=c, fill_color=PANEL, fill_opacity=1, stroke_width=3)
        f.add(VGroup(r, T(s, 20, FG if c != DIM else DIM).move_to(r)))
    f.arrange(DOWN, buff=0)
    return VGroup(T(name, 22, color, weight="BOLD"), f).arrange(DOWN, buff=0.15)


def table(name, rows, color, w=4.6):
    """A vtable, drawn as a list on the wall. rows = [(line, target, colour)]"""
    f = VGroup()
    for a, b, c in rows:
        r = Rectangle(width=w, height=0.75, color=color, fill_color=PANEL, fill_opacity=1, stroke_width=2)
        ta = T(a, 20, DIM).move_to([r.get_left()[0] + 0.65, 0, 0])
        tb = T(b, 21, c, mono=True).move_to([r.get_left()[0] + 1.35 + (w - 1.45) / 2, 0, 0])
        f.add(VGroup(r, ta, tb))
    f.arrange(DOWN, buff=0)
    return VGroup(T(name, 22, color, weight="BOLD"), f).arrange(DOWN, buff=0.15)


def link(a, b, c):
    return Arrow(a.get_right(), b.get_left(), buff=0.08, color=c, stroke_width=5)


class Intro(Sec):
    SID = "intro"

    def body(self):
        k, big, bar = intro("12", "How virtual functions work")
        l = chip("s.area()", YELLOW, 32)
        a, b = box("circle's code", 3.6, 1.0, BLUE, size=24), box("square's code", 3.6, 1.0, GREEN, size=24)
        r = row(l, stack(a, b, buff=0.5), buff=2.4)
        fit(stack(k, big, bar, r, buff=0.45), top=3.2)
        a1, a2 = arrow(l, a, BLUE, how="right"), arrow(l, b, GREEN, how="right")
        q = T("?", 50, RED, weight="BOLD").next_to(l, UP, buff=0.25)
        self.L(0, [FadeIn(k), Write(big, run_time=1.2)])
        self.L(1, FadeIn(l))
        self.L(2, [FadeIn(a), GrowArrow(a1)])
        self.L(3, [FadeIn(b), GrowArrow(a2)])
        self.L(4, FadeIn(q))
        self.L(5)
        self.L(6, GrowFromEdge(bar, LEFT))
        self.L(7)


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Which area is it?")
        l = ["void describe(const Shape& s) {", '    std::printf("%-6s id=%d area=%.2f\\n",', "                s.name(), s.id, s.area());", "}"]
        c = code(l, 25, head="demo/shapes.cpp (excerpt, line wrapped)")
        r = row(chip("a circle?", BLUE, 24), chip("a square?", GREEN, 24), chip("not written yet?", PURPLE, 24), buff=0.7)
        n = T("the object has to tell us, at run time", 27, YELLOW)
        fit(stack(c, r, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(c.lines[2])))
        self.L(3, FadeOut(h))
        self.L(4)
        self.L(5)
        self.L(6, up(r[0]), up(r[1]))
        self.L(7, up(r[2]))
        self.L(8, up(n))


class Classes(Sec):
    SID = "classes"

    def body(self):
        t = title("Three classes")
        s = box("Shape", 5.4, 1.4, FG, size=26, sub="area: none      name: shape", subsize=20)
        c = box("Circle", 5.4, 1.4, BLUE, size=26, sub="area: its own      name: circle", subsize=20)
        q = box("Square", 5.4, 1.4, GREEN, size=26, sub="area: its own      name: (nothing)", subsize=20)
        fit(stack(s, row(c, q, buff=1.0), buff=1.3))
        a1, a2 = arrow(c, s, BLUE, how="up"), arrow(q, s, GREEN, how="up")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2)
        self.L(3)
        self.L(4, [FadeIn(c), GrowArrow(a1)])
        self.L(5, [FadeIn(q), GrowArrow(a2)])
        self.L(6)
        self.L(7, Create(hl(q)))


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("One function, two answers")
        p = tm(["$ ./shapes", *out("circle id=1", "shape  id=2")], 32, SHORT)
        n = T("same line of code, different result", 28, YELLOW)
        fit(stack(p, n, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3, Create(h := hl(p.lines[2], RED)))
        self.L(4)
        self.L(5, FadeOut(h), up(n))
        self.L(6)
        self.L(7)
        self.L(8)


class Badge(Sec):
    SID = "badge"

    def body(self):
        t = title("A badge, and a list on the wall")
        ppl = VGroup(*[box("person", 2.4, 1.2, c, size=22, sub=s, subsize=18) for c, s in ((BLUE, "badge: blue"), (BLUE, "badge: blue"), (GREEN, "badge: green"))]).arrange(DOWN, buff=0.35)
        b, g = [table(f"{n} department", [("line 1", "how we do this", FG), ("line 2", "how we do that", FG)], c) for n, c in (("blue", BLUE), ("green", GREEN))]
        walls = stack(b, g, buff=0.4)
        fit(row(ppl, walls, buff=3.0))
        ar = [link(ppl[0], b[1], BLUE), link(ppl[1], b[1], BLUE), link(ppl[2], g[1], GREEN)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ppl))
        self.L(2)
        self.L(3)
        self.L(4, [FadeIn(b[0]), FadeIn(g[0])], [FadeIn(b[1][0][0]), FadeIn(b[1][1][0]), FadeIn(g[1][0][0]), FadeIn(g[1][1][0])])
        self.L(5, FadeIn(VGroup(b[1][0][1:], g[1][0][1:])), FadeIn(VGroup(b[1][1][1:], g[1][1][1:])))
        self.L(6, GrowArrow(ar[0]))
        self.L(7, Create(h := hl(b[1][1])))
        self.L(8, FadeOut(h), [GrowArrow(ar[1]), GrowArrow(ar[2])])
        self.L(9)


class Size(Sec):
    SID = "size"

    def body(self):
        t = title("Does the badge take space?")
        c = code(part("sizes.cpp", "struct Plain", "struct Virt1"), 21, head="demo/sizes.cpp (excerpt)")
        p = tm(["$ ./sizes", *out("Plain  ", "Virt5")], 26, SHORT)
        n = chip("one per object, not one per function", YELLOW, 25)
        fit(stack(c, p, n, buff=0.45))
        hide(p)
        c.lines[1].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), [FadeIn(p), show(p, 1)])
        self.L(3)
        self.L(4, show(c, 1))
        self.L(5, show(p, 2))
        self.L(6, show(p, 3))
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Hidden(Sec):
    SID = "hidden"

    def body(self):
        t = title("The hidden pointer")
        s = obj("Shape: 16 bytes", [("hidden pointer: 8", YELLOW), ("id: 4", BLUE), ("empty: 4", DIM)], FG, 4.0, 0.85)
        c = obj("Circle: 24 bytes", [("hidden pointer: 8", YELLOW), ("id: 4", BLUE), ("empty: 4", DIM), ("radius: 8", BLUE)], BLUE, 4.0, 0.85)
        fit(VGroup(s, c).arrange(RIGHT, buff=2.0, aligned_edge=UP))
        n = T("called the vptr", 24, YELLOW).next_to(s[1], DOWN, buff=0.5)
        self.add(t)
        self.L(0, FadeIn(s[1][0]))
        self.L(1)
        self.L(2, up(n))
        self.L(3, FadeIn(s[1][1]))
        self.L(4, FadeIn(s[1][2]))
        self.L(5, FadeIn(s[0]))
        self.L(6, FadeIn(c))
        self.L(7, [Create(hl(s[1][0])), Create(hl(c[1][0]))])
        self.L(8)


CIRC = [("area", "Circle::area", BLUE), ("name", "Circle::name", BLUE)]
SQUA = [("area", "Square::area", GREEN), ("name", "Shape::name", RED)]


class Table(Sec):
    SID = "table"

    def body(self):
        t = title("The list on the wall")
        os = VGroup(*[obj(f"circle {i}", [("hidden pointer", YELLOW), ("the rest", DIM)], BLUE, 2.8, 0.55) for i in (1, 2, 3)]).arrange(DOWN, buff=0.25)
        v = table("table for Circle", CIRC, BLUE, 5.4)
        g = row(os, v, buff=2.6)
        n = T("shortened: the real table has a few more lines", 18, DIM)
        fit(g, bottom=-2.0)
        n.move_to([0, -2.3, 0])
        ar = [link(o[1][0], v[1], YELLOW) for o in os]
        self.add(t)
        self.L(0, FadeIn(os[0]), GrowArrow(ar[0]))
        self.L(1, FadeIn(VGroup(v[1][0][0], v[1][1][0])))
        self.L(2)
        self.L(3, FadeIn(v[0]), FadeIn(n))
        self.L(4, FadeIn(v[1][0][1:]))
        self.L(5, FadeIn(v[1][1][1:]))
        self.L(6, [FadeIn(os[1]), FadeIn(os[2])], [GrowArrow(ar[1]), GrowArrow(ar[2])])
        self.L(7)


class Square(Sec):
    SID = "square"

    def body(self):
        t = title("The square's table")
        c, s = table("table for Circle", CIRC, BLUE, 5.4), table("table for Square", SQUA, GREEN, 5.4)
        g = row(c, s, buff=0.8)
        p = tm(["$ ./shapes", *out("shape  id=2")], 24, SHORT)
        fit(stack(g, p, buff=0.8))
        self.add(t, c)
        self.L(0, FadeIn(s[0]), FadeIn(VGroup(s[1][0][0], s[1][1][0])))
        self.L(1, FadeIn(VGroup(s[1][0][1], s[1][1][1])))
        self.L(2, FadeIn(s[1][0][2]))
        self.L(3, FadeIn(s[1][1][2]))
        self.L(4, FadeIn(p), Create(h := hl(p.lines[1], RED)))
        self.L(5)
        self.L(6, FadeOut(h), Create(hl(VGroup(c[1][1], s[1][1]))))
        self.L(7)
        self.L(8)


class Gdb(Sec):
    SID = "gdb"

    def body(self):
        t = title("Look at the badge in gdb")

        def cut(k):
            l = next(x for x in OUT if x.startswith(k))
            return "{" + l.split(": {", 1)[1]
        a, b = cut("$1"), cut("$3")
        p = tm(["(gdb) print s", a], 23, "gdb, stopped in describe: the circle  # shortened")
        q = tm(["(gdb) continue", "(gdb) print s", b], 23, "gdb, the next stop: the square  # shortened")
        n = row(chip("same code", DIM, 25), chip("different badge", YELLOW, 25), buff=0.8)
        fit(stack(p, q, n, buff=0.5))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1))
        self.L(4, Create(h := hl(p.lines[1], BLUE)))
        self.L(5, FadeIn(q))
        self.L(6)
        self.L(7, show(q, 1, 3), Create(hl(q.lines[2], GREEN)))
        self.L(8, up(n[0]))
        self.L(9, up(n[1]))
        self.L(10)


class Call(Sec):
    SID = "call"

    def body(self):
        t = title("The whole call")
        c = code(part("dispatch.cpp", "double call_shape"), 22, head="demo/dispatch.cpp (excerpt)")
        l = out("<call_shape(Shape const&)>:")
        i = OUT.index(l[0])
        p = tm(["$ objdump -d dispatch.o", *OUT[i:i + 3]], 25, "bash  (WSL Ubuntu 24.04, g++ 13.3 -O2)  # shortened")
        r = row(chip("look at the badge", YELLOW, 25), chip("go to the right line", GREEN, 25), buff=1.2)
        fit(stack(c, p, r, buff=0.45))
        a = arrow(r[0], r[1], how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1, 4))
        self.L(4, Create(h := hl(p.lines[2], YELLOW)), up(r[0]))
        self.L(5, Transform(h, hl(p.lines[3], GREEN)), [GrowArrow(a), up(r[1])])
        self.L(6)
        self.L(7)


def dots(kinds, y):
    g = VGroup()
    for k in kinds:
        g.add(Circle(radius=0.24, color=BLUE, stroke_width=3) if k == "c" else Rectangle(width=0.46, height=0.46, color=GREEN, stroke_width=3))
    for m in g:
        m.set_fill(m.get_stroke_color(), 0.4)
    return g.arrange(RIGHT, buff=0.2).move_to([0.6, y, 0])


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("The processor likes to guess")
        a, b = dots("cccccccccc", 1.3), dots("cscsscccsc", -0.2)
        la, lb = T("always the same", 23, DIM).next_to(a, LEFT, buff=0.5), T("mixed", 23, DIM).next_to(b, LEFT, buff=0.5)
        ra, rb = T("good guess", 23, GREEN).next_to(a, RIGHT, buff=0.4), T("often wrong", 23, RED).next_to(b, RIGHT, buff=0.4)
        n = row(chip("your usual coffee?", YELLOW, 25), chip("today I want tea", RED, 25), buff=0.8).move_to([0, -1.75, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, [FadeIn(a), FadeIn(la)], FadeIn(ra))
        self.L(3, [FadeIn(b), FadeIn(lb)], FadeIn(rb))
        self.L(4)
        self.L(5, up(n[0]))
        self.L(6)
        self.L(7, up(n[1]))


class Bench(Sec):
    SID = "bench"

    def body(self):
        t = title("A million shapes")
        p = tm(["$ ./bench", *out("virtual, types sorted", "virtual, types mixed")], 22, "bash  (one PC, WSL Ubuntu 24.04, g++ 13.3 -O2)  # shortened")
        s = 1.7
        v = [float(l.split(" ns/call")[0].split()[-1]) for l in out("virtual, types sorted", "virtual, types mixed")]
        bars = VGroup()
        for k, (x, c, name) in enumerate(zip(v, (GREEN, RED), ("sorted", "mixed"))):
            r = Rectangle(width=x * s, height=0.75, color=c, fill_color=c, fill_opacity=0.45, stroke_width=0).move_to([-3.6 + x * s / 2, -k * 1.05, 0])
            bars.add(VGroup(T(name, 24, c).next_to(r, LEFT, buff=0.3), r, T(f"{x:.2f} ns per call", 22, FG).move_to(r)))
        fit(stack(p, bars, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, FadeIn(bars[0][0]))
        self.L(3, show(p, 1), [GrowFromEdge(bars[0][1], LEFT), FadeIn(bars[0][2])])
        self.L(4, FadeIn(bars[1][0]))
        self.L(5)
        self.L(6, show(p, 2), [GrowFromEdge(bars[1][1], LEFT), FadeIn(bars[1][2])])
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Final(Sec):
    SID = "final"

    def body(self):
        t = title("final: skip the table")
        c = code(["struct Disk final : Shape { ... };", "", *part("dispatch.cpp", "double call_disk")], 22, head="demo/shapes.h and dispatch.cpp (shortened)")
        i = next(k for k, l in enumerate(OUT) if "<call_disk(Disk const&)>:" in l)
        p = tm([l.split("  #")[0].rstrip() for l in OUT[i:i + 6]], 21, "objdump of call_disk  # shortened: comments removed")
        fit(stack(c, p, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(3)
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[2])))
        self.L(6, FadeOut(h), FadeIn(p), Create(hl(VGroup(*p.lines[3:5]), GREEN)))
        self.L(7)
        self.L(8, Create(hl(c.lines[0], GREEN)))


class Ctor(Sec):
    SID = "ctor"

    def body(self):
        t = title("A call from the constructor")
        c = code(['Base()    { std::printf("Base():     who() = %s\\n", who()); }', 'Derived() { std::printf("Derived():  who() = %s\\n", who()); }'], 20, head="demo/ctor.cpp (shortened)")
        p = tm(["$ ./ctor", *out("Base():     who()", "~Base():")], 25, "bash  (WSL Ubuntu 24.04, g++ 13.3)")
        fit(stack(c, p, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3)
        self.L(4, FadeIn(p))
        self.L(5)
        self.L(6, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(7, FadeOut(h), show(p, 2, 4))
        self.L(8, show(p, 4))
        self.L(9, show(p, 5), Create(hl(p.lines[5], RED)))


class FirstDay(Sec):
    SID = "first_day"

    def body(self):
        t = title("The badge changes on the way")
        st = row(box("Base()", 3.6, 1.1, BLUE, size=26, sub="runs first", subsize=17), box("Derived()", 3.6, 1.1, GREEN, size=26, sub="runs second", subsize=17), buff=2.2)
        ba = row(chip("badge: Base", BLUE, 25), chip("badge: Derived", GREEN, 25), buff=2.2)
        n = chip("don't call virtual functions while building", RED, 25)
        fit(stack(st, ba, n, buff=0.75))
        for k in range(2):
            ba[k].set_x(st[k].get_x())
        a = arrow(st[0], st[1], how="right")
        full = st[1].copy()
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(st[0]), [GrowArrow(a), FadeIn(st[1])])
        self.L(2, st[1].animate.set_opacity(0.3))
        self.L(3)
        self.L(4, up(ba[0]))
        self.L(5, swap(st[1], full), up(ba[1]))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, [
            ("every object carries one hidden pointer", YELLOW),
            ("it points to a table, one per class", BLUE),
            ("a call: pointer, line, jump", GREEN),
            ("cheap, unless types are mixed in a hot loop", PURPLE),
            ("no virtual calls in constructors", RED)], "Next: cpp 13, undefined behaviour")
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
