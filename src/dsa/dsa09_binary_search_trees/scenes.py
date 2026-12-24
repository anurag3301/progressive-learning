"""dsa09 scenes. Every tree animation replays a trace printed by demo/bst.rs (demo/out/*.txt)
through treeview.py; terminal panels are copied from demo/out.txt. Run on a small VPS
(Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4). Code panels are read from demo/bst.rs; the ones
marked "trace calls left out" drop the t_cmp/t_link/t_node lines and the counters."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart,
    Line, Rectangle, Transform, VGroup, Write,
)

from algo import load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, cells, chip, code, hl, term, title,
)
from treeview import TreeView

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
TOP, BOT = 2.55, -2.5
EX = [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
SRC = Path("demo/bst.rs").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def cmd(c):
    """'$ c' and its output from demo/out.txt."""
    k = OUT.index("$ " + c)
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or not l.strip():
            break
        res.append(l)
    return res


def part(first, last, drop=True):
    """Lines of bst.rs from `first` to `last`, dedented, without trace calls and counters."""
    a = next(i for i, l in enumerate(SRC) if first in l)
    b = next(i for i in range(a, len(SRC)) if last in SRC[i])
    ls = SRC[a:b + 1]
    if drop:
        ls = [l for l in ls if "t_cmp(" not in l and "t_link(" not in l and "t_node(" not in l and "cmps += 1" not in l]
    ind = min(len(l) - len(l.lstrip()) for l in ls if l.strip())
    return [l[ind:] for l in ls]


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def rs(lines, size=18, head="demo/bst.rs (excerpt: trace calls left out)"):
    return code(lines, size, head=head, language="rust")


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def dur(scene, k):
    return scene._sents[k]["dur"]


def cap(text, color=YELLOW, y=-2.15):
    t = T(text, 22, color).move_to([0, y, 0])
    if t.width > 13:
        t.scale_to_fit_width(13)
    return t


BUILD = load_trace("demo/out/build.txt")
SEARCH = load_trace("demo/out/search.txt")
WALK = load_trace("demo/out/walk.txt")
RANGE = load_trace("demo/out/range.txt")
REMOVE = load_trace("demo/out/remove.txt")
MIXED = load_trace("demo/out/shape_mixed.txt")
SORTED = load_trace("demo/out/shape_sorted.txt")


def split_after(ops, kind):
    """Cut the trace after every op of this kind: one part per insert / remove."""
    parts, cur = [], []
    for o in ops:
        cur.append(o)
        if o["op"] == kind:
            parts.append(cur)
            cur = []
    return parts + ([cur] if cur else [])


INS = split_after(BUILD, "link")
REM = split_after(REMOVE, "free")
assert len(INS) == 10 and len(REM) == 3
assert sum(o["op"] == "cmp" for o in BUILD) == 19


def flat(parts):
    return [o for p in parts for o in p]


def example(**kw):
    return TreeView(EX, **kw).jump(BUILD)


class Replay(Sec):
    """Helper: play a part of a trace for the length of sentence k, with a caption."""

    def run(self, k, view, ops, text, color=YELLOW):
        new = cap(text, color)
        anims = [view.replay(ops, dur(self, k) - 0.2)]
        if getattr(self, "cap_", None) is None:
            self.cap_ = new
            anims.append(FadeIn(new, run_time=0.4))
        else:
            anims.append(Transform(self.cap_, new, run_time=0.4))
        self.L(k, anims)

    def say(self, k, text, color=GREEN, *more):
        new = cap(text, color)
        if getattr(self, "cap_", None) is None:
            self.cap_ = new
            self.L(k, FadeIn(new), *more)
        else:
            self.L(k, Transform(self.cap_, new, run_time=0.6), *more)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES & ALGORITHMS  ·  09", 20, BLUE, weight="BOLD")
        big = T("Binary search trees", 62, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = chip("a heap knows the maximum; a search tree keeps everything in order", DIM, 20)
        b = chip("find, insert, delete: one path from the root", BLUE, 21)
        c = chip("Rust, with every comparison and pointer change replayed", YELLOW, 21)
        d = chip("deleting a node with two children", PURPLE, 21)
        e = chip("sorted input: the tree becomes a list", RED, 21)
        env = T("small VPS  ·  rustc 1.75  ·  std only  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, a, b, c, d, e, env).arrange(DOWN, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT), up(a))
        self.L(1, up(b))
        self.L(2, up(c))
        self.L(3, up(d))
        self.L(4, up(e))
        self.L(5, up(env))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Sorted, and cheap to change?")
        xs = [-4.4, -1.3, 1.7, 4.7]
        rows = [("", "find", "insert", "in order", DIM),
                ("sorted Vec", "O(log n)", "O(n) shift", "yes", BLUE),
                ("hash table", "O(1)", "O(1)", "no: scan all", BLUE),
                ("search tree", "O(height)", "O(height)", "yes", GREEN)]
        tab = VGroup()
        for r in rows:
            tab.add(VGroup(*[T(s if s else " ", 25, r[4] if i == 0 or r[4] == DIM else FG) for i, s in enumerate(r[:4])]))
        for j, r in enumerate(tab):
            for m, x in zip(r, xs):
                m.move_to([x, 1.9 - 0.75 * j, 0])
        want = chip("a sorted collection that is cheap to change", YELLOW, 22).move_to([0, -1.25, 0])
        idea = chip("the decisions of a binary search, stored as pointers", GREEN, 22).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(tab[0][1:]))
        self.L(1, up(tab[1]))
        self.L(2, up(tab[2]))
        self.L(3, up(want))
        self.L(4, up(tab[3]), up(idea))


# ---------------------------------------------------------------- invariant
class Invariant(Sec):
    SID = "invariant"

    def body(self):
        t = title("The rule")
        v = example(top=2.0)
        rule = VGroup(chip("left subtree: smaller", BLUE, 20), chip("right subtree: larger", BLUE, 20)).arrange(RIGHT, buff=4.0).move_to([0, -1.55, 0])
        cols = VGroup(*[Line([v.xs[k], 2.3, 0], [v.xs[k], -1.2, 0], color=DIM, stroke_width=1).set_opacity(0.5) for k in v.keys])
        leg = VGroup(*[chip(s, c, 17) for s, c in (("yellow = compare", YELLOW), ("purple = pointer change", PURPLE),
                                                  ("green = visited", GREEN), ("red = freed", RED))]).arrange(RIGHT, buff=0.2).move_to([0, -2.2, 0])
        self.add(t)
        self.L(0, FadeIn(v))
        self.L(1, up(rule))
        self.L(2, Indicate(v.nodes[45], color=YELLOW), Indicate(v.nodes[50], color=YELLOW))
        self.L(3, FadeIn(cols), FadeOut(cols))
        self.L(4, LaggedStart(*[up(c) for c in leg], lag_ratio=0.6, run_time=4.0))


# ---------------------------------------------------------------- node
class NodeCode(Sec):
    SID = "node"

    def body(self):
        t = title("A node in Rust")
        l = part("type Link", "tr: Tracer,") + ["}"]
        c = rs(l, 20, "demo/bst.rs (excerpt)")
        n1 = chip("one owner per node: the link above it", GREEN, 21)
        n2 = chip("Box = one heap allocation per key", RED, 21)
        right = VGroup(n1, n2).arrange(DOWN, buff=0.5)
        fit(VGroup(c, right).arrange(RIGHT, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(VGroup(*c.lines[0:at(l, "right: Link") + 1]), BLUE)))
        self.L(1, up(n1))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "struct Bst"):at(l, "tr: Tracer") + 1]), YELLOW)))
        self.L(3, FadeOut(h), up(n2))


# ---------------------------------------------------------------- insert code
class InsertCode(Sec):
    SID = "insert_code"

    def body(self):
        t = title("insert: walk to an empty link")
        l = part("fn insert(", "true")
        l = [x for x in l if "parent" not in x] + ["}"]
        c = rs(l, 20)
        n = chip("link is a slot: the empty tree needs no special case", GREEN, 20)
        fit(VGroup(c, n).arrange(DOWN, buff=0.25))
        C = lambda s: c.lines[at(l, s)]
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(C("let mut link"), YELLOW)))
        self.L(1, Transform(h, hl(VGroup(C("Less =>"), C("Greater =>")), YELLOW)))
        self.L(2, Transform(h, hl(C("Equal =>"), RED)))
        self.L(3, Transform(h, hl(C("*link = Some"), PURPLE)))
        self.L(4, up(n))


# ---------------------------------------------------------------- build
class BuildRun(Replay):
    SID = "build_run"

    def body(self):
        self.add(title("insert, replayed", "from demo/out/build.txt"))
        v = TreeView(EX, top=1.7, level=0.95)
        self.add(v)
        self.run(0, v, flat(INS[0:3]), "insert 50, 30, 70")
        self.run(1, v, flat(INS[3:7]), "insert 20, 40, 60, 80")
        self.run(2, v, INS[7], "insert 35: left, right, left")
        self.run(3, v, flat(INS[8:10]), "insert 45, 65")
        self.say(4, "10 nodes  ·  19 comparisons  ·  height 4  ·  a new key is always a leaf")


# ---------------------------------------------------------------- search
class SearchRun(Replay):
    SID = "search_run"

    def body(self):
        self.add(title("contains, replayed", "from demo/out/search.txt"))
        v = example(top=1.7)
        self.add(v)
        self.say(0, "contains(45)?", YELLOW)
        self.run(1, v, SEARCH[0:4], "45:  50, 30, 40, 45  found, 4 comparisons")
        v.calm()
        self.run(2, v, SEARCH[4:8], "62:  50, 70, 60, 65, empty link  not found, 4 comparisons")
        self.say(3, "cost = length of the path; worst case = the height")
        self.say(4, "the empty link where a search fails = where that key would go", PURPLE, Indicate(v.nodes[65], color=PURPLE))


# ---------------------------------------------------------------- in-order
class WalkRun(Replay):
    SID = "walk_run"

    def body(self):
        self.add(title("In-order traversal, replayed", "from demo/out/walk.txt"))
        v = example(top=1.7)
        self.add(v)
        self.say(0, "left subtree, then the node, then the right subtree", YELLOW)
        self.run(1, v, WALK[0:3], "20 30 35 ...")
        self.run(2, v, WALK[3:], "20 30 35 40 45 50 60 65 70 80", GREEN)
        self.say(3, "sorted output, O(n), nothing was sorted")


# ---------------------------------------------------------------- range
class RangeRun(Replay):
    SID = "range_run"

    def body(self):
        self.add(title("Range query, replayed", "from demo/out/range.txt"))
        v = example(top=1.7)
        self.add(v)
        self.say(0, "all keys in 42..=66", YELLOW)
        self.say(1, "go left only if lo < key;  go right only if key < hi", BLUE)
        self.run(2, v, RANGE, "skipped: 20, 35, 80")
        self.say(3, "result: 45 50 60 65  ·  looked at 7 of 10 nodes")
        self.say(4, "about height + number of results; a database index does the same on a B-tree", BLUE)


# ---------------------------------------------------------------- the three cases
class RemoveCases(Sec):
    SID = "remove_cases"

    def body(self):
        t = title("Deleting: three cases")
        r = VGroup(box("no child", 11.0, 0.85, GREEN, size=22, sub="the link above becomes empty"),
                   box("one child", 11.0, 0.85, BLUE, size=22, sub="the child, with its whole subtree, takes the place"),
                   box("two children", 11.0, 0.85, RED, size=22, sub="two subtrees, but only one link above"),
                   box("successor = smallest key of the right subtree", 11.0, 0.85, PURPLE, size=22, sub="go right once, then left as far as possible"),
                   chip("larger than all on the left, smaller than the rest on the right, no left child", YELLOW, 20))
        r.arrange(DOWN, buff=0.22)
        fit(r)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, up(r[k]))


# ---------------------------------------------------------------- remove code
class RemoveCode(Sec):
    SID = "remove_code"

    def body(self):
        t = title("remove: take the node, fill the slot")
        l = part("// 2. take the node", "Some(next)")
        l = [x for x in l if x.strip() and "if let Some(r) = &rest" not in x]
        # the braces of the dropped 'if let' (trace only)
        k = at(l, "next.right = rest")
        if l[k - 1].strip() == "}":
            del l[k - 1]
        l = l + ["    }", "};"]
        c = rs(l, 18)
        n = chip("C: lost subtrees, double frees.  Rust: each Box has exactly one owner", GREEN, 19)
        fit(VGroup(c, n).arrange(DOWN, buff=0.2))
        C = lambda s: c.lines[at(l, s)]
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(C("link.take()"), YELLOW)))
        self.L(1, Transform(h, hl(C("*link = match"), YELLOW)))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "(None, None)"):at(l, "Some(child)", at(l, "(None, None)") + 2) + 1]), BLUE)))
        self.L(3, Transform(h, hl(C("take_min(right"), PURPLE)))
        self.L(4, Transform(h, hl(VGroup(*c.lines[at(l, "next.left ="):at(l, "Some(next)") + 1]), PURPLE)))
        self.L(5, up(n))


# ---------------------------------------------------------------- remove runs
class RemoveRunA(Replay):
    SID = "remove_run_a"

    def body(self):
        self.add(title("remove 20 and 30, replayed", "from demo/out/remove.txt"))
        v = example(top=1.7)
        self.add(v)
        self.run(0, v, REM[0], "remove 20: a leaf", RED)
        self.run(1, v, REM[1], "remove 30: one child, 40 moves up", RED)
        self.say(2, "one pointer changed; 35, 40 and 45 are one level higher")


class RemoveRunB(Replay):
    SID = "remove_run_b"

    def body(self):
        self.add(title("remove 50, replayed", "from demo/out/remove.txt"))
        v = example(top=1.7).jump(flat(REM[0:2]))
        self.add(v)
        ops = REM[2]
        self.run(0, v, ops[0:1], "remove 50: two children", RED)
        self.run(1, v, ops[1:3], "successor: right, then left: 60")
        self.run(2, v, ops[3:4], "65 takes the place of 60", PURPLE)
        self.run(3, v, ops[4:], "60 becomes the root and adopts 40 and 70", PURPLE)
        self.say(4, "in order: 35 40 45 60 65 70 80  ·  4 pointer changes")


# ---------------------------------------------------------------- insertion order
class Order(Sec):
    SID = "order"

    def body(self):
        t = title("Same keys, different order")
        a = TreeView(range(1, 8), width=5.6, top=1.7, level=0.62, r=0.25, x=-3.5, size=18)
        b = TreeView(range(1, 8), width=5.6, top=1.7, level=0.62, r=0.25, x=3.5, size=18)
        la = T("4 2 6 1 3 5 7", 22, GREEN, mono=True).move_to([-3.5, 2.25, 0])
        lb = T("1 2 3 4 5 6 7", 22, RED, mono=True).move_to([3.5, 2.25, 0])
        ra = chip("height 3, 10 comparisons", GREEN, 19).move_to([-3.5, -0.6, 0])
        rb = chip("height 7, 21 comparisons", RED, 19).move_to([1.6, -1.4, 0])
        n = T("timestamps, counter ids: sorted input is common", 20, YELLOW).move_to([-2.6, -2.3, 0])
        self.add(t, a, b)
        self.L(0, 0.3)
        self.L(1, [FadeIn(la, run_time=0.5), a.replay(MIXED, dur(self, 1) - 0.2)])
        self.L(2, up(ra))
        self.L(3, [FadeIn(lb, run_time=0.5), b.replay(SORTED, dur(self, 3) - 0.2)])
        self.L(4, up(rb))
        self.L(5, FadeIn(n))


# ---------------------------------------------------------------- sorted cost
class SortedCost(Sec):
    SID = "sorted_cost"

    def body(self):
        t = title("Sorted input costs O(n^2)", "measured on a small VPS")
        l = cmd("./bst sorted")
        a = term(l, 20, head=ENV)
        vals = [(int(m[0]), float(m[2])) for m in (re.findall(r"[\d.]+", x) for x in l[2:])]
        bars = VGroup()
        for n, ms in vals:
            r = Rectangle(width=max(0.04, ms / vals[-1][1] * 4.2), height=0.3, color=RED, fill_color=RED, fill_opacity=0.7)
            lab = T(f"{n}", 17, DIM, mono=True)
            row = VGroup(lab, r, T(f"{ms:g} ms", 17, FG))
            r.next_to(lab, RIGHT, buff=0.15 + 0.9 - lab.width)
            row[2].next_to(r, RIGHT, buff=0.12)
            bars.add(row)
        bars.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        n1 = chip("automatic drop: one stack frame per level", RED, 20)
        l2 = part("impl Drop for Bst", "fn drop")[0:1] + ["    let mut todo = vec![self.root.take()];   // our own list, no recursion"]
        c = rs(l2, 18)
        fit(VGroup(a, bars, n1, c).arrange(DOWN, buff=0.22), top=2.2)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(a.lines[-1], RED)))
        self.L(2, FadeOut(h), LaggedStart(*[FadeIn(b) for b in bars], lag_ratio=0.5, run_time=3.0))
        self.L(3, up(n1))
        self.L(4, FadeIn(c))


# ---------------------------------------------------------------- depth
class Depth(Sec):
    SID = "depth"

    def body(self):
        t = title("Random input: how deep?")
        a = term(cmd("./bst depth"), 20, head=ENV)
        n1 = chip("average depth at a million keys: 26.6;  perfect tree: about 20", GREEN, 20)
        n2 = chip("theory: about 2 ln n = 1.39 log2 n", BLUE, 20)
        n3 = chip("only a promise about random input", RED, 20)
        fit(VGroup(a, n1, n2, n3).arrange(DOWN, buff=0.27))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(a.lines[-1], YELLOW)))
        self.L(2, up(n1))
        self.L(3, FadeOut(h), up(n2))
        self.L(4, up(n3))


# ---------------------------------------------------------------- time
class Time(Sec):
    SID = "time"

    def body(self):
        t = title("Lookups: our tree vs std", "a million keys, measured on a small VPS")
        l = cmd("./bst time")
        a = term(l, 19, head=ENV)
        n1 = chip("comparisons: about 27 vs about 20: not the reason", DIM, 20)
        n2 = chip("one allocation per node: most steps are a cache miss", RED, 20)
        q = code(["stored in its own individually heap-allocated node",
                  "B-1 to 2B-1 elements in a contiguous array"], 18,
                 head="rust 1.75.0 library/alloc/src/collections/btree/map.rs (quoted fragments)", language="text")
        n3 = chip("BTreeMap: B = 6, up to 11 keys per node, fewer levels", GREEN, 20)
        fit(VGroup(a, n1, n2, q, n3).arrange(DOWN, buff=0.2), top=2.2)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(VGroup(*a.lines[2:6]), YELLOW)))
        self.L(2, FadeOut(h), up(n1))
        self.L(3, up(n2))
        self.L(4, FadeIn(q))
        self.L(5, up(n3))


# ---------------------------------------------------------------- check
class Check(Sec):
    SID = "check"

    def body(self):
        t = title("Is this a search tree?")
        # 60 is a child of 30 inside the left subtree of 50 (the tree built in mode "check")
        pos = {50: (-4.0, 1.9), 30: (-5.2, 0.9), 70: (-2.8, 0.9), 20: (-5.9, -0.1), 60: (-4.5, -0.1)}
        ns = VGroup()
        for k, (x, y) in pos.items():
            ns.add(cells([k], w=0.75, h=0.6, color=RED if k == 60 else BLUE, size=22).move_to([x, y, 0]))
        idx = {k: ns[i] for i, k in enumerate(pos)}
        es = VGroup(*[Line(idx[p].get_bottom(), idx[c].get_top(), color=DIM, stroke_width=3) for p, c in ((50, 30), (50, 70), (30, 20), (30, 60))])
        tree = VGroup(es, ns)
        lab = T("60 is left of 50", 20, RED).move_to([-4.2, -0.8, 0])
        l = part("fn really_ok", "&& really_ok(&n.right")
        c = rs(l, 17, "demo/bst.rs (excerpt)")
        o = term(cmd("./bst check"), 19, head=ENV)
        right = VGroup(c, o).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        right.scale_to_fit_width(min(right.width, 8.0)).move_to([2.9, 0.9, 0])
        n = chip("the rule is about whole subtrees, not neighbours", YELLOW, 21).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(tree), Indicate(VGroup(idx[30], idx[60]), color=GREEN))
        self.L(2, FadeIn(lab), Indicate(VGroup(idx[50], idx[60]), color=RED))
        self.L(3, FadeIn(right), Create(h := hl(VGroup(*c.lines[2:4]), GREEN)), Transform(h, hl(VGroup(*o.lines[1:3]), YELLOW)))
        self.L(4, up(n))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("smaller left, larger right", 11.0, 0.85, BLUE, size=22, sub="the decisions of a binary search, stored as pointers"),
                   box("search, insert, delete: O(height)", 11.0, 0.85, GREEN, size=22, sub="in-order = sorted; range queries skip subtrees"),
                   box("two children: use the successor", 11.0, 0.85, PURPLE, size=22, sub="the smallest key of the right subtree"),
                   box("random input: a few times log n.   sorted input: a list", 11.0, 0.85, RED, size=22, sub="20,000 sorted keys: 3.8 s instead of 4.6 ms, on a small VPS"))
        g.arrange(DOWN, buff=0.2)
        nx = chip("Next in DSA  ·  dsa10: self-balancing trees, AVL", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.3))
        self.add(t)
        for k in range(4):
            self.L(k, up(g[k]))
        self.L(4, up(nx))
        self.L(5, 0.3)
