"""arch02 scenes. Terminal text is copied from real runs of demo/run.sh (Ubuntu 24.04 on a
laptop, kernel 6.17, gcc 13.3, valgrind 3.22, Intel Core Ultra 7 265H, pinned to cpu 0).
objdump tabs are expanded to spaces; shortened output says so."""
import math

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, VMobject, Write, Dot,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (Ubuntu 24.04 laptop, gcc 13.3, pinned: taskset -c 0)"
TOP, BOT = 2.7, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2, x=0.0):
    """Scale g to fit between the title and the subtitle zone, centred on x."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([x, top - g.height / 2, 0])
    return g


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def sq(w=0.5, h=None, color=DIM, fill=PANEL, op=1.0, sw=2):
    return Rectangle(width=w, height=h or w, color=color, fill_color=fill, fill_opacity=op, stroke_width=sw)


def grid(rows, cols, w=0.4, color=DIM):
    g = VGroup(*[sq(w, w, color) for _ in range(rows * cols)])
    return g.arrange_in_grid(rows, cols, buff=0.05)


def fillc(cell, color):
    return cell.animate.set_fill(color, 0.35).set_stroke(color)   # translucent: labels stay readable


# ---------------------------------------------------------------- latency chart (ladder, huge)
SIZES = ["4K", "8K", "16K", "32K", "48K", "64K", "128K", "256K", "512K", "1M", "2M", "3M",
         "4M", "8M", "16M", "24M", "32M", "64M", "128M", "256M", "512M"]
LAT4K = [1.75, 1.75, 1.75, 1.75, 1.76, 3.92, 3.95, 6.23, 7.46, 8.97, 11.18, 16.93, 23.15,
         31.31, 42.77, 151.09, 279.43, 391.42, 447.52, 444.14, 455.47]
LAT2M = [1.75, 1.75, 1.75, 1.75, 1.75, 3.92, 3.93, 6.68, 7.42, 8.95, 7.44, 13.15, 22.49,
         26.45, 28.74, 58.92, 248.19, 335.36, 380.45, 385.52, 401.41]


def cx(i):
    return -5.5 + i * 0.55


def cy(v):
    return -1.55 + math.log10(v) * 1.3


def cpt(i, v):
    return [cx(i), cy(v), 0]


def chart_base():
    """Axes, tick labels and the four shaded regions (L1, L2, L3, DRAM)."""
    g = VGroup()
    x0, x1 = cx(-0.5), cx(20.5)
    regions = [(-0.5, 4.5, GREEN, "L1  48K"), (4.5, 11.5, YELLOW, "L2  3M"),
               (11.5, 14.5, PURPLE, "L3  24M"), (14.5, 20.5, RED, "DRAM")]
    for a, b, c, lab in regions:
        r = Rectangle(width=cx(b) - cx(a), height=cy(1000) - cy(1) + 0.1, stroke_width=0,
                      fill_color=c, fill_opacity=0.10)
        r.move_to([(cx(a) + cx(b)) / 2, (cy(1000) + cy(1)) / 2, 0])
        t = T(lab, 18, c).move_to([(cx(a) + cx(b)) / 2, cy(1000) - 0.18, 0])
        g.add(r, t)
    g.add(Line([x0, cy(1), 0], [x1, cy(1), 0], color=DIM, stroke_width=2))
    for v, lab in ((1, "1 ns"), (10, "10"), (100, "100")):
        g.add(Line([x0, cy(v), 0], [x1, cy(v), 0], color=DIM, stroke_width=0.8, stroke_opacity=0.5))
        g.add(T(lab, 16, DIM).move_to([x0 - 0.45, cy(v), 0]))
    for i in (0, 4, 7, 9, 11, 13, 15, 18, 20):
        g.add(T(SIZES[i], 15, DIM).move_to([cx(i), cy(1) - 0.3, 0]))
    g.add(T("working set (log-ish steps)", 16, DIM).move_to([cx(10), cy(1) - 0.62, 0]))
    return g


def series(vals, a, b, color):
    """Polyline with dots through points a..b (inclusive)."""
    pl = VMobject(color=color, stroke_width=4)
    pl.set_points_as_corners([cpt(i, vals[i]) for i in range(a, b + 1)])
    dots = VGroup(*[Dot(cpt(i, vals[i]), radius=0.06, color=color) for i in range(a, b + 1)])
    return VGroup(pl, dots)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  02", 20, BLUE, weight="BOLD")
        big = T("Caches and the memory hierarchy", 52, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.2)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.25)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        core = box("core", 2.2, 0.9, GREEN, sub="fast")
        cache = box("caches", 2.2, 0.9, BLUE, sub="small, fast")
        dram = box("DRAM", 2.2, 0.9, RED, sub="big, slow")
        row = VGroup(core, cache, dram).arrange(RIGHT, buff=1.4).next_to(bar, DOWN, buff=0.45)
        direct = arrow(core, dram)
        a1, a2 = arrow(core, cache), arrow(cache, dram)
        self.L(1, FadeIn(core), GrowArrow(direct), FadeIn(dram))
        self.L(2, FadeOut(direct), FadeIn(cache), [GrowArrow(a1), GrowArrow(a2)])
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "cache lines", "sets and ways", "latency ladder", "locality")]).arrange(RIGHT, buff=0.25)
        topics.next_to(row, DOWN, buff=0.4)
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.6))
        slow = chip("same sum, same matrix: 19x slower", RED, 22).next_to(topics, DOWN, buff=0.35)
        self.L(4, FadeIn(slow, shift=UP * 0.2), Indicate(topics[0], color=YELLOW))
        env = T("measured on a laptop  ·  Core Ultra 7  ·  Ubuntu 24.04  ·  gcc 13.3  ·  all output is real", 19, GREEN)
        env.next_to(slow, DOWN, buff=0.3)
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- wall
class Wall(Sec):
    SID = "wall"

    def body(self):
        t = title("The memory wall")
        cyc = Rectangle(width=0.09, height=0.5, color=GREEN, fill_color=GREEN, fill_opacity=1)
        r1 = VGroup(cyc, T("one cycle: a fraction of a nanosecond", 22, GREEN)).arrange(RIGHT, buff=0.3)
        r1.to_edge(LEFT, buff=0.8).set_y(1.9)
        barw = 11.6
        dbar = Rectangle(width=barw, height=0.55, color=RED, fill_color=PANEL, fill_opacity=1, stroke_width=3)
        dbar.set_x(0).set_y(0.75)
        dlab = T("DRAM read: on the order of 100 ns", 22, RED).next_to(dbar, UP, buff=0.12).align_to(dbar, LEFT)
        ticks = VGroup(*[Rectangle(width=0.07, height=0.4, stroke_width=0, fill_color=GREEN, fill_opacity=1)
                         .move_to(dbar.get_left() + RIGHT * (0.2 + k * 0.185)) for k in range(61)])
        idle = T("hundreds of cycles with nothing to do: the memory wall", 22, YELLOW)
        idle.next_to(dbar, DOWN, buff=0.2)
        core = box("core", 1.8, 0.8, GREEN, size=22)
        cache = box("cache", 1.8, 0.8, BLUE, size=22)
        dram = box("DRAM", 1.8, 0.8, RED, size=22)
        ch = VGroup(core, cache, dram).arrange(RIGHT, buff=1.3).set_y(-0.85)
        c1, c2 = arrow(core, cache), arrow(cache, dram)
        loc = VGroup(chip("temporal: the same data again", PURPLE, 20),
                     chip("spatial: the neighbours", PURPLE, 20)).arrange(RIGHT, buff=0.4).set_y(-1.95)
        self.add(t)
        self.L(0, FadeIn(r1, shift=RIGHT * 0.2))
        self.L(1, FadeIn(dlab), Create(dbar))
        self.L(2, LaggedStart(*[FadeIn(k) for k in ticks], lag_ratio=0.02, run_time=2.0), FadeIn(idle))
        self.L(3, FadeIn(core), FadeIn(cache), FadeIn(dram), [GrowArrow(c1), GrowArrow(c2)])
        self.L(4, FadeIn(loc[0], shift=UP * 0.2), FadeIn(loc[1], shift=UP * 0.2))


# ---------------------------------------------------------------- machine
MACH = ["$ lscpu | grep -E 'Model name|L1d|L2|L3'",
        "Model name:                              Intel(R) Core(TM) Ultra 7 265H",
        "L1d cache:                               480 KiB (12 instances)",
        "L2 cache:                                28 MiB (9 instances)",
        "L3 cache:                                24 MiB (1 instance)",
        "$ for i in 0 1 2 3; do ...cpu0/cache/index$i/...; done   # formatted by run.sh",
        "L1 Data: 48K, 12 ways, 64 sets, 64-byte lines",
        "L1 Instruction: 64K, 16 ways, 64 sets, 64-byte lines",
        "L2 Unified: 3072K, 12 ways, 4096 sets, 64-byte lines",
        "L3 Unified: 24576K, 12 ways, 32768 sets, 64-byte lines"]


class Machine(Sec):
    SID = "machine"

    def body(self):
        t = title("This laptop's caches")
        tm = term(MACH, 18, head=ENV)
        fit(tm, top=2.55, bottom=-1.3)
        reveal(tm, 5)
        chips = VGroup(chip("48 KiB / 64 B = 768 lines", BLUE, 22), chip("768 / 12 ways = 64 sets", YELLOW, 22))
        chips.arrange(RIGHT, buff=0.5).set_y(-1.95)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 5, 6))
        b = hl(tm.lines[6])
        self.L(1, show(tm, 6, 7), Create(b))
        self.L(2, show(tm, 7, 9), swap(b, VGroup(hl(tm.lines[7]), hl(tm.lines[8]))))
        self.L(3, show(tm, 9, 10), swap(b, VGroup(hl(tm.lines[9]), hl(tm.lines[2]))))
        self.L(4, swap(b, hl(tm.lines[6])), FadeIn(chips[0], shift=UP * 0.2), FadeIn(chips[1], shift=UP * 0.2))


# ---------------------------------------------------------------- hierarchy
class Hierarchy(Sec):
    SID = "hierarchy"

    def body(self):
        t = title("The memory hierarchy")
        spec = [("registers", 1.7, 0.9, GREEN), ("L1", 1.9, 1.15, GREEN), ("L2", 2.3, 1.4, YELLOW),
                ("L3", 2.7, 1.65, PURPLE), ("DRAM", 3.1, 1.9, RED)]
        bx = VGroup(*[box(n, w, h, c, size=26) for n, w, h, c in spec]).arrange(RIGHT, buff=0.35).set_y(0.9)
        grow = Line(bx.get_left() + DOWN * 1.35, bx.get_right() + DOWN * 1.35, color=DIM, stroke_width=4)
        grow.add_tip()
        gl = T("bigger  ·  slower  ·  cheaper per byte", 22, DIM).next_to(grow, DOWN, buff=0.12)
        sizes = VGroup(*[T(s, 22, FG).next_to(bx[i], DOWN, buff=0.12)
                         for i, s in enumerate(["in the core", "48 KiB", "3 MiB", "24 MiB", "62 GB"])])
        sizes.shift(DOWN * 0.0)
        lats = VGroup(*[T(s, 20, c).next_to(bx[i], UP, buff=0.12)
                        for i, (s, c) in enumerate([("", FG), ("~1 ns", GREEN), ("a few ns", GREEN),
                                                    ("10-40 ns", YELLOW), ("~100 ns", RED)])])
        hint = T("typical published figures; we measure our own later", 20, DIM).set_y(-2.25)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(b_, shift=UP * 0.2) for b_ in bx], lag_ratio=0.25, run_time=2.0),
               [GrowFromEdge(grow, LEFT), FadeIn(gl)])
        self.L(1, LaggedStart(*[FadeIn(s) for s in sizes], lag_ratio=0.2, run_time=1.6))
        self.L(2, LaggedStart(*[FadeIn(s) for s in lats], lag_ratio=0.2, run_time=1.6), FadeIn(hint))


# ---------------------------------------------------------------- line
class CacheLine(Sec):
    SID = "line"

    def body(self):
        t = title("The cache line: 64 bytes")
        tm = term(["$ getconf LEVEL1_DCACHE_LINESIZE", "64"], 20, head=ENV)
        rows = []
        for r in range(2):
            cs = VGroup(*[VGroup(sq(0.56, 0.56, BLUE, PANEL), T(str(r * 64 + k * 4), 13, DIM)) for k in range(16)])
            for c in cs:
                c[1].move_to(c[0])
            cs.arrange(RIGHT, buff=0)
            rows.append(cs)
        strip = VGroup(*rows).arrange(DOWN, buff=0.75).move_to([0.6, 0.5, 0])
        lab0 = T("line 0: bytes 0-63", 20, DIM).next_to(rows[0], UP, buff=0.1).align_to(rows[0], LEFT)
        lab1 = T("line 1: bytes 64-127", 20, DIM).next_to(rows[1], UP, buff=0.1).align_to(rows[1], LEFT)
        note = T("each cell = one 4-byte int, labelled with its byte address", 18, DIM).next_to(rows[1], DOWN, buff=0.15)
        tm.scale(0.85).to_edge(LEFT, buff=0.7).set_y(-1.85)
        self.add(t)
        self.L(0, FadeIn(strip), FadeIn(lab0), FadeIn(lab1), FadeIn(note))
        self.L(1, FadeIn(tm))
        rd = T("read byte 70", 22, YELLOW)
        rd.next_to(rows[1][1], DOWN, buff=0.12)
        rd.shift(RIGHT * 0.0)
        ar = arrow(rd, rows[1][1], how="up", color=YELLOW)
        bl = hl(rows[1], GREEN, buff=0.04)
        self.L(2, FadeOut(note), FadeIn(rd), Create(bl), [c[0].animate.set_fill(GREEN, 0.35) for c in rows[1]])
        self.L(3, rows[1][1][0].animate.set_fill(YELLOW, 0.35))
        res = T("1 miss, then 15 hits", 24, GREEN).next_to(bl, DOWN, buff=0.6).set_x(rows[1].get_center()[0])
        res.shift(RIGHT * 2.2)
        res.set_y(-1.75)
        self.L(4, FadeOut(rd), FadeIn(res), Indicate(bl, color=YELLOW))


# ---------------------------------------------------------------- address
class Address(Sec):
    SID = "address"

    def body(self):
        t = title("Where does a line go?")
        cw = 0.55
        left = -5.0
        fields = [("tag", 4, PURPLE), ("index  (6 bits)", 6, YELLOW), ("offset  (6 bits)", 6, BLUE)]
        fb, x = [], left
        for name, n, c in fields:
            w = n * cw
            b = box(name, w - 0.06, 0.65, c, size=20)
            b.move_to([x + w / 2, 2.1, 0])
            fb.append(b)
            x += w
        subs = [T("which line of the set", 17, PURPLE), T("which of 64 sets", 17, YELLOW),
                T("byte inside the line", 17, BLUE)]
        for s, b in zip(subs, fb):
            s.next_to(b, DOWN, buff=0.1)

        def bits(bs):
            g = VGroup()
            for k, ch in enumerate(bs):
                col = PURPLE if k < 4 else (YELLOW if k < 10 else BLUE)
                c = VGroup(sq(cw, 0.55, col, PANEL), T(ch, 22, FG, mono=True))
                c[1].move_to(c[0])
                g.add(c)
            return g.arrange(RIGHT, buff=0).move_to([left + 8 * cw, 0, 0])

        r1 = bits("0001000001000000").set_y(0.55)
        r2 = bits("0010000001000000").set_y(-0.55)
        c1 = T("0x1040\ntag 1 · set 1\noffset 0", 19, FG).move_to([5.45, 0.55, 0])
        c2 = T("0x2040\ntag 2 · set 1\noffset 0", 19, FG).move_to([5.45, -0.55, 0])
        same = hl(VGroup(r1[4:10], r2[4:10]), GREEN, buff=0.1)
        sametxt = T("same set, different lines", 22, GREEN).set_y(-1.65)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(b, shift=DOWN * 0.15) for b in fb], lag_ratio=0.3, run_time=1.6))
        self.L(1, [FadeIn(subs[2]), FadeIn(subs[1])], Indicate(fb[2]), Indicate(fb[1]))
        self.L(2, FadeIn(subs[0]), Indicate(fb[0], color=PURPLE))
        self.L(3, FadeIn(r1), FadeIn(c1))
        self.L(4, FadeIn(r2), FadeIn(c2), Create(same), FadeIn(sametxt))


# ---------------------------------------------------------------- assoc
class Assoc(Sec):
    SID = "assoc"

    def body(self):
        t = title("Ways: lines per set")
        d = grid(6, 1, 0.5, DIM).move_to([-4.7, -0.05, 0])
        s = grid(6, 4, 0.5, DIM).move_to([0.0, -0.05, 0])
        f = grid(1, 6, 0.5, DIM).move_to([4.5, -0.05, 0])
        dl = T("direct mapped\n1 way", 22, FG).next_to(d, UP, buff=0.3)
        sl = T("set associative\nour L1: 12 ways", 22, FG).next_to(s, UP, buff=0.3)
        fl = T("fully associative\n1 set", 22, FG).next_to(f, UP, buff=0.3)
        sl.set_y(dl.get_y())
        fl.set_y(dl.get_y())
        self.add(t)
        self.L(0, FadeIn(sl), FadeIn(s))
        ev = T("evicted", 20, RED).next_to(d[2], RIGHT, buff=0.2)
        self.L(1, [FadeIn(dl), FadeIn(d)], fillc(d[2], BLUE), [fillc(d[2], RED), FadeIn(ev)])
        self.L(2, FadeIn(fl), FadeIn(f), LaggedStart(*[fillc(c, BLUE) for c in f], lag_ratio=0.15, run_time=1.5))
        row = VGroup(*s[8:12])
        b = hl(row, YELLOW, buff=0.05)
        cmp_ = T("compare the tags of one set", 20, YELLOW).next_to(s, DOWN, buff=0.25)
        self.L(3, Create(b), FadeIn(cmp_), LaggedStart(*[fillc(c, GREEN) for c in row], lag_ratio=0.2, run_time=1.0))
        full = VGroup(*s[8:12])
        vic = T("set full: one line is the victim", 20, RED).next_to(s, DOWN, buff=0.25)
        self.L(4, FadeOut(cmp_), FadeIn(vic), fillc(full[1], RED), Indicate(full[1], color=RED))


# ---------------------------------------------------------------- misses
class Misses(Sec):
    SID = "misses"

    def body(self):
        t = title("Three kinds of miss, two write rules")
        g1, g2, g3 = grid(4, 4, 0.4), grid(4, 4, 0.4), grid(4, 4, 0.4)
        VGroup(g1, g2, g3).arrange(RIGHT, buff=2.1).set_y(0.55)
        n1 = T("compulsory", 26, YELLOW).next_to(g1, UP, buff=0.3)
        n2 = T("capacity", 26, RED).next_to(g2, UP, buff=0.3)
        n3 = T("conflict", 26, PURPLE).next_to(g3, UP, buff=0.3)
        c1 = T("first touch of a line", 20, FG).next_to(g1, DOWN, buff=0.2)
        c2 = T("working set > cache", 20, FG).next_to(g2, DOWN, buff=0.2)
        c3 = T("room left, wrong set", 20, FG).next_to(g3, DOWN, buff=0.2)
        wb = chip("write back: a store marks the line dirty", GREEN, 20)
        wa = chip("write allocate: a store miss fetches the line first", BLUE, 20)
        VGroup(wb, wa).arrange(DOWN, buff=0.25).set_y(-1.85)
        self.add(t)
        self.L(0, FadeIn(n1), FadeIn(g1), fillc(g1[5], YELLOW), FadeIn(c1))
        self.L(1, FadeIn(n2), FadeIn(g2), LaggedStart(*[fillc(c, RED) for c in g2], lag_ratio=0.05, run_time=1.2),
               FadeIn(c2), FadeIn(n3), FadeIn(g3), LaggedStart(*[fillc(c, PURPLE) for c in g3[4:8]], lag_ratio=0.2),
               FadeIn(c3))
        self.L(2, FadeIn(wb, shift=UP * 0.2))
        self.L(3, FadeIn(wa, shift=UP * 0.2))


# ---------------------------------------------------------------- rowcol_code
RC_SRC = ["long sum_rows(const int *a, int n) {",
          "    long s = 0;",
          "    for (int i = 0; i < n; i++)",
          "        for (int j = 0; j < n; j++)",
          "            s += a[(size_t)i * n + j];",
          "    return s;",
          "}",
          "long sum_cols(const int *a, int n) {",
          "    long s = 0;",
          "    for (int j = 0; j < n; j++)",
          "        for (int i = 0; i < n; i++)",
          "            s += a[(size_t)i * n + j];",
          "    return s;",
          "}"]


class RowColCode(Sec):
    SID = "rowcol_code"

    def body(self):
        t = title("Same sum, two loop orders")
        mat = VGroup(*[VGroup(sq(0.55, 0.55, BLUE, PANEL), T(str(k), 17, FG, mono=True)) for k in range(16)])
        for c in mat:
            c[1].move_to(c[0])
        mat.arrange_in_grid(4, 4, buff=0)
        matlab = T("4 x 4 matrix, element = i*N + j", 20, DIM).next_to(mat, UP, buff=0.15)
        VGroup(matlab, mat).move_to([-4.5, 1.4, 0])
        strip = VGroup(*[sq(0.26, 0.45, BLUE, PANEL, sw=1.5) for _ in range(16)]).arrange(RIGHT, buff=0)
        strip.next_to(mat, DOWN, buff=0.45).set_x(mat.get_x())
        slab = T("memory: row after row", 20, DIM).next_to(strip, DOWN, buff=0.12)
        cd = code(RC_SRC, 16, head="demo/rowcol.c (excerpt, noinline removed)", max_w=7.6, max_h=4.6)
        cd.move_to([3.0, 0.2, 0])
        tm = term(["$ gcc -O2 -Wall rowcol.c -o rowcol", "$ taskset -c 0 ./rowcol 256 1024 4096 8192"], 18, head=ENV)
        tm.scale(0.75).move_to([-3.0, -1.85, 0])
        self.add(t)
        self.L(0, FadeIn(matlab), FadeIn(mat))
        self.L(1, FadeIn(strip), FadeIn(slab), LaggedStart(*[fillc(c, GREEN) for c in strip[:4]], lag_ratio=0.1))
        b1 = hl(VGroup(*cd.lines[2:5]), GREEN)
        order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
        col_order = [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15]
        self.L(2, FadeIn(cd), Create(b1),
               LaggedStart(*[fillc(strip[k], GREEN) for k in order], lag_ratio=0.2, run_time=2.4))
        b2 = hl(VGroup(*cd.lines[9:12]), RED)
        self.L(3, swap(b1, b2),
               [strip[k].animate.set_fill(PANEL, 1).set_stroke(BLUE) for k in order],
               LaggedStart(*[fillc(strip[k], RED) for k in col_order], lag_ratio=0.3, run_time=2.5))
        self.L(4, FadeIn(tm), Indicate(b1, color=YELLOW))


# ---------------------------------------------------------------- rowcol_run
RUN_OUT = ["$ taskset -c 0 ./rowcol 256 1024 4096 8192",
           "     N    matrix      rows ms      cols ms   cols ns/el   ratio",
           "   256    256 KiB        0.013        0.034         0.52    2.6x",
           "  1024   4096 KiB        0.218        4.147         3.95   19.1x",
           "  4096  65536 KiB       14.494      163.065         9.72   11.3x",
           "  8192 262144 KiB       52.968     2716.984        40.49   51.3x"]


class RowColRun(Sec):
    SID = "rowcol_run"

    def body(self):
        t = title("Rows vs columns, measured on a laptop")
        tm = term(RUN_OUT, 18, head=ENV)
        data = [("256 x 256", 2.6, GREEN), ("1024 x 1024", 19.1, YELLOW), ("4096 x 4096", 11.3, YELLOW),
                ("8192 x 8192", 51.3, RED)]
        bars = VGroup()
        for lab, r, c in data:
            l = T(lab, 20, FG)
            b = Rectangle(width=r * 0.1, height=0.34, stroke_width=0, fill_color=c, fill_opacity=0.9)
            v = T(f"{r}x slower", 20, c)
            row = VGroup(l, b, v)
            bars.add(row)
        for row in bars:
            row[0].set_x(0)
        for row in bars:
            row[1].next_to(row[0], RIGHT, buff=0.3)
            row[2].next_to(row[1], RIGHT, buff=0.2)
        grp = VGroup(tm, bars)
        bars.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        grp.arrange(DOWN, buff=0.4)
        fit(grp, top=2.65, bottom=-2.5)
        # align bars on a common left edge
        lx = bars.get_left()[0]
        for row in bars:
            row[1].next_to(row[0], RIGHT, buff=0.3)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 3), FadeIn(bars[0], shift=RIGHT * 0.2))
        self.L(1, show(tm, 3, 4), FadeIn(bars[1], shift=RIGHT * 0.2))
        self.L(2, show(tm, 4, 5), FadeIn(bars[2], shift=RIGHT * 0.2))
        self.L(3, show(tm, 5, 6), FadeIn(bars[3], shift=RIGHT * 0.2))
        self.L(4, Indicate(bars[3][2], color=YELLOW), Indicate(bars[1][2], color=YELLOW))


# ---------------------------------------------------------------- asm
ASM_OUT = ["$ objdump -d --no-addresses --disassemble=sum_cols cgmat | grep -E 'movslq|add +\\$0x1000'",
           "  48 63 08              movslq (%rax),%rcx",
           "  48 05 00 10 00 00     add    $0x1000,%rax",
           "$ gcc -O2 -fopt-info-loop-optimized cgmat.c 2>&1 | grep -c interchanged",
           "0",
           "$ gcc -O3 -fopt-info-loop-optimized cgmat.c 2>&1 | grep interchanged",
           "cgmat.c:18:23: optimized: loops interchanged in loop nest"]


class Asm(Sec):
    SID = "asm"

    def body(self):
        t = title("What the compiler really emitted")
        tm = term(ASM_OUT, 17, head=ENV + "  # -o flags omitted")
        tm.move_to([0, 1.2, 0])
        fit(tm, top=2.6, bottom=-0.2)
        reveal(tm, 1)
        hop = VGroup(*[box(s, 1.9, 0.6, BLUE, size=19) for s in ("a[0]", "a[1024]", "a[2048]", "a[3072]")])
        hop.arrange(RIGHT, buff=1.5).set_y(-1.05)
        hl_ = VGroup(*[arrow(hop[i], hop[i + 1]) for i in range(3)])
        hlab = VGroup(*[T("+4096 B", 16, YELLOW).next_to(hl_[i], UP, buff=0.04) for i in range(3)])
        c1 = chip("-O2: not interchanged", RED, 20)
        c2 = chip("-O3: interchanged (N constant)", GREEN, 20)
        c3 = chip("N only known at run time: fix the loops yourself", YELLOW, 20)
        VGroup(c1, c2).arrange(RIGHT, buff=0.4).set_y(-2.05)
        c3.set_y(-2.05)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 3), swap_in(hop), LaggedStart(*[GrowArrow(a) for a in hl_], lag_ratio=0.3, run_time=1.2),
               FadeIn(hlab))
        self.L(2, Indicate(tm.lines[2], color=YELLOW))
        self.L(3, show(tm, 3, 7), FadeIn(c1), FadeIn(c2))
        self.L(4, FadeOut(c1), FadeOut(c2), FadeIn(c3))


def swap_in(g):
    return FadeIn(g, shift=UP * 0.2)


# ---------------------------------------------------------------- cachegrind
CG_OUT = ["$ valgrind --tool=cachegrind --cache-sim=yes --D1=49152,12,64 --LL=25165824,12,64 ./cgmat rows",
          "$ cg_annotate --show=Dr,D1mr cg.rows | grep -E 'sum_(rows|cols)$'",
          "  262,145 (88.6%)        65,538 (98.1%)           sum_rows",
          "$ (the same two commands with ./cgmat cols and cg.cols)   # shortened",
          "  1,048,577 (96.9%)      1,048,577 (99.9%)           sum_cols",
          "  # columns: Dr = data reads, D1mr = L1 data read misses"]


class Cachegrind(Sec):
    SID = "cachegrind"

    def body(self):
        t = title("Counting misses with cachegrind")
        tm = term(CG_OUT, 17, head=ENV)
        tm.move_to([0, 1.3, 0])
        fit(tm, top=2.6, bottom=-0.3)
        reveal(tm, 0)
        la = VGroup(*[sq(0.28, 0.4, DIM) for _ in range(16)]).arrange(RIGHT, buff=0.03)
        lb = VGroup(*[sq(0.28, 0.4, DIM) for _ in range(16)]).arrange(RIGHT, buff=0.03)
        VGroup(la, lb).arrange(RIGHT, buff=0.7).set_y(-1.35)
        lat = T("rows: 1 miss per line", 20, GREEN).next_to(la, DOWN, buff=0.15)
        lbt = T("cols: 1 miss per read", 20, RED).next_to(lb, DOWN, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 2), Indicate(tm.lines[0], color=YELLOW))
        r = hl(tm.lines[2], GREEN)
        self.L(2, show(tm, 2, 3), Create(r), FadeIn(la), FadeIn(lat),
               fillc(la[0], RED), LaggedStart(*[fillc(c, GREEN) for c in la[1:]], lag_ratio=0.1, run_time=1.5))
        c = hl(tm.lines[4], RED)
        self.L(3, show(tm, 3, 6), swap(r, c), FadeIn(lb), FadeIn(lbt),
               LaggedStart(*[fillc(x, RED) for x in lb], lag_ratio=0.1, run_time=1.5))
        self.L(4, Indicate(c, color=YELLOW))


# ---------------------------------------------------------------- pow2
P2_OUT = ["$ taskset -c 0 ./rowcol 1000 1024 1025",
          "     N    matrix      rows ms      cols ms   cols ns/el   ratio",
          "  1000   3906 KiB        0.445        0.776         0.78    1.7x",
          "  1024   4096 KiB        0.472        4.798         4.58   10.2x",
          "  1025   4104 KiB        0.466        0.790         0.75    1.7x"]


class Pow2(Sec):
    SID = "pow2"

    def body(self):
        t = title("A power of two is the worst row length")
        tm = term(P2_OUT, 18, head=ENV)
        tm.move_to([0, 1.5, 0])
        fit(tm, top=2.65, bottom=0.2)
        reveal(tm, 2)
        ga = grid(4, 16, 0.3, DIM)
        gb = grid(4, 16, 0.3, DIM)
        VGroup(ga, gb).arrange(RIGHT, buff=0.7).set_y(-1.15)
        ta = T("N = 1024: stride 4096 B", 20, RED).next_to(ga, UP, buff=0.12)
        tb = T("N = 1025: stride 4100 B", 20, GREEN).next_to(gb, UP, buff=0.12)
        sa = T("1024 lines, all in 1 of 64 sets", 19, RED).next_to(ga, DOWN, buff=0.12)
        sb = T("lines spread over all 64 sets", 19, GREEN).next_to(gb, DOWN, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 2, 5))
        b = VGroup(hl(tm.lines[3], RED), hl(tm.lines[4], GREEN))
        self.L(2, Create(b))
        self.L(3, FadeIn(ga), FadeIn(ta), FadeIn(sa), fillc(ga[0], RED))
        self.L(4, FadeIn(gb), FadeIn(tb), FadeIn(sb),
               LaggedStart(*[fillc(c, GREEN) for c in gb], lag_ratio=0.03, run_time=2.4))


# ---------------------------------------------------------------- conflict
CF_OUT = ["$ taskset -c 0 ./conflict   # shortened: rows 32 and 64 left out",
          "  lines   stride 4096 (ns)   stride 4160 (ns)",
          "      4               1.75               1.75",
          "      8               1.75               1.75",
          "     12               1.84               1.75",
          "     13               3.93               1.75",
          "     16               3.86               1.61",
          "     24               3.69               1.75"]


class Conflict(Sec):
    SID = "conflict"

    def body(self):
        t = title("Making a conflict miss on purpose")
        ways = VGroup(*[sq(0.5, 0.5, DIM) for _ in range(12)]).arrange(RIGHT, buff=0.06)
        ways.move_to([0.8, 1.85, 0])
        wl = T("one L1 set:\n12 ways", 19, FG).next_to(ways, LEFT, buff=0.3)
        ring = T("ring of K lines, 4096 B apart: all map to this set", 20, YELLOW).next_to(ways, DOWN, buff=0.12)
        tm = term(CF_OUT, 17, head=ENV)
        tm.move_to([-2.2, -0.6, 0])
        tm.scale(0.95)
        tm.to_edge(LEFT, buff=0.5).set_y(-0.75)
        side = T("4160 B apart: set changes every step", 20, GREEN).move_to([4.2, 0.0, 0])
        ok = T("4160 column:\nalways ~1.75 ns\n(an L1 hit)", 20, GREEN).move_to([5.2, -1.0, 0])
        ev = T("13th line\nevicts one,\nevery lap", 20, RED).move_to([5.2, -1.0, 0])
        note = T("rows 32 and 64 are in demo/out.txt;\n32 is fast again, unexplained", 18, DIM).move_to([5.0, -1.9, 0])
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(wl), FadeIn(ways), FadeIn(ring))
        self.L(1, FadeIn(side, shift=UP * 0.2))
        self.L(2, FadeOut(side), FadeIn(tm), show(tm, 0, 8), FadeIn(ok))
        b = hl(VGroup(tm.lines[4], tm.lines[5]), YELLOW)
        self.L(3, Create(b), FadeOut(ok),
               LaggedStart(*[fillc(c, BLUE) for c in ways], lag_ratio=0.2, run_time=2.4))
        self.L(4, FadeIn(ev), fillc(ways[0], RED), Indicate(ways[0], color=RED))
        self.L(5, FadeOut(ev), FadeIn(note))


# ---------------------------------------------------------------- stride
ST_OUT = [" stride    bytes   accesses    best ms  ns/access",
          "      1        4   16777216       7.49       0.45",
          "      2        8    8388608       4.64       0.55",
          "      4       16    4194304       3.12       0.74",
          "      8       32    2097152       2.74       1.31",
          "     16       64    1048576       2.28       2.18",
          "     32      128     524288       1.96       3.73",
          "     64      256     262144       1.73       6.58",
          "    128      512     131072       1.52      11.58",
          "    256     1024      65536       1.08      16.43"]


class Stride(Sec):
    SID = "stride"

    def body(self):
        t = title("What does a cache line cost?")
        tm = term(["$ taskset -c 0 ./stride"] + ST_OUT, 16, head=ENV)
        tm.to_edge(LEFT, buff=0.4).set_y(0.35)
        fit(tm, top=2.6, bottom=-1.2, x=-3.0)
        sa = VGroup(*[sq(0.3, 0.3, DIM) for _ in range(48)]).arrange_in_grid(3, 16, buff=0.03)
        sb = VGroup(*[sq(0.3, 0.3, DIM) for _ in range(48)]).arrange_in_grid(3, 16, buff=0.03)
        VGroup(sa, sb).arrange(DOWN, buff=0.65).move_to([3.1, 0.9, 0])
        la = T("stride 1: every int", 19, GREEN).next_to(sa, UP, buff=0.1)
        lb = T("stride 16: one int per line", 19, RED).next_to(sb, UP, buff=0.1)
        reveal(tm, 0)
        chipc = chip("cost follows lines touched, not ints", YELLOW, 22).set_y(-2.05)
        self.add(t)
        self.L(0, [FadeIn(tm), FadeIn(sa), FadeIn(la), FadeIn(sb), FadeIn(lb)],
               [fillc(c, GREEN) for c in sa] + [fillc(sb[k], RED) for k in (0, 16, 32)])
        self.L(1, show(tm, 0, 7), Indicate(tm.lines[1], color=GREEN))
        b = hl(VGroup(tm.lines[2], tm.lines[6]), YELLOW)
        self.L(2, show(tm, 7, 11), Create(b))
        self.L(3, FadeIn(chipc, shift=UP * 0.2))


# ---------------------------------------------------------------- ladder
class Ladder(Sec):
    SID = "ladder"

    def body(self):
        t = title("The latency ladder, measured")
        base = chart_base()
        chase = chip("pointer chase: each load needs the last", BLUE, 19).move_to([-3.1, 1.2, 0])
        sa = series(LAT4K, 0, 4, GREEN)
        sb = series(LAT4K, 4, 11, YELLOW)
        sc = series(LAT4K, 11, 14, PURPLE)
        sd = series(LAT4K, 14, 20, RED)
        la = T("1.75 ns", 20, GREEN).move_to([cx(2), cy(1.75) + 0.3, 0])
        lb = T("3.9 ns", 20, YELLOW).move_to([cx(5.4), cy(3.9) + 0.35, 0])
        lb2 = T("6 to 17 ns", 20, YELLOW).move_to([cx(8.6), cy(10) - 0.55, 0])
        lc = T("23-43 ns", 20, PURPLE).move_to([cx(12.7), cy(40) + 0.5, 0])
        ld = T("~450 ns", 20, RED).move_to([cx(18.0), cy(455) - 0.55, 0])
        why = T("(much higher than expected,\ncause not found)", 18, RED).move_to([cx(17.0), cy(30), 0])
        steps = chip("each step costs several times more", FG, 20).move_to([-3.1, 1.2, 0])
        self.add(t)
        self.L(0, FadeIn(base))
        self.L(1, FadeIn(chase, shift=UP * 0.2))
        self.L(2, Create(sa[0], run_time=1.2), FadeIn(sa[1]), FadeIn(la))
        self.L(3, Create(sb[0], run_time=1.5), FadeIn(sb[1]), FadeIn(lb), FadeIn(lb2))
        self.L(4, Create(sc[0], run_time=1.2), FadeIn(sc[1]), FadeIn(lc))
        self.L(5, Create(sd[0], run_time=1.5), FadeIn(sd[1]), FadeIn(ld), FadeIn(why))
        self.L(6, FadeOut(chase), FadeIn(steps, shift=UP * 0.2), Indicate(base[-1], color=YELLOW))


# ---------------------------------------------------------------- huge
class Huge(Sec):
    SID = "huge"

    def body(self):
        t = title("Part of the creep is address translation")
        va = chip("virtual address", BLUE, 22)
        tr = box("translate", 2.4, 0.8, YELLOW, size=22, sub="TLB, page tables")
        pa = chip("physical address", GREEN, 22)
        row = VGroup(va, tr, pa).arrange(RIGHT, buff=1.2).set_y(1.9)
        a1, a2 = arrow(va, tr), arrow(tr, pa)
        pages = VGroup(T("24 MiB in 4 KiB pages: 6144 pages", 22, RED),
                       T("24 MiB in 2 MiB pages: 12 pages", 22, GREEN)).arrange(DOWN, buff=0.2).set_y(0.55)
        cd = code(["if (huge) madvise(buf, lines * 64, MADV_HUGEPAGE);"], 20,
                  head="demo/chase.c (excerpt)", max_w=11.5)
        cd.set_y(-0.95)
        top = VGroup(row, a1, a2, pages, cd)
        base = chart_base()
        s4 = series(LAT4K, 0, 20, BLUE)
        s2 = series(LAT2M, 0, 20, GREEN)
        key = VGroup(T("4 KiB pages", 20, BLUE), T("2 MiB pages (madvise)", 20, GREEN)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        key.move_to([-3.6, 0.9, 0])
        l1 = T("11.2 -> 7.4 ns", 19, GREEN).move_to([cx(10), cy(30) + 0.3, 0])
        l2 = T("151 -> 59 ns", 19, GREEN).move_to([cx(13.0), cy(215) + 0.15, 0])
        fin = chip("caches unchanged: only translation got cheaper", GREEN, 20).set_y(-2.1)
        self.add(t)
        self.L(0, FadeIn(row), [GrowArrow(a1), GrowArrow(a2)])
        self.L(1, FadeIn(pages[0], shift=UP * 0.2), FadeIn(pages[1], shift=UP * 0.2))
        self.L(2, FadeIn(cd))
        self.L(3, FadeOut(top), FadeIn(base), FadeIn(key), [Create(s4[0]), FadeIn(s4[1])])
        self.L(4, [Create(s2[0]), FadeIn(s2[1])], FadeIn(l1), FadeIn(l2))


# ---------------------------------------------------------------- prefetch
SR_OUT = ["$ taskset -c 0 ./seqrand",
          "order           best ms",
          "sequential         11.3",
          "random            227.0"]


class Prefetch(Sec):
    SID = "prefetch"

    def body(self):
        t = title("The hardware prefetcher")
        mem = VGroup(*[sq(0.62, 0.62, BLUE, PANEL) for _ in range(14)]).arrange(RIGHT, buff=0.04).set_y(1.8)
        rd = T("load", 20, YELLOW).next_to(mem[3], UP, buff=0.1)
        pf = T("prefetched", 19, BLUE).next_to(mem[5], UP, buff=0.1)
        chips = VGroup(chip("streams to the next line", PURPLE, 20), chip("detects a constant stride", PURPLE, 20),
                       chip("exact rules: not public", DIM, 20)).arrange(RIGHT, buff=0.3).set_y(0.35)
        tm = term(SR_OUT, 20, head=ENV)
        bars = VGroup(
            VGroup(T("sequential", 22, FG), Rectangle(width=0.05 * 11.3, height=0.4, stroke_width=0, fill_color=GREEN, fill_opacity=1)),
            VGroup(T("random", 22, FG), Rectangle(width=0.035 * 227, height=0.4, stroke_width=0, fill_color=RED, fill_opacity=1)))
        for r in bars:
            r[0].set_x(-5.0)
        for r in bars:
            r[1].next_to(r[0], RIGHT, buff=0.3)
        bars.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        vals = VGroup(T("11.3 ms", 22, GREEN).next_to(bars[0][1], RIGHT, buff=0.2),
                      T("227 ms: 20x", 22, RED).next_to(bars[1][1], RIGHT, buff=0.2))
        grp = VGroup(tm, bars).arrange(DOWN, buff=0.45)
        fit(grp, top=2.6, bottom=-2.5)
        vals[0].next_to(bars[0][1], RIGHT, buff=0.2)
        vals[1].next_to(bars[1][1], RIGHT, buff=0.2)
        reveal(tm, 1)
        # timelines: dependent vs independent misses
        dep = VGroup(*[Rectangle(width=2.6, height=0.3, stroke_width=0, fill_color=RED, fill_opacity=0.9)
                       for _ in range(4)]).arrange(RIGHT, buff=0.05)
        dep.move_to([-0.3, 1.9, 0])
        depl = T("dependent (pointer chase): misses in a row", 20, RED).next_to(dep, UP, buff=0.12)
        ind = VGroup(*[Rectangle(width=2.6, height=0.3, stroke_width=0, fill_color=GREEN, fill_opacity=0.9)
                       for _ in range(4)]).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        for k, r in enumerate(ind):
            r.shift(RIGHT * 0.25 * k)
        ind.move_to([-3.6, 0.0, 0]).align_to(dep, LEFT)
        indl = T("independent (shuffled sum): misses overlap", 20, GREEN).next_to(ind, UP, buff=0.12)
        indl.align_to(dep, LEFT)
        ind.next_to(indl, DOWN, buff=0.12).align_to(dep, LEFT)
        nodes = VGroup(*[box(f"node {k}", 1.6, 0.6, BLUE, size=18) for k in range(4)]).arrange(RIGHT, buff=0.9).set_y(-1.75)
        nar = VGroup(*[arrow(nodes[k], nodes[k + 1]) for k in range(3)])
        nl = T("next pointer = a dependent load", 20, YELLOW).next_to(nodes, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(mem), FadeIn(rd), fillc(mem[3], YELLOW),
               [fillc(mem[4], BLUE), fillc(mem[5], BLUE), fillc(mem[6], BLUE)], FadeIn(pf))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.3, run_time=1.8))
        self.L(2, FadeOut(mem), FadeOut(rd), FadeOut(pf), FadeOut(chips), FadeIn(tm), show(tm, 0, 1))
        self.L(3, show(tm, 1, 4), FadeIn(bars[0], shift=RIGHT * 0.2), FadeIn(vals[0]),
               FadeIn(bars[1], shift=RIGHT * 0.2), FadeIn(vals[1]))
        self.L(4, FadeOut(tm), FadeOut(bars), FadeOut(vals), FadeIn(depl), FadeIn(dep), FadeIn(indl),
               LaggedStart(*[FadeIn(r) for r in ind], lag_ratio=0.2, run_time=1.6))
        self.L(5, FadeIn(nl), FadeIn(nodes), LaggedStart(*[GrowArrow(a) for a in nar], lag_ratio=0.3, run_time=1.4))


# ---------------------------------------------------------------- aos_soa
class AosSoa(Sec):
    SID = "aos_soa"

    def body(self):
        t = title("Data layout: array of structs vs struct of arrays")
        cd = code(["struct particle { float x, y, z, vx, vy, vz; int id; char name[36]; };   // 64 bytes"],
                  17, head="demo/aos.c (excerpt)", max_w=12.5)
        cd.set_y(2.2)
        aos = VGroup()
        for _ in range(4):
            line = VGroup(sq(3.0, 0.55, DIM, PANEL), sq(0.45, 0.55, YELLOW, PANEL, 1, 2),
                          T("x", 20, YELLOW), T("y z vx vy vz id name", 16, DIM))
            line[1].move_to(line[0].get_left() + RIGHT * 0.28)
            line[2].move_to(line[1])
            line[3].move_to(line[0].get_center() + RIGHT * 0.5)
            aos.add(line)
        aos.arrange(RIGHT, buff=0.1)
        aosl = T("array of structs: one cache line per particle, 4 bytes used", 20, RED).next_to(aos, UP, buff=0.1)
        ga = VGroup(aosl, aos).move_to([0, 0.5, 0])
        soa = VGroup(*[VGroup(sq(0.5, 0.5, YELLOW, PANEL), T("x", 17, YELLOW)) for _ in range(16)])
        for c in soa:
            c[1].move_to(c[0])
        soa.arrange(RIGHT, buff=0)
        soal = T("struct of arrays: 16 x values in one line", 20, GREEN).next_to(soa, UP, buff=0.1)
        gs = VGroup(soal, soa).move_to([0, -1.1, 0])
        tm = term(["$ taskset -c 0 ./aos",
                   "sizeof(struct particle) = 64",
                   "AoS:   17.37 ms   (reads 256 MiB of lines)",
                   "SoA:    3.84 ms   (reads  16 MiB)"], 22, head=ENV)
        tm.move_to([0, -0.15, 0])
        reveal(tm, 1)
        chipv = chip("4.5x faster; not 16x: probably the add chain (unverified)", YELLOW, 20)
        chipv.set_y(-2.0)
        self.add(t)
        self.L(0, FadeIn(cd))
        self.L(1, FadeIn(aosl), LaggedStart(*[FadeIn(a) for a in aos], lag_ratio=0.2, run_time=1.5))
        self.L(2, FadeIn(soal), FadeIn(soa))
        self.L(3, FadeOut(ga), FadeOut(gs), FadeIn(tm), show(tm, 1, 4))
        self.L(4, Indicate(tm.lines[2], color=RED), Indicate(tm.lines[3], color=GREEN), FadeIn(chipv, shift=UP * 0.2))


# ---------------------------------------------------------------- rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("Five habits that follow")
        items = ["Walk memory in order: row by row, last index fastest",
                 "Keep hot data together, move cold data away (struct of arrays)",
                 "Prefer contiguous containers: vector over list",
                 "Avoid power-of-two strides: pad by one int or one line",
                 "Measure: cachegrind counts misses, a timer decides"]
        cols = [GREEN, BLUE, PURPLE, YELLOW, RED]
        rows = VGroup(*[VGroup(box(str(k + 1), 0.7, 0.7, cols[k], size=26), T(s, 24, FG)).arrange(RIGHT, buff=0.35)
                        for k, s in enumerate(items)]).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        fit(rows, top=2.5, bottom=-2.4)
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(rows[k], shift=RIGHT * 0.3))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        chain = VGroup(*[box(n, 1.6, 0.7, c, size=22) for n, c in
                         (("core", GREEN), ("L1", GREEN), ("L2", YELLOW), ("L3", PURPLE), ("DRAM", RED))])
        chain.arrange(RIGHT, buff=0.8).set_y(1.9)
        arrs = VGroup(*[arrow(chain[k], chain[k + 1]) for k in range(4)])
        geo = VGroup(chip("64 B line", BLUE, 22), chip("tag | index | offset", YELLOW, 22),
                     chip("N ways per set", PURPLE, 22)).arrange(RIGHT, buff=0.3).set_y(0.8)
        lat = VGroup(T("1.75 ns", 24, GREEN), T("3.9 ns", 24, YELLOW), T("23-43 ns", 24, PURPLE),
                     T("~450 ns", 24, RED)).arrange(RIGHT, buff=0.9).set_y(-0.15)
        lat.set_x(1.2)
        res = VGroup(VGroup(chip("19x  rows vs columns", RED, 20), chip("13 lines: conflict cliff", RED, 20)).arrange(RIGHT, buff=0.3),
                     VGroup(chip("20x  random order", RED, 20), chip("4.5x  data layout", RED, 20)).arrange(RIGHT, buff=0.3)
                     ).arrange(DOWN, buff=0.25).set_y(-0.9)
        nxt = box("next: arch03, virtual memory", 6.2, 0.8, BLUE, size=24, sub="page tables, the TLB, page faults")
        nxt.set_y(-2.0)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(c) for c in chain], lag_ratio=0.2, run_time=1.6),
               LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.2, run_time=1.6))
        self.L(1, FadeIn(geo, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(x) for x in lat], lag_ratio=0.3, run_time=1.6))
        self.L(3, FadeOut(lat), FadeIn(res, shift=UP * 0.2))
        self.L(4, FadeIn(nxt, shift=UP * 0.2))
