"""tools09 scenes. Every listing is read from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, x86-64, gcc 13.3, binutils 2.42, valgrind 3.22), tabs expanded and padding
nops left out; C panels are read from the demo files."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, title,
)

TOP, BOT = 2.55, -2.5
OUT = [l.expandtabs(8) for l in Path("demo/out.txt").read_text(encoding="utf-8").splitlines()]
O2, O0 = "gcc 13.3 -O2  (objdump -d -M intel)", "gcc 13.3 -O0  (objdump -d -M intel)"


def fit(g, top=TOP, bottom=BOT, w=13.0):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def fn(obj, name):
    """One function from the Intel listing of obj, without padding nops."""
    k = next(i for i, l in enumerate(OUT) if l.startswith("$ objdump -d") and "-M intel" in l and f" {obj} " in l)
    s = OUT[k + 1:]
    a = next(i for i, l in enumerate(s) if l.endswith(f"<{name}>:"))
    return [l for l in s[a:s.index("", a)] if "nop" not in l and "R_X86" not in l]


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def src(name, first, last):
    ls = Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()
    a = at(ls, first)
    return ls[a:at(ls, last, a) + 1]


def asm(lines, size=22, head=O2):
    return code(lines, size, head=head, language="nasm")


def c_(lines, name, size=22):
    return code(lines, size, head=f"demo/{name} (excerpt)", language="c")


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


MIX_C = src("three.c", "int mix", "}")
SUM_C = src("three.c", "long sum", "}")
BUSY_C = src("gone.c", "int busy", "}")


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  09", 20, BLUE, weight="BOLD")
        big = T("Reading compiler output", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = c_(BUSY_C[1:3], "gone.c", 25)
        q = chip("where did the pause go?", YELLOW, 25)
        fit(stack(kick, big, bar, c, q, buff=0.45), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, up(q))
        self.L(4)
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6)
        self.L(7)
        self.L(8)


class Recipe(Sec):
    SID = "recipe"

    def body(self):
        t = title("The recipe and the cook")
        a = box("the recipe", 3.4, 1.3, YELLOW, size=26)
        b = box("the cook", 3.4, 1.3, BLUE, size=26)
        c = box("the meal", 3.4, 1.3, GREEN, size=26)
        r = row(a, b, c, buff=1.2)
        n = chip("same meal, different steps", FG, 25)
        fit(stack(r, n, buff=1.5))
        a2, b2, c2 = (T(s, 22, DIM).next_to(m, DOWN, buff=0.2) for s, m in
                      (("your source code", a), ("the compiler", b), ("the running program", c)))
        a1, a3 = arrow(a, b, how="right"), arrow(b, c, how="right")
        self.add(t)
        self.L(0, FadeIn(a), [FadeIn(b), GrowArrow(a1)])
        self.L(1, Indicate(a, color=YELLOW))
        self.L(2, Indicate(b, color=BLUE))
        self.L(3)
        self.L(4, [FadeIn(c), GrowArrow(a3)])
        self.L(5, up(n))
        self.L(6, FadeIn(a2), FadeIn(b2))
        self.L(7, FadeIn(c2), Indicate(b, color=BLUE))


class Look(Sec):
    SID = "look"

    def body(self):
        t = title("A tiny function")
        s = c_(MIX_C, "three.c", 25)
        a = asm(fn("three2.o", "mix"), 26)
        fit(stack(s, a, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, Create(h := hl(s.lines[1])))
        self.L(3, FadeOut(h), FadeIn(a))
        self.L(4, Create(g := hl(VGroup(*a.lines[1:4]), GREEN)))
        self.L(5)
        self.L(6, FadeOut(g))
        self.L(7)
        self.L(8)


def tray(name, sub, col=BLUE):
    r = Rectangle(width=2.6, height=1.0, color=col, fill_color=PANEL, fill_opacity=1)
    return VGroup(r, T(name, 30, col, mono=True).move_to(r), T(sub, 19, DIM).next_to(r, DOWN, buff=0.15))


class Registers(Sec):
    SID = "registers"

    def body(self):
        t = title("Registers: a few small trays")
        extra = VGroup(*[Rectangle(width=1.2, height=0.7, color=DIM, fill_color=PANEL, fill_opacity=1) for _ in range(7)]).arrange(RIGHT, buff=0.25)
        k = row(tray("rdi", "first argument"), tray("rsi", "second argument"), tray("rax", "the answer", GREEN), buff=0.9)
        n = T("eax, edi, esi: the same trays, only the lower half", 22, DIM)
        fit(stack(extra, k, n, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(x) for x in extra], lag_ratio=0.2, run_time=1.6))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(k[0]))
        self.L(6, up(k[1]))
        self.L(7, up(k[2]))
        self.L(8, FadeIn(n))


class Memory(Sec):
    SID = "memory"

    def body(self):
        t = title("Memory: the big shelf")
        a = box("registers", 3.4, 1.3, BLUE, size=26, sub="trays on the bench", subsize=18)
        b = box("memory", 5.0, 1.8, YELLOW, size=30, sub="the shelf behind you", subsize=19)
        r = row(a, b, buff=2.4)
        l = asm(["mov    eax,DWORD PTR [rbp-0x4]"], 25, "fetch from the shelf  (from mix at -O0)")
        s = asm(["mov    DWORD PTR [rbp-0x4],edi"], 25, "put on the shelf  (from mix at -O0)")
        br = T("[ ... ]", 44, YELLOW, mono=True, weight="BOLD")
        fit(stack(r, br, row(l, s, buff=0.5), buff=0.55))
        a1, a2 = arrow(b, a, BLUE, how="right"), arrow(a, b, RED, how="right")
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, FadeIn(br))
        self.L(4)
        self.L(5, FadeIn(l), GrowArrow(a1))
        self.L(6, FadeIn(s), FadeOut(a1), GrowArrow(a2))
        self.L(7, FadeOut(a2), Indicate(br, color=YELLOW))
        self.L(8)


class MixO0(Sec):
    SID = "mix_o0"

    def body(self):
        t = title("Without optimisation")
        s = c_(MIX_C, "three.c", 21)
        l = fn("three0.o", "mix")[3:12]
        a = asm(l, 21, "gcc 13.3 -O0  (shortened: first and last lines left out)")
        n = chip("every variable lives on the shelf", YELLOW, 22)
        m = chip("13 instructions", RED, 22)
        fit(row(stack(s, n, m, buff=0.5), a, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(a))
        br = VGroup(*[hl(a.lines[i], YELLOW, buff=0.02) for i, x in enumerate(l) if "[" in x])
        self.L(1, Create(br))
        self.L(2, FadeOut(br), Create(h := hl(VGroup(*a.lines[0:2]), RED)))
        self.L(3, Transform(h, hl(a.lines[2], BLUE)))
        self.L(4)
        self.L(5, FadeOut(h), up(n))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(m))


class MixO2(Sec):
    SID = "mix_o2"

    def body(self):
        t = title("With optimisation")
        s = c_(MIX_C, "three.c", 23)
        a = asm(fn("three2.o", "mix"), 25)
        n1 = chip("a + 4 * a = 5a", GREEN, 24)
        n2 = chip("5a + b - 3", GREEN, 24)
        fit(stack(s, a, row(n1, n2, buff=0.5), buff=0.5))
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(a))
        self.L(1)
        self.L(2, Create(h := hl(VGroup(*a.lines[1:3]))))
        self.L(3)
        self.L(4)
        self.L(5, Transform(h, hl(a.lines[1], GREEN)), up(n1))
        self.L(6, Transform(h, hl(a.lines[2], GREEN)), up(n2))
        self.L(7, FadeOut(h), Indicate(s.lines[1], color=GREEN))
        self.L(8)


class Decision(Sec):
    SID = "decision"

    def body(self):
        t = title("What does an if look like?")
        s = c_(src("three.c", "int clamp", "}"), "three.c", 22)
        l = fn("three0.o", "clamp")
        k = at(l, "cmp")
        a = asm(l[k:k + 5], 23, "gcc 13.3 -O0  (shortened)")
        x, y = box("compare", 3.2, 0.9, BLUE, size=25), box("jump, or not", 3.2, 0.9, GREEN, size=25)
        p = row(x, y, buff=1.5)
        fit(stack(row(s, a, buff=0.6), p, buff=0.8))
        ar = arrow(x, y, how="right")
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(a))
        self.L(2, Create(h := hl(a.lines[0], BLUE)), up(x))
        self.L(3)
        self.L(4, Transform(h, hl(a.lines[1], GREEN)), [up(y), GrowArrow(ar)])
        self.L(5)
        self.L(6, Transform(h, hl(a.lines[2], DIM)))
        self.L(7, Transform(h, hl(VGroup(*a.lines[0:2]))))
        self.L(8)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("A jump that goes back is a loop")
        s = c_(SUM_C, "three.c", 20)
        l = fn("three2.o", "sum")
        a = asm(l, 21)
        fit(row(s, a, buff=1.0))
        b, j = at(l, "movsxd"), at(l, "jne")
        lo, hi = a.lines[j].get_y(), a.lines[b].get_y()
        x = a.lines[j].get_left()[0] - 0.12
        path = VGroup(Line([x, lo, 0], [x - 0.42, lo, 0], color=YELLOW, stroke_width=4),
                      Line([x - 0.42, lo, 0], [x - 0.42, hi, 0], color=YELLOW, stroke_width=4),
                      Line([x - 0.42, hi, 0], [x, hi, 0], color=YELLOW, stroke_width=4).add_tip(tip_length=0.16, tip_width=0.16))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s), FadeIn(a))
        self.L(2, Create(h := hl(VGroup(*a.lines[j - 1:j + 1]), BLUE)))
        self.L(3, [FadeOut(h), *[Create(x, run_time=1.5) for x in path]])
        self.L(4)
        self.L(5, Create(h2 := hl(VGroup(*a.lines[b:j + 1]))))
        self.L(6)
        self.L(7)
        self.L(8, Indicate(h2, color=GREEN))
        self.L(9)


class Walk(Sec):
    SID = "walk"

    def body(self):
        t = title("One round at a time")
        l = fn("three2.o", "sum")
        b = at(l, "movsxd")
        a = asm(l[b:b + 5], 22, O2 + "  # the loop only")
        vals = [3, 1, 4, 2]
        arr = VGroup(*[VGroup(r := Rectangle(width=1.1, height=0.8, color=YELLOW, fill_color=PANEL, fill_opacity=1), T(str(v), 28).move_to(r)) for v in vals]).arrange(RIGHT, buff=0)
        lab = T("the array (example values)", 18, DIM)
        end = T("end", 20, DIM)
        sm = box("sum", 2.4, 1.2, GREEN, size=22, sub=" ", subsize=30)
        fit(stack(a, VGroup(arr, sm).arrange(RIGHT, buff=2.2), buff=1.3), bottom=-1.7)
        lab.next_to(arr, UP, buff=0.15)
        end.next_to(arr, RIGHT, buff=0.35)
        sm[1][0].move_to([sm.get_x(), sm.get_top()[1] - 0.3, 0])
        sm[1].remove(sm[1][1])

        def tot(v):
            return T(str(v), 32, GREEN, weight="BOLD").move_to([sm.get_x(), sm.get_y() - 0.2, 0])

        def ptr(i):
            x = arr[i].get_x() if i < 4 else end.get_x()
            g = VGroup(Line([x, arr.get_bottom()[1] - 0.6, 0], [x, arr.get_bottom()[1] - 0.08, 0], color=BLUE, stroke_width=5).add_tip(tip_length=0.18, tip_width=0.18))
            return g.add(T("rdi", 22, BLUE, mono=True).move_to([x, arr.get_bottom()[1] - 0.8, 0]))
        p, v = ptr(0), tot(0)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, [FadeIn(arr), FadeIn(lab), FadeIn(end)], FadeIn(p))
        self.L(2, [Create(h := hl(a.lines[0])), FadeIn(sm), FadeIn(v)], Indicate(arr[0], color=YELLOW))
        self.L(3, Transform(h, hl(a.lines[1])), Transform(p, ptr(1)))
        self.L(4, Transform(h, hl(a.lines[2])), Transform(v, tot(3)))
        self.L(5, Transform(h, hl(VGroup(*a.lines[3:5]))))
        self.L(6, Transform(h, hl(VGroup(*a.lines[0:3]))), [Transform(p, ptr(2)), Transform(v, tot(4))], [Transform(p, ptr(3)), Transform(v, tot(8))])
        self.L(7, [Transform(p, ptr(4)), Transform(v, tot(10))])
        self.L(8, FadeOut(h))
        self.L(9)
        self.L(10)


def ns(prefix):
    k = next(i for i, l in enumerate(OUT) if l.startswith("$ " + prefix))
    return float(re.search(r"([\d.]+) ns per", OUT[k + 1]).group(1))


class Counting(Sec):
    SID = "counting"

    def body(self):
        t = title("Counting and timing", "the sum loop, 1000 numbers, on a small VPS")
        v0, v2 = ns("./bench0"), ns("./bench2")

        def pair(label, x0, x2, unit):
            g = VGroup(T(label, 23, DIM))
            for name, v, col in (("-O0", x0, RED), ("-O2", x2, GREEN)):
                r = Rectangle(width=v / x0 * 7.0, height=0.5, color=col, fill_color=col, fill_opacity=0.6)
                lab = T(name, 22, FG, mono=True)
                r.next_to(lab, RIGHT, buff=0.25)
                g.add(VGroup(lab, r, T(f"{v:g}{unit}", 24, col).next_to(r, RIGHT, buff=0.2)))
            return g.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        a = pair("instructions for each number", 11, 5, "")
        b = pair("time for each number (first run)", v0, v2, " ns")
        fit(stack(a, b, buff=0.7, aligned_edge=LEFT), top=2.0)
        self.add(t)
        self.L(0, FadeIn(a[0]))
        self.L(1, FadeIn(a[1]))
        self.L(2, FadeIn(a[2]))
        self.L(3)
        self.L(4, FadeIn(b[0]), FadeIn(b[1]), FadeIn(b[2]))
        self.L(5, Create(h := hl(b[1], YELLOW)))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)


class Gone(Sec):
    SID = "gone"

    def body(self):
        t = title("Code that isn't there")
        s = c_(src("gone.c", "int triangle", "}"), "gone.c", 22)
        a = asm(fn("gone.o", "triangle"), 25)
        n = chip("0x13ba = 5050", GREEN, 26)
        fit(stack(s, a, n, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, Create(h := hl(VGroup(*s.lines[2:4]))))
        self.L(3, FadeOut(h), FadeIn(a))
        self.L(4)
        self.L(5, Create(h2 := hl(a.lines[1], GREEN)), up(n))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h2))


class Pause(Sec):
    SID = "pause"

    def body(self):
        t = title("Where did the pause go?")
        s = c_(BUSY_C, "gone.c", 24)
        a = asm(fn("gone.o", "busy"), 25)
        n = chip("the right result: yes.   a certain time: no.", YELLOW, 25)
        fit(stack(s, a, n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, Create(h := hl(VGroup(*s.lines[1:3]))))
        self.L(3, FadeIn(a))
        self.L(4, Transform(h, hl(VGroup(*s.lines[1:3]), RED)))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8, up(n))
        self.L(9)
        self.L(10)
        self.L(11, Indicate(a, color=GREEN, scale_factor=1.04))


class Method(Sec):
    SID = "method"

    def body(self):
        t = title("Reading a bigger function")
        g = stack(*[box(s, 10.0, 0.75, c, size=25) for s, c in (
            ("start with a question", YELLOW),
            ("jumps that go backwards: the loops", BLUE),
            ("calls: the other functions", BLUE),
            ("rdi: where does the first argument go?", BLUE),
            ("brackets: what comes from memory?", BLUE))], buff=0.25)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1)
        for i in range(5):
            self.L(i + 2, up(g[i]))
        self.L(7)
        self.L(8)


class Alias(Sec):
    SID = "alias"

    def body(self):
        t = title("Why is it fetched twice?")
        s = c_(src("alias.c", "void bump(", "}"), "alias.c", 24)
        a = asm(fn("alias.o", "bump"), 25)
        fit(stack(s, a, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, FadeIn(a))
        self.L(3, Create(hl(a.lines[1], BLUE)))
        self.L(4, Create(h := hl(a.lines[3], YELLOW)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, Indicate(h, color=RED))


class Restrict(Sec):
    SID = "restrict"

    def body(self):
        t = title("What if they are the same place?")
        x, st = chip("x", BLUE, 28), chip("step", PURPLE, 28)
        m = box("one place in memory", 4.6, 1.0, YELLOW, size=24)
        top = VGroup(stack(x, st, buff=0.35), m).arrange(RIGHT, buff=2.0)
        s = c_(src("alias.c", "void bump_r(", "}"), "alias.c", 20)
        a = asm(fn("alias.o", "bump_r"), 22)
        fit(stack(top, s, a, buff=0.4))
        l1 = Line(x.get_right(), m.get_left() + UP * 0.2, color=BLUE, stroke_width=4, buff=0.1).add_tip(tip_length=0.18, tip_width=0.18)
        l2 = Line(st.get_right(), m.get_left() + DOWN * 0.2, color=PURPLE, stroke_width=4, buff=0.1).add_tip(tip_length=0.18, tip_width=0.18)
        self.add(t)
        self.L(0, [FadeIn(x), FadeIn(st), FadeIn(m)], [Create(l1), Create(l2)])
        self.L(1, Indicate(m, color=RED))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(s))
        self.L(6, Create(h := hl(s.lines[0])))
        self.L(7, FadeOut(h), FadeIn(a))
        self.L(8, Create(hl(a.lines[1], GREEN)))
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("registers: the trays      [ ]: the shelf", BLUE),
            ("compare + jump: a decision      jump back: a loop", YELLOW),
            ("read the optimised version", GREEN),
            ("missing code: it wasn't needed", RED))], buff=0.25)
        n = T("Next: tools 10, reproducible builds", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
