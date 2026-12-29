"""cpp11 scenes. Terminal panels are read from demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, g++ 13.3, gdb 15.1, x86-64); code panels are excerpts read from the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, Line, Rectangle,
    ReplacementTransform, VGroup, Write,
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


def grid(n, cols=8, w=0.95, h=0.66, size=17):
    """n empty byte cells, cols per row, with the offset of each row on the left."""
    cs = VGroup(*[Rectangle(width=w, height=h, stroke_color=DIM, stroke_width=1.5, fill_color=PANEL, fill_opacity=1) for _ in range(n)])
    cs.arrange_in_grid(rows=-(-n // cols), cols=cols, buff=0)
    labs = VGroup(*[T(str(r), size, DIM, mono=True).next_to(cs[r], LEFT, buff=0.18) for r in range(0, n, cols)])
    g = VGroup(cs, labs)
    g.cells, g.cols = cs, cols
    return g


def span(g, start, n, color, label="", size=18, pad=False):
    """Coloured block over bytes start..start+n-1 of a placed grid (one row only)."""
    a, b = g.cells[start], g.cells[start + n - 1]
    w = b.get_right()[0] - a.get_left()[0]
    r = Rectangle(width=w - 0.06, height=a.height - 0.08, stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.1 if pad else 0.4)
    r.move_to(VGroup(a, b))
    t = T(label, size, color if pad else FG)
    if t.width > w - 0.14:
        t.scale_to_fit_width(w - 0.14)
    return VGroup(r, t.move_to(r))


def order_blocks(g):
    return {
        "active": span(g, 0, 1, BLUE, "flag"),
        "h1": span(g, 1, 7, RED, "7 empty bytes", pad=True),
        "price": span(g, 8, 8, GREEN, "price"),
        "qty": span(g, 16, 4, YELLOW, "quantity"),
        "is_buy": span(g, 20, 1, BLUE, "flag"),
        "h2": span(g, 21, 3, RED, "3 empty", pad=True),
        "id": span(g, 24, 8, PURPLE, "id"),
        "venue": span(g, 32, 2, FG, "venue"),
        "tail": span(g, 34, 6, RED, "6 empty bytes", pad=True)}


def lay(s, t=1.0):
    return GrowFromEdge(s, LEFT, run_time=t)


ORDER = part("layout.cpp", "struct Order {", "};")
ORDER[0] = "struct Order {"


class Intro(Sec):
    SID = "intro"

    def body(self):
        k, big, bar = intro("11", "The holes in your objects")
        a = box("24", 3.6, 1.7, GREEN, size=54, sub="bytes of members", subsize=18)
        b = box("40", 3.6, 1.7, YELLOW, size=54, sub="bytes, says the compiler", subsize=18)
        q = box("16 ?", 3.6, 1.7, RED, size=54, sub="bytes of what?", subsize=18)
        fit(stack(k, big, bar, row(a, b, q, buff=0.7), buff=0.5), top=3.1)
        self.L(0, [FadeIn(k), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5, FadeIn(q))
        self.L(6, Indicate(q, color=RED))
        self.L(7)
        self.L(8, GrowFromEdge(bar, LEFT))
        self.L(9)


class Shelf(Sec):
    SID = "shelf"

    def body(self):
        t = title("A shelf with walls")
        W, H, y = 4.0, 1.7, 0.4
        comp = VGroup(*[Rectangle(width=W, height=H, color=FG, fill_color=PANEL, fill_opacity=1, stroke_width=5) for _ in range(3)]).arrange(RIGHT, buff=0).move_to([0, y, 0])
        base = comp.get_bottom()[1]

        def item(x, w, c, h=1.2):
            r = Rectangle(width=w, height=h, color=c, fill_color=c, fill_opacity=0.45, stroke_width=3)
            return r.move_to([x + w / 2, base + 0.06 + h / 2, 0])
        x0 = comp.get_left()[0]
        s = item(x0 + 0.1, 0.45, BLUE, 0.6)
        bad = item(x0 + 0.7, 3.7, RED)
        good = item(x0 + W + 0.15, 3.7, GREEN)
        gap = T("a gap", 26, RED).move_to([x0 + 2.4, y, 0])
        n = T("memory works like this shelf", 28, YELLOW).move_to([0, -1.7, 0])
        self.add(t)
        self.L(0, FadeIn(comp))
        self.L(1)
        self.L(2, FadeIn(s))
        self.L(3, FadeIn(good))
        self.L(4, FadeOut(good), FadeIn(bad))
        self.L(5, FadeOut(bad), Indicate(s, color=BLUE))
        self.L(6, FadeIn(bad), ReplacementTransform(bad, good))
        self.L(7, FadeIn(gap))
        self.L(8, up(n))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("One trip, or two")
        g = grid(16, cols=16, w=0.72, h=0.8, size=17).move_to([0, 1.0, 0])
        p1, p2 = [hl(VGroup(*g.cells[a:a + 8]), DIM, 0.12) for a in (0, 8)]
        good, bad = span(g, 8, 8, GREEN, "a number"), span(g, 5, 8, RED, "a number")
        c = chip("one trip", GREEN, 28).move_to([-3.0, -0.9, 0])
        d = chip("two trips, and some glue", RED, 28).move_to([2.2, -0.9, 0])
        n = T("so the compiler never lets it come to that", 26, DIM).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1)
        self.L(2, Create(p1), Create(p2))
        self.L(3, FadeIn(good), up(c))
        self.L(4, [FadeOut(good), FadeIn(bad)])
        self.L(5, up(d))
        self.L(6)
        self.L(7, up(n))
        self.L(8, [FadeOut(bad), FadeIn(good)])


class Rule(Sec):
    SID = "rule"

    def body(self):
        t = title("Where may a number start?")
        g = grid(16, cols=16, w=0.72, h=0.7, size=17)
        labs = VGroup(*[T(str(i), 17, DIM, mono=True) for i in range(16)])
        g.cells.move_to([0, 1.3, 0])
        for i, l in enumerate(labs):
            l.next_to(g.cells[i], DOWN, buff=0.12)
        four = VGroup(*[span(g, i, 1, YELLOW) for i in (0, 4, 8, 12)])
        eight = VGroup(*[span(g, i, 1, GREEN) for i in (0, 8)])
        one = VGroup(*[span(g, i, 1, BLUE) for i in range(16)])
        k = row(chip("1 byte: anywhere", BLUE, 23), chip("4 bytes: 0, 4, 8, 12", YELLOW, 23), chip("8 bytes: 0, 8", GREEN, 23), buff=0.5).move_to([0, -0.4, 0])
        n = chip("members stay in the order you wrote them", PURPLE, 26).move_to([0, -1.8, 0])
        self.add(t)
        self.L(0, [FadeIn(g.cells), FadeIn(labs)])
        self.L(1, FadeIn(four), up(k[1]))
        self.L(2, [FadeOut(four), FadeIn(eight)], up(k[2]))
        self.L(3, [FadeOut(eight), FadeIn(one)], up(k[0]))
        self.L(4, FadeOut(one))
        self.L(5, up(n))
        self.L(6)
        self.L(7, Indicate(n, color=PURPLE))


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("The order, as somebody wrote it")
        c = src(ORDER, "layout.cpp", 27)
        sz = VGroup(*[T(f"{n} byte" + ("s" if n > 1 else ""), 24, col) for n, col in ((1, BLUE), (8, GREEN), (4, YELLOW), (1, BLUE), (8, PURPLE), (2, FG))])
        fit(c, w=8.0)
        c.shift(LEFT * 1.4)
        for i, s in enumerate(sz):
            s.move_to([c.get_right()[0] + 1.6, c.lines[i + 1].get_y(), 0])
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(sz[0]))
        self.L(2, FadeIn(sz[1]))
        self.L(3, FadeIn(sz[2]))
        self.L(4, FadeIn(sz[3]))
        self.L(5, FadeIn(sz[4]), FadeIn(sz[5]))
        self.L(6)
        self.L(7)
        self.L(8)


def order_grid():
    g = grid(40).move_to([0, 0.05, 0])
    return g, order_blocks(g)


class WalkOne(Sec):
    SID = "walk_one"

    def body(self):
        t = title("Putting it on the shelf")
        g, b = order_grid()
        self.add(t)
        self.L(0, FadeIn(g), Create(h := hl(VGroup(*g.cells[0:8]))))
        self.L(1, FadeOut(h), lay(b["active"]))
        self.L(2)
        self.L(3, Create(h2 := hl(g.cells[1], RED)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h2), lay(b["price"]))
        self.L(7, FadeIn(b["h1"]))
        self.L(8, Indicate(b["h1"], color=RED))
        self.L(9)
        self.L(10)


class WalkTwo(Sec):
    SID = "walk_two"

    def body(self):
        t = title("Putting it on the shelf")
        g, b = order_grid()
        self.add(t, g, b["active"], b["h1"], b["price"])
        self.L(0)
        self.L(1, lay(b["qty"]))
        self.L(2, lay(b["is_buy"]))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(b["h2"]), lay(b["id"]))
        self.L(6, Indicate(b["h2"], color=RED))
        self.L(7, lay(b["venue"]))
        self.L(8)
        self.L(9, Create(hl(VGroup(*g.cells[34:40]), YELLOW)))
        self.L(10)


class Tail(Sec):
    SID = "tail"

    def body(self):
        t = title("Room for the next one")
        s = 0.075

        def bar(x, y, n, c, lab):
            r = Rectangle(width=n * s, height=0.9, color=c, fill_color=c, fill_opacity=0.35, stroke_width=3).move_to([x + n * s / 2, y, 0])
            return VGroup(r, T(lab, 22, FG).move_to(r))
        x0, y1, y2 = -4.6, 1.4, -0.4
        a1, a2 = bar(x0, y1, 34, BLUE, "order 0: 34"), bar(x0 + 34 * s, y1, 34, RED, "order 1 at 34")
        b1, p1, b2, p2 = bar(x0, y2, 34, BLUE, "order 0"), bar(x0 + 34 * s, y2, 6, RED, ""), bar(x0 + 40 * s, y2, 34, GREEN, "order 1 at 40"), bar(x0 + 74 * s, y2, 6, RED, "")
        l1 = T("its price is off", 22, RED).next_to(a2, RIGHT, buff=0.3)
        l2 = T("it fits", 22, GREEN).next_to(p2, RIGHT, buff=0.3)
        n = row(chip("7", RED, 28), T("+", 30), chip("3", RED, 28), T("+", 30), chip("6", RED, 28), T("=  16 empty bytes", 30), buff=0.3).move_to([0, -1.95, 0])
        self.add(t)
        self.L(0, FadeIn(a1))
        self.L(1)
        self.L(2, FadeIn(a2))
        self.L(3)
        self.L(4, FadeIn(l1))
        self.L(5, [FadeIn(b1), FadeIn(p1)])
        self.L(6, [FadeIn(b2), FadeIn(p2)])
        self.L(7, FadeIn(l2))
        self.L(8, up(n))
        self.L(9)


class Quiz(Sec):
    SID = "quiz"

    def body(self):
        t = title("Now you")
        c = code(["struct Tail { double d; char c; };"], 28, head="demo/layout.cpp (excerpt)")
        g = grid(32, w=0.9, h=0.55)
        fit(stack(c, g, buff=0.45))
        d, ch, p = span(g, 0, 8, GREEN, "double"), span(g, 8, 1, BLUE, "char"), span(g, 9, 7, RED, "7 empty bytes", pad=True)
        d2, c2, p2 = span(g, 16, 8, GREEN, "double"), span(g, 24, 1, BLUE, "char"), span(g, 25, 7, RED, "7 empty bytes", pad=True)
        self.add(t)
        q = T("?", 64, YELLOW, weight="BOLD").move_to([g.cells[12].get_x(), g.cells[12].get_y(), 0])
        q.scale_to_fit_height(0.42)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(g), [FadeIn(d), FadeIn(ch)])
        self.L(3, FadeIn(q))
        self.L(4)
        self.L(5)
        self.L(6, [FadeOut(q), FadeIn(p)])
        self.L(7, lay(d2))
        self.L(8, [FadeIn(c2), FadeIn(p2)])
        self.L(9)


class Reorder(Sec):
    SID = "reorder"

    def body(self):
        t = title("Big boxes first")
        g = grid(24, w=1.1, h=0.85).move_to([0, 0.5, 0])
        b = [span(g, *a, size=22) for a in ((0, 8, GREEN, "price"), (8, 8, PURPLE, "id"), (16, 4, YELLOW, "quantity"), (20, 2, FG, "venue"), (22, 1, BLUE, "flag"), (23, 1, BLUE, "flag"))]
        n = chip("24 bytes, no holes", GREEN, 30).move_to([0, -1.8, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g))
        self.L(3, lay(b[0]), lay(b[1]))
        self.L(4, lay(b[2]))
        self.L(5, lay(b[3]))
        self.L(6, lay(b[4], 0.7), lay(b[5], 0.7))
        self.L(7)
        self.L(8, Create(h := hl(g.cells, GREEN)))
        self.L(9, up(n))


class Check(Sec):
    SID = "check"

    def body(self):
        t = title("Ask the compiler")
        a, b = out("Order: sizeof 40", "venue"), out("OrderSorted: sizeof 24", "is_buy")
        p, q = tm(a, 22, "./layout  (real output)"), tm(b, 22, "./layout  (real output)")
        n = T("big things first, small things last", 30, YELLOW)
        fit(stack(row(p, q, buff=0.6), n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, Create(h := hl(p.lines[0], RED)))
        self.L(3, FadeIn(q), Create(h2 := hl(q.lines[0], GREEN)))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, [FadeOut(h), FadeOut(h2)])
        self.L(9, up(n))
        self.L(10)


class Worth(Sec):
    SID = "worth"

    def body(self):
        t = title("Two million orders")
        s = 0.11
        bars = VGroup()
        for k, (mb, c, name) in enumerate(((80, RED, "as written"), (48, GREEN, "big ones first"))):
            r = Rectangle(width=mb * s, height=0.9, color=c, fill_color=c, fill_opacity=0.45, stroke_width=0)
            r.move_to([-3.4 + r.width / 2, 1.1 - 1.3 * k, 0])
            bars.add(VGroup(T(name, 22, c).next_to(r, LEFT, buff=0.3), r, T(f"{mb} MB", 28, FG, weight="BOLD").move_to(r)))
        one = T("one order: 16 bytes less", 26, DIM).move_to([0, 2.15, 0])
        n = chip("only for the types you have by the million", YELLOW, 26).move_to([0, -1.8, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(one))
        self.L(2)
        self.L(3)
        self.L(4, [FadeIn(bars[0][0]), GrowFromEdge(bars[0][1], LEFT)], FadeIn(bars[0][2]))
        self.L(5, [FadeIn(bars[1][0]), GrowFromEdge(bars[1][1], LEFT)], FadeIn(bars[1][2]))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(n))


class Tool(Sec):
    SID = "tool"

    def body(self):
        t = title("Let gdb count the bytes")
        l = out("type = struct Order {", "6-byte padding")
        p = tm(["$ gdb -batch -ex 'ptype /o struct Order' ./layout", *l], 22, ENV + "  # shortened")
        fit(p)
        hide(p)
        i = [at(l, s) + 1 for s in ("7-byte", "3-byte", "6-byte")]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1, len(l) + 1))
        self.L(4)
        self.L(5, Create(h := hl(p.lines[i[0]], RED)))
        self.L(6, Create(hl(p.lines[i[1]], RED)))
        self.L(7, Create(hl(p.lines[i[2]], RED)))
        self.L(8)


def byte_row(name, vals, hidden=False):
    c = VGroup()
    for i, v in enumerate(vals):
        col = RED if i in PADS else BLUE
        r = Rectangle(width=0.86, height=0.75, color=DIM if hidden else col, fill_color=PANEL, fill_opacity=1, stroke_width=3)
        c.add(VGroup(r, T(v, 23, DIM if hidden else (col if i in PADS else FG), mono=True).move_to(r)))
    return VGroup(T(name, 26, FG, mono=True), c.arrange(RIGHT, buff=0.04)).arrange(RIGHT, buff=0.35)


PADS = (1, 2, 3, 10, 11)
A_, B_ = [out(k)[0].split()[1:] for k in ("a:     54 aa", "b:     54 55")]


class Garbage(Sec):
    SID = "garbage"

    def body(self):
        t = title("What's inside a hole?")
        c = code(["struct Key { char kind; int id; short port; };"], 25, head="demo/bytes.cpp (excerpt)")
        a, b = byte_row("a", A_), byte_row("b", B_)
        a0, b0 = byte_row("a", ["aa"] * 12, True), byte_row("b", ["55"] * 12, True)
        n = chip("the holes still have the old stuff in them", RED, 25)
        fit(stack(c, a, b, n, buff=0.5))
        a0.scale(a.width / a0.width).move_to(a)
        b0.scale(b.width / b0.width).move_to(b)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, [FadeIn(a0), FadeIn(b0)])
        self.L(4, Indicate(a0, color=YELLOW))
        self.L(5, Indicate(b0, color=YELLOW))
        self.L(6)
        self.L(7, [FadeOut(a0), FadeOut(b0), FadeIn(a), FadeIn(b)])
        self.L(8)
        self.L(9, Create(hl(VGroup(*a[1][1:4], *b[1][1:4]), RED)), Create(hl(VGroup(*a[1][10:12], *b[1][10:12]), RED)))
        self.L(10, up(n))


class Memcmp(Sec):
    SID = "memcmp"

    def body(self):
        t = title("Are these two keys equal?")
        a, b = byte_row("a", A_), byte_row("b", B_)
        p = tm(["$ ./bytes", *out("members equal: 1")], 24, SHORT)
        n = row(chip("memcmp: no", RED, 26), chip("member by member: yes", GREEN, 26), buff=0.8)
        fit(stack(a, b, p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)])
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, Create(h := hl(VGroup(*a[1][1:4], *b[1][1:4]), RED)))
        self.L(6)
        self.L(7, FadeIn(p), show(p, 1), up(n[0]))
        self.L(8, up(n[1]))
        self.L(9)
        self.L(10, Create(hl(n[1], GREEN)))
        self.L(11)


class Packed(Sec):
    SID = "packed"

    def body(self):
        t = title("No holes at all: packed")
        c = code(["struct __attribute__((packed)) OrderPacked {", "    // the same six members, the old order", "};"], 23, head="demo/packed.cpp (shortened)")
        g = grid(24, w=0.95, h=0.6)
        w = tm(["warning: taking address of packed member ...", "         may result in an unaligned pointer value"], 21, "g++ 13.3  # shortened, line wrapped")
        fit(stack(c, g, w, buff=0.3))
        b = [span(g, *a) for a in ((0, 1, BLUE, "flag"), (1, 7, GREEN, "price"), (8, 1, GREEN, ""), (9, 4, YELLOW, "quantity"), (13, 1, BLUE, "flag"), (14, 2, PURPLE, "id"), (16, 6, PURPLE, "id"), (22, 2, FG, "venue"))]
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, FadeIn(g), [FadeIn(x) for x in b])
        self.L(3)
        self.L(4, Create(h := hl(b[3], RED)))
        self.L(5, FadeIn(w))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, [
            ("every member starts at a multiple of its size", BLUE),
            ("the end is rounded up, so arrays work", YELLOW),
            ("big members first, small ones last", GREEN),
            ("holes contain leftovers: compare members", RED)], "Next: cpp 12, virtual functions and their hidden pointer")
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
