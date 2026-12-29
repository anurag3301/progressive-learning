"""cpp13 scenes. Terminal text is copied from demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, g++ 13.3, clang 18.1.3, x86-64). Shortened or re-wrapped panels say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, RoundedRectangle, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def cross(m, color=RED):
    return Line(m.get_corner(UP + LEFT), m.get_corner(DOWN + RIGHT), color=color, stroke_width=6)


def intro_card(n, big, size=56):
    kick = T(f"SYSTEMS PROGRAMMING  ·  C++  ·  {n}", 20, BLUE, weight="BOLD")
    name = T(big, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    return kick, name, bar


def recap(sec, lines, nxt):
    """One line per sentence from sentence 1 on; the last sentence shows the next video."""
    cols = [BLUE, YELLOW, RED, GREEN, PURPLE]
    rows = stack(*[T(s, 28, c) for s, c in zip(lines, cols)], buff=0.42, aligned_edge=LEFT)
    n = chip(nxt, BLUE, 24)
    fit(stack(rows, n, buff=0.6))
    return rows, n


GOOD = ["0", "1000000000", "2000000000", "-1294967296"]
MORE = ["-294967296", "705032704", "1705032704", "-1589934592"]
LOOP = ["for (int i = 0; i < 4; ++i)", "    std::cout << i * 1000000000 << '\\n';"]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card(13, "Undefined behaviour")
        c = code(LOOP, 22, head="demo/loop.cpp (excerpt)")
        a, b = chip("optimizer off: 4 lines", GREEN, 24), chip("optimizer on: never stops", RED, 24)
        fit(stack(kick, big, bar, c, row(a, b, buff=0.6), buff=0.45), top=3.4)
        self.L(0, FadeIn(c))
        self.L(1, up(a))
        self.L(2)
        self.L(3, up(b))
        self.L(4)
        self.L(5, Create(hl(c.lines[1], RED)))
        self.L(6, [FadeIn(kick), Write(big, run_time=1.4)], GrowFromEdge(bar, LEFT))
        self.L(7)


class Promise(Sec):
    SID = "promise"

    def body(self):
        t = title("Directions for a friend")
        rv = Rectangle(width=1.5, height=4.9, stroke_width=0, fill_color=PANEL, fill_opacity=1).move_to([-2.2, 0, 0])
        rh = Rectangle(width=8.4, height=1.5, stroke_width=0, fill_color=PANEL, fill_opacity=1).move_to([-2.2, 0.5, 0])

        def car(s, w, c):
            r = RoundedRectangle(width=w, height=0.7, corner_radius=0.15, color=c, fill_color=c, fill_opacity=0.35)
            return VGroup(r, T(s, 19).move_to(r))
        f = car("friend", 1.2, BLUE).move_to([-2.2, -2.0, 0])
        tr = car("truck", 1.9, RED).move_to([-5.3, 0.5, 0])
        say = chip("nothing comes from the left", YELLOW, 21).move_to([4.6, 1.6, 0])
        y = T("you: the promise", 25, YELLOW).move_to([4.6, 0.3, 0])
        d = T("compiler: the driver", 25, BLUE).move_to([4.6, -0.5, 0])
        self.add(t)
        self.L(0, [FadeIn(rv), FadeIn(rh)], FadeIn(f))
        self.L(1, up(say))
        self.L(2, f.animate.shift(UP * 0.45))
        self.L(3)
        self.L(4, FadeIn(tr, shift=RIGHT * 0.6))
        self.L(5)
        self.L(6, say[0].animate.set_stroke(RED))
        self.L(7, up(y), up(d))
        self.L(8)


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("A deal with the compiler")
        p = stack(chip("my numbers fit their type", YELLOW, 25), chip("I stay inside my arrays", YELLOW, 25), buff=0.3)
        you, cc = box("you", 3.2, 1.0, YELLOW, size=26, sub="promise"), box("compiler", 3.2, 1.0, BLUE, size=26, sub="doesn't check")
        deal = row(you, cc, buff=2.6)
        n = T("broken promise: no rules at all", 30, RED)
        fit(stack(p, deal, n, buff=0.7))
        a = arrow(you, cc, YELLOW, how="right")
        self.add(t)
        self.L(0, up(p[0]))
        self.L(1, up(p[1]))
        self.L(2)
        self.L(3)
        self.L(4, [FadeIn(you), FadeIn(cc)], GrowArrow(a))
        self.L(5, up(n))
        self.L(6)
        self.L(7, Indicate(n, color=RED))


class LoopCode(Sec):
    SID = "loop_code"

    def body(self):
        t = title("Where is the broken promise?")
        c = code(LOOP, 24, head="demo/loop.cpp (excerpt)")
        v = row(*[box(s, 2.7, 1.0, col, size=21, sub=f"i = {i}", subsize=17) for i, (s, col) in
                  enumerate((("0", GREEN), ("1 billion", GREEN), ("2 billion", GREEN), ("3 billion", RED)))], buff=0.3)
        m = T("an int holds up to 2147483647", 25, YELLOW)
        fit(stack(c, m, v, buff=0.65))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, FadeOut(h), up(m))
        self.L(3, FadeIn(v[0]), FadeIn(v[1]), FadeIn(v[2]))
        self.L(4, FadeIn(v[3]))
        self.L(5, Indicate(v[3], color=RED))
        self.L(6)
        self.L(7)
        self.L(8)


class LoopRun(Sec):
    SID = "loop_run"

    def body(self):
        t = title("Same file, two results")
        a = term(["$ g++ -O0 loop.cpp -o loop && ./loop"] + GOOD, 21, head="optimizer off")
        b = term(["$ timeout 1 ./loop | head -8"] + GOOD + MORE, 21, head="optimizer on: -O2")
        fit(row(a, b, buff=0.6, aligned_edge=UP))
        n = chip("i < 4  ...  forever?", RED, 25).next_to(a, DOWN, buff=0.7)
        hide(a)
        hide(b)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, show(a, 1, 5), Create(hl(a.lines[4], YELLOW)))
        self.L(2, FadeIn(b))
        self.L(3, show(b, 1, 5))
        self.L(4, show(b, 5, 9))
        self.L(5, Create(hl(VGroup(*b.lines[5:9]), RED)))
        self.L(6)
        self.L(7, up(n))


class LoopWhy(Sec):
    SID = "loop_why"

    def body(self):
        t = title("How the compiler sees it")
        s = [box("multiply i by a billion each time", 8.2, 0.75, DIM, size=23),
             box("keep one number, add a billion", 8.2, 0.75, BLUE, size=23),
             box("stop when it reaches 4 billion", 8.2, 0.75, YELLOW, size=23),
             box("an int never gets that far", 8.2, 0.75, RED, size=23)]
        c = code(["    addl    $1000000000, %ebx", "    jmp     .L4"], 22, head="g++ -O2 -S loop.cpp  (shortened)", language="gas")
        fit(stack(*s, c, buff=0.3))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s[0]))
        self.L(2, up(s[1]))
        self.L(3, Create(x := cross(s[0], DIM)))
        self.L(4, up(s[2]))
        self.L(5)
        self.L(6, up(s[3]))
        self.L(7, Create(cross(s[2])))
        self.L(8, FadeIn(c), Create(hl(c.lines[1], RED)))
        self.L(9)


class LoopOther(Sec):
    SID = "loop_other"

    def body(self):
        t = title("Which compiler is right?")
        a = term(["$ clang++ -O2 loop.cpp -o loop && ./loop"] + GOOD, 21, head="bash  (small VPS: Ubuntu 24.04, clang 18.1)")
        g, c = box("G++", 3.4, 1.1, RED, size=26, sub="never stops"), box("Clang", 3.4, 1.1, GREEN, size=26, sub="4 lines")
        r = row(g, c, buff=0.9)
        n = chip("both are allowed", YELLOW, 27)
        fit(stack(a, r, n, buff=0.45))
        hide(a)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, show(a, 1, 5))
        self.L(3, [FadeIn(g), FadeIn(c)])
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, Indicate(n, color=YELLOW))


CHECK = ["bool will_overflow(int x) {", "    return x + 1 < x;", "}"]


class Check(Sec):
    SID = "check"

    def body(self):
        t = title("A guard against big numbers")
        c = code(CHECK, 25, head="demo/check.cpp (excerpt)")
        p = term(["$ g++ -O2 check.cpp -o check && ./check", "will_overflow(INT_MAX) = 0"], 22, head=ENV)
        fit(stack(c, p, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, Create(h := hl(c.lines[1])))
        self.L(4, FadeOut(h), FadeIn(p))
        self.L(5, show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(6)


class CheckWhy(Sec):
    SID = "check_why"

    def body(self):
        t = title("The guard that was deleted")
        c = code(CHECK, 24, head="demo/check.cpp (excerpt)")
        n = chip("no overflow, so x + 1 is always larger", YELLOW, 24)
        a = code(["<will_overflow(int)>:", "    xor    %eax,%eax", "    ret"], 23, head="after g++ -O2  (objdump, shortened)", language="gas")
        fit(stack(c, n, a, buff=0.5))
        self.add(t, c)
        self.L(0)
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, up(n))
        self.L(3)
        self.L(4, FadeIn(a))
        self.L(5, Create(hl(VGroup(*a.lines[1:3]), RED)))
        self.L(6, Transform(h, hl(c.lines[1], RED)))
        self.L(7)


class NullCheck(Sec):
    SID = "nullcheck"

    def body(self):
        t = title("Read first, check later")
        c = code(["int read_or_default(int* p) {", "    int v = *p;", "    if (p == nullptr)", "        return -1;", "    return v;", "}"],
                 23, head="demo/nullcheck.cpp (excerpt)")
        a = code(["<read_or_default(int*)>:", "    mov    (%rdi),%eax", "    ret"], 22, head="after g++ -O2  (objdump, shortened)", language="gas")
        fit(stack(c, a, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, Create(h2 := hl(c.lines[2], BLUE)))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[1], RED)))
        self.L(5)
        self.L(6, FadeOut(h2), VGroup(*c.lines[2:4]).animate.set_opacity(0.25))
        self.L(7, FadeIn(a))


class Kernel(Sec):
    SID = "kernel"

    def body(self):
        t = title("It happened in the Linux kernel")
        s = row(box("use the pointer", 3.7, 1.0, YELLOW, size=23), box("check for null", 3.7, 1.0, BLUE, size=23),
                box("carry on", 3.7, 1.0, GREEN, size=23), buff=0.6)
        k = code(["KBUILD_CFLAGS += -fno-delete-null-pointer-checks"], 22, head="linux v6.8 Makefile (excerpt)", language="make")
        n = chip("check first, read second", GREEN, 27)
        y = T("2009, a network driver", 27, DIM)
        fit(stack(y, s, k, n, buff=0.6))
        a = [arrow(s[0], s[1], how="right"), arrow(s[1], s[2], how="right")]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(y))
        self.L(2, [FadeIn(s[0]), FadeIn(s[1]), FadeIn(s[2])], [GrowArrow(a[0]), GrowArrow(a[1])])
        self.L(3, Create(cross(s[1])))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(k))
        self.L(7, up(n))


BOUNDS = ["bool exists(int v) {", "    for (int i = 0; i <= 4; ++i)", "        if (table[i] == v)",
          "            return true;", "    return false;", "}"]


def table():
    g = row(*[box(str(v), 1.0, 0.8, BLUE, size=25) for v in (1, 2, 3, 4)], buff=0)
    q = box("?", 1.0, 0.8, RED, size=25).next_to(g, RIGHT, buff=0)
    return VGroup(*g, q)


class Bounds(Sec):
    SID = "bounds"

    def body(self):
        t = title("Is 42 in the table?")
        tb = table()
        c = code(BOUNDS, 21, head="demo/bounds.cpp (excerpt)")
        off = term(["$ g++ -O0 bounds.cpp -o bounds && ./bounds", "exists(42) = 0"], 18, head="optimizer off")
        on = term(["$ g++ -O2 bounds.cpp -o bounds && ./bounds", "exists(42) = 1"], 18, head="optimizer on")
        r = row(c, stack(off, on, buff=0.4), buff=0.5)
        fit(stack(tb, r, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(VGroup(*tb[:4])))
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[1])))
        self.L(4, FadeIn(tb[4]))
        self.L(5, FadeOut(h))
        self.L(6, FadeIn(off))
        self.L(7, FadeIn(on))
        self.L(8, Create(hl(on.lines[1], RED)))
        self.L(9, Indicate(VGroup(*tb[:4]), color=BLUE))


class BoundsWhy(Sec):
    SID = "bounds_why"

    def body(self):
        t = title("Very logical, completely wrong")
        tb = table()
        y = chip("found: yes", GREEN, 25)
        n = chip("not found: look at place five", RED, 25)
        ch = row(y, n, buff=0.8)
        a = code(["<exists(int)>:", "    mov    $0x1,%eax", "    ret"], 23, head="after g++ -O2  (objdump, shortened)", language="gas")
        fit(stack(tb, ch, a, buff=0.6))
        tb[4].set_opacity(0)
        fifth = box("?", 1.0, 0.8, RED, size=25).move_to(tb[4])
        self.add(t, VGroup(*tb[:4]))
        p = hl(tb[0], YELLOW, buff=0.03)
        self.L(0)
        self.L(1, Create(p), *[p.animate(run_time=0.4).move_to(tb[i]) for i in (1, 2, 3)])
        self.L(2, up(y))
        self.L(3, up(n), FadeIn(fifth))
        self.L(4)
        self.L(5, Create(cross(n)))
        self.L(6, Indicate(y, color=GREEN))
        self.L(7, FadeIn(a), Create(hl(a.lines[1], RED)))
        self.L(8)


class Ubsan(Sec):
    SID = "ubsan"

    def body(self):
        t = title("Let the compiler check")
        a = term(["$ g++ -O2 -fsanitize=undefined loop.cpp -o loop && ./loop",
                  "loop.cpp:6:40: runtime error: signed integer overflow:",
                  "  3 * 1000000000 cannot be represented in type 'int'"], 21, head=ENV + "  # re-wrapped, shortened")
        b = term(["$ g++ -O2 -fsanitize=undefined bounds.cpp -o bounds && ./bounds",
                  "bounds.cpp:8:20: runtime error: index 4 out of bounds", "  for type 'int [4]'"], 21,
                 head=ENV + "  # re-wrapped, shortened")
        f = chip("-fsanitize=undefined", GREEN, 27)
        fit(stack(f, a, b, buff=0.45))
        hide(a)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(f))
        self.L(3, FadeIn(a))
        self.L(4, show(a, 1, 3))
        self.L(5, Create(h := hl(a.lines[2], RED)))
        self.L(6, Transform(h, hl(VGroup(*a.lines[1][:15]))))
        self.L(7, FadeOut(h), FadeIn(b))
        self.L(8)
        self.L(9)


class UbsanUse(Sec):
    SID = "ubsan_use"

    def body(self):
        t = title("A tool for your tests")
        r = row(box("your tests", 4.0, 1.1, GREEN, size=25, sub="sanitizer on"), box("what you ship", 4.0, 1.1, BLUE, size=25, sub="sanitizer off"), buff=1.0)
        p = term(["$ ./check; echo \"exit status $?\"", "check.cpp:6:14: runtime error: signed integer overflow:",
                  "  2147483647 + 1 cannot be represented in type 'int'", "exit status 1"], 20,
                 head="built with -fsanitize=undefined -fno-sanitize-recover=all  # re-wrapped")
        n = chip("it only sees code that runs", YELLOW, 25)
        fit(stack(r, p, n, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(r[1]))
        self.L(1, FadeIn(r[0]))
        self.L(2)
        self.L(3, FadeIn(p), Create(hl(p.lines[3], RED)))
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7)


class Fixes(Sec):
    SID = "fixes"

    def body(self):
        t = title("Ask first, then add")
        c = code(["bool will_overflow_cmp(int x) { return x == INT_MAX; }", " ", "bool will_overflow_builtin(int x) {", "    int r;",
                  "    return __builtin_add_overflow(x, 1, &r);", "}"], 21, head="demo/fixed.cpp (excerpt)")
        p = term(["$ g++ -O2 -Wall fixed.cpp -o fixed && ./fixed", "cmp=1 builtin=1 unsigned=1"], 21, head=SHORT)
        fit(stack(c, p, buff=0.6))
        hide(c, 2)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[0], GREEN)))
        self.L(4)
        self.L(5, show(c, 2, 6), Transform(h, hl(c.lines[4], GREEN)))
        self.L(6, FadeOut(h), [FadeIn(p), show(p, 1)])
        self.L(7, Create(hl(p.lines[1][:15], GREEN)))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        r, n = recap(self, ["undefined behaviour: a silent promise", "the compiler believes you",
                            "broken promise: anything can happen", "check first, then do it",
                            "test with -fsanitize=undefined"], "next: new, delete and allocators")
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, FadeIn(r[i], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7, up(n))
