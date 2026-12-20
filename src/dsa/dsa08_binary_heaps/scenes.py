"""dsa08 scenes. Every array animation replays a trace printed by demo/heap.rs
(demo/out/push.txt, heapify.txt, pop.txt, topk.txt); terminal panels are copied from
demo/out.txt and demo/out/*.txt. Run on a small VPS (Ubuntu 24.04, rustc 1.75,
Xeon E5-2680 v4).
Sources checked: rust 1.75.0 library/alloc/src/collections/binary_heap/mod.rs (see the
script.py header). Real-world uses are from memory and hedged in wording: libuv keeps
timers in a binary min-heap (src/heap-inl.h); Linux hrtimers use a timerqueue on a
red-black tree (lib/timerqueue.c); C++ std::priority_queue is specified over
push_heap/pop_heap; Python heapq is a min-heap on a list. Floyd 1964 (CACM Algorithm 245,
Treesort 3) is from memory."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, ManimColor, Transform, VGroup, Write, interpolate_color,
)

from algo import Array, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
TOP, BOT = 2.55, -2.5
EX = [5, 2, 9, 1, 7, 3, 8, 6]
HEAP = [9, 7, 8, 6, 2, 3, 5, 1]      # EX after push-build and after heapify (demo/out)
STREAM = [42, 7, 93, 18, 64, 3, 77, 51, 29, 88, 12, 70]
TK0 = [7, 18, 93, 42]                # first 4 stream values as a min-heap (demo/out/topk.txt)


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
        elif o["op"] == "set":
            v[o["i"]] = o["v"]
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


def flat(segs):
    return [o for _, ops in segs for o in ops]


def paint(arr, k, color):
    """Colour slot k at once (state carried over, or 'not in the heap yet')."""
    fill = interpolate_color(ManimColor(PANEL), ManimColor(color), 0.35)
    shapes = [arr.item_at(k)[0]] + ([arr.node_at(k)[0]] if arr.tree else [])
    for s in shapes:
        s.set_stroke(color)
        s.set_fill(fill, 1)


def legend():
    return VGroup(chip("yellow = compare", YELLOW, 18), chip("red = swap", RED, 18),
                  chip("purple = write", PURPLE, 18), chip("green = final place", GREEN, 18)).arrange(RIGHT, buff=0.2)


PUSH = by_note(load_trace("demo/out/push.txt"))       # 8 pushes
HEAPIFY = by_note(load_trace("demo/out/heapify.txt")) # slots 3, 2, 1, 0
POP = by_note(load_trace("demo/out/pop.txt"))         # 3 pops
TOPK = by_note(load_trace("demo/out/topk.txt"))       # next: 64 3 77 51 29 88 12 70
assert apply(EX, flat(PUSH)) == HEAP and apply(EX, flat(HEAPIFY)) == HEAP
assert len(PUSH) == 8 and len(HEAPIFY) == 4 and len(POP) == 3 and len(TOPK) == 8
assert sorted(apply(TK0, flat(TOPK))) == [70, 77, 88, 93]
CNT = out_lines("out/count.txt")
TIME = out_lines("out/time.txt")
TASKS = out_lines("out/tasks.txt")


def heap_view(values, width=8.0, x=0.0, top=2.75, th=2.3):
    """top=2.3, th=2.0 leaves room for a title with a subtitle."""
    arr = Array(values, style="cells", width=width, tree=True, tree_height=th)
    arr.shift(UP * (top - arr.get_top()[1]) + RIGHT * x)
    return arr


def hcap(text, color=YELLOW, y=-1.95):
    t = T(text, 22, color).move_to([0, y, 0])
    if t.width > 13:
        t.scale_to_fit_width(13)
    return t


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES & ALGORITHMS  ·  08", 20, BLUE, weight="BOLD")
        big = T("Binary heaps", 64, weight="BOLD")
        sub = T("and priority queues", 30, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        pq = chip("priority queue: the most important item comes out first", YELLOW, 21).next_to(bar, DOWN, buff=0.35)
        t1 = VGroup(*[chip(s, BLUE, 19) for s in ("push: sift up", "pop: sift down", "heapify in O(n)", "replayed traces")]).arrange(RIGHT, buff=0.25)
        t1.next_to(pq, DOWN, buff=0.3)
        t2 = VGroup(chip("a million values, counted", GREEN, 19), chip("Rust 1.75 source: BinaryHeap", PURPLE, 19)).arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        t3 = chip("top k of a stream", RED, 19).next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  rustc 1.75  ·  std only  ·  all output is real", 20, GREEN).next_to(t3, DOWN, buff=0.3)
        fit(VGroup(card, bar, pq, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], FadeIn(sub), GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(pq, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.4))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.0))
        self.L(4, FadeIn(t3, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the problem
class PQ(Sec):
    SID = "pq"

    def body(self):
        t = title("The priority queue")
        ops = VGroup(chip("push(item)", BLUE, 22), chip("pop() -> highest priority", BLUE, 22),
                     chip("peek()", BLUE, 22)).arrange(RIGHT, buff=0.3)
        hdr = VGroup(T("structure", 22, DIM), T("push", 22, DIM), T("pop max", 22, DIM), T("peek", 22, DIM))
        rows = [("unsorted Vec", "O(1)", "O(n) scan", "O(n)", RED),
                ("sorted Vec", "O(n) shift", "O(1)", "O(1)", RED),
                ("binary heap", "O(log n)", "O(log n)", "O(1)", GREEN)]
        grid = VGroup()
        for name, a, b, c, col in rows:
            grid.add(VGroup(T(name, 24, col), T(a, 24, mono=True), T(b, 24, mono=True), T(c, 24, mono=True)))
        tab = VGroup(hdr, *grid)
        xs = [-4.0, -0.6, 2.2, 4.6]
        for r in tab:
            for m, x in zip(r, xs):
                m.move_to([x, 0, 0])
        tab.arrange(DOWN, buff=0.35)
        for r in tab:
            for m, x in zip(r, xs):
                m.set_x(x)
        note = T("partly sorted: just enough for both", 22, GREEN)
        fit(VGroup(ops, tab, note).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(ops[0], shift=UP * 0.2))
        self.L(1, FadeIn(ops[1], shift=UP * 0.2), FadeIn(ops[2], shift=UP * 0.2))
        self.L(2, FadeIn(hdr), FadeIn(grid[0], shift=UP * 0.2))
        self.L(3, FadeIn(grid[1], shift=UP * 0.2))
        self.L(4, FadeIn(grid[2], shift=UP * 0.2), FadeIn(note))


# ---------------------------------------------------------------- the shape
class Shape(Sec):
    SID = "shape"

    def body(self):
        t = title("A complete binary tree in an array")
        arr = heap_view(HEAP, x=-2.2)
        f1 = chip("children of i: 2i+1, 2i+2", BLUE, 20)
        f2 = chip("parent of i: (i-1)/2", BLUE, 20)
        f3 = chip("parent >= children: max at slot 0", GREEN, 20)
        f4 = chip("siblings: any order; not sorted", YELLOW, 20)
        side = VGroup(f1, f2, f3, f4).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([4.6, 0.8, 0])
        note = T("no pointers, no allocation per node", 22, FG).move_to([-2.2, -1.95, 0])
        self.add(t)
        self.L(0, FadeIn(arr.tree))
        self.L(1, FadeIn(arr.items), FadeIn(arr.idx), FadeIn(note))
        kids = VGroup(arr.node_at(3), arr.node_at(4), arr.item_at(3), arr.item_at(4))
        self.L(2, FadeIn(f1), FadeIn(f2), Indicate(VGroup(arr.node_at(1), arr.item_at(1)), color=YELLOW), Indicate(kids, color=BLUE))
        self.L(3, FadeIn(f3), Indicate(VGroup(arr.node_at(0), arr.item_at(0)), color=GREEN))
        self.L(4, FadeIn(f4), Indicate(VGroup(arr.node_at(1), arr.node_at(2)), color=YELLOW))


# ---------------------------------------------------------------- the struct
STRUCT_SRC = ["/// A max-heap over `less` (pass `|a, b| a > b` for a min-heap).",
              "/// a[0] is the root; the children of i are 2i+1 and 2i+2; the parent is (i-1)/2.",
              "struct Heap<T, F: Fn(&T, &T) -> bool> {",
              "    a: Vec<T>,",
              "    less: F,",
              "    st: Stats,",
              "}"]
LESS_SRC = ["let max = |a: &i64, b: &i64| a < b; // \"less\": a max-heap",
            "let min = |a: &i64, b: &i64| a > b; // in topk: a min-heap"]


class HeapStruct(Sec):
    SID = "heap_struct"

    def body(self):
        t = title("Our heap in Rust")
        c = rs(STRUCT_SRC, 19, head="demo/heap.rs (excerpt)")
        m = rs(LESS_SRC, 19, head="demo/heap.rs, main (excerpt)")
        helpers = VGroup(box("sift_up(i)", 4.6, 1.0, YELLOW, size=24, sub="repair one path upwards"),
                         box("sift_down(i, end)", 4.6, 1.0, YELLOW, size=24, sub="repair one path downwards")).arrange(RIGHT, buff=0.6)
        lg = legend()
        fit(VGroup(c, m, helpers, lg).arrange(DOWN, buff=0.3))
        self.add(t)
        b = hl(VGroup(*c.lines[3:5]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(m, shift=UP * 0.2), swap(b, hl(VGroup(*m.lines[0:2]), BLUE)))
        self.L(2, FadeOut(b), LaggedStart(*[FadeIn(h, shift=UP * 0.2) for h in helpers], lag_ratio=0.4, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in lg], lag_ratio=0.3, run_time=1.6))


# ---------------------------------------------------------------- sift up
SIFTUP_SRC = ["fn push(&mut self, v: T, tr: &Tracer) {",
              "    self.a.push(v);",
              "    let i = self.a.len() - 1;",
              "    self.sift_up(i, tr);",
              "}",
              "fn sift_up(&mut self, mut i: usize, tr: &Tracer) {",
              "    while i > 0 {",
              "        let p = (i - 1) / 2;",
              "        if !(self.less)(&self.a[p], &self.a[i]) {",
              "            break; // parent >= child: done",
              "        }",
              "        self.a.swap(i, p);",
              "        i = p;",
              "    }",
              "}"]


class SiftUpCode(Sec):
    SID = "sift_up_code"

    def body(self):
        t = title("push = append + sift up")
        c = rs(SIFTUP_SRC, 18, head="demo/heap.rs (excerpt: trace calls and counters left out)")
        n1 = chip("at most log2(n) levels", GREEN, 20)
        n2 = chip("half of all slots are leaves: most pushes stop early", BLUE, 20)
        notes = VGroup(n1, n2).arrange(RIGHT, buff=0.3)
        fit(VGroup(c, notes).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b := hl(c.lines[1])))
        self.L(1, swap(b, hl(c.lines[3])))
        self.L(2, swap(b, hl(VGroup(*c.lines[7:11]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[11:13]), RED)))
        self.L(4, swap(b, hl(c.lines[6], YELLOW)), FadeIn(n1))
        self.L(5, FadeIn(n2))


# ---------------------------------------------------------------- push runs
def push_cap(names):
    return hcap("   ".join(names))


class PushRunA(Sec):
    SID = "push_run_a"

    def body(self):
        t = title("push, replayed", "from demo/out/push.txt  ·  grey = not in the heap yet")
        arr = heap_view(EX, top=2.3, th=2.0)
        for k in range(8):
            paint(arr, k, DIM)
        cap = push_cap(["push 5, 2, 9, 1, 7, 3, 8, 6"])
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(cap))
        groups = [[0, 1], [2], [3], [4]]
        for k, g in enumerate(groups):
            ops = [o for i in g for o in PUSH[i][1]]
            new = push_cap([PUSH[i][0] for i in g])
            self.L(k + 1, [arr.replay(ops, dur(self, k + 1) - 0.3), Transform(cap, new, run_time=0.4)])


class PushRunB(Sec):
    SID = "push_run_b"

    def body(self):
        t = title("push, replayed", "from demo/out/push.txt  ·  grey = not in the heap yet")
        arr = heap_view(apply(EX, flat(PUSH[:5])), top=2.3, th=2.0)
        for k in (5, 6, 7):
            paint(arr, k, DIM)
        cap = push_cap([PUSH[4][0]])
        self.add(t, arr, cap)
        for k, i in enumerate((5, 6, 7)):
            self.L(k, [arr.replay(PUSH[i][1], dur(self, k) - 0.3), Transform(cap, push_cap([PUSH[i][0]]), run_time=0.4)])
        res = hcap("heap: 9 7 8 6 2 3 5 1   ·   10 comparisons, 4 swaps", GREEN)
        self.L(3, Transform(cap, res), Indicate(VGroup(arr.node_at(0), arr.item_at(0)), color=GREEN))
        self.L(4, Transform(cap, hcap("comparisons per push: 0 1 1 1 2 1 2 2", YELLOW)))


# ---------------------------------------------------------------- pop code
POP_SRC = ["fn pop(&mut self, tr: &Tracer) -> Option<T> {",
           "    let n = self.a.len();",
           "    if n == 0 { return None; }",
           "    self.a.swap(0, n - 1); // the max goes to the last slot...",
           "    let top = self.a.pop(); // ...and leaves the heap",
           "    self.sift_down(0, n - 1, tr);",
           "    top",
           "}",
           "fn sift_down(&mut self, mut i: usize, end: usize, tr: &Tracer) {",
           "    loop {",
           "        let mut c = 2 * i + 1;",
           "        if c >= end { break; }",
           "        if c + 1 < end && less(&a[c], &a[c + 1]) { c += 1; } // bigger child",
           "        if !less(&a[i], &a[c]) { break; } // parent >= both children",
           "        self.a.swap(i, c);",
           "        i = c;",
           "    }",
           "}"]


class PopCode(Sec):
    SID = "pop_code"

    def body(self):
        t = title("pop = swap root to the end + sift down")
        c = rs(POP_SRC, 17, head="demo/heap.rs (excerpt: trace calls and counters left out, sift_down condensed)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:5]), RED)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[5], YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[12:14]), YELLOW)))
        self.L(4, swap(b, hl(VGroup(*c.lines[14:16]), RED)))


# ---------------------------------------------------------------- pop run
class PopRun(Sec):
    SID = "pop_run"

    def body(self):
        t = title("pop, replayed", "from demo/out/pop.txt")
        arr = heap_view(HEAP, top=2.3, th=2.0)
        cap = hcap("pop the max three times")
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(cap))
        for k in range(3):
            self.L(k + 1, [arr.replay(POP[k][1], dur(self, k + 1) - 0.3),
                           Transform(cap, hcap(f"pop {k + 1}: {HEAP[0] - [0, 1, 2][k]} leaves"), run_time=0.4)])
        self.L(4, Transform(cap, hcap("returned 9, 8, 7   ·   21 comparisons, 9 swaps", GREEN)))
        self.L(5, Transform(cap, hcap("the element moved to the root came from the bottom: it sinks back down", YELLOW)))


# ---------------------------------------------------------------- heapify idea
HEAPIFY_SRC = ["/// Floyd's bottom-up build: sift down every parent, last one first. O(n).",
               "fn heapify(v: Vec<T>, less: F, tr: &Tracer) -> Self {",
               "    let mut h = Heap { a: v, less, st: Stats::default() };",
               "    let n = h.a.len();",
               "    for i in (0..n / 2).rev() {",
               "        h.sift_down(i, n, tr);",
               "    }",
               "    h",
               "}"]


class HeapifyIdea(Sec):
    SID = "heapify_idea"

    def body(self):
        t = title("Building a heap from n values")
        naive = chip("n pushes: up to log n each = O(n log n) worst case", RED, 20)
        floyd = chip("Floyd, 1964: fix it from the bottom up", GREEN, 20)
        c = rs(HEAPIFY_SRC, 18, head="demo/heap.rs (excerpt: trace call left out)")
        rows = VGroup(*[T(s, 20, col, mono=True) for s, col in (
            ("n/2 nodes  x  height 0", DIM), ("n/4 nodes  x  height 1", BLUE),
            ("n/8 nodes  x  height 2", BLUE), ("n/16 nodes x  height 3  ...", BLUE))]).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        total = chip("sum: about n swaps, at most 2n comparisons", GREEN, 20)
        right = VGroup(rows, total).arrange(DOWN, buff=0.25)
        fit(VGroup(VGroup(naive, floyd).arrange(DOWN, buff=0.2), c, right).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(naive, shift=UP * 0.2))
        self.L(2, FadeIn(floyd, shift=UP * 0.2))
        self.L(3, FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[4:7]), YELLOW)))
        self.L(4, FadeOut(b), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.4, run_time=2.0))
        self.L(5, FadeIn(total, shift=UP * 0.2))


# ---------------------------------------------------------------- heapify run
class HeapifyRun(Sec):
    SID = "heapify_run"

    def body(self):
        t = title("heapify, replayed", "from demo/out/heapify.txt")
        arr = heap_view(EX, top=2.3, th=2.0)
        cap = hcap("sift down slots 3, 2, 1, 0")
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(cap))
        self.L(1, [arr.replay(HEAPIFY[0][1], dur(self, 1) - 0.3), Transform(cap, hcap(HEAPIFY[0][0]), run_time=0.4)])
        self.L(2, [arr.replay(HEAPIFY[1][1] + HEAPIFY[2][1], dur(self, 2) - 0.3),
                   Transform(cap, hcap(HEAPIFY[1][0] + ",  " + HEAPIFY[2][0]), run_time=0.4)])
        self.L(3, [arr.replay(HEAPIFY[3][1], dur(self, 3) - 0.3), Transform(cap, hcap(HEAPIFY[3][0]), run_time=0.4)])
        self.L(4, Transform(cap, hcap("heap: 9 7 8 6 2 3 5 1   ·   9 comparisons (push-build: 10)", GREEN)))


# ---------------------------------------------------------------- build cost
class BuildCost(Sec):
    SID = "build_cost"

    def body(self):
        t = title("Building a heap: comparisons")
        tm = term(["$ ./heap count     # shortened"] + CNT[0:8], 20, head=ENV)
        f1 = chip("sorted input: every push climbs to the root = n log n", RED, 20)
        f2 = chip("all values up front? build in one go: BinaryHeap::from(vec)", GREEN, 20)
        fit(VGroup(tm, f1, f2).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 3))
        b = hl(VGroup(*tm.lines[3:4], *tm.lines[5:6], *tm.lines[7:8]), BLUE)
        self.L(1, show(tm, 3, 9), Create(b))
        self.L(2, swap(b, hl(tm.lines[8], RED)), FadeIn(f1))
        self.L(3, Indicate(tm.lines[8], color=RED))
        self.L(4, swap(b, hl(tm.lines[8], GREEN)))
        self.L(5, FadeIn(f2, shift=UP * 0.2))


# ---------------------------------------------------------------- bottom-up pop
BU_SRC = ["let mut i = 0;",
          "loop {",
          "    let mut c = 2 * i + 1;",
          "    if c >= end { break; }",
          "    if c + 1 < end && less(&a[c], &a[c + 1]) { c += 1; }",
          "    self.a.swap(i, c); // no parent check on the way down",
          "    i = c;",
          "}",
          "self.sift_up(i, &Tracer::off());"]


class BottomUp(Sec):
    SID = "bottom_up"

    def body(self):
        t = title("Popping bottom-up, like std")
        a = box("classic sift down", 5.4, 1.1, RED, size=22, sub="2 comparisons per level: children, then parent")
        b2 = box("sift_down_to_bottom + sift_up", 5.4, 1.1, GREEN, size=22, sub="1 comparison per level, then a short climb")
        row = VGroup(a, b2).arrange(RIGHT, buff=0.4)
        c = rs(BU_SRC, 18, head="demo/heap.rs, pop_bottom_up (excerpt)")
        tm = term(["$ ./heap count     # shortened"] + CNT[9:12], 19, head=ENV)
        fit(VGroup(row, c, tm).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        self.L(1, FadeIn(b2, shift=UP * 0.2))
        self.L(2, FadeIn(c, shift=UP * 0.2), Create(h := hl(VGroup(*c.lines[4:6]), YELLOW)))
        self.L(3, swap(h, hl(c.lines[8], GREEN)))
        self.L(4, FadeIn(tm), show(tm, 0, 4), swap(h, hl(tm.lines[3], GREEN)))
        self.L(5, Indicate(b2, color=GREEN))


# ---------------------------------------------------------------- std BinaryHeap
STD_DOC = ["This will be a max-heap.",
           "| [push]  | [pop]         | [peek]/[peek\\_mut] |",
           "| *O*(1)~ | *O*(log(*n*)) | *O*(1)             |",
           "Using a hole reduces the constant factor compared to using swaps,",
           "which involves twice as many moves.",
           "This conversion happens in-place, and has *O*(*n*) time complexity."]


class StdHeap(Sec):
    SID = "std_heap"

    def body(self):
        t = title("Rust's BinaryHeap (1.75)")
        doc = code(STD_DOC, 19, head="rust 1.75.0 library/alloc/src/collections/binary_heap/mod.rs (quoted lines)", language="text")
        f1 = chip("push O(1) is expected: sorted pushes still climb to the root", YELLOW, 19)
        f2 = chip("sift_up: lift the item out, move parents into the hole, write once", BLUE, 19)
        f3 = chip("From<Vec>: rebuild = sift_down from len/2 back to 0 (our heapify)", GREEN, 19)
        fit(VGroup(doc, f1, f2, f3).arrange(DOWN, buff=0.25))
        reveal(doc, 0)
        self.add(t)
        self.L(0, FadeIn(doc))
        self.L(1, show(doc, 0, 3))
        self.L(2, FadeIn(f1, shift=UP * 0.2))
        self.L(3, show(doc, 3, 5), FadeIn(f2, shift=UP * 0.2))
        self.L(4, show(doc, 5, 6), FadeIn(f3, shift=UP * 0.2))


class StdApi(Sec):
    SID = "std_api"

    def body(self):
        t = title("peek_mut, into_sorted_vec, Reverse")
        rows = VGroup(
            box("peek_mut()", 10.5, 1.0, YELLOW, size=24, sub="PeekMut: on drop, sift the root down again"),
            box("*heap.peek_mut().unwrap() = new_top", 10.5, 1.0, GREEN, size=22, sub="replace the top: one sift down, not pop + push"),
            box("into_sorted_vec()", 10.5, 1.0, BLUE, size=24, sub="in-place heapsort: swap root to the end, shrink, sift down"),
            box("BinaryHeap<Reverse<T>>", 10.5, 1.0, PURPLE, size=24, sub="a min-heap (or implement Ord yourself)"),
        ).arrange(DOWN, buff=0.25)
        fit(rows)
        self.add(t)
        for k in range(4):
            self.L(k, FadeIn(rows[k], shift=UP * 0.2))


# ---------------------------------------------------------------- ties
class Ties(Sec):
    SID = "ties"

    def body(self):
        t = title("A task queue with BinaryHeap", "demo/heap.rs, mode tasks")
        jobs = VGroup(*[chip(f"{p}:{n}", [DIM, BLUE, YELLOW, RED][p], 18) for p, n in
                        ((1, "backup"), (3, "page fault"), (2, "render"), (3, "keypress"), (1, "logrotate"), (2, "upload"))]).arrange(RIGHT, buff=0.15)
        lab = T("pushed in this order (priority:name)", 18, DIM)
        tm = term(["$ ./heap tasks"] + TASKS[0:4], 19, head=ENV)
        stab = chip("a heap is not stable: it forgets insertion order", RED, 20)
        fixc = chip("push (priority, Reverse(seq), job): FIFO among equals", GREEN, 20)
        fit(VGroup(VGroup(jobs, lab).arrange(DOWN, buff=0.1), tm, stab, fixc).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(jobs), FadeIn(lab))
        self.L(1, FadeIn(tm), show(tm, 0, 2), Create(b := hl(tm.lines[1], YELLOW)))
        self.L(2, FadeIn(stab, shift=UP * 0.2))
        self.L(3, show(tm, 2, 3), swap(b, hl(tm.lines[2], GREEN)), FadeIn(fixc, shift=UP * 0.2))
        self.L(4, show(tm, 3, 5), swap(b, hl(VGroup(*tm.lines[3:5]), PURPLE)))


# ---------------------------------------------------------------- top k idea
TOPK_SRC = ["// keep the k largest seen so far in a MIN-heap: its root is the one to beat",
            "let mut h = Heap::heapify(stream[..k].to_vec(), min, &Tracer::off());",
            "for &x in &stream[k..] {",
            "    if x > h.a[0] {",
            "        h.a[0] = x; // replace the smallest of the top k...",
            "        h.sift_down(0, k, &tr); // ...and restore the heap",
            "    }",
            "}"]


class TopkIdea(Sec):
    SID = "topk_idea"

    def body(self):
        t = title("Top k of a stream")
        prob = chip("the k largest values of a stream too big to sort (or endless)", BLUE, 20)
        c = rs(TOPK_SRC, 19, head="demo/heap.rs, mode topk (excerpt: trace calls and counters left out)")
        cost = chip("O(n log k) time, O(k) memory", GREEN, 22)
        fit(VGroup(prob, c, cost).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(prob, shift=UP * 0.2))
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[0:2]), PURPLE)))
        self.L(2, Indicate(c.lines[0], color=PURPLE))
        self.L(3, swap(b, hl(c.lines[3], YELLOW)))
        self.L(4, swap(b, hl(VGroup(*c.lines[4:6]), GREEN)))
        self.L(5, FadeOut(b), FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- top k runs
def stream_row():
    row = cells(STREAM, w=0.85, h=0.6, size=20)
    row.move_to([0, -1.25, 0])
    lab = T("stream", 18, DIM).next_to(row, LEFT, buff=0.2)
    return row, lab


def cursor(row, i):
    return hl(row[i], YELLOW, buff=0.04)


def topk_view(values=TK0):
    arr = Array(values, style="cells", width=5.0, tree=True, tree_height=1.5)
    arr.shift(UP * (2.3 - arr.get_top()[1]))
    return arr


def tcap(text, color=YELLOW):
    return T(text, 22, color).move_to([0, -2.1, 0])


def topk_step(scene, k, arr, row, cur, cap, idxs):
    """Replay the stream values at segment indices idxs during sentence k."""
    ops = [o for i in idxs for o in TOPK[i][1]]
    i_last = idxs[-1]
    v = STREAM[4 + i_last]
    kept = len(TOPK[i_last][1]) > 1
    text = "   ".join(f"{STREAM[4 + i]} " + ("> root: replace" if len(TOPK[i][1]) > 1 else "<= root: drop") for i in idxs)
    tint = [row[4 + i][0].animate(run_time=0.4).set_stroke(GREEN if len(TOPK[i][1]) > 1 else RED) for i in idxs]
    scene.L(k, [arr.replay(ops, dur(scene, k) - 0.3), Transform(cur, cursor(row, 4 + i_last), run_time=0.4),
                Transform(cap, tcap(text, GREEN if kept else RED), run_time=0.4)] + tint)
    return v


class TopkRunA(Sec):
    SID = "topk_run_a"

    def body(self):
        t = title("Top 4 with a min-heap, replayed", "from demo/out/topk.txt  ·  root = the one to beat")
        arr = topk_view()
        row, lab = stream_row()
        for k in range(4):
            row[k][0].set_stroke(DIM)
        cur = cursor(row, 3)
        cap = tcap("first 4 values, heapified as a min-heap: 7 18 93 42")
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(row), FadeIn(lab), FadeIn(cap), Create(cur))
        topk_step(self, 1, arr, row, cur, cap, [0])
        topk_step(self, 2, arr, row, cur, cap, [1])
        topk_step(self, 3, arr, row, cur, cap, [2])
        topk_step(self, 4, arr, row, cur, cap, [3, 4])


class TopkRunB(Sec):
    SID = "topk_run_b"

    def body(self):
        t = title("Top 4 with a min-heap, replayed", "from demo/out/topk.txt  ·  root = the one to beat")
        arr = topk_view(apply(TK0, flat(TOPK[:5])))
        row, lab = stream_row()
        for k in range(4):
            row[k][0].set_stroke(DIM)
        for i in range(5):
            row[4 + i][0].set_stroke(GREEN if len(TOPK[i][1]) > 1 else RED)
        cur = cursor(row, 8)
        cap = tcap("29 <= root: drop", RED)
        self.add(t, arr, row, lab, cur, cap)
        topk_step(self, 0, arr, row, cur, cap, [5])
        topk_step(self, 1, arr, row, cur, cap, [6, 7])
        self.L(2, Transform(cap, tcap("top 4: 93 88 77 70 (heap order: " + " ".join(map(str, apply(TK0, flat(TOPK)))) + ")", GREEN)),
               FadeOut(cur))
        self.L(3, Transform(cap, tcap("25 comparisons  ·  3 of 8 values dropped after one comparison", YELLOW)))


# ---------------------------------------------------------------- timing
class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Wall-clock time", "a million random i64 values, measured on a small VPS")
        tm = term(["$ NO_TRACE=1 ./heap time"] + TIME, 20, head=ENV)
        note = chip("top 10: about 15x faster than sorting, with almost no memory", GREEN, 20)
        fit(VGroup(tm, note).arrange(DOWN, buff=0.4))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        b = hl(tm.lines[2], YELLOW)
        self.L(1, show(tm, 2, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, hl(tm.lines[3], YELLOW)))
        self.L(3, show(tm, 4, 6), swap(b, hl(VGroup(*tm.lines[4:6]), GREEN)))
        self.L(4, Indicate(tm.lines[5], color=BLUE))
        self.L(5, show(tm, 6, 7), swap(b, hl(tm.lines[6], GREEN)), FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- pitfalls
class Pitfalls(Sec):
    SID = "pitfalls"

    def body(self):
        t = title("Three mistakes to avoid")
        rows = VGroup(
            box("1. iterating a BinaryHeap is not sorted", 11.0, 1.0, RED, size=22, sub="only pop() or into_sorted_vec() give order"),
            box("2. never change a priority inside the heap", 11.0, 1.0, RED, size=22, sub="a logic error: unspecified results (not UB)"),
            box("no decrease-key: lazy deletion", 11.0, 1.0, YELLOW, size=22, sub="push again with the new priority; skip stale entries when popped"),
            box("3. not stable", 11.0, 1.0, RED, size=22, sub="add a sequence number for FIFO among equal priorities"),
        ).arrange(DOWN, buff=0.25)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(4):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))


# ---------------------------------------------------------------- real world
class RealWorld(Sec):
    SID = "real_world"

    def body(self):
        t = title("Where heaps show up")
        rows = VGroup(
            box("Dijkstra's shortest paths", 10.5, 0.85, BLUE, size=21, sub="pop the nearest unvisited node from a min-heap"),
            box("event loop timers (libuv, under Node)", 10.5, 0.85, BLUE, size=21, sub="a binary min-heap: the next deadline is the root"),
            box("k-way merge (external sort)", 10.5, 0.85, BLUE, size=21, sub="a heap of k heads: the next smallest line in log k"),
            box("C++ std::priority_queue,  Python heapq", 10.5, 0.85, PURPLE, size=21, sub="push_heap / pop_heap;  a min-heap on a list"),
            box("not a heap: Linux hrtimers", 10.5, 0.85, YELLOW, size=21, sub="a red-black tree: fast removal of any timer"),
        ).arrange(DOWN, buff=0.2)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [
            ("complete tree in an array: children 2i+1, 2i+2; parent >= children", BLUE),
            ("push: append + sift up;  pop: swap root to the end + sift down;  O(log n)", YELLOW),
            ("heapify: sift down every parent, bottom-up: under 2n comparisons", GREEN),
            ("BinaryHeap: max-heap, hole not swaps, bottom-up pop; Reverse; seq for ties", PURPLE),
            ("top k of a stream: min-heap of size k, O(n log k), O(k) memory", RED),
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
        kick = T("NEXT IN THIS TRACK  ·  DSA 09", 20, BLUE, weight="BOLD")
        big = T("Binary search trees", 52, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        main = T("a heap knows the maximum; a search tree keeps everything in order", 24, DIM)
        ch = VGroup(*[chip(s, c, 22) for s, c in (("insert / search", YELLOW), ("delete, two children", RED),
                                                   ("sorted input -> a list", PURPLE))]).arrange(RIGHT, buff=0.3)
        page = T("code, commands and real output: on the course page", 22, GREEN)
        fit(VGroup(card, main, ch, page).arrange(DOWN, buff=0.5), top=3.2)
        self.L(0, FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0))
        self.L(1, FadeIn(main, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ch], lag_ratio=0.3, run_time=1.2))
        self.L(3, FadeIn(page, shift=UP * 0.2))
        self.L(4, 0.3)
