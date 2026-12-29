"""dsa10 scenes. The tree animations replay the traces printed by demo/avl.rs (demo/out/*.txt) through
avlview.py; the numbers come from demo/out.txt. Everything was run on a small VPS (Ubuntu 24.04,
rustc 1.75, Xeon E5-2680 v4). The small number at a node is height(right) - height(left)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart, Line,
    Rectangle, Rotate, Transform, VGroup, Write,
)

from algo import load_trace
from avlview import AvlView
from kit import BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, box, cells, chip, code, hl, title

VPS = "small VPS, rustc 1.75"
TOP, BOT = 2.5, -2.5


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


def foot(s, color=GREEN):
    return chip(s, color, 26).move_to([0, -2.0, 0])


def trace(name):
    return load_trace(f"demo/out/{name}.txt")


def by_key(ops):
    """One part per inserted key: a part ends before the first op about the next key."""
    parts, cur, key = [], [], None
    for o in ops:
        k = o["key"] if o["op"] == "cmp" else key
        if k != key and cur:
            parts.append(cur)
            cur = []
        key = k
        cur.append(o)
    return parts + [cur]


def flat(parts):
    return [o for p in parts for o in p]


def quiet(ops):
    """The trace without its comparisons."""
    return [o for o in ops if o["op"] != "cmp"]


def cut(ops):
    """(the new number and the checks, the rotation, the checks after it), without comparisons."""
    ops = quiet(ops)
    k = next((i for i, o in enumerate(ops) if o["op"] == "rot"), len(ops))
    return ops[:k], ops[k:k + 1], ops[k + 1:]


SEQ = by_key(trace("seq"))                       # one part per number 1..15
PLAIN = [o for o in trace("seq_plain") if o["op"] == "link"]
ROT, DBL = by_key(trace("rotate")), by_key(trace("double"))
REMOVE = trace("remove")
R0 = next(i for i, o in enumerate(REMOVE) if o["op"] == "cmp")
assert len(SEQ) == len(PLAIN) == 15 and len(ROT) == len(DBL) == 6
assert sum(o["op"] == "rot" for o in flat(SEQ)) == 11


class Replay(Sec):
    def play_ops(self, v, k, ops, *more):
        """Sentence k with trace ops, using its audio and most of the pause after it."""
        self.L(k, [v.replay(ops, self._sents[k]["dur"] + 0.45), *more])

    def look(self, v, k, *keys, color=GREEN):
        self.L(k, [Indicate(v.nodes[x], color=color, scale_factor=1.35) for x in keys])


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  10", 20, BLUE, weight="BOLD").move_to([0, 3.2, 0])
        big = T("A tree that repairs itself", 54, weight="BOLD").move_to([0, 2.45, 0])
        pts = [[-2.4 + 0.8 * k, 1.5 - 0.5 * k, 0] for k in range(7)]
        chain = VGroup(*[Line(a, b, color=DIM, stroke_width=4) for a, b in zip(pts, pts[1:])],
                       *[Circle(radius=0.24).set_stroke(RED, 3).set_fill(PANEL, 1).move_to(p) for p in pts])
        # the mobile: a string, a bar, and weights hanging from the bar
        piv = [0, 0.7, 0]
        string = Line([0, 1.6, 0], piv, color=DIM, stroke_width=4)

        def hang(x, c, r=0.3):
            return VGroup(Line([x, 0.7, 0], [x, 0.0, 0], color=DIM, stroke_width=3), Circle(radius=r).set_stroke(c, 3).set_fill(PANEL, 1).move_to([x, -r, 0]))
        beam = Line([-2.6, 0.7, 0], [2.6, 0.7, 0], color=FG, stroke_width=6)
        mob = VGroup(beam, hang(-2.6, BLUE), hang(2.6, BLUE))
        extra = hang(-1.5, YELLOW, 0.36)
        name = T("AVL tree", 34, GREEN, weight="BOLD").move_to([0, -2.05, 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(chain))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(chain))
        self.L(7, [FadeIn(string), FadeIn(mob)])
        self.L(8, FadeIn(extra, run_time=0.6), Rotate(VGroup(mob, extra), 0.2, about_point=piv, run_time=1.0))
        self.L(9, extra.animate(run_time=0.7).shift([1.5 * 0.980, 1.5 * 0.199, 0]),      # along the tilted beam (0.2 rad)
               Rotate(VGroup(mob, extra), -0.2, about_point=piv, run_time=1.0))
        self.L(10)
        self.L(11, up(name))


class TwoTrees(Replay):
    SID = "two_trees"

    def body(self):
        t = title("One to fifteen, in order")
        a = AvlView(range(1, 16), width=5.8, top=2.0, level=0.255, r=0.165, x=-3.6, size=12, badges=False)
        b = AvlView(range(1, 16), width=6.6, top=1.7, level=0.85, r=0.2, x=3.2, size=15, badges=False).jump(flat(SEQ))
        ra, rb = chip("15 levels", RED, 24).move_to([-5.2, -1.2, 0]), chip("4 levels", GREEN, 24).move_to([3.2, -1.7, 0])
        self.add(t, a)
        self.play_ops(a, 0, PLAIN[:8])
        self.play_ops(a, 1, PLAIN[8:], FadeIn(ra))
        self.L(2, FadeIn(b))
        self.L(3, up(rb))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, Indicate(rb, color=GREEN))


def example():
    return AvlView([50, 30, 70, 20, 40, 10], top=2.0, level=0.95, r=0.34).jump(flat(ROT[:5]))


TEN = ROT[5]                                     # insert 10: cmp x3, link, bal x3, rot, bal x2
assert [o["op"] for o in TEN] == ["cmp"] * 3 + ["link"] + ["bal"] * 3 + ["rot"] + ["bal"] * 2


class Rule(Replay):
    SID = "rule"

    def body(self):
        t = title("How deep is too deep?")
        v = example()
        f = foot("the two sides may differ by one level")
        self.add(t)
        self.L(0, FadeIn(v))
        self.L(1)
        self.look(v, 2, 30, 70, color=YELLOW)
        self.L(3, up(f))
        self.L(4)
        self.L(5, [Indicate(v.badges[k][b], color=YELLOW, scale_factor=1.8) for k, b in ((50, -1), (30, 0), (70, 0), (20, 0), (40, 0))])
        self.L(6, [Indicate(v.badges[k][0], color=GREEN, scale_factor=1.8) for k in (30, 70)])
        self.L(7, Indicate(v.badges[50][-1], color=GREEN, scale_factor=1.8))
        self.L(8)
        self.play_ops(v, 9, TEN[:4])
        self.play_ops(v, 10, TEN[4:7])
        self.look(v, 11, 50, color=RED)
        self.L(12)


class RotateScene(Replay):
    SID = "rotate"

    def body(self):
        t = title("A rotation", "replayed from demo/out/rotate.txt")
        v = example().jump(TEN[:7])
        self.add(t[0], v)
        self.L(0)
        self.look(v, 1, 50, 30, color=YELLOW)
        self.play_ops(v, 2, TEN[7:8])
        self.L(3)
        self.L(4)
        self.look(v, 5, 40, color=YELLOW)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10, up(foot("30  <  40  <  50", YELLOW)))
        self.play_ops(v, 11, TEN[8:])
        self.L(12)


class Order(Replay):
    SID = "order"

    def body(self):
        t = title("Up and down, never sideways")
        v = example().jump(TEN[:7])
        cols = VGroup(*[Line([v.xs[k], 2.4, 0], [v.xs[k], -1.5, 0], color=DIM, stroke_width=2) for k in v.keys]).set_z_index(-1)
        self.add(t, v)
        self.L(0)
        self.L(1, FadeIn(cols))
        self.play_ops(v, 2, TEN[7:])
        self.L(3)
        self.L(4)
        self.L(5, up(foot("three links changed")))
        self.L(6)
        self.L(7)
        self.L(8)


class Code(Sec):
    SID = "code"

    def body(self):
        t = title("A rotation in Rust")
        c = code(["let mut old = link.take().unwrap();",
                  "let mut top = old.left.take().unwrap();",
                  "old.left = top.right.take();",
                  "top.right = Some(old);",
                  "*link = Some(top);"], 30, head="demo/avl.rs, rotate_right  (shortened)", language="rust")
        fit(c, bottom=-1.2)
        L = c.lines
        two = row(chip("rotate_right", BLUE, 26), chip("rotate_left", PURPLE, 26), buff=0.8).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[0], BLUE)))
        self.L(2, Transform(b, hl(L[1])))
        self.L(3)
        self.L(4, Transform(b, hl(L[2], PURPLE)))
        self.L(5, Transform(b, hl(L[3], PURPLE)))
        self.L(6, Transform(b, hl(L[4], GREEN)))
        self.L(7, FadeOut(b), up(two))
        self.L(8)
        self.L(9)
        self.L(10)


def small(x):
    return AvlView([10, 20, 30], width=4.8, top=1.9, level=1.05, r=0.4, x=x, size=26)


class StraightLine(Replay):
    SID = "line"

    def body(self):
        t = title("A straight line", "replayed from demo/out/ll.txt and rr.txt, without the comparisons")
        a, b = small(-3.4), small(3.4)
        ll, rr = quiet(trace("ll")), quiet(trace("rr"))
        ia, ib = (next(i for i, o in enumerate(x) if o["op"] == "rot") for x in (ll, rr))
        self.add(t[0], a, b)
        self.L(0)
        self.play_ops(a, 1, ll[:ia - 2])
        self.play_ops(a, 2, ll[ia - 2:ia])
        self.play_ops(a, 3, ll[ia:])
        self.L(4)
        self.play_ops(b, 5, rr[:ib - 2])
        self.play_ops(b, 6, rr[ib - 2:ib + 1])
        self.play_ops(b, 7, rr[ib + 1:])
        self.L(8, [Indicate(a.nodes[20], color=GREEN), Indicate(b.nodes[20], color=GREEN)])
        self.L(9)


class Bend(Replay):
    SID = "bend"

    def body(self):
        t = title("A bend", "replayed from demo/out/bug.txt, without the comparisons")
        v = AvlView([10, 20, 30], width=7.0, top=1.9, level=1.15, r=0.42, size=28)
        ops = quiet(trace("bug"))
        i = next(k for k, o in enumerate(ops) if o["op"] == "rot")
        f = foot("nothing crashes, the tree just gets deeper", RED)
        self.add(t[0], v)
        self.L(0)
        self.play_ops(v, 1, ops[:i - 2])
        self.L(2)
        self.look(v, 3, 10, color=YELLOW)
        self.play_ops(v, 4, ops[i - 2:i])
        self.play_ops(v, 5, ops[i:i + 2])
        self.look(v, 6, 10, color=YELLOW)
        self.play_ops(v, 7, ops[i + 2:])
        self.L(8)
        self.L(9)
        self.L(10)
        self.L(11)
        self.L(12)
        self.L(13, up(f))


class Double(Replay):
    SID = "double"

    def body(self):
        t = title("First straight, then up", "replayed from demo/out/lr.txt")
        v = AvlView([10, 20, 30], width=7.0, top=1.9, level=1.15, r=0.42, size=28)
        ops = quiet(trace("lr"))
        i, j = [k for k, o in enumerate(ops) if o["op"] == "rot"]
        v.jump(ops[:i])
        rec = row(chip("straight line: one", GREEN, 26), chip("bend: two", YELLOW, 26), buff=0.8).move_to([0, -2.0, 0])
        self.add(t[0], v)
        self.L(0)
        self.L(1)
        self.play_ops(v, 2, ops[i:i + 1])
        self.play_ops(v, 3, ops[i + 1:j])
        self.L(4)
        self.play_ops(v, 5, ops[j:])
        self.L(6)
        self.L(7, up(rec[0]))
        self.L(8, up(rec[1]))
        self.L(9)
        self.look(v, 10, 20)


class Bigger(Replay):
    SID = "bigger"

    def body(self):
        t = title("A bend in a bigger tree", "replayed from demo/out/double.txt")
        v = AvlView([20, 40, 50, 55, 60, 70], top=2.0, level=0.95, r=0.34).jump(flat(DBL[:5]))
        o = DBL[5]
        assert [x["op"] for x in o[3:11]] == ["link", "bal", "bal", "bal", "rot", "bal", "bal", "rot"]
        self.add(t[0], v)
        self.L(0)
        self.play_ops(v, 1, o[:4])
        self.play_ops(v, 2, o[4:5])
        self.play_ops(v, 3, o[5:6])
        self.play_ops(v, 4, o[6:7])
        self.L(5)
        self.play_ops(v, 6, o[7:9])
        self.play_ops(v, 7, o[9:11])
        self.play_ops(v, 8, o[11:])
        self.L(9, up(foot("three levels, as before")))
        self.L(10)


class Seq(Replay):
    def start(self, n):
        v = AvlView(range(1, 16), width=12.4, top=2.0, level=0.8, r=0.3, size=20)
        if n:
            v.jump(flat(SEQ[:n]))
        self.add(title("One to fifteen, in order"), v)
        return v


class SeqA(Seq):
    SID = "seq_a"

    def body(self):
        v = self.start(0)
        three, turn, after = cut(SEQ[2])
        self.L(0)
        self.L(1, FadeIn(s := T("replayed from demo/out/seq.txt, without the comparisons", 20, DIM).move_to([0, -2.2, 0])))
        self.L(2)
        self.play_ops(v, 3, quiet(flat(SEQ[:2])) + three[:1])
        self.play_ops(v, 4, three[1:] + turn + after)
        self.play_ops(v, 5, quiet(SEQ[3]), FadeOut(s, run_time=0.5))
        a, b, c = cut(SEQ[4])
        self.play_ops(v, 6, a)
        self.play_ops(v, 7, b + c)
        a, b, c = cut(SEQ[5])
        self.play_ops(v, 8, a[:1])
        self.play_ops(v, 9, a[1:])
        self.play_ops(v, 10, b + c)
        a, b, c = cut(SEQ[6])
        self.play_ops(v, 11, a[:1])
        self.play_ops(v, 12, a[1:] + b)
        self.play_ops(v, 13, c)
        self.L(14)


class SeqB(Seq):
    SID = "seq_b"

    def body(self):
        v = self.start(7)
        a = quiet(SEQ[7])
        self.L(0)
        self.play_ops(v, 1, a[:1])
        self.play_ops(v, 2, a[1:])
        a, b, c = cut(SEQ[8])
        self.play_ops(v, 3, a)
        self.play_ops(v, 4, b + c)
        a, b, c = cut(SEQ[9])
        self.play_ops(v, 5, a)
        self.play_ops(v, 6, b + c)
        a, b, c = cut(SEQ[10])
        self.play_ops(v, 7, a)
        self.play_ops(v, 8, b)
        self.play_ops(v, 9, c)
        a, b, c = cut(SEQ[11])
        self.play_ops(v, 10, a[:1])
        self.play_ops(v, 11, a[1:])
        self.play_ops(v, 12, b)
        self.play_ops(v, 13, c)


class SeqC(Seq):
    SID = "seq_c"

    def body(self):
        v = self.start(12)
        self.L(0)
        a, b, c = cut(SEQ[12])
        self.play_ops(v, 1, a)
        self.play_ops(v, 2, b + c)
        a, b, c = cut(SEQ[13])
        self.play_ops(v, 3, a)
        self.play_ops(v, 4, b)
        a, b, c2 = cut(SEQ[14])
        self.play_ops(v, 5, c + a)
        self.play_ops(v, 6, b)
        self.play_ops(v, 7, c2)
        self.L(8, up(foot("15 numbers, 4 levels, 11 rotations")))
        self.L(9)
        self.L(10)
        self.L(11)


class Remove(Replay):
    SID = "remove"

    def body(self):
        t = title("Taking a number out", "replayed from demo/out/remove.txt")
        v = AvlView(range(1, 13), width=11.6, top=2.0, level=0.8, r=0.31, size=20).jump(REMOVE[:R0])
        o = REMOVE[R0:]
        assert [x["op"] for x in o] == ["cmp"] * 3 + ["free", "bal", "rot", "bal", "bal", "bal", "rot", "bal", "bal"]
        self.add(t[0])
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(v))
        self.L(4)
        self.play_ops(v, 5, o[:4])
        self.play_ops(v, 6, o[4:6])
        self.play_ops(v, 7, o[6:8])
        self.play_ops(v, 8, o[8:9])
        self.play_ops(v, 9, o[9:10])
        self.play_ops(v, 10, o[10:])
        self.L(11, up(foot("removing: keep checking, all the way up", YELLOW)))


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


class Worth(Sec):
    SID = "worth"

    def body(self):
        t = title("10,000 sorted numbers", VPS)
        g = hbars([("last time's tree", 2086.7, RED, "2.1 seconds"), ("AVL tree", 1.7, GREEN, "1.7 milliseconds")], 7.0, 1.2, 1.2)
        self.L(0)
        self.L(1, FadeIn(t), [FadeIn(g[0][0]), FadeIn(g[1][0])])
        self.L(2, grow(g[0], 1.8))
        self.L(3, grow(g[1], 0.6))
        self.L(4, up(foot("a million numbers:  at most 28 levels")))
        for k in range(5, 12):
            self.L(k)


class Cousins(Sec):
    SID = "cousins"

    def body(self):
        t = title("The relatives")
        rb = box("red-black tree", 5.6, 1.5, RED, 28, sub="Linux kernel: timers and more", subsize=20)
        bt = box("BTreeMap", 5.6, 1.5, GREEN, 28, sub="Rust", subsize=20)
        r = row(rb, bt, buff=0.9).move_to([0, 0.9, 0])
        ns = VGroup(*[Circle(radius=0.2).set_stroke(RED, 3).set_fill(PANEL, 1) for _ in range(3)])
        for n, (dx, y) in zip(ns, ((0, -0.4), (-0.9, -1.1), (0.9, -1.1))):
            n.move_to([rb.get_x() + dx, y, 0])
        es = VGroup(Line(ns[0], ns[1], color=DIM, stroke_width=3), Line(ns[0], ns[2], color=DIM, stroke_width=3))
        one = cells([""] * 8, w=0.5, h=0.55, color=GREEN).move_to([bt.get_x(), -0.75, 0])
        self.add(t)
        self.L(0)
        self.L(1, up(rb))
        self.L(2, [FadeIn(ns), FadeIn(es)])
        self.L(3)
        self.L(4, up(bt))
        self.L(5, FadeIn(one))
        self.L(6)
        self.L(7, up(foot("keep it flat, with small repairs")))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("the two sides may differ by one level", BLUE),
            ("a rotation keeps the order", PURPLE),
            ("straight line: one rotation.   bend: two", YELLOW),
            ("sorted input: still a flat tree", GREEN))], buff=0.25)
        n = T("Later: tries and graphs", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for k in range(4):
            self.L(k + 1, up(g[k]))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
