"""dsa05 scenes. The arrays replay demo/out/probe.txt (printed by demo/hash.rs); terminal
panels and tables are copied from demo/out/*.txt and demo/out.txt. Everything was run on
a small VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Succession, Transform, VGroup, Write, interpolate_color, ManimColor,
)

from algo import Array, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def rs(lines, size=19, head=None, **kw):
    return code(lines, size, head=head, language="rust", **kw)


def dur(scene, k):
    return scene._sents[k]["dur"]


def out(name):
    return Path("demo/out", name).read_text(encoding="utf-8").splitlines()


def text_lines(name):
    return [l for l in out(name) if not l.startswith("TRACE ")]


def segments(ops):
    """[(note, ops)] split at each 'note' op (the note is kept as the first op)."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append((o["text"], [o]))
        elif segs:
            segs[-1][1].append(o)
    return segs


def dim_item(it):
    it[0].set_stroke(DIM)
    it[0].set_fill(interpolate_color(ManimColor(PANEL), ManimColor(DIM), 0.35), 1)


def slots(n, width, values=None, dim=(), size=None):
    """An n-slot cells Array; values[k] None shows an empty slot (a dot)."""
    values = values or [None] * n
    a = Array([v if isinstance(v, int) else 0 for v in values], style="cells", width=width, size=size)
    for k, v in enumerate(values):
        it = a.items[k]
        lab = "·" if v is None else str(v)
        it[1].become(T(lab, a.size, DIM if v is None else FG, mono=True).move_to(it[0]))
        if k in dim:
            dim_item(it)
    return a


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def bullet_list(items, color=BLUE, size=22):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=0.2, aligned_edge=LEFT)


def legend():
    return VGroup(chip("yellow = read", YELLOW, 20), chip("purple = write", PURPLE, 20),
                  chip("green = found", GREEN, 20), chip("grey = tombstone", DIM, 20)).arrange(RIGHT, buff=0.25)


PROBE = segments(load_trace("demo/out/probe.txt"))
# 0-5 insert 12 20 5 28 14 3 | 6 get 28 | 7 get 36 | 8 remove 20 | 9 get 28 again
# 10 insert 21 | 11 insert 7 (old table) | 12 grow (look old / set new pairs) | 13 retry 7 | 14 done
STATE = text_lines("probe.txt")
S_FULL = [14, None, None, 3, 12, 20, 5, 28]
S_21 = [14, None, None, 3, 12, 21, 5, 28]


def table8(values=None, dim=()):
    arr = slots(8, 7.6, values, dim)
    arr.move_to([0, 0.35, 0])
    return arr


def state(line, y=-1.95):
    return T(line, 20, GREEN, mono=True).move_to([0, y, 0])


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES  ·  05", 20, BLUE, weight="BOLD")
        big = T("Hash tables", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("dsa04: ring buffers, move an index not the elements", DIM, 20).next_to(bar, DOWN, buff=0.4)
        t1 = chip("behind every dictionary, set and cache", BLUE, 20).next_to(prev, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("open addressing", "linear probing", "every probe traced")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        t3 = VGroup(*[chip(s, PURPLE, 20) for s in ("load factor", "hash quality", "std's SwissTable")]).arrange(RIGHT, buff=0.25)
        t3.next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  all output is real", 20, GREEN).next_to(t3, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(t1, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t3], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Find a value by its key, fast")
        kv = chip("key  ->  value", BLUE, 26)
        rows = bullet_list(["Vec of (key, value): scan every pair, O(n)",
                            "sorted Vec: binary search O(log n), but insert shifts, O(n)",
                            "direct addressing: the key is the index, O(1)",
                            "u64 keys: 2^64 possible values, no array is that big"], BLUE, 22)
        for c, col in zip(rows, (RED, YELLOW, GREEN, RED)):
            c[0].set_stroke(col)
        ht = chip("hash table: squeeze the keys into a small array, keep O(1) (usually)", GREEN, 22)
        fit(VGroup(kv, rows, ht).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(kv, shift=UP * 0.2))
        for k in range(4):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))
        self.L(5, FadeIn(ht, shift=UP * 0.2))


# ---------------------------------------------------------------- hash functions
class HashFn(Sec):
    SID = "hash_fn"

    def body(self):
        t = title("A hash function picks the home slot")
        key = box("key 28", 2.0, 0.8, BLUE, size=22)
        hf = box("hash(key)", 2.4, 0.8, PURPLE, size=22)
        md = box("% capacity", 2.4, 0.8, PURPLE, size=22)
        flow = VGroup(key, hf, md).arrange(RIGHT, buff=0.9)
        arr = slots(8, 6.4)
        g = VGroup(flow, arr).arrange(DOWN, buff=0.7)
        props = VGroup(*[chip(s, GREEN, 20) for s in ("deterministic", "fast", "spreads patterned keys evenly")]).arrange(RIGHT, buff=0.25)
        coll = chip("two keys, one home: a collision", RED, 22)
        bday = chip("8 slots, 4 random keys: 1 - (8x7x6x5)/8^4 = 59% chance of a collision", YELLOW, 20)
        strat = chip("every hash table = a strategy for collisions", BLUE, 22)
        low = VGroup(props, coll, bday, strat).arrange(DOWN, buff=0.18)
        fit(VGroup(g, low).arrange(DOWN, buff=0.4))
        a1, a2 = arrow(key, hf), arrow(hf, md)
        homep = hl(arr.items[4], YELLOW)
        a3 = arrow(md, arr.items[4], how="down", color=YELLOW)
        self.add(t)
        self.L(0, FadeIn(key), GrowArrow(a1), FadeIn(hf), GrowArrow(a2), FadeIn(md), FadeIn(arr))
        self.L(1, GrowArrow(a3), Create(homep))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in props], lag_ratio=0.3, run_time=1.2))
        self.L(3, FadeIn(coll, shift=UP * 0.2), Indicate(arr.items[4], color=RED))
        self.L(4, FadeIn(bday, shift=UP * 0.2))
        self.L(5, FadeIn(strat, shift=UP * 0.2))


# ---------------------------------------------------------------- collision strategies
class Collisions(Sec):
    SID = "collisions"

    def body(self):
        t = title("Two ways to handle collisions")
        # chaining: 4 buckets, lists hanging off them
        hc = T("separate chaining", 24, BLUE, weight="BOLD")
        buckets = VGroup(*[box(str(k), 0.8, 0.6, BLUE, size=18) for k in range(4)]).arrange(DOWN, buff=0.12)
        n1 = VGroup(box("12", 0.9, 0.55, FG, size=18), box("20", 0.9, 0.55, FG, size=18), box("28", 0.9, 0.55, FG, size=18)).arrange(RIGHT, buff=0.45)
        n1.next_to(buckets[0], RIGHT, buff=0.5)
        n2 = box("5", 0.9, 0.55, FG, size=18).next_to(buckets[1], RIGHT, buff=0.5)
        ch = VGroup(buckets, n1, n2)
        cl = T("C++ std::unordered_map: nodes linked from buckets", 18, DIM).next_to(ch, DOWN, buff=0.25)
        left = VGroup(hc, ch, cl).arrange(DOWN, buff=0.3)
        # open addressing: one array, a probe path
        ho = T("open addressing", 24, BLUE, weight="BOLD")
        arr = slots(8, 5.6, [None, None, None, None, 12, 20, 5, None])
        ol = T("taken? try the next slot (linear probing)", 18, DIM)
        right = VGroup(ho, arr, ol).arrange(DOWN, buff=0.4)
        cols = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        stop = chip("lookup stops at the key, or at an empty slot", GREEN, 22)
        fit(VGroup(cols, stop).arrange(DOWN, buff=0.45))
        arrs = VGroup(arrow(buckets[0], n1[0]), arrow(n1[0], n1[1]), arrow(n1[1], n1[2]), arrow(buckets[1], n2))
        self.add(t)
        self.L(0, [FadeIn(hc), FadeIn(ho)])
        self.L(1, FadeIn(buckets), LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.2, run_time=1.2),
               FadeIn(n1), FadeIn(n2), FadeIn(cl))
        self.L(2, FadeIn(arr))
        self.L(3, FadeIn(ol), Succession(arr.cmp(4), arr.cmp(5), arr.cmp(6), arr.cmp(7), arr.set(7, 28), run_time=2.6))
        self.L(4, FadeIn(stop, shift=UP * 0.2))


# ---------------------------------------------------------------- code
FIND = ["#[derive(Clone, Copy, PartialEq)]",
        "enum Slot {",
        "    Empty,",
        "    Tomb, // deleted: a lookup must keep probing past it",
        "    Full(u64, u64),",
        "}",
        "fn find(&self, k: u64) -> (Option<usize>, usize) {",
        "    let mask = self.cap() - 1;",
        "    let mut i = home(self.hash, k, self.cap());",
        "    let mut probes = 0;",
        "    loop {",
        "        probes += 1;",
        "        if self.tr.on { /* ptr, look */ }",
        "        match self.slots[i] {",
        "            Slot::Empty => return (None, probes), // k would have been here",
        "            Slot::Full(key, _) if key == k => return (Some(i), probes),",
        "            _ => i = (i + 1) & mask, // occupied by another key, or a tombstone",
        "        }",
        "    }",
        "}"]


class CodeFind(Sec):
    SID = "code_find"

    def body(self):
        t = title("The table in Rust: find")
        c = rs(FIND, 18, head="demo/hash.rs (excerpt, trace calls condensed)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[1:6]), BLUE)))
        self.L(2, Transform(b, hl(VGroup(c.lines[7], c.lines[16]), PURPLE)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[8:11]), YELLOW)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[14:16]), GREEN)))
        self.L(5, Transform(b, hl(c.lines[16], YELLOW)))


INS_A = ["fn insert(&mut self, k: u64, v: u64) {",
         "    let mask = self.cap() - 1;",
         "    let mut i = home(self.hash, k, self.cap());",
         "    let mut tomb = None; // first tombstone seen",
         "    loop {",
         "        match self.slots[i] {",
         "            Slot::Full(key, _) if key == k => {",
         "                self.slots[i] = Slot::Full(k, v);",
         "                return;",
         "            }",
         "            Slot::Full(..) => {}",
         "            Slot::Tomb => {",
         "                if tomb.is_none() {",
         "                    tomb = Some(i);",
         "                }",
         "            }",
         "            Slot::Empty => break,",
         "        }",
         "        i = (i + 1) & mask;",
         "    }"]
INS_B = ["    let at = match tomb {",
         "        Some(t) => t, // the load does not change",
         "        None => {",
         "            // a fresh slot: keep the load at or below 3/4",
         "            if (self.used + 1) * 4 > self.cap() * 3 {",
         "                self.grow();",
         "                return self.insert(k, v);",
         "            }",
         "            self.used += 1;",
         "            i",
         "        }",
         "    };",
         "    self.slots[at] = Slot::Full(k, v);",
         "    self.len += 1;",
         "    if self.tr.on { /* set, mark */ }",
         "}"]


class CodeInsert(Sec):
    SID = "code_insert"

    def body(self):
        t = title("The table in Rust: insert")
        a = rs(INS_A, 17, head="demo/hash.rs (excerpt, trace calls and comments condensed)")
        b = rs(INS_B, 17, head="demo/hash.rs (continued)")
        g = VGroup(a, b).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2), Create(x := hl(VGroup(*a.lines[1:5]), YELLOW)))
        self.L(1, Transform(x, hl(VGroup(*a.lines[6:10]), PURPLE)))
        self.L(2, Transform(x, hl(VGroup(*a.lines[11:16]), DIM)))
        self.L(3, Transform(x, hl(VGroup(a.lines[16], *b.lines[0:2]), GREEN)))
        self.L(4, Transform(x, hl(VGroup(*b.lines[3:8]), RED)))
        self.L(5, Transform(x, hl(b.lines[14], GREEN)))


# ---------------------------------------------------------------- replays
class ReplayA(Sec):
    SID = "replay_a"

    def body(self):
        t = title("Replay: 8 slots, hash = key % 8", "from demo/out/probe.txt  ·  % 8 is a teaching hash")
        arr = table8()
        lg = legend().move_to([0, -1.95, 0])
        cl = chip("a cluster: one run of full slots", RED, 20).move_to([0, -1.95, 0])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, FadeIn(lg, shift=UP * 0.2))
        self.L(2, arr.replay(PROBE[0][1], dur(self, 2) - 0.3))
        self.L(3, arr.replay(PROBE[1][1], dur(self, 3) - 0.3))
        self.L(4, arr.replay(PROBE[2][1], dur(self, 4) - 0.3))
        box_ = hl(VGroup(*arr.items[4:7]), RED)
        self.L(5, [FadeOut(lg), FadeIn(cl)], Create(box_))


class ReplayB(Sec):
    SID = "replay_b"

    def body(self):
        t = title("Replay: the cluster grows and wraps", "from demo/out/probe.txt")
        arr = table8([None, None, None, None, 12, 20, 5, None])
        s0 = state(STATE[0])
        self.add(t, arr)
        self.L(0, arr.replay(PROBE[3][1], dur(self, 0) - 0.3))
        self.L(1, arr.replay(PROBE[4][1], dur(self, 1) - 0.3))
        self.L(2, arr.replay(PROBE[5][1], dur(self, 2) - 0.3))
        self.L(3, FadeIn(s0, shift=UP * 0.2))
        b1 = hl(VGroup(*arr.items[3:8]), RED)
        b2 = hl(arr.items[0], RED)
        self.L(4, Create(b1), Create(b2))


class ReplayGet(Sec):
    SID = "replay_get"

    def body(self):
        t = title("Replay: lookups walk the same path", "from demo/out/probe.txt")
        arr = table8(S_FULL)
        res = VGroup(*[T(l, 20, GREEN, mono=True) for l in STATE[1:3]]).arrange(DOWN, buff=0.12).move_to([0, -1.75, 0])
        miss = chip("a miss walks to the end of the cluster: misses cost more than hits", YELLOW, 20).move_to([0, -1.75, 0])
        self.add(t, arr)
        self.L(0, 0.3)
        self.L(1, arr.replay(PROBE[6][1], dur(self, 1) - 1.4), FadeIn(res[0]))
        self.L(2, arr.replay(PROBE[7][1], dur(self, 2) - 0.3))
        self.L(3, FadeIn(res[1], shift=UP * 0.2), Indicate(arr.items[1], color=YELLOW))
        self.L(4, [FadeOut(res), FadeIn(miss)])


class Delete(Sec):
    SID = "delete"

    def body(self):
        t = title("Deleting: leave a tombstone", "from demo/out/probe.txt")
        arr = table8(S_FULL)
        bad = chip("if slot 5 became empty: get 28 stops at 5, and 28 is lost", RED, 20).move_to([0, -1.95, 0])
        tomb = chip("tombstone = deleted, but keep probing", DIM, 20).move_to([0, -1.95, 0])
        s1 = state(STATE[3])
        self.add(t, arr)
        self.L(0, 0.3)
        self.L(1, FadeIn(bad, shift=UP * 0.2), Create(x := hl(arr.items[5], RED)))
        self.L(2, [FadeOut(bad), FadeOut(x), FadeIn(tomb)])
        self.L(3, arr.replay(PROBE[8][1], dur(self, 3) - 0.8), [FadeOut(tomb), FadeIn(s1)])
        self.L(4, arr.replay(PROBE[9][1], dur(self, 4) - 0.3))
        self.L(5, arr.replay(PROBE[10][1], dur(self, 5) - 0.3))


class Grow(Sec):
    SID = "grow"

    def body(self):
        t = title("Insert 7: past 3/4, so grow to 16 and rehash")
        old = slots(8, 6.4, S_21)
        old.move_to([0, 1.6, 0])
        new = slots(16, 12.8)
        new.move_to([0, -0.75, 0])
        gl = chip("7 of 8 used > 3/4: grow to 16 slots", RED, 20).move_to([0, -2.15, 0])
        homes = chip("% 16 now:  12 -> 12   28 -> 12, probes to 13   21 -> 5", YELLOW, 20).move_to([0, -2.15, 0])
        tb = chip("each key inserted again; tombstones are dropped", DIM, 20).move_to([0, -2.15, 0])
        done = chip("the big cluster is gone: keep the load low", GREEN, 20).move_to([0, -2.15, 0])
        grow = PROBE[12][1][1:]                       # look old / set new pairs
        retry = PROBE[13][1]

        def copies(secs):
            pairs, pend = [], None
            for o in grow:
                if o["op"] == "cmp":
                    pend = o["i"]
                elif o["op"] == "set":
                    pairs.append((pend, o["i"], o["v"]))
            t_ = secs / len(pairs)
            anims = []
            for f, i, v in pairs:
                anims += [old.cmp(f, t=t_ * 0.45), new.set(i, v, t=t_ * 0.55)]
            return Succession(*anims, run_time=secs)
        self.add(t, old)
        self.L(0, old.replay(PROBE[11][1], dur(self, 0) - 0.3))
        self.L(1, [FadeOut(old.ptrs["probe"]), FadeOut(old.caption), FadeIn(new), FadeIn(gl)])
        self.L(2, [FadeOut(gl), FadeIn(homes)], copies(dur(self, 2) - 0.8))
        self.L(3, [FadeOut(homes), FadeIn(tb), old.animate.set_opacity(0.25)])
        self.L(4, new.replay(retry, dur(self, 4) - 0.3))
        self.L(5, [FadeOut(tb), FadeIn(done)])


# ---------------------------------------------------------------- load factor
class Load(Sec):
    SID = "load"

    def body(self):
        t = title("The load factor decides the cost", "measured on a small VPS  ·  demo/out/load.txt")
        lf = chip("load = used slots / capacity", BLUE, 22)
        kn = chip("Knuth, linear probing:  hit ~ (1 + 1/(1-a)) / 2     miss ~ (1 + 1/(1-a)^2) / 2", PURPLE, 20)
        tm = term(["$ ./hash load"] + out("load.txt"), 19, head=ENV)
        g = VGroup(lf, kn, tm).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(tm, 1)
        expl = chip("the cost explodes as the table fills: resize early", RED, 22).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(lf, shift=UP * 0.2))
        self.L(1, FadeIn(kn, shift=UP * 0.2))
        self.L(2, FadeIn(tm), show(tm, 1, 6), Create(b := hl(tm.lines[5], GREEN)))
        self.L(3, show(tm, 6, 7), Transform(b, hl(tm.lines[6], YELLOW)))
        self.L(4, show(tm, 7, 9), Transform(b, hl(VGroup(*tm.lines[7:9]), RED)))
        self.L(5, FadeOut(b), FadeIn(expl, shift=UP * 0.2))


class Clustering(Sec):
    SID = "clustering"

    def body(self):
        t = title("Primary clustering")
        arr = slots(12, 8.4, [None, 7, 15, 23, 31, 39, 47, None, None, 9, None, None])
        arr.move_to([0, 1.3, 0])
        cb = hl(VGroup(*arr.items[1:7]), RED)
        grows = chip("a key landing anywhere in a cluster extends it: big clusters grow faster", RED, 20)
        alts = bullet_list(["quadratic probing, double hashing: jump further away",
                            "Robin Hood hashing: even out the probe lengths"], PURPLE, 20)
        line = VGroup(*[box("u64", 1.0, 0.55, GREEN, size=16) for _ in range(8)]).arrange(RIGHT, buff=0.04)
        ll = T("one 64-byte cache line = 8 u64 keys: the next probes are almost free", 20, GREEN)
        cache = VGroup(line, ll).arrange(DOWN, buff=0.15)
        trade = chip("linear probing: more probes, but cheaper ones", YELLOW, 22)
        low = VGroup(grows, alts, cache, trade).arrange(DOWN, buff=0.25)
        fit(VGroup(arr, low).arrange(DOWN, buff=0.45))
        cb = hl(VGroup(*arr.items[1:7]), RED)
        self.add(t)
        self.L(0, FadeIn(arr), Create(cb))
        self.L(1, FadeIn(grows, shift=UP * 0.2), Succession(arr.cmp(3), arr.cmp(4), arr.cmp(5), arr.cmp(6), arr.set(7, 55), run_time=2.4))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in alts], lag_ratio=0.4, run_time=1.4))
        self.L(3, FadeIn(cache, shift=UP * 0.2))
        self.L(4, FadeIn(trade, shift=UP * 0.2))


HOME = ["fn home(h: Hash, k: u64, cap: usize) -> usize {",
        "    match h {",
        "        Hash::Mod => (k % cap as u64) as usize,",
        "        Hash::Fib => {",
        "            let bits = cap.trailing_zeros(); // cap is a power of two",
        "            (k.wrapping_mul(0x9E37_79B9_7F4A_7C15) >> (64 - bits)) as usize",
        "        }",
        "    }",
        "}"]


class BadHash(Sec):
    SID = "bad_hash"

    def body(self):
        t = title("A bad hash on patterned keys", "measured on a small VPS  ·  demo/out/badhash.txt")
        c = rs(HOME, 18, head="demo/hash.rs (excerpt)")
        tm = term(["$ ./hash badhash"] + out("badhash.txt"), 19, head=ENV)
        g = VGroup(c, tm).arrange(DOWN, buff=0.35)
        fit(g)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(tm), show(tm, 1, 2))
        self.L(2, Create(b := hl(c.lines[2], RED)))
        self.L(3, show(tm, 2, 3), Transform(b, hl(tm.lines[2], RED)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[3:6]), GREEN)))
        self.L(5, show(tm, 3, 4), Transform(b, hl(tm.lines[3], GREEN)))


def std_runs():
    """The two 'map a / map b' pairs: first from out/std.txt, second from the tail -2 run."""
    first = out("std.txt")[-2:]
    lines = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
    k = lines.index("$ ./hash std | tail -2")
    return first, lines[k + 1:k + 3]


class HashDos(Sec):
    SID = "hashdos"

    def body(self):
        t = title("Hash flooding, and the keyed defence")
        atk = chip("attacker picks keys that all collide: n inserts cost O(n^2)", RED, 21)
        y11 = chip("2011: one request of colliding form fields stalls many web frameworks", RED, 20)
        key = chip("defence: a keyed hash with a secret random key", GREEN, 21)
        rsd = chip("Rust HashMap default: SipHash 1-3, keyed by a RandomState", GREEN, 21)
        top = VGroup(atk, y11, key, rsd).arrange(DOWN, buff=0.2)
        a, b = std_runs()
        tm = term(["$ ./hash std | tail -2"] + a + ["$ ./hash std | tail -2"] + b, 19,
                  head=ENV + "  (first run: tail of ./hash std)")
        fit(VGroup(top, tm).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(atk, shift=UP * 0.2))
        self.L(2, FadeIn(y11, shift=UP * 0.2))
        self.L(3, FadeIn(key, shift=UP * 0.2))
        self.L(4, FadeIn(rsd, shift=UP * 0.2))
        self.L(5, FadeIn(tm, shift=UP * 0.2))


# ---------------------------------------------------------------- SwissTable
HB = ["/// Control byte value for an empty bucket.",
      "const EMPTY: u8 = 0b1111_1111;",
      "/// Control byte value for a deleted bucket.",
      "const DELETED: u8 = 0b1000_0000;",
      "fn h1(hash: u64) -> usize { hash as usize ... }",
      "fn h2(hash: u64) -> u8 {",
      "    let top7 = hash >> (MIN_HASH_LEN * 8 - 7);",
      "    (top7 & 0x7f) as u8 // truncation",
      "}"]


class Swiss(Sec):
    SID = "swiss"

    def body(self):
        t = title("Inside std's HashMap: a SwissTable")
        hb = chip("Rust 1.75 std -> hashbrown 0.14 (Google SwissTable port)", BLUE, 21)
        c = code(HB, 18, head="hashbrown v0.14.3 src/raw/mod.rs (excerpts, attributes omitted)", language="rust")
        ctrl_vals = ["FF", "2A", "FF", "80", "5C", "FF", "2A", "11", "FF", "FF", "73", "FF", "2A", "FF", "40", "FF"]
        ctrl = VGroup(*[box(v, 0.62, 0.55, DIM if v == "FF" else (RED if v == "80" else BLUE), size=16) for v in ctrl_vals]).arrange(RIGHT, buff=0.03)
        cl = T("one group = 16 control bytes = one SSE2 register (illustration: h2 = 2A)", 18, DIM).next_to(ctrl, DOWN, buff=0.15)
        grp = VGroup(ctrl, cl)
        probe = chip("no match + an empty byte: absent.  else next group, stride grows by 16 (triangular)", YELLOW, 19)
        load = chip("one slot in 8 kept empty: max load 7/8", GREEN, 21)
        g = VGroup(hb, c, grp, probe, load).arrange(DOWN, buff=0.22)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(hb, shift=UP * 0.2))
        self.L(1, FadeIn(grp))
        self.L(2, FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[0:4]), RED)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[4:9]), PURPLE)))
        hits = [k for k, v in enumerate(ctrl_vals) if v == "2A"]
        self.L(4, FadeOut(b), LaggedStart(*[Indicate(ctrl[k], color=YELLOW) for k in range(16)], lag_ratio=0.05, run_time=1.2),
               [ctrl[k][0].animate.set_stroke(GREEN) for k in hits])
        self.L(5, FadeIn(probe, shift=UP * 0.2))
        self.L(6, FadeIn(load, shift=UP * 0.2))


class StdCap(Sec):
    SID = "std_cap"

    def body(self):
        t = title("std's HashMap from the outside", "demo/out/std.txt")
        tm = term(["$ ./hash std"] + out("std.txt")[:-2], 18, head=ENV + "  (map keys lines omitted)")
        fit(tm)
        reveal(tm, 1)
        rule = chip("buckets: power of 2.  4 or 8 buckets keep 1 empty; from 16 on, 1/8 stays empty", PURPLE, 19)
        rule.move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 3), Create(b := hl(VGroup(*tm.lines[1:3]), BLUE)))
        self.L(2, show(tm, 3, 10), Transform(b, hl(VGroup(*tm.lines[3:9]), YELLOW)))
        self.L(3, FadeIn(rule, shift=UP * 0.2), Transform(b, hl(VGroup(*tm.lines[4:7]), PURPLE)))
        self.L(4, show(tm, 12, 15), Transform(b, hl(VGroup(*tm.lines[13:15]), GREEN)))
        self.L(5, Indicate(tm.lines[14], color=GREEN))


# ---------------------------------------------------------------- timing
def time_table():
    lines = out("time.txt")
    rows = [l.split() for l in lines[2:5]]   # n, ours ins, ours get, std ins, std get, mul ins, mul get
    hdr = ["keys", "ours", "std (SipHash)", "std + 1 multiply"]
    cols = [BLUE, RED, GREEN]
    widths = [2.2, 2.2, 3.4, 3.6]
    g = VGroup()
    hrow = VGroup(*[T(h, 22, DIM, weight="BOLD") for h in hdr])
    for k, m in enumerate(hrow):
        m.move_to([sum(widths[:k]) + widths[k] / 2, 0, 0])
    g.add(hrow)
    out_rows = []
    y = 0
    for r in rows:
        y -= 0.62
        vals = [r[0], r[2] + " ns", r[4] + " ns", r[6] + " ns"]
        row = VGroup()
        for k, v in enumerate(vals):
            m = T(v, 24, FG if k == 0 else cols[k - 1], mono=True)
            m.move_to([sum(widths[:k]) + widths[k] / 2, y, 0])
            row.add(m)
        g.add(row)
        out_rows.append(row)
    return g, out_rows


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Lookup cost per key", "measured on a small VPS  ·  demo/out/time.txt")
        tab, rows = time_table()
        cap = T("get, ns per lookup after inserting n random u64 keys (inserts: see the slides)", 18, DIM)
        g = VGroup(cap, tab).arrange(DOWN, buff=0.35)
        why = chip("SipHash costs more than the probing itself", RED, 20)
        cache = chip("1M keys: the table leaves the cache, every column rises", YELLOW, 20)
        rule = chip("keep the default for keys an attacker can choose; measure before swapping", GREEN, 20)
        low = VGroup(why, cache, rule).arrange(DOWN, buff=0.12)
        fit(VGroup(g, low).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(cap), FadeIn(tab[0]), LaggedStart(*[FadeIn(r[0]) for r in rows], lag_ratio=0.3, run_time=1.2))
        self.L(1, FadeIn(rows[0][1]), FadeIn(rows[0][2]), Create(b := hl(VGroup(rows[0][1], rows[0][2]), YELLOW)))
        self.L(2, FadeIn(why, shift=UP * 0.2))
        self.L(3, FadeIn(rows[0][3]), Transform(b, hl(rows[0][3], GREEN)))
        self.L(4, LaggedStart(*[FadeIn(VGroup(*r[1:])) for r in rows[1:]], lag_ratio=0.4, run_time=1.4),
               Transform(b, hl(VGroup(*rows[2][1:]), YELLOW)), FadeIn(cache, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- real systems, mistakes, recap
class Real(Sec):
    SID = "real"

    def body(self):
        t = title("Hash tables in real systems")
        items = bullet_list(["Rust HashMap / HashSet: SwissTable (hashbrown)",
                             "C++ unordered_map: chaining; references survive a rehash",
                             "Python dict: open addressing, perturbed probing, compact ordered entries",
                             "Linux include/linux/hashtable.h: arrays of hlist_head, intrusive chaining",
                             "databases: hash joins, buffer pool lookups, sized up front"], BLUE)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(FadeIn(items[0], shift=UP * 0.2), FadeIn(items[1], shift=UP * 0.2), lag_ratio=0.5, run_time=1.4))
        for k in range(2, 5):
            self.L(k, FadeIn(items[k], shift=UP * 0.2))


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = bullet_list(["1. relying on HashMap iteration order",
                             "2. deleting by emptying the slot (open addressing)",
                             "3. power-of-two table + modulo hash + patterned keys",
                             "4. a fast unkeyed hasher on keys from the network",
                             "5. Hash and Eq that disagree: equal keys must hash equal"], RED)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = bullet_list(["hash -> home slot; collisions are normal",
                             "linear probing: next slot until key or empty; deletes leave tombstones",
                             "load decides cost: miss 8.6 probes at 0.75, 168 at 0.95",
                             "hash quality: % on patterned keys 125 probes, Fibonacci 1",
                             "std HashMap: SwissTable, 16-byte groups, 7/8 load, SipHash keyed"], BLUE)
        nxt = chip("next: dsa06, insertion sort and merge sort, side by side", GREEN, 22)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
