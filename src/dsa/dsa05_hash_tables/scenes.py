"""dsa05 scenes. The arrays replay demo/out/probe.txt (printed by demo/hash.rs); the numbers come from
demo/out/{load,badhash,std,time}.txt. Everything was run on a small VPS (Ubuntu 24.04, rustc 1.75,
Xeon E5-2680 v4)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart, Line,
    ManimColor, Rectangle, Succession, VGroup, Write, interpolate_color,
)

from algo import Array, MoveTo, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

VPS = "small VPS, rustc 1.75"
REPLAY = "replayed from demo/out/probe.txt"
TOP, BOT = 2.5, -2.5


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


def segments(ops):
    """One list per 'note' op (the note stays the first op)."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append([])
        segs[-1].append(o)
    return segs


def slots(n, width, values=None, grey=(), size=None):
    """An n-slot cells Array; None shows an empty slot (a dot)."""
    values = values or [None] * n
    a = Array([v if isinstance(v, int) else 0 for v in values], style="cells", width=width, size=size)
    for k, v in enumerate(values):
        it = a.items[k]
        it[1].become(T("·" if v is None else str(v), a.size, DIM if v is None else FG, mono=True).move_to(it[0]))
        if k in grey:
            it[0].set_stroke(DIM).set_fill(interpolate_color(ManimColor(PANEL), ManimColor(DIM), 0.35), 1)
    return a


def table(values=None, y=0.35):
    return slots(8, 8.4, values).move_to([0, y, 0])


def foot(s, color=GREEN):
    return chip(s, color, 26).move_to([0, -2.0, 0])


# 0-5 insert 12 20 5 28 14 3 | 6 get 28 | 7 get 36 | 8 remove 20 | 9 get 28 again | 10 insert 21
# 11 insert 7 (old table) | 12 grow (look old, set new) | 13 insert 7 again | 14 done
P = segments(load_trace("demo/out/probe.txt"))
FULL = [14, None, None, 3, 12, 20, 5, 28]
WITH21 = [14, None, None, 3, 12, 21, 5, 28]


class Replay(Sec):
    def play_ops(self, arr, k, ops, **kw):
        """Sentence k with trace ops, using its audio and most of the pause after it."""
        self.L(k, arr.replay(ops, self._sents[k]["dur"] + 0.45, **kw))


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  05", 20, BLUE, weight="BOLD")
        big = T("One reach, and there it is", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        fit(stack(kick, big, bar), top=3.3, bottom=0.7)
        arr = slots(8, 8.4, [None, 41, None, 7, 12, None, 30, None]).move_to([0, -0.9, 0])
        two = VGroup(box("coat", 1.4, 0.6, RED, 22), box("coat", 1.4, 0.6, RED, 22)).arrange(RIGHT, buff=0.3)
        two.move_to([arr.items[4].get_x(), 0.25, 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, LaggedStart(*[FadeIn(i) for i in arr.items], lag_ratio=0.15, run_time=1.8))
        self.L(2, 1.5, Indicate(arr.items[4], color=GREEN))
        self.L(3)
        self.L(4)
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(two, shift=DOWN * 0.2))


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("The slow way")
        arr = slots(8, 8.4, [41, 7, 30, 19, 28, 3, 55, 14]).move_to([0, 0.8, 0])
        want = chip("looking for 28", YELLOW, 26).move_to([0, -0.9, 0])
        q = chip("could the key tell us the position?", GREEN, 28).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(arr))
        self.L(2)
        self.L(3, FadeIn(want, run_time=0.6), arr.cmp(0, t=1.2))
        self.L(4, arr.cmp(1, t=1.2))
        self.L(5, Succession(arr.cmp(2, t=0.9), arr.cmp(3, t=0.9)))
        self.L(6)
        self.L(7, FadeIn(arr.pointer("slot 4", 4, GREEN), run_time=0.6), Indicate(arr.items[4], color=GREEN))
        self.L(8, up(q))


class Home(Sec):
    SID = "home"

    def body(self):
        t = title("From a key to a place")
        flow = row(box("key", 2.2, 1.0, BLUE, 26), box("hash function", 3.4, 1.0, PURPLE, 26), box("number", 2.2, 1.0, YELLOW, 26), buff=1.2)
        flow.move_to([0, 1.75, 0])
        a1, a2 = arrow(flow[0], flow[1], how="right"), arrow(flow[1], flow[2], how="right")
        arr = table(y=-0.95)
        rule = T("key % 8  =  what's left over", 28, PURPLE, mono=True).move_to([0, 0.55, 0])
        ex = T("28 % 8  =  4", 28, YELLOW, mono=True).move_to(rule)
        h = T("home of 28", 24, GREEN).move_to([arr.items[4].get_x(), -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(flow[1]))
        self.L(1, FadeIn(flow[0], run_time=0.6), GrowArrow(a1, run_time=0.6), GrowArrow(a2, run_time=0.6), FadeIn(flow[2], run_time=0.6))
        self.L(2)
        self.L(3, FadeIn(arr))
        self.L(4)
        self.L(5, up(rule))
        self.L(6, [FadeOut(rule), FadeIn(ex)])
        self.L(7, arr.set(4, 28, t=1.2), FadeIn(h))
        self.L(8)
        self.L(9)


class Collide(Sec):
    SID = "collide"

    def body(self):
        t = title("Two keys, one home")
        arr = table([None, None, None, None, 28, 20, None, None], y=-0.35)
        arr.items[5][1].become(T("·", arr.size, DIM, mono=True).move_to(arr.items[5][0]))
        ks = VGroup(box("28", 1.2, 0.7, BLUE, 26), box("12", 1.2, 0.7, RED, 26)).arrange(RIGHT, buff=1.6)
        ks.move_to([arr.items[4].get_x(), 1.65, 0])
        ars = VGroup(*[arrow(k, arr.items[4], how="down", color=c) for k, c in zip(ks, (BLUE, RED))])
        odds = chip("4 random keys in 8 slots:  59% chance of a collision", YELLOW, 26).move_to([0, -2.0, 0])
        plan = chip("taken?  try the next slot", GREEN, 28).move_to([0, -2.0, 0])
        self.add(t, arr)
        self.L(0, FadeIn(ks[0], run_time=0.7), GrowArrow(ars[0]))
        self.L(1, FadeIn(ks[1], run_time=0.7), GrowArrow(ars[1]))
        self.L(2, 1.8, Indicate(arr.items[4], color=RED))
        self.L(3)
        self.L(4)
        self.L(5, up(odds))
        self.L(6, FadeOut(odds))
        self.L(7, [up(plan), FadeOut(ars[1])], ks[1].animate.next_to(arr.items[5], UP, buff=0.3))
        self.L(8, ks[1].animate.next_to(arr.items[6], UP, buff=0.3))
        over = [[arr.items[k].get_x(), arr.items[k].get_top()[1] + 0.65, 0] for k in (7, 0)]     # two moves in one sentence
        self.L(9, MoveTo(ks[1], over[0]), MoveTo(ks[1], over[1]))
        self.L(10)


class InsertA(Replay):
    SID = "insert_a"

    def body(self):
        t = title("Putting keys in", REPLAY)
        arr = table()
        lg = row(chip("yellow = looking", YELLOW, 24), chip("purple = writing", PURPLE, 24)).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, up(lg[0]), 1.0, up(lg[1]))
        self.play_ops(arr, 2, P[0][:3])
        self.play_ops(arr, 3, P[0][3:])
        self.play_ops(arr, 4, P[1][:3])
        self.play_ops(arr, 5, P[1][3:])
        self.play_ops(arr, 6, P[2][:3])
        self.play_ops(arr, 7, P[2][3:])
        self.L(8)
        self.L(9)
        self.L(10, Indicate(arr.items[5], color=RED))


class InsertB(Replay):
    SID = "insert_b"

    def body(self):
        t = title("The row fills up", REPLAY)
        arr = table([None, None, None, None, 12, 20, 5, None])
        self.add(t, arr)
        self.play_ops(arr, 0, P[3][:3])
        self.play_ops(arr, 1, P[3][3:])
        self.play_ops(arr, 2, P[4][:5])
        self.play_ops(arr, 3, P[4][5:])
        self.play_ops(arr, 4, P[5])
        self.L(5)
        self.L(6, [Create(hl(VGroup(*arr.items[3:8]), RED)), Create(hl(arr.items[0], RED))])
        self.L(7, up(foot("a cluster: full slots in a row", RED)))
        self.L(8)


class Find(Replay):
    SID = "find"

    def body(self):
        t = title("Finding 28", REPLAY)
        arr = table(FULL)
        self.add(t, arr)
        self.L(0)
        self.play_ops(arr, 1, P[6][:3])
        self.L(2)
        self.play_ops(arr, 3, P[6][3:10])       # the last op only takes the green away again
        self.L(4)
        self.L(5, up(foot("found after 4 looks")))
        self.L(6)
        self.L(7)


class Miss(Replay):
    SID = "miss"

    def body(self):
        t = title("Looking for 36", REPLAY)
        arr = table(FULL)
        f = foot("an empty slot means: it's not here", YELLOW)
        self.add(t, arr)
        self.L(0)
        self.play_ops(arr, 1, P[7][:3])
        self.play_ops(arr, 2, P[7][3:9])
        self.play_ops(arr, 3, P[7][9:11])
        self.play_ops(arr, 4, P[7][11:])
        self.L(5, Create(hl(arr.items[1], YELLOW)))
        self.L(6)
        self.L(7)
        self.L(8, up(f))
        self.L(9)


class CodeFind(Sec):
    SID = "code"

    def body(self):
        t = title("The walk in Rust")
        c = code(["loop {",
                  "    match self.slots[i] {",
                  "        Slot::Empty => return None,",
                  "        Slot::Full(key, _) if key == k => return Some(i),",
                  "        _ => i = (i + 1) & mask,",
                  "    }",
                  "}"], 28, head="demo/hash.rs, find  (shortened: the counting is left out)", language="rust")
        fit(c, bottom=-1.4)
        f = chip("insert: the same walk, then a write", PURPLE, 26).move_to([0, -2.0, 0])
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[1])))
        self.L(2, FadeOut(b, run_time=0.5), Create(b := hl(L[2], RED), run_time=0.8))
        self.L(3, FadeOut(b, run_time=0.5), Create(b := hl(L[3], GREEN), run_time=0.8))
        self.L(4, FadeOut(b, run_time=0.5), Create(b := hl(L[4], YELLOW), run_time=0.8))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(b))
        self.L(9, up(f))


class Delete(Sec):
    SID = "delete"

    def body(self):
        t = title("What if we just emptied the slot?")
        arr = table(FULL)
        f = foot("28 is lost, but it's still there", RED)
        self.add(t, arr)
        self.L(0)
        self.L(1, 1.0, arr.items[5][1].animate.set_opacity(0), Create(hl(arr.items[5], RED), run_time=0.7))
        self.L(2, 1.2, Indicate(arr.items[7], color=GREEN))
        self.L(3, arr.ptr("probe", 4, t=0.6), arr.cmp(4, t=1.0), arr.ptr("probe", 5, t=0.7), arr.cmp(5, t=1.0))
        self.L(4)
        self.L(5, Indicate(arr.items[7], color=GREEN))
        self.L(6, up(f))
        self.L(7)


class Tomb(Replay):
    SID = "tomb"

    def body(self):
        t = title("Leave a sign", REPLAY)
        arr = table(FULL)
        f = foot("grey: nobody here, keep walking", DIM)
        self.add(t, arr)
        self.L(0)
        self.play_ops(arr, 1, P[8])
        self.L(2, up(f))
        self.L(3)
        self.play_ops(arr, 4, P[9][:3])
        self.play_ops(arr, 5, P[9][3:10])
        self.play_ops(arr, 6, P[9][10:] + P[10][:3])
        self.play_ops(arr, 7, P[10][3:11])
        self.play_ops(arr, 8, P[10][11:])


class Grow(Replay):
    SID = "grow"

    def body(self):
        t = title("A bigger table")
        old = slots(8, 6.6, WITH21).move_to([0, 1.45, 0])
        new = slots(16, 12.8).move_to([0, -1.05, 0])
        lim = chip("7 of 8 is more than three quarters", RED, 26).move_to([0, -1.05, 0])
        pairs, look = [], None
        for o in P[12][1:]:
            if o["op"] == "cmp":
                look = o["i"]
            else:
                pairs.append((look, o["i"], o["v"]))

        def move(part, secs):
            s = secs / len(part)
            an = []
            for f, i, v in part:
                an += [old.cmp(f, t=s * 0.45), new.set(i, v, t=s * 0.55)]
            return Succession(*an, run_time=secs)
        self.add(t, old)
        self.play_ops(old, 0, P[11][:3])
        self.play_ops(old, 1, P[11][3:])
        self.L(2, up(lim))
        self.L(3, [FadeOut(lim), FadeOut(old.ptrs["probe"]), FadeOut(old.caption)], FadeIn(new))
        self.L(4)
        self.L(5, move(pairs[:2], self._sents[5]["dur"] + 0.4))
        self.L(6, move(pairs[2:], self._sents[6]["dur"] + 0.6))
        self.play_ops(new, 7, P[13])
        self.L(8)


def hbars(items, wmax, y0, dy, x0=-3.0):
    """[(name, value, colour, text)] -> rows (label, bar, value), bars to one scale."""
    top, g = max(v for _, v, _, _ in items), VGroup()
    for k, (n, v, c, s) in enumerate(items):
        y = y0 - k * dy
        r = Rectangle(width=max(0.04, wmax * v / top), height=0.65, stroke_width=0).set_fill(c, 0.9)
        r.move_to([x0, y, 0], aligned_edge=LEFT)
        g.add(VGroup(T(n, 24, FG).next_to([x0, y, 0], LEFT, buff=0.3), r, T(s, 24, c).next_to(r, RIGHT, buff=0.25)))
    return g


def grow(r):
    return [GrowFromEdge(r[1], LEFT), FadeIn(r[2])]


class Load(Sec):
    SID = "load"

    def body(self):
        t = title("How full is too full?", "looks to find out a key isn't there  ·  65536 slots, " + VPS)
        g = hbars([("half full", 2.51, GREEN, "2.5"), ("three quarters", 8.58, YELLOW, "8.6"), ("95% full", 168.47, RED, "168")],
                  7.0, 1.4, 1.1)
        f = foot("keep some room, and grow early")
        self.L(0, FadeIn(t[0]))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(t[1]), [FadeIn(r[0]) for r in g])
        self.L(4, grow(g[0]))
        self.L(5, grow(g[1]))
        self.L(6, [GrowFromEdge(g[2][1], LEFT, run_time=2.5), FadeIn(g[2][2], run_time=2.5)])
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)
        self.L(11, up(f))


class BadHash(Sec):
    SID = "badhash"

    def body(self):
        t = title("A thousand keys with a pattern", "4096 slots, drawn to scale")
        W, N = 12.0, 4096

        def strip(y):
            return Rectangle(width=W, height=0.8, color=DIM, stroke_width=2).set_fill(PANEL, 1).move_to([0, y, 0])
        s1, s2 = strip(1.15), strip(-1.15)
        # k % 4096 for 0, 1024, 2048, ...: four homes, and a run of 250 keys behind each one
        runs = VGroup(*[Rectangle(width=W * 250 / N, height=0.8, stroke_width=0).set_fill(RED, 0.9)
                        .move_to([-W / 2 + W * h / N, 1.15, 0], aligned_edge=LEFT) for h in (0, 1024, 2048, 3072)])
        # the demo's Fibonacci hash, for every tenth of the same keys
        homes = [((k * 1024 * 0x9E3779B97F4A7C15) % 2**64) >> 52 for k in range(0, 1000, 10)]
        ticks = VGroup(*[Line([0, -0.4, 0], [0, 0.4, 0], color=GREEN, stroke_width=2).move_to([-W / 2 + W * (h + 0.5) / N, -1.15, 0]) for h in homes])
        l1 = T("divide by the size:  4 homes, 125 steps on average", 24, RED).next_to(s1, DOWN, buff=0.2)
        l2 = T("mix first:  1000 homes, 1 step  (every tenth key drawn)", 24, GREEN).next_to(s2, DOWN, buff=0.2)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(t))
        self.L(3, FadeIn(s1))
        self.L(4)
        self.L(5, LaggedStart(*[GrowFromEdge(r, LEFT) for r in runs], lag_ratio=0.3, run_time=2))
        self.L(6, up(l1))
        self.L(7, FadeIn(s2))
        self.L(8, FadeIn(ticks, run_time=1.5), up(l2))
        self.L(9)


class Attack(Sec):
    SID = "attack"

    def body(self):
        t = title("Collisions on purpose")
        atk = row(box("an attacker", 3.0, 1.0, RED, 26), box("one home slot", 3.4, 1.0, YELLOW, 26), buff=3.2).move_to([0, 1.7, 0])
        ars = VGroup(*[Line(atk[0].get_right() + [0.1, d, 0], atk[1].get_left() + [-0.1, d, 0], color=RED, stroke_width=5).add_tip(tip_length=0.2)
                       for d in (0.3, 0, -0.3)])
        fix = chip("Rust's HashMap: a secret random number in every hash", GREEN, 26).move_to([0, 0.35, 0])
        ls = Path("demo/out/std.txt").read_text(encoding="utf-8").splitlines()[-2:]
        tm = term(ls, 24, head="./hash std  (last two lines, " + VPS + ")").move_to([0, -1.35, 0])
        self.add(t)
        self.L(0, FadeIn(atk[0]))
        self.L(1, FadeIn(atk[1], run_time=0.7), LaggedStart(*[Create(a) for a in ars], lag_ratio=0.4, run_time=1.6))
        self.L(2)
        self.L(3)
        self.L(4, up(fix))
        self.L(5)
        self.L(6, FadeIn(tm))
        self.L(7)
        self.L(8)


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What the safety costs", "one lookup, 1000 keys  ·  " + VPS)
        g = hbars([("our table", 17.0, BLUE, "17 ns"), ("Rust's HashMap", 29.2, YELLOW, "29 ns"), ("with a simple hash", 5.1, GREEN, "5 ns")],
                  6.5, 1.4, 1.1, x0=-2.6)
        trick = VGroup(*[Rectangle(width=0.5, height=0.5, color=BLUE, stroke_width=2).set_fill(PANEL, 1) for _ in range(16)]).arrange(RIGHT, buff=0.04)
        trick.move_to([0, -1.75, 0])
        lab = T("16 slots checked in one go", 22, YELLOW).next_to(trick, DOWN, buff=0.2)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(g[0][0], run_time=0.6), grow(g[0]))
        self.L(2, FadeIn(g[1][0], run_time=0.5), grow(g[1]))
        self.L(3)
        self.L(4, FadeIn(g[2][0], run_time=0.6), grow(g[2]))
        self.L(5, FadeIn(trick), 0.8, [Create(hl(trick, YELLOW)), FadeIn(lab)])
        self.L(6)
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = VGroup(chip("the key tells you where to look", BLUE, 26),
                       chip("taken?  walk to the next slot", YELLOW, 26),
                       chip("removing leaves a sign", DIM, 26),
                       chip("keep some room in the table", GREEN, 26),
                       chip("mix the keys well", PURPLE, 26)).arrange(DOWN, buff=0.28)
        nxt = T("Next: dsa06, insertion sort and merge sort", 24, DIM)
        fit(stack(items, nxt, buff=0.5))
        self.L(0, FadeIn(t))
        for k in range(5):
            self.L(k + 1, up(items[k]))
        self.L(6)
        self.L(7, FadeIn(nxt))
