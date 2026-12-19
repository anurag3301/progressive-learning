"""dsa07 scenes. Every array animation replays a trace printed by demo/sort2.rs
(demo/out/quick.txt, quick_sorted.txt, med3_sorted.txt, heap.txt); terminal panels are
copied from demo/out.txt and demo/out/*.txt. Run on a small VPS (Ubuntu 24.04,
rustc 1.75, Xeon E5-2680 v4).
Sources checked: rust 1.75.0 library/core/src/slice/{mod.rs,sort.rs}; libstdc++ GCC 13.3
bits/stl_algo.h (__sort: __introsort_loop with std::__lg(n) * 2, _S_threshold = 16,
__partial_sort as the fallback, median of first+1, mid, last-1); Linux v6.8 lib/sort.c
("A fast, small, non-recursive O(n log n) sort", sort_r "does a heapsort"); Go 1.21
sort/sort.go (Sort calls pdqsort). Musser 1997 for introsort is from memory."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, ManimColor, Transform, VGroup, Write, interpolate_color,
)

from algo import Array, chunks, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
TOP, BOT = 2.55, -2.5
EX = [5, 2, 9, 1, 7, 3, 8, 6]
HEAP = [9, 7, 8, 6, 2, 3, 5, 1]      # EX after the build phase (demo/out/heap.txt)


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
    return Path("demo", name).read_text(encoding="utf-8").splitlines()


def apply(values, ops):
    v = list(values)
    for o in ops:
        if o["op"] == "swap":
            v[o["i"]], v[o["j"]] = v[o["j"]], v[o["i"]]
    return v


def by_note(ops):
    """Trace -> [(note text, ops after it, up to the next note)]."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append((o["text"], []))
        else:
            segs[-1][1].append(o)
    return segs


def paint(arr, k, color):
    """Colour slot k at once (state carried over from an earlier scene)."""
    fill = interpolate_color(ManimColor(PANEL), ManimColor(color), 0.35)
    shapes = [arr.item_at(k)[0]] + ([arr.node_at(k)[0]] if arr.tree else [])
    for s in shapes:
        s.set_stroke(color)
        s.set_fill(fill, 1)


def legend():
    return VGroup(chip("yellow = compare", YELLOW, 18), chip("red = swap", RED, 18),
                  chip("purple = pivot", PURPLE, 18), chip("green = final place", GREEN, 18)).arrange(RIGHT, buff=0.2)


def no_notes(ops):
    return [o for o in ops if o["op"] != "note"]


QUICK = by_note(load_trace("demo/out/quick.txt"))        # 5 partitions
Q_SORTED = no_notes(load_trace("demo/out/quick_sorted.txt"))
M_SORTED = no_notes(load_trace("demo/out/med3_sorted.txt"))
HEAP_T = by_note(load_trace("demo/out/heap.txt"))       # build, pop
BUILD, POP = HEAP_T[0][1], HEAP_T[1][1]
assert apply(EX, BUILD) == HEAP and len(POP) == 39
CNT = out_lines("out/count.txt")
TIME = out_lines("out/time.txt")
STAB = out_lines("out/stable.txt")


def captions(values, segs):
    """'partition [lo..hi)' notes -> caption text with the pivot value (last element)."""
    out, v = [], list(values)
    for text, ops in segs:
        lo, hi = map(int, re.findall(r"\d+", text))
        out.append(f"{text}\npivot = {v[hi - 1]}")
        v = apply(v, ops)
    return out


QCAP = captions(EX, QUICK)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES & ALGORITHMS  ·  07", 20, BLUE, weight="BOLD")
        big = T("Sorting II", 64, weight="BOLD")
        sub = T("quicksort, heapsort and introsort", 30, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        three = VGroup(chip("quicksort: fast on average", YELLOW, 21), chip("heapsort: a guarantee", GREEN, 21),
                       chip("introsort: both", PURPLE, 21)).arrange(RIGHT, buff=0.3)
        three.next_to(bar, DOWN, buff=0.35)
        t1 = VGroup(*[chip(s, BLUE, 19) for s in ("Rust, from scratch", "replayed traces", "counted comparisons")]).arrange(RIGHT, buff=0.25)
        t1.next_to(three, DOWN, buff=0.3)
        t2 = VGroup(chip("sorted input", RED, 19), chip("all keys equal", RED, 19)).arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        t3 = chip("Rust 1.75 source: sort_unstable", PURPLE, 19).next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  rustc 1.75  ·  std only  ·  all output is real", 20, GREEN).next_to(t3, DOWN, buff=0.3)
        fit(VGroup(card, bar, three, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], FadeIn(sub), GrowFromEdge(bar, LEFT))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in three], lag_ratio=0.5, run_time=2.0))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.0))
        self.L(4, FadeIn(t3, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- where we are
class WhereWeAre(Sec):
    SID = "where_we_are"

    def body(self):
        t = title("Where we left off", "DSA 06: insertion sort and merge sort")
        ins = box("insertion sort", 5.6, 1.3, YELLOW, size=24, sub="tiny or nearly sorted: fast; else O(n^2)")
        mer = box("merge sort", 5.6, 1.3, GREEN, size=24, sub="O(n log n) always; needs an n-sized buffer")
        row = VGroup(ins, mer).arrange(RIGHT, buff=0.5)
        q = box("O(n log n), in place, no buffer?", 9.0, 0.9, BLUE, size=26)
        ans = VGroup(chip("quicksort: on average", YELLOW, 20), chip("heapsort: always", GREEN, 20)).arrange(RIGHT, buff=0.4)
        lg = legend()
        fit(VGroup(row, q, ans, lg).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(ins, shift=UP * 0.2))
        self.L(1, FadeIn(mer, shift=UP * 0.2))
        self.L(2, FadeIn(q, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ans], lag_ratio=0.4, run_time=1.2))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in lg], lag_ratio=0.3, run_time=1.6))


# ---------------------------------------------------------------- quicksort idea
class QuickIdea(Sec):
    SID = "quick_idea"

    def body(self):
        t = title("Quicksort: partition, then recurse")
        before = VGroup(*[box(str(v), 0.75, 0.75, PURPLE if v == 6 else BLUE, size=24) for v in EX]).arrange(RIGHT, buff=0.08)
        lab_b = T("pick a pivot (here: the last element, 6)", 20, PURPLE)
        small = VGroup(*[box(str(v), 0.75, 0.75, YELLOW, size=24) for v in (5, 2, 1, 3)]).arrange(RIGHT, buff=0.08)
        piv = box("6", 0.75, 0.75, GREEN, size=24)
        large = VGroup(*[box(str(v), 0.75, 0.75, RED, size=24) for v in (9, 8, 7)]).arrange(RIGHT, buff=0.08)
        after = VGroup(small, piv, large).arrange(RIGHT, buff=0.35)
        ls = T("< 6", 20, YELLOW).next_to(small, DOWN, buff=0.15)
        lp = T("final place", 20, GREEN).next_to(piv, DOWN, buff=0.15)
        ll = T(">= 6", 20, RED).next_to(large, DOWN, buff=0.15)
        rec = T("sort left part, sort right part (recursively); no merge step", 22, FG)
        cmpb = VGroup(chip("merge sort: split blindly, work when merging", GREEN, 19),
                      chip("quicksort: work first, split where the pivot lands", YELLOW, 19)).arrange(DOWN, buff=0.15)
        catch = chip("the split is only as good as the pivot", RED, 21)
        g = VGroup(VGroup(before, lab_b).arrange(DOWN, buff=0.15), VGroup(after, VGroup(ls, lp, ll)), rec, cmpb, catch).arrange(DOWN, buff=0.3)
        fit(g)
        ls.next_to(small, DOWN, buff=0.12)
        lp.next_to(piv, DOWN, buff=0.12)
        ll.next_to(large, DOWN, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(before))
        self.L(1, FadeIn(lab_b), FadeIn(after, shift=DOWN * 0.2), FadeIn(ls), FadeIn(ll))
        self.L(2, FadeIn(lp), Indicate(piv, color=GREEN))
        self.L(3, FadeIn(rec, shift=UP * 0.2))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cmpb], lag_ratio=0.5, run_time=1.4))
        self.L(5, FadeIn(catch, shift=UP * 0.2))


# ---------------------------------------------------------------- Lomuto code
PART_SRC = ["fn partition<T: Copy, F: Fn(&T, &T) -> bool>(a: &mut [T], lo: usize, hi: usize, less: &F, ...) -> usize {",
            "    let p = hi - 1;                    // the pivot: last element",
            "    let mut i = lo;                    // end of the small part",
            "    for j in lo..p {",
            "        if less(&a[j], &a[p]) {        // a[lo..i) < pivot <= a[i..j)",
            "            a.swap(i, j);",
            "            i += 1;",
            "        }",
            "    }",
            "    a.swap(i, p);                      // pivot between the parts",
            "    i",
            "}"]
QS_SRC = ["let m = partition(a, lo, hi, less, tr, st);",
          "quicksort(a, lo, m, rule, less, tr, st, depth + 1);",
          "quicksort(a, m + 1, hi, rule, less, tr, st, depth + 1);"]


class LomutoCode(Sec):
    SID = "lomuto_code"

    def body(self):
        t = title("Lomuto partition in Rust")
        c = rs(PART_SRC, 18, head="demo/sort2.rs, partition (excerpt: trace calls, counters and an i != j check left out)")
        r = rs(QS_SRC, 18, head="demo/sort2.rs, quicksort (excerpt)")
        fit(VGroup(c, r).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1], PURPLE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]))))
        self.L(3, swap(b, hl(VGroup(*c.lines[4:7]), RED)))
        self.L(4, swap(b, hl(c.lines[4], YELLOW)))
        self.L(5, swap(b, hl(VGroup(*c.lines[9:11]), GREEN)))
        self.L(6, FadeIn(r, shift=UP * 0.2), swap(b, hl(VGroup(*r.lines[0:3]), BLUE)))


# ---------------------------------------------------------------- quicksort runs
def quick_view(values):
    arr = Array(values, style="bars", width=8.0, height=2.2).move_to([-1.3, 0.55, 0])
    return arr


def qcap(k):
    return T(QCAP[k], 22, YELLOW, mono=True).move_to([4.9, 0.6, 0])


class QuickRunA(Sec):
    SID = "quick_run_a"

    def body(self):
        t = title("Quicksort, replayed", "from demo/out/quick.txt")
        arr = quick_view(EX)
        ops = QUICK[0][1]
        cuts = [0, 8, 14, 20, len(ops)]
        assert ops[7] == {"op": "ptr", "name": "i", "i": 2} and ops[-1]["tag"] == "done"
        cap = qcap(0)
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(cap))
        for k in range(4):
            self.L(k + 1, arr.replay(ops[cuts[k]:cuts[k + 1]], dur(self, k + 1) - 0.3))


class QuickRunB(Sec):
    SID = "quick_run_b"

    def body(self):
        t = title("Quicksort, replayed", "from demo/out/quick.txt")
        arr = quick_view(apply(EX, QUICK[0][1]))
        paint(arr, 4, GREEN)
        arr.pointer("i", 4)
        arr.pointer("j", 6, color=YELLOW)
        cap = qcap(0)
        self.add(t, arr, cap)
        for k in range(4):
            self.L(k, [arr.replay(QUICK[k + 1][1], dur(self, k) - 0.3), Transform(cap, qcap(k + 1), run_time=0.4)])
        res = T("14 comparisons, 8 swaps, recursion depth 3", 24, GREEN).move_to(t[1])
        self.L(4, FadeOut(cap), FadeOut(arr.ptrs["i"]), FadeOut(arr.ptrs["j"]), FadeOut(t[1]), FadeIn(res))


# ---------------------------------------------------------------- quicksort cost
class QuickCost(Sec):
    SID = "quick_cost"

    def body(self):
        t = title("Why quicksort is fast: the recursion tree")
        lv = [[("5 2 9 1 7 3 8 6", "6")], [("5 2 1 3", "3"), ("9 8 7", "7")], [("2 1", "1"), ("5", None), ("8 9", "9")]]
        rows = VGroup()
        for level in lv:
            rows.add(VGroup(*[chip(s + (f"  | p={p}" if p else ""), BLUE, 18) for s, p in level]).arrange(RIGHT, buff=0.4))
        rows.arrange(DOWN, buff=0.3)
        per = VGroup(*[T("<= n comparisons", 18, DIM).next_to(r, RIGHT, buff=0.4) for r in rows])
        tree = VGroup(rows, per)
        f1 = chip("halves: log2(n) levels x n = n log n", GREEN, 20)
        f2 = chip("1/4 : 3/4 splits: depth still proportional to log n", YELLOW, 20)
        tm = term(["$ ./sort2 count     # shortened", CNT[0], CNT[1], CNT[2]], 18, head=ENV)
        f3 = chip("145792 vs n log2 n = 132877: about 10% above", GREEN, 20)
        fit(VGroup(tree, VGroup(f1, f2).arrange(RIGHT, buff=0.3), tm, f3).arrange(DOWN, buff=0.3))
        for r, p in zip(rows, per):
            p.next_to(r, RIGHT, buff=0.4)
        reveal(tm, 0)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(r, shift=DOWN * 0.2) for r in rows], lag_ratio=0.4, run_time=1.5))
        self.L(1, LaggedStart(*[FadeIn(p) for p in per], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(f1, shift=UP * 0.2))
        self.L(3, FadeIn(f2, shift=UP * 0.2))
        b = hl(tm.lines[3], GREEN)
        self.L(4, FadeIn(tm), show(tm, 0, 4), Create(b))
        self.L(5, FadeIn(f3, shift=UP * 0.2))


# ---------------------------------------------------------------- bad pivot
class BadPivot(Sec):
    SID = "bad_pivot"

    def body(self):
        t = title("Sorted input: the bad pivot", "demo/out/quick_sorted.txt  ·  demo/out/med3_sorted.txt")
        S = [1, 2, 3, 4, 5, 6, 7, 8]
        left = Array(S, style="bars", width=5.6, height=1.9).move_to([-3.4, 0.45, 0])
        right = Array(S, style="bars", width=5.6, height=1.9).move_to([3.4, 0.45, 0])
        ll = T("pivot = last element", 22, RED).next_to(left, UP, buff=0.12)
        lr = T("pivot = median of 3", 22, GREEN).next_to(right, UP, buff=0.12)
        cl = chip("28 comparisons, depth 7", RED, 20).move_to([-3.4, -2.1, 0])
        cr = chip("22 comparisons, depth 3", GREEN, 20).move_to([3.4, -2.1, 0])
        pl, pr = chunks(Q_SORTED, 3), chunks(M_SORTED, 3)
        self.add(t)
        self.L(0, FadeIn(left), FadeIn(right))
        self.L(1, FadeIn(ll, shift=DOWN * 0.2), FadeIn(lr, shift=DOWN * 0.2))
        for k in range(3):
            d = dur(self, k + 2) - 0.3
            extra = [FadeIn(cl)] if k == 2 else []
            self.L(k + 2, [left.replay(pl[k], d), right.replay(pr[k], d)] + extra)
        self.L(5, FadeIn(cr), Indicate(lr, color=GREEN))


# ---------------------------------------------------------------- bad cost
class BadCost(Sec):
    SID = "bad_cost"

    def body(self):
        t = title("Bad pivots at n = 10000")
        tm = term(["$ ./sort2 count     # shortened"] + CNT[0:6], 20, head=ENV)
        f1 = chip("n^2 / 2 = 50 million", RED, 20)
        f2 = chip("depth = stack space: millions of elements -> stack overflow", RED, 20)
        f3 = chip("real data is often nearly sorted: the last-element rule is a trap", YELLOW, 20)
        fit(VGroup(tm, VGroup(f1, f2).arrange(RIGHT, buff=0.3), f3).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 3))
        b = hl(tm.lines[4], RED)
        self.L(1, show(tm, 3, 5), Create(b))
        self.L(2, show(tm, 5, 6), swap(b, hl(VGroup(*tm.lines[4:6]), RED)), FadeIn(f1))
        self.L(3, Indicate(tm.lines[4], color=YELLOW), FadeIn(f2))
        self.L(4, swap(b, hl(VGroup(*tm.lines[4:6]), GREEN)))
        self.L(5, FadeOut(b), FadeIn(f3, shift=UP * 0.2))


# ---------------------------------------------------------------- equal keys
class EqualKeys(Sec):
    SID = "equal_keys"

    def body(self):
        t = title("All keys equal: quadratic again")
        tm = term(["$ ./sort2 count     # shortened", CNT[1], CNT[5]], 20, head=ENV)
        eq = VGroup(*[box("7", 0.65, 0.65, BLUE, size=22) for _ in range(7)] + [box("7", 0.65, 0.65, PURPLE, size=22)]).arrange(RIGHT, buff=0.06)
        why = T("Lomuto: a[j] < pivot is never true -> everything stays right of i", 20, YELLOW)
        f1 = box("Hoare partition", 5.8, 1.1, GREEN, size=22, sub="scan from both ends, stop on equal keys: even split")
        f2 = box("three-way partition", 5.8, 1.1, GREEN, size=22, sub="< pivot | == pivot (final) | > pivot")
        fixes = VGroup(f1, f2).arrange(RIGHT, buff=0.4)
        adv = chip("any fixed pivot rule has an adversarial input: a guarantee needs something else", RED, 19)
        fit(VGroup(tm, VGroup(eq, why).arrange(DOWN, buff=0.2), fixes, adv).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(tm), Create(b := hl(tm.lines[2], RED)))
        self.L(1, FadeIn(eq))
        self.L(2, FadeIn(why, shift=UP * 0.2), Indicate(eq[-1], color=PURPLE))
        self.L(3, FadeIn(f1, shift=UP * 0.2))
        self.L(4, FadeIn(f2, shift=UP * 0.2))
        self.L(5, FadeIn(adv, shift=UP * 0.2))


# ---------------------------------------------------------------- heap idea
def heap_view(values):
    arr = Array(values, style="cells", width=8.0, tree=True, tree_height=2.3)
    arr.shift(UP * (2.75 - arr.get_top()[1]))
    return arr


class HeapIdea(Sec):
    SID = "heap_idea"

    def body(self):
        t = title("The binary max-heap")
        arr = heap_view(HEAP)
        arr.shift(LEFT * 2.2)
        f1 = chip("children of i: 2i+1, 2i+2", BLUE, 20)
        f2 = chip("parent of i: (i-1)/2", BLUE, 20)
        f3 = chip("parent >= children: max at slot 0", GREEN, 20)
        f4 = chip("log2(n) levels", YELLOW, 20)
        side = VGroup(f1, f2, f3, f4).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([4.6, 0.8, 0])
        note = T("a complete binary tree in a plain array: no pointers", 22, FG).move_to([-2.2, -1.95, 0])
        self.add(t)
        self.L(0, FadeIn(arr.tree))
        self.L(1, FadeIn(arr.items), FadeIn(arr.idx), FadeIn(note))
        kids = VGroup(arr.node_at(3), arr.node_at(4), arr.item_at(3), arr.item_at(4))
        self.L(2, FadeIn(f1), FadeIn(f2), Indicate(VGroup(arr.node_at(1), arr.item_at(1)), color=YELLOW), Indicate(kids, color=BLUE))
        self.L(3, FadeIn(f3), Indicate(VGroup(arr.node_at(0), arr.item_at(0)), color=GREEN))
        self.L(4, FadeIn(f4))


# ---------------------------------------------------------------- heap code
SIFT_SRC = ["fn sift_down<T: Copy, F: Fn(&T, &T) -> bool>(a: &mut [T], mut root: usize, end: usize, less: &F, ...) {",
            "    loop {",
            "        let mut child = 2 * root + 1;",
            "        if child >= end { break; }",
            "        if child + 1 < end && less(&a[child], &a[child + 1]) {",
            "            child += 1; // the bigger child",
            "        }",
            "        if !less(&a[root], &a[child]) {",
            "            break; // parent >= both children: heap property holds",
            "        }",
            "        a.swap(root, child);",
            "        root = child;",
            "    }",
            "}"]
HS_SRC = ["for root in (0..n / 2).rev() { sift_down(a, root, n, less, tr, st); }",
          "for end in (1..n).rev() {",
          "    a.swap(0, end); // the max goes to its final slot",
          "    sift_down(a, 0, end, less, tr, st);",
          "}"]


class HeapCode(Sec):
    SID = "heap_code"

    def body(self):
        t = title("Sift down and heapsort in Rust")
        c = rs(SIFT_SRC, 17, head="demo/sort2.rs, sift_down (excerpt: trace calls and counters left out, condensed)")
        h = rs(HS_SRC, 17, head="demo/sort2.rs, heapsort (excerpt)")
        fit(VGroup(c, h).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[2:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:7]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[7:10]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[10:12]), RED)))
        self.L(5, FadeIn(h, shift=UP * 0.2), swap(b, hl(h.lines[0], PURPLE)))
        self.L(6, swap(b, hl(VGroup(*h.lines[1:5]), GREEN)))


# ---------------------------------------------------------------- heap runs
def hcap(text, color=YELLOW):
    return T(text, 22, color).move_to([0, -1.95, 0])


class HeapBuild(Sec):
    SID = "heap_build"

    def body(self):
        t = title("Heapsort, replayed: build the heap", )
        arr = heap_view(EX)
        cap = hcap("build a max-heap: sift down slots 3, 2, 1, 0")
        cuts = [0, 2, 7, 13]
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(cap))
        for k in range(3):
            self.L(k + 1, arr.replay(BUILD[cuts[k]:cuts[k + 1]], dur(self, k + 1) - 0.3))
        res = hcap("max-heap: 9 7 8 6 2 3 5 1", GREEN)
        self.L(4, Transform(cap, res), Indicate(VGroup(arr.node_at(0), arr.item_at(0)), color=GREEN))


class HeapPopA(Sec):
    SID = "heap_pop_a"

    def body(self):
        t = title("Heapsort, replayed: pop the max")
        arr = heap_view(HEAP)
        cap = hcap("swap the root to the end, shrink the heap, sift down")
        cuts = [0, 2, 8, 16, 23]
        self.add(t, arr)
        self.L(0, [FadeIn(cap), arr.replay(POP[cuts[0]:cuts[1]], dur(self, 0) - 0.3)])
        for k in range(1, 4):
            self.L(k, arr.replay(POP[cuts[k]:cuts[k + 1]], dur(self, k) - 0.3))


class HeapPopB(Sec):
    SID = "heap_pop_b"

    def body(self):
        t = title("Heapsort, replayed: pop the max")
        arr = heap_view(apply(HEAP, POP[:23]))
        for k in (5, 6, 7):
            paint(arr, k, GREEN)
        cap = hcap("swap the root to the end, shrink the heap, sift down")
        self.add(t, arr, cap)
        self.L(0, arr.replay(POP[23:33], dur(self, 0) - 0.3))
        self.L(1, arr.replay(POP[33:], dur(self, 1) - 0.3))
        res = hcap("26 comparisons, 18 swaps", GREEN)
        self.L(2, Transform(cap, res))
        cmpq = hcap("26 comparisons, 18 swaps  ·  quicksort on the same input: 14", YELLOW)
        self.L(3, Transform(cap, cmpq))
        g = hcap("worst case: n sift downs x about 2 log n comparisons = O(n log n), in place, no recursion", PURPLE)
        if g.width > 13:
            g.scale_to_fit_width(13)
        self.L(4, Transform(cap, g))


# ---------------------------------------------------------------- heap cost
class HeapCost(Sec):
    SID = "heap_cost"

    def body(self):
        t = title("What heapsort costs (n = 10000)")
        tm = term(["$ ./sort2 count     # shortened"] + CNT[0:6], 20, head=ENV)
        f1 = chip("60% more comparisons than quicksort on random input", YELLOW, 20)
        f2 = chip("sift down jumps i -> 2i: a new cache line almost every step", RED, 20)
        f3 = chip("quicksort scans left to right: caches and prefetchers like that", GREEN, 20)
        fit(VGroup(tm, f1, f2, f3).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 7))
        b = hl(VGroup(*tm.lines[3:6]), GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(tm.lines[6], GREEN)))
        self.L(3, swap(b, hl(tm.lines[3], YELLOW)), FadeIn(f1))
        self.L(4, FadeOut(b), FadeIn(f2, shift=UP * 0.2))
        self.L(5, FadeIn(f3, shift=UP * 0.2))


# ---------------------------------------------------------------- introsort
class Introsort(Sec):
    SID = "introsort"

    def body(self):
        t = title("Introsort: quicksort with a safety net")
        q = box("quicksort", 3.4, 1.0, YELLOW, size=24, sub="count the depth")
        h = box("heapsort", 3.4, 1.0, GREEN, size=24, sub="depth > ~2 log2(n)")
        i = box("insertion sort", 3.4, 1.0, BLUE, size=24, sub="ranges <= 16, one pass")
        flow = VGroup(q, h, i).arrange(RIGHT, buff=1.0)
        who = T("David Musser, 1997", 20, DIM)
        tm = term(["$ ./sort2 count     # shortened"] + CNT[7:12], 19, head=ENV)
        own = chip("ours keeps the bad last-element pivot, on purpose", RED, 19)
        fit(VGroup(VGroup(flow, who).arrange(DOWN, buff=0.15), own, tm).arrange(DOWN, buff=0.3))
        a1, a2 = arrow(q, h), arrow(h, i)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(q), FadeIn(h), FadeIn(i))
        self.L(1, FadeIn(who), Indicate(q, color=YELLOW))
        self.L(2, Create(a1), Indicate(h, color=GREEN))
        self.L(3, Create(a2), Indicate(i, color=BLUE))
        self.L(4, FadeIn(own, shift=UP * 0.2))
        b = hl(tm.lines[3], GREEN)
        self.L(5, FadeIn(tm), show(tm, 0, 6), Create(b))
        self.L(6, swap(b, hl(tm.lines[5], GREEN)))


# ---------------------------------------------------------------- timing
class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Wall-clock time", "random i64 values, measured on a small VPS")
        tm = term(["$ NO_TRACE=1 ./sort2 time"] + TIME, 20, head=ENV)
        note = chip("sort_unstable: over 3x faster than our introsort on random input", BLUE, 20)
        fit(VGroup(tm, note).arrange(DOWN, buff=0.4))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        b = hl(tm.lines[3], YELLOW)
        self.L(1, show(tm, 2, 4), Create(b))
        self.L(2, Indicate(tm.lines[3], color=GREEN))
        self.L(3, FadeIn(note, shift=UP * 0.2))
        self.L(4, show(tm, 4, 5), swap(b, hl(tm.lines[4], GREEN)))
        self.L(5, show(tm, 5, 6), swap(b, hl(tm.lines[5], RED)))


# ---------------------------------------------------------------- std sort_unstable
DOC = ["The current algorithm is based on pattern-defeating quicksort by Orson Peters,",
       "which combines the fast average case of randomized quicksort with the fast",
       "worst case of heapsort, while achieving linear time on slices with certain",
       "patterns."]
FACTS = [("len <= MAX_INSERTION = 20: insertion sort", BLUE),
         ("limit = floor(log2 len) + 1 unbalanced partitions, then heapsort", GREEN),
         ("pivot: median of 3; from 50 elements a median of medians; partition_equal for duplicates", YELLOW),
         ("break_patterns after a bad split; partition_in_blocks, BLOCK = 128, branch-free", PURPLE)]


class StdUnstable(Sec):
    SID = "std_unstable"

    def body(self):
        t = title("What Rust's sort_unstable does (1.75)")
        doc = code(DOC, 18, head="rust 1.75.0 library/core/src/slice/mod.rs, doc of sort_unstable (quoted)", language="text")
        facts = VGroup(*[T("·  " + s, 18, c) for s, c in FACTS]).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        hd = T("library/core/src/slice/sort.rs (1.75.0)", 16, DIM, mono=True)
        fb = VGroup(hd, facts).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        tm = term(["$ ./sort2 count     # shortened", CNT[7], CNT[9], CNT[11]], 17, head=ENV)
        fit(VGroup(doc, fb, tm).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        b = hl(doc.lines[0])
        self.L(0, FadeIn(doc, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*doc.lines[1:3]))))
        self.L(2, FadeOut(b), FadeIn(hd), FadeIn(facts[0], shift=RIGHT * 0.2))
        self.L(3, FadeIn(facts[1], shift=RIGHT * 0.2))
        self.L(4, FadeIn(facts[2], shift=RIGHT * 0.2))
        self.L(5, FadeIn(facts[3], shift=RIGHT * 0.2))
        self.L(6, FadeIn(tm), show(tm, 0, 4), Create(hl(VGroup(*tm.lines[2:4]), GREEN)))


# ---------------------------------------------------------------- stability
class Stability(Sec):
    SID = "stability"

    def body(self):
        t = title("None of them is stable")
        tm = term(["$ ./sort2 stable"] + STAB, 22, head=ENV)
        why = chip("long-distance swaps jump over equal keys: fast, in place, unstable", YELLOW, 20)
        use = chip("order among equal keys matters? use sort (a stable merge sort)", GREEN, 20)
        fit(VGroup(tm, why, use).arrange(DOWN, buff=0.35))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        b = hl(tm.lines[1], DIM)
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 4), swap(b, VGroup(hl(tm.lines[2], RED), hl(tm.lines[3], RED))))
        self.L(3, FadeIn(why, shift=UP * 0.2))
        self.L(4, FadeIn(use, shift=UP * 0.2))


# ---------------------------------------------------------------- real world
class RealWorld(Sec):
    SID = "real_world"

    def body(self):
        t = title("This design is everywhere")
        rows = VGroup(
            box("C++ (libstdc++, GCC 13): std::sort = introsort", 10.5, 0.95, PURPLE, size=21,
                sub="median-of-3 quicksort, depth limit 2 log2(n), heapsort fallback, final insertion sort (16)"),
            box("Rust sort_unstable, Go 1.21 sort.Sort: pdqsort", 10.5, 0.95, YELLOW, size=21,
                sub="introsort plus pattern detection"),
            box("Linux kernel sort(): heapsort", 10.5, 0.95, RED, size=21,
                sub="lib/sort.c: \"non-recursive O(n log n)\", no allocation: suits small kernel stacks"),
        ).arrange(DOWN, buff=0.25)
        nxt = chip("the heap is a data structure in its own right: next video", GREEN, 20)
        fit(VGroup(rows, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.4)
        for k in range(3):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))
        self.L(4, FadeIn(nxt, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [
            ("quicksort: partition around a pivot, recurse; O(n log n) average, in place, fast", YELLOW),
            ("bad pivots: sorted + last element, or equal keys + strict <: O(n^2)", RED),
            ("heapsort: build a max-heap, pop the max n times; O(n log n) always, slower", GREEN),
            ("introsort: quicksort, heapsort when too deep, insertion sort for small ranges", PURPLE),
            ("sort_unstable = pdqsort: spots sorted runs and equal keys; none of these is stable", BLUE),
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
        kick = T("NEXT IN THIS TRACK  ·  DSA 08", 20, BLUE, weight="BOLD")
        big = T("Binary heaps and priority queues", 52, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        main = T("today a tool inside a sort; next time the main character", 24, DIM)
        ch = VGroup(*[chip(s, c, 22) for s, c in (("sift up / sift down", YELLOW), ("heapify in O(n)", GREEN),
                                                   ("BinaryHeap", PURPLE), ("top k", RED))]).arrange(RIGHT, buff=0.3)
        page = T("code, commands and real output: on the course page", 22, GREEN)
        fit(VGroup(card, main, ch, page).arrange(DOWN, buff=0.5), top=3.2)
        self.L(0, FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0))
        self.L(1, FadeIn(main, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ch], lag_ratio=0.3, run_time=1.2))
        self.L(3, FadeIn(page, shift=UP * 0.2))
        self.L(4, 0.3)
