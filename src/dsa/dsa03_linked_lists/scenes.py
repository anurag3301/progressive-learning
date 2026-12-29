"""dsa03 scenes. The list animations replay demo/out/trace.txt (printed by demo/list.rs) through
listview.py; numbers and terminal lines come from demo/out/*.txt. Everything was run on a small VPS
(Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart,
    Line, Rectangle, TransformFromCopy, VGroup, Write,
)

from algo import load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)
from listview import ListView, segments

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
VPS = "one million numbers  ·  small VPS, rustc 1.75"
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


def rs(lines, size=26, head=None):
    return code(lines, size, head=head, language="rust")


def dur(scene, k):
    return scene._sents[k]["dur"]


OPS = load_trace("demo/out/trace.txt")
SEGS = [ops for _, ops in segments(OPS)]     # push_front x4, push_back 99, pop_front, reverse, remove 17
ORDER = [5, 8, 17, 42, 99]
REPLAY = "replayed from demo/out/trace.txt"


def view(seg, y=0.0):
    """The list as it was before trace segment `seg`."""
    v = ListView(OPS, ORDER)
    v.move_to([0, y, 0]).place()
    return v.apply_all([o for s in SEGS[:seg] for o in s])


def node(v, color=BLUE, s=1.0):
    val = Rectangle(width=1.0, height=0.85).set_stroke(color, 3).set_fill(PANEL, 1)
    nxt = Rectangle(width=0.5, height=0.85).set_stroke(color, 3).set_fill(PANEL, 1)
    VGroup(val, nxt).arrange(RIGHT, buff=0)
    return VGroup(VGroup(val, nxt), T(str(v), 26, FG, mono=True).move_to(val), T("•", 22, DIM).move_to(nxt)).scale(s)


def link(a, b, color=FG):
    """An arrow from node a's link cell to node b."""
    ar = arrow(a, b, how="right", color=color)
    ar.put_start_and_end_on(a[0][1].get_center(), b[0][0].get_left())
    return ar


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  03", 20, BLUE, weight="BOLD")
        big = T("The list that never moves", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        ns = VGroup(*[node(v) for v in (5, 8, 17, 42)])
        for n, (x, y) in zip(ns, ((-4.8, -0.3), (-1.6, -1.6), (1.6, -0.2), (4.8, -1.4))):
            n.move_to([x, y, 0])
        fit(stack(kick, big, bar, buff=0.4), top=3.3, bottom=0.7)
        ls = VGroup(*[link(ns[k], ns[k + 1]) for k in range(3)])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2)
        self.L(3, LaggedStart(*[FadeIn(n) for n in ns], lag_ratio=0.4, run_time=2))
        self.L(4, LaggedStart(*[GrowArrow(a) for a in ls], lag_ratio=0.4, run_time=1.6))
        self.L(5)
        self.L(6, GrowFromEdge(bar, LEFT))
        self.L(7)
        self.L(8)


class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("A treasure hunt")
        notes = VGroup(box("tree", 2.4, 1.1, YELLOW, 26, sub="look behind the shed", subsize=15),
                       box("shed", 2.4, 1.1, YELLOW, 26, sub="look under the bench", subsize=15),
                       box("bench", 2.4, 1.1, YELLOW, 26, sub="that's all", subsize=15)).arrange(RIGHT, buff=1.4).move_to([0, 1.5, 0])
        na = VGroup(*[arrow(notes[k], notes[k + 1], how="right", color=YELLOW) for k in range(2)])
        ns = VGroup(*[node(v) for v in (5, 8, 17)]).arrange(RIGHT, buff=1.4).move_to([1.0, -1.0, 0])
        ls = VGroup(*[link(ns[k], ns[k + 1]) for k in range(2)])
        head = box("head", 1.5, 0.8, GREEN, 24).next_to(ns[0], LEFT, buff=1.1)
        ha = arrow(head, ns[0], how="right", color=GREEN)
        none = T("None", 24, RED, mono=True).next_to(ns[2], RIGHT, buff=0.3)
        name = T("node", 24, BLUE).next_to(ns[1], DOWN, buff=0.35)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(notes[0]))
        self.L(2, GrowArrow(na[0]), FadeIn(notes[1]))
        self.L(3, GrowArrow(na[1], run_time=0.7), FadeIn(notes[2], run_time=0.7))
        self.L(4)
        self.L(5, LaggedStart(*[FadeIn(n) for n in ns], lag_ratio=0.4, run_time=2))
        self.L(6, LaggedStart(*[GrowArrow(a) for a in ls], lag_ratio=0.5, run_time=1.6))
        self.L(7, 1.2, [FadeIn(head), GrowArrow(ha)])
        self.L(8, FadeIn(none))
        self.L(9)
        self.L(10, up(name))


class Node(Sec):
    SID = "node"

    def body(self):
        t = title("A node in Rust")
        c = rs(["type Link = Option<Box<Node>>;",
                " ",
                "struct Node {",
                "    val: u32,",
                "    next: Link,",
                "}"], 28, head="demo/list.rs  (excerpt)")
        n = node(17, s=1.6)
        labs = VGroup(T("value", 20, DIM).next_to(n[0][0], DOWN, buff=0.15), T("link", 20, DIM).next_to(n[0][1], DOWN, buff=0.15))
        fit(row(c, VGroup(n, labs), buff=1.2), bottom=-1.4)
        opt = chip("Option: a node, or nothing", YELLOW, 24)
        own = chip("Box: its own memory, one owner", PURPLE, 24)
        row(opt, own, buff=0.5).move_to([0, -2.05, 0])
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(VGroup(*L[3:5]))), [FadeIn(n), FadeIn(labs)])
        self.L(2, FadeOut(b, run_time=0.6), Create(b := hl(L[0]), run_time=0.8))
        self.L(3)
        self.L(4)
        self.L(5, up(opt))
        self.L(6, up(own))
        self.L(7, Indicate(own, color=PURPLE))
        self.L(8, FadeOut(b))


class Push(Sec):
    SID = "push"

    def body(self):
        t = title("Adding at the front", REPLAY)
        v, ops = view(0), SEGS[0]              # 4 pushes x (new, link, ptr)
        sm = chip("new node, arrow, head", GREEN, 26).move_to([0, -1.9, 0])
        self.add(t, v)
        self.L(0)
        self.L(1)
        self.L(2, v.replay(ops[0:3], dur(self, 2)))
        self.L(3, v.replay(ops[3:5], dur(self, 3)))
        self.L(4)
        self.L(5, v.replay(ops[5:6], dur(self, 5)))
        self.L(6, v.replay(ops[6:9], dur(self, 6) + 0.6))
        self.L(7, v.replay(ops[9:12], dur(self, 7) + 0.6))
        self.L(8)
        self.L(9, up(sm))
        self.L(10)


class Take(Sec):
    SID = "take"

    def body(self):
        t = title("One small trick: take")
        c = rs(["let node = Box::new(Node {",
                "    val,",
                "    next: self.head.take(),",
                "});",
                "self.head = Some(node);"], 26, head="demo/list.rs, push_front  (shortened, line split)")
        hd = box("head", 2.8, 1.1, GREEN, 22, sub=" ", subsize=26)
        nn = box("the new node's next", 3.4, 1.1, BLUE, 22, sub=" ", subsize=26)
        r = row(hd, nn, buff=2.4)
        fit(stack(r, c, buff=0.55))
        for b in (hd, nn):
            b[1][0].move_to([b.get_x(), b.get_top()[1] - 0.28 * b.height, 0])
            b[1].remove(b[1][1])
        y = hd.get_y() - 0.2 * hd.height
        old = T("node 17", 24, YELLOW, mono=True).move_to([hd.get_x(), y, 0])
        dst = T("node 17", 24, YELLOW, mono=True).move_to([nn.get_x(), y, 0])
        none = T("None", 24, RED, mono=True).move_to(old)
        new = T("node 8", 24, GREEN, mono=True).move_to(old)
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c), Create(b := hl(L[2])))
        self.L(1, [FadeIn(hd), FadeIn(old), FadeIn(nn)])
        self.L(2, Indicate(old, color=YELLOW))
        self.L(3)
        self.L(4, 1.2, TransformFromCopy(old, dst, run_time=1.3), [FadeOut(old), FadeIn(none)])
        self.L(5, Indicate(none, color=RED))
        self.L(6, FadeOut(b, run_time=0.5), [Create(b := hl(L[4], GREEN)), FadeOut(none), FadeIn(new)])
        self.L(7, FadeOut(b))
        self.L(8)


class Back(Sec):
    SID = "back"

    def body(self):
        t = title("Adding at the end", REPLAY)
        v, ops = view(1), SEGS[1]              # cmp x4, new 99, link 42 -> 99
        cost = chip("the walk grows with the list:  O(n)", RED, 26).move_to([0, -1.9, 0])
        self.add(t, v)
        self.L(0)
        self.L(1)
        self.L(2, Indicate(v.ptrs["head"], color=GREEN))
        self.L(3)
        self.L(4, v.replay(ops[0:4], dur(self, 4)))
        self.L(5)
        self.L(6, Indicate(v.nodes[42][0], color=YELLOW))
        self.L(7, v.replay(ops[4:6], dur(self, 7)))
        self.L(8)
        self.L(9, up(cost))


class Pop(Sec):
    SID = "pop"

    def body(self):
        t = title("Taking from the front", REPLAY)
        v, ops = view(2), SEGS[2]              # head -> 8, free 5
        sm = chip("the front is quick:  O(1)", GREEN, 26).move_to([0, -1.9, 0])
        self.add(t, v)
        self.L(0)
        self.L(1, v.replay(ops[0:1], dur(self, 1)))
        self.L(2, v.replay(ops[1:2], dur(self, 2) + 0.4))
        for k in range(3, 8):
            self.L(k)
        self.L(8, up(sm))


class Reverse(Sec):
    SID = "reverse"

    def body(self):
        t = title("Turning the list around")
        ns = VGroup(*[node(v) for v in (8, 17, 42)]).arrange(RIGHT, buff=1.4).move_to([0, 1.55, 0])
        ls = VGroup(*[link(ns[k], ns[k + 1]) for k in range(2)])
        back = VGroup(*[Line(ns[k + 1][0].get_bottom() + DOWN * 0.08, ns[k][0].get_bottom() + DOWN * 0.08, color=GREEN, path_arc=-0.7,
                             stroke_width=5).add_tip(tip_length=0.2) for k in range(2)])
        c = rs(["while let Some(mut node) = cur {",
                "    cur = node.next.take();",
                "    node.next = prev;",
                "    prev = Some(node);",
                "}"], 26, head="demo/list.rs, reverse  (excerpt)")
        fit(c, top=0.2)
        L = c.lines
        self.add(t)
        self.L(0, [FadeIn(ns), FadeIn(ls)])
        self.L(1)
        self.L(2, Indicate(ls, color=YELLOW))
        self.L(3, Indicate(ns[1], color=YELLOW))
        self.L(4, FadeOut(ls[0], run_time=0.6), Create(back[0]))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(ls[1]))
        self.L(8, FadeIn(c, run_time=0.8), Create(hl(L[1], BLUE)), 0.6, Create(hl(L[2], GREEN)))


class Turn(Sec):
    SID = "turn"

    def body(self):
        t = title("Watching the arrows turn", REPLAY)
        v, ops = view(3, y=0.1), SEGS[3]       # (cur, link, prev) x 4, then head
        self.add(t, v)
        self.L(0)
        for k in range(4):
            self.L(k + 1, v.replay(ops[3 * k:3 * k + 3], dur(self, k + 1) + 0.4))
        self.L(5, [v.hide_ptr("cur"), v.hide_ptr("prev")])
        self.L(6)
        self.L(7, v.replay(ops[12:], dur(self, 7)))
        self.L(8, LaggedStart(*[Indicate(v.nodes[k][1], color=GREEN) for k in (99, 42, 17, 8)], lag_ratio=0.7, run_time=3.4))
        self.L(9)


class Remove(Sec):
    SID = "remove"

    def body(self):
        t = title("Taking out the middle", REPLAY)
        v, ops = view(4, y=0.1), SEGS[4]       # cmp 99, 42, 17, link 42 -> 8, free 17
        for p in ("cur", "prev"):
            v.ptrs[p].set_opacity(0)
        sm = chip("finding it: a walk.   fixing it: one arrow", YELLOW, 26).move_to([0, -1.9, 0])
        self.add(t, v)
        self.L(0)
        self.L(1)
        self.L(2, v.replay(ops[0:3], dur(self, 2)))
        self.L(3, v.replay(ops[3:4], dur(self, 3)))
        self.L(4, v.replay(ops[4:5], dur(self, 4) + 0.4))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(sm))


class Dominoes(Sec):
    SID = "dominoes"

    def body(self):
        t = title("Letting go of a long list")
        fr = VGroup(*[box(f"drop node {k}", 3.2, 0.62, YELLOW if k < 3 else RED, size=22) for k in (1, 2, 3)]
                    + [box("...", 3.2, 0.62, RED, size=22)]).arrange(UP, buff=0.1)
        lab = T("the stack", 22, DIM).next_to(fr, DOWN, buff=0.2)
        VGroup(fr, lab).move_to([-4.5, -0.1, 0])
        few = term(["$ ./naive_drop 1000", "built 1000 nodes, first value 999, dropping", "dropped"], 20, head=ENV)
        lot = term(["$ ./naive_drop 100000", "built 100000 nodes, first value 99999, dropping",
                    "thread '<unknown>' has overflowed its stack", "fatal runtime error: stack overflow"], 20,
                   head="the same program, 256 KiB stack  (blank line removed)")
        g = stack(few, lot, buff=0.45, aligned_edge=LEFT)
        g.scale_to_fit_width(min(g.width, 8.0)).move_to([2.6, 0, 0])
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(fr[0], shift=DOWN * 0.2))
        self.L(2, FadeIn(fr[1], shift=DOWN * 0.2), 0.6, FadeIn(fr[2], shift=DOWN * 0.2))
        self.L(3, FadeIn(fr[3], shift=DOWN * 0.2))
        self.L(4, FadeIn(lab))
        self.L(5, FadeIn(few))
        self.L(6, FadeIn(lot), 0.5, Create(hl(VGroup(*lot.lines[2:4]), RED)))
        self.L(7)
        self.L(8)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("One node at a time")
        ns = VGroup(*[node(v) for v in (8, 17, 42, 99)]).arrange(RIGHT, buff=1.0).move_to([0, 1.7, 0])
        ls = VGroup(*[link(ns[k], ns[k + 1]) for k in range(3)])
        c = rs(["let mut cur = self.head.take();",
                "while let Some(mut node) = cur {",
                "    cur = node.next.take();",
                "}"], 26, head="demo/list.rs, impl Drop for List  (excerpt)")
        ok = term(["$ ./list deep 100000", "built 100000 nodes, dropping", "dropped"], 20, head=ENV)
        fit(row(c, ok, buff=0.5), top=0.7)
        L = c.lines
        self.add(t)
        self.L(0, [FadeIn(ns), FadeIn(ls)], FadeIn(c))
        self.L(1, FadeOut(ls[0]), Create(b := hl(L[2])))
        self.L(2, 1.0, FadeOut(ns[0], shift=DOWN * 0.3))
        self.L(3)
        self.L(4, FadeOut(ls[1], run_time=0.7), FadeOut(ns[1], shift=DOWN * 0.3))
        self.L(5, [FadeOut(ls[2]), FadeOut(ns[2], shift=DOWN * 0.3)])
        self.L(6, FadeOut(ns[3], shift=DOWN * 0.3), FadeOut(b))
        self.L(7, FadeIn(ok))
        self.L(8)


class Owners(Sec):
    SID = "owners"

    def body(self):
        t = title("Who owns the middle one?")
        ns = VGroup(*[node(v, s=1.15) for v in ("a", "b", "c")]).arrange(RIGHT, buff=1.8).move_to([0, 1.2, 0])

        def arc(a, b, c, side):
            f = (lambda m: m[0].get_top() + UP * 0.08) if side > 0 else (lambda m: m[0].get_bottom() + DOWN * 0.08)
            return Line(f(a), f(b), color=c, path_arc=-0.8, stroke_width=5).add_tip(tip_length=0.2)
        fw = VGroup(*[arc(ns[k], ns[k + 1], GREEN, 1) for k in range(2)])
        bw = VGroup(*[arc(ns[k + 1], ns[k], RED, -1) for k in range(2)])
        e = term(["error[E0382]: borrow of moved value: `*a`"], 24, head="rustc doubly.rs  (first line)").move_to([0, -0.75, 0])
        w = row(chip("share it, and count the owners", BLUE, 24), chip("raw pointers, carefully", PURPLE, 24)).move_to([0, -2.05, 0])
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(ns), Create(fw, run_time=0.9))
        self.L(2, Create(bw))
        self.L(3, 1.0, Indicate(ns[1], color=YELLOW))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(e))
        self.L(7, 1.0, up(w[0]))
        self.L(8, up(w[1]))
        self.L(9)


def hbars(items, unit, wmax, y0, dy, x0=-3.0):
    """[(name, value, colour, text)] -> rows (label, bar, value), bars to one scale."""
    top, g = max(v for _, v, _, _ in items), VGroup()
    for k, (n, v, c, s) in enumerate(items):
        y = y0 - k * dy
        r = Rectangle(width=max(0.04, wmax * v / top), height=0.65, stroke_width=0).set_fill(c, 0.9)
        r.move_to([x0, y, 0], aligned_edge=LEFT)
        g.add(VGroup(T(n, 24, FG).next_to([x0, y, 0], LEFT, buff=0.3), r, T(f"{s} {unit}", 24, c).next_to(r, RIGHT, buff=0.25)))
    return g


def grow(r):
    return [GrowFromEdge(r[1], LEFT), FadeIn(r[2])]


class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("What one small number costs", VPS)
        g = hbars([("array (Vec)", 4, GREEN, "4"), ("our list", 32, RED, "32")], "bytes", 6.5, 1.5, 1.1)
        parts = VGroup(box("wrapping", 2.2, 0.9, DIM, 22), box("number", 2.2, 0.9, GREEN, 22), box("arrow", 3.0, 0.9, YELLOW, 22),
                       box("wrapping", 2.2, 0.9, DIM, 22)).arrange(RIGHT, buff=0.05).move_to([0, -1.2, 0])
        lab = T("one node (sizes not to scale)", 18, DIM).next_to(parts, DOWN, buff=0.2)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(g[0][0]), FadeIn(g[1][0]))
        self.L(2, grow(g[0]))
        self.L(3, grow(g[1]))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(parts[1]), FadeIn(parts[2]))
        self.L(7, 1.0, [FadeIn(parts[0]), FadeIn(parts[3]), FadeIn(lab)])
        self.L(8)


class Walk(Sec):
    SID = "walk"

    def body(self):
        t = title("Adding them all up", "time per number  ·  " + VPS)
        g = hbars([("array (Vec)", 1.28, GREEN, "1.3"), ("list, in order", 57.74, YELLOW, "58"),
                   ("list, scattered", 168.35, RED, "168")], "ns", 6.5, 1.4, 1.1)
        f = chip("more than 100 times slower", RED, 28).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(g[0][0]))
        self.L(1, grow(g[0]))
        self.L(2, FadeIn(g[1][0], run_time=0.5), grow(g[1]))
        self.L(3)
        self.L(4, Indicate(g[0], color=GREEN))
        self.L(5, Indicate(g[1], color=YELLOW))
        self.L(6)
        self.L(7, FadeIn(g[2][0], run_time=0.6), grow(g[2]))
        self.L(8, up(f))
        self.L(9)


class When(Sec):
    SID = "when"

    def body(self):
        t = title("Is it ever the right choice?")
        yes = stack(chip("things must never move", GREEN, 26), chip("you already stand at the right place", GREEN, 26),
                    chip("the Linux kernel does this a lot", BLUE, 26), buff=0.3)
        no = chip("an ordinary list of things:  use a Vec", YELLOW, 30)
        fit(stack(yes, no, buff=0.8))
        self.L(0, FadeIn(t))
        self.L(1, 0.8, up(yes[0]), 0.6, up(yes[1]))
        self.L(2)
        self.L(3, up(yes[2]))
        self.L(4, up(no))
        self.L(5)
        self.L(6, Indicate(no, color=YELLOW, scale_factor=1.05))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = VGroup(chip("every value in its own node, arrows in between", BLUE, 26),
                       chip("the front is quick, the rest is a walk", GREEN, 26),
                       chip("in Rust, every node has exactly one owner", PURPLE, 26),
                       chip("walking memory is slow: the array often wins", RED, 26)).arrange(DOWN, buff=0.35)
        nxt = T("Next: dsa04, stacks and queues", 24, DIM)
        fit(stack(items, nxt, buff=0.55))
        self.L(0, FadeIn(t))
        self.L(1, up(items[0]))
        self.L(2)
        self.L(3)
        self.L(4, up(items[1]))
        self.L(5, up(items[2]))
        self.L(6, up(items[3]))
        self.L(7)
        self.L(8, FadeIn(nxt))
