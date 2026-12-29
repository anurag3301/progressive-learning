"""dsa06 scenes. The array animations replay the traces printed by demo/sort.rs (demo/out/ins.txt,
ins_rev.txt, ins_near.txt, merge.txt); the numbers come from demo/out/{count,stable,time}.txt. Everything
was run on a small VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4). Merge sort's buffer is drawn as a
second row: in the trace it is slots n..2n-1 of the same array."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart, Line, Rectangle,
    VGroup, Write,
)

from algo import Array, chunks, load_trace
from kit import BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title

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


def by_ptr(ops):
    """Insertion trace -> one list per outer step (from its 'ptr'), then the final marks."""
    segs, tail = [], []
    for o in ops:
        if o["op"] == "ptr":
            segs.append([o])
        elif o["op"] == "mark":
            tail.append(o)
        else:
            segs[-1].append(o)
    return segs + [tail]


def by_note(ops):
    """Merge trace -> one list per merge (notes left out), then the final marks."""
    segs, tail = [], []
    for o in ops:
        if o["op"] == "note":
            segs.append([])
        elif o["op"] == "mark":
            tail.append(o)
        else:
            segs[-1].append(o)
    return segs + [tail]


def state_after(values, segs):
    v = list(values)
    for ops in segs:
        for o in ops:
            if o["op"] == "swap":
                v[o["i"]], v[o["j"]] = v[o["j"]], v[o["i"]]
            elif o["op"] == "set":
                v[o["i"]] = o["v"]
    return v


class TwoRow(Array):
    """An Array of 2n slots drawn as two rows: the list on top, merge sort's buffer underneath."""

    def __init__(self, values, buf=None, width=8.0, dy=2.5, **kw):
        n = len(values)
        buf = list(buf) if buf else [0] * n
        super().__init__(list(values) + buf, width=2 * width, **kw)
        self.n0 = n
        shift = [-n * self.slot_w, -dy, 0]
        for k in range(n, 2 * n):
            self.slots[k] = self.slots[k] + shift
            self.items[k].shift(shift)
            self.idx[k].shift(shift)
            self.idx[k].become(T(str(k - n), max(12, self.size - 8), DIM, mono=True).move_to(self.idx[k]))
            self.items[k][0].set_stroke(DIM)
            if buf[k - n] == 0:
                self.items[k][1].set_opacity(0)

    def row(self, r):
        return VGroup(*self.items[r * self.n0:(r + 1) * self.n0])


INS = by_ptr(load_trace("demo/out/ins.txt"))            # 7 steps, then the marks
MERGE = by_note(load_trace("demo/out/merge.txt"))       # 7 merges, then the marks


class Replay(Sec):
    def play_ops(self, arr, k, ops, **kw):
        """Sentence k with trace ops, using its audio and most of the pause after it."""
        self.L(k, arr.replay(ops, self._sents[k]["dur"] + 0.45, **kw))


def bars(values, w=9.0, h=2.5, x=0.0, y=0.25):
    return Array(values, style="bars", width=w, height=h).move_to([x, y, 0])


def card(v, color=BLUE):
    return box(str(v), 0.85, 1.1, color, 30)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  06", 20, BLUE, weight="BOLD")
        big = T("How would you sort these?", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        fit(stack(kick, big, bar), top=3.3, bottom=0.7)
        cs = row(*[card(v) for v in EX], buff=0.2).move_to([0, -0.6, 0])
        two = row(chip("insertion sort", YELLOW, 26), chip("merge sort", GREEN, 26), buff=0.6).move_to([0, -2.0, 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], LaggedStart(*[FadeIn(c) for c in cs], lag_ratio=0.2, run_time=1.8))
        for k in range(1, 6):
            self.L(k)
        self.L(6, GrowFromEdge(bar, LEFT))
        self.L(7, up(two[0]))
        self.L(8, up(two[1]))
        self.L(9)


class Setup(Sec):
    SID = "setup"

    def body(self):
        t = title("Eight numbers")
        arr = bars(EX)
        lg = row(chip("yellow = compare", YELLOW, 24), chip("red = swap", RED, 24), chip("green = in place", GREEN, 24), buff=0.4)
        lg.move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, Indicate(arr.items[2], color=BLUE))
        self.L(2)
        self.L(3)
        for k in range(3):
            self.L(k + 4, up(lg[k]))
        self.L(7)
        self.L(8)


class Cards(Sec):
    SID = "cards"

    def body(self):
        t = title("Like a hand of cards")
        hand = row(*[card(v, GREEN) for v in (2, 5, 9)], buff=0.2)
        new = card(1, YELLOW)
        rest = row(*[card(v, DIM) for v in (7, 3, 8, 6)], buff=0.2)
        VGroup(hand, new, rest).arrange(RIGHT, buff=0.6).move_to([0, 0.6, 0])
        a = T("in order", 24, GREEN).next_to(hand, DOWN, buff=0.35)
        b = T("the next card", 24, YELLOW).next_to(new, UP, buff=0.35)
        f = foot("the left side is always sorted")
        step = hand[1].get_x() - hand[0].get_x()
        front = hand[0].get_center()
        self.add(t)
        self.L(0, [FadeIn(hand), FadeIn(new), FadeIn(rest)])
        self.L(1, up(a))
        self.L(2, up(b, run_time=0.7), new.animate.shift(DOWN * 1.5 + LEFT * 0.4))
        b_out = FadeOut(b, run_time=0.4)
        self.L(3, b_out, FadeOut(a, run_time=0.4), new.animate(run_time=1.4).set_x(front[0]))
        self.L(4, hand.animate(run_time=0.8).shift(RIGHT * step), new.animate(run_time=0.8).move_to(front))
        self.L(5)
        self.L(6)
        self.L(7, up(f))
        self.L(8)
        self.L(9)
        self.L(10)


class InsA(Replay):
    SID = "ins_a"

    def body(self):
        t = title("Insertion sort", "replayed from demo/out/ins.txt")
        arr = bars(EX)
        self.add(t, arr)
        self.L(0)
        self.L(1, Indicate(arr.items[0], color=GREEN))
        self.play_ops(arr, 2, INS[0])
        self.play_ops(arr, 3, INS[1])
        self.play_ops(arr, 4, INS[2][:3])
        self.play_ops(arr, 5, INS[2][3:])
        self.play_ops(arr, 6, INS[3])
        self.L(7, Create(b := hl(VGroup(*[arr.item_at(k) for k in range(5)]), GREEN)))
        self.L(8, FadeOut(b))


class InsB(Replay):
    SID = "ins_b"

    def body(self):
        t = title("Insertion sort", "replayed from demo/out/ins.txt")
        arr = bars(state_after(EX, INS[:4]))
        arr.pointer("i", 4)
        f = foot("12 swaps, one for each pair in the wrong order", RED)
        self.add(t, arr)
        self.play_ops(arr, 0, INS[4][:7])
        self.play_ops(arr, 1, INS[4][7:])
        self.play_ops(arr, 2, INS[5])
        self.play_ops(arr, 3, INS[6][:7])
        self.play_ops(arr, 4, INS[6][7:])
        self.play_ops(arr, 5, INS[7])
        self.L(6, FadeOut(arr.ptrs["i"]))
        self.L(7, up(f))
        self.L(8)


class InsCode(Sec):
    SID = "ins_code"

    def body(self):
        t = title("Insertion sort in Rust")
        c = code(["for i in 1..a.len() {",
                  "    let mut j = i;",
                  "    while j > 0 {",
                  "        if !less(&a[j], &a[j - 1]) { break; }",
                  "        a.swap(j - 1, j);",
                  "        j -= 1;",
                  "    }",
                  "}"], 28, head="demo/sort.rs  (shortened: tracing and counting left out)", language="rust")
        fit(c)
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(VGroup(*L[0:2]), BLUE)))
        self.L(2, FadeOut(b, run_time=0.4), Create(b := hl(VGroup(*L[2:6])), run_time=0.8))
        self.L(3, FadeOut(b, run_time=0.4), Create(b := hl(L[3], GREEN), run_time=0.8))
        self.L(4)
        self.L(5, FadeOut(b, run_time=0.4), Create(b := hl(VGroup(*L[4:6]), RED), run_time=0.8))
        self.L(6, FadeOut(b, run_time=0.4), Create(b := hl(L[3], GREEN), run_time=0.8))
        self.L(7)


class Near(Replay):
    SID = "near"

    def body(self):
        t = title("It depends on the input", "replayed from demo/out  ·  the backwards run is played faster")
        near = bars([1, 2, 3, 5, 4, 6, 7, 8], w=5.8, h=2.1, x=-3.4, y=0.1)
        rev = bars([8, 7, 6, 5, 4, 3, 2, 1], w=5.8, h=2.1, x=3.4, y=0.1)
        ln = chip("almost sorted:  1 swap", GREEN, 24).move_to([-3.4, -2.2, 0])
        lr = chip("backwards:  28 swaps", RED, 24).move_to([3.4, -2.2, 0])
        pn, pr = chunks(load_trace("demo/out/ins_near.txt"), 2), chunks(load_trace("demo/out/ins_rev.txt"), 4)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(near))
        self.play_ops(near, 2, pn[0])
        self.play_ops(near, 3, pn[1])
        self.L(4, up(ln, run_time=0.7), FadeIn(rev))
        for k in range(4):
            if k < 3:
                self.play_ops(rev, k + 5, pr[k])
        self.L(8, rev.replay(pr[3], self._sents[8]["dur"] - 0.6), up(lr))
        self.L(9)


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


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What about longer lists?", "insertion sort, comparisons on random numbers")
        g = hbars([("1000 numbers", 252393, YELLOW, "250 thousand"), ("10,000 numbers", 25055518, RED, "25 million")], 6.6, 1.2, 1.2)
        f = chip("10 times the cards, 100 times the work:  O(n^2)", RED, 28).move_to([0, -1.6, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g[0][0]))
        self.L(2, grow(g[0]))
        self.L(3, FadeIn(g[1][0]))
        self.L(4, grow(g[1], 2.2))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(f))
        self.L(9)


class Piles(Sec):
    SID = "piles"

    def body(self):
        t = title("Two sorted piles")
        a = row(card(2), card(5), buff=0.2).move_to([-2.6, 1.3, 0])
        b = row(card(1), card(9), buff=0.2).move_to([2.6, 1.3, 0])
        ys = [Rectangle(width=0.95, height=1.2, color=DIM, stroke_width=2) for _ in range(4)]
        slots = row(*ys, buff=0.15).move_to([0, -1.1, 0])
        f = T("merging: always take the smaller front card", 26, GREEN).move_to([0, -2.2, 0])

        def go(c, k, t_=1.0):
            return [c.animate(run_time=t_).move_to(slots[k]), c[0].animate(run_time=t_).set_stroke(GREEN)]
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(b)])
        self.L(2, FadeIn(slots))
        fr = VGroup(hl(a[0]), hl(b[0]))
        self.L(3, Create(fr))
        self.L(4, FadeOut(fr, run_time=0.3), b[0].animate(run_time=0.8).move_to(slots[0]), a[0].animate(run_time=0.8).move_to(slots[1]),
               a[1].animate(run_time=0.8).move_to(slots[2]))
        self.L(5, 1.6, b[1].animate(run_time=0.9).move_to(slots[3]))
        self.L(6, [m[0].animate.set_stroke(GREEN) for m in (*a, *b)])
        self.L(7)
        self.L(8, up(f))
        self.L(9)


class Split(Sec):
    SID = "split"

    def body(self):
        t = title("Cut it in half")
        levels = [[EX], [EX[:4], EX[4:]], [EX[:2], EX[2:4], EX[4:6], EX[6:]], [[v] for v in EX]]
        rows = VGroup(*[row(*[chip(" ".join(map(str, g)), GREEN if k == 3 else BLUE, 24) for g in lv], buff=(0.4, 1.2, 0.5, 0.14)[k])
                        for k, lv in enumerate(levels)]).arrange(DOWN, buff=0.35)
        if rows.width > 13:
            rows.scale_to_fit_width(13)
        rows.move_to([0, 0.6, 0])
        c = code(["sort_rec(a, buf, lo, mid, ...);",
                  "sort_rec(a, buf, mid, hi, ...);",
                  "merge(a, buf, lo, mid, hi, ...);"], 28, head="demo/sort.rs, sort_rec  (shortened)", language="rust")
        c.move_to([0, 0.2, 0])
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(rows[0]))
        self.L(1, FadeIn(rows[1], shift=DOWN * 0.2))
        self.L(2, FadeIn(rows[2], shift=DOWN * 0.2), 0.6, FadeIn(rows[3], shift=DOWN * 0.2))
        self.L(3)
        self.L(4)
        self.L(5, [FadeOut(rows), FadeIn(c)])
        self.L(6, LaggedStart(*[Indicate(x, color=YELLOW) for x in L[0:3]], lag_ratio=1.0, run_time=3.0))
        self.L(7)
        self.L(8)
        self.L(9)


def merge_view(values, buf=None):
    arr = TwoRow(values, buf, width=8.8, dy=2.4, style="bars", height=1.4).move_to([0.6, -0.1, 0])
    labs = VGroup(T("list", 24, BLUE).next_to(arr.row(0), LEFT, buff=0.4), T("workbench", 24, DIM).next_to(arr.row(1), LEFT, buff=0.4))
    return arr, labs


class MergeA(Replay):
    SID = "merge_a"

    def body(self):
        t = title("Merge sort", "replayed from demo/out/merge.txt")
        arr, labs = merge_view(EX)
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(labs))
        self.L(1)
        self.play_ops(arr, 2, MERGE[0][:2])
        self.play_ops(arr, 3, MERGE[0][2:])
        self.play_ops(arr, 4, MERGE[1])
        self.play_ops(arr, 5, MERGE[2][:4])
        self.play_ops(arr, 6, MERGE[2][4:10])
        self.play_ops(arr, 7, MERGE[2][10:])
        self.L(8, Create(hl(VGroup(*arr.items[0:4]), GREEN)))


class MergeB(Replay):
    SID = "merge_b"

    def body(self):
        t = title("Merge sort", "replayed from demo/out/merge.txt")
        full = state_after(EX + [0] * 8, MERGE[:3])
        arr, labs = merge_view(full[:8], full[8:])
        big = MERGE[6]
        self.add(t, arr, labs)
        self.play_ops(arr, 0, MERGE[3])
        self.play_ops(arr, 1, MERGE[4])
        self.play_ops(arr, 2, MERGE[5][:4])
        self.play_ops(arr, 3, MERGE[5][4:])
        self.play_ops(arr, 4, big[:8])
        self.play_ops(arr, 5, big[8:14])
        self.play_ops(arr, 6, big[14:22])
        self.play_ops(arr, 7, big[22:])
        self.play_ops(arr, 8, MERGE[7])


class Rounds(Sec):
    SID = "rounds"

    def body(self):
        t = title("Only a few rounds")
        rs = VGroup()
        for n, lab in ((8, "alone"), (4, "round 1"), (2, "round 2"), (1, "round 3")):
            r = row(*[Rectangle(width=7.2 / n - 0.12, height=0.42, color=GREEN if n == 1 else BLUE, stroke_width=3) for _ in range(n)], buff=0.12)
            rs.add(VGroup(T(lab, 22, DIM), r))
        for k, g in enumerate(rs):
            g[1].move_to([0.8, 2.0 - k * 0.65, 0])
            g[0].next_to(g[1], LEFT, buff=0.4)
        b = hbars([("merge sort", 120375, GREEN, "120 thousand"), ("insertion sort", 25055518, RED, "25 million")], 6.0, -1.05, 0.75, x0=-2.8)
        lab = T("comparisons, 10,000 random numbers", 20, DIM).move_to([0.8, -2.4, 0])
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(rs[0]))
        self.L(2, FadeIn(rs[1]))
        self.L(3, FadeIn(rs[2]), FadeIn(rs[3]))
        self.L(4)
        self.L(5, [FadeIn(b[0][0]), FadeIn(lab)], grow(b[0]))
        self.L(6, FadeIn(b[1][0], run_time=0.6), grow(b[1], 1.5))
        self.L(7)
        self.L(8)
        self.L(9)


class Timing(Sec):
    SID = "time"

    def body(self):
        t = title("On the clock", "random numbers  ·  " + VPS)
        g = hbars([("insertion sort", 1456.56, RED, "1457 ms"), ("merge sort", 9.12, GREEN, "9 ms")], 7.2, 1.35, 1.0)
        h = T("50,000 numbers", 22, DIM).next_to(g[0][1], UP, buff=0.12, aligned_edge=LEFT)
        m = hbars([("merge sort", 388.09, GREEN, "388 ms"), ("Rust's sort", 188.25, BLUE, "188 ms")], 5.0, -1.2, 0.8)
        h2 = T("1,000,000 numbers", 22, DIM).next_to(m[0][1], UP, buff=0.12, aligned_edge=LEFT)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(h))
        self.L(2, FadeIn(g[0][0], run_time=0.6), grow(g[0], 1.5))
        self.L(3, FadeIn(g[1][0], run_time=0.6), grow(g[1], 0.6))
        self.L(4)
        self.L(5, FadeIn(h2))
        self.L(6, FadeIn(m[0][0], run_time=0.6), grow(m[0]))
        self.L(7, FadeIn(m[1][0], run_time=0.6), grow(m[1]))
        self.L(8)


class Stable(Sec):
    SID = "stable"

    def body(self):
        t = title("Equal things keep their order")
        mail = row(chip("sort by date", BLUE, 26), chip("then sort by sender", YELLOW, 26), buff=0.6).move_to([0, 1.8, 0])
        inp, res = [Path("demo/out/stable.txt").read_text(encoding="utf-8").splitlines()[k].split(":")[1].split() for k in (0, 2)]
        col = {"0": DIM, "1": YELLOW, "2": BLUE}

        def recs(vs, y):
            return row(*[box(v, 1.0, 0.75, col[v[0]], 26) for v in vs], buff=0.12).move_to([0.6, y, 0])
        a, b = recs(inp, 0.45), recs(res, -0.85)
        la, lb = T("before", 24, DIM).next_to(a, LEFT, buff=0.4), T("after", 24, DIM).next_to(b, LEFT, buff=0.4)
        f = chip("sort is stable,  sort_unstable is not", GREEN, 26).move_to([0, -2.05, 0])
        self.L(0)
        self.L(1, FadeIn(mail[0]), FadeIn(mail[1]))
        self.L(2)
        self.L(3, FadeIn(t))
        self.L(4, [FadeIn(a), FadeIn(la)])
        self.L(5, [FadeIn(b), FadeIn(lb)], Create(hl(VGroup(*b[2:5]), GREEN)))
        self.L(6)
        self.L(7)
        self.L(8, up(f))


class Both(Sec):
    SID = "both"

    def body(self):
        t = title("In real life: both")
        g = row(box("long lists", 4.6, 1.2, GREEN, 28, sub="merge sort", subsize=22), box("short pieces", 4.6, 1.2, YELLOW, 28, sub="insertion sort", subsize=22), buff=0.6)
        g.move_to([0, 1.65, 0])
        b = hbars([("merge sort", 30, GREEN, "30"), ("insertion sort", 46, YELLOW, "46"), ("Rust's sort", 46, BLUE, "46")], 5.5, 0.1, 0.78, x0=-2.4)
        lab = T("comparisons, the same 12 numbers", 20, DIM).move_to([0.4, -2.2, 0])
        self.L(0, FadeIn(t))
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3)
        self.L(4, FadeIn(lab))
        self.L(5, [FadeIn(b[0][0]), *grow(b[0])], 0.4, [FadeIn(b[1][0]), *grow(b[1])])
        self.L(6, [FadeIn(b[2][0]), *grow(b[2])])
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = VGroup(chip("insertion sort: one card at a time", YELLOW, 26),
                       chip("great for short or almost sorted lists", YELLOW, 26),
                       chip("merge sort: tiny sorted piles, merged", GREEN, 26),
                       chip("quick on long lists, but needs a workbench", GREEN, 26),
                       chip("stable: equal things keep their order", BLUE, 26)).arrange(DOWN, buff=0.28)
        nxt = T("Next: dsa07, quicksort and heapsort", 24, DIM)
        fit(stack(items, nxt, buff=0.5))
        self.L(0, FadeIn(t))
        for k in range(5):
            self.L(k + 1, up(items[k]))
        self.L(6)
        self.L(7, FadeIn(nxt))
