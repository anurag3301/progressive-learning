"""dsa01 scenes. The arrays replay demo/out/*.txt (traces printed by demo/search.rs);
the table and the chart read demo/out/bench.txt. Everything was run on a small VPS
(Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
import math
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, AnimationGroup, Create, FadeIn, FadeOut, GrowFromEdge,
    Indicate, LaggedStart, Line, VGroup, VMobject, Write,
)

from algo import Array, chunks, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
BOTTOM = -2.5
VALUES = [3, 7, 12, 18, 21, 26, 31, 35, 42, 47, 53, 58, 64, 71, 77, 85]


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, centred under it."""
    if g.width > w:
        g.scale_to_fit_width(w)
    top = (t.get_bottom()[1] - buff) if t is not None else 3.3
    if g.height > top - bottom:
        g.scale_to_fit_height(top - bottom)
    g.move_to([0, top - g.height / 2, 0])
    return g


def rs(lines, size=22, head=None, **kw):
    return code(lines, size, head=head, language="rust", **kw)


def dur(scene, k):
    return scene._sents[k]["dur"]


def bench():
    """Rows of demo/out/bench.txt: (n, linear, binary, std, hashset) in ns."""
    rows = []
    for line in Path("demo/out/bench.txt").read_text().splitlines():
        p = line.split()
        if p and p[0].isdigit():
            rows.append((int(p[0]), *map(float, p[1:5])))
    return rows


def bench_lines():
    return [l for l in Path("demo/out/bench.txt").read_text().splitlines() if l.strip()]


def rows_list(items, color=RED, size=24):
    g = VGroup()
    for i, (a, fix) in enumerate(items):
        row = VGroup(box(str(i + 1), 0.6, 0.6, color, size=22), T(a, size, FG), T("->  " + fix, size - 2, GREEN))
        row[1].next_to(row[0], RIGHT, buff=0.3)
        row[2].next_to(row[1], DOWN, buff=0.08, aligned_edge=LEFT)
        g.add(row)
    return g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES & ALGORITHMS  ·  01", 20, BLUE, weight="BOLD")
        big = T("Complexity and real cost", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        rust = chip("from scratch in Rust  ·  animations replay the real trace", YELLOW, 22)
        topics = VGroup(*[chip(s, c, 22) for s, c in (("Big O", BLUE), ("what it hides", RED), ("measuring", GREEN))])
        topics.arrange(RIGHT, buff=0.3)
        three = VGroup(*[chip(s, c, 22) for s, c in (("linear search", FG), ("binary search", PURPLE), ("HashSet", GREEN))])
        three.arrange(RIGHT, buff=0.3)
        rng = T("16 keys ... 1,048,576 keys", 24, DIM)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  all numbers are real", 20, GREEN)
        allg = VGroup(kick, big, bar, rust, topics, three, rng, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(rust, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in three], lag_ratio=0.3, run_time=1.2), FadeIn(rng))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Is x in the collection?")
        self.add(t)
        q = chip("contains(x) -> bool", YELLOW, 26)
        rows = VGroup()
        for name, how, c in (("linear search", "look at every element", FG),
                             ("binary search", "sorted: halve the range each step", PURPLE),
                             ("hash set", "hash x, jump to its slot", GREEN)):
            rows.add(VGroup(box(name, 3.6, 0.9, c, 24), T(how, 24, DIM)).arrange(RIGHT, buff=0.5))
        rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        cost = chip("all correct; what does each one cost?", RED, 22)
        g = VGroup(q, rows, cost).arrange(DOWN, buff=0.45)
        fit(g, t, buff=0.5)
        self.L(0, FadeIn(q))
        for i in range(3):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(4, FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- counting steps
class Counting(Sec):
    SID = "counting"

    def body(self):
        t = title("Count steps, not seconds")
        self.add(t)
        sec = chip("seconds: machine, compiler, input", DIM, 22)
        steps = chip("steps: algorithm and input size n", BLUE, 22)
        top = VGroup(sec, steps).arrange(RIGHT, buff=0.4)
        cmpc = chip("one step = one comparison with x", YELLOW, 22)
        tr = term(['TRACE {"op":"ptr","name":"i","i":0}',
                   'TRACE {"op":"cmp","i":0}',
                   'TRACE {"op":"mark","i":0,"tag":"dim"}',
                   '...'], 20, head="demo/out/linear.txt  (printed by search.rs, shortened)")
        legend = VGroup(*[chip(s, c, 20) for s, c in (("compare", YELLOW), ("swap", RED), ("write", PURPLE),
                                                       ("answer", GREEN), ("ruled out", DIM))])
        legend.arrange(RIGHT, buff=0.25)
        g = VGroup(top, cmpc, tr, legend).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.45)
        self.L(0, FadeIn(sec), FadeIn(steps))
        self.L(1, Indicate(steps, color=BLUE))
        self.L(2, FadeIn(cmpc, shift=UP * 0.2))
        self.L(3, FadeIn(tr))
        self.L(4, Indicate(tr[1], color=YELLOW))
        self.L(5, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in legend], lag_ratio=0.25, run_time=1.5))


# ---------------------------------------------------------------- linear code
LIN = [
    "fn linear_search(v: &[u64], x: u64, tr: &Tracer,",
    "                 cmps: &mut u64) -> Option<usize> {",
    "    for i in 0..v.len() {",
    "        t!(tr, ptr(\"i\", i));",
    "        t!(tr, look(i));",
    "        *cmps += 1;",
    "        if v[i] == x {",
    "            t!(tr, mark(i, \"done\"));",
    "            return Some(i);",
    "        }",
    "        t!(tr, mark(i, \"dim\"));",
    "    }",
    "    None",
    "}",
]


class LinearCode(Sec):
    SID = "linear_code"

    def body(self):
        t = title("Linear search", "O(n), works on unsorted data")
        self.add(t)
        c = rs(LIN, 22, head="demo/search.rs  (t! = trace only when tracing is on)")
        fit(c, t, buff=0.35)
        L = c.lines
        b1 = hl(L[2], YELLOW)
        b2 = hl(VGroup(L[3], L[5]), BLUE)
        b3 = hl(VGroup(L[6], L[9]), GREEN)
        b4 = hl(L[12], RED)
        self.L(0, FadeIn(c, run_time=0.8))
        self.L(1, Create(b1))
        self.L(2, FadeOut(b1), Create(b2))
        self.L(3, FadeOut(b2), Create(b3))
        self.L(4, FadeOut(b3), Create(b4))


# ---------------------------------------------------------------- linear trace
class LinearTrace(Sec):
    SID = "linear_trace"

    def body(self):
        t = title("Linear search for 71", "replayed from demo/out/linear.txt")
        self.add(t)
        ops = load_trace("demo/out/linear.txt")
        arr = Array(VALUES, style="cells", width=12.4)
        arr.move_to([0, 1.6, 0])
        res = chip("linear search for 71: Some(13) after 14 comparisons", GREEN, 22)
        worst = chip("worst case: 16 comparisons (last slot, or missing)", RED, 22)
        grow = chip("2n elements -> 2x the comparisons: cost grows like n", BLUE, 22)
        notes = VGroup(res, worst, grow).arrange(DOWN, buff=0.2)
        notes.move_to([0, -0.2 - notes.height / 2, 0])
        # the pointer row sits under the cells; keep notes clear of it
        parts = chunks(ops, 3)
        self.L(0, FadeIn(arr))
        self.L(1, arr.replay(parts[0], dur(self, 1) - 0.1))
        self.L(2, arr.replay(parts[1], dur(self, 2) - 0.1))
        self.L(3, arr.replay(parts[2], dur(self, 3) - 0.3 - 0.6), FadeIn(res, run_time=0.6))
        self.L(4, FadeIn(worst, shift=UP * 0.2))
        self.L(5, FadeIn(grow, shift=UP * 0.2))


# ---------------------------------------------------------------- Big O (with a race)
class BigO(Sec):
    SID = "bigo"

    def body(self):
        t = title("Big O notation")
        self.add(t)
        lin = chip("linear search is O(n)", FG, 24)
        defn = T("f(n) is O(g(n))  if  f(n) <= c * g(n)  for all n >= n0", 26, YELLOW, mono=True)
        ex = chip("2n + 100 is O(n)        n / 1000 is O(n)", BLUE, 22)
        cases = VGroup(chip("worst: O(n)", RED, 20), chip("best: O(1)", GREEN, 20),
                       chip("average, present key: about n/2", DIM, 20)).arrange(RIGHT, buff=0.3)
        g = VGroup(lin, defn, ex).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        # the race: both real traces for 71, replayed side by side
        la = Array(VALUES, style="cells", width=6.2, size=14)
        ba = Array(VALUES, style="cells", width=6.2, size=14)
        VGroup(la, ba).arrange(RIGHT, buff=0.5).move_to([0, -0.1, 0])
        ln = T("linear: 14 comparisons", 18, FG).next_to(la, UP, buff=0.15)
        bn = T("binary: 4 comparisons", 18, PURPLE).next_to(ba, UP, buff=0.15)
        cases.scale(0.9).move_to([0, -2.2, 0])
        pl = chunks(load_trace("demo/out/linear.txt"), 4)
        pb = chunks(load_trace("demo/out/binary.txt"), 4)

        def race(k, extra=0.0):
            d = dur(self, k) - 0.1 - extra
            return AnimationGroup(la.replay(pl[k], d), ba.replay(pb[k], d))
        self.L(0, [FadeIn(lin, run_time=0.6), FadeIn(la, run_time=0.6), FadeIn(ba, run_time=0.6),
                   FadeIn(ln, run_time=0.6), FadeIn(bn, run_time=0.6)], race(0, 0.6))
        self.L(1, [Write(defn, run_time=2), race(1)])
        self.L(2, race(2))
        self.L(3, [FadeIn(ex, shift=UP * 0.2), race(3)])
        self.L(4, FadeIn(cases[0]), FadeIn(cases[1]))
        self.L(5, FadeIn(cases[2]))


# ---------------------------------------------------------------- growth table
class Growth(Sec):
    SID = "growth"

    def body(self):
        t = title("How the classes grow")
        self.add(t)
        hdr = ["n", "log n", "n", "n log n", "n^2"]
        data = [("16", "4", "16", "64", "256"),
                ("1,000", "10", "1,000", "10,000", "1,000,000"),
                ("1,000,000", "20", "1,000,000", "20,000,000", "1,000,000,000,000")]
        xs = (-5.3, -2.9, -0.8, 1.8, 5.0)
        rows = VGroup(VGroup(*[T(h, 24, DIM) for h in hdr]))
        for d in data:
            rows.add(VGroup(*[T(v, 24, RED if j == 4 else FG, mono=True) for j, v in enumerate(d)]))
        rows.arrange(DOWN, buff=0.5)
        for r in rows:
            for x, m in zip(xs, r):
                m.set_x(x)
        msg = chip("for large n the class decides; constants never rescue n^2", YELLOW, 22)
        g = VGroup(rows, msg).arrange(DOWN, buff=0.7)
        fit(g, t, buff=0.7)
        self.L(0, FadeIn(rows[0]))
        self.L(1, FadeIn(rows[1], shift=UP * 0.2))
        self.L(2, FadeIn(rows[2], shift=UP * 0.2))
        b = hl(rows[3][1], GREEN)
        self.L(3, FadeIn(rows[3], shift=UP * 0.2), Create(b))
        self.L(4, FadeIn(msg, shift=UP * 0.2))


# ---------------------------------------------------------------- binary code
BIN = [
    "// v sorted. Invariant: if x is in v, it is in v[lo..hi]",
    "fn binary_search(v: &[u64], x: u64, ...) -> Option<usize> {",
    "    let (mut lo, mut hi) = (0, v.len());",
    "    while lo < hi {",
    "        let mid = lo + (hi - lo) / 2;",
    "        if v[mid] == x {",
    "            return Some(mid);",
    "        }",
    "        if v[mid] < x {",
    "            lo = mid + 1;   // x can only be right of mid",
    "        } else {",
    "            hi = mid;       // x can only be left of mid",
    "        }",
    "    }",
    "    None",
    "}",
]


class BinaryCode(Sec):
    SID = "binary_code"

    def body(self):
        t = title("Binary search", "O(log n), needs sorted data")
        self.add(t)
        c = rs(BIN, 22, head="demo/search.rs  (trace calls removed for the slide)")
        fit(c, t, buff=0.35)
        L = c.lines
        steps = [(L[0], YELLOW), (L[0], YELLOW), (L[2], BLUE), (VGroup(L[4], L[6]), GREEN),
                 (VGroup(L[8], L[11]), PURPLE), (VGroup(L[3], L[14]), RED), (L[4], YELLOW)]
        self.L(0, FadeIn(c))
        cur = None
        for k, (m, col) in enumerate(steps):
            if k == 0:
                continue
            b = hl(m, col)
            if cur is None:
                self.L(k, Create(b))
            else:
                self.L(k, FadeOut(cur), Create(b))
            cur = b


# ---------------------------------------------------------------- binary trace
class BinaryTrace(Sec):
    SID = "binary_trace"

    def body(self):
        t = title("Binary search for 71", "replayed from demo/out/binary.txt")
        self.add(t)
        ops = load_trace("demo/out/binary.txt")
        arr = Array(VALUES, style="cells", width=12.4)
        arr.move_to([0, 1.2, 0])
        # split at each new "mid": one comparison per sentence
        parts, cur = [], []
        for o in ops:
            if o["op"] == "ptr" and o["name"] == "mid" and cur:
                parts.append(cur)
                cur = []
            cur.append(o)
        parts.append(cur)
        ranges = chip("range: 16 -> 7 -> 3 -> 1     4 comparisons instead of 14", GREEN, 22)
        ranges.move_to([0, -2.0, 0])
        self.L(0, FadeIn(arr))
        for k in range(4):
            self.L(k + 1, arr.replay(parts[k], dur(self, k + 1) - 0.1))
        self.L(5, FadeIn(ranges, shift=UP * 0.2))


# ---------------------------------------------------------------- binary miss + counts
COUNT = [
    "$ ./search count     # shortened",
    "       n   linear avg   binary avg  log2(n)",
    "      16         12.2          3.7        4",
    "    1024        765.7          9.5       10",
    " 1048576     783842.1         19.5       20",
]


class BinaryMiss(Sec):
    SID = "binary_miss"

    def body(self):
        t = title("A missing key: 50", "replayed from demo/out/binary_miss.txt")
        self.add(t)
        ops = load_trace("demo/out/binary_miss.txt")
        arr = Array(VALUES, style="cells", width=11.0)
        arr.move_to([0, 1.5, 0])
        res = chip("binary search for 50: None after 4 comparisons", RED, 20)
        res.move_to([0, -1.4, 0])
        r = term(COUNT, 18, head=ENV)
        r.scale_to_fit_height(1.55).move_to([0, -1.6, 0])
        parts = chunks(ops, 2)
        self.L(0, FadeIn(arr))
        self.L(1, arr.replay(parts[0], dur(self, 1) - 0.1))
        self.L(2, arr.replay(parts[1], dur(self, 2) - 0.8), FadeIn(res, run_time=0.6))
        self.L(3, FadeOut(arr), FadeOut(res), FadeIn(r))
        b = hl(r.lines[4], YELLOW)
        self.L(4, Create(b))
        self.L(5, Indicate(VGroup(r.lines[2], r.lines[4]), color=GREEN))


# ---------------------------------------------------------------- hash set
class HashSetScene(Sec):
    SID = "hashset"

    def body(self):
        t = title("A hash set", "std::collections::HashSet")
        self.add(t)
        x = box("x = 71", 2.0, 0.8, YELLOW, 24)
        h = box("hash(x)", 2.2, 0.8, PURPLE, 24)
        idx = box("slot 5", 1.8, 0.8, BLUE, 24)
        row = VGroup(x, h, idx).arrange(RIGHT, buff=0.8)
        table = VGroup(*[box(s, 1.1, 0.6, GREEN if i == 5 else DIM, 20) for i, s in
                         enumerate(["", "26", "", "3", "", "71", "", "42"])]).arrange(RIGHT, buff=0)
        exp = chip("even spread + table not too full: expected O(1)", GREEN, 20)
        worst = chip("worst case O(n); default hasher: SipHash, random seed (HashDoS)", RED, 20)
        cost = chip("costs: hashing every lookup, no order, extra memory", DIM, 20)
        g = VGroup(row, table, exp, worst, cost).arrange(DOWN, buff=0.35)
        fit(g, t, buff=0.4)
        a1 = arrow(x, h)
        a2 = arrow(h, idx)
        a3 = arrow(idx, table[5], how="down")
        self.L(0, FadeIn(table))
        self.L(1, FadeIn(x), [FadeIn(a1), FadeIn(h)], [FadeIn(a2), FadeIn(idx)])
        self.L(2, FadeIn(a3), Indicate(table[5], color=GREEN))
        self.L(3, FadeIn(exp, shift=UP * 0.2))
        self.L(4, FadeIn(worst, shift=UP * 0.2))
        self.L(5, FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- what Big O hides
class Hides(Sec):
    SID = "hides"

    def body(self):
        t = title("What Big O hides")
        self.add(t)
        th = VGroup(chip("linear O(n)", FG, 22), chip("binary O(log n)", PURPLE, 22),
                    chip("HashSet O(1) average", GREEN, 22)).arrange(RIGHT, buff=0.3)
        items = rows_list([("constant factors", "SipHash: many instructions; a compare: one"),
                           ("caches", "L1 hit about 1 ns, a miss to memory about 100x more"),
                           ("branch prediction", "linear: almost always 'not equal'; binary: a coin flip"),
                           ("allocation and setup", "sorting, building the table")], YELLOW, 24)
        g = VGroup(th, items).arrange(DOWN, buff=0.5)
        fit(g, t, buff=0.4)
        self.L(0, FadeIn(th))
        self.L(1, Indicate(th, color=YELLOW))
        for i in range(4):
            self.L(i + 2, FadeIn(items[i], shift=UP * 0.2))


# ---------------------------------------------------------------- how to measure
class Measure(Sec):
    SID = "measure"

    def body(self):
        t = title("Measuring it")
        self.add(t)
        items = rows_list([("rustc -O", "debug builds measure the wrong thing"),
                           ("std::time::Instant over many lookups", "divide by the count"),
                           ("std::hint::black_box", "the optimizer cannot delete the work"),
                           ("best of 3 runs", "other processes only add time"),
                           ("realistic inputs, fixed seed", "random keys, about half present")], BLUE, 24)
        fit(items, t, buff=0.5)
        self.L(0, 0.5)
        for i in range(5):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))


# ---------------------------------------------------------------- bench code
BC = [
    "/// best of 3 runs, in ns per lookup",
    "fn time_per_lookup<F: FnMut(u64) -> bool>(queries: &[u64],",
    "                                          mut f: F) -> f64 {",
    "    let mut best = f64::MAX;",
    "    for _ in 0..3 {",
    "        let t = Instant::now();",
    "        let mut hits = 0u64;",
    "        for &q in queries {",
    "            hits += f(black_box(q)) as u64;",
    "        }",
    "        black_box(hits);",
    "        best = best.min(t.elapsed().as_nanos() as f64",
    "                        / queries.len() as f64);",
    "    }",
    "    best",
    "}",
    "// time_per_lookup(&queries, |x| set.contains(&x))",
]


class BenchCode(Sec):
    SID = "bench_code"

    def body(self):
        t = title("The timing helper")
        self.add(t)
        c = rs(BC, 20, head="demo/search.rs")
        fit(c, t, buff=0.35)
        L = c.lines
        marks = [None, VGroup(L[1], L[2]), VGroup(L[4], L[10]), VGroup(L[11], L[12]), L[16]]
        self.L(0, FadeIn(c, run_time=0.8))
        cur = None
        for k in range(1, 5):
            b = hl(marks[k], [YELLOW, BLUE, GREEN, PURPLE][k - 1])
            self.L(k, *( [FadeOut(cur), Create(b)] if cur is not None else [Create(b)] ))
            cur = b


# ---------------------------------------------------------------- results table
class Results(Sec):
    SID = "results"

    def body(self):
        t = title("ns per lookup", "measured on a small VPS (best of 3)")
        self.add(t)
        lines = ["$ NO_TRACE=1 ./search bench"] + bench_lines()
        r = term(lines, 20, head=ENV)
        fit(r, t, buff=0.35)
        L = r.lines
        # line 0 command, 1 note, 2 header, 3.. sizes 16..1M
        self.L(0, FadeIn(r))
        b = hl(L[3], GREEN)
        self.L(1, Create(b))
        self.L(2, Indicate(L[3], color=GREEN))
        b2 = hl(VGroup(L[5], L[11]), RED)
        self.L(3, FadeOut(b), Create(b2))
        b3 = hl(L[11], PURPLE)
        self.L(4, FadeOut(b2), Create(b3))
        self.L(5, FadeOut(b3), Indicate(VGroup(*L[3:12]), color=GREEN))


# ---------------------------------------------------------------- chart
class Chart(Sec):
    SID = "chart"

    def body(self):
        t = title("The measured curves", "log-log: x = keys, y = ns per lookup")
        self.add(t)
        data = bench()
        W, H = 9.0, 4.4
        ox, oy = -4.6, -2.1
        ymin, ymax = 1.0, 7.0   # 10 ns .. 10 ms

        def pt(i, ns):
            return [ox + W * i / (len(data) - 1), oy + H * (math.log10(ns) - ymin) / (ymax - ymin), 0]

        axes = VGroup(Line([ox, oy, 0], [ox + W, oy, 0], color=DIM), Line([ox, oy, 0], [ox, oy + H, 0], color=DIM))
        ticks = VGroup()
        for i, row in enumerate(data):
            if i % 2 == 0:
                lab = {16: "16", 256: "256", 4096: "4K", 65536: "64K", 1048576: "1M"}[row[0]]
                ticks.add(T(lab, 18, DIM).move_to([pt(i, 10)[0], oy - 0.25, 0]))
        for e, lab in ((1, "10 ns"), (2, "100 ns"), (3, "1 us"), (4, "10 us"), (5, "100 us"), (6, "1 ms"), (7, "10 ms")):
            y = oy + H * (e - ymin) / (ymax - ymin)
            ticks.add(T(lab, 16, DIM).next_to([ox, y, 0], LEFT, buff=0.12))
            ticks.add(Line([ox, y, 0], [ox + W, y, 0], color=DIM, stroke_width=1, stroke_opacity=0.3))
        series = []
        for col, name, c in ((1, "linear", RED), (2, "binary", PURPLE), (3, "std bsearch", BLUE), (4, "HashSet", GREEN)):
            pts = [pt(i, row[col]) for i, row in enumerate(data)]
            ln = VMobject(color=c, stroke_width=5).set_points_as_corners(pts)
            lab = T(name, 20, c).next_to(pts[-1], RIGHT, buff=0.15)
            series.append((ln, lab))
        # keep the end labels apart (binary and std bsearch end close together)
        series[2][1].next_to(series[1][1], DOWN, buff=0.08)
        series[1][1].shift(UP * 0.12)
        series[2][1].shift(UP * 0.12)
        self.L(0, Create(axes), FadeIn(ticks))
        self.L(1, Create(series[0][0], run_time=2), FadeIn(series[0][1]))
        self.L(2, [Create(series[1][0], run_time=1.5), FadeIn(series[1][1]),
                   Create(series[2][0], run_time=1.5), FadeIn(series[2][1])])
        self.L(3, Create(series[3][0], run_time=1.5), FadeIn(series[3][1]))
        ring = hl(VGroup(*[T(".", 10).move_to(pt(0, data[0][c])) for c in (1, 2, 4)]), YELLOW, buff=0.25)
        self.L(4, Create(ring))


# ---------------------------------------------------------------- caches
class Caches(Sec):
    SID = "caches"

    def body(self):
        t = title("Same steps, different cost", "the memory hierarchy, measured")
        self.add(t)
        data = {r[0]: r for r in bench()}
        hdr = VGroup(*[T(s, 22, DIM) for s in ("linear search", "data", "comparisons", "ns / comparison")])
        rows = VGroup(hdr)
        for n, cmps, size in ((4096, 3046.2, "32 KiB"), (65536, 49281.8, "512 KiB"), (1048576, 783842.1, "8 MiB")):
            per = data[n][1] / cmps
            rows.add(VGroup(T(f"n = {n}", 22, FG, mono=True), T(size, 22, FG, mono=True),
                            T(f"{cmps:,.0f}", 22, FG, mono=True), T(f"{per:.2f}", 24, YELLOW, mono=True)))
        rows.arrange(DOWN, buff=0.3)
        for r in rows:
            for x, m in zip((-4.6, -1.6, 1.3, 4.4), r):
                m.set_x(x)
        bs = chip("binary: 2x comparisons (1K -> 1M keys), but 4.3x the time", PURPLE, 20)
        hs = chip("HashSet: about 2x slower at 1M, the table left the caches", GREEN, 20)
        moral = chip("Big O counts steps; the memory hierarchy prices them", YELLOW, 22)
        g = VGroup(rows, bs, hs, moral).arrange(DOWN, buff=0.35)
        fit(g, t, buff=0.4)
        self.L(0, FadeIn(hdr))
        self.L(1, FadeIn(rows[1], shift=UP * 0.2))
        self.L(2, FadeIn(rows[2], shift=UP * 0.2), FadeIn(rows[3], shift=UP * 0.2))
        self.L(3, FadeIn(bs, shift=UP * 0.2))
        self.L(4, FadeIn(hs, shift=UP * 0.2))
        self.L(5, FadeIn(moral, shift=UP * 0.2))


# ---------------------------------------------------------------- build cost
class Build(Sec):
    SID = "build"

    def body(self):
        t = title("Building the structure", "1M random u64 keys, measured on a small VPS")
        self.add(t)
        lines = ["$ NO_TRACE=1 ./search build"] + [l for l in Path("demo/out/build.txt").read_text().splitlines() if l.strip()]
        r = term(lines, 20, head=ENV)
        rule = chip("few lookups: just scan  ·  millions of lookups: the build pays off", YELLOW, 20)
        g = VGroup(r, rule).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.4)
        L = r.lines
        for ln in L[1:]:
            ln.set_opacity(0)
        self.add(r)
        self.L(0, Indicate(r[0], color=YELLOW))
        self.L(1, L[1].animate.set_opacity(1))
        self.L(2, L[2].animate.set_opacity(1))
        self.L(3, L[3].animate.set_opacity(1), L[4].animate.set_opacity(1))
        self.L(4, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- real systems
class Real(Sec):
    SID = "real"

    def body(self):
        t = title("Where this shows up")
        self.add(t)
        items = VGroup(
            chip("Linux: sorted exception table, binary search on a kernel fault", BLUE, 22),
            chip("Rust BTreeMap: up to 11 keys per node, linear search inside a node", YELLOW, 22),
            chip("databases: B-trees, one page per node, log n page reads", PURPLE, 22),
            chip("hash tables: symbol tables, the dentry cache, Python dicts", GREEN, 22),
        ).arrange(DOWN, buff=0.35)
        fit(items, t, buff=0.6)
        self.L(0, 0.5)
        for i in range(4):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        g = rows_list([("trusting Big O at small n", "a linear scan often wins"),
                       ("debug builds, deleted work", "rustc -O and black_box"),
                       ("measuring once", "repeat; say which machine"),
                       ("ignoring the build cost", "sort or hash only if you look up often"),
                       ("forgetting the worst case", "weak hash under attack = linear scan")], RED, 24)
        fit(g, t, buff=0.45)
        self.L(0, 0.5)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = VGroup(*[T("•  " + s, 24, FG) for s in (
            "Big O: growth with n, constants ignored",
            "71 in 16 keys: 14 comparisons (linear) vs 4 (binary)",
            "linear wins at 16 keys; loses 36,000x to HashSet at 1M",
            "constants, caches, branches, build cost: count, then measure",
        )]).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        nxt = chip("next: dsa02  dynamic arrays and amortized growth (Vec)", GREEN, 22)
        g = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(g, t, buff=0.6)
        self.L(0, FadeIn(t, run_time=0.5))
        for i in range(4):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
