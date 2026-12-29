"""dsa08 scenes. The heap animations replay the traces printed by demo/heap.rs (demo/out/push.txt, pop.txt,
heapify.txt, topk.txt); the numbers come from demo/out/{count,time}.txt. Everything was run on a small VPS
(Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart, Line,
    ManimColor, Rectangle, Transform, VGroup, Write, interpolate_color,
)

from algo import Array, load_trace
from kit import BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, box, cells, chip, code, hl, title

VPS = "small VPS, rustc 1.75"
TOP, BOT = 2.5, -2.5
EX = [5, 2, 9, 1, 7, 3, 8, 6]
STREAM = [42, 7, 93, 18, 64, 3, 77, 51, 29, 88, 12, 70]
FOUR = [7, 18, 93, 42]               # the first 4 stream values as a min-heap (demo/out/topk.txt)


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred there (never an Array)."""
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


def foot(s, color=GREEN):
    return chip(s, color, 26).move_to([0, -2.0, 0])


def apply(values, ops):
    v = list(values)
    for o in ops:
        if o["op"] == "swap":
            v[o["i"]], v[o["j"]] = v[o["j"]], v[o["i"]]
        elif o["op"] == "set":
            v[o["i"]] = o["v"]
    return v


def by_note(ops):
    """One list of ops per 'note' (the notes themselves are left out)."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append([])
        else:
            segs[-1].append(o)
    return segs


def flat(segs):
    return [o for s in segs for o in s]


def paint(arr, k, color):
    """Colour slot k at once (state carried over from an earlier scene)."""
    fill = interpolate_color(ManimColor(PANEL), ManimColor(color), 0.35)
    for s in [arr.item_at(k)[0]] + ([arr.node_at(k)[0]] if arr.tree else []):
        s.set_stroke(color)
        s.set_fill(fill, 1)


PUSH = by_note(load_trace("demo/out/push.txt"))          # 8 pushes
HEAPIFY = by_note(load_trace("demo/out/heapify.txt"))    # slots 3, 2, 1, 0
POP = [[dict(o, tag="dim") if o["op"] == "mark" else o for o in s]     # what left the heap turns grey
       for s in by_note(load_trace("demo/out/pop.txt"))]
TOPK = by_note(load_trace("demo/out/topk.txt"))          # 64 3 77 51 29 88 12 70
HEAP = apply(EX, flat(PUSH))
assert HEAP == apply(EX, flat(HEAPIFY)) == [9, 7, 8, 6, 2, 3, 5, 1]


class Replay(Sec):
    def play_ops(self, arr, k, ops, *more):
        """Sentence k with trace ops, using its audio and most of the pause after it."""
        self.L(k, [arr.replay(ops, self._sents[k]["dur"] + 0.45), *more])

    def look(self, arr, k, slot, color=GREEN):
        self.L(k, Indicate(arr.node_at(slot), color=color, scale_factor=1.4))


def heap_view(values):
    arr = Array(values, style="cells", width=8.8, tree=True, tree_height=2.3)
    return arr.shift(UP * (2.5 - arr.get_top()[1]))


def person(v, color=BLUE, r=0.42):
    c = Circle(radius=r).set_stroke(color, 3).set_fill(PANEL, 1)
    return VGroup(c, T(str(v), 26).move_to(c))


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  08", 20, BLUE, weight="BOLD")
        big = T("Who's next?", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        fit(stack(kick, big, bar), top=3.3, bottom=1.0)
        ps = {v: person(v).move_to([-5.2 + 1.2 * k, -0.5, 0]) for k, v in enumerate((5, 2, 9, 1, 7))}
        late = {v: person(v).move_to([0.8 + 1.2 * k, -0.5, 0]) for k, v in enumerate((3, 8))}
        doc = box("doctor", 2.4, 1.3, GREEN, 26).move_to([5.0, -0.5, 0])
        cap = T("a bigger number is more urgent", 22, DIM).move_to([-2.8, -1.45, 0])
        ans = chip("a heap", YELLOW, 30).move_to([0, -2.15, 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, LaggedStart(*[FadeIn(p, shift=RIGHT * 0.3) for p in ps.values()], lag_ratio=0.4, run_time=2.2))
        self.L(2, FadeIn(doc))
        self.L(3, FadeIn(cap, run_time=0.6), ps[9].animate(run_time=1.4, path_arc=-0.8).move_to([5.0, 0.7, 0]))
        self.L(4, LaggedStart(*[FadeIn(p, shift=RIGHT * 0.3) for p in late.values()], lag_ratio=0.6, run_time=1.6))
        self.L(5)
        self.L(6, LaggedStart(*[Indicate(p, color=YELLOW) for p in (ps[5], ps[2], ps[1], ps[7], late[3], late[8])], lag_ratio=0.25, run_time=2.0))
        self.L(7)
        self.L(8, GrowFromEdge(bar, LEFT))
        self.L(9, up(ans))
        self.L(10)
        self.L(11)


class TwoWays(Sec):
    SID = "two_ways"

    def body(self):
        t = title("Two obvious ideas")
        dy = (0.1, -0.15, 0.2, -0.1, 0.15, -0.2, 0.05, -0.1)
        a = VGroup(*[person(v).move_to([-4.9 + 1.4 * k, 1.15 + d, 0]) for k, (v, d) in enumerate(zip(EX, dy))])
        la = T("sit anywhere", 24, BLUE).move_to([0, 2.15, 0])
        srt = {v: person(v).move_to([-4.9 + 1.4 * k, -0.95, 0]) for k, v in enumerate((1, 2, 3, 5, 7, 8, 9))}
        lb = T("one perfect line", 24, BLUE).move_to([0, -0.05, 0])
        new = person(6, YELLOW).move_to([-4.9 + 1.4 * 4, -2.05, 0])
        mid = foot("a heap: tidy enough")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(la), LaggedStart(*[FadeIn(p) for p in a[:7]], lag_ratio=0.2, run_time=1.6))
        self.L(2, FadeIn(a[7], shift=LEFT * 0.4))
        self.L(3)
        self.L(4, LaggedStart(*[Indicate(p, color=YELLOW) for p in a], lag_ratio=0.35, run_time=3.0))
        self.L(5, FadeIn(lb), LaggedStart(*[FadeIn(p) for p in srt.values()], lag_ratio=0.2, run_time=1.6))
        self.L(6, Indicate(srt[9], color=GREEN))
        self.L(7)
        self.L(8, FadeIn(new), LaggedStart(*[srt[v].animate.shift(RIGHT * 1.4) for v in (9, 8, 7)], lag_ratio=0.5, run_time=2.0),
               new.animate(run_time=0.8).set_y(-0.95))
        self.L(9)
        self.L(10, up(mid))


class Shape(Sec):
    SID = "shape"

    def body(self):
        t = title("The biggest one on top")
        arr = heap_view(HEAP)
        rule = foot("every parent is at least as big as its children")
        self.add(t)
        self.L(0, FadeIn(arr.tree))
        self.L(1)
        self.L(2)
        self.L(3, up(rule))
        self.L(4, Indicate(arr.node_at(0), color=GREEN, scale_factor=1.4))
        self.L(5, [Indicate(arr.node_at(1), color=YELLOW, scale_factor=1.3), Indicate(arr.node_at(2), color=YELLOW, scale_factor=1.3)])
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, [FadeIn(arr.items), FadeIn(arr.idx)])
        self.L(10, LaggedStart(*[Indicate(VGroup(arr.node_at(k), arr.item_at(k)), color=YELLOW) for k in range(8)], lag_ratio=0.25, run_time=2.2))


class PushA(Replay):
    SID = "push_a"

    def body(self):
        t = title("Filling a heap", "replayed from demo/out/push.txt")
        arr = heap_view(EX)
        for k in range(8):
            paint(arr, k, DIM)
        g = foot("grey = not in the heap yet", DIM)
        self.add(t[0])
        self.L(0, FadeIn(arr))
        self.L(1, up(g))
        self.play_ops(arr, 2, PUSH[0])
        self.L(3)
        self.play_ops(arr, 4, PUSH[1])
        self.L(5)
        self.play_ops(arr, 6, PUSH[2])
        self.look(arr, 7, 0)
        self.play_ops(arr, 8, PUSH[3])
        self.L(9)
        self.play_ops(arr, 10, PUSH[4][:3])
        self.play_ops(arr, 11, PUSH[4][3:])
        self.L(12)


class PushB(Replay):
    SID = "push_b"

    def body(self):
        t = title("Filling a heap")
        arr = heap_view(apply(EX, flat(PUSH[:5])))
        for k in (5, 6, 7):
            paint(arr, k, DIM)
        g = foot("grey = not in the heap yet", DIM)
        self.add(t, arr, g)
        self.L(0)
        self.play_ops(arr, 1, PUSH[5])
        self.play_ops(arr, 2, PUSH[6][:3])
        self.play_ops(arr, 3, PUSH[6][3:])
        self.play_ops(arr, 4, PUSH[7])
        self.L(5, FadeOut(g))
        self.look(arr, 6, 0)
        self.L(7, up(foot("10 comparisons, 4 swaps", YELLOW)))
        self.L(8)
        self.L(9)
        self.L(10, LaggedStart(*[Indicate(arr.node_at(k), color=YELLOW) for k in (7, 3, 1, 0)], lag_ratio=0.6, run_time=2.4))


class PushCode(Sec):
    SID = "push_code"

    def body(self):
        t = title("The climb, in Rust")
        c = code(["while i > 0 {",
                  "    let p = (i - 1) / 2;",
                  "    if !less(&a[p], &a[i]) {",
                  "        break;",
                  "    }",
                  "    a.swap(i, p);",
                  "    i = p;",
                  "}"], 30, head="demo/heap.rs, sift_up  (shortened)", language="rust")
        fit(c)
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(VGroup(*L[0:2]), BLUE)))
        self.L(2, Transform(b, hl(L[1], BLUE)))
        self.L(3, Transform(b, hl(VGroup(*L[2:4]), GREEN)))
        self.L(4, Transform(b, hl(VGroup(*L[5:7]), RED)))
        self.L(5, FadeOut(b))
        self.L(6)


class PopA(Replay):
    SID = "pop_a"

    def body(self):
        t = title("Calling the next one", "replayed from demo/out/pop.txt")
        arr = heap_view(HEAP)
        p = POP[0]
        self.add(t[0], arr)
        self.L(0)
        self.L(1)
        self.look(arr, 2, 0)
        self.L(3, arr.node_at(0).animate.set_opacity(0.15))
        self.L(4, arr.node_at(0).animate.set_opacity(1))
        self.play_ops(arr, 5, p[:2])
        self.L(6)
        self.look(arr, 7, 0, YELLOW)
        self.play_ops(arr, 8, p[2:4])
        self.play_ops(arr, 9, p[4:5])
        self.play_ops(arr, 10, p[5:])
        self.look(arr, 11, 0)


class PopB(Replay):
    SID = "pop_b"

    def body(self):
        t = title("Calling the next one")
        arr = heap_view(apply(HEAP, POP[0]))
        paint(arr, 7, DIM)
        out = row(T("came out:", 26, DIM), *[person(v, GREEN) for v in (9, 8, 7)], buff=0.4).move_to([0, -2.0, 0])
        self.add(t, arr)
        self.look(arr, 0, 0)
        self.play_ops(arr, 1, POP[1][:2])
        self.play_ops(arr, 2, POP[1][2:5])
        self.play_ops(arr, 3, POP[1][5:])
        self.L(4)
        self.L(5)
        self.play_ops(arr, 6, POP[2][:2])
        self.play_ops(arr, 7, POP[2][2:])
        self.L(8, FadeIn(out[0], run_time=0.5), LaggedStart(*[up(x) for x in out[1:]], lag_ratio=0.7, run_time=2.0))
        self.L(9)
        self.L(10)


class Path(Sec):
    SID = "path"

    def body(self):
        t = title("Why it's fast")
        rows, edges = VGroup(), VGroup()             # circles are drawn above the lines (z_index)
        for lv in range(4):
            n = 2 ** lv
            rows.add(VGroup(*[Circle(radius=0.22).set_stroke(BLUE, 3).set_fill(PANEL, 1).move_to([-2.2 + 8.0 * ((k + 0.5) / n - 0.5), 2.1 - 0.95 * lv, 0])
                              for k in range(n)]))
        for lv in range(1, 4):
            edges.add(VGroup(*[Line(rows[lv - 1][k // 2].get_center(), rows[lv][k].get_center(), color=DIM, stroke_width=3) for k in range(2 ** lv)]))
        rows.set_z_index(1)
        nums = VGroup(*[T(str(2 ** lv), 26, DIM).move_to([2.6, rows[lv].get_y(), 0]) for lv in range(4)])
        big = stack(T("1,000,000", 34, FG, weight="BOLD"), T("numbers", 22, DIM), T("about 20", 34, GREEN, weight="BOLD"), T("levels", 22, DIM), buff=0.2)
        big.move_to([5.0, 0.7, 0])
        way = [rows[3][5], rows[2][2], rows[1][1], rows[0][0]]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(rows[0]))
        self.L(2, *[[FadeIn(edges[lv - 1], run_time=0.6), FadeIn(rows[lv], run_time=0.6)] for lv in range(1, 4)])
        self.L(3, FadeIn(nums))
        self.L(4, FadeIn(big[:2]))
        self.L(5, up(big[2:]))
        self.L(6, LaggedStart(*[w.animate.set_stroke(YELLOW, 6) for w in way], lag_ratio=0.8, run_time=3.0))
        self.L(7)
        self.L(8, Indicate(big[2], color=GREEN))
        self.L(9)
        self.L(10, up(foot("push and pop:  O(log n)")))


class Build(Replay):
    SID = "build"

    def body(self):
        t = title("Everybody at once", "replayed from demo/out/heapify.txt")
        arr = heap_view(EX)
        self.add(t[0])
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(arr))
        self.L(4, up(g := foot("repair from the bottom up", YELLOW)))
        self.play_ops(arr, 5, HEAPIFY[0])
        self.play_ops(arr, 6, HEAPIFY[1])
        self.play_ops(arr, 7, HEAPIFY[2])
        self.play_ops(arr, 8, HEAPIFY[3][:3])
        self.play_ops(arr, 9, HEAPIFY[3][3:])
        self.look(arr, 10, 0)
        self.L(11, FadeOut(g))


def hbars(items, wmax, y0, dy, x0=-3.0):
    """[(name, value, colour, text)] -> rows (label, bar, value), bars to one scale."""
    top, g = max(v for _, v, _, _ in items), VGroup()
    for k, (n, v, c, s) in enumerate(items):
        y = y0 - k * dy
        r = Rectangle(width=max(0.04, wmax * v / top), height=0.7, stroke_width=0).set_fill(c, 0.9)
        r.move_to([x0, y, 0], aligned_edge=LEFT)
        g.add(VGroup(T(n, 24, FG).next_to([x0, y, 0], LEFT, buff=0.3), r, T(s, 24, c).next_to(r, RIGHT, buff=0.25)))
    return g


def grow(r, t=1.0):
    return [GrowFromEdge(r[1], LEFT, run_time=t), FadeIn(r[2], run_time=t)]


class BuildCost(Sec):
    SID = "build_cost"

    def body(self):
        t = title("A million numbers, already sorted", "making a heap  ·  comparisons")
        g = hbars([("one at a time", 17951445, RED, "18 million"), ("all at once", 1999974, GREEN, "2 million")], 7.0, 1.0, 1.3)
        self.L(0)
        self.L(1, FadeIn(t[0]), FadeIn(t[1]))
        self.L(2)
        self.L(3, FadeIn(g[0][0], run_time=0.5), grow(g[0], 1.8))
        self.L(4)
        self.L(5, FadeIn(g[1][0]))
        self.L(6, grow(g[1]))
        self.L(7)
        self.L(8)
        self.L(9, up(foot("have everything already?  build it in one go")))


class Topk(Sec):
    SID = "topk"

    def body(self):
        t = title("The four biggest")
        st = cells(STREAM, w=0.85, h=0.65, size=22).move_to([-0.4, 1.95, 0])
        dots = T("...", 34, DIM).next_to(st, RIGHT, buff=0.25)
        spots = [[-3.0 + 2.0 * k, 0.2, 0] for k in range(4)]
        ch = VGroup(*[Rectangle(width=1.3, height=1.3, color=DIM, stroke_width=3).move_to(p) for p in spots])
        ps = {v: person(v, BLUE, 0.48).move_to(p) for v, p in zip((42, 7, 93, 18), spots)}
        VGroup(*ps.values()).set_z_index(1)
        new = person(64, YELLOW, 0.48).move_to([5.6, 0.2, 0])
        tree = {7: [0, 1.0, 0], 18: [-1.4, -0.1, 0], 93: [1.4, -0.1, 0], 42: [-2.3, -1.2, 0]}
        es = VGroup(*[Line(tree[a], tree[b], color=DIM, stroke_width=3) for a, b in ((7, 18), (7, 93), (18, 42))])
        beat = T("the one to beat", 24, YELLOW).move_to([2.2, 1.0, 0])
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(c, shift=LEFT * 0.2) for c in st], lag_ratio=0.3, run_time=2.4), FadeIn(dots, run_time=0.4))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(ch))
        self.L(5, LaggedStart(*[FadeIn(p, shift=DOWN * 0.3) for p in ps.values()], lag_ratio=0.4, run_time=2.0))
        self.L(6, FadeIn(new, shift=LEFT * 0.4))
        self.L(7)
        self.L(8, Indicate(ps[7], color=RED, scale_factor=1.3))
        self.L(9, [FadeOut(ch), FadeOut(st), FadeOut(dots)], [ps[v].animate(run_time=1.6).move_to(tree[v]) for v in ps],
               FadeIn(es, run_time=0.5))
        self.L(10)
        self.L(11, [FadeIn(beat), ps[7][0].animate.set_stroke(YELLOW, 6)])


class Stream(Replay):
    """The stream under a min-heap of four; the frame marks the value we look at."""

    def setup_view(self, values, seen):
        self.arr = Array(values, style="cells", width=5.0, tree=True, tree_height=1.6)
        self.arr.shift(UP * (2.4 - self.arr.get_top()[1]))
        self.st = cells(STREAM, w=0.85, h=0.65, size=22).move_to([0, -1.75, 0])
        for k in range(4):
            self.st[k][0].set_stroke(DIM)
        for i in range(seen):
            self.st[4 + i][0].set_stroke(self.verdict(i))
        self.order(3 + seen)
        self.cur = hl(self.st[3 + seen], YELLOW, buff=0.05)
        self.beat = T("the one to beat", 22, YELLOW).move_to([self.arr.node_at(0).get_right()[0] + 1.3, self.arr.node_at(0).get_y(), 0])

    @staticmethod
    def verdict(i):
        return GREEN if len(TOPK[i]) > 1 else RED

    def order(self, k):
        """The highlighted cell is drawn last, so its outline is not hidden by its neighbours."""
        for c in self.st:
            c.set_z_index(1 if c is self.st[k] else 0)

    def take(self, k, i, ops):
        """Sentence k: move to stream value i (after the first four) and replay these ops."""
        new = hl(self.st[4 + i], YELLOW, buff=0.05)
        c = self.st[4 + i][0]
        self.st[4 + i].set_z_index(1)
        self.play_ops(self.arr, k, ops, Transform(self.cur, new, run_time=0.5),
                      c.animate(run_time=0.8).set_stroke(self.verdict(i)))


class TopkA(Stream):
    SID = "topk_a"

    def body(self):
        t = title("Four chairs", "replayed from demo/out/topk.txt")
        self.setup_view(FOUR, 0)
        self.cur.set_z_index(2)
        a = self.arr
        self.add(t[0])
        self.L(0, FadeIn(self.st), FadeIn(a))
        self.L(1, FadeIn(self.beat), Indicate(a.node_at(0), color=YELLOW, scale_factor=1.3))
        self.add(self.cur.set_stroke(opacity=0))
        self.take(2, 0, TOPK[0][:2])
        self.play_ops(a, 3, TOPK[0][2:])
        self.L(4, Transform(self.cur, hl(self.st[5], YELLOW, buff=0.05), run_time=0.5))
        self.take(5, 1, TOPK[1])
        self.L(6)
        self.take(7, 2, TOPK[2][:2])
        self.play_ops(a, 8, TOPK[2][2:])
        self.look(a, 9, 0, YELLOW)
        self.L(10)
        self.L(11)


class TopkB(Stream):
    SID = "topk_b"

    def body(self):
        t = title("Four chairs")
        self.setup_view(apply(FOUR, flat(TOPK[:3])), 3)
        self.cur.set_z_index(2)
        a = self.arr
        self.add(t, a, self.st, self.cur, self.beat)
        self.take(0, 3, TOPK[3])
        self.take(1, 4, TOPK[4])
        self.take(2, 5, TOPK[5][:2])
        self.play_ops(a, 3, TOPK[5][2:])
        self.take(4, 6, TOPK[6])
        self.take(5, 7, TOPK[7])
        self.L(6, [FadeOut(self.cur), FadeOut(self.beat)])
        self.L(7)
        self.L(8, LaggedStart(*[a.node_at(k)[0].animate.set_stroke(GREEN, 5) for k in (0, 1, 3, 2)], lag_ratio=0.8, run_time=3.0))
        self.L(9)


class Clock(Sec):
    SID = "clock"

    def body(self):
        t = title("The top ten of a million", VPS)
        g = hbars([("sort everything", 62.7, RED, "63 ms"), ("ten chairs", 4.2, GREEN, "4 ms")], 7.0, 1.0, 1.3)
        self.L(0)
        self.L(1, FadeIn(t))
        self.L(2, FadeIn(g[0][0]))
        self.L(3, grow(g[0], 1.8))
        self.L(4, FadeIn(g[1][0]))
        self.L(5, grow(g[1], 0.8))
        self.L(6, up(foot("about 15 times faster")))
        self.L(7)


class RustHeap(Sec):
    SID = "rust"

    def body(self):
        t = title("Rust's BinaryHeap")
        c = code(["let mut heap = BinaryHeap::new();",
                  "heap.push(5);",
                  "heap.push(9);",
                  "heap.pop();                 // the 9",
                  "",
                  "other.push(Reverse(5));     // smallest first"], 26, language="rust", head="example (hand-written)")
        fit(c)
        a = row(T("just looping:", 26, DIM), cells(HEAP, w=0.8, h=0.7, size=24, color=YELLOW), buff=0.4)
        b = row(T("popping:", 26, DIM), cells(sorted(HEAP, reverse=True), w=0.8, h=0.7, size=24, color=GREEN), buff=0.4)
        a.move_to([0, 1.7, 0])
        b.move_to([0, 0.6, 0])
        b[1].align_to(a[1], LEFT)
        b[0].next_to(b[1], LEFT, buff=0.4)
        two = row(box("urgency 3", 3.6, 1.2, BLUE, 26, sub="ticket 1", subsize=22), box("urgency 3", 3.6, 1.2, BLUE, 26, sub="ticket 2", subsize=22), buff=1.0)
        two.move_to([0, -1.4, 0])
        tick = [x[1][1] for x in two]
        for x in two:
            x[1].remove(x[1][1])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0], BLUE)))
        self.L(2, Transform(h, hl(c.lines[3], GREEN)), 1.6, Transform(h, hl(c.lines[5], PURPLE)))
        self.L(3)
        self.L(4, [FadeOut(c), FadeOut(h)])
        self.L(5, up(a))
        self.L(6, up(b))
        self.L(7)
        self.L(8, FadeIn(two))
        self.L(9, 0.8, [up(x.set_color(YELLOW)) for x in tick])


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("one promise: the biggest one is on top", GREEN),
            ("push: climb up", BLUE),
            ("pop: the last one moves to the top, and sinks", RED),
            ("top few of very many: a small heap, weakest on top", YELLOW))], buff=0.25)
        n = T("Next: dsa 09, binary search trees", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(g[0]))
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5)
        self.L(6, up(g[3]))
        self.L(7)
        self.L(8, up(n))
