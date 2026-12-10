"""dsa02 scenes. The three buffers replay demo/out/trace.txt (printed by demo/myvec.rs);
the cost chart reads demo/out/cost.txt; terminal panels are copied from demo/out/*.txt.
Everything was run on a small VPS (Ubuntu 24.04, rustc 1.75, Xeon E5-2680 v4)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Succession, Transform, VGroup, Write,
)

from algo import Array, load_trace
from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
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


def same_slot(ref, *alts):
    for a in alts:
        a.scale(ref[0].height / a[0].height)
        a.move_to(ref, aligned_edge=UP + LEFT)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def rs(lines, size=19, head=None):
    return code(lines, size, head=head, language="rust")


def dur(scene, k):
    return scene._sents[k]["dur"]


def out(name):
    return Path("demo/out", name).read_text(encoding="utf-8").splitlines()


# ------------------------------------------------ the trace, split at each grow
OPS = load_trace("demo/out/trace.txt")


def segments(ops):
    """[(note, ops)] split at each 'note' (one per grow)."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append((o["text"], []))
        else:
            segs[-1][1].append(o)
    return segs


SEGS = segments(OPS)                       # 3 grows: 0->4, 4->8, 8->16


def split(seg):
    """A grow segment -> (copy pairs [(i, v)], plain push ops [set ...])."""
    pairs, pushes, pend = [], [], None
    for o in seg:
        if o["op"] == "cmp":
            pend = o["i"]
        elif o["op"] == "set" and pend is not None:
            pairs.append((o["i"], o["v"]))
            pend = None
        else:
            pushes.append(o)
    return pairs, pushes


SLOT = 0.72
X0 = -5.0                                  # left edge of every buffer
ROW_Y = [1.2, -0.1, -1.4]                  # cap 4, cap 8, cap 16


def buffers(fill4=(), fill8=(), fill16=(), show8=False, show16=False, freed=()):
    """The three buffers (cap 4, 8, 16) with some slots already written."""
    arrs, labs = [], VGroup()
    for k, (cap, fill) in enumerate(((4, fill4), (8, fill8), (16, fill16))):
        vals = list(fill) + [0] * (cap - len(fill))
        a = Array(vals, style="cells", width=cap * SLOT, size=20)
        for j in range(len(fill), cap):            # unused slots: a dot, not a 0
            it = a.items[j]
            it[1].become(T("·", 20, DIM, mono=True).move_to(it[0]))
        a.move_to([X0 + cap * SLOT / 2, ROW_Y[k], 0])
        lab = T(f"cap {cap}", 20, DIM).move_to([X0 - 0.75, a.items.get_center()[1], 0])
        arrs.append(a)
        labs.add(lab)
    for k, vis in ((1, show8), (2, show16)):
        if not vis:
            arrs[k].set_opacity(0)
            labs[k].set_opacity(0)
    for k in freed:
        arrs[k].set_opacity(0.25)
    return arrs, labs


def copies(old, new, pairs, secs, grp):
    """Replay copy pairs: read the old slot (yellow), write the new one (purple)."""
    t = secs / len(pairs)
    anims = []
    for i, v in pairs:
        anims += [old.cmp(i, t=t * 0.45), new.set(i, v, t=t * 0.55)]
    return Succession(*anims, run_time=secs, group=grp)


def status(len_, cap, cop):
    return T(f"len {len_}   cap {cap}   copies {cop}", 22, FG, mono=True).move_to([3.6, 2.2, 0])


def freed_lab(arr):
    return T("freed", 20, RED).next_to(arr.items, RIGHT, buff=0.3)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  DATA STRUCTURES  ·  02", 20, BLUE, weight="BOLD")
        big = T("Dynamic arrays", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("dsa01: complexity and real cost", DIM, 20).next_to(bar, DOWN, buff=0.4)
        langs = VGroup(*[chip(s, BLUE, 20) for s in ("Rust: Vec<T>", "C++: std::vector", "Python: list")]).arrange(RIGHT, buff=0.3)
        langs.next_to(prev, DOWN, buff=0.3)
        t1 = chip("MyVec from scratch: every write and copy replayed", YELLOW, 20).next_to(langs, DOWN, buff=0.25)
        t2 = VGroup(*[chip(s, PURPLE, 20) for s in ("amortized O(1)", "growth policies", "the real Vec reallocating")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  all output is real", 20, GREEN).next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, langs, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in langs], lag_ratio=0.3, run_time=1.4))
        self.L(2, FadeIn(t1, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("The problem: arrays have a fixed size")
        fixed = VGroup(T("let a = [0u32; 4];", 22, FG, mono=True), cells([7, 3, 9, 4], size=20)).arrange(RIGHT, buff=0.5)
        want = chip("want: push(x) forever, elements still contiguous", BLUE, 22)
        rows = VGroup()
        for n in range(1, 5):
            rows.add(VGroup(T(f"push {n + 4}", 18, DIM), cells(list(range(1, n + 5)), w=0.5, h=0.45, color=RED, size=15)).arrange(RIGHT, buff=0.3))
        rows.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        naive = VGroup(T("naive: room for exactly one more, copy everything", 20, RED), rows).arrange(DOWN, buff=0.2)
        sq = chip("n pushes copy about n^2 / 2 elements: O(n^2)", RED, 22)
        fix = chip("fix: allocate more room than needed right now", GREEN, 22)
        fit(VGroup(fixed, want, naive, sq, fix).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(fixed))
        self.L(1, FadeIn(want, shift=UP * 0.2))
        self.L(2, FadeIn(naive[0]), LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.4, run_time=2))
        self.L(3, FadeIn(sq, shift=UP * 0.2))
        self.L(4, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- fields
class Fields(Sec):
    SID = "fields"

    def body(self):
        t = title("Three numbers: pointer, length, capacity")
        st = VGroup(box("ptr", 2.2, 0.7, BLUE, size=22), box("len = 5", 2.2, 0.7, GREEN, size=22),
                    box("cap = 8", 2.2, 0.7, YELLOW, size=22)).arrange(DOWN, buff=0)
        stl = T("on the stack", 18, DIM).next_to(st, UP, buff=0.15)
        heap = cells([31, 41, 59, 26, 53, "·", "·", "·"], w=0.8, h=0.7, size=20)
        for k in range(5, 8):
            heap[k][0].set_stroke(DIM)
        hl_ = T("heap buffer", 18, DIM).next_to(heap, UP, buff=0.15)
        g = VGroup(VGroup(stl, st), VGroup(hl_, heap)).arrange(RIGHT, buff=1.6)
        inv = chip("invariant: len <= cap, and slots 0 .. len-1 hold valid elements", PURPLE, 21)
        push = chip("push with room: write slot len, then len += 1", GREEN, 21)
        full = chip("len == cap: must grow, and how much decides everything", RED, 21)
        fit(VGroup(g, inv, push, full).arrange(DOWN, buff=0.4))
        a = arrow(st[0], heap[0])
        b1 = hl(VGroup(*heap[:5]), GREEN)
        b2 = hl(VGroup(*heap), YELLOW, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(st), FadeIn(stl), FadeIn(heap), FadeIn(hl_), GrowArrow(a))
        self.L(1, Create(b2), Create(b1))
        self.L(2, FadeIn(inv, shift=UP * 0.2))
        self.L(3, FadeIn(push, shift=UP * 0.2), Indicate(heap[5], color=PURPLE))
        self.L(4, FadeIn(full, shift=UP * 0.2))


# ---------------------------------------------------------------- code: struct
STRUCT = ["enum Policy {",
          "    Double,      // like std Vec: cap * 2 (minimum 4)",
          "    Half,        // cap * 1.5",
          "    Add(usize),  // cap + k: a constant step",
          "}",
          "fn next_cap(cap: usize, p: Policy) -> usize {",
          "    match p {",
          "        Policy::Double => (cap * 2).max(4),",
          "        Policy::Half => (cap + cap / 2).max(4),",
          "        Policy::Add(k) => cap + k,",
          "    }",
          "}",
          "struct MyVec<T> {",
          "    ptr: *mut T,",
          "    len: usize,",
          "    cap: usize,",
          "    policy: Policy,",
          "    copies: usize,   // elements moved to a new buffer",
          "    grows: usize,",
          "    tr: Tracer,",
          "}"]


class CodeStruct(Sec):
    SID = "code_struct"

    def body(self):
        t = title("MyVec: the struct")
        a = rs(STRUCT[:12], 19, head="demo/myvec.rs (excerpt, #[derive] omitted)")
        b = rs(STRUCT[12:], 19, head="demo/myvec.rs (excerpt)")
        g = VGroup(a, b).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2))
        self.L(1, Create(bx := hl(VGroup(*b.lines[1:7]), BLUE)))
        self.L(2, swap(bx, hl(VGroup(*a.lines[0:5]), YELLOW)))
        self.L(3, swap(bx, hl(a.lines[7], GREEN)))
        self.L(4, swap(bx, hl(b.lines[7], PURPLE)))


# ---------------------------------------------------------------- code: grow and push
GROW = ["fn grow(&mut self) {",
        "    let new_cap = next_cap(self.cap, self.policy);",
        "    let layout = Layout::array::<T>(new_cap).unwrap();",
        "    let new_ptr = unsafe { alloc(layout) } as *mut T;     // 1. a bigger buffer",
        "    ...",
        "    for i in 0..self.len {                                 // 2. copy every element",
        "        unsafe { ptr::write(new_ptr.add(i), ptr::read(self.ptr.add(i))) };",
        "        if self.tr.on { self.tr.look(i); self.tr.set(i, ...); }",
        "    }",
        "    self.copies += self.len;",
        "    if self.cap > 0 {                                      // 3. free the old one",
        "        unsafe { dealloc(self.ptr as *mut u8, Layout::array::<T>(self.cap).unwrap()) };",
        "    }",
        "    self.ptr = new_ptr;",
        "    self.cap = new_cap;",
        "}"]
PUSH = ["fn push(&mut self, v: T) {",
        "    if self.len == self.cap {",
        "        self.grow();",
        "    }",
        "    unsafe { ptr::write(self.ptr.add(self.len), v) };",
        "    if self.tr.on { self.tr.set(self.len, v); }",
        "    self.len += 1;",
        "}"]


class CodeGrow(Sec):
    SID = "code_grow"

    def body(self):
        t = title("grow and push")
        g = rs(GROW, 18, head="demo/myvec.rs (excerpt, simplified: null check and trace note omitted)")
        p = rs(PUSH, 20, head="demo/myvec.rs (excerpt, trace guard condensed)")
        fit(g)
        fit(p, top=1.8)
        cols = VGroup(chip("yellow = read", YELLOW, 22), chip("purple = write", PURPLE, 22)).arrange(RIGHT, buff=0.4)
        cols.move_to([0, 2.15, 0])
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*g.lines[1:4]), BLUE)))
        self.L(2, swap(b, hl(VGroup(*g.lines[5:9]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(*g.lines[10:15]), RED)))
        self.L(4, FadeOut(b), [FadeOut(g), FadeIn(p)])
        self.L(5, FadeIn(cols, shift=UP * 0.2))


# ---------------------------------------------------------------- replay: fill
class ReplayFill(Sec):
    SID = "replay_fill"

    def body(self):
        t = title("Replay: 13 pushes", "from demo/out/trace.txt")
        arrs, labs = buffers()
        grp = VGroup(*arrs)
        note0 = chip(SEGS[0][0], YELLOW, 20).move_to([-3.2, 2.2, 0])
        st = status(0, 0, 0)
        st1 = status(4, 4, 0)
        self.add(t)
        self.L(0, FadeIn(st))
        self.add(grp)
        arrs[0].set_opacity(0)
        labs[0].set_opacity(0)
        self.add(labs)
        self.L(1, [FadeIn(note0), arrs[0].animate.set_opacity(1), labs[0].animate.set_opacity(1),
                   Transform(st, status(0, 4, 0))])
        self.L(2, arrs[0].replay(SEGS[0][1], dur(self, 2) - 0.4))
        self.L(3, Transform(st, st1), Indicate(arrs[0].items, color=RED))


# ---------------------------------------------------------------- replay: grow to 8
class ReplayGrow8(Sec):
    SID = "replay_grow8"

    def body(self):
        t = title("Replay: the buffer is full", "from demo/out/trace.txt")
        arrs, labs = buffers(fill4=[31, 41, 59, 26])
        grp = VGroup(*arrs)
        pairs, pushes = split(SEGS[1][1])
        note = chip(SEGS[1][0], YELLOW, 20).move_to([-3.2, 2.2, 0])
        st = status(4, 4, 0)
        fr = freed_lab(arrs[0])
        self.add(t, grp, labs, st)
        self.L(0, Indicate(arrs[0].items, color=RED))
        self.L(1, [FadeIn(note), arrs[1].animate.set_opacity(1), labs[1].animate.set_opacity(1), Transform(st, status(4, 8, 0))])
        self.L(2, copies(arrs[0], arrs[1], pairs, dur(self, 2) - 0.4, grp))
        self.L(3, [arrs[0].animate.set_opacity(0.25), FadeIn(fr), Transform(st, status(4, 8, 4))])
        self.L(4, [arrs[1].replay(pushes[:1], 1.0), Transform(st, status(5, 8, 4))])
        self.L(5, arrs[1].replay(pushes[1:], dur(self, 5) - 1.4), Transform(st, status(8, 8, 4)))


# ---------------------------------------------------------------- replay: grow to 16
class ReplayGrow16(Sec):
    SID = "replay_grow16"

    def body(self):
        t = title("Replay: full again", "from demo/out/trace.txt")
        arrs, labs = buffers(fill4=[31, 41, 59, 26], fill8=[31, 41, 59, 26, 53, 58, 97, 93], show8=True, freed=(0,))
        grp = VGroup(*arrs)
        pairs, pushes = split(SEGS[2][1])
        note = chip(SEGS[2][0], YELLOW, 20).move_to([-3.2, 2.2, 0])
        st = status(8, 8, 4)
        fr0, fr1 = freed_lab(arrs[0]), freed_lab(arrs[1])
        summary = chip(out("trace.txt")[-1], GREEN, 18).move_to([0, 2.2, 0])
        self.add(t, grp, labs, st, fr0)
        self.L(0, Indicate(arrs[1].items, color=RED))
        self.L(1, [FadeIn(note), arrs[2].animate.set_opacity(1), labs[2].animate.set_opacity(1), Transform(st, status(8, 16, 4))],
               copies(arrs[1], arrs[2], pairs, dur(self, 1) - 1.4, grp))
        self.L(2, [arrs[1].animate.set_opacity(0.25), FadeIn(fr1), Transform(st, status(9, 16, 12))], arrs[2].replay(pushes[:1], 1.0))
        self.L(3, arrs[2].replay(pushes[1:], dur(self, 3) - 1.4), Transform(st, status(13, 16, 12)))
        self.L(4, [FadeOut(note), FadeOut(st), FadeIn(summary)], Create(hl(VGroup(*arrs[2].items[13:16]), GREEN)))
        self.L(5, Indicate(arrs[2].items, color=GREEN))


# ---------------------------------------------------------------- cost per push
COST_LINE = [l for l in out("cost.txt") if l.startswith("cost of push")][0]
COSTS = [int(x) for x in COST_LINE.split(":")[1].split()]
TOTAL_LINE = [l for l in out("cost.txt") if l.startswith("total")][0]


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("The cost of each push", "1 write + every copied element  ·  demo/out/cost.txt")
        base_y, w, scale = -2.0, 0.28, 3.6 / max(COSTS)
        x0 = -len(COSTS) * w / 2
        axis = Line([x0 - 0.2, base_y, 0], [-x0 + 0.2, base_y, 0], color=DIM, stroke_width=2)
        bars = VGroup()
        for k, c in enumerate(COSTS):
            r = Rectangle(width=w * 0.75, height=max(0.04, c * scale), stroke_width=0,
                          fill_color=RED if c > 1 else BLUE, fill_opacity=0.9)
            r.move_to([x0 + w * (k + 0.5), base_y, 0], aligned_edge=DOWN)
            bars.add(r)
        spikes = [k for k, c in enumerate(COSTS) if c > 1]
        slabs = VGroup(*[T(f"push {k + 1}: {COSTS[k]}", 16, RED).next_to(bars[k], UP, buff=0.08) for k in spikes])
        xl = T("push 1 .. 40", 18, DIM).next_to(axis, DOWN, buff=0.12)
        tot = chip(TOTAL_LINE, GREEN, 22).move_to([-3.0, 0.9, 0])
        ones = VGroup(*[bars[k] for k in range(len(COSTS)) if COSTS[k] == 1])
        self.add(t)
        self.L(0, Create(axis), FadeIn(xl))
        self.L(1, LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05, run_time=2.5))
        self.L(2, Indicate(ones, color=BLUE))
        self.L(3, LaggedStart(*[FadeIn(s, shift=UP * 0.1) for s in slabs], lag_ratio=0.4, run_time=2.2))
        gaps = VGroup(*[Line(bars[a].get_bottom() + DOWN * 0.05, bars[b].get_bottom() + DOWN * 0.05, color=YELLOW, stroke_width=5)
                        for a, b in zip(spikes, spikes[1:])])
        self.L(4, LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.4, run_time=1.6))
        self.L(5, FadeIn(tot, shift=UP * 0.2))


# ---------------------------------------------------------------- amortized
class Amortized(Sec):
    SID = "amortized"

    def body(self):
        t = title("Amortized O(1)")
        d = chip("amortized cost = total cost of a sequence / number of operations", BLUE, 21)
        s1 = T("copies(n) = 4 + 8 + 16 + ... + last cap  <  2n", 24, YELLOW, mono=True)
        s2 = T("total(n)  = n writes + copies(n)          <  3n", 24, GREEN, mono=True)
        one = chip("per push: O(1) amortized   ·   a single push: O(n) worst case", PURPLE, 21)
        coins = VGroup()
        for k in range(8):
            c = VGroup(Rectangle(width=0.55, height=0.55, color=BLUE, fill_color=BLUE, fill_opacity=0.25),
                       T("3", 18, FG, mono=True))
            coins.add(c)
        coins.arrange(RIGHT, buff=0.12)
        bank = VGroup(T("each push pays 3: 1 for its write, 2 saved", 20, FG), coins).arrange(DOWN, buff=0.15)
        save = chip("k pushes since the last grow saved 2k: enough to copy all 2k elements", GREEN, 20)
        ag = chip("a guarantee for every sequence, not an average over random inputs", YELLOW, 20)
        fit(VGroup(d, s1, s2, one, bank, save, ag).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(d, shift=UP * 0.2))
        self.L(1, FadeIn(s1, shift=UP * 0.2))
        self.L(2, FadeIn(s2, shift=UP * 0.2))
        self.L(3, FadeIn(one, shift=UP * 0.2))
        self.L(4, FadeIn(bank[0]), LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in coins], lag_ratio=0.2, run_time=1.6))
        self.L(5, FadeIn(save, shift=UP * 0.2))
        self.L(6, FadeIn(ag, shift=UP * 0.2))


# ---------------------------------------------------------------- policies
POL = out("cost.txt")[2:]


class Policies(Sec):
    SID = "policies"

    def body(self):
        t = title("Growth policies compared")
        tm = term(["$ ./myvec cost      # last five lines"] + POL, 19, head=ENV)
        notes = [chip("x2: about n copies", GREEN, 20), chip("x1.5: about 2n copies, less slack", GREEN, 20),
                 chip("+16: n^2 / 32 copies: O(n^2)", RED, 20)]
        nr = VGroup(*notes).arrange(RIGHT, buff=0.3)
        rule = chip("any constant factor > 1: amortized O(1)   ·   any constant step: O(n^2)", YELLOW, 20)
        libs = chip("Rust Vec, libstdc++ vector: x2   ·   Microsoft's C++ library: x1.5", BLUE, 20)
        fit(VGroup(tm, nr, rule, libs).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(tm))
        last = tm.lines[5]
        self.L(1, Create(b := hl(last, GREEN)), FadeIn(notes[0]))
        self.L(2, FadeIn(notes[1]))
        self.L(3, swap(b, hl(VGroup(*tm.lines[2:6]), RED)), FadeIn(notes[2]))
        self.L(4, FadeOut(b), FadeIn(rule, shift=UP * 0.2))
        self.L(5, FadeIn(libs, shift=UP * 0.2))


# ---------------------------------------------------------------- timing
TIME = out("time.txt")


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Time per push (measured on a small VPS)")
        tm = term(["$ NO_TRACE=1 ./myvec time"] + TIME, 20, head=ENV)
        dom = chip("growth is cheap: the pushes themselves dominate", GREEN, 21)
        fit(VGroup(tm, dom).arrange(DOWN, buff=0.35))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 5, 7), Create(b := hl(tm.lines[6], GREEN)))
        self.L(2, show(tm, 7, 8), swap(b, hl(tm.lines[7], RED)))
        self.L(3, show(tm, 1, 4), swap(b, hl(VGroup(*tm.lines[2:4]), BLUE)))
        self.L(4, FadeIn(dom, shift=UP * 0.2))
        self.L(5, show(tm, 4, 5), swap(b, hl(tm.lines[4], YELLOW)))


# ---------------------------------------------------------------- std Vec
RAW = ["// Tiny Vecs are dumb. Skip to:",
       "// - 8 if the element size is 1, because any heap allocators is likely",
       "//   to round up a request of less than 8 bytes to at least 8 bytes.",
       "// - 4 if elements are moderate-sized (<= 1 KiB).",
       "// - 1 otherwise, to avoid wasting too much space for very short Vecs.",
       "pub(crate) const MIN_NON_ZERO_CAP: usize = if mem::size_of::<T>() == 1 {",
       "    8 } else if mem::size_of::<T>() <= 1024 { 4 } else { 1 };",
       "...",
       "fn grow_amortized(&mut self, len: usize, additional: usize) -> Result<..> {",
       "    ...",
       "    let cap = cmp::max(self.cap * 2, required_cap);",
       "    let cap = cmp::max(Self::MIN_NON_ZERO_CAP, cap);",
       "    let new_layout = Layout::array::<T>(cap);",
       "    let ptr = finish_grow(new_layout, self.current_memory(), &mut self.alloc)?;"]
CAPS = ["$ ./stdvec      # first four lines"] + out("stdvec.txt")[0:4]


class StdVec(Sec):
    SID = "std_vec"

    def body(self):
        t = title("What std's Vec does", "library/alloc/src/raw_vec.rs, Rust 1.75.0")
        c = rs(RAW, 17, head="raw_vec.rs (excerpt; the if/else of MIN_NON_ZERO_CAP joined onto one line)")
        tm = term(CAPS, 18, head=ENV)
        fit(c, top=2.3)
        fit(tm, top=1.2)
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(b := hl(VGroup(*c.lines[10:12]), GREEN)))
        self.L(2, swap(b, hl(VGroup(*c.lines[0:7]), YELLOW)))
        self.L(3, FadeOut(b), [FadeOut(c), FadeIn(tm)], show(tm, 2, 4), Create(b := hl(VGroup(*tm.lines[2:4]), GREEN)))
        self.L(4, show(tm, 4, 5), swap(b, hl(tm.lines[4], GREEN)))
        self.L(5, FadeOut(b), [FadeOut(tm), FadeIn(c)], Create(hl(c.lines[13], BLUE)))


# ---------------------------------------------------------------- reserve
RES = ["$ ./stdvec      # lines 5 to 10"] + out("stdvec.txt")[4:10]


class Reserve(Sec):
    SID = "reserve"

    def body(self):
        t = title("Controlling capacity")
        c = rs(["let mut a: Vec<u32> = vec![1, 2, 3, 4];",
                "let mut b = a.clone();",
                "a.reserve(1);",
                "b.reserve_exact(1);",
                "let mut c: Vec<u32> = Vec::with_capacity(1000);",
                "d.shrink_to_fit();",
                "let e: Vec<u32> = (0..1000).collect();"], 19, head="demo/stdvec.rs (excerpt)")
        tm = term(RES, 19, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(tm), show(tm, 1, 2))
        self.L(1, show(tm, 2, 3), Create(b := VGroup(hl(c.lines[2], GREEN), hl(tm.lines[2], GREEN))))
        self.L(2, swap(b, VGroup(hl(c.lines[3], YELLOW), hl(tm.lines[2], YELLOW))))
        self.L(3, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[4], GREEN), hl(tm.lines[3], GREEN))))
        self.L(4, show(tm, 4, 6), swap(b, VGroup(hl(c.lines[5], PURPLE), hl(VGroup(*tm.lines[4:6]), PURPLE))))
        self.L(5, show(tm, 6, 7), swap(b, VGroup(hl(c.lines[6], BLUE), hl(tm.lines[6], BLUE))))


# ---------------------------------------------------------------- realloc
ALLOC = ["unsafe fn realloc(&self, p: *mut u8, l: Layout, new: usize) -> *mut u8 {",
         "    let t = Instant::now();",
         "    let q = System.realloc(p, l, new);",
         "    let ns = t.elapsed().as_nanos();",
         "    ...    // record (old size, new size, q != p, ns)",
         "}"]
RL = ["$ ./stdvec      # the last eleven lines"] + out("stdvec.txt")[11:22]
ST = ["$ strace -e trace=mremap ./stdvec 2>&1 >/dev/null | tail -4"] + out("strace.txt")


class Realloc(Sec):
    SID = "realloc"

    def body(self):
        t = title("Catching Vec in the act")
        c = rs(ALLOC, 18, head="demo/stdvec.rs (excerpt: a counting #[global_allocator])")
        tm = term(RL, 17, head=ENV)
        sx = term(ST, 17, head=ENV)
        fit(c, top=1.6)
        fit(tm)
        fit(sx, top=1.8)
        mine = chip("MyVec: fresh buffer + copy every element, every time", RED, 21)
        mine.next_to(sx, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(c), Create(b := hl(c.lines[2], BLUE)))
        self.L(1, FadeOut(b), [FadeOut(c), FadeIn(tm)], Create(b := hl(tm.lines[11], BLUE)))
        self.L(2, swap(b, hl(tm.lines[10], YELLOW)))
        self.L(3, Indicate(tm.lines[10], color=RED))
        self.L(4, FadeOut(b), [FadeOut(tm), FadeIn(sx)])
        self.L(5, FadeIn(mine, shift=UP * 0.2))
        self.L(6, [FadeOut(sx), FadeOut(mine), FadeIn(tm)], Create(hl(tm.lines[7], GREEN)))


# ---------------------------------------------------------------- invalidation
BAD = ["fn main() {",
       "    let mut v = vec![1, 2, 3, 4];",
       "    let first = &v[0];",
       "    v.push(5);                       // may move the buffer",
       "    println!(\"{}\", first);           // would read freed memory",
       "}"]
BADOUT = ["$ rustc --edition 2021 badref.rs -o badref 2>&1 | head -12"] + out("badref.txt")[:9]


class Invalidation(Sec):
    SID = "invalidation"

    def body(self):
        t = title("Growth moves the buffer")
        old = VGroup(T("old", 18, DIM), cells([1, 2, 3, 4], w=0.6, h=0.5, size=18)).arrange(RIGHT, buff=0.2)
        new = VGroup(T("new", 18, DIM), cells([1, 2, 3, 4, 5, "·", "·", "·"], w=0.6, h=0.5, size=18)).arrange(RIGHT, buff=0.2)
        pic = VGroup(old, new).arrange(RIGHT, buff=1.0)
        ref = T("first", 18, RED)
        cpp = chip("C++: std::vector iterators invalidated: undefined behaviour (cpp15)", YELLOW, 20)
        c = rs(BAD, 19, head="demo/badref.rs (comment lines omitted)")
        tm = term(BADOUT, 17, head=ENV)
        pic.move_to([0, 1.2, 0])
        ref.next_to(old[1][0], UP, buff=0.12)
        cpp.move_to([0, -0.4, 0])
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25))
        fix = chip("fix: keep an index, or copy the value out before the push", GREEN, 21)
        fix.move_to(tm)
        self.add(t)
        self.L(0, FadeIn(pic), FadeIn(ref), old.animate.set_opacity(0.3))
        self.L(1, FadeIn(cpp, shift=UP * 0.2))
        self.L(2, [FadeOut(cpp), FadeOut(pic), FadeOut(ref), FadeIn(c)], Create(b := hl(VGroup(*c.lines[2:5]), YELLOW)))
        self.L(3, FadeIn(tm), swap(b, hl(tm.lines[1], RED)))
        self.L(4, swap(b, hl(VGroup(*tm.lines[3:9]), RED)))
        self.L(5, FadeOut(b), [FadeOut(tm), FadeIn(fix)])


# ---------------------------------------------------------------- real systems
class Real(Sec):
    SID = "real"

    def body(self):
        t = title("Where else it shows up")
        rows = VGroup(chip("Rust: String = Vec<u8>; VecDeque, HashMap, BinaryHeap grow their buffers too", BLUE, 20),
                      chip("C++: std::vector and std::string grow geometrically", BLUE, 20),
                      chip("CPython list: over-allocates by about 1/8 of its size, plus a little", PURPLE, 20),
                      chip("hash tables (dsa05): rare rebuilds paid for by many cheap inserts", GREEN, 20)).arrange(DOWN, buff=0.3)
        fit(rows)
        self.L(0, FadeIn(t))
        for k in range(4):
            self.L(k + 1, FadeIn(rows[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- mistakes
def rowlist(items, w=5.0):
    g = VGroup()
    for n, d, col in items:
        r = VGroup(box(n, w, 0.72, col, size=20), T(d, 20, FG))
        r[1].next_to(r[0], RIGHT, buff=0.3)
        g.add(r)
    return g.arrange(DOWN, buff=0.2, aligned_edge=LEFT)


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        g = rowlist([("1. constant growth step", "n pushes become O(n^2)", RED),
                     ("2. reference across a push", "C++: dangles  ·  Rust: E0502", RED),
                     ("3. reserve_exact in a loop", "loses the amortized guarantee", YELLOW),
                     ("4. size known, no with_capacity", "extra reallocs (often cheap)", YELLOW),
                     ("5. expecting memory back", "capacity stays until shrink_to_fit / drop", BLUE)])
        fit(g)
        self.L(0, FadeIn(t))
        for k in range(5):
            self.L(k + 1, FadeIn(g[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = rowlist([("ptr, len, cap", "push writes slot len; grow when len == cap", BLUE),
                     ("grow", "new buffer, copy all, free old: 13 pushes, 3 grows, 12 copies", PURPLE),
                     ("factor, not step", "n pushes < 3n work: amortized O(1); +k: O(n^2)", GREEN),
                     ("std Vec", "x2, minimum 4 (8 / 1); realloc -> mremap when large", YELLOW),
                     ("buffer moves", "no references across a push; Rust checks it", RED)], w=3.6)
        nx = chip("Next  ·  dsa03: linked lists, and why Rust makes them hard", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(g[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
