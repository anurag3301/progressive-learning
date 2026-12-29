"""dsa02 scenes. The three buffers replay demo/out/trace.txt (printed by demo/myvec.rs); the cost
chart reads demo/out/cost.txt; other numbers come from demo/out/*.txt. Everything was run on a
small VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, CurvedArrow, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Succession, Transform, TransformFromCopy, VGroup, Write,
)

from algo import Array, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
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


# ------------------------------------------------ the trace, split at each grow
def segments(ops):
    """The ops of each grow: 0->4, 4->8, 8->16."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append([])
        else:
            segs[-1].append(o)
    return segs


SEGS = segments(load_trace("demo/out/trace.txt"))


def split(seg):
    """A grow segment -> (copy pairs [(i, v)], plain push ops [set ...])."""
    pairs, pushes, pend = [], [], None
    for o in seg:
        if o["op"] == "cmp":
            pend = o["i"]
        elif pend is not None:
            pairs.append((o["i"], o["v"]))
            pend = None
        else:
            pushes.append(o)
    return pairs, pushes


SLOT, X0, ROW_Y = 0.72, -5.0, [1.6, 0.1, -1.4]        # rows: capacity 4, 8, 16


def buffers(fill4=(), fill8=(), seen=(0,), freed=()):
    """The three buffers with some slots already written; only `seen` are visible."""
    arrs, labs = [], VGroup()
    for k, (cap, fill) in enumerate(((4, fill4), (8, fill8), (16, ()))):
        a = Array(list(fill) + [0] * (cap - len(fill)), style="cells", width=cap * SLOT, size=22)
        for it in a.items[len(fill):]:                # unused slots: a dot, not a 0
            it[1].become(T("·", 20, DIM, mono=True).move_to(it[0]))
        a.move_to([X0 + cap * SLOT / 2, ROW_Y[k], 0])
        labs.add(T(f"room {cap}", 20, DIM).move_to([X0 - 0.9, a.items.get_center()[1], 0]))
        arrs.append(a)
        if k not in seen:
            a.set_opacity(0)
            labs[k].set_opacity(0)
        if k in freed:
            a.set_opacity(0.2)
    return arrs, labs


def copies(old, new, pairs, secs, grp):
    """Replay copy pairs: read the old slot (yellow), write the new one (purple)."""
    t, anims = secs / len(pairs), []
    for i, v in pairs:
        anims += [old.cmp(i, t=t * 0.45), new.set(i, v, t=t * 0.55)]
    return Succession(*anims, run_time=secs, group=grp)


def given_back(arr):
    return T("given back", 20, RED).next_to(arr.items, RIGHT, buff=0.3)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("DATA STRUCTURES & ALGORITHMS  ·  02", 20, BLUE, weight="BOLD")
        big = T("The list that grows by itself", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = cells([31, 41, 59, 26, 53, 58, 97, 93], w=1.0, h=0.9, size=26)
        full = chip("full?", RED, 28)
        fit(stack(kick, big, bar, c, full, buff=0.55), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(c[0], run_time=0.5))
        self.L(1, LaggedStart(*[FadeIn(x) for x in c[1:]], lag_ratio=0.4, run_time=2.2))
        self.L(2)
        self.L(3)
        self.L(4, Create(hl(c, RED, buff=0.1)))
        self.L(5, up(full))
        self.L(6)
        self.L(7, GrowFromEdge(bar, LEFT))


def shelf(n, room, w=0.55, color=BLUE):
    """A shelf with n books and space for `room`."""
    board = Line([0, 0, 0], [room * w + 0.1, 0, 0], color=YELLOW, stroke_width=7)
    ends = VGroup(Line([0, 0, 0], [0, 1.2, 0], color=YELLOW, stroke_width=5),
                  Line([room * w + 0.1, 0, 0], [room * w + 0.1, 1.2, 0], color=YELLOW, stroke_width=5))
    books = VGroup(*[Rectangle(width=w - 0.1, height=1.0, color=color, stroke_width=3).set_fill(color, 0.35)
                     .move_to([0.05 + w * (k + 0.5), 0.55, 0]) for k in range(n)])
    return VGroup(VGroup(board, ends), books)


class Shelf(Sec):
    SID = "shelf"

    def body(self):
        t = title("A shelf with room for four")
        a = shelf(4, 4, 0.7).move_to([-3.6, 1.2, 0])
        wall = box("something else", 3.0, 1.2, DIM, size=22).next_to(a, RIGHT, buff=0.15)
        five = Rectangle(width=0.6, height=1.0, color=RED, stroke_width=3).set_fill(RED, 0.35).move_to([4.6, 1.2, 0])
        q = T("?", 40, RED, weight="BOLD").next_to(five, RIGHT, buff=0.2)
        b = shelf(5, 8, 0.7, GREEN).move_to([0, -1.5, 0])
        new = T("a bigger shelf, somewhere else", 22, DIM).next_to(b, DOWN, buff=0.2)
        self.add(t)
        self.L(0, FadeIn(a[0]))
        self.L(1, LaggedStart(*[FadeIn(x, shift=DOWN * 0.3) for x in a[1]], lag_ratio=0.8, run_time=2.4))
        self.L(2, FadeIn(five))
        self.L(3, FadeIn(q))
        self.L(4, FadeIn(wall))
        self.L(5)
        self.L(6, FadeIn(b[0]), FadeIn(new))
        self.L(7)
        self.L(8, LaggedStart(*[TransformFromCopy(x, y) for x, y in zip(a[1], b[1])], lag_ratio=0.3, run_time=1.6))
        self.L(9)


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("Room for exactly one more?")
        rows = VGroup(*[shelf(n, n, 0.5, RED if n > 5 else BLUE).scale(0.72) for n in (5, 6, 7)])
        rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([-3.4, 0.1, 0])
        big = shelf(5, 10, 0.5, GREEN).move_to([3.3, 0.5, 0])
        lab = chip("spare room", GREEN, 26).next_to(big, DOWN, buff=0.5)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(rows[0]))
        self.L(2)
        self.L(3, FadeIn(rows[1][0]))
        self.L(4, FadeIn(rows[1][1]))
        self.L(5, FadeIn(rows[2]))
        self.L(6)
        self.L(7)
        self.L(8, [rows.animate.set_opacity(0.25), FadeIn(big)])
        self.L(9)
        self.L(10, up(lab))


class Fields(Sec):
    SID = "fields"

    def body(self):
        t = title("Three things to remember")
        st = VGroup(box("where", 3.0, 0.9, BLUE, 26), box("length: 5", 3.0, 0.9, GREEN, 26),
                    box("capacity: 8", 3.0, 0.9, YELLOW, 26)).arrange(DOWN, buff=0.12)
        heap = cells([31, 41, 59, 26, 53, "·", "·", "·"], w=0.9, h=0.9, size=24)
        fit(row(st, heap, buff=1.5))
        heap.align_to(st, UP)
        a = arrow(st[0], heap[0], how="right", color=BLUE)
        ln = hl(VGroup(*heap[:5]), GREEN, buff=0.1)
        cp = hl(heap, YELLOW, buff=0.22)
        spare = T("spare room", 22, DIM).next_to(VGroup(*heap[5:]), DOWN, buff=0.35)
        v = T("58", 24, PURPLE, mono=True).move_to(heap[5])
        l6 = T("length: 6", 26, FG).move_to(st[1])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(st[0]), [FadeIn(heap), GrowArrow(a)])
        self.L(2, FadeIn(st[1]), Create(ln, run_time=0.7))
        self.L(3, FadeIn(st[2]), Create(cp, run_time=0.7))
        self.L(4, up(spare))
        self.L(5)
        self.L(6, FadeOut(ln, run_time=0.5), [FadeOut(heap[5][1]), FadeIn(v, shift=DOWN * 0.4)], Transform(st[1][1], l6))
        self.L(7)


class Push(Sec):
    SID = "push"

    def body(self):
        t = title("Adding one item")
        c = rs(["fn push(&mut self, v: T) {",
                "    if self.len == self.cap {",
                "        self.grow();",
                "    }",
                "    unsafe { ptr::write(self.ptr.add(self.len), v) };",
                "    self.len += 1;",
                "}"], 26, head="demo/myvec.rs  (shortened: tracing left out)")
        easy = chip("usually: one check, one write", GREEN, 26)
        fit(stack(c, easy, buff=0.45))
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[1])))
        self.L(2, FadeOut(b), Create(b := hl(L[2], RED)))
        self.L(3, FadeOut(b), Create(b := hl(L[4], PURPLE)))
        self.L(4, FadeOut(b), Create(b := hl(L[5], GREEN), run_time=0.6))
        self.L(5)
        self.L(6, FadeOut(b))
        self.L(7, up(easy))


class Fill(Sec):
    SID = "fill"

    def body(self):
        t = title("Watching it run", "replayed from demo/out/trace.txt")
        arrs, labs = buffers(seen=())
        ops = SEGS[0]
        purple = chip("purple = write", PURPLE, 22).move_to([3.5, 1.6, 0])
        self.add(t, *arrs, labs)
        self.L(0)
        self.L(1)
        self.L(2, 1.0, [arrs[0].animate.set_opacity(1), labs[0].animate.set_opacity(1)])
        self.L(3, arrs[0].replay(ops[:1], dur(self, 3)))
        self.L(4, arrs[0].replay(ops[1:2], dur(self, 4)))
        self.L(5, up(purple))
        self.L(6, 0.6, arrs[0].replay(ops[2:], dur(self, 6) - 0.4))
        self.L(7)
        self.L(8, Create(hl(arrs[0].items, RED, buff=0.1)))


class Grow8(Sec):
    SID = "grow8"

    def body(self):
        t = title("No room for number five", "replayed from demo/out/trace.txt")
        arrs, labs = buffers(fill4=[31, 41, 59, 26])
        pairs, pushes = split(SEGS[1])
        five = VGroup(T("next:", 22, DIM), T("53", 28, YELLOW, mono=True)).arrange(RIGHT, buff=0.2).move_to([3.6, 1.7, 0])
        leg = row(chip("yellow = read", YELLOW, 22), chip("purple = write", PURPLE, 22), buff=0.4).move_to([0, -2.0, 0])
        fr = given_back(arrs[0])
        grp = VGroup(arrs[0], arrs[1])
        self.add(t, *arrs, labs)
        self.L(0, FadeIn(five))
        self.L(1, 1.0, [arrs[1].animate.set_opacity(1), labs[1].animate.set_opacity(1)])
        self.L(2)
        self.L(3, copies(arrs[0], arrs[1], pairs[:1], dur(self, 3) + 0.2, grp))
        self.L(4, FadeIn(leg, run_time=0.6), copies(arrs[0], arrs[1], pairs[1:3], dur(self, 4) - 0.6, grp))
        self.L(5, copies(arrs[0], arrs[1], pairs[3:], 1.8, grp))
        self.L(6, [arrs[0].animate.set_opacity(0.2), FadeIn(fr)])
        self.L(7, FadeOut(five, run_time=0.5), arrs[1].replay(pushes[:1], dur(self, 7) - 0.3))
        self.L(8, 1.0, arrs[1].replay(pushes[1:], dur(self, 8) - 0.6))


class GrowCode(Sec):
    SID = "grow_code"

    def body(self):
        t = title("Moving house, in code")
        c = rs(["let new_ptr = unsafe { alloc(layout) } as *mut T;",
                "for i in 0..self.len {",
                "    unsafe { ptr::write(new_ptr.add(i),",
                "                        ptr::read(self.ptr.add(i))) };",
                "}",
                "unsafe { dealloc(self.ptr as *mut u8, ...) };",
                "self.ptr = new_ptr;",
                "self.cap = new_cap;"], 24, head="demo/myvec.rs, fn grow  (shortened)")
        q = chip("how big should the new one be?", YELLOW, 26)
        fit(stack(c, q, buff=0.4))
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[0], BLUE)))
        self.L(2, FadeOut(b), Create(b := hl(VGroup(*L[1:5]), YELLOW)))
        self.L(3, FadeOut(b, run_time=0.7), Create(b := hl(L[5], RED), run_time=0.8))
        self.L(4, FadeOut(b), Create(b := hl(VGroup(*L[6:8]), GREEN)))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(b), up(q))


class Grow16(Sec):
    SID = "grow16"

    def body(self):
        t = title("Full again", "replayed from demo/out/trace.txt")
        arrs, labs = buffers(fill4=[31, 41, 59, 26], fill8=[31, 41, 59, 26, 53, 58, 97, 93], seen=(0, 1), freed=(0,))
        pairs, pushes = split(SEGS[2])
        grp = VGroup(arrs[1], arrs[2])
        self.add(t, *arrs, labs, given_back(arrs[0]))
        self.L(0, Create(b := hl(arrs[1].items, RED, buff=0.1)))
        self.L(1)
        self.L(2, FadeOut(b, run_time=0.6), [arrs[2].animate.set_opacity(1), labs[2].animate.set_opacity(1)])
        self.L(3, copies(arrs[1], arrs[2], pairs[:2], dur(self, 3) + 0.4, grp))
        self.L(4, copies(arrs[1], arrs[2], pairs[2:5], dur(self, 4) + 0.4, grp))
        self.L(5, copies(arrs[1], arrs[2], pairs[5:], dur(self, 5) + 0.4, grp))
        self.L(6, [arrs[1].animate.set_opacity(0.2), FadeIn(given_back(arrs[1]))], 1.0, arrs[2].replay(pushes[:1], 1.4))
        self.L(7, 0.8, arrs[2].replay(pushes[1:], dur(self, 7) - 0.4))
        self.L(8, Create(hl(VGroup(*arrs[2].items[13:16]), GREEN)))
        self.L(9)


COSTS = [int(x) for l in out("cost.txt") if l.startswith("cost of push") for x in l.split(":")[1].split()]


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("The work of the first 40 pushes", "counted by the program: one write, plus the copies")
        w, y, sc = 0.29, -2.0, 3.7 / max(COSTS)
        x0 = -len(COSTS) * w / 2
        axis = Line([x0 - 0.2, y, 0], [-x0 + 0.2, y, 0], color=DIM, stroke_width=2)
        xl = T("push 1 to push 40", 18, DIM).next_to(axis, DOWN, buff=0.12)
        bars = VGroup(*[Rectangle(width=w * 0.75, height=c * sc, stroke_width=0).set_fill(RED if c > 1 else BLUE, 0.9)
                        .move_to([x0 + w * (k + 0.5), y, 0], aligned_edge=DOWN) for k, c in enumerate(COSTS)])
        sp = [k for k, c in enumerate(COSTS) if c > 1]
        small = VGroup(*[b for k, b in enumerate(bars) if k not in sp])
        big = VGroup(*[bars[k] for k in sp])
        labs = VGroup(*[T(f"{k + 1}", 22, RED).next_to(bars[k], UP, buff=0.08) for k in sp])
        gaps = VGroup(*[Line([bars[a].get_right()[0], -1.6, 0], [bars[b].get_left()[0], -1.6, 0], color=YELLOW, stroke_width=6)
                        for a, b in zip(sp, sp[1:])])
        avg = chip("on average: 2.5", GREEN, 28).move_to([-2.6, 1.2, 0])
        self.add(t)
        self.L(0, Create(axis))
        self.L(1, FadeIn(xl))
        self.L(2, LaggedStart(*[GrowFromEdge(b, DOWN) for b in small], lag_ratio=0.06, run_time=2.4))
        self.L(3, LaggedStart(*[GrowFromEdge(b, DOWN) for b in big], lag_ratio=0.3, run_time=1.8))
        self.L(4, LaggedStart(*[FadeIn(x) for x in labs], lag_ratio=0.8, run_time=3))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.8, run_time=2.4))
        self.L(9, up(avg))


def coin(c=YELLOW):
    return box("1", 0.55, 0.55, c, size=20)


class Savings(Sec):
    SID = "savings"

    def body(self):
        t = title("Three coins per push")
        rows = VGroup()
        for k, v in enumerate((53, 58, 97, 93)):
            r = VGroup(T(f"push {v}", 24, FG, mono=True), coin(PURPLE), coin(), coin()).arrange(RIGHT, buff=0.18)
            rows.add(r)
        rows.arrange(DOWN, buff=0.25).move_to([-3.9, 0.4, 0])
        w = T("write", 20, PURPLE).next_to(rows[0][1], UP, buff=0.15)
        bank = box("piggy bank", 5.0, 2.6, YELLOW, size=24).move_to([3.3, 0.6, 0])
        bank[1].move_to(bank[0].get_top() + DOWN * 0.4)
        saved = VGroup(*[coin() for _ in range(8)]).arrange_in_grid(2, 4, buff=0.15).move_to([3.3, 0.3, 0])
        need = chip("8 values to carry = 8 coins", GREEN, 24).move_to([3.3, -1.3, 0])
        name = chip("constant amortized cost:  O(1)", BLUE, 26).move_to([0, -2.1, 0])
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(rows))
        self.L(2, FadeIn(w), Indicate(VGroup(*[r[1] for r in rows]), color=PURPLE))
        src = [r[j] for r in rows for j in (2, 3)]
        self.L(3, FadeIn(bank, run_time=0.6), LaggedStart(*[TransformFromCopy(a, b) for a, b in zip(src, saved)], lag_ratio=0.1, run_time=1.6))
        self.L(4)
        self.L(5, up(need))
        self.L(6, Indicate(saved, color=GREEN, scale_factor=1.05))
        self.L(7)
        self.L(8)
        self.L(9, up(name))


class Step(Sec):
    SID = "step"

    def body(self):
        t = title("Double, or always 16 more?")
        a = VGroup(chip("double", GREEN, 28), T("1,048,576 copies", 30, GREEN, mono=True))
        b = VGroup(chip("16 more", RED, 28), T("31,249,500,000 copies", 30, RED, mono=True))
        n = T("one million pushes, counted by the program", 22, DIM).move_to([0, 1.9, 0])
        for k, r in enumerate((a, b)):
            r[0].move_to([-4.2, 0.9 - 1.2 * k, 0])
            r[1].move_to([1.9, 0.9 - 1.2 * k, 0])
        w, y = 0.05, -2.2
        ticks = VGroup(*[Rectangle(width=0.18, height=0.12 + 0.08 * k, stroke_width=0).set_fill(RED, 0.9)
                         .move_to([-4.6 + 0.8 * k, y, 0], aligned_edge=DOWN) for k in range(12)])
        self.add(t)
        self.L(0, FadeIn(a[0]))
        self.L(1, FadeIn(b[0]))
        self.L(2)
        self.L(3, FadeIn(n))
        self.L(4, up(a[1]))
        self.L(5)
        self.L(6, up(b[1]))
        self.L(7, LaggedStart(*[GrowFromEdge(x, DOWN) for x in ticks], lag_ratio=0.3, run_time=2.6))
        self.L(8)
        self.L(9)


class Clock(Sec):
    SID = "clock"

    def body(self):
        t = title("The same thing on the clock", "200,000 pushes, small VPS, rustc 1.75")
        x0 = -3.4
        rows = VGroup()
        for k, (n, v, s, c) in enumerate((("double", 5.6, "6 ns", GREEN), ("16 more", 6027.43, "6,000 ns", RED))):
            y = 1.0 - 1.4 * k
            r = Rectangle(width=max(0.03, 7.0 * v / 6027.43), height=0.8, stroke_width=0).set_fill(c, 0.9).move_to([x0, y, 0], aligned_edge=LEFT)
            rows.add(VGroup(T(n, 28, FG).next_to([x0, y, 0], LEFT, buff=0.3), r, T(s, 28, c).next_to(r, RIGHT, buff=0.3)))
        lab = T("time for one push, on average", 20, DIM).move_to([0, 1.9, 0])
        th = chip("a thousand times slower", RED, 28).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(lab), [FadeIn(r[0]) for r in rows])
        self.L(2, GrowFromEdge(rows[0][1], LEFT), FadeIn(rows[0][2]))
        self.L(3, GrowFromEdge(rows[1][1], LEFT, run_time=1.6), FadeIn(rows[1][2], run_time=0.6))
        self.L(4, up(th))
        self.L(5)
        self.L(6)
        self.L(7)


class VecScene(Sec):
    SID = "vec"

    def body(self):
        t = title("The real thing: Vec")
        s = out("stdvec.txt")
        cap = next(l for l in s if l.startswith("Vec<u32>"))
        w = next(l for l in s if l.startswith("with_capacity"))
        a = term(["$ ./stdvec      # shortened", cap], 24, head=ENV)
        c = rs(["let mut c: Vec<u32> = Vec::with_capacity(1000);"], 24, head="demo/stdvec.rs  (one line)")
        b = term([w], 24, head="the same run")
        fit(stack(a, c, b, buff=0.5))
        a.lines[1].set_opacity(0)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(a))
        self.L(2, a.lines[1].animate.set_opacity(1))
        self.L(3)
        self.L(4, Create(hl(a.lines[1], GREEN)))
        self.L(5, up(c))
        self.L(6)
        self.L(7)
        self.L(8, up(b))


class Moved(Sec):
    SID = "moved"

    def body(self):
        t = title("An arrow to the old place")
        old = cells([31, 41, 59, 26], w=1.0, h=0.9, size=26).move_to([-3.4, 0.6, 0])
        new = cells([31, 41, 59, 26, "·", "·", "·", "·"], w=1.0, h=0.9, size=26, color=GREEN).move_to([1.6, -1.6, 0])
        me = box("first", 1.6, 0.8, YELLOW, size=26).move_to([-3.9, 2.1, 0])
        a = arrow(me, old[0], how="down", color=YELLOW)
        gone = T("not yours any more", 24, RED).next_to(old, RIGHT, buff=0.4)
        self.L(0, FadeIn(t))
        self.L(1, FadeIn(old))
        self.L(2, FadeIn(me), GrowArrow(a))
        self.L(3, 0.4, LaggedStart(*[TransformFromCopy(old[k], new[k]) for k in range(4)], lag_ratio=0.2, run_time=1.4),
               FadeIn(VGroup(*new[4:]), run_time=0.4))
        self.L(4, old.animate.set_opacity(0.25), a.animate.set_color(RED))
        self.L(5, FadeIn(gone))
        self.L(6)
        self.L(7)
        self.L(8)


class Borrow(Sec):
    SID = "borrow"

    def body(self):
        t = title("Rust says no")
        c = rs(["let mut v = vec![1, 2, 3, 4];",
                "let first = &v[0];",
                "v.push(5);",
                "println!(\"{}\", first);"], 27, head="demo/badref.rs  (shortened)")
        e = term(["error[E0502]: cannot borrow `v` as mutable because",
                  "it is also borrowed as immutable"], 22, head="rustc  (first line of the error, wrapped)")
        fix = chip("remember the position, not the place", GREEN, 26)
        fit(stack(c, e, fix, buff=0.4))
        L = c.lines
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(L[1])))
        self.L(2, FadeOut(b, run_time=0.6), Create(b := hl(L[2], PURPLE)), 0.4, Create(d := hl(L[3], YELLOW), run_time=0.8))
        self.L(3, up(e))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, [FadeOut(b), FadeOut(d)], up(fix))
        self.L(9)
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = VGroup(chip("an array with spare room at the end", BLUE, 26),
                       chip("full: get a bigger place, move everything", PURPLE, 26),
                       chip("double it: moves are rare, pushes stay cheap", GREEN, 26),
                       chip("after a move, old references are worthless", RED, 26)).arrange(DOWN, buff=0.35)
        nxt = T("Next: dsa03, linked lists", 24, DIM)
        fit(stack(items, nxt, buff=0.55))
        self.L(0, FadeIn(t))
        for k in range(4):
            self.L(k + 1, up(items[k]))
        self.L(5)
        self.L(6, FadeIn(nxt))
        self.L(7)
