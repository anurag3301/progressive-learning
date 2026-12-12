"""dsa04 scenes. The arrays replay demo/out/stack.txt, naive.txt and ring.txt (printed by
demo/ring.rs); terminal panels and the timing table are copied from demo/out/*.txt.
Everything was run on a small VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, CurvedArrow, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Succession, Transform, VGroup, Write, interpolate_color, ManimColor,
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
    """[(note, ops)] split at each 'note' op (the note itself is dropped)."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append((o["text"], []))
        elif segs:
            segs[-1][1].append(o)
    return segs


def flat(segs):
    return [o for _, ops in segs for o in ops]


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


def at_bottom(g, top=-0.85, bottom=-2.45):
    """Scale g into the band between top and bottom, bottom-aligned, centred on x = 0."""
    s = min(1.0, (top - bottom) / g.height, 13.0 / g.width)
    if s < 1:
        g.scale(s)
    g.move_to([0, bottom + g.height / 2, 0])
    return g


def legend():
    return VGroup(chip("purple = write", PURPLE, 20), chip("yellow = read", YELLOW, 20),
                  chip("grey = no longer in use", DIM, 20)).arrange(RIGHT, buff=0.3)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


STACK = segments(load_trace("demo/out/stack.txt"))      # one segment per input char + end
NAIVE = segments(load_trace("demo/out/naive.txt"))      # [pop 1, pop 2]; pushes come first
NAIVE_PUSH = [o for o in load_trace("demo/out/naive.txt")[:6]]
RING = segments(load_trace("demo/out/ring.txt"))
# RING: push 10..60 | pop 4 | push 70..110 | push 120..130 (only 120) | full: grow | grown
RING_STATE = text_lines("ring.txt")


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES  ·  04", 20, BLUE, weight="BOLD")
        big = T("Stacks, queues and ring buffers", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("dsa03: linked lists, and why a Vec usually wins", DIM, 20).next_to(bar, DOWN, buff=0.4)
        two = VGroup(chip("stack: last in, first out", BLUE, 20), chip("queue: first in, first out", BLUE, 20)).arrange(RIGHT, buff=0.3)
        two.next_to(prev, DOWN, buff=0.3)
        t1 = chip("ring buffer: one array, two indices, a wrap-around", YELLOW, 20).next_to(two, DOWN, buff=0.25)
        t2 = VGroup(*[chip(s, PURPLE, 20) for s in ("traced in Rust", "VecDeque", "Linux kfifo")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  all output is real", 20, GREEN).next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, two, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in two], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(t1, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the two interfaces
def plate_stack():
    plates = VGroup(*[box(str(v), 1.8, 0.5, BLUE, size=20) for v in (4, 3, 2, 1)]).arrange(DOWN, buff=0.05)
    lab = T("stack (LIFO)", 24, weight="BOLD").next_to(plates, UP, buff=0.9)
    push = T("push", 20, PURPLE).next_to(plates, UP, buff=0.3).shift(LEFT * 0.55)
    pop = T("pop", 20, YELLOW).next_to(plates, UP, buff=0.3).shift(RIGHT * 0.55)
    top = T("top", 18, DIM).next_to(plates[0], RIGHT, buff=0.2)
    return VGroup(lab, push, pop, plates, top)


def line_queue():
    q = VGroup(*[box(str(v), 0.9, 0.7, BLUE, size=20) for v in (1, 2, 3, 4)]).arrange(RIGHT, buff=0.08)
    lab = T("queue (FIFO)", 24, weight="BOLD").next_to(q, UP, buff=0.6)
    pop = T("pop front", 20, YELLOW).next_to(q, LEFT, buff=0.3)
    push = T("push back", 20, PURPLE).next_to(q, RIGHT, buff=0.3)
    return VGroup(lab, pop, q, push)


class Adt(Sec):
    SID = "adt"

    def body(self):
        t = title("Defined by what they promise")
        s, q = plate_stack(), line_queue()
        row = VGroup(s, q).arrange(RIGHT, buff=1.2, aligned_edge=UP)
        ops = VGroup(*[chip(x, BLUE, 22) for x in ("push", "pop", "peek")]).arrange(RIGHT, buff=0.4)
        o1 = chip("all three in O(1)", GREEN, 22)
        fit(VGroup(row, ops, o1).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, 0.5)
        self.L(1, FadeIn(s, shift=UP * 0.2))
        self.L(2, FadeIn(q, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ops], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(o1, shift=UP * 0.2))


class Where(Sec):
    SID = "where"

    def body(self):
        t = title("Where they show up")
        hs = T("stacks", 26, BLUE, weight="BOLD")
        hq = T("queues", 26, BLUE, weight="BOLD")
        sc = VGroup(*[chip(x, BLUE, 20) for x in ("the call stack: one frame per call", "undo history", "bracket matching in parsers")]).arrange(DOWN, buff=0.15)
        qc = VGroup(*[chip(x, BLUE, 20) for x in ("keyboard buffer, pipe", "network card rings", "a thread pool's job list")]).arrange(DOWN, buff=0.15)
        ls = VGroup(hs, sc).arrange(DOWN, buff=0.25)
        lq = VGroup(hq, qc).arrange(DOWN, buff=0.25)
        cols = VGroup(ls, lq).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        search = VGroup(chip("depth-first search: a stack", PURPLE, 20), chip("breadth-first search: a queue", PURPLE, 20)).arrange(RIGHT, buff=0.4)
        p = box("producer", 2.2, 0.7, GREEN, size=20)
        qq = box("queue", 2.2, 0.7, YELLOW, size=20)
        c = box("consumer", 2.2, 0.7, GREEN, size=20)
        flow = VGroup(p, qq, c).arrange(RIGHT, buff=1.0)
        fit(VGroup(cols, search, flow).arrange(DOWN, buff=0.4))
        a1, a2 = arrow(p, qq), arrow(qq, c)
        self.add(t)
        self.L(0, FadeIn(hs), FadeIn(hq))
        self.L(1, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in sc], lag_ratio=0.3, run_time=1.4))
        self.L(2, FadeIn(search, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in qc], lag_ratio=0.3, run_time=1.4))
        self.L(4, FadeIn(flow), GrowArrow(a1), GrowArrow(a2))


# ---------------------------------------------------------------- a stack on a Vec
STACK_VEC = ["let mut st: Vec<char> = Vec::new();",
             "st.push('(');          // write at len, then len += 1",
             "let x = st.pop();      // Some('('), len -= 1",
             "let y = st.pop();      // None: empty, no crash",
             "st.push('[');",
             "let top = st.last();   // peek: Some(&'[')"]


class StackVec(Sec):
    SID = "stack_vec"

    def body(self):
        t = title("A stack is a Vec used from its end")
        c = rs(STACK_VEC, 22, head="example (hand-written)")
        arr = slots(4, 4.4, ["(", "[", "{", None])
        lab = T("len = 3", 20, GREEN, mono=True)
        g = VGroup(arr, lab).arrange(RIGHT, buff=0.5)
        nm = chip("top of the stack = the end of the Vec: nothing ever shifts", GREEN, 21)
        fit(VGroup(c, g, nm).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(g))
        self.L(1, Create(b := hl(c.lines[1], PURPLE)))
        self.L(2, Transform(b, hl(VGroup(*c.lines[2:4]), YELLOW)))
        self.L(3, Transform(b, hl(c.lines[5], YELLOW)))
        self.L(4, FadeOut(b), FadeIn(nm, shift=UP * 0.2), Indicate(arr.items[2], color=GREEN))


BRACKETS = ["fn check_brackets(s: &str) -> bool {",
            "    let mut stack: Vec<char> = Vec::new();",
            "    for c in s.chars() {",
            "        match c {",
            "            '(' | '[' | '{' => stack.push(c),",
            "            ')' | ']' | '}' => {",
            "                let want = match c { ')' => '(', ']' => '[', _ => '{' };",
            "                match stack.pop() {",
            "                    Some(open) if open == want => {}",
            "                    _ => return false,",
            "                }",
            "            }",
            "            _ => {}",
            "        }",
            "    }",
            "    stack.is_empty()",
            "}"]


class BracketsCode(Sec):
    SID = "brackets_code"

    def body(self):
        t = title("Balanced brackets with a stack")
        c = rs(BRACKETS, 19, head="demo/ring.rs (excerpt, simplified: tracer calls and peek omitted)")
        fit(c)
        tr = chip("traced: push = write, peek = read, pop = slot greyed", PURPLE, 20).move_to([3.2, -1.6, 0])
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(c.lines[4], PURPLE)))
        self.L(2, Transform(b, hl(VGroup(*c.lines[5:9]), YELLOW)))
        self.L(3, Transform(b, hl(c.lines[9], RED)))
        self.L(4, Transform(b, hl(c.lines[15], GREEN)))
        self.L(5, FadeOut(b), FadeIn(tr, shift=UP * 0.2))


class BracketsReplay(Sec):
    SID = "brackets_replay"

    def body(self):
        t = title("Replay: {[()()]}", "from demo/out/stack.txt")
        inp = VGroup(*[T(ch, 40, FG, mono=True) for ch in "{[()()]}"]).arrange(RIGHT, buff=0.25).move_to([0, 1.85, 0])
        arr = slots(4, 4.8)
        arr.move_to([0, 0.35, 0])
        arr.pointer("top", 0)
        lg = legend().move_to([0, -1.95, 0])
        res = term(["$ ./ring stack > out/stack.txt; grep -v TRACE out/stack.txt"] + text_lines("stack.txt"),
                   18, head=ENV)
        at_bottom(res)

        def part(a, b):  # input chars a..b-1, with their 'read X' captions
            ops = []
            for txt, seg in STACK[a:b]:
                ops.append({"op": "note", "text": txt})
                ops += seg
            return ops
        self.add(t)
        self.L(0, FadeIn(inp), FadeIn(arr))
        self.L(1, FadeIn(lg, shift=UP * 0.2))
        self.L(2, arr.replay(part(0, 3), dur(self, 2) - 0.3))
        self.L(3, arr.replay(part(3, 6), dur(self, 3) - 0.3))
        self.L(4, arr.replay(part(6, 8), dur(self, 4) - 0.3))
        self.L(5, arr.replay(part(8, 9), 0.8), [FadeOut(lg), FadeIn(res)])


# ---------------------------------------------------------------- the naive queue
class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("A queue on a Vec: remove(0)", "from demo/out/naive.txt")
        api = chip("push = Vec::push      pop front = Vec::remove(0)", BLUE, 22).move_to([0, 1.9, 0])
        arr = slots(6, 6.6)
        arr.move_to([0, 0.5, 0])
        res = term(["$ ./ring naive > out/naive.txt; grep -v TRACE out/naive.txt"] + text_lines("naive.txt"), 18, head=ENV)
        at_bottom(res)
        on = chip("pop front is O(n): every remaining element moves", RED, 22).move_to([0, -1.6, 0])
        pop1 = [{"op": "note", "text": NAIVE[0][0]}] + NAIVE[0][1]
        pop2 = [{"op": "note", "text": NAIVE[1][0]}] + NAIVE[1][1]
        self.add(t)
        self.L(0, FadeIn(api, shift=UP * 0.2), FadeIn(arr))
        self.L(1, arr.replay(NAIVE_PUSH, dur(self, 1) - 0.3))
        self.L(2, arr.replay(pop1, dur(self, 2) - 0.3))
        self.L(3, arr.replay(pop2, dur(self, 3) - 0.3))
        self.L(4, FadeIn(res))
        self.L(5, FadeOut(res), FadeIn(on, shift=UP * 0.2))


# ---------------------------------------------------------------- the ring idea
class RingIdea(Sec):
    SID = "ring_idea"

    def body(self):
        t = title("Move an index, not the elements")
        arr = slots(8, 7.2, [None, None, 30, 40, 50, None, None, None])
        arr.move_to([0, 0.4, 0])
        arr.pointer("head", 2, BLUE)
        arr.ptrs["head"].set_opacity(0)
        arr.pointer("tail", 5, PURPLE)
        arr.ptrs["tail"].set_opacity(0)
        f1 = chip("tail = (head + len) % capacity", PURPLE, 22).move_to([0, 2.1, 0])
        wrap = CurvedArrow(arr.items[7].get_top() + UP * 0.1, arr.items[0].get_top() + UP * 0.1, angle=0.55, color=YELLOW)
        wl = T("wraps around", 20, YELLOW).next_to(wrap, UP, buff=0.05)
        rb = chip("ring buffer: push O(1), pop O(1), nothing moves", GREEN, 22).move_to([0, -2.0, 0])
        gr = chip("full: grow and copy once, like a Vec", RED, 22).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, arr.ptrs["head"].animate.set_opacity(1),
               Succession(arr.cmp(2), arr.mark(2, "dim"), arr.ptr("head", 3), run_time=1.6))
        self.L(2, [arr.ptrs["tail"].animate.set_opacity(1), FadeIn(f1, shift=UP * 0.2)])
        self.L(3, [FadeOut(f1), Create(wrap), FadeIn(wl)],
               Succession(arr.set(5, 60), arr.ptr("tail", 6), arr.set(6, 70), arr.ptr("tail", 7),
                          arr.set(7, 80), arr.ptr("tail", 0), run_time=3.2))
        self.L(4, FadeIn(rb, shift=UP * 0.2))
        self.L(5, FadeOut(rb), FadeIn(gr, shift=UP * 0.2))


class FullEmpty(Sec):
    SID = "full_empty"

    def body(self):
        t = title("The trap: full and empty look the same")
        e = slots(8, 5.2)
        e.pointer("head", 0, BLUE)
        e.pointer("tail", 0, PURPLE)
        f = slots(8, 5.2, [90, 100, 110, 120, 50, 60, 70, 80])
        f.pointer("head", 4, BLUE)
        f.pointer("tail", 4, PURPLE)
        el = T("empty: head == tail", 22, FG).next_to(e, UP, buff=0.2)
        fl = T("full: head == tail", 22, FG).next_to(f, UP, buff=0.2)
        pair = VGroup(VGroup(el, e), VGroup(fl, f)).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        same = chip("same two numbers, two different states", RED, 22)
        fixes = VGroup(chip("1. keep len next to head (VecDeque, our ring)", GREEN, 21),
                       chip("2. waste one slot: full when tail + 1 == head (8 slots hold 7)", BLUE, 21),
                       chip("3. free-running counters, slot = counter & mask (kfifo)", PURPLE, 21)
                       ).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        fit(VGroup(pair, same, fixes).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(VGroup(el, e)))
        self.L(1, FadeIn(VGroup(fl, f)), Indicate(f.ptrs["tail"], color=YELLOW))
        self.L(2, FadeIn(same, shift=UP * 0.2))
        self.L(3, FadeIn(fixes[0], shift=UP * 0.2))
        self.L(4, FadeIn(fixes[1], shift=UP * 0.2))
        self.L(5, FadeIn(fixes[2], shift=UP * 0.2))


# ---------------------------------------------------------------- ring code
RING_A = ["struct Ring<T> {",
          "    buf: Vec<Option<T>>, // capacity slots; None = never written or popped",
          "    head: usize,         // slot of the first element",
          "    len: usize,          // number of elements",
          "    tr: Tracer,",
          "}",
          "fn tail(&self) -> usize {",
          "    (self.head + self.len) % self.cap() // the next free slot",
          "}",
          "fn push_back(&mut self, v: T) {",
          "    if self.len == self.cap() {",
          "        self.grow();",
          "    }",
          "    let t = self.tail();",
          "    self.buf[t] = Some(v);",
          "    self.len += 1;",
          "    if self.tr.on { /* set, mark, ptr */ }",
          "}"]
RING_B = ["fn pop_front(&mut self) -> Option<T> {",
          "    if self.len == 0 {",
          "        return None;",
          "    }",
          "    let h = self.head;",
          "    let v = self.buf[h].take();",
          "    self.head = (h + 1) % self.cap();",
          "    self.len -= 1;",
          "    if self.tr.on { /* look, mark, ptr */ }",
          "    v",
          "}"]


class RingCode(Sec):
    SID = "ring_code"

    def body(self):
        t = title("The ring in Rust")
        a = rs(RING_A, 17, head="demo/ring.rs (excerpt, impl block omitted, trace calls condensed)")
        b = rs(RING_B, 17, head="demo/ring.rs (excerpt)")
        g = VGroup(a, b).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2))
        self.L(1, Create(x := hl(VGroup(*a.lines[1:4]), BLUE)))
        self.L(2, Transform(x, hl(VGroup(*a.lines[6:9]), PURPLE)))
        self.L(3, Transform(x, hl(VGroup(*a.lines[9:16]), PURPLE)))
        self.L(4, Transform(x, hl(VGroup(*b.lines[4:8]), YELLOW)))
        y = hl(b.lines[8], GREEN)
        self.L(5, Transform(x, hl(a.lines[16], GREEN)), Create(y))


# ---------------------------------------------------------------- ring replay
def ring_view(values=None, dim=(), head=0, tail=0):
    arr = slots(8, 7.6, values, dim)
    arr.move_to([0, 0.5, 0])
    arr.pointer("head", head, BLUE)
    arr.pointer("tail", tail, PURPLE)
    return arr


def state(line):
    return T(line, 20, GREEN, mono=True).move_to([0, -1.95, 0])


class ReplayFill(Sec):
    SID = "replay_fill"

    def body(self):
        t = title("Replay: a ring of 8 slots", "from demo/out/ring.txt")
        arr = ring_view()
        n0 = chip(RING[0][0], YELLOW, 20).move_to([0, 1.85, 0])
        n1 = chip(RING[1][0], YELLOW, 20).move_to([0, 1.85, 0])
        s0, s1 = state(RING_STATE[0]), state(RING_STATE[1])
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, FadeIn(n0), arr.replay(RING[0][1], dur(self, 1) - 0.8))
        self.L(2, FadeIn(s0, shift=UP * 0.2))
        self.L(3, [FadeOut(n0), FadeIn(n1), FadeOut(s0)], arr.replay(RING[1][1], dur(self, 3) - 1.3))
        self.L(4, FadeIn(s1, shift=UP * 0.2))


class ReplayWrap(Sec):
    SID = "replay_wrap"

    def body(self):
        t = title("Replay: the tail wraps around", "from demo/out/ring.txt")
        arr = ring_view([10, 20, 30, 40, 50, 60, None, None], dim=(0, 1, 2, 3), head=4, tail=6)
        n2 = chip(RING[2][0], YELLOW, 20).move_to([0, 1.95, 0])
        ops = RING[2][1]                    # 5 pushes x (set, mark, ptr)
        p120 = RING[3][1]
        wrap = CurvedArrow(arr.items[7].get_top() + UP * 0.1, arr.items[0].get_top() + UP * 0.1, angle=0.45, color=YELLOW)
        s2 = state(RING_STATE[2])
        lg = chip("logical: 50 60 70 80 90 100 110", BLUE, 20).move_to([0, -1.35, 0])
        full = chip("len 8 == capacity 8: full", RED, 22).move_to([0, -1.95, 0])
        self.add(t, arr)
        self.L(0, FadeIn(n2), arr.replay(ops[0:6], dur(self, 0) - 0.8))
        self.L(1, [FadeOut(n2), Create(wrap)], arr.replay(ops[6:9], dur(self, 1) - 1.3))
        self.L(2, arr.replay(ops[9:15], dur(self, 2) - 0.3))
        self.L(3, FadeIn(s2, shift=UP * 0.2), FadeIn(lg, shift=UP * 0.2))
        self.L(4, [FadeOut(s2), FadeOut(lg)], arr.replay(p120, 1.5), FadeIn(full, shift=UP * 0.2))


class ReplayGrow(Sec):
    SID = "replay_grow"

    def body(self):
        t = title("Replay: full, so grow to 16", "from demo/out/ring.txt")
        old = slots(8, 6.0, [90, 100, 110, 120, 50, 60, 70, 80])
        old.move_to([0, 1.55, 0])
        oh = T("head", 18, BLUE, mono=True).next_to(old.items[4], UP, buff=0.12)
        new = slots(16, 12.8)
        new.move_to([0, -0.35, 0])
        grow, rest = RING[4][1], RING[5][1]            # copy pairs | push 130
        note = chip(RING[4][0], RED, 20).move_to([-4.6, 2.2, 0])
        fr = T("freed", 20, RED).next_to(old.items, RIGHT, buff=0.3)
        s3 = T(RING_STATE[3], 18, GREEN, mono=True).move_to([0, -2.2, 0])
        amort = chip("doubling: push stays O(1) amortized", GREEN, 20).move_to([4.3, 2.2, 0])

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
        self.add(t, old, oh)
        self.L(0, FadeIn(note), FadeIn(new))
        self.L(1, copies(dur(self, 1) - 0.3))
        new.pointer("head", 0, BLUE).set_opacity(0)
        new.pointer("tail", 8, PURPLE).set_opacity(0)
        self.L(2, [old.animate.set_opacity(0.25), FadeOut(oh), FadeIn(fr),
                   new.ptrs["head"].animate.set_opacity(1), new.ptrs["tail"].animate.set_opacity(1)])
        self.L(3, new.replay(rest, dur(self, 3) - 0.3))
        self.L(4, FadeIn(s3, shift=UP * 0.2), FadeIn(amort))


# ---------------------------------------------------------------- VecDeque
VD = ["pub struct VecDeque<T, A: Allocator = Global> {",
      "    // `self[0]`, if it exists, is `buf[head]`.",
      "    // `head < buf.capacity()`, unless `buf.capacity() == 0` when `head == 0`.",
      "    head: usize,",
      "    // the number of initialized elements, starting from the one at `head`",
      "    // and potentially wrapping around.",
      "    len: usize,",
      "    buf: RawVec<T, A>,",
      "}"]
GROW = ["fn grow(&mut self) {",
        "    debug_assert!(self.is_full());",
        "    let old_cap = self.capacity();",
        "    self.buf.reserve_for_push(old_cap);",
        "    unsafe {",
        "        self.handle_capacity_increase(old_cap);",
        "    }",
        "    debug_assert!(!self.is_full());",
        "}"]


class VecDequeScene(Sec):
    SID = "vecdeque"

    def body(self):
        t = title("std's VecDeque is the same ring")
        st = rs(VD, 18, head="library/alloc/src/collections/vec_deque/mod.rs @1.75.0 (excerpt, attributes and part of a comment omitted)")
        fit(st, top=2.4)
        dq = text_lines("deque.txt")
        tm = term(["$ ./ring deque"] + dq, 17, head=ENV)
        fit(tm, top=2.5)
        reveal(tm, 1)
        gr = rs(GROW, 17, head="vec_deque/mod.rs @1.75.0 (excerpt, comments omitted)")
        sh = chip("then it moves only the shorter part (cases A, B, C in the source)", YELLOW, 20)
        right = VGroup(gr, sh).arrange(DOWN, buff=0.25)
        fit(right, top=2.5)
        self.add(t)
        self.L(0, FadeIn(st, shift=UP * 0.2))
        sz = chip(dq[0], GREEN, 20).next_to(st, DOWN, buff=0.35)
        self.L(1, Create(b := hl(VGroup(*st.lines[3:8]), BLUE)), FadeIn(sz))
        self.L(2, [FadeOut(st), FadeOut(b), FadeOut(sz)], FadeIn(tm), show(tm, 1, 4))
        self.L(3, Create(b2 := hl(tm.lines[3], YELLOW)))
        self.L(4, show(tm, 4, 6), Transform(b2, hl(tm.lines[5], YELLOW)))
        self.L(5, [FadeOut(tm), FadeOut(b2)], FadeIn(right))
        self.L(6, [FadeOut(right), FadeIn(tm)], show(tm, 6, 8), Create(hl(tm.lines[7], GREEN)))


# ---------------------------------------------------------------- kfifo
KF = ["struct __kfifo {",
      "    unsigned int    in;",
      "    unsigned int    out;",
      "    unsigned int    mask;",
      "    unsigned int    esize;",
      "    void            *data;",
      "};"]
KA = ["/*",
      " * round up to the next power of 2, since our 'let the indices",
      " * wrap' technique works only in this case.",
      " */",
      "size = roundup_pow_of_two(size);",
      "...",
      "off &= fifo->mask;"]


class Counters(Sec):
    SID = "counters"

    def body(self):
        t = title("The kernel's kfifo: free-running counters")
        a = code(KF, 18, head="include/linux/kfifo.h @v6.8 (tabs as spaces)", language="c")
        b = code(KA, 18, head="lib/kfifo.c @v6.8 (excerpts of __kfifo_alloc and kfifo_copy_in)", language="c")
        top = VGroup(a, b).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(top)
        ln = chip("len = in - out        slot = counter & mask", PURPLE, 22).next_to(top, DOWN, buff=0.3)
        tm = term(["$ ./ring counters"] + text_lines("counters.txt"), 18, head=ENV)
        lock = chip("one reader + one writer: no lock, each side writes only its own counter", GREEN, 20)
        lower = VGroup(tm, lock).arrange(DOWN, buff=0.25)
        fit(lower, top=2.5)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2), Create(b0 := hl(VGroup(*a.lines[1:4]), BLUE)))
        self.L(1, FadeIn(b, shift=UP * 0.2), Transform(b0, hl(VGroup(b.lines[4], b.lines[6]), YELLOW)))
        self.L(2, FadeOut(b0), FadeIn(ln, shift=UP * 0.2))
        self.L(3, [FadeOut(top), FadeOut(ln)], FadeIn(tm), show(tm, 1, 4))
        self.L(4, show(tm, 4, 5), Create(hl(tm.lines[4], GREEN)))
        self.L(5, FadeIn(lock, shift=UP * 0.2))


# ---------------------------------------------------------------- timing
def time_table():
    lines = out("time.txt")
    rows = [l.split() for l in lines[2:5]]          # size, vec, ns, deque, ns, ring, ns
    hdr = ["size", "Vec remove(0)", "VecDeque", "our Ring"]
    cols = [RED, GREEN, BLUE]
    g = VGroup()
    cells_ = []
    widths = [1.8, 3.4, 2.4, 2.4]
    y = 0
    hrow = VGroup(*[T(h, 22, DIM, weight="BOLD") for h in hdr])
    for k, m in enumerate(hrow):
        m.move_to([sum(widths[:k]) + widths[k] / 2, y, 0])
    g.add(hrow)
    for r in rows:
        y -= 0.62
        vals = [r[0], r[1] + " ns", r[3] + " ns", r[5] + " ns"]
        row = VGroup()
        for k, v in enumerate(vals):
            m = T(v, 24, FG if k == 0 else cols[k - 1], mono=True)
            m.move_to([sum(widths[:k]) + widths[k] / 2, y, 0])
            row.add(m)
        g.add(row)
        cells_.append(row)
    return g, cells_, lines


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Cost per push + pop", "measured on a small VPS  ·  demo/out/time.txt")
        tab, rows, lines = time_table()
        tab.move_to([0, 1.0, 0])
        why = chip("our ring: Option per slot + % (a division)   std: compare and subtract", YELLOW, 20)
        stack = chip(lines[5], PURPLE, 20)
        low = VGroup(why, stack).arrange(DOWN, buff=0.25).move_to([0, -1.55, 0])
        self.add(t)
        self.L(0, FadeIn(tab[0]), LaggedStart(*[FadeIn(r[0]) for r in rows], lag_ratio=0.3, run_time=1.2))
        self.L(1, FadeIn(rows[0][1]), Create(b := hl(rows[0][1], RED)))
        self.L(2, LaggedStart(FadeIn(rows[1][1]), FadeIn(rows[2][1]), lag_ratio=0.6, run_time=1.5),
               Transform(b, hl(VGroup(rows[1][1], rows[2][1]), RED)))
        self.L(3, LaggedStart(*[FadeIn(VGroup(r[2], r[3])) for r in rows], lag_ratio=0.3, run_time=1.5),
               Transform(b, hl(VGroup(*[VGroup(r[2], r[3]) for r in rows]), GREEN)))
        self.L(4, FadeIn(why, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(stack, shift=UP * 0.2))


# ---------------------------------------------------------------- real systems
PIPE = [" *   @head: The point of buffer production",
        " *   @tail: The point of buffer consumption",
        "static inline bool pipe_empty(unsigned int head, unsigned int tail)",
        "{",
        "    return head == tail;",
        "}",
        "static inline unsigned int pipe_occupancy(unsigned int head, unsigned int tail)",
        "{",
        "    return head - tail;",
        "}"]


class Real(Sec):
    SID = "real"

    def body(self):
        t = title("Rings in real systems")
        pc = code(PIPE, 18, head="include/linux/pipe_fs_i.h @v6.8 (excerpt, tabs as spaces)", language="c")
        warn = chip("pipe: head = writer side   VecDeque: head = reader side", RED, 20)
        left = VGroup(pc, warn).arrange(DOWN, buff=0.25)
        app = box("your program", 2.6, 0.7, GREEN, size=20)
        sq = box("submission ring", 2.8, 0.7, YELLOW, size=20, sub="head, tail")
        cq = box("completion ring", 2.8, 0.7, YELLOW, size=20, sub="head, tail")
        kern = box("kernel", 2.6, 0.7, BLUE, size=20)
        rings = VGroup(sq, cq).arrange(DOWN, buff=0.3)
        ur = VGroup(app, rings, kern).arrange(RIGHT, buff=0.7)
        url = T("io_uring: two rings in shared memory", 20, FG).next_to(ur, UP, buff=0.2)
        uring = VGroup(url, ur)
        more = VGroup(chip("NIC descriptor rings, audio buffers", BLUE, 20),
                      chip("C++ std::deque: blocks, not one ring", DIM, 20)).arrange(RIGHT, buff=0.3)
        fit(VGroup(left, uring, more).arrange(DOWN, buff=0.35))
        a1 = arrow(app, sq, how="right")
        a2 = arrow(sq, kern, how="right")
        a3 = arrow(kern, cq, how="right")
        a4 = arrow(cq, app, how="right")
        self.add(t)
        self.L(0, 0.5)
        self.L(1, FadeIn(pc, shift=UP * 0.2), FadeIn(warn))
        self.L(2, FadeIn(uring), LaggedStart(GrowArrow(a1), GrowArrow(a2), GrowArrow(a3), GrowArrow(a4), lag_ratio=0.3, run_time=1.5))
        self.L(3, FadeIn(more[0], shift=UP * 0.2))
        self.L(4, FadeIn(more[1], shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes, recap
def bullet_list(items, color=BLUE, size=22):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=0.2, aligned_edge=LEFT)


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = bullet_list(["1. Vec::remove(0) as a queue: O(n) per pop",
                             "2. only head and tail: full looks like empty",
                             "3. indexing VecDeque's buffer as if it started at 0",
                             "4. & mask on a size that is not a power of two",
                             "5. a ring shared between threads without memory ordering"], RED)
        fit(items)
        self.add(t)
        self.L(0, 0.5)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = bullet_list(["stack = LIFO: a Vec used from its end",
                             "queue = FIFO: Vec::remove(0) shifts everything, O(n)",
                             "ring buffer: head + len, indices wrap, O(1), nothing moves",
                             "full vs empty: keep len, waste a slot, or counters + mask",
                             "VecDeque: a growable ring of 32 bytes, ~5 ns per op here"], BLUE)
        nxt = chip("next: dsa05, hash tables and linear probing", GREEN, 22)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
