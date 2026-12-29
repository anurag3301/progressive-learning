"""dsa01 scenes. The arrays replay demo/out/*.txt (traces printed by demo/search.rs); the counts,
bars and the chart read demo/out/count.txt, bench.txt and build.txt. Everything was run on a small
VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
import math
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Square, VGroup, VMobject, Write,
)

from algo import Array, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, title,
)

TOP, BOT = 2.5, -2.5
VALUES = [3, 7, 12, 18, 21, 26, 31, 35, 42, 47, 53, 58, 64, 71, 77, 85]
VPS = "measured on a small VPS, rustc 1.75"


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred there."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    return g.move_to([0, (top + bottom) / 2, 0])


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def dur(scene, k):
    return scene._sents[k]["dur"]


def by_ptr(path, name):
    """The trace split at every move of one pointer: one part per comparison."""
    parts = []
    for o in load_trace(path):
        if o["op"] == "ptr" and o["name"] == name or not parts:
            parts.append([])
        parts[-1].append(o)
    return parts


def join(parts):
    return [o for p in parts for o in p]


LIN = by_ptr("demo/out/linear.txt", "i")            # 14 parts
BIN = by_ptr("demo/out/binary.txt", "mid")          # 4 parts
MISS = by_ptr("demo/out/binary_miss.txt", "mid")    # 4 parts


def table(name):
    """Number rows of one demo/out table."""
    ls = (l.split() for l in Path("demo/out", name).read_text(encoding="utf-8").splitlines())
    return [[float(x) for x in p] for p in ls if p and p[0].isdigit()]


BENCH, COUNT = table("bench.txt"), table("count.txt")


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  01", 20, BLUE, weight="BOLD")
        big = T("Is it in the list?", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        arr = Array(VALUES, style="cells", width=11, index=False)
        three = row(chip("linear search", FG, 24), chip("binary search", PURPLE, 24), chip("hash set", GREEN, 24))
        clock = chip("... and a clock", YELLOW, 24)
        fit(stack(kick, big, bar, arr, three, clock, buff=0.45), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(arr))
        self.L(2)
        self.L(3)
        self.L(4, LaggedStart(*[up(c) for c in three], lag_ratio=0.5, run_time=2.4))
        self.L(5, up(clock))
        self.L(6)
        self.L(7, GrowFromEdge(bar, LEFT))


class Steps(Sec):
    SID = "steps"

    def body(self):
        t = title("Seconds or steps?")
        face = Circle(1.1, color=YELLOW, stroke_width=5).set_fill(PANEL, 1)
        watch = VGroup(face, Line(face.get_center(), face.get_center() + UP * 0.8, color=YELLOW, stroke_width=5),
                       Line(face.get_center(), face.get_center() + RIGHT * 0.5, color=YELLOW, stroke_width=5),
                       Rectangle(width=0.3, height=0.25, color=YELLOW).next_to(face, UP, buff=0))
        w1 = T("your idea + your computer", 24, YELLOW)
        qs = VGroup(*[box("?", 0.8, 0.8, BLUE, size=28) for _ in range(5)]).arrange(RIGHT, buff=0.12)
        s1 = T("one step = look at one number", 24, BLUE)
        left, right = stack(watch, w1, buff=0.5), stack(qs, s1, buff=0.8)
        fit(row(left, right, buff=1.6))
        right.align_to(left, DOWN)
        same = chip("the same count on every computer", GREEN, 24).next_to(qs, UP, buff=0.7)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(watch))
        self.L(2)
        self.L(3, up(w1))
        self.L(4)
        self.L(5)
        self.L(6, [watch.animate.set_opacity(0.25), w1.animate.set_opacity(0.4)], FadeIn(qs))
        self.L(7, up(s1), Indicate(qs[0], color=YELLOW))
        self.L(8, up(same))
        self.L(9)
        self.L(10, [watch.animate.set_stroke(opacity=1), w1.animate.set_opacity(1)])


class Linear(Sec):
    SID = "linear"

    def body(self):
        t = title("Looking for 71")
        arr = Array(VALUES, style="cells", width=12.6).move_to([0, 1.0, 0])
        res = chip("found after 14 steps", GREEN, 28).move_to([0, -1.2, 0])
        src = T("replayed from the program's own output: demo/out/linear.txt", 20, DIM).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1)
        for k, (a, b) in ((2, (0, 1)), (3, (1, 1)), (4, (1, 3)), (5, (3, 6)), (6, (6, 8)), (7, (8, 11)), (8, (11, 14))):
            ops = join(LIN[a:b])
            if k == 8:
                self.L(k, arr.replay(ops, dur(self, k) - 0.4), up(res, run_time=0.8))
            elif ops:
                self.L(k, arr.replay(ops, dur(self, k)))
            else:
                self.L(k)
        self.L(9, FadeIn(src))


class LinearCode(Sec):
    SID = "linear_code"

    def body(self):
        t = title("Linear search")
        c = code(["for i in 0..v.len() {",
                  "    if v[i] == x {",
                  "        return Some(i);",
                  "    }",
                  "}",
                  "None"], 30, head="demo/search.rs  (shortened: tracing left out)", language="rust")
        order = chip("any order will do", GREEN, 26)
        fit(stack(c, order, buff=0.5))
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[0])))
        self.L(2, FadeOut(b), Create(b := hl(VGroup(*L[1:3]), GREEN)))
        self.L(3)
        self.L(4, FadeOut(b), Create(b := hl(L[5], RED)))
        self.L(5, FadeOut(b))
        self.L(6, up(order))
        self.L(7)


def squares(n, color=BLUE, s=0.135):
    return VGroup(*[Square(s, color=color, stroke_width=1.5).set_fill(PANEL, 1) for _ in range(n)]).arrange(RIGHT, buff=0.02)


class Double(Sec):
    SID = "double"

    def body(self):
        t = title("What if the list gets longer?")
        rows = VGroup()
        for n in (16, 32, 64):
            rows.add(VGroup(T(f"{n} numbers", 22, DIM), squares(n), T(f"{n} steps", 22, YELLOW)))
        for k, r in enumerate(rows):
            y = 1.7 - k * 0.95
            r[0].move_to([-5.7, y, 0])
            r[1].move_to([-4.6, y, 0], aligned_edge=LEFT)
            r[2].next_to(r[1], RIGHT, buff=0.25)
        rule = chip("twice the list, twice the work", BLUE, 26).move_to([0, -1.2, 0])
        mil = chip("1,000,000 numbers: up to 1,000,000 steps", RED, 26).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, [FadeIn(rows[0][0]), FadeIn(rows[0][1])])
        self.L(1, up(rows[0][2]))
        self.L(2, Indicate(rows[0][1][-1], color=RED, scale_factor=2))
        self.L(3, [FadeIn(rows[1][0]), FadeIn(rows[1][1])])
        self.L(4, up(rows[1][2]))
        self.L(5, [FadeIn(rows[2][0]), FadeIn(rows[2][1])], up(rows[2][2]))
        self.L(6, up(rule))
        self.L(7)
        self.L(8, up(mil))


class Dictionary(Sec):
    SID = "dictionary"

    def body(self):
        t = title("How you use a dictionary")
        pages = VGroup(*[Rectangle(width=0.2, height=1.9, color=BLUE, stroke_width=2).set_fill(PANEL, 1)
                         for _ in range(41)]).arrange(RIGHT, buff=0.03).move_to([0, 1.1, 0])
        az = VGroup(T("A", 30, FG).next_to(pages, LEFT, buff=0.3), T("Z", 30, FG).next_to(pages, RIGHT, buff=0.3))
        mid = pages[20]
        here = T("open here", 22, YELLOW).next_to(mid, DOWN, buff=0.2)
        gone = T("can't be in here", 24, RED).move_to([pages[9].get_x(), here.get_y(), 0])
        arr = Array(VALUES, style="cells", width=11, index=False).move_to([0, -1.2, 0])
        lab = T("in order, too", 22, GREEN).next_to(arr, DOWN, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(pages), FadeIn(az))
        self.L(2, Indicate(pages[0], color=RED))
        self.L(3, [mid.animate.set_stroke(YELLOW, 5), up(here)])
        self.L(4)
        self.L(5, [pages[:20].animate.set_opacity(0.2), FadeIn(gone)])
        self.L(6)
        self.L(7, Indicate(az, color=GREEN))
        self.L(8, FadeIn(arr), FadeIn(lab))


class Binary(Sec):
    SID = "binary"

    def body(self):
        t = title("71 again, the dictionary way")
        arr = Array(VALUES, style="cells", width=12.6).move_to([0, 1.5, 0])
        parts = [join([p]) for p in BIN]
        left = hl(VGroup(*[arr.items[k] for k in range(8)]), RED)
        res = chip("4 steps instead of 14", GREEN, 28).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, arr.replay(parts[0][:2], dur(self, 1) - 0.2))
        self.L(2, Create(left))
        self.L(3, FadeOut(left, run_time=0.5), arr.replay(parts[0][2:], dur(self, 3) - 0.6))
        self.L(4, arr.replay(parts[1], dur(self, 4)))
        self.L(5, arr.replay(parts[2], dur(self, 5)))
        self.L(6, arr.replay(parts[3][:1], dur(self, 6)))
        self.L(7, arr.replay(parts[3][1:], dur(self, 7) + 0.3))
        self.L(8, up(res))
        self.L(9)


class BinaryCode(Sec):
    SID = "binary_code"

    def body(self):
        t = title("Binary search")
        c = code(["while lo < hi {",
                  "    let mid = lo + (hi - lo) / 2;",
                  "    if v[mid] == x { return Some(mid); }",
                  "    if v[mid] < x { lo = mid + 1; }",
                  "    else { hi = mid; }",
                  "}",
                  "None"], 27, head="demo/search.rs  (shortened, lines joined)", language="rust")
        rng = Rectangle(width=8, height=0.5, color=BLUE).set_fill(BLUE, 0.2)
        lo, hi = T("lo", 26, YELLOW, mono=True), T("hi", 26, YELLOW, mono=True)
        lo.next_to(rng, LEFT, buff=0.2)
        hi.next_to(rng, RIGHT, buff=0.2)
        fit(stack(VGroup(rng, lo, hi), c, buff=0.45))
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c), [FadeIn(rng), FadeIn(lo), FadeIn(hi)])
        self.L(1, Indicate(rng, color=BLUE, scale_factor=1.05))
        self.L(2, Create(b := hl(VGroup(*L[1:3]), BLUE), run_time=0.8))
        self.L(3, FadeOut(b), Create(b := hl(L[3], YELLOW)))
        self.L(4, FadeOut(b), Create(b := hl(L[4], PURPLE)))
        w = rng.width
        self.L(5, FadeOut(b), [rng.animate.stretch_to_fit_width(w / 2, about_edge=RIGHT), lo.animate.shift(RIGHT * w / 2)])
        self.L(6, Create(hl(L[6], RED)))
        self.L(7)


class Miss(Sec):
    SID = "miss"

    def body(self):
        t = title("Looking for 50")
        arr = Array(VALUES, style="cells", width=12.6).move_to([0, 1.5, 0])
        res = chip("not here, after 4 steps", RED, 28).move_to([0, -1.9, 0])
        seen = VGroup(*[hl(arr.items[p[1]["i"]], YELLOW, buff=0.03) for p in MISS])
        self.add(t)
        self.L(0, FadeIn(arr))
        for k in range(3):
            self.L(k + 1, arr.replay(MISS[k], dur(self, k + 1)))
        self.L(4, arr.replay(MISS[3], dur(self, 4) - 0.5), up(res, run_time=0.8))
        self.L(5, LaggedStart(*[Create(s) for s in seen], lag_ratio=0.4, run_time=2))
        self.L(6)


class Race(Sec):
    SID = "race"

    def body(self):
        t = title("Side by side")
        la = Array(VALUES, style="cells", width=10.5, index=False).move_to([0.9, 1.75, 0])
        ba = Array(VALUES, style="cells", width=10.5, index=False).move_to([0.9, -0.35, 0])
        ln = T("linear", 24, FG).next_to(la, LEFT, buff=0.3)
        bn = T("binary", 24, PURPLE).next_to(ba, LEFT, buff=0.3)
        w = chip("14 steps against 4", GREEN, 26).move_to([-4.5, -2.1, 0])
        done = T("done", 26, GREEN, weight="BOLD").move_to([-5.6, -1.0, 0])
        self.add(t)
        self.L(0, [FadeIn(la), FadeIn(ba)])
        self.L(1, up(ln), up(bn))
        self.L(2)
        self.L(3, [la.replay(LIN[0], dur(self, 3)), ba.replay(BIN[0], dur(self, 3))])
        d = dur(self, 4) + 0.5
        self.L(4, [la.replay(join(LIN[1:4]), d), ba.replay(join(BIN[1:4]), d)])
        self.L(5, [la.replay(join(LIN[4:6]), dur(self, 5)), FadeIn(done)])
        self.L(6, la.replay(join(LIN[6:8]), dur(self, 6)))
        self.L(7, la.replay(join(LIN[8:11]), dur(self, 7) + 0.3))
        self.L(8, la.replay(join(LIN[11:14]), dur(self, 8) + 0.3))
        self.L(9, up(w))


class Million(Sec):
    SID = "million"

    def body(self):
        t = title("From 16 to a million")
        a, b = COUNT[0], COUNT[-1]
        cells_ = [["", "16 numbers", "1,048,576 numbers"],
                  ["linear search", f"{a[1]:.0f} steps", f"{b[1]:,.0f} steps"],
                  ["binary search", f"{a[2]:.0f} steps", f"{b[2]:.0f} steps"]]
        cols = [FG, FG, PURPLE]
        g = VGroup()
        for i, r in enumerate(cells_):
            g.add(VGroup(*[T(s or " ", 28 if j else 26, DIM if i == 0 else cols[i], mono=bool(j and i)) for j, s in enumerate(r)]))
            for j, x in enumerate((-4.6, -0.7, 4.0)):
                if r[j]:
                    g[i][j].move_to([x, 1.8 - 1.1 * i, 0])
        g[0][0].move_to([-4.6, 1.8, 0])
        src = T("average steps per search, counted by the program", 18, DIM).move_to([0, -1.2, 0])
        one = chip("double the list: just one more step", GREEN, 28).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0, [FadeIn(g[0][1]), FadeIn(g[1][0]), FadeIn(g[2][0]), FadeIn(g[1][1]), FadeIn(g[2][1]), FadeIn(src)])
        self.L(1, up(g[0][2]))
        self.L(2, up(g[1][2]))
        self.L(3, up(g[2][2]))
        self.L(4, Create(hl(g[2][2], GREEN, buff=0.15), run_time=0.8))
        self.L(5)
        self.L(6, Indicate(g[0][2], color=YELLOW))
        self.L(7, Indicate(VGroup(g[2][1], g[2][2]), color=GREEN))
        self.L(8)
        self.L(9, up(one))


class BigO(Sec):
    SID = "bigo"

    def body(self):
        t = title("Big O: the shape of the curve")
        ox, oy, W, H, N = -4.8, -2.1, 7.6, 4.3, 64
        axes = VGroup(Line([ox, oy, 0], [ox + W, oy, 0], color=DIM), Line([ox, oy, 0], [ox, oy + H, 0], color=DIM))
        xl = T("size of the list (n)", 18, DIM).move_to([ox + W / 2, oy - 0.25, 0])
        yl = T("steps", 18, DIM).next_to([ox, oy + H, 0], LEFT, buff=0.15)

        def curve(f, c):
            return VMobject(color=c, stroke_width=6).set_points_as_corners(
                [[ox + W * n / N, oy + H * f(n) / N, 0] for n in range(1, N + 1)])
        lin, log = curve(lambda n: n, RED), curve(math.log2, PURPLE)
        l1 = VGroup(T("O(n)", 32, RED, weight="BOLD"), T("linear search", 20, DIM)).arrange(DOWN, buff=0.08)
        l2 = VGroup(T("O(log n)", 32, PURPLE, weight="BOLD"), T("binary search", 20, DIM)).arrange(DOWN, buff=0.08)
        l1.next_to(lin.get_end(), RIGHT, buff=0.3).shift(DOWN * 0.3)
        l2.next_to(log.get_end(), RIGHT, buff=0.3)
        sec = chip("not seconds, just the shape", YELLOW, 22).move_to([4.6, 0.3, 0])
        self.add(t)
        self.L(0, FadeIn(axes), [FadeIn(xl), FadeIn(yl)])
        self.L(1, up(l1), Create(lin, run_time=1.8))
        self.L(2)
        self.L(3)
        self.L(4, up(l2), Create(log, run_time=1.8))
        self.L(5, Indicate(l2, color=PURPLE))
        self.L(6, up(sec))
        self.L(7, Indicate(VGroup(lin, log), color=YELLOW, scale_factor=1.02))
        self.L(8)


class HashSetScene(Sec):
    SID = "hashset"

    def body(self):
        t = title("A coat check for numbers")
        x, h, s = box("71", 1.7, 0.9, YELLOW, 30), box("a little math", 3.0, 0.9, PURPLE, 26), box("hook 5", 2.0, 0.9, BLUE, 26)
        top = row(x, h, s, buff=1.0)
        hooks = VGroup(*[VGroup(box(v, 1.25, 0.9, GREEN if i == 5 else DIM, 26), T(str(i), 18, DIM)).arrange(DOWN, buff=0.12)
                         for i, v in enumerate(["", "26", "", "3", "", "71", "", "42"])]).arrange(RIGHT, buff=0.08)
        o1 = chip("O(1): one jump, however full it is (usually)", GREEN, 24)
        fit(stack(top, hooks, o1, buff=0.75))
        top.set_x(hooks[5].get_x() - (s.get_x() - top.get_x()))
        a1, a2, a3 = arrow(x, h, how="right"), arrow(h, s, how="right"), arrow(s, hooks[5][0], how="down", color=GREEN)
        note = T("a hand-made picture", 16, DIM).next_to(hooks, DOWN, buff=0.12).align_to(hooks, RIGHT)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(hooks), FadeIn(note))
        self.L(2)
        self.L(3, FadeIn(x))
        self.L(4, [GrowArrow(a1), FadeIn(h)], [GrowArrow(a2), FadeIn(s)])
        self.L(5, GrowArrow(a3))
        self.L(6, Indicate(hooks[5][0], color=GREEN))
        self.L(7)
        self.L(8)
        self.L(9, up(o1))
        self.L(10)


def hbars(items, unit, wmax, y0=1.6, dy=1.2, x0=-2.6):
    """[(name, value, colour, text)] -> rows (label, bar, value), bars to one scale."""
    top, g = max(v for _, v, _, _ in items), VGroup()
    for k, (n, v, c, s) in enumerate(items):
        y = y0 - k * dy
        r = Rectangle(width=max(0.05, wmax * v / top), height=0.6, stroke_width=0).set_fill(c, 0.9)
        r.move_to([x0, y, 0], aligned_edge=LEFT)
        g.add(VGroup(T(n, 24, FG).next_to([x0, y, 0], LEFT, buff=0.3), r, T(f"{s} {unit}", 24, c).next_to(r, RIGHT, buff=0.25)))
    return g


class Small(Sec):
    SID = "small"

    def body(self):
        t = title("The stopwatch: 16 numbers", VPS)
        r = BENCH[0]
        g = hbars([("linear search", r[1], YELLOW, f"{r[1]:.0f}"), ("hash set", r[4], GREEN, f"{r[4]:.0f}"),
                   ("binary search", r[2], PURPLE, f"{r[2]:.0f}")], "ns", 6.5, y0=1.4, dy=1.1)
        hid = chip("few big steps, or many tiny ones?", BLUE, 26).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(x[0]) for x in g], lag_ratio=0.3, run_time=1.5))
        self.L(2, GrowFromEdge(g[0][1], LEFT, run_time=0.8), FadeIn(g[0][2], run_time=0.5))
        self.L(3)
        self.L(4, Indicate(g[0][0], color=YELLOW))
        self.L(5, [GrowFromEdge(g[1][1], LEFT), FadeIn(g[1][2])], [GrowFromEdge(g[2][1], LEFT), FadeIn(g[2][2])])
        self.L(6)
        self.L(7)
        self.L(8, up(hid))
        self.L(9)


class Chart(Sec):
    SID = "chart"

    def body(self):
        t = title("All the way to a million", VPS)
        W, H, ox, oy, lo, hi = 9.0, 3.9, -4.6, -2.1, 1.0, 7.0      # 10 ns .. 10 ms

        def pt(i, ns):
            return [ox + W * i / (len(BENCH) - 1), oy + H * (math.log10(ns) - lo) / (hi - lo), 0]
        axes = VGroup(Line([ox, oy, 0], [ox + W, oy, 0], color=DIM), Line([ox, oy, 0], [ox, oy + H, 0], color=DIM))
        for i, s in ((0, "16"), (2, "256"), (4, "4K"), (6, "64K"), (8, "1M")):
            axes.add(T(s, 18, DIM).move_to([pt(i, 10)[0], oy - 0.23, 0]))
        for e, s in ((2, "100 ns"), (4, "10 us"), (6, "1 ms")):
            p = pt(0, 10 ** e)
            axes.add(T(s, 18, DIM).next_to(p, LEFT, buff=0.12), Line(p, [ox + W, p[1], 0], color=DIM, stroke_width=1, stroke_opacity=0.3))
        ser = []
        for c, n, col in ((1, "linear", RED), (2, "binary", PURPLE), (4, "hash set", GREEN)):
            pts = [pt(i, r[c]) for i, r in enumerate(BENCH)]
            ser.append((VMobject(color=col, stroke_width=6).set_points_as_corners(pts), T(n, 22, col).next_to(pts[-1], RIGHT, buff=0.15)))
        ser[1][1].shift(UP * 0.08)
        ser[2][1].shift(DOWN * 0.08)
        ms = T("3 ms", 24, RED, weight="BOLD").next_to(ser[0][1], DOWN, buff=0.1)
        ns = T("87 ns", 24, GREEN, weight="BOLD").next_to(ser[2][1], DOWN, buff=0.1)
        fac = chip("36,000 times", YELLOW, 24).move_to([1.7, 1.2, 0])
        corner = Circle(0.45, color=YELLOW, stroke_width=4).move_to(pt(0, BENCH[0][2]))
        self.add(t)
        self.L(0, FadeIn(axes))
        self.L(1)
        self.L(2, Create(ser[0][0], run_time=2.4), FadeIn(ser[0][1]))
        self.L(3, Create(ser[1][0], run_time=2.2), FadeIn(ser[1][1]))
        self.L(4)
        self.L(5, Create(ser[2][0], run_time=1.2), FadeIn(ser[2][1], run_time=0.5))
        self.L(6, up(ms))
        self.L(7, up(ns))
        self.L(8, up(fac))
        self.L(9, 1.0, Create(corner))
        self.L(10)


class Build(Sec):
    SID = "build"

    def body(self):
        t = title("Getting ready costs time too", "a million numbers  ·  " + VPS)
        g = hbars([("sort the list", 68.5, PURPLE, "69"), ("fill a hash set", 174.4, GREEN, "174"),
                   ("just walk, once", BENCH[-1][1] / 1e6, YELLOW, "3")], "ms", 6.5, y0=1.4, dy=1.1)
        rule = chip("ask once: just look   ·   ask often: prepare", BLUE, 26).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g[0][0]))
        self.L(2, GrowFromEdge(g[0][1], LEFT), FadeIn(g[0][2]))
        self.L(3, FadeIn(g[1][0], run_time=0.5), GrowFromEdge(g[1][1], LEFT), FadeIn(g[1][2]))
        self.L(4, FadeIn(g[2][0]))
        self.L(5, GrowFromEdge(g[2][1], LEFT), FadeIn(g[2][2]))
        self.L(6)
        self.L(7, up(rule))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = VGroup(chip("count the steps: how does the count grow?", BLUE, 26),
                       chip("look at everything: grows.  halve it: barely grows", PURPLE, 26),
                       chip("Big O names the shape, not the seconds", YELLOW, 26),
                       chip("small lists: simple is often fast, so measure", GREEN, 26)).arrange(DOWN, buff=0.35)
        nxt = T("Next: dsa02, a list that grows by itself", 24, DIM)
        fit(stack(items, nxt, buff=0.55))
        self.L(0, FadeIn(t))
        self.L(1, up(items[0]))
        self.L(2)
        self.L(3, up(items[1]))
        self.L(4, up(items[2]))
        self.L(5, up(items[3]))
        self.L(6)
        self.L(7, FadeIn(nxt))
