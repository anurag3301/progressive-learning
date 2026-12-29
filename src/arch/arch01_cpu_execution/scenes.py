"""arch01 scenes. Terminal text comes from the first version of this video (real runs of demo/run.sh
on a small VPS: Ubuntu 24.04, gcc 13.3, 2 vCPU Xeon E5-2680 v4); shortened panels say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3, Xeon E5-2680 v4)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def bars(items, unit, scale, w_lab=3.4, h=0.55, size=24):
    """Horizontal bars: items = (label, value, text, color). Each row is VGroup(label, bar, value)."""
    g = VGroup()
    for i, (lab, v, s, c) in enumerate(items):
        y = -i * (h + 0.35)
        r = Rectangle(width=max(v * scale, 0.05), height=h, color=c, fill_color=c, fill_opacity=0.6, stroke_width=1)
        r.move_to([0, y, 0], aligned_edge=LEFT)
        g.add(VGroup(T(lab, size).next_to(r, LEFT, buff=0.3), r, T(s + unit, size, c).next_to(r, RIGHT, buff=0.25)))
    return g


def outcomes(bits, w=0.5, h=0.55):
    """One square per element: green = yes (big number), red = no."""
    return VGroup(*[Rectangle(width=w, height=h, color=GREEN if b == "Y" else RED, stroke_width=1,
                              fill_color=GREEN if b == "Y" else RED, fill_opacity=0.6) for b in bits]
                  ).arrange(RIGHT, buff=0.06)


MIXED, SORTED = "YNNYNYYNNYNNYYNY", "NNNNNNNNYYYYYYYY"
SCOL = (BLUE, PURPLE, YELLOW, GREEN)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  01", 20, BLUE, weight="BOLD")
        big = T("How a CPU runs your code", 56, weight="BOLD")
        b = bars([("sorted", 0.255, "", GREEN), ("shuffled", 1.568, "", RED)], "", 4.5, size=28)
        fit(stack(kick, big, b, buff=0.7), top=3.3)
        six = T("6x longer", 28, RED, weight="BOLD").next_to(b[1][1], RIGHT, buff=0.25)
        VGroup(b, six).set_x(0)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1)
        self.L(2, FadeIn(b[1][0]), FadeIn(b[0][0]))
        self.L(3)
        self.L(4, GrowFromEdge(b[0][1], LEFT), GrowFromEdge(b[1][1], LEFT), FadeIn(six))
        self.L(5)
        self.L(6)
        self.L(7)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("The simple picture")
        ins = stack(*[box(s, 2.6, 0.55, DIM, size=20) for s in ("load a number", "compare it", "add it", "next one")], buff=0.15)
        st = row(*[box(n, 2.1, 1.1, c, size=24) for n, c in zip(("fetch", "decode", "execute", "write back"), SCOL)], buff=0.45)
        g = fit(row(ins, st, buff=1.0))
        head = T("your program", 20, DIM).next_to(ins, UP, buff=0.25)
        ar = VGroup(arrow(ins, st[0], how="right"), *[arrow(st[i], st[i + 1], how="right") for i in range(3)])
        y = st.get_bottom()[1] - 0.7
        back = VGroup(Line(st[3].get_bottom() + DOWN * 0.1, [st[3].get_x(), y, 0], color=DIM, stroke_width=4),
                      Line([st[3].get_x(), y, 0], [st[0].get_x(), y, 0], color=DIM, stroke_width=4),
                      Line([st[0].get_x(), y, 0], st[0].get_bottom() + DOWN * 0.1, color=DIM, stroke_width=4).add_tip(tip_length=0.2, tip_width=0.2))
        n = T("again, and again, and again", 22, DIM).next_to(back[1], DOWN, buff=0.2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(head), LaggedStart(*[FadeIn(i) for i in ins], lag_ratio=0.3, run_time=1.2))
        self.L(2, [GrowArrow(ar[0]), FadeIn(st[0])])
        self.L(3, [GrowArrow(ar[1]), FadeIn(st[1])])
        self.L(4, [GrowArrow(ar[2]), FadeIn(st[2])])
        self.L(5, [GrowArrow(ar[3]), FadeIn(st[3])])
        self.L(6, Create(back), FadeIn(n))
        self.L(7)
        self.L(8)
        self.L(9)


class AssemblyLine(Sec):
    SID = "line"

    def body(self):
        t = title("The sandwich shop")
        names = ("bread", "cheese", "toast", "wrap")
        tech = ("fetch", "decode", "execute", "write back")
        st = row(*[box(n, 2.6, 0.9, c, size=26) for n, c in zip(names, SCOL)], buff=0.4).move_to([0, 1.8, 0])
        st2 = row(*[box(n, 2.6, 0.9, c, size=26) for n, c in zip(tech, SCOL)], buff=0.4).move_to([0, 1.8, 0])
        xs = [s.get_x() for s in st]
        y = 0.55

        def item(k, i):
            return box(str(k), 0.8, 0.7, FG, size=26).move_to([xs[i], y, 0])
        it = [item(1, 2), item(2, 1), item(3, 0)]
        n = chip("one finished in every tick", GREEN, 26).move_to([0, -1.9, 0])
        idle = VGroup(*[T("idle", 22, RED).move_to([xs[i], y, 0]) for i in (1, 2, 3)])
        first = item(1, 0)
        self.add(t)
        self.L(0, FadeIn(st))
        self.L(1, LaggedStart(*[Indicate(s, color=FG) for s in st], lag_ratio=0.6, run_time=3.0))
        self.L(2, FadeIn(first))
        self.L(3, FadeIn(idle))
        self.L(4, FadeOut(idle), first.animate.move_to([xs[2], y, 0]), [FadeIn(it[1]), FadeIn(it[2])])
        self.L(5, [FadeOut(st), FadeIn(st2)])
        self.L(6)
        four = item(4, 0)
        self.L(7, [first.animate.move_to([xs[3], y, 0]), it[1].animate.move_to([xs[2], y, 0]),
                   it[2].animate.move_to([xs[1], y, 0]), FadeIn(four)], up(n))
        five = item(5, 0)
        self.L(8, [first.animate.move_to([xs[3], -0.7, 0]), it[1].animate.move_to([xs[3], y, 0]),
                   it[2].animate.move_to([xs[2], y, 0]), four.animate.move_to([xs[1], y, 0]), FadeIn(five)])


class Waiting(Sec):
    SID = "waiting"

    def body(self):
        t = title("When a line has to wait")
        a = row(box("sum = sum + a", 4.2, 0.9, BLUE, size=25), box("sum = sum + b", 4.2, 0.9, RED, size=25), buff=1.8)
        b = row(box("x = x + a", 4.2, 0.9, GREEN, size=25), box("y = y + b", 4.2, 0.9, GREEN, size=25), buff=1.8)
        VGroup(a, b).arrange(DOWN, buff=1.9).move_to([0, 0.05, 0])
        ar = arrow(a[0], a[1], how="right", )
        w = T("must wait for the first: a dependency", 24, RED).next_to(a, DOWN, buff=0.3)
        s = T("nothing in common: side by side", 24, GREEN).next_to(b, DOWN, buff=0.3)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a[0]))
        self.L(3, FadeIn(a[1]))
        self.L(4, GrowArrow(ar))
        self.L(5)
        self.L(6, up(w))
        self.L(7, FadeIn(b))
        self.L(8, up(s))
        self.L(9)


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("A busy kitchen")
        ys = 1.35
        pile = row(*[box(str(i), 1.3, 0.9, BLUE, size=28) for i in range(1, 7)], buff=0.35).move_to([0.9, ys, 0])
        out = row(*[box(str(i), 1.3, 0.9, GREEN, size=28) for i in range(1, 7)], buff=0.35).move_to([0.9, -1.6, 0])
        run = row(*[box(str(i), 1.3, 0.9, YELLOW, size=28) for i in (1, 3, 4, 2, 6, 5)], buff=0.35).move_to([0.9, -0.1, 0])
        lab = [T(s, 22, DIM).move_to([-5.6, y, 0]) for s, y in (("your code", ys), ("runs when\nready", -0.1), ("comes out", -1.6))]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(lab[0]), LaggedStart(*[FadeIn(p) for p in pile], lag_ratio=0.2, run_time=1.5))
        self.L(2, FadeIn(lab[1]), FadeIn(run[0]))
        self.L(3, FadeIn(run[1]), FadeIn(run[2]))
        self.L(4, LaggedStart(*[FadeIn(r) for r in run[3:]], lag_ratio=0.4, run_time=1.5))
        self.L(5, FadeIn(lab[2]), LaggedStart(*[FadeIn(p) for p in out], lag_ratio=0.2, run_time=1.5))
        self.L(6)
        self.L(7, Create(hl(run, YELLOW, buff=0.15)))
        self.L(8)
        self.L(9)


class Chains(Sec):
    SID = "chains"

    def body(self):
        t = title("One chain or four?")
        a = code(["for (int i = 0; i < n; i++)", "    s += a[i];"], 22, head="demo/ilp.c, sum1  # shortened", language="c")
        b = code(["for (int i = 0; i < n; i += 4) {", "    s0 += a[i];", "    s1 += a[i + 1];",
                  "    s2 += a[i + 2];", "    s3 += a[i + 3];", "}", "return (s0 + s1) + (s2 + s3);"], 22,
                 head="demo/ilp.c, sum4  # shortened", language="c")

        def chain(n, c):
            g = row(*[box("+", 0.6, 0.5, c, size=20) for _ in range(n)], buff=0.3)
            return VGroup(g, VGroup(*[Line(g[i].get_right(), g[i + 1].get_left(), color=c, stroke_width=4) for i in range(n - 1)]))
        ca = chain(8, RED)
        cb = stack(*[chain(2, GREEN) for _ in range(4)], buff=0.15, aligned_edge=LEFT)
        left = stack(a, b, buff=0.6, aligned_edge=LEFT)
        fit(row(left, VGroup(ca, cb), buff=0.6))
        ca.scale_to_fit_width(5.6).move_to([3.7, a.get_y(), 0])
        cb.move_to([3.7, b.get_y(), 0]).align_to(ca, LEFT)
        left.align_to([-6.6, 0, 0], LEFT)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, Create(ca, run_time=1.5))
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5, LaggedStart(*[FadeIn(c) for c in cb], lag_ratio=0.3, run_time=1.5))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)


class ChainsRun(Sec):
    SID = "chains_run"

    def body(self):
        t = title("Four chains win")
        p = term(["$ ./ilp", "1 chain : 0.544 s  1.33 ns per add  (result 921000000)",
                  "4 chains: 0.177 s  0.43 ns per add  (result 921000000)"], 23, head=ENV)
        b = bars([("one chain", 1.33, "1.33", RED), ("four chains", 0.43, "0.43", GREEN)], " ns per add", 4.2)
        fit(stack(p, b, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), [FadeIn(b[0][0]), GrowFromEdge(b[0][1], LEFT), FadeIn(b[0][2])])
        self.L(2, show(p, 2), [FadeIn(b[1][0]), GrowFromEdge(b[1][1], LEFT), FadeIn(b[1][2])])
        self.L(3, Create(h := hl(b[1], GREEN, buff=0.12)))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9)


def fork(x=-0.6):
    """A road that splits: stem, two branches with labels."""
    s = Line([-6.0, 0.2, 0], [x, 0.2, 0], color=FG, stroke_width=10)
    a = Line([x, 0.2, 0], [x + 1.6, 1.4, 0], color=GREEN, stroke_width=10)
    a2 = Line([x + 1.6, 1.4, 0], [5.6, 1.4, 0], color=GREEN, stroke_width=10)
    b = Line([x, 0.2, 0], [x + 1.6, -1.0, 0], color=BLUE, stroke_width=10)
    b2 = Line([x + 1.6, -1.0, 0], [5.6, -1.0, 0], color=BLUE, stroke_width=10)
    la = T("yes: add it", 24, GREEN).move_to([3.4, 1.85, 0])
    lb = T("no: skip it", 24, BLUE).move_to([3.4, -1.45, 0])
    return s, VGroup(a, a2, la), VGroup(b, b2, lb)


class Fork(Sec):
    SID = "fork"

    def body(self):
        t = title("A fork in the road")
        s, a, b = fork()
        i = chip("if (big?)", YELLOW, 24).move_to([-0.9, 1.15, 0])
        car = box("CPU", 1.1, 0.6, FG, size=20).move_to([-5.4, 0.2, 0])
        q = T("which way?", 26, YELLOW).move_to([-3.4, -0.8, 0])
        g = chip("it guesses", GREEN, 28).move_to([-3.4, -1.9, 0])
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(car))
        self.L(1, FadeIn(i))
        self.L(2, car.animate.move_to([-1.6, 0.2, 0]))
        self.L(3, [FadeIn(a), FadeIn(b)], FadeIn(q))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(g))


class Guess(Sec):
    SID = "guess"

    def body(self):
        t = title("Guess, and keep driving")
        s, a, b = fork()
        car = box("CPU", 1.1, 0.6, FG, size=20).move_to([-1.6, 0.2, 0])
        work = row(*[box("work", 0.95, 0.5, YELLOW, size=17) for _ in range(3)], buff=0.12).move_to([2.6, 0.85, 0])
        ok = chip("right: almost free", GREEN, 24)
        bad = chip("wrong: work thrown away", RED, 24)
        row(ok, bad, buff=0.8).move_to([0, -2.1, 0])
        self.add(t, s, a, b, car)
        self.L(0, car.animate.move_to([5.0, 1.4, 0]))
        self.L(1, LaggedStart(*[FadeIn(w) for w in work], lag_ratio=0.5, run_time=1.8))
        self.L(2)
        self.L(3, up(ok))
        self.L(4, a.animate.set_opacity(0.25))
        self.L(5, up(bad), FadeOut(work))
        self.L(6, car.animate.move_to([-1.6, 0.2, 0]), car.animate.move_to([5.0, -1.0, 0]))
        self.L(7)
        self.L(8)


class Habit(Sec):
    SID = "habit"

    def body(self):
        t = title("The waiter who knows his regulars")

        def days(seq, c2):
            return row(*[box(s, 1.45, 0.75, c2 if s == "tea" else BLUE, size=20) for s in seq], buff=0.2)
        lefts = row(*[box(s, 1.45, 0.75, YELLOW, size=20) for s in ("left", "left", "left", "left?")], buff=0.2).move_to([0.9, 0.3, 0])
        reg = days(["coffee"] * 4 + ["tea", "coffee"], RED).move_to([1.2, 1.2, 0])
        coin = days(["tea", "coffee", "coffee", "tea", "coffee", "tea"], RED).move_to([1.2, -0.6, 0])
        l1 = T("a regular", 24, GREEN).move_to([-5.3, 1.2, 0])
        l2 = T("flips a coin", 24, RED).move_to([-5.3, -0.6, 0])
        g1 = T("next guess: coffee", 22, GREEN).next_to(reg, DOWN, buff=0.25)
        g2 = T("next guess: no idea", 22, RED).next_to(coin, DOWN, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(x) for x in lefts[:3]], lag_ratio=0.5, run_time=1.5))
        self.L(2, FadeIn(lefts[3]))
        self.L(3, FadeOut(lefts), FadeIn(l1))
        self.L(4, LaggedStart(*[FadeIn(x) for x in reg[:4]], lag_ratio=0.4, run_time=1.6))
        self.L(5, FadeIn(reg[4]))
        self.L(6, FadeIn(reg[5]), FadeIn(g1))
        self.L(7, FadeIn(l2), LaggedStart(*[FadeIn(x) for x in coin], lag_ratio=0.3, run_time=1.6))
        self.L(8, FadeIn(g2))
        self.L(9)


LOOP = ["long long sum = 0;", "for (int i = 0; i < n; i++)", "    if (data[i] >= 128)", "        sum += data[i];"]


class Experiment(Sec):
    SID = "experiment"

    def body(self):
        t = title("Our little loop")
        c = code(LOOP, 25, head="demo/branch.c, sum_big (excerpt)", language="c")
        un = row(T("shuffled", 24), outcomes(MIXED), buff=0.5)
        so = row(T("sorted", 24), outcomes(SORTED), buff=0.5)
        g = stack(un, so, buff=0.4, aligned_edge=RIGHT)
        leg = T("green: big enough, red: too small", 18, DIM)
        fit(stack(c, g, leg, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, Transform(h, hl(c.lines[3])))
        self.L(3, Transform(h, hl(c.lines[2], RED)))
        self.L(4, FadeIn(un), FadeIn(leg))
        self.L(5, FadeIn(so[0]), FadeIn(so[1][:8]))
        self.L(6, FadeIn(so[1][8:]))
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9)


class Nothing(Sec):
    SID = "nothing"

    def body(self):
        t = title("No difference?")
        r = term(["$ ./branch_cmov unsorted", "unsorted 0.289 s   sum=31493160000",
                  "$ ./branch_cmov sorted", "sorted   0.326 s   sum=31493160000"], 21, head=ENV)
        o = term(["add    %rdx,%rax", "cmp    $0x7f,%ecx", "cmovg  %rax,%rdx", "add    $0x4,%rdi"], 21,
                 head="objdump of the loop  # shortened, instruction bytes removed")
        fit(stack(r, o, buff=0.4, aligned_edge=LEFT))
        n = chip("no fork, nothing to guess", GREEN, 24)
        n.next_to(o, RIGHT, buff=0.5)
        if n.get_right()[0] > 6.8:
            VGroup(r, o, n).shift(LEFT * (n.get_right()[0] - 6.8))
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, Create(h := VGroup(hl(r.lines[1]), hl(r.lines[3]))))
        self.L(2, FadeOut(h))
        self.L(3, FadeIn(o))
        self.L(4, Create(hl(o.lines[2])))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Jump(Sec):
    SID = "jump"

    def body(self):
        t = title("Now with a real fork")
        o = term(["cmp    $0x7f,%eax", "jle    <sum_big+0x23>", "add    %rax,%rdx"], 23,
                 head="objdump of the loop  # shortened, instruction bytes removed")
        r = term(["$ ./branch_jump sorted", "sorted   0.255 s   sum=31493160000",
                  "$ ./branch_jump unsorted", "unsorted 1.568 s   sum=31493160000"], 21, head=ENV)
        b = bars([("sorted", 0.255, "0.26", GREEN), ("shuffled", 1.568, "1.57", RED)], " s", 4.0)
        fit(stack(o, b, buff=1.0))
        r.move_to(o).align_to(o, UP)
        hide(r, 0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(o), Create(h := hl(o.lines[1], RED)))
        self.L(3, [FadeOut(o), FadeOut(h), FadeIn(r[0]), FadeIn(r[1])], [show(r, 0, 2), FadeIn(b[0])])
        self.L(4, [show(r, 2, 4), FadeIn(b[1][0]), GrowFromEdge(b[1][1], LEFT), FadeIn(b[1][2])])
        self.L(5, Create(hl(b[1], RED, buff=0.12)))
        self.L(6)
        self.L(7)
        self.L(8)


class Count(Sec):
    SID = "count"

    def body(self):
        t = title("Counting the wrong guesses")
        cg = chip("cachegrind: a simulated processor", PURPLE, 24)
        a = VGroup(T("sorted", 26, DIM), T("223", 54, GREEN, weight="BOLD")).arrange(DOWN, buff=0.3)
        b = VGroup(T("shuffled", 26, DIM), T("1,640,448", 54, RED, weight="BOLD")).arrange(DOWN, buff=0.3)
        r = row(a, b, buff=2.2)
        cap = T("wrong guesses in a run of 3,276,800 numbers", 22, DIM)
        co = outcomes(MIXED)
        fit(stack(cg, cap, r, co, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(cg))
        self.L(3)
        self.L(4, FadeIn(cap))
        self.L(5, FadeIn(a))
        self.L(6, FadeIn(b))
        self.L(7, FadeIn(co))
        self.L(8)


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What one wrong guess costs")
        b = bars([("one addition", 1.33, "about 1", GREEN), ("one wrong guess", 8.3, "about 8", RED)], " ns", 0.7, h=0.7, size=26)
        tk = chip("roughly 20 ticks of the clock", YELLOW, 25)
        n = T("an estimate: the real clock speed is hidden from us", 21, DIM)
        fit(stack(b, tk, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b[1][0]), [GrowFromEdge(b[1][1], LEFT), FadeIn(b[1][2])])
        self.L(2, up(tk))
        self.L(3, FadeIn(n))
        self.L(4)
        self.L(5, FadeIn(b[0]))
        self.L(6, Indicate(b[1][1], color=RED))
        self.L(7)


class Advice(Sec):
    SID = "advice"

    def body(self):
        t = title("So, no more ifs?")
        a = row(outcomes("YYYYYYYYYYNYYYYY"), T("almost free", 26, GREEN), buff=0.6)
        b = row(outcomes(MIXED), T("hurts in a hot loop", 26, RED), buff=0.6)
        g = stack(a, b, buff=0.7, aligned_edge=LEFT)
        c1, c2 = chip("sort or group the data", BLUE, 25), chip("look at what was built", PURPLE, 25)
        fit(stack(g, row(c1, c2, buff=0.8), buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5, up(c1))
        self.L(6, up(c2))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = [("an assembly line", "many instructions in flight", BLUE), ("side by side", "if nobody has to wait", GREEN),
                 ("it guesses", "at every fork in the road", YELLOW), ("wrong guess", "the work is thrown away", RED)]
        g = VGroup()
        for n, d, c in items:
            r = VGroup(box(n, 3.8, 0.75, c, size=24), T(d, 24))
            r[1].next_to(r[0], RIGHT, buff=0.5)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next: caches, and why some data is far away", BLUE, 23)
        fit(stack(g, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(3):
            self.L(i + 1, up(g[i]))
        self.L(4)
        self.L(5, up(g[3]))
        self.L(6)
        self.L(7)
        self.L(8, up(nx))
        self.L(9)
