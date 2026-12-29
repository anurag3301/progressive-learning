"""tools01 scenes. Terminal text is copied from real runs of demo/run.sh on a small VPS (Ubuntu
24.04, g++ 13.3, gdb 15.1). GDB sessions ran with -batch and are shown with (gdb) prompts added;
panels say "shortened" where lines or line ends are left out. Addresses differ per run (ASLR)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, Indicate, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, gdb 15.1)"
GDB = "gdb session  (prompts added, shortened)"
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


def hide(panel, start=0):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def lines(panel, a, b, color=YELLOW):
    """Outline lines a..b-1 of a panel."""
    return hl(VGroup(*panel.lines[a:b]), color)


def recap(self, items, nxt):
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.22)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.35))
    self.add(title("What to remember"))
    return g, n


def intro(self, num, name, *body, size=56):
    kick = T(f"SYSTEMS PROGRAMMING  ·  TOOLS  ·  {num}", 20, BLUE, weight="BOLD")
    big = T(name, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, *body, buff=0.5), top=3.3)
    return [FadeIn(kick), Write(big, run_time=1.2), FadeIn(bar)]


class Intro(Sec):
    SID = "intro"

    def body(self):
        crash = term(["$ stdbuf -oL ./orders", "Segmentation fault (core dumped)"], 26, head="shortened")
        tp = row(chip("why did it crash?", RED, 24), chip("who changed my number?", YELLOW, 24))
        first = intro(self, "01", "Asking a program what happened", crash, tp, size=48)
        hide(crash)
        self.L(0, first)
        self.L(1, FadeIn(crash), show(crash, 0, 2))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(tp[0]))
        self.L(6, up(tp[1]))
        self.L(7)
        self.L(8)


ORDERS = ["std::vector<Order> orders = {",
          '    {"ada",   {3, 1},       "leave at door"},',
          '    {"linus", {7, 7, 2, 9}, "ring twice"},',
          '    {"grace", {5},          nullptr},',
          "};"]


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("A shop with three orders")
        c = code(ORDERS, 24, head="demo/orders.cpp  (excerpt)")
        s = row(chip("count the orders", BLUE, 24), chip("print how long each note is", GREEN, 24), buff=0.9)
        n = chip("two bugs", RED, 24)
        fit(stack(c, s, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := lines(c, 1, 4)))
        self.L(2, Transform(h, hl(c.lines[2])))
        self.L(3, FadeOut(h), up(s[0]))
        self.L(4, up(s[1]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Symptoms(Sec):
    SID = "symptoms"

    def body(self):
        t = title("Two problems")
        p = term(["$ stdbuf -oL ./orders", "orders counted: 4 (expected 3)", "ada: note has 13 chars",
                  "linus: note has 10 chars", "Segmentation fault (core dumped)"], 25, head=ENV + "  # shortened")
        a = chip("quiet: a wrong number", YELLOW, 24)
        b = chip("loud: a crash", RED, 24)
        fit(stack(p, row(b, a, buff=0.9), buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 0))
        self.L(1, show(p, 1))
        self.L(2, Create(h := hl(p.lines[1])))
        self.L(3, show(p, 2, 4))
        self.L(4, show(p, 4))
        self.L(5, FadeOut(h))
        self.L(6, up(b))
        self.L(7, up(a))
        self.L(8, Indicate(b, color=RED))
        self.L(9, Create(hl(p.lines[4])))


class Snapshot(Sec):
    SID = "snapshot"

    def body(self):
        t = title("A core file is a photo of the crash")
        prog = box("the program", 3.4, 1.5, RED, size=26, sub="crashed", subsize=18)
        core = box("core", 3.4, 1.5, GREEN, size=30, sub="its memory at that moment", subsize=17)
        r = row(prog, core, buff=2.6)
        p = term(["$ ulimit -c", "0", "$ ulimit -c unlimited"], 23, head=ENV)
        f = chip("Ubuntu: apport keeps it in /var/lib/apport/coredump", BLUE, 22)
        fit(stack(r, p, f, buff=0.45))
        a = arrow(prog, core, how="right")
        hide(p)
        self.add(t)
        self.L(0, FadeIn(prog))
        self.L(1, GrowArrow(a), FadeIn(core))
        self.L(2, Indicate(core, color=GREEN))
        self.L(3, prog.animate.set_opacity(0.3))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(p), show(p, 0, 2))
        self.L(7, show(p, 2), Create(h := hl(p.lines[2], GREEN)))
        self.L(8, FadeOut(h))
        self.L(9, up(f))
        self.L(10)


class Build(Sec):
    SID = "build"

    def body(self):
        t = title("Leave a map: -g")
        m = box("machine code", 4.0, 1.3, BLUE, size=26, sub="numbers for the CPU", subsize=17)
        g = box("the map", 4.0, 1.3, YELLOW, size=26, sub="added by -g", subsize=17)
        s = box("your source", 4.0, 1.3, GREEN, size=26, sub="lines and names", subsize=17)
        r = row(m, g, s, buff=0.5)
        c = term(["$ g++ -g -O0 -Wall orders.cpp -o orders"], 26, head=ENV)
        n = chip("same code, plus a map", GREEN, 24)
        fit(stack(r, c, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(m))
        self.L(2, FadeIn(s))
        self.L(3, FadeIn(g))
        self.L(4, FadeIn(c))
        self.L(5, Indicate(g, color=YELLOW))
        self.L(6, Indicate(s, color=GREEN))
        self.L(7, up(n))
        self.L(8)


class Bt(Sec):
    SID = "bt"

    def body(self):
        t = title("How did we get here?")
        p = term(["$ gdb ./orders core", "(gdb) bt", "#0  __strlen_avx2_rtm () ...",
                  "#1  0x000062f4beb9b56e in note_length (o=...) at orders.cpp:29",
                  "#2  0x000062f4beb9ba61 in main () at orders.cpp:45"], 22, head=GDB)
        b = [box("strlen", 4.0, 0.62, RED, size=22), box("note_length", 4.0, 0.62, YELLOW, size=22),
             box("main", 4.0, 0.62, BLUE, size=22)]
        fit(stack(p, stack(*b, buff=0.3), buff=0.4))
        a = [arrow(b[2], b[1], how="up"), arrow(b[1], b[0], how="up")]
        for x in a:
            x.set_stroke(width=3)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0))
        self.L(2, show(p, 1))
        self.L(3, show(p, 2, 5))
        self.L(4, Create(h := hl(p.lines[4], BLUE)))
        self.L(5, [Transform(h, hl(p.lines[3])), FadeIn(b[2]), FadeIn(b[1]), FadeIn(a[0])])
        self.L(6, [Transform(h, hl(p.lines[2], RED)), FadeIn(b[0]), FadeIn(a[1])])
        self.L(7, Indicate(b[0], color=RED))
        self.L(8, FadeOut(h))
        self.L(9)
        self.L(10, Create(hl(b[1])))


class Frame(Sec):
    SID = "frame"

    def body(self):
        t = title("Step back into our own function")
        p = term(["(gdb) frame 1", "29      return std::strlen(o.note);", "(gdb) info args",
                  'o = ... {customer = "grace",', "    items = std::vector of length 1, capacity 1 = {5},", "    note = 0x0}"],
                 24, head=GDB)
        n = chip("bug 1: Grace has no note", RED, 26)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 0))
        self.L(3, show(p, 1))
        self.L(4, Create(h := hl(p.lines[1])))
        self.L(5, FadeOut(h), show(p, 2))
        self.L(6, show(p, 3, 6), Create(h := hl(p.lines[3], GREEN)))
        self.L(7, Transform(h, hl(p.lines[5], RED)))
        self.L(8)
        self.L(9)
        self.L(10, up(n))


class Stl(Sec):
    SID = "stl"

    def body(self):
        t = title("Look around in main")
        p = term(["(gdb) up", "#2  ... in main () at orders.cpp:45", "(gdb) p orders[0]",
                  '$5 = {customer = "ada", items = ... {3, 1}, note = ... "leave at door"}', "(gdb) p spent",
                  '$6 = std::map with 3 elements = {["ada"] = 4, ["grace"] = 5, ["linus"] = 25}'], 23, head=GDB)
        n = chip("GDB shows a map as names and numbers", PURPLE, 24)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0, 2))
        self.L(2)
        self.L(3, show(p, 2, 4), Create(h := hl(p.lines[3], GREEN)))
        self.L(4, FadeOut(h), show(p, 4, 6))
        self.L(5, Create(h := hl(p.lines[5], PURPLE)))
        self.L(6)
        self.L(7, up(n))
        self.L(8, FadeOut(h))


class Breakpoints(Sec):
    SID = "breakpoints"

    def body(self):
        t = title("Stop signs: breakpoints")
        p = term(["$ gdb ./orders", "(gdb) break count", "(gdb) run", "Breakpoint 1, count (o=...) at orders.cpp:23",
                  "23      g_stats.orders++;", "(gdb) p o.customer", '$1 = "ada"'], 23, head=GDB)
        fit(p)
        hide(p)
        q = T("counted 4, expected 3", 32, YELLOW)
        self.add(t)
        self.L(0, FadeIn(q))
        self.L(1)
        self.L(2, FadeOut(q), [FadeIn(p), show(p, 0)])
        self.L(3, show(p, 1))
        self.L(4, Create(h := hl(p.lines[1], RED)))
        self.L(5, FadeOut(h), show(p, 2))
        self.L(6, show(p, 3, 5))
        self.L(7)
        self.L(8, show(p, 5, 7))


class Stepping(Sec):
    SID = "stepping"

    def body(self):
        t = title("Walking line by line")
        p = term(["(gdb) next", "24      std::size_t n = o.items.size();", "(gdb) next",
                  "25      g_stats.by_size[n]++;", "(gdb) p n", "$3 = 2"], 23, head=GDB)
        k = row(*[box(a, 3.0, 0.9, c, size=24, sub=b, subsize=16) for a, b, c in (
            ("next", "run one line", GREEN), ("step", "go inside a call", BLUE),
            ("finish", "back to the caller", PURPLE), ("continue", "to the next stop", YELLOW))], buff=0.25)
        fit(stack(p, k, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, up(k[0]))
        self.L(2, show(p, 0, 2), show(p, 2, 4))
        self.L(3, show(p, 4, 6))
        self.L(4, up(k[1]))
        self.L(5, up(k[2]))
        self.L(6, up(k[3]))
        self.L(7)
        self.L(8)
        self.L(9)


class WatchIdea(Sec):
    SID = "watch_idea"

    def body(self):
        t = title("Guard the number, not the road")
        q = T("which line is wrong?", 28, DIM)
        v = box("order count", 4.0, 1.4, YELLOW, size=28, sub="this number is wrong", subsize=18)
        k = row(box("breakpoint", 5.2, 1.1, BLUE, size=26, sub="stops at a place", subsize=18),
                box("watchpoint", 5.2, 1.1, GREEN, size=26, sub="stops at a change", subsize=18), buff=0.8)
        n = chip("the processor does the watching: full speed", PURPLE, 23)
        fit(stack(q, v, k, n, buff=0.42))
        b = chip("bell", GREEN, 22).next_to(v, RIGHT, buff=0.3)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(q))
        self.L(2, FadeIn(v))
        self.L(3, FadeOut(q))
        self.L(4, FadeIn(b))
        self.L(5, Indicate(b, color=YELLOW))
        self.L(6, up(k[1]))
        self.L(7, up(k[0]))
        self.L(8, up(n))
        self.L(9)


class WatchRun(Sec):
    SID = "watch_run"

    def body(self):
        t = title("Who touches the order count?")
        p = term(["(gdb) watch g_stats.orders", "Hardware watchpoint 2: g_stats.orders",
                  "Old value = 0    New value = 1     orders.cpp:24",
                  "Old value = 1    New value = 2     orders.cpp:24",
                  "Old value = 2    New value = 3     orders.cpp:26"], 23,
                 head="gdb session  (shortened: one line per continue)")
        c = code(["23      g_stats.orders++;", "24      std::size_t n = o.items.size();",
                  "25      g_stats.by_size[n]++;", "26  }"], 23, head="demo/orders.cpp, count()  (line numbers added)",
                 language="text")
        fit(stack(p, c, buff=0.4))
        w = T("Linus", 22, YELLOW).next_to(p.lines[3], RIGHT, buff=0.6)
        w2 = T("still Linus", 22, RED).next_to(p.lines[4], RIGHT, buff=0.6)
        w0 = T("Ada", 22, GREEN).next_to(p.lines[2], RIGHT, buff=0.6)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 0, 2))
        self.L(1, show(p, 2))
        self.L(2, FadeIn(w0))
        self.L(3, [show(p, 3), FadeIn(w)])
        self.L(4, show(p, 4))
        self.L(5)
        self.L(6, [FadeIn(w2), FadeIn(c)], Create(h := hl(c.lines[3])))
        self.L(7, Transform(h, hl(c.lines[2], RED)))
        self.L(8)
        self.L(9)
        self.L(10)


class WatchMem(Sec):
    SID = "watch_mem"

    def body(self):
        t = title("One step past the end")
        c = code(["struct Stats {", "    int by_size[4];", "    int orders;", "};"], 23,
                 head="demo/orders.cpp  (comments removed)")
        v = cells(["", "", "", ""], w=1.7, h=1.0, color=BLUE)
        o = cells(["count"], w=2.0, h=1.0, color=YELLOW, size=24)
        r = row(v, o, buff=0)
        lab = VGroup(*[T(f"box {i}", 20, DIM).next_to(v[i], DOWN, buff=0.15) for i in range(4)])
        pic = VGroup(r, lab)
        n = chip("bug 2: there is no box 4", RED, 26)
        fit(stack(c, pic, n, buff=0.8))
        li = T("Linus: 4 items", 22, RED).next_to(o, UP, buff=0.2)
        x = T("box 4?", 20, RED).next_to(o, DOWN, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, [FadeIn(v), FadeIn(lab)])
        self.L(2, FadeIn(o))
        self.L(3, FadeIn(li))
        self.L(4, FadeIn(x))
        self.L(5, Indicate(lab[3], color=YELLOW))
        self.L(6)
        self.L(7, o[0][0].animate.set_stroke(RED, 6))
        self.L(8)
        self.L(9, up(n))
        self.L(10)


class Conditional(Sec):
    SID = "conditional"

    def body(self):
        t = title("Only stop when it's interesting")
        p = term(["(gdb) break orders.cpp:25 if n == 4", "(gdb) continue",
                  "Breakpoint 2, count (o=...) at orders.cpp:25", "(gdb) p n", "$4 = 4", "(gdb) p o.customer", '$5 = "linus"'],
                 24, head=GDB)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 0), Create(h := hl(p.lines[0])))
        self.L(3, FadeOut(h), show(p, 1))
        self.L(4, show(p, 2, 5))
        self.L(5, show(p, 5, 7))
        self.L(6, Create(hl(p.lines[0])))
        self.L(7)
        self.L(8)


class Optimized(Sec):
    SID = "optimized"

    def body(self):
        t = title("Where did my variable go?")
        p = term(["$ g++ -g -O2 -Wall orders.cpp -o orders_o2", "(gdb) break count", "(gdb) run", "(gdb) p n",
                  "$1 = <optimized out>"], 24, head=GDB)
        k = row(*[box(a, 3.8, 1.0, c, size=26, sub=b, subsize=17) for a, b, c in (
            ("-O0", "everything stays visible", GREEN), ("-Og", "made for debugging", BLUE))], buff=0.7)
        fit(stack(p, k, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0, 4), show(p, 4), Create(hl(p.lines[4], RED)))
        self.L(2)
        self.L(3, Create(h := hl(p.lines[0])))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7, up(k[0]))
        self.L(8, up(k[1]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, (("it crashed: open the core, type bt", RED), ("pick a frame, print what you see", BLUE),
                            ("you know the place: breakpoint", PURPLE), ("you know the value: watchpoint", GREEN),
                            ("always build with -g", YELLOW)), "Next: tools 02, perf and flame graphs")
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
