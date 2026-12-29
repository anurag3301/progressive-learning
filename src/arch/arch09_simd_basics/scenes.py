"""arch09 scenes. Terminal, disassembly and timing values are read from demo/out.txt (the real run of
demo/run.sh on a small VPS); panels marked "shortened" leave lines out. Source panels are read from
demo/kernels.c (comments cut). The egg and lane pictures are hand-drawn."""
from pathlib import Path

from manim import (
    Circle,
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3, Xeon E5-2680 v4)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def out(prefix, nth=0):
    """The output lines of the nth command of demo/out.txt that starts with prefix."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ "):
            break
        res.append(l.replace("\t", "    "))
    while res and res[-1].strip() == "":
        res.pop()
    return res


def pick(lines, *subs):
    """The first line containing each of subs."""
    return [next(l for l in lines if s in l) for s in subs]


def src(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.6, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def stroke(b, c):
    return b[0].animate.set_stroke(c)


def intro_card(n, name, lower):
    kick = T(f"SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  {n}", 20, BLUE, weight="BOLD")
    big = T(name, 54, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, lower, buff=0.5), top=3.3)
    return kick, big, bar


def kern(name, size=23):
    """One function of kernels.c, without its comments."""
    ls = Path("demo/kernels.c").read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if f" {name}(" in l)
    j = next(k for k in range(i, len(ls)) if ls[k] == "}")
    return code([l.split("//")[0].rstrip() for l in ls[i:j + 1]], size, head="demo/kernels.c  (excerpt)", language="c")


def ns(prefix, name):
    """The time of one loop in one bench run, ns per 1000 elements."""
    return int(next(l for l in out(prefix) if l.split()[0] == name).split()[1])


SCALAR = "gcc -O2 -fno-tree-vectorize bench.c"
O3 = "gcc -O3 bench.c"
AVX = "gcc -O3 -mavx2 bench.c"
FAST = "gcc -O3 -mavx2 -ffast-math bench.c"


def asm(lines, size=23, head="objdump  # shortened"):
    return code(lines, size, head=head, language="gas")


def lanes(vals, c=BLUE, w=0.95, h=0.75, size=22):
    g = VGroup()
    for v in vals:
        r = Rectangle(width=w, height=h, color=c, fill_color="#1f232b", fill_opacity=1, stroke_width=3)
        g.add(VGroup(r, T(str(v), size).move_to(r)))
    return g.arrange(RIGHT, buff=0)


def egg(c=YELLOW, r=0.22):
    return Circle(radius=r, color=c, fill_color=c, fill_opacity=0.8, stroke_width=2).stretch(1.25, 1)


def bar(value, full, c, width=8.0, h=0.5):
    return Rectangle(width=max(0.05, width * value / full), height=h, color=c, fill_color=c, fill_opacity=0.7, stroke_width=0)


def bars(items, full, width=7.5):
    """Rows of label, bar, value. Returns the group; [i] is one row."""
    g = VGroup()
    lab = [T(n, 23) for n, _, _ in items]
    lw = max(l.width for l in lab)
    for i, (n, v, c) in enumerate(items):
        lab[i].move_to([-lw / 2, -0.8 * i, 0]).align_to([0, 0, 0], RIGHT)
        b = bar(v, full, c, width).next_to([0, -0.8 * i, 0], RIGHT, buff=0.3)
        g.add(VGroup(lab[i], b, T(str(v), 23, c).next_to(b, RIGHT, buff=0.2)))
    return g


class Intro(Sec):
    SID = "intro"

    def body(self):
        a, b = ns(SCALAR, "add"), ns(AVX, "add")
        g = bars([("before", a, BLUE), ("after", b, GREEN)], a, 6.5)
        u = T("nanoseconds for a thousand additions", 20, DIM)
        kick, big, line = intro_card("09", "One instruction, eight numbers", stack(g, u, buff=0.35))
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, GrowFromEdge(line, LEFT))
        self.L(2, FadeIn(g[0]), FadeIn(u))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(g[1]))
        self.L(6)
        self.L(7)
        self.L(8)


class Eggs(Sec):
    SID = "eggs"

    def body(self):
        t = title("One walk, one egg?")
        e1 = egg()
        tray = VGroup(*[egg() for _ in range(8)]).arrange(RIGHT, buff=0.12)
        rim = hl(tray, BLUE, buff=0.15)
        full = VGroup(rim, tray)
        l1, l2 = T("one by one", 24, DIM), T("with a tray", 24, BLUE)
        b1 = box("the box", 2.6, 1.3, GREEN)
        b2 = box("the box", 2.6, 1.3, GREEN)
        for y, l, m, b in ((1.2, l1, e1, b1), (-1.2, l2, full, b2)):
            m.move_to([-2.6, y, 0])
            b.move_to([4.6, y, 0])
            l.move_to([-2.6, y + 0.8, 0])
        self.add(t)
        self.L(0, FadeIn(b1))
        self.L(1, [FadeIn(l1), FadeIn(e1)], e1.animate.move_to([2.7, 1.2, 0]))
        self.L(2)
        self.L(3, [FadeIn(b2), FadeIn(l2), FadeIn(full)], full.animate.move_to([0.7, -1.2, 0]))
        self.L(4)
        self.L(5)
        self.L(6, Indicate(rim, color=BLUE))
        self.L(7)


class Lanes(Sec):
    SID = "lanes"

    def body(self):
        t = title("Eight lanes, one add")
        a, b = lanes(range(1, 9), BLUE), lanes(range(10, 90, 10), GREEN)
        c = lanes([i + 10 * i for i in range(1, 9)], YELLOW)
        p, e = T("+", 34), T("=", 34)
        n = chip("SIMD: single instruction, multiple data", PURPLE, 26)
        g = stack(a, p, b, e, c, buff=0.18)
        fit(stack(g, n, buff=0.45))
        ln = T("one lane", 20, RED)
        col = hl(VGroup(a[0], b[0], c[0]), RED, buff=0.05)
        ln.next_to(col, LEFT, buff=0.2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, [FadeIn(p), FadeIn(b)], [FadeIn(e), FadeIn(c)])
        self.L(3)
        self.L(4, Create(col), FadeIn(ln))
        self.L(5)
        self.L(6, up(n))
        self.L(7)


def loop_asm(prefix, a, b, head):
    """The loop's instructions of one objdump of add(), from address a to b, addresses cut."""
    ls = [l.expandtabs(8) for l in out(prefix)]
    i = next(k for k, l in enumerate(ls) if l.strip().startswith(a + ":"))
    j = next(k for k, l in enumerate(ls) if l.strip().startswith(b + ":"))
    return asm([l.split(":", 1)[1].strip() for l in ls[i:j + 1]], 25, head)


class One(Sec):
    SID = "one"

    def body(self):
        t = title("One number per round")
        k = kern("add", 21)
        c = loop_asm("objdump -d --no-show-raw-insn --disassemble=add scalar.o", "18", "2e", "objdump, the loop only")
        s = stack(lanes([1], BLUE), T("per round", 20, DIM), buff=0.15)
        fit(stack(row(k, s, buff=1.0), c, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(k))
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(VGroup(*c.lines[0:3]))))
        self.L(3, Transform(h, hl(c.lines[3], GREEN)))
        self.L(4, Transform(h, hl(VGroup(*c.lines[4:6]), DIM)))
        self.L(5, FadeOut(h), FadeIn(s))
        self.L(6)
        self.L(7)


class Eight(Sec):
    SID = "eight"

    def body(self):
        t = title("Eight numbers per round")
        c = loop_asm("objdump -d --no-show-raw-insn --disassemble=add avx2.o", "28", "3e", "objdump, the loop only")
        s = lanes(range(1, 9), GREEN)
        w = row(*[lanes([""] * k, col, w=0.42, h=0.42) for k, col in ((8, GREEN), (8, GREEN), (4, YELLOW))], buff=0.35)
        fit(stack(c, s, w, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[0:3]))))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[3], GREEN)))
        self.L(4, FadeIn(s))
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7, FadeIn(w[0]), FadeIn(w[1]))
        self.L(8, FadeIn(w[2]))


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Before and after")
        rows_, ys = [], []
        for n, nm in (("add", "add"), ("add_u8", "tiny numbers"), ("sum_float", "sum of floats")):
            rows_ += [(nm, ns(SCALAR, n), BLUE), ("with the tray", ns(AVX, n), GREEN)]
        g = bars(rows_, 1229, 7.0)
        for i in (2, 3):
            g[i].shift(DOWN * 0.25)
        for i in (4, 5):
            g[i].shift(DOWN * 0.5)
        u = T("nanoseconds per 1000 numbers, less is better", 20, DIM)
        fit(stack(g, u, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(u))
        self.L(1, FadeIn(g[0]), FadeIn(g[1]))
        self.L(2, FadeIn(g[2]))
        self.L(3, FadeIn(g[3]))
        self.L(4)
        self.L(5, FadeIn(g[4]))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(g[5]))
        self.L(9)
        self.L(10)


class Ask(Sec):
    SID = "ask"

    def body(self):
        t = title("Ask the compiler")
        r = row(box("-O2", 3.4, 1.1, DIM, size=28, sub="very careful", subsize=20), box("-O3", 3.4, 1.1, BLUE, size=28, sub="tries harder", subsize=20),
                box("-O3 -mavx2", 3.8, 1.1, GREEN, size=28, sub="and wide registers", subsize=20), buff=0.6)
        yes = pick(out("gcc -O3 -fopt-info-vec -c"), ":6:23: optimized")
        no = pick(out("gcc -O3 -fopt-info-vec-missed"), ":53:23")
        p = tm(["$ gcc -O3 -fopt-info-vec -c kernels.c"] + yes + ["$ gcc -O3 -fopt-info-vec-missed -c kernels.c"] + no, 21, head=SHORT)
        fit(stack(r, p, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r[0]))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(r[1]))
        self.L(5, FadeIn(r[2]))
        self.L(6)
        self.L(7, FadeIn(p))
        self.L(8, show(p, 1), show(p, 2, 4))
        self.L(9)
        self.L(10)
        self.L(11)


class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("Each step needs the one before")
        c = kern("prefix")
        d = row(*[box(x, 2.1, 0.9, BLUE, size=22) for x in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")], buff=0.55)
        n = chip("not independent: no tray", RED, 25)
        fit(stack(c, d, n, buff=0.55))
        a = [arrow(d[i], d[i + 1], YELLOW, how="right") for i in range(4)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(d))
        self.L(3, LaggedStart(*[GrowArrow(x) for x in a], lag_ratio=0.4, run_time=2.0))
        self.L(4, Indicate(d[4], color=YELLOW))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Overlap(Sec):
    SID = "overlap"

    def body(self):
        t = title("What if they overlap?")
        c = kern("mul")
        a = lanes([""] * 8, BLUE, w=0.8, h=0.6)
        b = lanes([""] * 8, GREEN, w=0.8, h=0.6)
        la, lb = T("list a", 22, BLUE), T("list b", 22, GREEN)
        g = VGroup(a, b).arrange(DOWN, buff=0.25)
        n = chip("-O3: make two versions, and check at run time", YELLOW, 24)
        fit(stack(c, g, n, buff=0.5))
        b.shift(LEFT * a[0].width)
        la.next_to(a, RIGHT, buff=0.3)
        lb.next_to(b, LEFT, buff=0.3)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, [FadeIn(a), FadeIn(la)], [FadeIn(b), FadeIn(lb)])
        self.L(4, Indicate(a[2], color=RED), Indicate(b[3], color=RED))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Restrict(Sec):
    SID = "restrict"

    def body(self):
        t = title("A promise called restrict")
        c = kern("add", 24)
        n = chip("restrict: these lists never overlap", GREEN, 26)
        m = chip("a broken promise: anything can happen", RED, 24)
        fit(stack(c, n, m, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, up(n))
        self.L(3, Create(h := hl(VGroup(*c.lines[0:2]), GREEN)))
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7, up(m))
        self.L(8)
        self.L(9)


class Floats(Sec):
    SID = "floats"

    def body(self):
        t = title("Eight small sums")
        g = bars([("whole numbers", ns(SCALAR, "sum_int"), BLUE), ("with the tray", ns(AVX, "sum_int"), GREEN)], 1229, 9.0)
        s = lanes([f"sum {i}" for i in range(1, 9)], GREEN, w=1.25, h=0.8, size=20)
        tot = box("the total", 3.0, 0.8, YELLOW)
        fit(stack(g, s, tot, buff=0.65))
        a = arrow(s, tot, YELLOW, how="down")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g))
        self.L(2, FadeIn(s))
        self.L(3, GrowArrow(a), FadeIn(tot))
        self.L(4)
        self.L(5)
        self.L(6)


class Rounding(Sec):
    SID = "rounding"

    def body(self):
        t = title("The order matters")
        o = out("gcc -O3 order.c")
        l1 = T("x = 100,000,000      y = -100,000,000      z = 1", 25, BLUE)
        p = tm(["$ ./order"] + o[:2], 28, head=SHORT)
        hide(p)
        n = chip("minus a hundred million, plus 1: the 1 is rounded away", RED, 24)
        fit(stack(l1, p, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(l1))
        self.L(3, FadeIn(p), show(p, 1))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8, show(p, 2), Create(hl(p.lines[2], RED)))
        self.L(9)
        self.L(10)


class Trap(Sec):
    SID = "trap"

    def body(self):
        t = title("Yes, but not faster")
        r = tm(["$ gcc -O3 -fopt-info-vec -c kernels.c"] + pick(out("gcc -O3 -fopt-info-vec -c"), ":47:23"), 22, head=SHORT)
        ls = [l.split(":", 1)[1].strip() for l in out("objdump -d --no-show-raw-insn --disassemble=sum_float") if "addss" in l]
        c = asm(ls, 24, "objdump: the float sum  # shortened")
        g = bars([("before", ns(SCALAR, "sum_float"), BLUE), ("after", ns(O3, "sum_float"), GREEN)], 1229, 3.6)
        fit(stack(r, row(c, g, buff=0.9), buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r))
        self.L(2, FadeIn(g))
        self.L(3, FadeIn(c))
        self.L(4, Create(h := hl(VGroup(*c.lines[0:4]))))
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7)
        self.L(8)


class Allow(Sec):
    SID = "allow"

    def body(self):
        t = title("When you don't mind the order")
        f = chip("-ffast-math", YELLOW, 30)
        g = bars([("strict order", ns(AVX, "sum_float"), BLUE), ("fast math", ns(FAST, "sum_float"), GREEN)], 1229, 7.5)
        u = T("sum of floats, nanoseconds per 1000 numbers", 20, DIM)
        n = chip("it allows more than a new order: think first", RED, 24)
        fit(stack(f, g, u, n, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(f))
        self.L(3, FadeIn(g[0]), FadeIn(g[1]), FadeIn(u))
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7)
        self.L(8)


class Closer(Sec):
    SID = "closer"

    def body(self):
        t = title("0.1, about a million times")
        a = tm(["$ ./order", out("gcc -O3 order.c")[2]], 25, head="strict order  # shortened")
        b = tm(["$ ./order_fast", out("gcc -O3 -ffast-math order.c")[2]], 25, head="fast math  # shortened")
        e = chip("the right answer: close to 104,858", YELLOW, 26)
        fit(stack(e, a, b, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(e))
        self.L(3, FadeIn(a))
        self.L(4, FadeIn(b))
        self.L(5, Create(hl(b.lines[1], GREEN)))
        self.L(6)
        self.L(7)
        self.L(8)


class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("Waiting for memory")

        def sz(prefix, kb):
            return int(next(l for l in out(prefix) if l.split()[0] == kb).split()[2])

        s, v = "gcc -O2 -fno-tree-vectorize sizes.c", "gcc -O3 -mavx2 sizes.c"
        g1 = bars([("one by one", sz(s, "12"), BLUE), ("with the tray", sz(v, "12"), GREEN)], 5962, 7.5)
        g2 = bars([("one by one", sz(s, "49152"), BLUE), ("with the tray", sz(v, "49152"), GREEN)], 5962, 7.5)
        l1, l2 = T("small list: 12 KB", 23, YELLOW), T("big list: 49,152 KB", 23, YELLOW)
        u = T("nanoseconds per 1000 numbers", 18, DIM)
        fit(stack(stack(l1, g1, buff=0.2, aligned_edge=LEFT), stack(l2, g2, buff=0.2, aligned_edge=LEFT), u, buff=0.4, aligned_edge=LEFT))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(u))
        self.L(2, FadeIn(l1), FadeIn(g1))
        self.L(3)
        self.L(4, FadeIn(l2), FadeIn(g2))
        self.L(5)
        self.L(6)
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("To remember")
        items = [("one instruction, many numbers", BLUE), ("the numbers must not depend on each other", GREEN),
                 ("not sure means no: ask it, and help it", YELLOW), ("float sums: the order matters", RED),
                 ("always measure", PURPLE)]
        cs = stack(*[chip(s, c, 25) for s, c in items], buff=0.22)
        nx = chip("next: several cores, one memory", FG, 23)
        fit(stack(cs, nx, buff=0.5))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(cs[i]))
        self.L(6)
        self.L(7, up(nx))
        self.L(8)
