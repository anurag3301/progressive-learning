"""arch02 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
laptop: Ubuntu 24.04, gcc 13.3, Core Ultra 7 265H, pinned to CPU 0); shortened panels say so."""
import math

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, Dot, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, VMobject, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (Ubuntu 24.04 laptop, gcc 13.3, pinned: taskset -c 0)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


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


def bars(items, unit, scale, h=0.55, size=24):
    """Horizontal bars: items = (label, value, text, color). Each row is VGroup(label, bar, value)."""
    g = VGroup()
    for i, (lab, v, s, c) in enumerate(items):
        r = Rectangle(width=max(v * scale, 0.05), height=h, color=c, fill_color=c, fill_opacity=0.6, stroke_width=1)
        r.move_to([0, -i * (h + 0.35), 0], aligned_edge=LEFT)
        g.add(VGroup(T(lab, size).next_to(r, LEFT, buff=0.3), r, T(s + unit, size, c).next_to(r, RIGHT, buff=0.25)))
    return g


def grow(r):
    return [FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2])]


def sq(w=0.5, h=None, color=DIM, sw=2):
    return Rectangle(width=w, height=h or w, color=color, fill_color=PANEL, fill_opacity=1, stroke_width=sw)


def fillc(cell, color, op=0.45):
    return cell.animate.set_fill(color, op).set_stroke(color)


def grid(r, c, w=0.55, h=None, buff=0.06, color=DIM):
    return VGroup(*[sq(w, h, color) for _ in range(r * c)]).arrange_in_grid(r, c, buff=buff)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  02", 20, BLUE, weight="BOLD")
        big = T("Why some data is far away", 54, weight="BOLD")
        a, b = grid(4, 6, 0.5), grid(4, 6, 0.5)
        la, lb = T("row by row", 24, GREEN), T("column by column", 24, RED)
        g = row(stack(a, la), stack(b, lb), buff=3.2)
        n = T("19x slower", 32, RED, weight="BOLD")
        fit(stack(kick, big, g, buff=0.55), top=3.3)
        n.move_to([(a.get_x() + b.get_x()) / 2, a.get_y(), 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(b)])
        cols = [c * 1 + r * 6 for c in range(6) for r in range(4)]
        self.L(1, [FadeIn(la), LaggedStart(*[fillc(c, GREEN) for c in a], lag_ratio=0.1, run_time=1.4)],
               [FadeIn(lb), LaggedStart(*[fillc(b[k], RED) for k in cols], lag_ratio=0.1, run_time=1.4)])
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(n))
        for k in range(5, 9):
            self.L(k)


class Far(Sec):
    SID = "far"

    def body(self):
        t = title("A long way for an egg")
        cpu = box("processor", 3.0, 1.1, GREEN, size=26, sub="the cook", subsize=20)
        c = box("cache", 2.6, 1.1, YELLOW, size=26, sub="the fridge", subsize=20)
        m = box("memory", 3.0, 1.1, RED, size=26, sub="the supermarket", subsize=20)
        cpu.move_to([-4.9, 0.6, 0])
        c.move_to([-1.2, 0.6, 0])
        m.move_to([4.9, 0.6, 0])
        road = Line(cpu.get_right() + RIGHT * 0.1, m.get_left() + LEFT * 0.1, color=DIM, stroke_width=4)
        r2 = Line(c.get_right() + RIGHT * 0.1, m.get_left() + LEFT * 0.1, color=DIM, stroke_width=4)
        r1 = Line(cpu.get_right() + RIGHT * 0.1, c.get_left() + LEFT * 0.1, color=DIM, stroke_width=4)
        car = Dot([-3.2, 0.6, 0], radius=0.14, color=YELLOW)
        self.add(t)
        self.L(0, FadeIn(cpu))
        self.L(1)
        self.L(2, FadeIn(m))
        self.L(3, Create(road))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(car, run_time=0.3), car.animate(run_time=1.0).move_to([3.2, 0.6, 0]))
        self.L(7, car.animate(run_time=0.8).move_to([-3.2, 0.6, 0]), car.animate(run_time=0.8).move_to([3.2, 0.6, 0]))
        self.L(8, [FadeOut(car), FadeOut(road), FadeIn(c), FadeIn(r1), FadeIn(r2)])
        self.L(9, Create(hl(c, YELLOW, buff=0.12)))


class Levels(Sec):
    SID = "levels"

    def body(self):
        t = title("Small and near, big and far")
        items = [("L1", "48 KB", "the counter", GREEN, 3.4), ("L2", "3 MB", "the fridge", YELLOW, 5.2),
                 ("L3", "24 MB", "the shared cellar", PURPLE, 7.4), ("memory", "62 GB", "the supermarket", RED, 10.0)]
        g = stack(*[box(f"{n}   {s}", w, 0.95, c, size=26, sub=d, subsize=19) for n, s, d, c, w in items], buff=0.25)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g[0]))
        self.L(3)
        self.L(4, Indicate(g[0], color=GREEN))
        self.L(5, FadeIn(g[1]))
        self.L(6, FadeIn(g[2]))
        self.L(7, FadeIn(g[3]))
        self.L(8)
        self.L(9)


class Hunt(Sec):
    SID = "hunt"

    def body(self):
        t = title("A treasure hunt through memory")
        cs = row(*[sq(0.95, 0.8) for _ in range(12)], buff=0.06).move_to([0, 0.9, 0])
        order = [0, 7, 3, 10, 5]
        c = code(["p = *(void **)p;"], 28, head="demo/chase.c (the measured loop body)", language="c").move_to([0, -1.75, 0])
        nums = VGroup(*[T(str(i + 1), 26, YELLOW, weight="BOLD").move_to(cs[k]) for i, k in enumerate(order)])
        ars = VGroup()
        for i in range(4):
            x, y = cs[order[i]].get_x(), cs[order[i + 1]].get_x()
            d = 0.45 + 0.12 * i
            pts = [[x, 0.45, 0], [x, 0.45 - d, 0], [y, 0.45 - d, 0], [y, 0.45, 0]] if i % 2 else \
                [[x, 1.35, 0], [x, 1.35 + d, 0], [y, 1.35 + d, 0], [y, 1.35, 0]]
            p = VMobject(color=YELLOW, stroke_width=4)
            p.set_points_as_corners(pts)
            ars.add(p)
        small = hl(VGroup(*cs[:3]), GREEN, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(cs), FadeIn(nums[0]))
        self.L(1, Create(ars[0]), FadeIn(nums[1]))
        self.L(2)
        self.L(3, Create(ars[1]), FadeIn(nums[2]))
        self.L(4, [Create(ars[2]), FadeIn(nums[3])], [Create(ars[3]), FadeIn(nums[4])])
        self.L(5)
        self.L(6, FadeIn(c))
        self.L(7)
        self.L(8, [FadeOut(ars), FadeOut(nums)], Create(small))
        self.L(9, Transform(small, hl(VGroup(*cs[:7]), YELLOW, buff=0.1)), Transform(small, hl(cs, RED, buff=0.1)))


# working set and ns per load, 4 KiB pages (demo/out.txt)
SIZES = ["4K", "8K", "16K", "32K", "48K", "64K", "128K", "256K", "512K", "1M", "2M", "3M",
         "4M", "8M", "16M", "24M", "32M", "64M", "128M", "256M", "512M"]
LAT = [1.75, 1.75, 1.75, 1.75, 1.76, 3.92, 3.95, 6.23, 7.46, 8.97, 11.18, 16.93, 23.15,
       31.31, 42.77, 151.09, 279.43, 391.42, 447.52, 444.14, 455.47]


def cx(i):
    return -5.5 + i * 0.57


def cy(v):
    return -1.65 + math.log10(v) * 1.35


def series(a, b, color):
    pl = VMobject(color=color, stroke_width=5)
    pl.set_points_as_corners([[cx(i), cy(LAT[i]), 0] for i in range(a, b + 1)])
    return VGroup(pl, *[Dot([cx(i), cy(LAT[i]), 0], radius=0.07, color=color) for i in range(a, b + 1)])


class Stairs(Sec):
    SID = "stairs"

    def body(self):
        t = title("The staircase")
        base = VGroup(Line([cx(-0.6), cy(1), 0], [cx(20.6), cy(1), 0], color=DIM, stroke_width=2))
        for v, lab in ((1, "1 ns"), (10, "10 ns"), (100, "100 ns")):
            base.add(Line([cx(-0.6), cy(v), 0], [cx(20.6), cy(v), 0], color=DIM, stroke_width=0.8))
            base.add(T(lab, 17, DIM).move_to([cx(-0.6) - 0.55, cy(v), 0]))
        for i in (0, 4, 8, 11, 14, 17, 20):
            base.add(T(SIZES[i], 17, DIM).move_to([cx(i), cy(1) - 0.27, 0]))
        base.add(T("size of the area", 17, DIM).move_to([cx(10), cy(1) - 0.62, 0]))
        s1, s2, s3, s4 = series(0, 4, GREEN), series(4, 11, YELLOW), series(11, 14, PURPLE), series(14, 20, RED)
        l1 = T("counter", 22, GREEN).move_to([cx(2), cy(1.75) + 0.4, 0])
        l2 = T("fridge", 22, YELLOW).move_to([cx(7), cy(6.2) + 0.55, 0])
        l3 = T("cellar", 22, PURPLE).move_to([cx(12), cy(31) + 0.45, 0])
        l4 = T("supermarket", 22, RED).move_to([cx(18), cy(455) + 0.4, 0])
        self.add(t)
        self.L(0, FadeIn(base))
        self.L(1, Create(s1), FadeIn(l1))
        self.L(2, Create(s2), FadeIn(l2))
        self.L(3, Create(s3), FadeIn(l3))
        self.L(4, Create(s4), FadeIn(l4))
        for k in range(5, 9):
            self.L(k)


class Carton(Sec):
    SID = "carton"

    def body(self):
        t = title("You always get the whole carton")
        cs = grid(2, 8, 1.0, 0.85, 0.08, BLUE)
        for i, c in enumerate(cs):
            c.add(T("int", 18, DIM).move_to(c))
        cs.move_to([0, 0.75, 0])
        o = hl(cs, YELLOW, buff=0.12)
        n = T("one cache line = 64 bytes = 16 ints", 27, YELLOW).move_to([0, -0.95, 0])
        n2 = row(chip("you pay for one", RED, 24), chip("15 come along", GREEN, 24), buff=0.8).move_to([0, -1.95, 0])
        self.add(t)
        self.L(0)
        one = cs[5]
        self.L(1, FadeIn(one))
        self.L(2, FadeIn(VGroup(*[c for c in cs if c is not one])))
        self.L(3)
        self.L(4, Create(o))
        self.L(5, up(n))
        self.L(6)
        self.L(7, one.animate.set_stroke(RED), up(n2[0]))
        self.L(8, up(n2[1]))
        self.L(9)
        self.L(10)


COLS4 = (BLUE, GREEN, YELLOW, PURPLE)


class Table(Sec):
    SID = "table"

    def body(self):
        t = title("A table is really one long street")
        m = VGroup(*[sq(0.62, 0.62, COLS4[i // 4]) for i in range(16)]).arrange_in_grid(4, 4, buff=0.06)
        for i, c in enumerate(m):
            c.set_fill(COLS4[i // 4], 0.25)
        m.move_to([0, 1.05, 0])
        s = row(*[sq(0.62, 0.62, COLS4[i // 4]) for i in range(16)], buff=0.06).move_to([0, -1.2, 0])
        for i, c in enumerate(s):
            c.set_fill(COLS4[i // 4], 0.25)
        lab = T("memory", 20, DIM).next_to(s, DOWN, buff=0.2)
        walk = Dot(s[0].get_center(), radius=0.13, color=FG)
        self.add(t)
        self.L(0, FadeIn(m))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(lab))
        self.L(4, LaggedStart(*[FadeIn(VGroup(*s[4 * i:4 * i + 4]), shift=DOWN * 0.3) for i in range(4)], lag_ratio=0.8, run_time=3.0))
        self.L(5, FadeIn(walk, run_time=0.3), walk.animate(run_time=1.6).move_to(s[3]))
        self.L(6)
        self.L(7, walk.animate(run_time=0.5).move_to(s[0]), walk.animate(run_time=0.6).move_to(s[4]))
        self.L(8, walk.animate(run_time=0.7).move_to(s[8]), 0.3, walk.animate(run_time=0.7).move_to(s[12]))
        self.L(9)


ROWS = ["for (int i = 0; i < n; i++)", "    for (int j = 0; j < n; j++)", "        s += a[(size_t)i * n + j];"]
COLS = ["for (int j = 0; j < n; j++)", "    for (int i = 0; i < n; i++)", "        s += a[(size_t)i * n + j];"]


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("Spot the difference")
        a = code(ROWS, 24, head="demo/rowcol.c, sum_rows (excerpt)", language="c")
        b = code(COLS, 24, head="demo/rowcol.c, sum_cols (excerpt)", language="c")
        fit(stack(a, b, buff=0.5))
        la = T("along a row", 24, GREEN).next_to(a, RIGHT, buff=0.4)
        lb = T("down a column", 24, RED).next_to(b, RIGHT, buff=0.4)
        VGroup(a, b, la, lb).set_x(0)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1)
        self.L(2)
        h = VGroup(hl(VGroup(*a.lines[:2])), hl(VGroup(*b.lines[:2])))
        self.L(3, Create(h))
        self.L(4, [FadeOut(h), FadeIn(la)], Create(h1 := hl(a.lines[1], GREEN)))
        self.L(5, FadeIn(lb), Create(h2 := hl(b.lines[1], RED)))
        self.L(6, [FadeOut(h1), FadeOut(h2)], Create(VGroup(hl(a.lines[2], BLUE), hl(b.lines[2], BLUE))))
        self.L(7)
        self.L(8)
        self.L(9)


class Result(Sec):
    SID = "result"

    def body(self):
        t = title("The same sum, two directions")
        p = term(["$ ./rowcol 256 1024 4096 8192",
                  "     N    matrix      rows ms      cols ms   cols ns/el   ratio",
                  "  1024   4096 KiB        0.218        4.147         3.95   19.1x",
                  "  8192 262144 KiB       52.968     2716.984        40.49   51.3x"], 21, head=SHORT)
        b = bars([("row by row", 0.218, "0.2", GREEN), ("column by column", 4.147, "4.1", RED)], " ms", 1.7)
        fit(stack(p, b, buff=0.8))
        hide(p, 2)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 2))
        self.L(1, grow(b[0]))
        self.L(2, grow(b[1]))
        self.L(3)
        self.L(4, Create(h := hl(p.lines[2])))
        self.L(5, FadeOut(h), show(p, 3))
        self.L(6, Create(hl(p.lines[3], RED)))
        self.L(7)
        self.L(8)


class Count(Sec):
    SID = "count"

    def body(self):
        t = title("Counting the cartons")
        a = stack(T("row by row", 26, DIM), T("65,538", 54, GREEN, weight="BOLD"), T("one trip for 16 numbers", 22, GREEN), buff=0.35)
        b = stack(T("column by column", 26, DIM), T("1,048,577", 54, RED, weight="BOLD"), T("one trip for every number", 22, RED), buff=0.35)
        cg = chip("cachegrind: a pretend cache", PURPLE, 24)
        cap = T("trips for a table of 1024 x 1024 numbers", 22, DIM)
        fit(stack(cg, cap, row(a, b, buff=1.8), buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(cg))
        self.L(3, FadeIn(cap))
        self.L(4, FadeIn(a[0]), FadeIn(a[1]))
        self.L(5, FadeIn(a[2]))
        self.L(6, FadeIn(b[0]), FadeIn(b[1]))
        self.L(7, FadeIn(b[2]))
        self.L(8)


class Ahead(Sec):
    SID = "ahead"

    def body(self):
        t = title("The helper that runs ahead")
        a = row(*[sq(0.85, 0.8) for _ in range(12)], buff=0.08).move_to([0, 0.95, 0])
        b = row(*[sq(0.85, 0.8) for _ in range(12)], buff=0.08).move_to([0, -1.25, 0])
        la = T("in a line: the next ones are already here", 23, GREEN).next_to(a, DOWN, buff=0.25)
        lb = T("jumping around: no idea what comes next", 23, RED).next_to(b, DOWN, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(a))
        self.L(5, LaggedStart(*[fillc(c, BLUE) for c in a[:4]], lag_ratio=0.5, run_time=1.6),
               LaggedStart(*[fillc(c, GREEN) for c in a[4:7]], lag_ratio=0.3, run_time=1.0), FadeIn(la))
        self.L(6, FadeIn(b), LaggedStart(*[fillc(b[k], BLUE) for k in (2, 9, 5, 11)], lag_ratio=0.6, run_time=1.8), FadeIn(lb))
        self.L(7)
        self.L(8)


class Shuffled(Sec):
    SID = "shuffled"

    def body(self):
        t = title("In order, or shuffled")
        p = term(["$ ./seqrand", "order           best ms", "sequential         11.3", "random            227.0"], 22, head=ENV)
        b = bars([("in order", 11.3, "11", GREEN), ("shuffled", 227.0, "227", RED)], " ms", 0.032)
        fit(stack(p, b, buff=0.6))
        hide(p, 1)
        nodes = [box("item", 1.3, 0.7, YELLOW, size=20).move_to([x, y, 0]) for x, y in ((-4.8, 0.9), (1.8, 1.5), (-1.6, -0.3), (4.8, -0.1))]
        ars = VGroup(*[Line(nodes[i].get_center(), nodes[i + 1].get_center(), color=DIM, stroke_width=4) for i in range(3)])
        lst = T("a linked list: you only learn the next place when you arrive", 23, YELLOW).move_to([0, -1.6, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1, 3), grow(b[0]))
        self.L(3, show(p, 3), grow(b[1]))
        self.L(4)
        self.L(5, [FadeOut(p), FadeOut(b)], FadeIn(nodes[0]))
        self.add(ars.set_z_index(-1).set_opacity(0))
        steps = []
        for i in range(3):
            steps += [[ars[i].animate(run_time=0.7).set_opacity(1), FadeIn(nodes[i + 1], run_time=0.7)]]
        self.L(6, *steps)
        self.L(7, FadeIn(lst))
        arr = row(*[box("item", 1.3, 0.7, GREEN, size=20) for _ in range(4)], buff=0).move_to([0, 0.5, 0])
        self.L(8, [*[FadeOut(m) for m in (*nodes, ars, lst)], FadeIn(arr)])


class Strange(Sec):
    SID = "strange"

    def body(self):
        t = title("One number is cursed")
        p = term(["$ ./rowcol 1000 1024 1025",
                  "     N    matrix      rows ms      cols ms   cols ns/el   ratio",
                  "  1000   3906 KiB        0.445        0.776         0.78    1.7x",
                  "  1024   4096 KiB        0.472        4.798         4.58   10.2x",
                  "  1025   4104 KiB        0.466        0.790         0.75    1.7x"], 20, head=ENV)
        b = bars([("1000 columns", 0.776, "0.8", GREEN), ("1024 columns", 4.798, "4.8", RED), ("1025 columns", 0.790, "0.8", GREEN)],
                 " ms, going down", 1.0, h=0.42, size=22)
        fit(stack(p, b, buff=0.6))
        hide(p, 2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 2), grow(b[0]))
        self.L(3, show(p, 3), grow(b[1]))
        self.L(4, show(p, 4), grow(b[2]))
        self.L(5)
        self.L(6)
        self.L(7, Create(hl(p.lines[3], RED)))


class Parking(Sec):
    SID = "parking"

    def body(self):
        t = title("A parking garage with rules")
        g = grid(6, 12, 0.62, 0.42, 0.06).move_to([0.6, 0.75, 0])
        lab = VGroup(*[T(f"row {i}", 17, DIM).next_to(g[12 * i], LEFT, buff=0.25) for i in range(6)])
        cap = T("64 rows (6 drawn), 12 places each", 21, DIM).next_to(g, DOWN, buff=0.25)
        bad = T("every step lands in the same row", 25, RED).move_to([0, -2.0, 0])
        good = T("one more column: spread out again", 25, GREEN).move_to([0, -2.0, 0])
        spread = [3, 14, 29, 40, 52, 66]
        self.add(t)
        self.L(0, FadeIn(g), FadeIn(cap))
        self.L(1)
        self.L(2, FadeIn(lab))
        o = hl(VGroup(*g[24:36]), YELLOW)
        self.L(3, Create(o))
        self.L(4, FadeOut(o), LaggedStart(*[fillc(g[k], BLUE) for k in spread], lag_ratio=0.2, run_time=1.0))
        self.L(5, [g[k].animate.set_fill(PANEL, 1).set_stroke(DIM) for k in spread],
               LaggedStart(*[fillc(c, RED) for c in g[24:36]], lag_ratio=0.2, run_time=2.0), FadeIn(bad))
        self.L(6)
        self.L(7, [*[g[k].animate.set_fill(PANEL, 1).set_stroke(DIM) for k in range(24, 36)], FadeOut(bad)],
               [*[fillc(g[k], GREEN) for k in (1, 5, 13, 20, 26, 33, 38, 45, 50, 57, 61, 70)], FadeIn(good)])
        self.L(8)
        self.L(9)


class Layout(Sec):
    SID = "layout"

    def body(self):
        t = title("Four million particles")
        parts = VGroup()
        for _ in range(3):
            fs = row(*[box(n, w, 0.6, YELLOW if n == "x" else DIM, size=17) for n, w in
                       (("x", 0.7), ("y", 0.7), ("z", 0.7), ("speed", 1.9), ("id", 0.8), ("name", 4.0))], buff=0.04)
            parts.add(fs)
        parts.arrange(DOWN, buff=0.25)
        xs = row(*[box("x", 0.55, 0.6, GREEN, size=17) for _ in range(16)], buff=0.04)
        l1 = T("one particle = one carton of 64 bytes", 22, DIM)
        l2 = T("only the x values: 16 in one carton", 22, GREEN)
        fit(stack(l1, parts, xs, l2, buff=0.35))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(parts))
        self.L(3, FadeIn(l1))
        self.L(4, Create(h := VGroup(*[hl(p[0], YELLOW, buff=0.03) for p in parts])))
        self.L(5, [VGroup(*p[1:]).animate.set_opacity(0.3) for p in parts])
        self.L(6)
        self.L(7, LaggedStart(*[FadeIn(x) for x in xs], lag_ratio=0.1, run_time=1.6))
        self.L(8, FadeIn(l2))


class LayoutRun(Sec):
    SID = "layout_run"

    def body(self):
        t = title("Packed together, more than 4x faster")
        p = term(["$ ./aos", "AoS:   17.37 ms   (reads 256 MiB of lines)", "SoA:    3.84 ms   (reads  16 MiB)"], 23, head=SHORT)
        b = bars([("structs", 17.37, "17.4", RED), ("separate array", 3.84, "3.8", GREEN)], " ms", 0.4)
        n = chip("used together? keep it together", YELLOW, 26)
        fit(stack(p, b, n, buff=0.55))
        hide(p, 1)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, [show(p, 1), *grow(b[0])])
        self.L(2, [show(p, 2), *grow(b[1])])
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = [("memory is far", "a few small fridges sit nearby", RED), ("cartons", "data travels 64 bytes at a time", YELLOW),
                 ("walk in order", "and use the whole carton", GREEN), ("used together", "kept together", BLUE)]
        g = VGroup()
        for n, d, c in items:
            r = VGroup(box(n, 3.6, 0.75, c, size=24), T(d, 24))
            r[1].next_to(r[0], RIGHT, buff=0.5)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next: virtual memory, the addresses that aren't real", BLUE, 23)
        fit(stack(g, nx, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6)
        self.L(7, up(nx))
        self.L(8)
