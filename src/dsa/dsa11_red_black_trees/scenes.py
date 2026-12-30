"""dsa11 scenes. The tree animations replay the traces printed by demo/rb.rs (demo/out/*.txt) through
rbview.py; the numbers come from demo/out.txt. Everything was run on a small VPS (Ubuntu 24.04,
rustc 1.75, Xeon E5-2680 v4)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, Line, Rectangle,
    Transform, VGroup, Write,
)

from algo import load_trace
from kit import BLUE, DIM, FG, GREEN, PANEL, RED, YELLOW, Sec, T, box, chip, code, hl, title
from rbview import RbView

TOP, BOT = 2.5, -2.45
LIGHT = "#c9ced6"                                 # the outline of a black node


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


def foot(s, color=GREEN, y=-2.1):
    return chip(s, color, 25).move_to([0, y, 0])


def by_key(name):
    """One part per inserted key, without the comparisons."""
    parts, cur, key = [], [], None
    for o in load_trace(f"demo/out/{name}.txt"):
        k = o["key"] if o["op"] == "cmp" else key
        if k != key and cur:
            parts.append(cur)
            cur = []
        key = k
        cur.append(o)
    return [[o for o in p if o["op"] != "cmp"] for p in parts + [cur]]


def flat(parts):
    return [o for p in parts for o in p]


UNCLE, LINE, BEND, SEQ = (by_key(n) for n in ("uncle", "line", "bend", "seq"))
KINDS = [[o["op"] for o in p] for p in SEQ]
assert len(SEQ) == 15 and sum(o["op"] == "rot" for o in flat(SEQ)) == 9
assert KINDS[7] == ["link"] + ["color"] * 3 + ["rot"] + ["color"] * 2 == KINDS[11]
SHORT, LONG = (4, 2, 1), (4, 8, 10, 12, 14, 15)


class Replay(Sec):
    def play_ops(self, v, k, ops, *more):
        """Sentence k with trace ops, using its audio and most of the pause after it."""
        self.L(k, [v.replay(ops, self._sents[k]["dur"] + 0.45), *more])

    def look(self, v, k, *keys, color=YELLOW, one_by_one=False):
        t = min(1.0, (self._sents[k]["dur"] + 0.4) / len(keys)) if one_by_one else 1.0
        an = [Indicate(v.nodes[x], color=color, scale_factor=1.35, run_time=t) for x in keys]
        self.L(k, *(an if one_by_one else [an]))

    def rest(self, a, b):
        """Sentences a..b-1 with nothing moving."""
        for k in range(a, b):
            self.L(k)


def seq_view(n, **kw):
    """The tree of 1..15 after the first n numbers."""
    a = dict(width=12.4, top=2.0, level=0.75, r=0.3, size=20)
    a.update(kw)
    v = RbView(range(1, 16), **a)
    return v.jump(flat(SEQ[:n])) if n else v


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  11", 20, BLUE, weight="BOLD")
        big = T("Red-black trees", 56, weight="BOLD")
        r = Circle(radius=0.6).set_stroke(RED, 5).set_fill("#a32f2f", 1)
        b = Circle(radius=0.6).set_stroke(LIGHT, 5).set_fill("#050608", 1)
        two = row(r, b, buff=1.2)
        use = row(chip("Linux kernel", BLUE, 26), chip("C++ library", BLUE, 26), buff=0.8)
        fit(stack(kick, big, two, use, buff=0.65), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(r), FadeIn(b))
        self.L(5)
        self.L(6, Indicate(big, color=RED))
        self.L(7, up(use[0]), up(use[1]))
        self.L(8)
        self.L(9)


class Rules(Replay):
    SID = "rules"

    def body(self):
        t = title("Two rules")
        v = seq_view(15, level=0.66, r=0.28, size=19)
        r1 = chip("no red below red", RED, 24)
        r2 = chip("same number of blacks on every way down", LIGHT, 24)
        row(r1, r2, buff=0.6).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(v))
        self.rest(1, 4)
        self.L(4, up(r1))
        self.look(v, 5, 8, 12, 13, 15, color=RED)
        self.L(6)
        self.L(7)
        self.L(8, up(r2))
        self.look(v, 9, 4, 2, 1, one_by_one=True)
        self.look(v, 10, 4, 10, 9, one_by_one=True)
        self.look(v, 11, 8, color=RED)


class Twice(Replay):
    SID = "twice"

    def body(self):
        t = title("Never more than twice as long")
        v = seq_view(15, level=0.66, r=0.28, size=19)
        a, b = chip("shortest: 3", GREEN, 25), chip("longest: 6", YELLOW, 25)
        row(a, b, buff=0.8).move_to([-2.6, -2.15, 0])
        self.add(t, v)
        self.L(0)
        self.look(v, 1, *SHORT, color=GREEN, one_by_one=True)
        self.L(2, up(a))
        self.L(3)
        self.look(v, 4, *LONG, one_by_one=True)
        self.L(5, up(b))
        self.rest(6, 8)
        self.L(8, [Indicate(a, color=GREEN), Indicate(b, color=YELLOW)])
        self.L(9)
        self.L(10)


class NewRed(Replay):
    SID = "newred"

    def body(self):
        t = title("Red or black?")
        cap = T("a small example (hand-made)", 18, DIM).move_to([0, 2.45, 0])
        v = RbView([10, 20, 40, 60], width=8.0, top=1.7, level=1.2, r=0.45, size=28).jump(
            flat(UNCLE[:3]) + [{"op": "color", "node": k, "to": "Black"} for k in (20, 60)])
        bad, good = foot("one black too many on the left", RED), foot("red: the counts stay the same", GREEN)
        self.add(t)
        self.L(0, [FadeIn(v), FadeIn(cap)])
        self.L(1)
        self.play_ops(v, 2, [{"op": "link", "parent": 20, "child": 10}, {"op": "color", "node": 10, "to": "Black"}])
        self.L(3, up(bad))
        self.L(4)
        self.L(5)
        self.play_ops(v, 6, [{"op": "color", "node": 10, "to": "Red"}], FadeOut(bad))
        self.L(7, up(good))
        self.L(8)
        self.look(v, 9, 20)
        self.L(10)


class Uncle(Replay):
    SID = "uncle"

    def body(self):
        t = title("A red uncle: only paint", "replayed from demo/out/uncle.txt")
        v = RbView([10, 20, 40, 60], width=8.0, top=1.6, level=1.2, r=0.45, size=28).jump(flat(UNCLE[:3]))
        o = UNCLE[3]
        assert [x["op"] for x in o] == ["link"] + ["color"] * 4
        f = foot("no rotation, just paint")
        self.add(t)
        self.L(0, FadeIn(v))
        self.L(1)
        self.play_ops(v, 2, o[:1])
        self.look(v, 3, 20, 10)
        self.look(v, 4, 60)
        self.L(5)
        self.L(6)
        self.play_ops(v, 7, o[1:3])
        self.play_ops(v, 8, o[3:4])
        self.L(9)
        self.play_ops(v, 10, o[4:])
        self.L(11, up(f))
        self.L(12)


def small(ops):
    return RbView([10, 20, 30], width=7.0, top=1.6, level=1.2, r=0.45, size=28).jump(ops)


class LineScene(Replay):
    SID = "line"

    def body(self):
        t = title("A black uncle: rotate", "replayed from demo/out/line.txt")
        v = small(flat(LINE[:2]))
        o = LINE[2]
        assert [x["op"] for x in o] == ["link", "rot", "color", "color"]
        nob = T("nobody here", 24, DIM).move_to([4.6, 0.4, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(v))
        self.play_ops(v, 2, o[:1])
        self.L(3, FadeIn(nob))
        self.L(4)
        self.L(5)
        self.play_ops(v, 6, o[1:2], FadeOut(nob))
        self.play_ops(v, 7, o[2:])
        self.L(8, up(foot("no red below red, and the counts are equal")))
        self.L(9)


class Bend(Replay):
    SID = "bend"

    def body(self):
        t = title("A bend", "replayed from demo/out/bend.txt")
        v = small(flat(BEND[:2]))
        o = BEND[2]
        assert [x["op"] for x in o] == ["link", "rot", "rot", "color", "color"]
        q = row(chip("AVL: how deep are you?", BLUE, 24), chip("red-black: what colour is your uncle?", RED, 24),
                buff=0.6).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(v))
        self.play_ops(v, 1, o[:1])
        self.L(2)
        self.play_ops(v, 3, o[1:2])
        self.play_ops(v, 4, o[2:3])
        self.play_ops(v, 5, o[3:])
        self.L(6)
        self.L(7)
        self.L(8, up(q[0]))
        self.L(9, up(q[1]))
        self.L(10)


class Code(Sec):
    SID = "code"

    def body(self):
        t = title("The repair in Rust")
        c = code(["while self.is_red(self.nodes[n].parent) {",
                  "    if self.is_red(uncle) {",
                  "        self.paint(parent, Black);",
                  "        self.paint(uncle, Black);",
                  "        self.paint(grandpa, Red);",
                  "        n = grandpa;",
                  "    } else {",
                  "        self.rotate(grandpa, 1 - side);",
                  "        break;",
                  "    }",
                  "}"], 25, head="demo/rb.rs, repair  (simplified: the bend and two paints are left out)", language="rust")
        fit(c)
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[0], BLUE)))
        self.L(2, Transform(b, hl(VGroup(*L[1:5]), RED)))
        self.L(3, Transform(b, hl(L[5])))
        self.L(4)
        self.L(5)
        self.L(6, Transform(b, hl(L[7], GREEN)))
        self.L(7, Transform(b, hl(L[8], GREEN)))
        self.L(8, FadeOut(b))
        self.L(9)


class SeqA(Replay):
    SID = "seq_a"

    def body(self):
        v = seq_view(0)
        s = T("replayed from demo/out/seq.txt", 20, DIM).move_to([0, -2.3, 0])
        self.add(title("One to fifteen, in order"), v)
        self.L(0)
        self.L(1, FadeIn(s))
        self.play_ops(v, 2, flat(SEQ[:2]), FadeOut(s, run_time=0.5))
        self.play_ops(v, 3, SEQ[2][:1])
        self.play_ops(v, 4, SEQ[2][1:])
        self.play_ops(v, 5, SEQ[3][:1])
        self.play_ops(v, 6, SEQ[3][1:])
        self.play_ops(v, 7, SEQ[4][:1])
        self.play_ops(v, 8, SEQ[4][1:])
        self.play_ops(v, 9, SEQ[5])
        self.L(10)
        self.L(11)
        self.L(12)


class Eight(Replay):
    SID = "eight"

    def body(self):
        v = seq_view(6)
        o = SEQ[7]
        self.add(title("The problem climbs up"), v)
        self.play_ops(v, 0, SEQ[6])
        self.L(1)
        self.play_ops(v, 2, o[:1])
        self.play_ops(v, 3, o[1:3])
        self.play_ops(v, 4, o[3:4])
        # after the paint: 6 is red, below 4, which is red too
        self.look(v, 5, 4, 6)
        self.L(6)
        self.L(7)
        self.look(v, 8, 1)
        self.L(9)
        self.play_ops(v, 10, o[4:5])
        self.play_ops(v, 11, o[5:])
        self.L(12)


class SeqB(Replay):
    SID = "seq_b"

    def body(self):
        v = seq_view(8)
        o = SEQ[11]
        self.add(title("One to fifteen, in order"), v)
        self.L(0)
        self.play_ops(v, 1, SEQ[8])
        self.play_ops(v, 2, SEQ[9][:4])
        self.play_ops(v, 3, SEQ[9][4:])
        self.play_ops(v, 4, SEQ[10])
        self.play_ops(v, 5, o[:1])
        self.play_ops(v, 6, o[1:4])
        self.play_ops(v, 7, o[4:])
        self.L(8)
        self.L(9, up(row(chip("paint", RED, 26), chip("rotate", GREEN, 26), buff=0.6).move_to([-3.4, -2.1, 0])))


class SeqC(Replay):
    SID = "seq_c"

    def body(self):
        v = seq_view(12)
        self.add(title("One to fifteen, in order"), v)
        self.L(0)
        self.play_ops(v, 1, SEQ[12])
        self.play_ops(v, 2, SEQ[13])
        self.play_ops(v, 3, SEQ[14])
        self.rest(4, 8)
        self.L(8, up(chip("15 numbers, 9 rotations", GREEN, 25).move_to([-3.4, -2.1, 0])))
        self.L(9)


def perfect(x, width, top, level, r, size):
    """The AVL tree of 1..15 from dsa10: a perfect tree with four levels."""
    dx = width / 15
    pos = {k: [x - width / 2 + dx * (k - 0.5), top - level * d, 0]
           for d in range(4) for k in range(2 ** (3 - d), 16, 2 ** (4 - d))}
    g = VGroup()
    for d in range(1, 4):
        half = 2 ** (3 - d)
        for k in range(half, 16, 2 * half):
            par = k + half if k + half in pos and pos[k + half][1] == top - level * (d - 1) else k - half
            g.add(Line(pos[par], pos[k], color=DIM, stroke_width=3))
    for k, p in pos.items():
        c = Circle(radius=r).set_stroke(BLUE, 3).set_fill(PANEL, 1).move_to(p)
        g.add(VGroup(c, T(str(k), size, FG, mono=True).move_to(p)))
    return g


class Cousins(Sec):
    SID = "cousins"

    def body(self):
        t = title("The same fifteen numbers")
        a = perfect(-3.5, 6.4, 1.3, 0.75, 0.2, 14)
        b = seq_view(15, width=6.4, x=3.5, top=1.3, level=0.52, r=0.2, size=14)
        na = T("AVL tree", 26, BLUE, weight="BOLD").move_to([-3.5, 2.05, 0])
        nb = T("red-black tree", 26, RED, weight="BOLD").move_to([3.5, 2.05, 0])
        ca = chip("4 levels, 11 rotations", BLUE, 23).move_to([-3.5, -2.15, 0])
        cb = chip("6 levels, 9 rotations", RED, 23).move_to([3.5, -2.15, 0])
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(na)])
        self.L(2, up(ca))
        self.L(3, [FadeIn(b), FadeIn(nb)], up(cb))
        for k in range(4, 9):
            self.L(k)
        self.L(9)


def hbar(name, v, color, y, scale=0.17, x0=-3.4):
    r = Rectangle(width=v * scale, height=0.5, stroke_width=0).set_fill(color, 0.9)
    r.move_to([x0 + r.width / 2, y, 0])
    return VGroup(T(name, 24).next_to([x0, y, 0], LEFT, buff=0.3), r, T(f"{v} levels", 24, FG).next_to(r, RIGHT, buff=0.25))


class Million(Sec):
    SID = "million"

    def body(self):
        t = title("A million numbers", "the deepest way down (small VPS, rustc 1.75)")
        h1 = T("shuffled", 26, GREEN, weight="BOLD").move_to([-5.6, 1.55, 0])
        h2 = T("sorted", 26, YELLOW, weight="BOLD").move_to([-5.6, -0.55, 0])
        s = [hbar("AVL", 24, BLUE, 0.95), hbar("red-black", 24, RED, 0.25)]
        o = [hbar("AVL", 20, BLUE, -1.15), hbar("red-black", 37, RED, -1.85)]

        def grow(r):
            return [FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2])]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(h1), grow(s[0]) + grow(s[1]))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(h2))
        self.L(5, grow(o[0]), grow(o[1]))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)


class Where(Sec):
    SID = "where"

    def body(self):
        t = title("Which one?")
        a = box("AVL tree", 5.4, 1.3, BLUE, 28, sub="you mostly search", subsize=21)
        b = box("red-black tree", 5.4, 1.3, RED, 28, sub="you add and remove a lot", subsize=21)
        k = chip("Linux kernel: epoll", RED, 25)
        m = chip("C++: std::map", RED, 25)
        fit(stack(row(a, b, buff=1.0), row(k, m, buff=0.8), buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b))
        self.L(3)
        self.L(4, up(k))
        self.L(5, up(m))
        self.L(6)
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 11.0, 0.72, c, size=23) for s, c in (
            ("no red below red, same number of blacks on every way", LIGHT),
            ("longest way: at most twice the shortest", GREEN),
            ("a new number is red", RED),
            ("red uncle: paint.   black uncle: rotate", YELLOW),
            ("a bit deeper than AVL, a bit less work", BLUE))], buff=0.2)
        n = T("Next: B-trees", 23, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for k in range(5):
            self.L(k + 1, up(g[k]))
        self.L(6)
        self.L(7, up(n))
