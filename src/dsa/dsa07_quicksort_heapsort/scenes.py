"""dsa07 scenes. The array animations replay the traces printed by demo/sort2.rs (demo/out/quick.txt,
quick_sorted.txt, heap.txt); the numbers come from demo/out/{count,time}.txt. Everything was run on a
small VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart, Line,
    ManimColor, Rectangle, VGroup, Write, interpolate_color,
)

from algo import Array, load_trace
from kit import BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, title

VPS = "small VPS, rustc 1.75"
TOP, BOT = 2.5, -2.5
EX = [5, 2, 9, 1, 7, 3, 8, 6]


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


def paint(arr, k, color):
    """Colour slot k at once (state carried over from an earlier scene)."""
    fill = interpolate_color(ManimColor(PANEL), ManimColor(color), 0.35)
    for s in [arr.item_at(k)[0]] + ([arr.node_at(k)[0]] if arr.tree else []):
        s.set_stroke(color)
        s.set_fill(fill, 1)


QUICK = by_note(load_trace("demo/out/quick.txt"))            # 5 partitions
SORTED = by_note(load_trace("demo/out/quick_sorted.txt"))    # 7 partitions
BUILD, POP = by_note(load_trace("demo/out/heap.txt"))
HEAP = apply(EX, BUILD)


class Replay(Sec):
    def play_ops(self, arr, k, ops, **kw):
        """Sentence k with trace ops, using its audio and most of the pause after it."""
        self.L(k, arr.replay(ops, self._sents[k]["dur"] + 0.45, **kw))


def bars(values):
    return Array(values, style="bars", width=9.0, height=2.4).move_to([0, 0.4, 0])


def card(v, color=BLUE, h=0.85):
    return box(str(v), 0.85, h, color, 28)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  07", 20, BLUE, weight="BOLD")
        big = T("Sorting without a workbench", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        fit(stack(kick, big, bar), top=3.3, bottom=0.7)
        two = row(box("quicksort", 4.6, 1.3, YELLOW, 30, sub="fast, with a terrible day now and then", subsize=16),
                  box("heapsort", 4.6, 1.3, GREEN, 30, sub="a bit slower, but it never lets you down", subsize=16), buff=0.8)
        two.move_to([0, -0.7, 0])
        both = chip("together", PURPLE, 26).move_to([0, -2.1, 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2, GrowFromEdge(bar, LEFT))
        self.L(3)
        self.L(4, up(two[0]))
        self.L(5, up(two[1]))
        self.L(6)
        self.L(7, up(both))


class Idea(Sec):
    SID = "idea"

    def body(self):
        t = title("Line up by height")
        hs = {1: 0.8, 2: 1.0, 3: 1.2, 5: 1.6, 6: 1.8, 7: 2.0, 8: 2.2, 9: 2.4}
        kids = {}
        base, xs = -1.0, [-4.9 + 1.4 * k for k in range(8)]
        for x, v in zip(xs, EX):
            r = Rectangle(width=0.85, height=hs[v], color=BLUE, stroke_width=3).set_fill(PANEL, 1)
            kids[v] = VGroup(r, T(str(v), 26).move_to(r)).move_to([x, base, 0], aligned_edge=DOWN)
        allk = VGroup(*kids.values())
        order = (5, 2, 1, 3, 6, 9, 8, 7)
        piv = T("pivot", 26, PURPLE)
        gl = T("smaller", 24, YELLOW).move_to([(xs[0] + xs[3]) / 2, -1.45, 0])
        gr = T("the others", 24, BLUE).move_to([(xs[5] + xs[7]) / 2, -1.45, 0])
        self.add(t)
        self.L(0, FadeIn(allk))
        self.L(1, 0.8, kids[6][0].animate.set_stroke(PURPLE, 6))
        self.L(2, 0.5, [kids[v].animate(run_time=2.0).set_x(x) for v, x in zip(order, xs)], [FadeIn(gl, run_time=0.6), FadeIn(gr, run_time=0.6)])
        self.L(3)
        self.L(4, kids[6][0].animate.set_stroke(GREEN, 6))
        self.L(5, Indicate(VGroup(*[kids[v] for v in order[:4]]), color=YELLOW), Indicate(VGroup(*[kids[v] for v in order[5:]]), color=BLUE))
        self.L(6)
        self.L(7)
        self.L(8, up(piv.move_to([xs[4], -1.45, 0])))
        self.L(9)


class QuickA(Replay):
    SID = "quick_a"

    def body(self):
        t = title("Quicksort: the first round", "replayed from demo/out/quick.txt")
        arr = bars(EX)
        ops = QUICK[0]
        self.add(t)
        self.L(0, FadeIn(arr))
        self.play_ops(arr, 1, ops[:1])
        self.play_ops(arr, 2, ops[2:3])
        self.play_ops(arr, 3, ops[1:2])
        self.play_ops(arr, 4, ops[3:8])
        self.play_ops(arr, 5, ops[8:10])
        self.play_ops(arr, 6, ops[10:14])
        self.play_ops(arr, 7, ops[14:20])
        self.play_ops(arr, 8, ops[20:])
        self.L(9)
        self.L(10)


class QuickB(Replay):
    SID = "quick_b"

    def body(self):
        t = title("Quicksort: both sides", "replayed from demo/out/quick.txt")
        arr = bars(apply(EX, QUICK[0]))
        paint(arr, 4, GREEN)
        arr.pointer("j", 6)
        arr.pointer("i", 4)
        q = QUICK
        self.add(t, arr)
        self.L(0)
        self.L(1)
        self.play_ops(arr, 2, q[1][:4])
        self.play_ops(arr, 3, q[1][4:12])
        self.play_ops(arr, 4, q[1][12:])
        self.play_ops(arr, 5, q[2])
        self.play_ops(arr, 6, q[3])
        self.play_ops(arr, 7, q[4])
        self.L(8, [FadeOut(arr.ptrs["i"]), FadeOut(arr.ptrs["j"])])


class Code(Sec):
    SID = "code"

    def body(self):
        t = title("One round in Rust")
        c = code(["for j in lo..p {",
                  "    if less(&a[j], &a[p]) {",
                  "        a.swap(i, j);",
                  "        i += 1;",
                  "    }",
                  "}",
                  "a.swap(i, p);"], 30, head="demo/sort2.rs, partition  (shortened)", language="rust")
        d = code(["let m = partition(a, lo, hi, ...);",
                  "quicksort(a, lo, m, ...);",
                  "quicksort(a, m + 1, hi, ...);"], 30, head="demo/sort2.rs, quicksort  (shortened)", language="rust")
        fit(c)
        fit(d)
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[0], BLUE)))
        self.L(2, FadeOut(b, run_time=0.4), Create(b := hl(VGroup(*L[1:3])), run_time=0.8))
        self.L(3, FadeOut(b, run_time=0.4), Create(b := hl(L[3], PURPLE), run_time=0.8))
        self.L(4, FadeOut(b, run_time=0.4), Create(b := hl(L[6], GREEN), run_time=0.8))
        self.L(5, [FadeOut(c), FadeOut(b), FadeIn(d)])
        self.L(6, LaggedStart(*[Indicate(x, color=YELLOW) for x in d.lines[0:3]], lag_ratio=1.0, run_time=3.0))
        self.L(7)
        self.L(8)


class Halves(Sec):
    SID = "halves"

    def body(self):
        t = title("If the pivot lands near the middle")
        rows = VGroup()
        for k, n in enumerate((1, 2, 4, 8)):
            rows.add(row(*[Rectangle(width=10.4 / n - 0.15, height=0.55, color=BLUE, stroke_width=3).set_fill(PANEL, 1) for _ in range(n)], buff=0.15)
                     .move_to([0, 1.9 - 0.85 * k, 0]))
        f = chip("10,000 random numbers:  146 thousand comparisons", GREEN, 26).move_to([0, -1.9, 0])
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(rows[0]))
        self.L(2)
        self.L(3, FadeIn(rows[1], shift=DOWN * 0.2))
        self.L(4, FadeIn(rows[2], shift=DOWN * 0.2), 0.4, FadeIn(rows[3], shift=DOWN * 0.2))
        self.L(5)
        self.L(6, 0.5, up(f))
        self.L(7)
        self.L(8, Indicate(t, color=YELLOW, scale_factor=1.05))
        self.L(9)


class Bad(Replay):
    SID = "bad"

    def body(self):
        t = title("Already sorted", "replayed from demo/out/quick_sorted.txt  ·  the later rounds are shortened")
        arr = bars([1, 2, 3, 4, 5, 6, 7, 8])
        a = SORTED[0]
        scan = [o for o in SORTED[1][1:] if o["op"] != "ptr" or o["name"] == "j"]     # round 2 without i
        self.add(t, arr)
        self.L(0)
        self.L(1)
        self.play_ops(arr, 2, a[:1])
        self.play_ops(arr, 3, a[1:13])
        self.play_ops(arr, 4, a[13:])
        self.play_ops(arr, 5, SORTED[1][:1] + scan)
        self.L(6, [FadeOut(arr.ptrs["i"]), FadeOut(arr.ptrs["j"]),
                   arr.replay([o for s in SORTED[2:] for o in s if o["op"] == "mark"], self._sents[6]["dur"] + 0.45)])
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


def hbars(items, wmax, y0, dy, x0=-3.0):
    """[(name, value, colour, text)] -> rows (label, bar, value), bars to one scale."""
    top, g = max(v for _, v, _, _ in items), VGroup()
    for k, (n, v, c, s) in enumerate(items):
        y = y0 - k * dy
        r = Rectangle(width=max(0.04, wmax * v / top), height=0.65, stroke_width=0).set_fill(c, 0.9)
        r.move_to([x0, y, 0], aligned_edge=LEFT)
        g.add(VGroup(T(n, 24, FG).next_to([x0, y, 0], LEFT, buff=0.3), r, T(s, 24, c).next_to(r, RIGHT, buff=0.25)))
    return g


def grow(r, t=1.0):
    return [GrowFromEdge(r[1], LEFT, run_time=t), FadeIn(r[2], run_time=t)]


class BadCost(Sec):
    SID = "bad_cost"

    def body(self):
        t = title("Ten thousand numbers", "quicksort, pivot = the last one  ·  comparisons")
        g = hbars([("random order", 145792, GREEN, "146 thousand"), ("already sorted", 49722449, RED, "50 million")], 6.6, 1.5, 1.1)
        pile = VGroup(*[box("quicksort(...)", 3.6, 0.42, RED, 18) for _ in range(4)]).arrange(UP, buff=0.08).move_to([-1.6, -1.35, 0])
        lab = T("9941 calls deep", 26, RED).next_to(pile, RIGHT, buff=0.6)
        self.L(0)
        self.L(1, FadeIn(t))
        self.L(2, FadeIn(g[0][0]), grow(g[0]))
        self.L(3, FadeIn(g[1][0], run_time=0.6), grow(g[1], 2.0))
        self.L(4)
        self.L(5, LaggedStart(*[FadeIn(p, shift=DOWN * 0.15) for p in pile], lag_ratio=0.5, run_time=2.4))
        self.L(6, up(lab))
        self.L(7)
        self.L(8)
        self.L(9)


class Better(Sec):
    SID = "better"

    def body(self):
        t = title("A more careful pivot")
        cs = row(*[card(v) for v in (1, 2, 3, 4, 5, 6, 7, 8)], buff=0.2).move_to([0, 1.7, 0])
        same = row(*[card(7) for _ in range(8)], buff=0.2).move_to(cs)
        bs = VGroup(*[hl(cs[k]) for k in (0, 4, 7)])
        g = hbars([("last one, sorted", 49722449, RED, "50 million"), ("best of three, sorted", 125917, GREEN, "126 thousand"),
                   ("best of three, all equal", 50024994, RED, "50 million")], 6.0, 0.3, 0.9, x0=-2.6)
        self.add(t)
        self.L(0, FadeIn(cs))
        self.L(1, LaggedStart(*[Create(b) for b in bs], lag_ratio=0.7, run_time=2.4))
        self.L(2, [cs[4][0].animate.set_stroke(PURPLE, 6), FadeOut(bs)])
        self.L(3, [VGroup(*cs[:4]).animate.shift(LEFT * 0.35), VGroup(*cs[5:]).animate.shift(RIGHT * 0.35)])
        self.L(4, [FadeIn(g[0][0]), *grow(g[0])], 0.4, [FadeIn(g[1][0]), *grow(g[1])])
        self.L(5, [FadeOut(cs), FadeIn(same)])
        self.L(6, 2.0, [FadeIn(g[2][0]), *grow(g[2])])
        self.L(7)
        self.L(8)


def heap_view(values):
    arr = Array(values, style="cells", width=8.8, tree=True, tree_height=2.3)
    return arr.shift(UP * (2.5 - arr.get_top()[1]))


class Heap(Sec):
    SID = "heap"

    def body(self):
        t = title("The biggest one on top")
        arr = heap_view(HEAP)
        rule = foot("every parent is at least as big as its children")
        self.add(t)
        self.L(0, FadeIn(arr.tree))
        self.L(1, up(rule))
        self.L(2)
        self.L(3)
        self.L(4, Indicate(arr.node_at(0), color=GREEN, scale_factor=1.4))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(arr.items, run_time=0.8), FadeIn(arr.idx, run_time=0.4),
               LaggedStart(*[Indicate(arr.node_at(k), color=YELLOW) for k in range(8)], lag_ratio=0.3, run_time=2.4))
        self.L(9)


class Build(Replay):
    SID = "build"

    def body(self):
        t = title("Making a heap", "replayed from demo/out/heap.txt")
        arr = heap_view(EX)
        self.add(t[0])
        self.L(0, FadeIn(arr))
        self.play_ops(arr, 1, BUILD[:2])
        self.play_ops(arr, 2, BUILD[2:4])
        self.play_ops(arr, 3, BUILD[4:7])
        self.play_ops(arr, 4, BUILD[7:10])
        self.play_ops(arr, 5, BUILD[10:])
        self.L(6, up(foot("too small?  sink below the bigger child", YELLOW)))
        self.L(7, Indicate(arr.node_at(0), color=GREEN, scale_factor=1.4))
        self.L(8)


class PopA(Replay):
    SID = "pop_a"

    def body(self):
        t = title("Take the biggest, again and again")
        arr = heap_view(HEAP)
        self.add(t, arr)
        self.L(0, Indicate(arr.node_at(0), color=GREEN, scale_factor=1.4))
        self.play_ops(arr, 1, POP[:2])
        self.L(2, Indicate(arr.node_at(0), color=YELLOW, scale_factor=1.4))
        self.play_ops(arr, 3, POP[2:8])
        self.L(4)
        self.play_ops(arr, 5, POP[8:16])
        self.play_ops(arr, 6, POP[16:23])
        self.L(7, Create(hl(VGroup(*[arr.item_at(k) for k in (5, 6, 7)]), GREEN)))
        self.L(8)
        self.L(9)


class PopB(Replay):
    SID = "pop_b"

    def body(self):
        t = title("Take the biggest, again and again")
        arr = heap_view(apply(HEAP, POP[:23]))
        for k in (5, 6, 7):
            paint(arr, k, GREEN)
        self.add(t, arr)
        self.play_ops(arr, 0, POP[23:28])
        self.play_ops(arr, 1, POP[28:33])
        self.play_ops(arr, 2, POP[33:])
        self.L(3)
        self.L(4, up(f := foot("26 comparisons, quicksort: 14", YELLOW)))
        self.L(5)
        self.L(6, [FadeOut(f), FadeIn(foot("no bad days:  always O(n log n)"))])
        self.L(7)


class Clock(Sec):
    SID = "clock"

    def body(self):
        t = title("A million random numbers", VPS)
        g = hbars([("quicksort", 214.7, YELLOW, "215 ms"), ("heapsort", 301.5, GREEN, "302 ms")], 6.6, 1.5, 0.95)
        W = 0.62

        def mem(y):
            return row(*[Rectangle(width=W, height=0.45, color=DIM, stroke_width=2).set_fill(PANEL, 1) for _ in range(15)], buff=0.04).move_to([1.0, y, 0])
        m1, m2 = mem(-0.75), mem(-2.0)
        l1, l2 = T("quicksort", 22, YELLOW).next_to(m1, LEFT, buff=0.35), T("heapsort", 22, GREEN).next_to(m2, LEFT, buff=0.35)
        walk = arrow(m1[0], m1[14], how="right", color=YELLOW)
        walk.put_start_and_end_on(m1[0].get_top() + UP * 0.2, m1[14].get_top() + UP * 0.2)
        hops = VGroup(*[Line(m2[a].get_top() + UP * 0.05, m2[b].get_top() + UP * 0.05, path_arc=-0.9, color=GREEN, stroke_width=4).add_tip(tip_length=0.16)
                        for a, b in ((0, 2), (2, 5), (5, 12))])
        self.L(0)
        self.L(1, FadeIn(t))
        self.L(2, FadeIn(g[0][0]), grow(g[0]))
        self.L(3, FadeIn(g[1][0], run_time=0.5), grow(g[1]))
        self.L(4)
        self.L(5, [FadeIn(m1), FadeIn(l1)], GrowArrow(walk, run_time=2))
        self.L(6, [FadeIn(m2), FadeIn(l2)], LaggedStart(*[Create(h) for h in hops], lag_ratio=0.8, run_time=2.4))
        self.L(7)
        self.L(8)
        self.L(9)


class Net(Sec):
    SID = "net"

    def body(self):
        t = title("Quicksort with a safety net")
        q = box("quicksort", 4.0, 1.2, YELLOW, 30, sub="count how deep it goes", subsize=18)
        h = box("heapsort", 4.0, 1.2, GREEN, 30, sub="the net", subsize=18)
        row(q, h, buff=3.0).move_to([0, 1.5, 0])
        a = arrow(q, h, how="right", color=RED)
        al = T("too deep?", 24, RED).next_to(a, UP, buff=0.12)
        g = hbars([("without the net", 49722449, RED, "50 million"), ("with the net", 533293, GREEN, "about 533 thousand")], 6.0, -0.35, 0.95, x0=-2.6)
        lab = T("comparisons, 10,000 sorted numbers, bad pivot on purpose", 20, DIM).move_to([0, -2.15, 0])
        self.L(0, FadeIn(t))
        self.L(1)
        self.L(2, FadeIn(q))
        self.L(3)
        self.L(4, [GrowArrow(a), FadeIn(al)])
        self.L(5, 1.0, FadeIn(h))
        self.L(6, FadeIn(lab), [FadeIn(g[0][0]), FadeIn(g[1][0])])
        self.L(7, grow(g[0]), 0.4, grow(g[1]))
        self.L(8)
        self.L(9)


class Rust(Sec):
    SID = "rust"

    def body(self):
        t = title("sort_unstable", "one million numbers  ·  " + VPS)
        g = hbars([("ours, random", 207.7, YELLOW, "208 ms"), ("Rust's, random", 62.7, BLUE, "63 ms"), ("Rust's, already sorted", 3.9, GREEN, "4 ms")],
                  6.4, 1.35, 0.95, x0=-2.6)
        f = row(chip("sort:  equal things keep their order", GREEN, 24), chip("sort_unstable:  quicker", BLUE, 24), buff=0.5).move_to([0, -1.9, 0])
        self.L(0, FadeIn(t[0]))
        for k in (1, 2):
            self.L(k)
        self.L(3, [FadeIn(t[1]), FadeIn(g[0][0])], grow(g[0]))
        self.L(4, FadeIn(g[1][0], run_time=0.5), grow(g[1]))
        self.L(5, FadeIn(g[2][0], run_time=0.5), grow(g[2], 0.8))
        self.L(6)
        self.L(7, up(f[0]), 1.0, up(f[1]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = VGroup(chip("quicksort: one number in place, then both sides", YELLOW, 26),
                       chip("a bad pivot makes it terribly slow", RED, 26),
                       chip("heapsort: the biggest is always on top", GREEN, 26),
                       chip("slower, but never a bad day", GREEN, 26),
                       chip("real life: quicksort, with heapsort as the net", PURPLE, 26)).arrange(DOWN, buff=0.28)
        nxt = T("Next: dsa08, binary heaps", 24, DIM)
        fit(stack(items, nxt, buff=0.5))
        self.L(0, FadeIn(t))
        for k in range(5):
            self.L(k + 1, up(items[k]))
        self.L(6)
        self.L(7, FadeIn(nxt))
