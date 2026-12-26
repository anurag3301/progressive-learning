"""dsa10 scenes. Every tree animation replays a trace printed by demo/avl.rs (demo/out/*.txt)
through avlview.py; terminal panels are copied from demo/out.txt. Run on a small VPS
(Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4). Code panels are read from demo/avl.rs; the ones
marked "simplified" drop the trace calls and the switches for the demo modes."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart,
    Line, Transform, VGroup, Write,
)

from algo import load_trace
from avlview import AvlView
from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
SRC = Path("demo/avl.rs").read_text(encoding="utf-8").splitlines()
SIMPLE = "demo/avl.rs (simplified: trace calls and demo switches left out)"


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


def part(first, last):
    """Lines of avl.rs from `first` to `last`, dedented and simplified (see SIMPLE)."""
    a = next(i for i, l in enumerate(SRC) if first in l)
    b = next(i for i in range(a, len(SRC)) if last in SRC[i])
    ls = [l for l in SRC[a:b + 1] if not any(s in l for s in ("cx.rot(", "cx.bal(", "cx.link(", "cx.cmp("))]
    ls = [l.replace(" && cx.mode == Mode::Avl", "").replace(" && cx.mode != Mode::Plain", "") for l in ls]
    ind = min(len(l) - len(l.lstrip()) for l in ls if l.strip())
    return [l[ind:] for l in ls]


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def rs(lines, size=18, head=SIMPLE):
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


def trace(name):
    return load_trace(f"demo/out/{name}.txt")


def by_key(ops):
    """One part per inserted key: a part ends before the first op about the next key."""
    parts, cur, key = [], [], None
    for o in ops:
        k = o["key"] if o["op"] == "cmp" else key
        if o["op"] == "link" and o["parent"] is None and key is None:
            k = o["child"]
        if k != key and cur:
            parts.append(cur)
            cur = []
        key = k
        cur.append(o)
    return parts + [cur]


def flat(parts):
    return [o for p in parts for o in p]


def before_rot(ops, n=1):
    """Split ops before the n-th rotation."""
    ks = [i for i, o in enumerate(ops) if o["op"] == "rot"]
    return ops[:ks[n - 1]], ops[ks[n - 1]:]


SEQ, PLAIN = by_key(trace("seq")), trace("seq_plain")
ROT, DBL = by_key(trace("rotate")), by_key(trace("double"))
REMOVE = trace("remove")
R0 = next(i for i, o in enumerate(REMOVE) if o["op"] == "cmp")
assert len(SEQ) == 15 and len(ROT) == 6 and len(DBL) == 6
assert sum(o["op"] == "rot" for o in flat(SEQ)) == 11
assert sum(o["op"] == "cmp" for o in flat(SEQ)) == 45 and sum(o["op"] == "cmp" for o in PLAIN) == 105


class Replay(Sec):
    """Helper: play a part of a trace for the length of sentence k, with a caption."""
    cap_ = None

    def _cap(self, text, color, rt=0.4):
        new = cap(text, color)
        if self.cap_ is None:
            self.cap_ = new
            return FadeIn(new, run_time=rt)
        return Transform(self.cap_, new, run_time=rt)

    def run(self, k, view, ops, text, color=YELLOW):
        self.L(k, [view.replay(ops, dur(self, k) - 0.2), self._cap(text, color)])

    def say(self, k, text, color=GREEN, *more):
        self.L(k, self._cap(text, color, 0.6), *more)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES & ALGORITHMS  ·  10", 20, BLUE, weight="BOLD")
        big = T("Self-balancing trees: AVL", 58, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = chip("sorted input turned our search tree into a list", RED, 21)
        b = chip("notice when one side gets too deep, repair it with a rotation", BLUE, 21)
        c = chip("Adelson-Velsky and Landis, 1962", DIM, 20)
        d = chip("Rust, with every comparison, balance check and rotation replayed", YELLOW, 21)
        e = chip("insert 1..15 in order: a perfect tree", GREEN, 21)
        env = T("small VPS  ·  rustc 1.75  ·  std only  ·  all output is real", 20, GREEN)
        fit(VGroup(kick, big, bar, a, b, c, d, e, env).arrange(DOWN, buff=0.24), top=3.4)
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
        t = title("The same keys, in the same order: 1 to 15")
        a = AvlView(range(1, 16), width=5.8, top=2.0, level=0.255, r=0.165, x=-3.6, size=12, badges=False)
        b = AvlView(range(1, 16), width=6.6, top=1.7, level=0.85, r=0.2, x=3.2, size=15, badges=False).jump(flat(SEQ))
        ra = chip("height 15, 105 comparisons", RED, 19).move_to([-4.8, -1.2, 0])
        rb = chip("height 4, 45 comparisons", GREEN, 19).move_to([3.2, -1.5, 0])
        n = T("both valid, both in order: we are free to change the shape", 21, YELLOW).move_to([0, -2.3, 0])
        self.add(t, a)
        self.L(0, a.replay([o for o in PLAIN if o["op"] == "link"], dur(self, 0) - 0.1))
        self.L(1, up(ra))
        self.L(2, FadeIn(b), up(rb))
        self.L(3, FadeIn(n))
        self.L(4, Indicate(n, color=GREEN))


# ---------------------------------------------------------------- invariant
class Invariant(Replay):
    SID = "invariant"

    def body(self):
        t = title("The rule")
        v = AvlView([50, 30, 70, 20, 40, 10], top=1.95, level=0.95, r=0.34).jump(flat(ROT[:5]))
        rule = chip("| height(right) - height(left) | <= 1, at every node", GREEN, 21).move_to([0, -1.6, 0])
        leg = VGroup(*[chip(s, c, 17) for s, c in (("yellow = compare", YELLOW), ("green = balance check", GREEN),
                                                  ("purple = pointer change", PURPLE), ("red = rule broken", RED))])
        leg.arrange(RIGHT, buff=0.2).move_to([0, -2.25, 0])
        h = T("heights:  empty 0,  leaf 1", 20, DIM).move_to([-4.2, 2.1, 0])
        self.add(t)
        self.L(0, FadeIn(v), up(rule))
        self.L(1, FadeIn(h))
        self.L(2, Indicate(VGroup(v.badges[50][-1], v.badges[30][0], v.badges[70][0]), color=YELLOW, scale_factor=1.6))
        self.L(3, Indicate(v.nodes[50], color=GREEN))
        self.L(4, v.replay(ROT[5][:-3], dur(self, 4) - 0.1))
        self.L(5, LaggedStart(*[up(c) for c in leg], lag_ratio=0.5, run_time=3.0))


# ---------------------------------------------------------------- limit
class Limit(Sec):
    SID = "limit"

    def body(self):
        t = title("How deep can it get?")
        v = AvlView(range(1, 13), width=6.4, top=1.8, level=0.72, r=0.23, x=-3.5, size=16).jump(REMOVE[:R0])
        lab = T("the thinnest tree of height 5: 12 nodes", 18, DIM).move_to([-3.5, -1.95, 0])
        l = cmd("./avl limit")
        a = term(l, 19, head="./avl limit  (computed)")
        f = chip("N(h) = N(h-1) + N(h-2) + 1", PURPLE, 21)
        n = chip("height <= about 1.44 log2 n", GREEN, 21)
        g = VGroup(a, f, n).arrange(DOWN, buff=0.25)
        g.scale(min(1.0, 4.9 / g.height)).move_to([3.7, 0.05, 0])
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(v), FadeIn(lab))
        self.L(2, up(f))
        self.L(3, FadeIn(a), Create(h := hl(VGroup(*a.lines[2:8]))))
        self.L(4, Transform(h, hl(a.lines[8], GREEN)))
        self.L(5, Transform(h, hl(a.lines[9], GREEN)), up(n))


# ---------------------------------------------------------------- rotation
class Rotate(Replay):
    SID = "rotate"

    def body(self):
        self.add(title("A rotation, replayed", "from demo/out/rotate.txt"))
        v = AvlView([50, 30, 70, 20, 40, 10], top=1.7, level=0.95, r=0.34).jump(flat(ROT[:5]))
        self.add(v)
        pre, post = before_rot(ROT[5])
        cols = VGroup(*[Line([v.xs[k], 2.0, 0], [v.xs[k], -1.7, 0], color=DIM, stroke_width=1.5) for k in v.keys])
        self.run(0, v, pre, "insert 10: node 50 is at -2", RED)
        self.run(1, v, post, "rotate right at 50: 30 comes up, 50 goes down", PURPLE)
        self.say(2, "40 changes sides: 30 < 40 < 50", YELLOW, Indicate(v.nodes[40], color=YELLOW, scale_factor=1.4))
        self.say(3, "every node stays in its column: the order is the same", GREEN, FadeIn(cols), FadeOut(cols))
        self.say(4, "three links changed: O(1)")


class RotateCode(Sec):
    SID = "rotate_code"

    def body(self):
        t = title("rotate_right in Rust")
        l1 = part("struct Node {", "right: Link,") + ["}"]
        l2 = part("fn rotate_right(", "*link = Some(top)") + ["}"]
        a, c = rs(l1, 19, "demo/avl.rs (excerpt)"), rs(l2, 19)
        fit(VGroup(a, c).arrange(RIGHT, buff=0.35))
        C = lambda s: c.lines[at(l2, s)]
        self.add(t)
        self.L(0, FadeIn(a), Create(h := hl(a.lines[at(l1, "height")])))
        self.L(1, FadeIn(c), Transform(h, hl(VGroup(C("let mut old"), C("let mut top")))))
        self.L(2, Transform(h, hl(C("old.left = top.right"), PURPLE)))
        self.L(3, Transform(h, hl(C("top.right = Some(old)"), PURPLE)), Transform(h, hl(C("*link"), PURPLE)))
        self.L(4, Transform(h, hl(C("old.update"), RED)))
        self.L(5, FadeOut(h))


# ---------------------------------------------------------------- the cases
def small(x):
    return AvlView([10, 20, 30], width=4.6, top=1.4, level=1.05, r=0.36, x=x, size=24)


class Single(Replay):
    SID = "single"

    def body(self):
        self.add(title("A straight line: one rotation", "from demo/out/ll.txt and rr.txt"))
        a, b = small(-3.4), small(3.4)
        la = T("insert 30, 20, 10", 20, FG, mono=True).move_to([-3.4, -1.5, 0])
        lb = T("insert 10, 20, 30", 20, FG, mono=True).move_to([3.4, -1.5, 0])
        self.add(a, b)
        self.say(0, "left-left and right-right", YELLOW)
        self.L(1, [a.replay(trace("ll"), dur(self, 1) - 0.2), FadeIn(la, run_time=0.4)])
        self.L(2, [b.replay(trace("rr"), dur(self, 2) - 0.2), FadeIn(lb, run_time=0.4)])
        self.say(3, "the middle key comes up", GREEN, Indicate(VGroup(a.nodes[20], b.nodes[20]), color=GREEN))


class Bug(Replay):
    SID = "bug"

    def body(self):
        self.add(title("A bend: one rotation is not enough", "from demo/out/bug.txt"))
        v = AvlView([10, 20, 30], width=7.0, top=1.5, level=1.15, r=0.4, size=26)
        self.add(v)
        pre, post = before_rot(trace("bug"))
        self.run(0, v, pre, "insert 30, 10, 20: node 30 is at -2, with a bend", RED)
        self.say(1, "rotate right at 30 anyway?", YELLOW)
        self.run(2, v, post, "now 10 is at +2: mirrored, not repaired", RED)
        self.say(3, "the deep middle subtree only changes sides", YELLOW, Indicate(v.nodes[20], color=RED))
        self.say(4, "the classic AVL bug: lookups still work, the tree gets deeper", RED)


class Double(Replay):
    SID = "double"

    def body(self):
        self.add(title("A bend: two rotations", "from demo/out/lr.txt and rl.txt"))
        a, b = small(-3.4), small(3.4)
        la = T("insert 30, 10, 20", 20, FG, mono=True).move_to([-3.4, -1.5, 0])
        lb = T("insert 10, 30, 20", 20, FG, mono=True).move_to([3.4, -1.5, 0])
        lr = trace("lr")
        pre, post = before_rot(lr)
        first, second = before_rot(post, 2)
        a.jump(pre)
        self.add(a, b, la)
        self.say(0, "1. straighten the bend    2. rotate as before", YELLOW)
        self.run(1, a, first, "rotate the child 10 to the left: a straight line", PURPLE)
        self.run(2, a, second, "rotate 30 to the right: done", GREEN)
        self.L(3, [b.replay(trace("rl"), dur(self, 3) - 0.2), FadeIn(lb, run_time=0.4), self._cap("the mirror image: right, then left", YELLOW)])
        self.say(4, "the middle key ends up on top", GREEN, Indicate(VGroup(a.nodes[20], b.nodes[20]), color=GREEN))


class DoubleRun(Replay):
    SID = "double_run"

    def body(self):
        self.add(title("A double rotation in a larger tree", "from demo/out/double.txt"))
        v = AvlView([20, 40, 50, 55, 60, 70], top=1.7, level=0.95, r=0.34).jump(flat(DBL[:5]))
        self.add(v)
        pre, post = before_rot(DBL[5])
        first, second = before_rot(post, 2)
        self.say(0, "insert 55", YELLOW)
        self.run(1, v, pre, "60 is at -1, 40 is at +2: different signs, a bend", RED)
        self.run(2, v, first, "60 rotates right: 50 comes up, 55 changes sides", PURPLE)
        self.run(3, v, second, "40 rotates left: 50 is the new root, height 3", PURPLE)
        self.say(4, "same height as before the insert: nothing to do above")


# ---------------------------------------------------------------- code
class FixCode(Sec):
    SID = "fix_code"

    def body(self):
        t = title("fix: all four cases")
        l = part("fn fix(", "height(link) != before") + ["}"]
        c = rs(l, 18)
        fit(c)
        C = lambda s: c.lines[at(l, s)]
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(C("fn fix("))))
        self.L(1, Transform(h, hl(VGroup(*c.lines[at(l, "node.update"):at(l, "let (bf") + 1]))))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "bf == 2"):at(l, "rotate_left(link") + 1]), RED)))
        self.L(3, Transform(h, hl(VGroup(*c.lines[at(l, "bf == -2"):at(l, "rotate_right(link") + 1]), BLUE)))
        self.L(4, Transform(h, hl(C("!= before"), GREEN)))


class InsertCode(Sec):
    SID = "insert_code"

    def body(self):
        t = title("insert: down, and back up")
        l = part("fn insert(", "changed && fix(") + ["}"]
        c = rs(l, 18)
        n = chip("depth of the recursion = height of the tree: at most 28 for a million keys", BLUE, 19)
        n2 = chip("contains: the same loop as in dsa09", GREEN, 19)
        fit(VGroup(c, n, n2).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[at(l, "let Some(node)"):at(l, "};") + 1]), PURPLE)))
        self.L(2, Transform(h, hl(VGroup(*c.lines[at(l, "Less =>"):at(l, "Equal =>") + 1]))))
        self.L(3, Transform(h, hl(c.lines[at(l, "changed && fix")], GREEN)))
        self.L(4, up(n))
        self.L(5, FadeOut(h), up(n2))


# ---------------------------------------------------------------- 1..15
class SeqBase(Replay):
    def start(self, n):
        self.add(title("Insert 1 to 15, in order", "from demo/out/seq.txt"))
        v = AvlView(range(1, 16), width=12.6, top=1.7, level=0.78, r=0.29, size=20)
        if n:
            v.jump(flat(SEQ[:n]))
        self.add(v)
        return v


class SeqA(SeqBase):
    SID = "seq_a"

    def body(self):
        v = self.start(0)
        self.run(0, v, flat(SEQ[0:3]), "insert 1, 2, 3: 2 becomes the root")
        self.run(1, v, flat(SEQ[3:5]), "insert 4, 5: rotate left at 3")
        self.run(2, v, SEQ[5], "insert 6: rotate left at 2, 3 changes sides")
        self.run(3, v, SEQ[6], "insert 7: rotate left at 5")


class SeqB(SeqBase):
    SID = "seq_b"

    def body(self):
        v = self.start(7)
        self.run(0, v, flat(SEQ[7:9]), "insert 8, 9: rotate left at 7")
        self.run(1, v, SEQ[9], "insert 10: rotate left at 6, 7 changes sides")
        self.run(2, v, SEQ[10], "insert 11: rotate left at 9")
        self.run(3, v, SEQ[11], "insert 12: rotate left at the root, 8 comes up")


class SeqC(SeqBase):
    SID = "seq_c"

    def body(self):
        v = self.start(12)
        self.run(0, v, SEQ[12], "insert 13: rotate left at 11")
        self.run(1, v, SEQ[13], "insert 14: rotate left at 10, 11 changes sides")
        self.run(2, v, SEQ[14], "insert 15: rotate left at 13")
        self.say(3, "15 keys  ·  height 4  ·  11 rotations  ·  45 comparisons")
        self.say(4, "the worst input for a plain tree gives a perfect tree", GREEN)


# ---------------------------------------------------------------- remove
class RemoveRun(Replay):
    SID = "remove_run"

    def body(self):
        self.add(title("remove can need several repairs", "from demo/out/remove.txt"))
        v = AvlView(range(1, 13), width=11.6, top=1.7, level=0.78, r=0.3, size=20).jump(REMOVE[:R0])
        ops = REMOVE[R0:]
        pre, post = before_rot(ops)
        ks = [i for i, o in enumerate(post) if o["op"] == "bal" and o["node"] == 8]
        first, second = post[:ks[0]], post[ks[0]:]
        self.say(0, "delete as in dsa09, then fix on the way up", YELLOW)
        self.L(1, FadeIn(v), self._cap("the thinnest tree of height 5; remove 12", YELLOW))
        self.run(2, v, pre + first, "11 is at -2: rotate right.  This side is now lower", RED)
        self.run(3, v, second, "the root is at -2 as well: rotate right", RED)
        self.say(4, "insert: at most one repair.   delete: up to O(log n)", BLUE)
        self.say(5, "height 5 became height 4, with one key less")


# ---------------------------------------------------------------- test, scale, time
class Test(Sec):
    SID = "test"

    def body(self):
        t = title("Test the invariant, not only the answers")
        l = part("fn check(", "assert!((l - r)") + ["    n.height", "}"]
        c = rs(l, 18, "demo/avl.rs (excerpt)")
        a = term(cmd("./avl test"), 20, head=ENV)
        n = chip("lookups are right even in a badly balanced tree", YELLOW, 21)
        fit(VGroup(c, a, n).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[at(l, "assert!(lo")])), Transform(h, hl(c.lines[at(l, "assert!((l")])))
        self.L(2, FadeOut(h), FadeIn(a))
        self.L(3, up(n))


class Scale(Sec):
    SID = "scale"

    def body(self):
        t = title("A million keys", "measured on a small VPS")
        l, l2 = cmd("./avl scale"), cmd("./avl sorted")
        a, b = term(l, 19, head=ENV), term(l2, 19, head="sorted input, time to insert all keys")
        fit(VGroup(a, b).arrange(DOWN, buff=0.4), top=2.2)
        self.add(t)
        self.L(0, FadeIn(a), Create(h := hl(VGroup(*a.lines[4:6]), GREEN)))
        self.L(1, Transform(h, hl(a.lines[6], RED)))
        self.L(2, Transform(h, hl(VGroup(*a.lines[2:6]), PURPLE)))
        self.L(3, FadeIn(b), Transform(h, hl(b.lines[-1], YELLOW)))


class Time(Sec):
    SID = "time"

    def body(self):
        t = title("Shuffled keys: AVL vs std", "a million keys, measured on a small VPS")
        l = cmd("./avl time")
        a = term(l, 20, head=ENV)
        n1 = chip("one allocation per key: the cache misses stay", RED, 21)
        n2 = chip("AVL removes the worst case, not the average cost", GREEN, 21)
        fit(VGroup(a, n1, n2).arrange(DOWN, buff=0.35), top=2.2)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(VGroup(*a.lines[6:8]))))
        self.L(2, Transform(h, hl(VGroup(*a.lines[2:4]), PURPLE)))
        self.L(3, Transform(h, hl(a.lines[8], GREEN)), up(n1))
        self.L(4, FadeOut(h), up(n2))


# ---------------------------------------------------------------- the family
class Others(Sec):
    SID = "others"

    def body(self):
        t = title("Relatives")
        g = VGroup(box("red-black tree", 11.5, 0.85, RED, size=22, sub="looser rule: up to about 2 log2 n levels"),
                   box("fewer rotations", 11.5, 0.85, PURPLE, size=22, sub="at most 2 for an insert, 3 for a delete (kernel.org, rbtree)"),
                   box("Linux kernel", 11.5, 0.85, BLUE, size=22, sub="high-resolution timers, the file descriptors in epoll"),
                   box("the node is inside your struct", 11.5, 0.85, BLUE, size=22, sub="no extra allocation"),
                   box("BTreeMap", 11.5, 0.85, GREEN, size=22, sub="many keys side by side in each node: the default choice in Rust"))
        fit(g.arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, up(g[k]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("AVL: both sides differ by at most one level", 11.5, 0.8, BLUE, size=22),
                   box("height <= about 1.44 log2 n, for any input", 11.5, 0.8, GREEN, size=22),
                   box("a rotation changes three links and keeps the order", 11.5, 0.8, PURPLE, size=22, sub="straight line: one.   bend: two"),
                   box("insert: one repair.   delete: continue up the path", 11.5, 0.8, YELLOW, size=22, sub="until the height no longer changes"))
        g.arrange(DOWN, buff=0.22)
        nx = chip("Later in DSA: tries, graphs, and more", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.35))
        self.add(t)
        for k in range(4):
            self.L(k, up(g[k]))
        self.L(4, up(nx))
        self.L(5, 0.3)
