"""dsa03 scenes. The list animations replay demo/out/trace.txt (printed by demo/list.rs)
through listview.py; terminal panels are copied from demo/out.txt and demo/out/*.txt.
Everything was run on a small VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from algo import load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)
from listview import ListView, segments

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def rs(lines, size=19, head=None):
    return code(lines, size, head=head, language="rust")


def swap(b, new):
    return Transform(b, new)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def dur(scene, k):
    return scene._sents[k]["dur"]


def out(name):
    return Path("demo/out", name).read_text(encoding="utf-8").splitlines()


OPS = load_trace("demo/out/trace.txt")
SEGS = segments(OPS)      # push_front x4, push_back 99, pop_front, reverse, remove 17
ORDER = [5, 8, 17, 42, 99]
LIST_LINES = [l for l in out("trace.txt") if not l.startswith("TRACE")]


def before(seg_index):
    """All ops of the segments before seg_index (to start a scene mid-trace)."""
    return [o for s in SEGS[:seg_index] for o in s[1]]


def view(seg_index, y=-0.35):
    v = ListView(OPS, ORDER)
    v.move_to([0, y, 0]).place()
    v.apply_all(before(seg_index))
    return v


def caption(text):
    return T(text, 24, YELLOW, mono=True).move_to([0, 2.0, 0])


def outline(text, y=-1.95):
    return T(text, 22, GREEN, mono=True).move_to([0, y, 0])


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES  ·  03", 20, BLUE, weight="BOLD")
        big = T("Linked lists", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("dsa02: one buffer, elements side by side", DIM, 20).next_to(bar, DOWN, buff=0.4)
        cmpr = chip("today: one allocation per element, linked by pointers", BLUE, 20).next_to(prev, DOWN, buff=0.25)
        t1 = chip("Option<Box<Node>> in Rust: every alloc, link and free replayed", YELLOW, 20).next_to(cmpr, DOWN, buff=0.25)
        t2 = VGroup(*[chip(s, PURPLE, 20) for s in ("why Rust makes it hard", "the stack overflow in drop", "real cost")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.25)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  all output is real", 20, GREEN).next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, cmpr, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(cmpr, shift=UP * 0.2))
        self.L(2, FadeIn(t1, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- idea
def node_box(v, color=BLUE):
    val = Rectangle(width=0.9, height=0.75).set_stroke(color, 2.5).set_fill(PANEL, 1)
    nxt = Rectangle(width=0.5, height=0.75).set_stroke(color, 2.5).set_fill(PANEL, 1)
    VGroup(val, nxt).arrange(RIGHT, buff=0)
    return VGroup(VGroup(val, nxt), T(str(v), 24, FG, mono=True).move_to(val), T("•", 22, DIM).move_to(nxt))


class Idea(Sec):
    SID = "idea"

    def body(self):
        t = title("A chain of nodes")
        vals = [5, 8, 17, 42]
        nodes = VGroup(*[node_box(v) for v in vals]).arrange(RIGHT, buff=0.9).move_to([0.8, 0.9, 0])
        links = VGroup(*[arrow(nodes[k][0][1], nodes[k + 1][0][0], color=FG, how="right") for k in range(3)])
        for k, a in enumerate(links):
            a.put_start_and_end_on(nodes[k][0][1].get_center(), nodes[k + 1][0][0].get_left())
        none = T("None", 20, RED, mono=True).next_to(nodes[3], RIGHT, buff=0.35)
        nlab = VGroup(T("value", 16, DIM).next_to(nodes[0][0][0], UP, buff=0.1),
                      T("next", 16, DIM).next_to(nodes[0][0][1], UP, buff=0.1))
        head = box("head", 1.4, 0.75, GREEN, size=22).move_to([-5.6, 0.9, 0])
        ha = arrow(head, nodes[0], color=GREEN, how="right")
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(n, shift=UP * 0.2) for n in nodes], lag_ratio=0.25, run_time=1.4),
               [FadeIn(nlab), LaggedStart(*[GrowArrow(a) for a in links], lag_ratio=0.3, run_time=1.2)])
        self.L(1, FadeIn(head), GrowArrow(ha))
        self.L(2, FadeIn(none, shift=LEFT * 0.2), Indicate(nodes[3][0][1], color=RED))
        # the same chain scattered over the heap (addresses illustrative)
        heap = Rectangle(width=12.4, height=2.3).set_stroke(DIM, 1.5).move_to([0, -1.2, 0])
        hl_ = T("heap (addresses illustrative)", 16, DIM).next_to(heap, UP, buff=0.08).align_to(heap, LEFT)
        spots = [[-4.6, -0.6], [2.4, -1.75], [-1.4, -1.6], [4.6, -0.7]]
        addrs = ["0x..a0", "0x..f40", "0x..3c0", "0x..1e0"]
        sc = VGroup(*[node_box(v, PURPLE).scale(0.8).move_to([x, y, 0]) for v, (x, y) in zip(vals, spots)])
        al = VGroup(*[T(a, 14, DIM, mono=True).next_to(n, UP, buff=0.06) for a, n in zip(addrs, sc)])
        sl = VGroup(*[Line(sc[k][0][1].get_center(), sc[k + 1][0][0].get_center(), color=PURPLE, stroke_width=2.5).add_tip(tip_length=0.15)
                      for k in range(3)])
        self.L(3, FadeIn(heap), FadeIn(hl_), LaggedStart(*[FadeIn(n) for n in sc], lag_ratio=0.2, run_time=1.2),
               [FadeIn(al), LaggedStart(*[Create(l) for l in sl], lag_ratio=0.3, run_time=1.0)])
        walk = chip("element 4 = head, next, next, next: no index", YELLOW, 22).move_to([0, 2.3, 0])
        self.L(4, FadeIn(walk, shift=DOWN * 0.2),
               LaggedStart(*[Indicate(n, color=YELLOW) for n in nodes], lag_ratio=0.5, run_time=2.4))


# ---------------------------------------------------------------- costs
ROWS = [("push / pop at the front", "O(1)", "O(n): everything shifts"),
        ("insert / remove next to a node you hold", "O(1)", "O(n)"),
        ("index k, find a value", "O(n): walk", "index O(1), find O(n)"),
        ("push at the end (no tail pointer)", "O(n): walk", "amortized O(1)"),
        ("elements ever move?", "never", "on every grow")]


class Costs(Sec):
    SID = "costs"

    def body(self):
        t = title("What is cheap, what is not")
        hdr = VGroup(T("operation", 22, DIM), T("linked list", 22, BLUE, weight="BOLD"), T("Vec", 22, PURPLE, weight="BOLD"))
        rows = [hdr]
        for op, a, b in ROWS:
            rows.append(VGroup(T(op, 22), T(a, 22, GREEN if "O(1)" in a or a == "never" else RED, mono=True),
                               T(b, 22, GREEN if b.startswith(("index", "amort")) else RED, mono=True)))
        xs = [-6.3, 0.6, 3.5]
        for k, r in enumerate(rows):
            for j, c in enumerate(r):
                c.move_to([xs[j], 1.9 - k * 0.8, 0], aligned_edge=LEFT)
        tab = VGroup(*rows)
        line = Line([-6.4, 1.55, 0], [6.6, 1.55, 0], color=DIM, stroke_width=1.5)
        fit(VGroup(tab, line))
        self.add(t)
        self.L(0, FadeIn(hdr), Create(line))
        self.L(1, FadeIn(rows[1][:2], shift=UP * 0.1))
        self.L(2, FadeIn(rows[2][:2], shift=UP * 0.1))
        self.L(3, FadeIn(rows[3][:2], shift=UP * 0.1), FadeIn(rows[4][:2], shift=UP * 0.1))
        self.L(4, LaggedStart(*[FadeIn(r[2], shift=LEFT * 0.1) for r in rows[1:5]], lag_ratio=0.25, run_time=1.6))
        self.L(5, FadeIn(rows[5], shift=UP * 0.1))


# ---------------------------------------------------------------- types
TYPES = ["type Link = Option<Box<Node>>;",
         " ",
         "struct Node {",
         "    val: u32,",
         "    next: Link,",
         "}",
         " ",
         "pub struct List {",
         "    head: Link,",
         "    len: usize,",
         "    tr: Tracer,",
         "}"]


class Types(Sec):
    SID = "types"

    def body(self):
        t = title("The types")
        c = rs(TYPES, 22, head="demo/list.rs (excerpt)")
        c.move_to([-3.4, 0, 0])
        fit(c, w=6.6).set_x(-3.3)
        niche = chip("Box is never null: None = the null pointer", GREEN, 20)
        lay = VGroup(box("val", 1.4, 0.7, BLUE, size=18, sub="4 bytes", subsize=13),
                     box("padding", 1.4, 0.7, DIM, size=18, sub="4 bytes", subsize=13),
                     box("next", 2.8, 0.7, YELLOW, size=18, sub="8 bytes: a pointer", subsize=13)).arrange(RIGHT, buff=0)
        sz = T("size_of::<Node>() = 16 bytes", 20, FG, mono=True)
        right = VGroup(niche, sz, lay).arrange(DOWN, buff=0.35).move_to([3.4, 0.3, 0])
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[2:6]), BLUE)))
        self.L(2, swap(b, hl(c.lines[0], YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[7:12]), PURPLE)))
        self.L(4, FadeOut(b), FadeIn(niche, shift=UP * 0.2))
        self.L(5, FadeIn(sz), LaggedStart(*[FadeIn(x) for x in lay], lag_ratio=0.3, run_time=1.2))


# ---------------------------------------------------------------- code: push / pop
PUSH = ["pub fn push_front(&mut self, val: u32) {",
        "    let node = Box::new(Node { val, next: self.head.take() });",
        "    self.head = Some(node);",
        "    self.len += 1;",
        "}",
        " ",
        "pub fn pop_front(&mut self) -> Option<u32> {",
        "    self.head.take().map(|node| {",
        "        self.head = node.next;",
        "        self.len -= 1;",
        "        node.val",
        "    })",
        "}"]


class CodePush(Sec):
    SID = "code_push"

    def body(self):
        t = title("push_front and pop_front")
        c = fit(rs(PUSH, 21, head="demo/list.rs (excerpt, trace calls omitted)"))
        tk = chip("Option::take(): move the value out, leave None behind", YELLOW, 20)
        tk.next_to(c, DOWN, buff=0.3)
        if tk.get_bottom()[1] < BOT:
            tk.shift(UP * (BOT - tk.get_bottom()[1]))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[0:5]), BLUE)))
        self.L(1, swap(b, hl(c.lines[1], PURPLE)))
        self.L(2, FadeIn(tk, shift=UP * 0.2))
        self.L(3, Indicate(tk, color=YELLOW))
        self.L(4, swap(b, hl(VGroup(*c.lines[2:4]), GREEN)))
        self.L(5, FadeOut(tk), swap(b, hl(VGroup(*c.lines[6:13]), RED)))


# ---------------------------------------------------------------- replay: push
class ReplayPush(Sec):
    SID = "replay_push"

    def body(self):
        t = title("Replay: push_front 42, 17, 8, 5", "from demo/out/trace.txt")
        v = view(0)
        legend = VGroup(chip("purple = new node", PURPLE, 20), chip("yellow = pointer read/written", YELLOW, 20),
                        chip("red = free", RED, 20)).arrange(RIGHT, buff=0.3).move_to([0, 2.1, 0])
        ops = SEGS[0][1]                     # 4 pushes x (new, link, ptr)
        res = outline(LIST_LINES[0])
        cap = caption(SEGS[0][0]).move_to([0, -1.95, 0])
        self.add(t, v)
        self.L(0, FadeIn(cap))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in legend], lag_ratio=0.3, run_time=1.4))
        self.L(2, v.replay(ops[0:3], dur(self, 2) - 0.3))
        self.L(3, v.replay(ops[3:6], dur(self, 3) - 0.3))
        self.L(4, v.replay(ops[6:12], dur(self, 4) - 0.3))
        self.L(5, FadeOut(cap), FadeIn(res, shift=UP * 0.2))


# ---------------------------------------------------------------- code: push_back
BACK = ["pub fn push_back(&mut self, val: u32) {",
        "    let mut cur = &mut self.head;",
        "    while let Some(node) = cur {",
        "        cur = &mut node.next;",
        "    }",
        "    *cur = Some(Box::new(Node { val, next: None }));",
        "    self.len += 1;",
        "}"]


class CodeBack(Sec):
    SID = "code_back"

    def body(self):
        t = title("push_back: walk with a cursor")
        c = fit(rs(BACK, 22, head="demo/list.rs (excerpt, trace calls omitted)"))
        note = chip("cur: &mut Link points at a link, not a node", YELLOW, 20).next_to(c, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(c.lines[1], YELLOW)))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:5]), BLUE)))
        self.L(3, swap(b, hl(c.lines[5], PURPLE)))
        self.L(4, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- replay: push_back + pop
class ReplayBack(Sec):
    SID = "replay_back"

    def body(self):
        t = title("Replay: push_back 99, then pop_front", "from demo/out/trace.txt")
        v = view(1)
        walk, pop = SEGS[1][1], SEGS[2][1]
        cap1 = caption(SEGS[1][0]).move_to([0, -1.95, 0])
        cap2 = caption(SEGS[2][0]).move_to([0, -1.95, 0])
        on = chip("O(n): one step per node", RED, 20).move_to([0, 2.0, 0])
        res = outline(LIST_LINES[2] + "    " + LIST_LINES[3])
        self.add(t, v)
        self.L(0, FadeIn(cap1))
        self.L(1, v.replay(walk[0:4], dur(self, 1) - 0.3))
        self.L(2, v.replay(walk[4:6], dur(self, 2) - 0.3))
        self.L(3, FadeIn(on, shift=DOWN * 0.2))
        self.L(4, [FadeOut(cap1), FadeOut(on), FadeIn(cap2)], v.replay(pop, dur(self, 4) - 1.3))
        self.L(5, FadeOut(cap2), FadeIn(res, shift=UP * 0.2))


# ---------------------------------------------------------------- code: reverse
REV = ["pub fn reverse(&mut self) {",
       "    let mut prev: Link = None;",
       "    let mut cur = self.head.take();",
       "    while let Some(mut node) = cur {",
       "        cur = node.next.take();",
       "        node.next = prev;",
       "        prev = Some(node);",
       "    }",
       "    self.head = prev;",
       "}"]


class CodeReverse(Sec):
    SID = "code_reverse"

    def body(self):
        t = title("reverse: turn every pointer around")
        c = rs(REV, 22, head="demo/list.rs (excerpt, trace calls omitted)")
        own = chip("every Box has exactly one owner at every moment", GREEN, 20).next_to(c, DOWN, buff=0.35)
        fit(VGroup(c, own))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[1:3]), YELLOW)))
        self.L(2, swap(b, hl(c.lines[4], BLUE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:7]), PURPLE)))
        self.L(4, swap(b, hl(c.lines[8], GREEN)))
        self.L(5, FadeOut(b), FadeIn(own, shift=UP * 0.2))


# ---------------------------------------------------------------- replay: reverse
class ReplayReverse(Sec):
    SID = "replay_reverse"

    def body(self):
        t = title("Replay: reverse", "from demo/out/trace.txt")
        v = view(3, y=0.35)
        ops = SEGS[3][1]                 # (cur, link, prev) x 4, then head
        res = outline(LIST_LINES[4], y=2.05)
        self.add(t, v)
        self.L(0, Indicate(VGroup(*[v.nodes[k] for k in (8, 17, 42, 99)]), color=BLUE, scale_factor=1.05))
        for k in range(4):
            self.L(k + 1, v.replay(ops[3 * k:3 * k + 3], dur(self, k + 1) - 0.3))
        self.L(5, v.replay(ops[12:], 1.0), FadeIn(res, shift=DOWN * 0.2))


# ---------------------------------------------------------------- remove
REMOVE = ["pub fn remove(&mut self, val: u32) -> bool {",
          "    let mut cur = &mut self.head;",
          "    while cur.as_ref().map_or(false, |n| n.val != val) {",
          "        cur = &mut cur.as_mut().unwrap().next;",
          "    }",
          "    match cur.take() {",
          "        None => false,",
          "        Some(node) => { *cur = node.next; self.len -= 1; true }",
          "    }",
          "}"]


class Remove(Sec):
    SID = "remove"

    def body(self):
        t = title("remove: unlink from the middle")
        c = fit(rs(REMOVE, 21, head="demo/list.rs (excerpt, simplified: trace calls omitted)"))
        v = view(4, y=0.2)
        ops = SEGS[4][1]                 # cmp 99, 42, 17, link 42->8, free 17
        cap = caption(SEGS[4][0]).move_to([0, 2.05, 0])
        o1 = chip("find: O(n)    unlink: O(1), one pointer written", GREEN, 20).move_to([0, -1.95, 0])
        res = outline(LIST_LINES[5] + "    " + LIST_LINES[6])
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[2:5]), YELLOW)), swap(b, hl(VGroup(*c.lines[5:9]), PURPLE)))
        for p in ("cur", "prev"):
            v.ptrs[p].set_opacity(0)
        self.L(2, [FadeOut(b), FadeOut(c), FadeIn(v), FadeIn(cap)], v.replay(ops[0:3], dur(self, 2) - 1.4))
        self.L(3, v.replay(ops[3:5], dur(self, 3) - 0.3))
        self.L(4, FadeIn(o1, shift=UP * 0.2))
        self.L(5, FadeOut(o1), FadeIn(res, shift=UP * 0.2))


# ---------------------------------------------------------------- iter
ITER = ["pub struct Iter<'a> {",
        "    next: Option<&'a Node>,",
        "}",
        "impl<'a> Iterator for Iter<'a> {",
        "    type Item = &'a u32;",
        "    fn next(&mut self) -> Option<Self::Item> {",
        "        self.next.map(|node| {",
        "            self.next = node.next.as_deref();",
        "            &node.val",
        "        })",
        "    }",
        "}"]


class Iter(Sec):
    SID = "iter"

    def body(self):
        t = title("Reading it: an iterator")
        c = fit(rs(ITER, 21, head="demo/list.rs (excerpt)"))
        ad = chip("&Option<Box<Node>>  ->  Option<&Node>", YELLOW, 20)
        use = chip("l.iter().sum(), collect(), for x in l.iter() ...", GREEN, 20)
        side = VGroup(ad, use).arrange(DOWN, buff=0.3).next_to(c, DOWN, buff=0.3)
        fit(VGroup(c, side))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(c.lines[1], BLUE)))
        self.L(2, swap(b, hl(VGroup(*c.lines[6:10]), PURPLE)))
        self.L(3, swap(b, hl(c.lines[7], YELLOW)), FadeIn(ad, shift=UP * 0.2))
        self.L(4, FadeOut(b), FadeIn(use, shift=UP * 0.2))


# ---------------------------------------------------------------- drop: the bug
NAIVE = out("naive_1000.txt")
NAIVE2 = out("naive_100000.txt")


class DropBug(Sec):
    SID = "drop_bug"

    def body(self):
        t = title("The generated drop recurses")
        frames = VGroup(*[box(f"drop(Box<Node {v}>)", 3.6, 0.5, RED if k > 2 else YELLOW, size=17)
                          for k, v in enumerate([5, 8, 17, 42, "..."])]).arrange(UP, buff=0.06)
        stk = T("the stack, one frame per node", 18, DIM).next_to(frames, UP, buff=0.12)
        left = VGroup(frames, stk).move_to([-4.0, 0.2, 0])
        lines = ["$ ./naive_drop 1000"] + NAIVE + ["$ ./naive_drop 100000"] + [l for l in NAIVE2 if l.strip()]
        tm = term(lines, 18, head=ENV)
        tm.move_to([2.6, 0.2, 0])
        g = VGroup(left, tm)
        fit(g)
        reveal(tm, 0)
        lim = chip("main thread: usually 8 MiB, the same crash for a longer list", DIM, 18)
        lim.next_to(g, DOWN, buff=0.2)
        if lim.get_bottom()[1] < BOT:
            lim.shift(UP * (BOT - lim.get_bottom()[1]))
        self.add(t)
        self.L(0, FadeIn(frames[0]))
        self.L(1, LaggedStart(*[FadeIn(f, shift=DOWN * 0.15) for f in frames[1:]], lag_ratio=0.3, run_time=2.0))
        self.L(2, FadeIn(stk), Indicate(frames, color=RED, scale_factor=1.03))
        self.L(3, FadeIn(tm), show(tm, 0, 1))
        self.L(4, show(tm, 1, 3))
        self.L(5, show(tm, 3, len(lines)), Create(b := hl(VGroup(*tm.lines[5:7]), RED)))
        self.L(6, FadeIn(lim, shift=UP * 0.2))


# ---------------------------------------------------------------- drop: the fix
DROP = ["impl Drop for List {",
        "    fn drop(&mut self) {",
        "        let mut cur = self.head.take();",
        "        while let Some(mut node) = cur {",
        "            cur = node.next.take();",
        "        }   // node dropped here, its next is None",
        "    }",
        "}"]
DEEP = out("deep.txt")


class DropFix(Sec):
    SID = "drop_fix"

    def body(self):
        t = title("The fix: drop in a loop")
        c = rs(DROP, 21, head="demo/list.rs (excerpt, comment added)")
        tm = term(["$ ./list deep 100000"] + DEEP, 19, head=ENV)
        std = chip("std LinkedList (1.75): while guard.0.pop_front_node().is_some() {}", BLUE, 18)
        fit(VGroup(c, tm, std).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[2:5]), YELLOW)))
        self.L(2, swap(b, hl(c.lines[5], GREEN)))
        self.L(3, FadeIn(tm), show(tm, 0, 3))
        self.L(4, FadeIn(std, shift=UP * 0.2))


# ---------------------------------------------------------------- why hard
DOUBLY = out("doubly.txt")


class WhyHard(Sec):
    SID = "why_hard"

    def body(self):
        t = title("Why Rust makes it hard: two owners")
        ns = VGroup(*[node_box(v) for v in ("a", "b", "c")]).arrange(RIGHT, buff=1.2).move_to([0, 1.6, 0])
        fw = VGroup(*[Line(ns[k][0][1].get_top() + UP * 0.05, ns[k + 1][0][0].get_top() + UP * 0.05, color=GREEN,
                           path_arc=-1.0, stroke_width=3).add_tip(tip_length=0.15) for k in range(2)])
        bw = VGroup(*[Line(ns[k + 1][0][0].get_bottom() + DOWN * 0.05, ns[k][0][1].get_bottom() + DOWN * 0.05, color=RED,
                           path_arc=-1.0, stroke_width=3).add_tip(tip_length=0.15) for k in range(2)])
        lab = VGroup(T("next", 16, GREEN).next_to(fw, UP, buff=0.02), T("prev", 16, RED).next_to(bw, DOWN, buff=0.02))
        err = [DOUBLY[0], DOUBLY[1], "   |", DOUBLY[5], DOUBLY[6], DOUBLY[7], DOUBLY[8], DOUBLY[9]]
        tm = term(["$ rustc --edition 2021 doubly.rs  # shortened"] + err, 16, head=ENV)
        fit(tm, top=0.2)
        alias = chip("many readers or one writer: a doubly linked list aliases by design", YELLOW, 18).move_to([0, 2.2, 0])
        tail = chip("same rule: no long-lived &mut tail next to the list", DIM, 18).move_to([0, 0.35, 0])
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(n) for n in ns], lag_ratio=0.2, run_time=1.0), [Create(fw), FadeIn(lab[0])])
        self.L(1, Create(bw), FadeIn(lab[1]), Indicate(ns[1], color=YELLOW))
        self.L(2, FadeIn(tm))
        self.L(3, Create(b := hl(tm.lines[1], RED)))
        self.L(4, FadeOut(b), FadeIn(tail, shift=UP * 0.2))
        self.L(5, FadeIn(alias, shift=DOWN * 0.2))


# ---------------------------------------------------------------- options
STD = ["pub struct LinkedList<T, A: Allocator = Global> {",
       "    head: Option<NonNull<Node<T>>>,",
       "    tail: Option<NonNull<Node<T>>>,",
       "    len: usize,",
       "    alloc: A,",
       "    marker: PhantomData<Box<Node<T>, A>>,",
       "}",
       "struct Node<T> {",
       "    next: Option<NonNull<Node<T>>>,",
       "    prev: Option<NonNull<Node<T>>>,",
       "    element: T,",
       "}"]


class Options(Sec):
    SID = "options"

    def body(self):
        t = title("Three ways out")
        o1 = box("1. shared ownership", 4.0, 1.1, BLUE, size=20, sub="Rc<RefCell<Node>> next, Weak prev", subsize=14)
        o2 = box("2. raw pointers + unsafe", 4.0, 1.1, PURPLE, size=20, sub="safe API on top: what std does", subsize=14)
        o3 = box("3. an arena", 4.0, 1.1, GREEN, size=20, sub="Vec<Node>, usize indices as links", subsize=14)
        row = VGroup(o1, o2, o3).arrange(RIGHT, buff=0.3)
        c = rs(STD, 17, head="library/alloc/src/collections/linked_list.rs, Rust 1.75.0 (excerpt, attributes omitted)")
        book = chip("tutorial: Learning Rust With Entirely Too Many Linked Lists", DIM, 18)
        fit(VGroup(row, c, book).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, [FadeIn(row[0][0]), FadeIn(row[1][0]), FadeIn(row[2][0])])
        self.L(1, FadeIn(o1[1]), Indicate(o1, color=BLUE, scale_factor=1.03))
        self.L(2, FadeIn(o2[1]), Indicate(o2, color=PURPLE, scale_factor=1.03))
        self.L(3, FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[1:3], *c.lines[8:10]), PURPLE)))
        self.L(4, FadeOut(b), FadeIn(o3[1]), Indicate(o3, color=GREEN, scale_factor=1.03))
        self.L(5, FadeIn(book, shift=UP * 0.2))


# ---------------------------------------------------------------- memory
MEM = out("mem.txt")


class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("Memory: 1 million u32 values")
        tm = term(["$ ./list mem"] + MEM, 19, head=ENV)
        reveal(tm, 0)
        scale = 0.28
        b1 = Rectangle(width=4 * scale, height=0.6).set_stroke(PURPLE, 2).set_fill(PURPLE, 0.6)
        b2 = Rectangle(width=32 * scale, height=0.6).set_stroke(BLUE, 2).set_fill(BLUE, 0.6)
        l1 = T("Vec<u32>: 4 bytes per element", 19, PURPLE)
        l2 = T("List: 32 bytes per element", 19, BLUE)
        r1 = VGroup(b1, l1).arrange(RIGHT, buff=0.25)
        r2 = VGroup(b2, l2).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        bars = VGroup(r1, r2).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        chunk = VGroup(box("header", 1.4, 0.6, DIM, size=16, sub="8 B", subsize=12),
                       box("Node", 2.8, 0.6, BLUE, size=16, sub="16 B", subsize=12),
                       box("rounding", 1.4, 0.6, DIM, size=16, sub="8 B", subsize=12)).arrange(RIGHT, buff=0)
        cl = T("one malloc chunk = 32 bytes (glibc minimum on 64-bit)", 18, DIM)
        ch = VGroup(chunk, cl).arrange(DOWN, buff=0.1)
        fit(VGroup(tm, bars, ch).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 2))
        self.L(2, Indicate(tm.lines[0], color=YELLOW))
        self.L(3, show(tm, 2, 3), GrowFromEdge(b1, LEFT), FadeIn(l1))
        self.L(4, show(tm, 3, 4), GrowFromEdge(b2, LEFT), FadeIn(l2))
        self.L(5, FadeIn(ch, shift=UP * 0.2))


# ---------------------------------------------------------------- timing
TIME = out("time.txt")


def num(line):
    """'sum   List, nodes in order   57.74   (sum ...)' -> 57.74"""
    return float(line.split("(")[0].split()[-1])


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Time: ns per element, best of 3", "measured on a small VPS")
        tm = term(["$ NO_TRACE=1 ./list time"] + TIME, 16, head=ENV)
        reveal(tm, 0)
        sums = [(l.split()[1:-3], num(l)) for l in TIME if l.startswith("sum")]
        bars = VGroup()
        unit = 5.6 / 170
        for name, v in sums:
            nm = " ".join(name)
            col = PURPLE if nm == "Vec" else (RED if "shuffled" in nm else BLUE)
            r = Rectangle(width=max(v * unit, 0.04), height=0.38).set_stroke(col, 2).set_fill(col, 0.6)
            row = VGroup(T(nm, 16, FG), r, T(f"{v:g}", 16, col, mono=True))
            row[0].move_to([0, 0, 0], aligned_edge=RIGHT)
            r.next_to(row[0], RIGHT, buff=0.2)
            row[2].next_to(r, RIGHT, buff=0.15)
            bars.add(row)
        bars.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        for row in bars:
            row[1].align_to(bars[0][1], LEFT)
            row[2].next_to(row[1], RIGHT, buff=0.15)
        btitle = T("sum of all elements, ns per element", 17, DIM).next_to(bars, UP, buff=0.12)
        chart = VGroup(btitle, bars)
        fit(VGroup(tm, chart).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, show(tm, 2, 3), show(tm, 4, 5), Create(b := VGroup(hl(tm.lines[2], PURPLE), hl(tm.lines[4], PURPLE))))
        self.L(2, show(tm, 3, 4), show(tm, 5, 6), swap(b, VGroup(hl(tm.lines[3], RED), hl(tm.lines[5], RED))))
        self.L(3, FadeOut(b), show(tm, 6, 7), FadeIn(btitle), GrowFromEdge(bars[0][1], LEFT), FadeIn(bars[0][0]), FadeIn(bars[0][2]))
        self.L(4, show(tm, 7, 9), [FadeIn(bars[k][j]) for k in (1, 2) for j in (0, 2)]
               + [GrowFromEdge(bars[k][1], LEFT) for k in (1, 2)])
        self.L(5, show(tm, 9, 10), [FadeIn(bars[3][0]), GrowFromEdge(bars[3][1], LEFT)], FadeIn(bars[3][2]))
        self.L(6, Indicate(bars[3], color=RED, scale_factor=1.03))


# ---------------------------------------------------------------- real systems
class Real(Sec):
    SID = "real"

    def body(self):
        t = title("Where linked lists are the right tool")
        items = [("nodes never move; you hold the node: unlink in O(1)", GREEN),
                 ("Linux kernel: struct list_head, intrusive, inside the object", BLUE),
                 ("malloc free lists: freed chunks linked through their own memory", PURPLE),
                 ("LRU cache: hash map + doubly linked list, move to front in O(1)", YELLOW),
                 ("std docs: 'almost always better to use Vec or VecDeque'", RED)]
        rows = VGroup(*[chip(s, c, 21) for s, c in items]).arrange(DOWN, buff=0.3)
        fit(rows)
        self.add(t)
        self.L(0, 0.5)
        for k, r in enumerate(rows):
            self.L(k + 1, FadeIn(r, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = ["1. a list for 'fast middle insert': finding the middle is O(n)",
                 "2. the generated drop on a long list: stack overflow",
                 "3. references between nodes: use take(), a cursor, or indices",
                 "4. ignoring memory: 32 bytes per u32 here, 8x a Vec",
                 "5. benchmarking a fresh list: real lists are scattered"]
        rows = VGroup(*[T(s, 24) for s in items]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        fit(rows)
        self.add(t)
        self.L(0, 0.5)
        for k, r in enumerate(rows):
            self.L(k + 1, FadeIn(r, shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("separate nodes: front O(1), walking O(n)", BLUE),
                 ("Option<Box<Node>>, and take() to move nodes", PURPLE),
                 ("replayed: push, push_back, pop, reverse, remove", YELLOW),
                 ("generated drop recurses; a loop in Drop fixes it", RED),
                 ("doubly linked: Rc + Weak, unsafe NonNull, or indices", PURPLE),
                 ("32 B per u32; 100x+ slower to walk when scattered", RED)]
        rows = VGroup(*[chip(s, c, 21) for s, c in items]).arrange(DOWN, buff=0.22)
        nxt = chip("next: dsa04, stacks, queues and ring buffers", GREEN, 22)
        fit(VGroup(rows, nxt).arrange(DOWN, buff=0.35))
        self.add(t)
        for k, r in enumerate(rows):
            self.L(k, FadeIn(r, shift=UP * 0.2))
        self.L(6, FadeIn(nxt, shift=UP * 0.2))
