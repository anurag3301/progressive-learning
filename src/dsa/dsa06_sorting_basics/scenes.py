"""dsa06 scenes. Every array animation replays a trace printed by demo/sort.rs
(demo/out/ins.txt, ins_rev.txt, ins_near.txt, ins12.txt, merge.txt, merge12.txt);
terminal panels are copied from demo/out.txt. Run on a small VPS (Ubuntu 24.04,
rustc 1.75, Xeon E5-2680 v4). Merge sort's buffer is drawn as a second row: in the
trace it is slots n..2n-1 of the same array."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from algo import Array, chunks, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term,
    title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
TOP, BOT = 2.55, -2.5
EX = [5, 2, 9, 1, 7, 3, 8, 6]
EX12 = [12, 3, 10, 1, 8, 5, 11, 2, 9, 6, 4, 7]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0.
    (Never used on an Array: its slot positions assume it is only moved.)"""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def rs(lines, size=19, head=None):
    return code(lines, size, head=head, language="rust")


def dur(scene, k):
    return scene._sents[k]["dur"]


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def out_lines(name):
    return [l for l in Path("demo", name).read_text(encoding="utf-8").splitlines()]


def by_ptr(ops):
    """Insertion-sort trace -> one list per outer step (starting at its 'ptr'),
    plus the final 'mark' ops as the last list."""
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
    """Merge-sort trace -> [(note text, ops without the note)], plus ('done', marks)."""
    segs, tail = [], []
    for o in ops:
        if o["op"] == "note":
            segs.append((o["text"], []))
        elif o["op"] == "mark":
            tail.append(o)
        else:
            segs[-1][1].append(o)
    return segs + [("done", tail)]


def state_after(values, seg_lists):
    v = list(values)
    for ops in seg_lists:
        for o in ops:
            if o["op"] == "swap":
                v[o["i"]], v[o["j"]] = v[o["j"]], v[o["i"]]
            elif o["op"] == "set":
                v[o["i"]] = o["v"]
    return v


def legend():
    return VGroup(chip("yellow = compare", YELLOW, 18), chip("red = swap", RED, 18),
                  chip("purple = write", PURPLE, 18), chip("green = final place", GREEN, 18)).arrange(RIGHT, buff=0.2)


class TwoRow(Array):
    """An Array of 2n slots drawn as two rows: slots 0..n-1 (the array) on top and
    slots n..2n-1 (merge sort's buffer) underneath, so the trace's buffer writes
    land in the second row. Width is per row."""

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
            if not any(buf):
                self.items[k][1].set_opacity(0)

    def row(self, r):
        return VGroup(*self.items[r * self.n0:(r + 1) * self.n0])


INS = by_ptr(load_trace("demo/out/ins.txt"))            # 7 steps + marks
INS_REV = load_trace("demo/out/ins_rev.txt")
INS_NEAR = load_trace("demo/out/ins_near.txt")
INS12 = load_trace("demo/out/ins12.txt")
MERGE = by_note(load_trace("demo/out/merge.txt"))       # 7 merges + marks
MERGE12 = [o for o in load_trace("demo/out/merge12.txt") if o["op"] != "note"]


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES & ALGORITHMS  ·  06", 20, BLUE, weight="BOLD")
        big = T("Sorting I", 64, weight="BOLD")
        sub = T("insertion sort and merge sort", 30, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        uses = VGroup(*[chip(s, DIM, 19) for s in ("database indexes", "search results", "ls", "build tools")]).arrange(RIGHT, buff=0.25)
        uses.next_to(bar, DOWN, buff=0.35)
        two = VGroup(chip("insertion sort: O(n^2)", YELLOW, 22), chip("merge sort: O(n log n)", GREEN, 22)).arrange(RIGHT, buff=0.4)
        two.next_to(uses, DOWN, buff=0.35)
        t1 = VGroup(*[chip(s, PURPLE, 19) for s in ("Rust, from scratch", "replayed traces", "counted comparisons", "vs std")]).arrange(RIGHT, buff=0.25)
        t1.next_to(two, DOWN, buff=0.3)
        t2 = VGroup(chip("loop invariants", BLUE, 19), chip("stability", BLUE, 19)).arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  rustc 1.75  ·  std only  ·  all output is real", 20, GREEN).next_to(t2, DOWN, buff=0.3)
        fit(VGroup(card, bar, uses, two, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], FadeIn(sub), GrowFromEdge(bar, LEFT),
               LaggedStart(*[FadeIn(c) for c in uses], lag_ratio=0.3, run_time=1.2))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in two], lag_ratio=0.4, run_time=1.2))
        self.L(2, Indicate(two, color=YELLOW, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.5))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.0))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- setup
class Setup(Sec):
    SID = "setup"

    def body(self):
        t = title("The running example", "8 values; every animation replays the Rust program's trace")
        arr = Array(EX, style="bars", width=8.0, height=2.4).move_to([0, 0.35, 0])
        lg = legend().move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, Indicate(arr.items, color=BLUE), Indicate(arr.idx, color=BLUE))
        self.L(2, 0.3)
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in lg], lag_ratio=0.3, run_time=1.6))
        src = T("demo/sort.rs  ->  TRACE lines  ->  demo/out/*.txt  ->  this animation", 20, PURPLE, mono=True)
        src.next_to(t, DOWN, buff=0.15)
        self.L(4, [FadeOut(t[1]), FadeIn(src)])


# ---------------------------------------------------------------- insertion idea
class InsIdea(Sec):
    SID = "ins_idea"

    def body(self):
        t = title("Insertion sort: like a hand of cards")
        st = VGroup(*[box(str(v), 0.8, 0.8, GREEN, size=24) for v in (2, 5, 9)]).arrange(RIGHT, buff=0.1)
        nxt = box("1", 0.8, 0.8, YELLOW, size=24)
        rest = VGroup(*[box(str(v), 0.8, 0.8, DIM, size=24) for v in (7, 3, 8, 6)]).arrange(RIGHT, buff=0.1)
        row = VGroup(st, nxt, rest).arrange(RIGHT, buff=0.35)
        lab_s = T("sorted prefix a[0..i)", 20, GREEN).next_to(st, UP, buff=0.2)
        lab_n = T("a[i]", 20, YELLOW).next_to(nxt, UP, buff=0.2)
        inv = box("invariant: before step i, a[0..i) is sorted", 9.0, 0.9, BLUE, size=24)
        start = chip("start: i = 1, one element is sorted", DIM, 20)
        end = chip("each step: prefix grows by one; i = n: all sorted", GREEN, 20)
        why = chip("invariants: how you convince yourself (and a reviewer) a loop is right", PURPLE, 19)
        hint = T("take a[i], slide it left past every bigger value", 20, YELLOW)
        fit(VGroup(VGroup(lab_s, row, hint).arrange(DOWN, buff=0.2), inv, start, end, why).arrange(DOWN, buff=0.35))
        lab_s.next_to(st, UP, buff=0.2)
        lab_n.next_to(nxt, UP, buff=0.2)
        self.add(t)
        self.L(0, FadeIn(row), FadeIn(lab_s), FadeIn(lab_n))
        self.L(1, Indicate(nxt, color=YELLOW), FadeIn(hint, shift=UP * 0.2))
        self.L(2, FadeIn(inv, shift=UP * 0.2))
        self.L(3, FadeIn(start, shift=UP * 0.2))
        self.L(4, FadeIn(end, shift=UP * 0.2))
        self.L(5, FadeIn(why, shift=UP * 0.2))


# ---------------------------------------------------------------- insertion code
INS_SRC = ["fn insertion_sort<T: Copy, F: Fn(&T, &T) -> bool>(a: &mut [T], less: F, ...) {",
           "    for i in 1..a.len() {",
           "        let mut j = i;",
           "        while j > 0 {",
           "            st.cmps += 1;",
           "            if !less(&a[j], &a[j - 1]) {",
           "                break; // a[j-1] <= a[j]: in place (equal keys stop here: stable)",
           "            }",
           "            a.swap(j - 1, j);",
           "            st.moves += 1;",
           "            j -= 1;",
           "        }",
           "    }",
           "}"]


class InsCode(Sec):
    SID = "ins_code"

    def body(self):
        t = title("Insertion sort in Rust")
        c = rs(INS_SRC, 19, head="demo/sort.rs (excerpt: trace calls and parameters left out)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1])
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:6]))))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:7]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[8:11]), RED)))
        self.L(5, swap(b, hl(c.lines[0], PURPLE)))


# ---------------------------------------------------------------- insertion runs
def ins_array(values):
    return Array(values, style="bars", width=8.0, height=2.4).move_to([0, 0.45, 0])


class InsRunA(Sec):
    SID = "ins_run_a"

    def body(self):
        t = title("Insertion sort, replayed", "from demo/out/ins.txt")
        arr = ins_array(EX)
        lg = legend().scale(0.85).move_to([0, -2.25, 0])
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(lg))
        for k in range(4):
            self.L(k + 1, arr.replay(INS[k], dur(self, k + 1) - 0.3))


class InsRunB(Sec):
    SID = "ins_run_b"

    def body(self):
        t = title("Insertion sort, replayed", "from demo/out/ins.txt")
        arr = ins_array(state_after(EX, INS[:4]))
        arr.pointer("i", 4)
        res = T("17 comparisons, 12 swaps", 24, RED, mono=True).move_to(t[1])
        self.add(t, arr)
        for k in range(3):
            self.L(k, arr.replay(INS[4 + k], dur(self, k) - 0.3))
        ptr = arr.ptrs["i"]
        self.L(3, arr.replay(INS[7], dur(self, 3) - 1.0), FadeOut(ptr, run_time=0.6))
        self.L(4, [FadeOut(t[1]), FadeIn(res)])
        inv = chip("12 inversions: (5,2) (5,1) (5,3) (2,1) (9,1) (9,7) (9,3) (9,8) (9,6) (7,3) (7,6) (8,6)", RED, 17)
        inv.next_to(t, DOWN, buff=0.12)
        if inv.width > 13:
            inv.scale_to_fit_width(13)
        self.L(5, Create(hl(res, RED)), FadeIn(inv))


# ---------------------------------------------------------------- extremes
class InsExtremes(Sec):
    SID = "ins_extremes"

    def body(self):
        t = title("Same size, very different work", "demo/out/ins_rev.txt  ·  demo/out/ins_near.txt")
        rev = Array([8, 7, 6, 5, 4, 3, 2, 1], style="bars", width=5.6, height=2.2).move_to([-3.4, 0.3, 0])
        near = Array([1, 2, 3, 5, 4, 6, 7, 8], style="bars", width=5.6, height=2.2).move_to([3.4, 0.3, 0])
        lr = T("reversed", 22, RED).next_to(rev, UP, buff=0.15)
        ln = T("nearly sorted", 22, GREEN).next_to(near, UP, buff=0.15)
        cr = chip("28 comparisons, 28 swaps", RED, 20).move_to([-3.4, -2.05, 0])
        cn = chip("8 comparisons, 1 swap", GREEN, 20).move_to([3.4, -2.05, 0])
        parts = chunks(INS_REV, 3)
        self.add(t)
        self.L(0, FadeIn(rev), FadeIn(near))
        self.L(1, FadeIn(lr, shift=DOWN * 0.2))
        self.L(2, FadeIn(ln, shift=DOWN * 0.2))
        self.L(3, [rev.replay(parts[0], dur(self, 3) - 0.3), near.replay(INS_NEAR, dur(self, 3) - 0.3)])
        self.L(4, [rev.replay(parts[1], dur(self, 4) - 0.3), FadeIn(cn)])
        self.L(5, [rev.replay(parts[2], dur(self, 5) - 0.3), FadeIn(cr)])


# ---------------------------------------------------------------- insertion cost
CNT = out_lines("out/count.txt")


class InsCost(Sec):
    SID = "ins_cost"

    def body(self):
        t = title("What insertion sort costs")
        tm = term(["$ ./sort count"] + CNT, 20, head=ENV + "  (comparisons; random inputs from a fixed seed)")
        fit(tm)
        f1 = chip("best case (sorted): n - 1", GREEN, 20)
        f2 = chip("worst (reversed): n(n-1)/2", RED, 20)
        f3 = chip("random: about n^2 / 4", YELLOW, 20)
        fs = VGroup(f1, f2, f3).arrange(RIGHT, buff=0.3).next_to(tm, DOWN, buff=0.35)
        if fs.width > 13:
            fs.scale_to_fit_width(13)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2), Create(b := hl(tm.lines[1], DIM)))
        self.L(1, show(tm, 2, 8), swap(b, hl(tm.lines[6], GREEN)), FadeIn(f1))
        self.L(2, swap(b, hl(tm.lines[7], RED)), FadeIn(f2))
        self.L(3, swap(b, hl(tm.lines[4], YELLOW)), FadeIn(f3))
        self.L(4, swap(b, hl(tm.lines[5], YELLOW)))
        self.L(5, FadeOut(b), Indicate(f1, color=GREEN))


# ---------------------------------------------------------------- merge idea
class MergeIdea(Sec):
    SID = "merge_idea"

    def body(self):
        t = title("Merge sort: divide and conquer")
        lv = [[EX], [EX[:4], EX[4:]], [EX[:2], EX[2:4], EX[4:6], EX[6:]], [[v] for v in EX]]
        rows = VGroup()
        for level in lv:
            rows.add(VGroup(*[chip(" ".join(map(str, g)), BLUE, 18) for g in level]).arrange(RIGHT, buff=0.3))
        rows.arrange(DOWN, buff=0.3)
        m = VGroup(chip("1 2 5 9", GREEN, 20), T("+", 24), chip("3 6 7 8", GREEN, 20), T("->", 24, DIM),
                   chip("1 2 3 5 6 7 8 9", GREEN, 20)).arrange(RIGHT, buff=0.2)
        inv = chip("merge invariant: the output so far = the smallest elements seen, sorted", PURPLE, 19)
        cost = chip("each comparison places one element: at most n - 1 comparisons", YELLOW, 19)
        fit(VGroup(rows, m, inv, cost).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(rows[0]))
        self.L(1, LaggedStart(*[FadeIn(r, shift=DOWN * 0.2) for r in rows[1:3]], lag_ratio=0.5, run_time=1.4))
        self.L(2, FadeIn(rows[3], shift=DOWN * 0.2))
        self.L(3, FadeIn(m, shift=UP * 0.2))
        self.L(4, FadeIn(inv, shift=UP * 0.2))
        self.L(5, FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- merge code
MERGE_SRC = ["fn merge<T: Copy + Display, F: Fn(&T, &T) -> bool>(a: &mut [T], buf: &mut [T], lo, mid, hi, ...) {",
             "    for k in lo..hi {",
             "        buf[k] = a[k];",
             "    }",
             "    let (mut i, mut j) = (lo, mid);",
             "    for k in lo..hi {",
             "        let take_left = if i == mid {",
             "            false",
             "        } else if j == hi {",
             "            true",
             "        } else {",
             "            !less(&buf[j], &buf[i]) // on a tie take the left one: stable",
             "        };",
             "        let v = if take_left { i += 1; buf[i - 1] } else { j += 1; buf[j - 1] };",
             "        a[k] = v;",
             "    }",
             "}"]
REC_SRC = ["let mid = lo + (hi - lo) / 2;",
           "sort_rec(a, buf, lo, mid, less, tr, st);",
           "sort_rec(a, buf, mid, hi, less, tr, st);",
           "merge(a, buf, lo, mid, hi, less, tr, st);"]


class MergeCode(Sec):
    SID = "merge_code"

    def body(self):
        t = title("The merge in Rust")
        c = rs(MERGE_SRC, 18, head="demo/sort.rs (excerpt: trace calls and counters left out, condensed)")
        r = rs(REC_SRC, 18, head="demo/sort.rs, sort_rec (excerpt)")
        fit(VGroup(c, r).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:4]), PURPLE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[4])))
        self.L(3, swap(b, hl(VGroup(*c.lines[6:10]))))
        self.L(4, swap(b, hl(c.lines[11], GREEN)))
        self.L(5, FadeIn(r, shift=UP * 0.2), swap(b, hl(VGroup(*r.lines[1:4]), BLUE)))


# ---------------------------------------------------------------- merge runs
def merge_view(values, buf=None):
    arr = TwoRow(values, buf, width=8.0, dy=2.45, style="bars", height=1.45).move_to([0.3, -0.05, 0])
    la = T("array", 20, BLUE).next_to(arr.row(0), LEFT, buff=0.45)
    lb = T("buffer", 20, DIM).next_to(arr.row(1), LEFT, buff=0.45)
    return arr, VGroup(la, lb)


def caption(text):
    return T(text.replace(" with ", "\n+ "), 20, YELLOW, mono=True).move_to([5.75, -0.4, 0])


class MergeRunA(Sec):
    SID = "merge_run_a"

    def body(self):
        t = title("Merge sort, replayed", "from demo/out/merge.txt")
        arr, labs = merge_view(EX)
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(labs))
        cap = caption(MERGE[0][0])
        self.L(1, [arr.replay(MERGE[0][1], dur(self, 1) - 0.3), FadeIn(cap, run_time=0.4)])
        for k in (1, 2):
            new = caption(MERGE[k][0])
            self.L(k + 1, [arr.replay(MERGE[k][1], dur(self, k + 1) - 0.3), Transform(cap, new, run_time=0.4)])
        b = hl(VGroup(*arr.items[0:4]), GREEN)
        self.L(4, Create(b), Indicate(VGroup(*arr.items[4:8]), color=DIM))


class MergeRunB(Sec):
    SID = "merge_run_b"

    def body(self):
        t = title("Merge sort, replayed", "from demo/out/merge.txt")
        full = state_after(EX + [0] * 8, [ops for _, ops in MERGE[:3]])
        arr, labs = merge_view(full[:8], full[8:])
        cap = caption(MERGE[2][0])
        self.add(t, arr, labs, cap)
        for k in range(3):
            new = caption(MERGE[3 + k][0])
            self.L(k, [arr.replay(MERGE[3 + k][1], dur(self, k) - 0.3), Transform(cap, new, run_time=0.4)])
        last = MERGE[6][1]
        cut = len(last) - 2          # the last two ops: 8 placed, then 9 without a comparison
        new = caption(MERGE[6][0])
        self.L(3, [arr.replay(last[:cut], dur(self, 3) - 0.3), Transform(cap, new, run_time=0.4)])
        self.L(4, arr.replay(last[cut:], dur(self, 4) - 0.3))
        res = T("17 comparisons, 48 writes (copy to buffer + merge back)", 24, PURPLE).move_to(t[1])
        self.L(5, [arr.replay(MERGE[7][1], min(2.5, dur(self, 5) - 0.3)), FadeOut(cap), FadeOut(t[1]), FadeIn(res)])


# ---------------------------------------------------------------- merge cost
class MergeCost(Sec):
    SID = "merge_cost"

    def body(self):
        t = title("Why n log n")
        lv = VGroup()
        for k, (w, lab) in enumerate(((1, "1 run of 8"), (2, "2 runs of 4"), (4, "4 runs of 2"))):
            row = VGroup(*[Rectangle(width=6.4 / w - 0.1, height=0.45, color=BLUE) for _ in range(w)]).arrange(RIGHT, buff=0.1)
            lv.add(VGroup(row, T(lab + ": n work", 18, DIM).next_to(row, RIGHT, buff=0.3)))
        lv.arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        lev = T("log2(n) levels x n = n log2 n", 24, GREEN).next_to(lv, DOWN, buff=0.2)
        tm = term(["$ ./sort count     # shortened", CNT[0], CNT[3], CNT[4], CNT[5]], 18, head=ENV)
        mem = VGroup(chip("price: a buffer as big as the input", RED, 19), chip("not adaptive: sorted input still 4932", RED, 19)).arrange(RIGHT, buff=0.3)
        fit(VGroup(VGroup(lv, lev), tm, mem).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(lv[0]))
        self.L(1, FadeIn(lv[1]), FadeIn(lv[2]), FadeIn(lev))
        b = hl(tm.lines[2], GREEN)
        self.L(2, FadeIn(tm), show(tm, 0, 3), Create(b))
        self.L(3, show(tm, 3, 4), swap(b, hl(tm.lines[3], GREEN)))
        self.L(4, show(tm, 4, 5), swap(b, hl(tm.lines[4], RED)), FadeIn(mem))
        self.L(5, Indicate(tm.lines[4], color=YELLOW))


# ---------------------------------------------------------------- race
class Race(Sec):
    SID = "race"

    def body(self):
        t = title("Side by side, same 12 values", "demo/out/ins12.txt  ·  demo/out/merge12.txt")
        ins = Array(EX12, style="bars", width=5.6, height=1.3).move_to([-3.45, 0.65, 0])
        mer = TwoRow(EX12, width=5.6, dy=2.0, style="bars", height=1.3)
        mer.move_to([3.45, -0.25, 0])
        ins.align_to(mer, UP)
        li = T("insertion sort", 22, YELLOW).next_to(ins, UP, buff=0.12)
        lm = T("merge sort (+ buffer row)", 22, GREEN).next_to(mer, UP, buff=0.12)
        ci = T("46 comparisons, 37 swaps", 22, YELLOW).move_to(li)
        cm = T("30 comparisons, 88 writes", 22, GREEN).move_to(lm)
        pi, pm = chunks(INS12, 4), chunks(MERGE12, 4)
        self.add(t)
        self.L(0, FadeIn(ins), FadeIn(mer), FadeIn(li), FadeIn(lm))
        for k in range(4):
            d = dur(self, k + 1) - 0.3
            extra = [Transform(li, ci), Transform(lm, cm)] if k == 3 else []
            self.L(k + 1, [ins.replay(pi[k], d), mer.replay(pm[k], d)] + extra)
        self.L(5, Indicate(lm, color=PURPLE), Indicate(li, color=YELLOW))


# ---------------------------------------------------------------- stability
STAB = out_lines("out/stable.txt")


class Stability(Sec):
    SID = "stability"

    def body(self):
        t = title("Stability: equal keys keep their order")
        tm = term(["$ ./sort stable"] + STAB, 19, head=ENV)
        why = VGroup(chip("insertion: stops at an equal key", GREEN, 19), chip("merge: a tie takes the left element", GREEN, 19)).arrange(RIGHT, buff=0.3)
        use = chip("sort by date, then stably by sender: each sender's mail stays in date order", BLUE, 19)
        fit(VGroup(tm, why, use).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        b = hl(tm.lines[1], YELLOW)
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 4), swap(b, hl(VGroup(*tm.lines[2:4]), GREEN)))
        self.L(3, FadeIn(why, shift=UP * 0.2))
        self.L(4, FadeIn(use, shift=UP * 0.2))
        self.L(5, show(tm, 4, 8), swap(b, VGroup(hl(tm.lines[6], GREEN), hl(tm.lines[7], RED))))


# ---------------------------------------------------------------- timing
TIME = out_lines("out/time.txt")


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Wall-clock time", "random i64 values, measured on a small VPS")
        tm = term(["$ NO_TRACE=1 ./sort time"] + TIME, 22, head=ENV)
        note = chip("textbook merge sort: right shape; std is tuned further", BLUE, 20)
        fit(VGroup(tm, note).arrange(DOWN, buff=0.4))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        b = hl(tm.lines[2], YELLOW)
        self.L(1, show(tm, 2, 3), Create(b))
        self.L(2, show(tm, 3, 5), swap(b, hl(tm.lines[4], RED)))
        self.L(3, Indicate(tm.lines[4], color=GREEN))
        self.L(4, show(tm, 5, 6), swap(b, hl(tm.lines[5], PURPLE)))
        self.L(5, FadeOut(b), FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- std sort
DOC = ["The current algorithm is an adaptive, iterative merge sort inspired by timsort.",
       "It is designed to be very fast in cases where the slice is nearly sorted, or",
       "consists of two or more sorted sequences concatenated one after another.",
       "Also, it allocates temporary storage half the size of `self`, but for short",
       "slices a non-allocating insertion sort is used instead."]
STD_OUT = ["std sort_by on the same 8 values: 17 comparisons",
           "std sort_by on the same 12 values: 46 comparisons",
           CNT[0], CNT[5], CNT[6]]


class StdSort(Sec):
    SID = "std_sort"

    def body(self):
        t = title("What Rust's std does (1.75)")
        doc = code(DOC, 18, head="rust 1.75.0 library/alloc/src/slice.rs, doc of sort (quoted, rewrapped)", language="text")
        tm = term(STD_OUT, 18, head=ENV + "  (lines from three commands)")
        un = chip("sort_unstable: pattern-defeating quicksort; insertion sort up to MAX_INSERTION = 20", PURPLE, 18)
        fit(VGroup(doc, tm, un).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        b = hl(doc.lines[0])
        self.L(0, FadeIn(doc, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*doc.lines[1:4]))))
        self.L(2, swap(b, hl(VGroup(*doc.lines[3:5]), GREEN)))
        self.L(3, FadeIn(tm), show(tm, 0, 2), swap(b, hl(VGroup(*tm.lines[0:2]), GREEN)))
        self.L(4, show(tm, 2, 5), swap(b, hl(VGroup(*tm.lines[3:5]), YELLOW)))
        self.L(5, FadeOut(b), FadeIn(un, shift=UP * 0.2))


# ---------------------------------------------------------------- real world
class RealWorld(Sec):
    SID = "real_world"

    def body(self):
        t = title("Hybrids everywhere")
        rows = VGroup(
            box("Python list.sort: Timsort", 9.5, 0.85, YELLOW, size=21, sub="merge sort over natural runs + insertion sort for short runs"),
            box("C++ (libstdc++): std::sort = introsort", 9.5, 0.85, PURPLE, size=21, sub="quicksort, finished with insertion sort; std::stable_sort = merge sort"),
            box("Linux kernel sort(): heapsort", 9.5, 0.85, RED, size=21, sub="no recursion and no buffer: suits small kernel stacks"),
        ).arrange(DOWN, buff=0.25)
        lesson = chip("big-O picks the strategy for large n; insertion sort wins below a few dozen", GREEN, 20)
        fit(VGroup(rows, lesson).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.4)
        for k in range(3):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))
        self.L(4, FadeIn(lesson, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [
            ("insertion sort: sorted prefix; O(n^2), O(n) when sorted; stable; no buffer", YELLOW),
            ("swaps = inversions: 12 on our example", RED),
            ("merge sort: split, sort halves, merge; O(n log n) always; stable; needs a buffer", GREEN),
            ("stability: equal keys keep their order (sort_unstable does not)", BLUE),
            ("Rust's sort: run-adaptive merge sort + insertion sort for short slices", PURPLE),
        ]
        rows = VGroup(*[T("·  " + s, 21, c) for s, c in items]).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- next
class Next(Sec):
    SID = "next"

    def body(self):
        kick = T("NEXT IN THIS TRACK  ·  DSA 07", 20, BLUE, weight="BOLD")
        big = T("Sorting II", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        ch = VGroup(*[chip(s, c, 22) for s, c in (("quicksort", YELLOW), ("bad pivots", RED), ("heapsort", GREEN), ("introsort", PURPLE))]).arrange(RIGHT, buff=0.3)
        demo = T("replayed from a real trace, benchmarked against std", 24, YELLOW)
        page = T("code, commands and real output: on the course page", 22, GREEN)
        fit(VGroup(card, ch, demo, page).arrange(DOWN, buff=0.5), top=3.2)
        self.L(0, FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ch], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(demo, shift=UP * 0.2))
        self.L(3, FadeIn(page, shift=UP * 0.2))
        self.L(4, 0.3)
