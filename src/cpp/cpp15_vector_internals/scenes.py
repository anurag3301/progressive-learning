"""cpp15 scenes. Terminal text is read from demo/out.txt (the real run of demo/run.sh on a small VPS:
Ubuntu 24.04, g++ 13.3, libstdc++ 13, x86-64). Code panels are excerpts; shortened ones say so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, chip, code, hl, term, title,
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


def slot(w=0.95, h=0.8, c=DIM):
    return Rectangle(width=w, height=h, color=c, fill_color=PANEL, fill_opacity=1, stroke_width=2)


def book(s, on, c=BLUE, size=24):
    """One element, drawn on a slot of the shelf."""
    r = Rectangle(width=on.width, height=on.height, color=c, fill_color=c, fill_opacity=0.25, stroke_width=3)
    return VGroup(r, T(str(s), size)).move_to(on)


def shelf(cap, vals=(), w=0.95, c=BLUE):
    """(slots, books): an empty shelf with cap slots, and the books standing on it."""
    s = row(*[slot(w) for _ in range(cap)], buff=0)
    return s, VGroup(*[book(v, s[i], c) for i, v in enumerate(vals)])


def place(s, b, x, y):
    """Move shelf and books together so that the shelf is centred on (x, y)."""
    VGroup(s, b).shift([x - s.get_x(), y - s.get_y(), 0])


def pin(label, x, y, c, up_=False):
    """A labelled pointer whose tip is at (x, y)."""
    d = DOWN if up_ else UP
    l = Line([x, y + d[1] * 0.75, 0], [x, y, 0], color=c, stroke_width=5).add_tip(tip_length=0.18, tip_width=0.18)
    return VGroup(l, T(label, 20, c).next_to(l, d, buff=0.1))


BUG = ["std::vector<int> v{1, 2, 3, 4};", "int& first = v[0];", "v.push_back(5);"]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card(15, "Inside std::vector")
        c = code(BUG, 24, head="demo/invalid.cpp  # shortened")
        p = term(["$ ./invalid"] + [out("before:")[0].split("  ")[0]] + [out("first =")[0].split("   ")[0]], 23, head=SHORT)
        fit(stack(kick, big, bar, row(c, p, buff=0.6), buff=0.5), top=3.4)
        hide(p)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[1])), [FadeIn(p), show(p, 1)])
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4)
        self.L(5, show(p, 2), Create(hl(p.lines[2], RED)))
        self.L(6)
        self.L(7, FadeOut(h), [FadeIn(kick), Write(big, run_time=1.4)], GrowFromEdge(bar, LEFT))
        self.L(8)


class Shelf(Sec):
    SID = "shelf"

    def body(self):
        t = title("A bookshelf")
        s, b = shelf(6, (10, 20, 30, 40, 50, 60), 1.1)
        place(s, b, 0, 1.2)
        wall = Rectangle(width=0.35, height=1.5, color=RED, fill_color=RED, fill_opacity=0.35, stroke_width=2)
        wall.next_to(s, RIGHT, buff=0.05)
        wl = T("wall", 21, RED).next_to(wall, DOWN, buff=0.12)
        s2, b2 = shelf(12, (10, 20, 30, 40, 50, 60), 1.0, GREEN)
        place(s2, b2, 0, -1.3)
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(VGroup(*b[:4])))
        self.L(2)
        self.L(3, Create(h := hl(b[2], YELLOW, buff=0.03)))
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(b[4], shift=DOWN * 0.3))
        self.L(6, FadeIn(b[5], shift=DOWN * 0.3))
        self.L(7, FadeIn(wall), FadeIn(wl))
        self.L(8, FadeIn(s2), TransformFromCopy(b, b2, run_time=1.5))
        self.L(9)


class Pointers(Sec):
    SID = "pointers"

    def body(self):
        t = title("Three pointers")
        s, b = shelf(8, (10, 20, 30), 1.25)
        place(s, b, 0, 0.3)
        x0, y = s.get_left()[0], s.get_top()[1] + 0.08
        xs = [x0, x0 + 3 * 1.25, x0 + 8 * 1.25]
        p = [pin(n, x, y, c) for n, x, c in zip(("start", "end of elements", "end of room"), xs, (YELLOW, BLUE, GREEN))]

        def span(a, b_, yy, s_, c):
            l = Line([a, yy, 0], [b_, yy, 0], color=c, stroke_width=6)
            return VGroup(l, T(s_, 23, c).next_to(l, DOWN, buff=0.12))
        sz = span(xs[0], xs[1], -0.6, "size = 3", BLUE)
        cp = span(xs[0], xs[2], -1.6, "capacity = 8", GREEN)
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(b))
        self.L(1)
        for i in range(3):
            self.L(i + 2, FadeIn(p[i], shift=DOWN * 0.2))
        self.L(5, FadeIn(sz))
        self.L(6, FadeIn(cp))
        self.L(7)
        self.L(8, Indicate(VGroup(*s[3:]), color=GREEN, scale_factor=1.03))


class Peek(Sec):
    SID = "peek"

    def body(self):
        t = title("Looking inside a real one")
        l = ["$ ./layout"] + out("sizeof(std::vector<int>)", 2) + out("size=3", 4)
        p = term(l, 23, head=SHORT)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3, show(p, 3))
        self.L(4)
        self.L(5, show(p, 4), Create(h := hl(p.lines[4])))
        self.L(6, show(p, 5), Transform(h, hl(p.lines[5], BLUE)))
        self.L(7, show(p, 6), Transform(h, hl(p.lines[6], GREEN)))
        self.L(8, FadeOut(h))


class Push(Sec):
    SID = "push"

    def body(self):
        t = title("Adding one element")
        s, b = shelf(5, (10, 20, 30, 40), 1.3)
        place(s, b, 0, 0.0)
        x0, y = s.get_left()[0], s.get_top()[1] + 0.08
        pe = pin("end of elements", x0 + 3 * 1.3, y, BLUE)
        q = chip("push_back: is there room?", YELLOW, 26).move_to([0, -1.3, 0])
        yes, no = T("yes: build it here", 24, GREEN).move_to([-2.6, -2.15, 0]), T("no: moving day", 24, RED).move_to([2.8, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(VGroup(*b[:3], pe)))
        self.L(1, up(q))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(yes), FadeIn(b[3], shift=DOWN * 0.3))
        self.L(5, pe.animate.shift(RIGHT * 1.3))
        self.L(6)
        self.L(7, FadeIn(no))
        self.L(8)


class Grow(Sec):
    SID = "grow"

    def body(self):
        t = title("Watching it move")
        p = term(["$ ./grow"] + out("push   1:", 9), 21, head=ENV)
        fit(p)
        hide(p)
        self.add(t, p)
        self.L(0)
        self.L(1, show(p, 1))
        self.L(2, show(p, 2), show(p, 3), show(p, 4))
        self.L(3, show(p, 5, 9))
        self.L(4, Create(h := hl(VGroup(*[p.lines[i][-14:] for i in range(1, 9)]))))
        self.L(5)
        self.L(6, FadeOut(h), show(p, 9), Create(hl(p.lines[9], GREEN)))
        self.L(7)


class Million(Sec):
    SID = "million"

    def body(self):
        t = title("A million numbers")
        p = term(["$ ./grow 1000000"] + out("1000000 push", 1), 21, head=ENV)
        a = Rectangle(width=8.6, height=0.55, color=BLUE, fill_color=BLUE, fill_opacity=0.35, stroke_width=2)
        b = Rectangle(width=8.6 * 1.048575, height=0.55, color=YELLOW, fill_color=YELLOW, fill_opacity=0.35, stroke_width=2)
        la, lb = T("numbers added", 21), T("numbers carried", 21)
        n = chip("cheap on average", GREEN, 27)
        g = stack(a, b, buff=0.3, aligned_edge=LEFT)
        fit(stack(p, g, n, buff=0.7))
        la.move_to(a)
        lb.move_to(b)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p), FadeIn(VGroup(a, la)))
        self.L(2, show(p, 1), Create(h := hl(p.lines[1][:36])))
        self.L(3, FadeOut(h))
        self.L(4, FadeIn(VGroup(b, lb)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(n))


class Doubling(Sec):
    SID = "doubling"

    def body(self):
        t = title("Why doubling works")

        def line(y, s, c):
            l = Line([-3.4, y, 0], [6.2, y, 0], color=DIM, stroke_width=4)
            return VGroup(l, T(s, 23, c).move_to([-5.1, y, 0]))
        a, b = line(1.2, "ten more", RED), line(-0.8, "twice as big", GREEN)

        def ticks(xs, y, c):
            return VGroup(*[Line([-3.4 + 9.6 * x, y - 0.3, 0], [-3.4 + 9.6 * x, y + 0.3, 0], color=c, stroke_width=5) for x in xs])
        ta = ticks([i / 32 for i in range(1, 33)], 1.2, RED)
        tb = ticks([1 / 32, 2 / 32, 4 / 32, 8 / 32, 16 / 32, 1], -0.8, GREEN)
        n = T("each mark is one move", 21, DIM).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, FadeIn(ta, run_time=1.5), FadeIn(n))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(b), FadeIn(tb, run_time=1.5))
        self.L(7)
        self.L(8)


class Moving(Sec):
    SID = "moving"

    def body(self):
        t = title("Moving day, step by step")
        s, b = shelf(4, (1, 2, 3, 4), 1.05)
        place(s, b, -1.6, 1.2)
        s2, b2 = shelf(8, (1, 2, 3, 4, 5), 1.05, GREEN)
        place(s2, b2, 0.5, -0.7)
        lo, ln = T("old", 23, DIM).move_to([-5.2, 1.2, 0]), T("new", 23, GREEN).move_to([-5.2, -0.7, 0])
        x0, y = s2.get_left()[0], s2.get_bottom()[1] - 0.08
        ps = VGroup(*[pin(n, x0 + k * 1.05, y, c, True) for n, k, c in (("start", 0, YELLOW), ("elements", 5, BLUE), ("room", 8, GREEN))])
        self.add(t, s, b, lo)
        self.L(0)
        self.L(1, FadeIn(s2), FadeIn(ln))
        self.L(2, FadeIn(b2[4], shift=DOWN * 0.3))
        self.L(3, TransformFromCopy(b, VGroup(*b2[:4]), run_time=1.5))
        self.L(4, VGroup(s, b).animate.set_opacity(0.2))
        self.L(5)
        self.L(6, FadeOut(VGroup(s, b, lo)))
        self.L(7)
        self.L(8, FadeIn(ps))
        self.L(9)


class Bug(Sec):
    SID = "bug"

    def body(self):
        t = title("The note that went stale")
        s, b = shelf(4, (1, 2, 3, 4), 1.05)
        place(s, b, -1.6, 0.8)
        s2, b2 = shelf(8, (1, 2, 3, 4, 5), 1.05, GREEN)
        place(s2, b2, 0.5, -1.2)
        p = pin("first", s[0].get_x(), s.get_top()[1] + 0.08, YELLOW)
        bad = book("??", s[0], RED)
        g = T("-1810074370", 27, RED, mono=True).move_to([3.7, 0.8, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s), FadeIn(b))
        self.L(2, FadeIn(p, shift=DOWN * 0.2))
        self.L(3)
        self.L(4, FadeIn(s2), [TransformFromCopy(b, VGroup(*b2[:4])), FadeIn(b2[4])], FadeOut(b))
        self.L(5, Indicate(b2[0], color=GREEN))
        self.L(6)
        self.L(7, Indicate(p, color=YELLOW))
        self.L(8, FadeIn(bad))
        self.L(9, FadeIn(g))


class Asan(Sec):
    SID = "asan"

    def body(self):
        t = title("A tool that finds it")
        c = term(["$ g++ -std=c++20 -O1 -g -fsanitize=address invalid.cpp -o invalid_asan"], 20, head=ENV)
        p = term(["ERROR: AddressSanitizer: heap-use-after-free", "READ of size 4", "    #0 in main invalid.cpp:14", "freed by thread T0 here:",
                  "    #1 in std::__new_allocator<int>::deallocate"], 22, head="./invalid_asan  # shortened")
        fit(stack(c, p, buff=0.6))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, FadeIn(p), show(p, 0))
        self.L(4, Create(h := hl(p.lines[0], RED)))
        self.L(5, show(p, 1, 3), Transform(h, hl(p.lines[2])))
        self.L(6, show(p, 3, 5), Transform(h, hl(VGroup(*p.lines[3:5]), BLUE)))
        self.L(7)
        self.L(8)


class Rule(Sec):
    SID = "rule"

    def body(self):
        t = title("If it might grow, let go")
        a = stack(*[chip(s, RED, 25) for s in ("old pointers", "old references", "old iterators")], buff=0.35)
        b = stack(chip("remember the number:  v[2]", GREEN, 25), chip("or ask again:  &v[2]", GREEN, 25), buff=0.35)
        r = row(a, b, buff=1.6)
        fit(r)
        xs = [cross(m) for m in a]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[0]), Create(xs[0]))
        self.L(2, FadeIn(a[1]), [FadeIn(a[2]), Create(xs[1]), Create(xs[2])])
        self.L(3)
        self.L(4)
        self.L(5, up(b[0]))
        self.L(6)
        self.L(7, up(b[1]))


class Shift(Sec):
    SID = "shift"

    def body(self):
        t = title("The pointer stays, the books move")
        s, b = shelf(8, (10, 20, 30), 1.15)
        place(s, b, 0, 0.9)
        n = book(5, s[0], GREEN)
        p = pin("p", s[1].get_x(), s.get_bottom()[1] - 0.08, YELLOW, True)
        l = ["$ ./invalid x"] + out("p=", 2)
        o = term(l, 21, head=SHORT).move_to([0, -1.75, 0])
        fit(o, top=-0.95, bottom=-2.5)
        hide(o)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s), FadeIn(b))
        self.L(2, FadeIn(p), [FadeIn(o), show(o, 1)])
        self.L(3)
        self.L(4, b.animate.shift(RIGHT * 1.15), FadeIn(n, shift=DOWN * 0.3))
        self.L(5, Indicate(p, color=YELLOW))
        self.L(6, show(o, 2))
        self.L(7)
        self.L(8)
        self.L(9)


class Reserve(Sec):
    SID = "reserve"

    def body(self):
        t = title("Room, or elements?")
        s, _ = shelf(5, (), 0.95)
        s2, b2 = shelf(5, (0, 0, 0, 0, 0), 0.95)
        place(s, _, 3.4, 1.7)
        place(s2, b2, 3.4, 0.4)
        a, b = chip("a.reserve(5)", GREEN, 25).move_to([-3.2, 1.7, 0]), chip("b.resize(5)", BLUE, 25).move_to([-3.2, 0.4, 0])
        p = term(["$ ./reserve"] + out("reserve(5)", 2), 22, head=SHORT)
        fit(p, top=-0.6)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(s))
        self.L(3, FadeIn(p), show(p, 1))
        self.L(4, FadeIn(b))
        self.L(5, [FadeIn(s2), FadeIn(b2)], show(p, 2))
        self.L(6)
        self.L(7, Create(hl(s[0], RED, buff=0.02)))
        self.L(8)
        self.L(9)


class Trap(Sec):
    SID = "trap"

    def body(self):
        t = title("Too careful")
        c = code(["v.reserve(v.size() + 1);", "v.push_back(int(i));"], 25, head="demo/reserve.cpp: inside the loop  # shortened")
        p = term(["$ ./reserve"] + out("plain push_back", 2), 21, head=SHORT)
        n = chip("reserve once, before the loop", GREEN, 26)
        fit(stack(c, p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0], RED)))
        self.L(2)
        self.L(3)
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(p))
        self.L(6, show(p, 1))
        self.L(7, show(p, 2), Create(hl(p.lines[2], RED)))
        self.L(8, up(n))


class Clear(Sec):
    SID = "clear"

    def body(self):
        t = title("Emptying a vector")
        s, b = shelf(8, (1, 1, 1, 1, 1, 1, 1, 1), 1.05)
        place(s, b, 0, 1.2)
        p = term(["$ ./reserve"] + out("after clear()", 2), 23, head=SHORT)
        fit(p, top=0.3)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(b))
        self.L(1, FadeIn(p), FadeOut(b))
        self.L(2, show(p, 1), Create(h := hl(p.lines[1])))
        self.L(3, Indicate(s, color=BLUE, scale_factor=1.03))
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6, show(p, 2))
        self.L(7, FadeOut(s))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        r, n = recap(self, ["three pointers, one row of elements", "full? move to a place twice as big",
                            "after a move, old pointers are dead", "reserve: room      resize: elements",
                            "reserve once, before the loop"], "next: templates")
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, FadeIn(r[i], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7, up(n))
