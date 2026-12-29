"""dsa09 scenes. The tree animations replay the traces printed by demo/bst.rs (demo/out/*.txt) through
treeview.py; the numbers come from demo/out.txt. Everything was run on a small VPS (Ubuntu 24.04,
rustc 1.75, Xeon E5-2680 v4)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart, Line, Rectangle,
    Transform, VGroup, Write,
)

from algo import load_trace
from kit import BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, title
from treeview import TreePlay, TreeView

VPS = "small VPS, rustc 1.75"
TOP, BOT = 2.5, -2.5
EX = [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]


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


def split_after(ops, kind):
    """Cut the trace after every op of this kind: one part per insert / remove."""
    parts, cur = [], []
    for o in ops:
        cur.append(o)
        if o["op"] == kind:
            parts.append(cur)
            cur = []
    return parts + ([cur] if cur else [])


def flat(parts):
    return [o for p in parts for o in p]


BUILD, SEARCH, WALK, RANGE = trace("build"), trace("search"), trace("walk"), trace("range")
INS = split_after(BUILD, "link")              # one part per inserted number
REM = split_after(trace("remove"), "free")    # remove 20, 30, 50
MIXED = [o for o in trace("shape_mixed") if o["op"] == "link"]
SORTED = [o for o in trace("shape_sorted") if o["op"] == "link"]
assert len(INS) == 10 and len(REM) == 3 and len(MIXED) == len(SORTED) == 7


def example(top=2.0, **kw):
    return TreeView(EX, top=top, **kw).jump(BUILD)


class Replay(Sec):
    def play_ops(self, v, k, ops, *more):
        """Sentence k with trace ops, using its audio and most of the pause after it."""
        self.L(k, [v.replay(ops, self._sents[k]["dur"] + 0.45), *more])

    def look(self, v, k, *keys, color=GREEN):
        self.L(k, [Indicate(v.nodes[x], color=color, scale_factor=1.35) for x in keys])


def recolor(v, keys, color, t=0.8):
    """Change the colour of some nodes for good (the view redraws itself from its state)."""
    new = dict(v.state, color={**v.state["color"], **{k: color for k in keys}})
    a, v.state = v.state, new
    return TreePlay(v, [(a, new, None, "look", 1.0)], t)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  09", 20, BLUE, weight="BOLD").move_to([0, 3.2, 0])
        big = T("Higher or lower?", 56, weight="BOLD").move_to([0, 2.45, 0])
        x = lambda n: -5.0 + 10.0 * n / 100
        bar = Rectangle(width=10, height=0.5, stroke_color=BLUE, stroke_width=3).set_fill(PANEL, 1).move_to([0, 0.95, 0])
        ends = VGroup(T("1", 22, DIM).move_to([x(0) - 0.35, 0.95, 0]), T("100", 22, DIM).move_to([x(100) + 0.45, 0.95, 0]))

        def out(a, b):
            return Rectangle(width=x(b) - x(a), height=0.5, stroke_width=0).set_fill(RED, 0.35).move_to([(x(a) + x(b)) / 2, 0.95, 0])
        o1, o2 = out(0, 50), out(70, 100)
        g1 = VGroup(Line([x(50), 0.65, 0], [x(50), 1.25, 0], color=YELLOW, stroke_width=6), T("50", 26, YELLOW).move_to([x(50), 1.55, 0]))
        g2 = VGroup(Line([x(70), 0.65, 0], [x(70), 1.25, 0], color=YELLOW, stroke_width=6), T("70", 26, YELLOW).move_to([x(70), 1.55, 0]))
        me = Line([x(62), 0.72, 0], [x(62), 1.18, 0], color=GREEN, stroke_width=8)
        top = box("50", 1.0, 0.7, YELLOW, 26).move_to([0, -0.25, 0])
        l, r = box("30", 1.0, 0.7, BLUE, 26).move_to([-2.4, -1.35, 0]), box("70", 1.0, 0.7, BLUE, 26).move_to([2.4, -1.35, 0])
        el = Line(top.get_bottom(), l.get_top(), color=DIM, stroke_width=4)
        er = Line(top.get_bottom(), r.get_top(), color=DIM, stroke_width=4)
        tl, tr = T("lower", 22, DIM).move_to([-2.2, -0.65, 0]), T("higher", 22, DIM).move_to([2.2, -0.65, 0])
        name = T("a binary search tree", 28, GREEN, weight="BOLD").move_to([0, -2.2, 0])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, [FadeIn(bar), FadeIn(ends)])
        self.L(2, FadeIn(g1))
        self.L(3, FadeIn(o1))
        self.L(4, FadeIn(g2), 1.0, FadeIn(o2, run_time=0.8))
        self.L(5)
        self.L(6, FadeIn(me))
        self.L(7, FadeIn(top))
        self.L(8, [Create(el), Create(er), FadeIn(tl), FadeIn(tr)], [FadeIn(l), FadeIn(r)])
        self.L(9, up(name))
        self.L(10)
        self.L(11)


class Shelf(Sec):
    SID = "shelf"

    def body(self):
        t = title("A full bookshelf")
        vals = (10, 20, 30, 40, 50, 60, 70)
        xs = [-4.2 + 1.2 * k for k in range(8)]

        def book(v, c=BLUE):
            r = Rectangle(width=0.9, height=1.5, color=c, stroke_width=3).set_fill(PANEL, 1)
            return VGroup(r, T(str(v), 26).move_to(r))
        bs = {v: book(v).move_to([x, 1.35, 0]) for v, x in zip(vals, xs)}
        board = Line([-5.0, 0.53, 0], [5.0, 0.53, 0], color=DIM, stroke_width=6)
        new = book(35, YELLOW).move_to([xs[3], -0.5, 0])
        la = T("in order, but adding is slow", 24, BLUE).move_to([-3.2, 0.1, 0])
        spots = ((-3.6, -1.35, 0.3), (-2.3, -1.6, -0.5), (-1.1, -1.3, 0.8), (0.2, -1.6, -0.2), (1.4, -1.3, 0.5), (2.6, -1.6, -0.7), (3.8, -1.35, 0.2))
        pile = VGroup(*[book(v, PURPLE).scale(0.6).rotate(a).move_to([x, y, 0]) for v, (x, y, a) in zip((40, 10, 70, 30, 60, 20, 50), spots)])
        lb = T("quick to add, but no order", 24, PURPLE).move_to([0, -2.35, 0])
        self.add(t)
        self.L(0)
        self.L(1, Create(board, run_time=0.6), LaggedStart(*[FadeIn(b, shift=DOWN * 0.2) for b in bs.values()], lag_ratio=0.2, run_time=1.6))
        self.L(2)
        self.L(3, Indicate(bs[40], color=YELLOW), Indicate(bs[60], color=YELLOW))
        self.L(4, FadeIn(new))
        self.L(5, LaggedStart(*[bs[v].animate.shift(RIGHT * 1.2) for v in (70, 60, 50, 40)], lag_ratio=0.5, run_time=2.2), new.animate(run_time=0.8).set_y(1.35))
        self.L(6, FadeIn(la))
        self.L(7)
        self.L(8, LaggedStart(*[FadeIn(b, shift=DOWN * 0.5) for b in pile], lag_ratio=0.2, run_time=1.8), FadeIn(lb))
        self.L(9)
        self.L(10)
        self.L(11)


class Rule(Replay):
    SID = "rule"

    def body(self):
        t = title("Smaller left, bigger right")
        v = example()
        ns = lambda *ks: [Indicate(v.nodes[k], color=c, scale_factor=1.3) for k, c in ks]
        lo, hi = T("smaller", 26, GREEN).move_to([-4.6, 1.9, 0]), T("bigger", 26, PURPLE).move_to([4.6, 1.9, 0])
        line = arrow(VGroup(Line([-5.5, -1.75, 0], [-5.4, -1.75, 0])), VGroup(Line([5.4, -1.75, 0], [5.5, -1.75, 0])), how="right", color=GREEN)
        s = T("sorted", 24, GREEN).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(v))
        self.look(v, 1, 50)
        self.L(2)
        self.L(3, [FadeIn(lo), *ns(*[(k, GREEN) for k in (20, 30, 35, 40, 45)])], 0.4, [FadeIn(hi), *ns(*[(k, PURPLE) for k in (60, 65, 70, 80)])])
        self.L(4)
        self.look(v, 5, 45, color=YELLOW)
        self.look(v, 6, 50, color=YELLOW)
        self.L(7)
        self.L(8)
        self.L(9, Create(line, run_time=2.0), FadeIn(s, run_time=0.6))


class Puzzle(Sec):
    SID = "puzzle"

    def body(self):
        t = title("Is this a search tree?")
        pos = {50: (0.5, 2.0), 30: (-2.0, 0.7), 70: (3.0, 0.7), 20: (-3.3, -0.6), 60: (-0.7, -0.6)}
        n = {k: cells([k], w=0.95, h=0.75, color=BLUE, size=28).move_to([x, y, 0]) for k, (x, y) in pos.items()}
        e = {c: Line(n[p].get_bottom(), n[c].get_top(), color=DIM, stroke_width=4) for p, c in ((50, 30), (50, 70), (30, 20), (30, 60))}
        ok = T("60 > 30", 26, GREEN).next_to(n[60], RIGHT, buff=0.4)
        bad = T("60 > 50", 26, RED).move_to(ok)
        frame = hl(VGroup(n[30], n[20], n[60]), YELLOW, buff=0.25)
        self.add(t)
        self.L(0, FadeIn(VGroup(*e.values(), *n.values())))
        self.L(1)
        self.L(2, Indicate(n[60], color=YELLOW, scale_factor=1.3))
        self.L(3, FadeIn(ok), e[60].animate.set_color(GREEN))
        self.L(4)
        self.L(5, Create(frame))
        self.L(6, [FadeOut(ok), FadeIn(bad), n[60][0][0].animate.set_stroke(RED, 6), e[60].animate.set_color(DIM)])
        self.L(7, 1.0, e[70].animate.set_color(YELLOW), Indicate(n[70], color=YELLOW))
        self.L(8)
        self.L(9, up(foot("the rule is about everything below", YELLOW)))


class GrowA(Replay):
    SID = "grow_a"

    def body(self):
        t = title("Planting the tree", "replayed from demo/out/build.txt")
        v = TreeView(EX, top=2.0)
        self.add(t[0], v)
        self.L(0)
        self.play_ops(v, 1, INS[0])
        self.L(2)
        self.play_ops(v, 3, INS[1])
        self.play_ops(v, 4, INS[2])
        self.play_ops(v, 5, INS[3])
        self.play_ops(v, 6, INS[4])
        self.L(7)
        self.play_ops(v, 8, INS[5])
        self.play_ops(v, 9, INS[6])


class GrowB(Replay):
    SID = "grow_b"

    def body(self):
        t = title("Planting the tree")
        v = TreeView(EX, top=2.0).jump(flat(INS[:7]))
        self.add(t, v)
        self.L(0)
        self.play_ops(v, 1, INS[7])
        self.play_ops(v, 2, INS[8])
        self.play_ops(v, 3, INS[9])
        self.L(4)
        self.L(5)
        self.look(v, 6, 35, 45, 65)
        self.L(7)
        self.L(8, up(foot("a new number is always a leaf")))


class Code(Sec):
    SID = "code"

    def body(self):
        t = title("Walk down, hang it there")
        c = code(["while let Some(node) = link {",
                  "    link = match key.cmp(&node.key) {",
                  "        Less => &mut node.left,",
                  "        Greater => &mut node.right,",
                  "        Equal => return false,",
                  "    };",
                  "}",
                  "*link = Some(Box::new(Node { key, left: None, right: None }));"], 27, head="demo/bst.rs, insert  (shortened)", language="rust")
        fit(c)
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[0], BLUE)))
        self.L(2, Transform(b, hl(L[2])))
        self.L(3, Transform(b, hl(L[3])))
        self.L(4, Transform(b, hl(L[4], RED)))
        self.L(5, FadeOut(b))
        self.L(6)
        self.L(7, Create(hl(L[7], GREEN)))
        self.L(8)


class Search(Replay):
    SID = "search"

    def body(self):
        t = title("Searching", "replayed from demo/out/search.txt")
        v = example()
        a, b = foot("45?", YELLOW), foot("62?", YELLOW)
        self.add(t[0], v)
        self.L(0)
        self.L(1, up(a))
        self.play_ops(v, 2, SEARCH[:4])
        self.look(v, 3, 45)
        self.L(4)
        v.calm()
        self.L(5, [FadeOut(a), FadeIn(b)])
        self.play_ops(v, 6, SEARCH[4:])
        self.L(7)
        self.L(8, [FadeOut(b), FadeIn(foot("62 isn't here:  4 comparisons", RED))])
        self.L(9)
        self.look(v, 10, 50, 70, 60, 65, color=YELLOW)
        self.L(11)


class Walk(Replay):
    SID = "walk"

    def body(self):
        t = title("Everything, in order", "replayed from demo/out/walk.txt")
        v = example()
        recipe = row(chip("left", BLUE, 24), chip("yourself", GREEN, 24), chip("right", BLUE, 24), buff=0.5).move_to([0, -2.0, 0])
        res = cells(sorted(EX), w=0.95, h=0.65, color=GREEN, size=24).move_to([0, -2.0, 0])
        self.add(t[0], v)
        self.L(0)
        self.L(1)
        self.L(2, LaggedStart(*[up(x) for x in recipe], lag_ratio=1.0, run_time=3.4))
        self.L(3)
        self.play_ops(v, 4, WALK[:1])
        self.play_ops(v, 5, WALK[1:3])
        self.play_ops(v, 6, WALK[3:7])
        self.play_ops(v, 7, WALK[7:])
        self.L(8, FadeOut(recipe, run_time=0.5), LaggedStart(*[FadeIn(x) for x in res], lag_ratio=0.15, run_time=1.6))
        self.L(9)


class Range(Replay):
    SID = "range"

    def body(self):
        t = title("Only a part of it", "replayed from demo/out/range.txt")
        v = example()
        a, b = (v.xs[40] + v.xs[45]) / 2, (v.xs[65] + v.xs[70]) / 2
        band = Rectangle(width=b - a, height=4.0, stroke_width=0).set_fill(YELLOW, 0.1).move_to([(a + b) / 2, 0.55, 0]).set_z_index(-1)
        lab = T("42 to 66", 26, YELLOW).move_to([(a + b) / 2, -1.75, 0])
        res = cells([45, 50, 60, 65], w=0.95, h=0.65, color=GREEN, size=24).move_to([4.4, -1.9, 0])
        self.add(t[0], v)
        self.L(0)
        self.L(1, [FadeIn(band), FadeIn(lab)])
        self.play_ops(v, 2, RANGE[:2])
        self.L(3, recolor(v, [20], DIM))
        self.play_ops(v, 4, RANGE[2:7])
        self.L(5, recolor(v, [35, 80], DIM))
        self.play_ops(v, 6, RANGE[7:])
        self.L(7, FadeIn(res))
        self.L(8)


class RemoveA(Replay):
    SID = "remove_a"

    def body(self):
        t = title("Taking numbers out", "replayed from demo/out/remove.txt")
        v = example()
        r = REM[1]
        self.add(t[0], v)
        self.L(0)
        self.L(1)
        self.play_ops(v, 2, REM[0][:3])
        self.play_ops(v, 3, REM[0][3:])
        self.play_ops(v, 4, r[:2])
        self.look(v, 5, 40)
        self.play_ops(v, 6, r[2:])
        self.look(v, 7, 35, 45)
        self.L(8, up(foot("one link changed")))
        self.L(9)


class RemoveB(Replay):
    SID = "remove_b"

    def body(self):
        t = title("Who can sit at the top?")
        v = example().jump(flat(REM[:2]))
        self.add(t, v)
        self.look(v, 0, 50, color=RED)
        self.L(1)
        self.L(2)
        self.L(3, recolor(v, [50], RED))
        self.look(v, 4, 35, 40, 45, color=YELLOW)
        self.look(v, 5, 65, 70, 80, color=PURPLE)
        self.L(6, up(foot("the next bigger number")))
        self.L(7)
        self.play_ops(v, 8, REM[2][1:3])
        self.L(9, recolor(v, [60], GREEN))
        self.L(10)


class RemoveC(Replay):
    SID = "remove_c"

    def body(self):
        t = title("The sixty moves in", "replayed from demo/out/remove.txt")
        v = example().jump(flat(REM[:2]))
        r = REM[2]
        recolor(v, [50], RED)
        recolor(v, [60], GREEN)
        v.jump([])
        res = cells([35, 40, 45, 60, 65, 70, 80], w=0.95, h=0.65, color=GREEN, size=24).move_to([0, -2.0, 0])
        self.add(t[0], v)
        self.L(0)
        self.play_ops(v, 1, r[1:3])
        self.L(2)
        self.play_ops(v, 3, r[3:4])
        self.play_ops(v, 4, r[4:5])
        self.play_ops(v, 5, r[5:])
        self.L(6, LaggedStart(*[FadeIn(x) for x in res], lag_ratio=0.3, run_time=2.0))
        self.L(7)
        self.L(8)
        self.L(9)


class Order(Replay):
    SID = "order"

    def body(self):
        t = title("The same numbers, twice", "replayed from demo/out/shape_*.txt  ·  only the links")
        kw = dict(width=5.8, top=1.75, level=0.6, r=0.26, size=19)
        a, b = TreeView(range(1, 8), x=-3.6, **kw), TreeView(range(1, 8), x=3.4, **kw)
        la, lb = T("4 2 6 1 3 5 7", 26, GREEN, mono=True).move_to([-3.6, 2.4, 0]), T("1 2 3 4 5 6 7", 26, RED, mono=True).move_to([3.4, 2.4, 0])
        ca, cb = chip("3 levels", GREEN, 24).move_to([-3.6, -0.6, 0]), chip("7 levels", RED, 24).move_to([2.0, -1.5, 0])
        self.add(t[0], a, b)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(la))
        self.play_ops(a, 3, MIXED[:3])
        self.play_ops(a, 4, MIXED[3:], FadeIn(ca))
        self.L(5, FadeIn(lb))
        self.play_ops(b, 6, SORTED[:3])
        self.play_ops(b, 7, SORTED[3:5])
        self.play_ops(b, 8, SORTED[5:])
        self.L(9, up(cb))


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
        t = title("20,000 numbers into a tree", VPS)
        g = hbars([("shuffled", 4.6, GREEN, "4.6 milliseconds"), ("sorted", 3827.7, RED, "3.8 seconds")], 7.0, 1.2, 1.2)
        ex = row(chip("dates", YELLOW, 26), chip("customer 1001, 1002, 1003 ...", YELLOW, 26), buff=0.6).move_to([0, -1.6, 0])
        self.L(0)
        self.L(1, FadeIn(t))
        self.L(2, FadeIn(g[0][0]), grow(g[0], 0.6))
        self.L(3, FadeIn(g[1][0], run_time=0.5), grow(g[1], 2.0))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(ex[0]), up(ex[1]))
        self.L(9)


class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("Finding one of a million", VPS)
        g = hbars([("our tree", 1131, YELLOW, "1131 ns"), ("BTreeSet", 289, GREEN, "289 ns")], 7.0, 1.7, 0.9)
        pts = ((-6.0, -0.4), (-3.2, -1.6), (-5.2, -2.1), (-2.2, -0.5), (-4.3, -0.9))
        ns = [Rectangle(width=0.6, height=0.4, color=YELLOW, stroke_width=3).set_fill(PANEL, 1).move_to([x, y, 0]) for x, y in pts]
        hops = VGroup(*[Line(a.get_center(), b.get_center(), buff=0.42, color=DIM, stroke_width=4).add_tip(tip_length=0.16) for a, b in zip(ns, ns[1:])])
        one = cells([""] * 11, w=0.48, h=0.6, color=GREEN).move_to([3.4, -1.2, 0])
        l2 = T("one node, up to 11 numbers", 22, GREEN).next_to(one, DOWN, buff=0.25)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(t), FadeIn(g[1][0]))
        self.L(5, FadeIn(g[0][0], run_time=0.5), grow(g[0], 1.6), grow(g[1], 0.6))
        self.L(6)
        self.L(7, LaggedStart(*[FadeIn(n) for n in ns], lag_ratio=0.3, run_time=1.6))
        self.L(8, LaggedStart(*[Create(h) for h in hops], lag_ratio=1.0, run_time=3.0))
        self.L(9, FadeIn(one), FadeIn(l2))
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("smaller left, bigger right, at every node", BLUE),
            ("find, add, remove: one path down", GREEN),
            ("two children?  the next bigger one moves in", PURPLE),
            ("sorted input makes a chain", RED))], buff=0.25)
        n = T("Next: dsa 10, a tree that balances itself", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1)
        for k in range(4):
            self.L(k + 2, up(g[k]))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)
