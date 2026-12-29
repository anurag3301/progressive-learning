"""dsa04 scenes. The arrays replay demo/out/stack.txt, naive.txt and ring.txt (printed by
demo/ring.rs); terminal lines and timings come from demo/out/*.txt. Everything was run on a small
VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
import math
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, CurvedArrow, Dot, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, ManimColor, MoveAlongPath, Arc, Succession, VGroup, Write, interpolate_color,
)

from algo import Array, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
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


def out(name):
    return Path("demo/out", name).read_text(encoding="utf-8").splitlines()


def segments(ops):
    """Ops split at each note; the note itself is dropped, ops before the first note too."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append([])
        elif segs:
            segs[-1].append(o)
    return segs


def slots(n, width, values=None, dim=(), size=None):
    """An n-slot cells Array; values[k] None shows an empty slot (a dot)."""
    values = values or [None] * n
    a = Array([v if isinstance(v, int) else 0 for v in values], style="cells", width=width, size=size)
    for k, v in enumerate(values):
        it = a.items[k]
        it[1].become(T("·" if v is None else str(v), a.size, DIM if v is None else FG, mono=True).move_to(it[0]))
        if k in dim:
            it[0].set_stroke(DIM)
            it[0].set_fill(interpolate_color(ManimColor(PANEL), ManimColor(DIM), 0.35), 1)
    return a


STACK = segments(load_trace("demo/out/stack.txt"))     # one part per bracket, then the end
_naive = load_trace("demo/out/naive.txt")
NAIVE_PUSH, NAIVE = _naive[:6], segments(_naive)       # six pushes, then [pop 1, pop 2]
RING = segments(load_trace("demo/out/ring.txt"))
# RING: push 10..60 | pop 4 | push 70..110 | push 120 | grow (copies) | push 130


def people(n, color=BLUE):
    return VGroup(*[box(str(k + 1), 0.95, 0.95, color, size=26) for k in range(n)]).arrange(RIGHT, buff=0.12)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  04", 20, BLUE, weight="BOLD")
        big = T("Waiting in line, without moving", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        q = row(box("counter", 2.0, 0.95, YELLOW, 24), people(7), buff=0.5)
        two = row(chip("stack", GREEN, 26), chip("queue", PURPLE, 26), buff=0.6)
        fit(stack(kick, big, bar, q, two, buff=0.55), top=3.3)
        ps = q[1]
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(q[0], run_time=0.6), LaggedStart(*[FadeIn(p) for p in ps], lag_ratio=0.2, run_time=1.6))
        self.L(2, FadeOut(ps[0]), VGroup(*ps[1:]).animate.shift(LEFT * 1.07))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, GrowFromEdge(bar, LEFT))
        self.L(8, up(two))


class Plates(Sec):
    SID = "plates"

    def body(self):
        t = title("The stack: a pile of plates")
        pl = VGroup(*[box(f"plate {k}", 3.6, 0.6, BLUE, size=22) for k in (1, 2, 3, 4)]).arrange(UP, buff=0.08).move_to([-3, -0.6, 0])
        rule = chip("last in, first out", GREEN, 28).move_to([3.3, 0.9, 0])
        undo = chip("your undo button", YELLOW, 28).move_to([3.3, -0.6, 0])
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(p, shift=DOWN * 0.2) for p in pl[:3]], lag_ratio=0.3, run_time=1.4))
        self.L(2, FadeIn(pl[3], shift=DOWN * 0.5))
        self.L(3, 0.8, FadeOut(pl[3], shift=UP * 0.5))
        self.L(4)
        self.L(5, up(rule))
        self.L(6, Indicate(pl[0], color=RED))
        self.L(7, up(undo))
        self.L(8)
        self.L(9)


class StackVec(Sec):
    SID = "stack_vec"

    def body(self):
        t = title("A stack is the end of a Vec")
        arr = slots(6, 7.2, [10, 20, None, None, None, None]).move_to([0, 1.2, 0])
        arr.pointer("top", 2, GREEN)
        c = row(chip("push", PURPLE, 28), chip("pop", YELLOW, 28), buff=0.8).move_to([0, -1.0, 0])
        ok = chip("nothing else moves", GREEN, 26).move_to([0, -2.0, 0])
        note = T("a hand-made picture", 16, DIM).next_to(arr.items, UP, buff=0.15).align_to(arr.items, RIGHT)

        def put(i, v):
            return [{"op": "set", "i": i, "v": v}, {"op": "mark", "i": i, "tag": "base"}, {"op": "ptr", "name": "top", "i": i + 1}]

        def pop(i):
            return [{"op": "cmp", "i": i}, {"op": "mark", "i": i, "tag": "dim"}, {"op": "ptr", "name": "top", "i": i}]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(arr), FadeIn(note))
        self.L(2, FadeIn(c[0], run_time=0.5), arr.replay(put(2, 30), dur(self, 2) - 0.2))
        self.L(3, FadeIn(c[1], run_time=0.5), arr.replay(pop(2), dur(self, 3) - 0.2))
        self.L(4, arr.replay(put(2, 40) + put(3, 50) + put(4, 60) + pop(4), dur(self, 4) + 0.6))
        self.L(5, Indicate(arr.ptrs["top"], color=GREEN))
        self.L(6)
        self.L(7, up(ok))
        self.L(8)
        self.L(9)


class Brackets(Sec):
    SID = "brackets"

    def body(self):
        t = title("Is every bracket closed?")
        chars = VGroup(*[T(ch, 64, FG, mono=True) for ch in "{[()()]}"]).arrange(RIGHT, buff=0.35).move_to([0, 1.5, 0])
        pair = VGroup(hl(chars[1], YELLOW), hl(chars[6], YELLOW))
        r1 = chip("opening:  put it on the stack", PURPLE, 26)
        r2 = chip("closing:  take the top off, and compare", YELLOW, 26)
        r3 = chip("empty at the end:  all closed", GREEN, 26)
        stack(r1, r2, r3, buff=0.3).move_to([0, -1.2, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(chars))
        self.L(2, 0.8, Create(pair))
        self.L(3)
        self.L(4)
        self.L(5, FadeOut(pair, run_time=0.6), up(r1))
        self.L(6, up(r2))
        self.L(7)
        self.L(8, up(r3))


class BracketsRun(Sec):
    SID = "brackets_run"

    def body(self):
        t = title("Watching the pile", "replayed from demo/out/stack.txt")
        inp = VGroup(*[T(ch, 48, DIM, mono=True) for ch in "{[()()]}"]).arrange(RIGHT, buff=0.35).move_to([0, 1.75, 0])
        arr = slots(4, 5.6).move_to([0, -0.2, 0])
        arr.pointer("top", 0, GREEN)
        ok = chip("balanced: true", GREEN, 28).move_to([0, -2.1, 0])

        def part(k, a, b, extra=0.0):
            """Light up the characters a..b-1 one by one while their steps replay."""
            t_ = (dur(self, k) + extra) / (b - a)
            for i in range(a, b):
                yield [inp[i].animate(run_time=min(0.4, t_)).set_color(YELLOW), arr.replay(STACK[i], t_)]
        self.add(t)
        self.L(0, FadeIn(inp), FadeIn(arr))
        self.L(1, *part(1, 0, 3, 0.4))
        self.L(2, inp[3].animate.set_color(YELLOW), arr.replay(STACK[3][:1], 1.6))
        self.L(3, arr.replay(STACK[3][1:], dur(self, 3) + 0.3))
        self.L(4)
        self.L(5, *part(5, 4, 6, 0.3))
        self.L(6, *part(6, 6, 7))
        self.L(7, *part(7, 7, 8, 0.3))
        self.L(8, up(ok))
        self.L(9)


class LineScene(Sec):
    SID = "line"

    def body(self):
        t = title("The queue: a waiting line")
        ps = people(5).move_to([0, 1.0, 0])
        front = T("served here", 24, YELLOW).next_to(ps, LEFT, buff=0.4)
        back = T("join here", 24, PURPLE).next_to(ps, RIGHT, buff=0.4)
        rule = chip("first in, first out", GREEN, 28).move_to([0, -0.5, 0])
        keys = VGroup(*[box(c, 0.95, 0.95, YELLOW, size=28) for c in "hello"]).arrange(RIGHT, buff=0.12)
        kl = row(T("you type", 24, DIM), keys, T("busy program", 24, DIM), buff=0.4).move_to([0, -1.8, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ps))
        self.L(2, up(back), up(front))
        self.L(3)
        self.L(4, up(rule))
        self.L(5)
        self.L(6, FadeIn(kl[0], run_time=0.5), LaggedStart(*[FadeIn(k) for k in keys], lag_ratio=0.4, run_time=1.6), FadeIn(kl[2], run_time=0.5))
        self.L(7)
        self.L(8)


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("A queue on a plain Vec", "replayed from demo/out/naive.txt")
        arr = slots(6, 9.0).move_to([0, 0.9, 0])
        call = chip("take the first one:  v.remove(0)", YELLOW, 26).move_to([0, -0.9, 0])
        cnt = chip(out("naive.txt")[-1], RED, 28).move_to([0, -2.0, 0])
        a, b = NAIVE
        self.add(t)
        self.L(0, FadeIn(arr), arr.replay(NAIVE_PUSH[:2], dur(self, 0) - 0.8))
        self.L(1, arr.replay(NAIVE_PUSH[2:], dur(self, 1)))
        self.L(2, FadeIn(call, run_time=0.6), arr.replay(a[:1], dur(self, 2) - 0.4))
        self.L(3, arr.replay(a[1:3], dur(self, 3)))
        self.L(4, arr.replay(a[3:4], dur(self, 4) + 0.3))
        self.L(5, arr.replay(a[4:], dur(self, 5) + 0.6))
        self.L(6, arr.replay(b[:3], dur(self, 6)))
        self.L(7, arr.replay(b[3:], dur(self, 7) + 0.6))
        self.L(8, up(cnt))
        self.L(9)
        self.L(10)


class Idea(Sec):
    SID = "idea"

    def body(self):
        t = title("Move the marker, not the people")
        arr = slots(8, 10.4, [10, 20, 30, 40, 50, 60, None, None]).move_to([0, 0.8, 0])
        h, tl = arr.pointer("head", 0, BLUE), arr.pointer("tail", 6, PURPLE)
        h.set_opacity(0)
        tl.set_opacity(0)
        ex = T("a hand-made picture", 16, DIM).next_to(arr.items, UP, buff=0.15).align_to(arr.items, RIGHT)
        r = arr.items[7][0].get_right()
        wall = Line(r + UP * 0.9 + RIGHT * 0.15, r + DOWN * 0.9 + RIGHT * 0.15, color=RED, stroke_width=8)
        self.add(t)
        self.L(0, FadeIn(arr), FadeIn(ex))
        self.L(1)
        self.L(2)
        self.L(3, h.animate.set_opacity(1))
        self.L(4, arr.replay([{"op": "cmp", "i": 0}, {"op": "mark", "i": 0, "tag": "dim"}, {"op": "ptr", "name": "head", "i": 1}], dur(self, 4)))
        self.L(5)
        self.L(6, tl.animate.set_opacity(1))
        self.L(7)
        self.L(8, 0.8, arr.replay([{"op": "set", "i": 6, "v": 70}, {"op": "ptr", "name": "tail", "i": 7}, {"op": "set", "i": 7, "v": 80}], 2.2),
               Create(wall))
        self.L(9, Create(hl(arr.items[0], GREEN, buff=0.12)))


class CircleScene(Sec):
    SID = "circle"

    def body(self):
        t = title("Bend it into a circle")
        c, rad = [-3.6, -0.1, 0], 1.85

        def at(k, r=rad):
            a = math.pi / 2 - k * math.pi / 4
            return [c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0]
        ring = VGroup(*[box(str(k), 0.85, 0.75, BLUE, size=24).move_to(at(k)) for k in range(8)])
        dot = Dot(radius=0.14, color=YELLOW).move_to(at(6, 1.1))
        arr = slots(8, 6.4).move_to([3.1, -0.3, 0])
        wrap = CurvedArrow(arr.items[7].get_top() + UP * 0.1, arr.items[0].get_top() + UP * 0.1, angle=0.7, color=YELLOW)
        name = chip("ring buffer", GREEN, 28).move_to([3.1, 1.9, 0])

        def go(a, n, s):
            """The marker walks n places clockwise from place a."""
            return MoveAlongPath(dot, Arc(1.1, math.pi / 2 - a * math.pi / 4, -n * math.pi / 4, arc_center=c), run_time=s)
        self.add(t)
        self.L(0, FadeIn(ring))
        self.L(1, FadeIn(dot))
        self.L(2, go(6, 2, 2.4))
        self.L(3, go(0, 4, 1.9))
        self.L(4)
        self.L(5)
        self.L(6, up(name))
        self.L(7, FadeIn(arr))
        self.L(8)
        self.L(9, go(4, 4, 2.0), Create(wrap))
        self.L(10)


def ring_view(values=None, dim=(), head=0, tail=0, y=0.7):
    arr = slots(8, 10.4, values, dim).move_to([0, y, 0])
    arr.pointer("head", head, BLUE)
    arr.pointer("tail", tail, PURPLE)
    return arr


class Fill(Sec):
    SID = "fill"

    def body(self):
        t = title("A ring with eight places", "replayed from demo/out/ring.txt")
        arr = ring_view()
        leg = row(chip("purple = write", PURPLE, 22), chip("gray = free again", DIM, 22)).move_to([0, -2.0, 0])
        add, take = RING[0], RING[1]           # three ops per value
        self.add(t)
        self.L(0, FadeIn(arr))
        self.L(1, arr.replay(add[:9], dur(self, 1) + 0.4))
        self.L(2, arr.replay(add[9:15], dur(self, 2) + 0.4))
        self.L(3, [FadeIn(leg[0], run_time=0.6), arr.replay(add[15:], dur(self, 3) + 0.2)])
        self.L(4, arr.replay(take[:3], dur(self, 4) + 0.4))
        self.L(5, arr.replay(take[3:9], dur(self, 5) + 0.6))
        self.L(6, 0.6, arr.replay(take[9:], 1.8))
        self.L(7, FadeIn(leg[1]))
        self.L(8, Create(hl(VGroup(arr.items[4], arr.items[5]), GREEN, buff=0.1)))
        self.L(9)


class Wrap(Sec):
    SID = "wrap"

    def body(self):
        t = title("Around the corner", "replayed from demo/out/ring.txt")
        arr = ring_view([10, 20, 30, 40, 50, 60, None, None], dim=(0, 1, 2, 3), head=4, tail=6, y=0.4)
        ops = RING[2]                          # 70, 80, 90, 100, 110: (set, mark, ptr) each
        wrap = CurvedArrow(arr.items[7].get_top() + UP * 0.1, arr.items[0].get_top() + UP * 0.1, angle=0.4, color=YELLOW)
        order = chip("in order:  50  60  70  80  90  100  110", GREEN, 26).move_to([0, -2.05, 0])
        self.add(t, arr)
        self.L(0)
        self.L(1, arr.replay(ops[0:5], dur(self, 1) + 0.3))
        self.L(2)
        self.L(3, [Create(wrap), arr.replay(ops[5:6], 1.2)], arr.replay(ops[6:9], dur(self, 3) - 1.0))
        self.L(4)
        self.L(5, arr.replay(ops[9:12], dur(self, 5)))
        self.L(6, arr.replay(ops[12:15], dur(self, 6)))
        self.L(7)
        self.L(8, LaggedStart(*[Indicate(arr.items[k], color=GREEN) for k in (4, 5, 6, 7, 0, 1, 2)], lag_ratio=0.6, run_time=3.6))
        self.L(9, up(order))


class Full(Sec):
    SID = "full"

    def body(self):
        t = title("Empty, or full?")
        arr = ring_view([90, 100, 110, None, 50, 60, 70, 80], head=4, tail=3, y=1.6)
        e = slots(8, 5.6, size=20).move_to([-1.9, -0.8, 0])
        e.pointer("head", 4, BLUE)
        e.pointer("tail", 4, PURPLE)
        el = T("at the start", 22, DIM).next_to(e.items, LEFT, buff=0.3)
        cnt = VGroup(chip("0 in line: empty", GREEN, 22), chip("8 in line: full", RED, 22)).arrange(DOWN, buff=0.25).move_to([4.6, -1.1, 0])
        self.add(t, arr)
        self.L(0, arr.replay(RING[3], dur(self, 0)))
        self.L(1, 1.4, Indicate(arr.ptrs["tail"], color=YELLOW))
        self.L(2, Create(hl(VGroup(arr.ptrs["head"], arr.ptrs["tail"]), YELLOW)))
        self.L(3, FadeIn(e), FadeIn(el))
        self.L(4, Create(hl(VGroup(e.ptrs["head"], e.ptrs["tail"]), YELLOW)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10, up(cnt[0]), up(cnt[1]))


class Grow(Sec):
    SID = "grow"

    def body(self):
        t = title("A bigger ring", "replayed from demo/out/ring.txt")
        old = slots(8, 6.4, [90, 100, 110, 120, 50, 60, 70, 80], size=20).move_to([0, 1.5, 0])
        old.pointer("head", 4, BLUE)
        new = slots(16, 12.8, size=20).move_to([0, -0.6, 0])
        pairs, src = [], None
        for o in RING[4]:
            if o["op"] == "cmp":
                src = o["i"]
            else:
                pairs.append((src, o["i"], o["v"]))
        grp = VGroup(old, new)

        def copies(ps, secs):
            t_, an = secs / len(ps), []
            for f, i, v in ps:
                an += [old.cmp(f, t=t_ * 0.45), new.set(i, v, t=t_ * 0.55)]
            return Succession(*an, run_time=secs, group=grp)
        self.add(t, old)
        self.L(0)
        self.L(1)
        self.L(2, 0.8, FadeIn(new))
        self.L(3, copies(pairs[:3], dur(self, 3) + 0.4))
        self.L(4, copies(pairs[3:5], dur(self, 4) + 0.4))
        self.L(5, copies(pairs[5:], dur(self, 5) + 0.5))
        h, tl = new.pointer("head", 0, BLUE), new.pointer("tail", 8, PURPLE)
        h.set_opacity(0)
        tl.set_opacity(0)
        self.L(6, [h.animate.set_opacity(1), tl.animate.set_opacity(1)])
        self.L(7, old.animate.set_opacity(0.2))
        self.L(8, new.replay(RING[5], dur(self, 8) - 0.4))
        self.L(9)


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("Taking somebody out")
        c = rs(["fn pop_front(&mut self) -> Option<T> {",
                "    if self.len == 0 { return None; }",
                "    let h = self.head;",
                "    let v = self.buf[h].take();",
                "    self.head = (h + 1) % self.cap();",
                "    self.len -= 1;",
                "    v",
                "}"], 27, head="demo/ring.rs  (shortened: tracing left out)")
        p = chip("% = go around", YELLOW, 28)
        fit(stack(c, p, buff=0.4))
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(b := hl(L[2], BLUE)))
        self.L(3, FadeOut(b, run_time=0.6), Create(b := hl(L[3], PURPLE)))
        self.L(4, FadeOut(b, run_time=0.6), Create(b := hl(L[4], YELLOW)))
        self.L(5)
        self.L(6)
        self.L(7, up(p))
        self.L(8)
        self.L(9, FadeOut(b, run_time=0.6), Create(hl(L[5], GREEN)))


class VecDequeScene(Sec):
    SID = "vecdeque"

    def body(self):
        t = title("Rust already has one: VecDeque")
        ln = next(l for l in out("deque.txt") if l.startswith("[50"))
        cut = ln.index("as_slices")
        tm = term(["$ ./ring deque      # shortened", ln[:cut].rstrip(), ln[cut:]], 26, head=ENV + ", one line split in two")
        arr = slots(8, 8.4, [90, 100, 110, None, 50, 60, 70, 80])
        fit(stack(tm, arr, buff=0.7))
        tm.lines[1].set_opacity(0)
        tm.lines[2].set_opacity(0)
        p1 = hl(VGroup(*arr.items[4:8]), GREEN, buff=0.08)
        p2 = hl(VGroup(*arr.items[0:3]), YELLOW, buff=0.08)
        self.L(0, FadeIn(t))
        self.L(1)
        self.L(2, FadeIn(arr))
        self.L(3, FadeIn(tm), tm.lines[1].animate.set_opacity(1))
        self.L(4, tm.lines[2].animate.set_opacity(1))
        self.L(5)
        self.L(6)
        self.L(7, Create(p1), 0.5, Create(p2))
        self.L(8)
        self.L(9)


class Clock(Sec):
    SID = "clock"

    def body(self):
        t = title("One in, one out", "small VPS, rustc 1.75  ·  demo/out/time.txt")
        rows = {int(p[0]): p for p in (l.split() for l in out("time.txt")) if p and p[0].isdigit()}
        small, big = rows[16], rows[100000]
        xs, ys = (-4.5, 0.2, 4.4), (1.6, 0.5, -0.6)

        def put(s, i, j, c=FG, z=28):
            return T(s, z, c, mono=i > 0 and j > 0).move_to([xs[j], ys[i], 0])
        hd = VGroup(put("in line", 0, 0, DIM, 24), put("everybody moves", 0, 1, RED, 24), put("VecDeque", 0, 2, GREEN, 24))
        n = VGroup(put("16", 1, 0), put("100,000", 2, 0))
        v1 = put(f"{float(small[1]):.0f} ns", 1, 1, RED)
        v2 = put(f"{float(big[1]):,.0f} ns", 2, 1, RED)
        d1 = put(f"{float(small[3]):.0f} ns", 1, 2, GREEN)
        d2 = put(f"{float(big[3]):.0f} ns", 2, 2, GREEN)
        end = chip("nobody has to move", GREEN, 28).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(hd), FadeIn(n))
        self.L(2, 2.0, up(v1))
        self.L(3, 1.0, up(v2))
        self.L(4)
        self.L(5, up(d2))
        self.L(6)
        self.L(7, up(d1), Create(hl(VGroup(d1, d2), GREEN, buff=0.2)))
        self.L(8)
        self.L(9, up(end))
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = VGroup(chip("stack: last in, first out", BLUE, 26),
                       chip("the end of a Vec is a perfect stack", BLUE, 26),
                       chip("queue: first in, first out", PURPLE, 26),
                       chip("move the markers, not the people", YELLOW, 26),
                       chip("ring buffer = VecDeque", GREEN, 26)).arrange(DOWN, buff=0.28)
        nxt = T("Next: dsa05, hash tables", 24, DIM)
        fit(stack(items, nxt, buff=0.5))
        self.L(0, FadeIn(t))
        for k in range(5):
            self.L(k + 1, up(items[k]))
        self.L(6)
        self.L(7, FadeIn(nxt))
