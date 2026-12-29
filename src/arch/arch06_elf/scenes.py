"""arch06 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
gcc 13.3, binutils 2.42); code panels are excerpts of the demo files. The flat-pack box is a picture."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3)"
TOP, BOT = 2.5, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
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


def lines(panel, a, b):
    return VGroup(*panel.lines[a:b])


def pack(x=0.0, y=0.0, w=5.0, h=3.4):
    """The flat-pack box: .label on top, .parts in the middle, .lists at the bottom."""
    fr = box("", w, h, BLUE).move_to([x, y, 0])
    lab = box("label", w - 0.6, 0.6, YELLOW, size=20).move_to([x, y + h / 2 - 0.5, 0])
    parts = VGroup(*[box(s, (w - 1.0) / 3, 0.9, DIM, size=18) for s in ("code", "data", "strings")])
    parts.arrange(RIGHT, buff=0.2).move_to([x, y + 0.1, 0])
    lists = VGroup(box("list 1", (w - 0.8) / 2, 0.6, PURPLE, size=20), box("list 2", (w - 0.8) / 2, 0.6, GREEN, size=20))
    lists.arrange(RIGHT, buff=0.2).move_to([x, y - h / 2 + 0.5, 0])
    g = VGroup(fr, lab, parts, lists)
    g.label, g.parts, g.lists = lab, parts, lists
    return g


# ---------------------------------------------------------------- scenes
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE & OS  ·  06", 20, BLUE, weight="BOLD")
        big = T("What's inside a program?", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b, c = box("prog.c", 2.8, 1.1, DIM, size=26), box("prog", 2.8, 1.1, BLUE, size=30), box("it runs", 2.8, 1.1, GREEN, size=26)
        r = row(a, b, c, buff=1.3)
        e = chip("the ELF format", YELLOW, 28)
        fit(stack(kick, big, bar, r, e, buff=0.55), top=3.3)
        a1, a2 = arrow(a, b, how="right"), arrow(b, c, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(b), GrowArrow(a1)])
        self.L(1, FadeIn(c), GrowArrow(a2))
        self.L(2, GrowFromEdge(bar, LEFT))
        self.L(3, Create(hl(b)))
        for k in range(4, 9):
            self.L(k)
        self.L(9, up(e))


class Box(Sec):
    SID = "box"

    def body(self):
        t = title("A wardrobe in a flat box")
        p = pack(-3.2, 0.0, 5.6, 4.0)
        n1 = T("what's in here", 24, YELLOW)
        n2 = T("lots of parts", 24, FG)
        n3 = T("the factory's parts list", 24, PURPLE)
        n4 = T("the sheet for you", 24, GREEN)
        for n, y in ((n1, 1.5), (n2, 0.1), (n3, -1.05), (n4, -1.7)):
            n.move_to([0.5 + n.width / 2, y, 0])
        self.add(t)
        self.L(0, FadeIn(p[0]))
        self.L(1, FadeIn(p.label), FadeIn(n1))
        self.L(2, FadeIn(p.parts), FadeIn(n2))
        self.L(3)
        self.L(4, FadeIn(p.lists[0]), FadeIn(n3))
        self.L(5, FadeIn(p.lists[1], run_time=0.8), FadeIn(n4, run_time=0.8))
        self.L(6)
        self.L(7)
        self.L(8, Indicate(p.label, color=YELLOW), Indicate(p.parts, color=FG), Indicate(p.lists, color=GREEN))
        self.L(9)
        self.L(10)


PROG = ["int counter = 42;",
        "static char scratch[4096];",
        "const char greeting[] = \"hello, ELF\";",
        "",
        "int main(void) {",
        "    counter = add(counter, 1);",
        "    ..."]


class Example(Sec):
    SID = "example"

    def body(self):
        t = title("Our little program")
        c = code(PROG, 23, head="demo/prog.c  (shortened)", language="c")
        o = term(["$ ./prog", "hello, ELF: counter = 43, calls = 1"], 22, head=ENV + "  # shortened")
        fit(stack(c, o, buff=0.35))
        u = box("util.c", 2.6, 1.0, PURPLE, size=24, sub="add() is here", subsize=16)
        u.move_to([5.3, c.lines[5].get_y(), 0])
        ar = Line(c.lines[5].get_right() + RIGHT * 0.2, u.get_left() + LEFT * 0.1, color=PURPLE, stroke_width=4)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4, Transform(h, hl(c.lines[5], PURPLE)))
        self.L(5, FadeIn(u), Create(ar))
        self.L(6)
        self.L(7, FadeOut(h), FadeIn(o))
        self.L(8)
        self.L(9)


HEX = ["7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00",
       "03 00 3e 00 01 00 00 00 50 12 00 00 00 00 00 00",
       "40 00 00 00 00 00 00 00 18 39 00 00 00 00 00 00",
       "00 00 00 00 40 00 38 00 0d 00 40 00 1f 00 1e 00"]


class Label(Sec):
    SID = "label"

    def body(self):
        t = title("The label: the first 64 bytes")
        g = VGroup(*[cells(ln.split(), w=0.72, h=0.62, color=DIM, size=20) for ln in HEX]).arrange(DOWN, buff=0.1)
        g.move_to([0, 0.9, 0])
        cap = T("od -A x -t x1 -N 64 prog   (offsets left out)", 18, DIM, mono=True).move_to([0, -0.75, 0])
        first = g[0]
        ltr = VGroup(*[T(ch, 40, YELLOW, weight="BOLD") for ch in "ELF"]).arrange(RIGHT, buff=0.5).move_to([-1.2, -1.75, 0])
        mk = T("marker", 24, RED).move_to([-4.6, -1.75, 0])
        ok = chip("the name doesn't matter, the label does", GREEN, 22).move_to([3.6, -1.75, 0])
        self.add(t)
        self.L(0, FadeIn(g), FadeIn(cap))
        self.L(1)
        self.L(2)
        self.L(3, first[0][0].animate.set_stroke(RED), FadeIn(mk))
        self.L(4, [first[i][0].animate.set_stroke(YELLOW) for i in (1, 2, 3)], FadeIn(ltr))
        self.L(5)
        self.L(6, up(ok))
        self.L(7)
        self.L(8)


RH = ["$ readelf -h prog",
      "  Machine:                           Advanced Micro Devices X86-64",
      "  Entry point address:               0x1250",
      "  Number of program headers:         13",
      "  Number of section headers:         31"]


class Readelf(Sec):
    SID = "readelf"

    def body(self):
        t = title("readelf translates the label")
        tm = term(RH, 23, head=ENV + "  # shortened")
        qs = row(*[chip(s, c, 24) for s, c in (("what is this?", YELLOW), ("where do I start?", GREEN), ("where are the papers?", PURPLE))], buff=0.4)
        fit(stack(tm, qs, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tm))
        self.L(2, Create(h := hl(tm.lines[1])))
        self.L(3, Transform(h, hl(tm.lines[2], GREEN)))
        self.L(4, Transform(h, hl(lines(tm, 3, 5), PURPLE)))
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7, LaggedStart(*[up(q) for q in qs], lag_ratio=0.8, run_time=2.8))


class TwoLists(Sec):
    SID = "two_lists"

    def body(self):
        t = title("One file, two readers")
        f = box("the file", 3.0, 3.0, BLUE, size=28, sub="the same bytes", subsize=18).move_to([0, 0.1, 0])
        a = box("the linker", 3.2, 1.2, PURPLE, size=26, sub="puts programs together", subsize=16).move_to([-5.1, 1.0, 0])
        b = box("the loader", 3.2, 1.2, GREEN, size=26, sub="starts your program", subsize=16).move_to([5.1, 1.0, 0])
        la = T("sections", 30, PURPLE, weight="BOLD").move_to([-5.1, -0.3, 0])
        lb = T("segments", 30, GREEN, weight="BOLD").move_to([5.1, -0.3, 0])
        na, nb = T("every part by name", 20, DIM).move_to([-5.1, -0.9, 0]), T("what goes where", 20, DIM).move_to([5.1, -0.9, 0])
        a1, a2 = [Line(p, q, color=c, stroke_width=4) for p, q, c in (([-3.4, 1.0, 0], [-1.6, 1.0, 0], PURPLE), ([3.4, 1.0, 0], [1.6, 1.0, 0], GREEN))]
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1)
        self.L(2, FadeIn(a), Create(a1))
        self.L(3, FadeIn(la), FadeIn(na))
        self.L(4, FadeIn(b), Create(a2))
        self.L(5)
        self.L(6, FadeIn(lb), FadeIn(nb))
        self.L(7)
        self.L(8, Indicate(f, color=BLUE))
        self.L(9)


class Sections(Sec):
    SID = "sections"

    def body(self):
        t = title("List one: sections")
        rows = [(".text", "the code", GREEN), (".data", "counter = 42", BLUE),
                (".rodata", "\"hello, ELF\"", PURPLE), (".bss", "the empty array", YELLOW)]
        g = VGroup()
        for n, d, c in rows:
            g.add(row(box(n, 3.0, 0.85, c, size=26), T(d, 26), buff=0.5))
        g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1)
        for k in range(4):
            self.L(k + 2, up(g[k]))
        self.L(6)
        self.L(7)
        self.L(8)


SG = ["$ readelf -l -W prog",
      "  Type    Offset     MemSiz    Flg",
      "  LOAD    0x001000   0x00053d  R E",
      "  LOAD    0x002000   0x000260  R  ",
      "  LOAD    0x002d70   0x0012d8  RW "]


class Segments(Sec):
    SID = "segments"

    def body(self):
        t = title("List two: segments")
        tm = term(SG, 23, head=ENV + "  # shortened: rows and columns left out")
        n = VGroup(row(T("R E", 26, GREEN, mono=True), T("code: run it, don't change it", 26), buff=0.5),
                   row(T("RW ", 26, YELLOW, mono=True), T("data: change it, don't run it", 26), buff=0.5)).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(stack(tm, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tm))
        self.L(2, Create(h := hl(tm.lines[2])))
        self.L(3)
        self.L(4)
        self.L(5, up(n[0]))
        self.L(6, Transform(h, hl(tm.lines[4])), up(n[1]))
        self.L(7)
        self.L(8, FadeOut(h))


class Bss(Sec):
    SID = "bss"

    def body(self):
        t = title("Don't ship a box of air")
        fl, ml = T("in the file", 24, BLUE).move_to([-3.8, 1.9, 0]), T("in memory", 24, GREEN).move_to([3.8, 1.9, 0])
        d1, d2 = box("data", 3.4, 0.8, BLUE).move_to([-3.8, 1.1, 0]), box("data", 3.4, 0.8, BLUE).move_to([3.8, 1.1, 0])
        zeros = cells(["0"] * 6, w=0.56, h=0.6, color=DIM).move_to([-3.8, 0.2, 0])
        note = box("leave space here", 3.4, 0.7, YELLOW, size=22).move_to([-3.8, 0.2, 0])
        room = Rectangle(width=3.4, height=2.4, color=YELLOW, fill_color=YELLOW, fill_opacity=0.12).move_to([3.8, -0.6, 0])
        rl = T("0 0 0 0 0 0", 26, YELLOW, mono=True).move_to(room)
        ar = Arrow([-1.95, 0.2, 0], [1.95, -0.2, 0], buff=0.1, color=DIM, stroke_width=4)
        n = chip(".bss", YELLOW, 28).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(fl), FadeIn(d1))
        self.L(1, FadeIn(zeros))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, [FadeOut(zeros), FadeIn(note)])
        self.L(6, [FadeIn(ml), FadeIn(d2)], GrowArrow(ar), [FadeIn(room), FadeIn(rl)])
        self.L(7, up(n))
        self.L(8, Indicate(room, color=YELLOW))
        self.L(9)


class Air(Sec):
    SID = "air"

    def body(self):
        t = title("One byte makes the difference")
        c1 = code(["char buf[16 << 20];"], 24, head="demo/bss.c  (excerpt)", language="c").move_to([-3.4, 1.7, 0])
        c2 = code(["char buf[16 << 20] = {1};"], 24, head="demo/data.c  (excerpt)", language="c").move_to([3.4, 1.7, 0])
        x0 = -3.6
        b1 = Rectangle(width=0.05, height=0.7, color=GREEN, fill_color=GREEN, fill_opacity=0.6).move_to([x0 + 0.025, -0.4, 0])
        b2 = Rectangle(width=6.6, height=0.7, color=RED, fill_color=RED, fill_opacity=0.5).move_to([x0 + 3.3, -1.5, 0])
        l1, l2 = T("bss", 24, GREEN).next_to([x0, -0.4, 0], LEFT, buff=0.3), T("data", 24, RED).next_to([x0, -1.5, 0], LEFT, buff=0.3)
        n1, n2 = T("15800 bytes", 24, weight="BOLD").next_to(b1, RIGHT, buff=0.25), T("16793040 bytes", 24, weight="BOLD").next_to(b2, RIGHT, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c1))
        self.L(2, FadeIn(VGroup(b1, l1, n1)))
        self.L(3, FadeIn(c2))
        self.L(4)
        self.L(5, FadeIn(l2, run_time=0.4), GrowFromEdge(b2, LEFT), FadeIn(n2, run_time=0.6))
        for k in range(6, 10):
            self.L(k)


class Start(Sec):
    SID = "start"

    def body(self):
        t = title("Starting the program")
        k = box("kernel", 2.8, 1.0, BLUE, size=26).move_to([-5.0, 1.6, 0])
        h = box("dynamic loader", 3.2, 1.0, PURPLE, size=24, sub="the helper", subsize=16).move_to([-5.0, -0.9, 0])
        m = box("", 6.4, 4.2, DIM).move_to([2.9, 0.15, 0])
        ml = T("memory", 20, DIM).move_to([2.9, 1.95, 0])
        segs = VGroup(*[box(s, 5.2, 0.65, c, size=22) for s, c in (("code", GREEN), ("strings", BLUE), ("data", YELLOW))])
        segs.arrange(DOWN, buff=0.15).move_to([2.9, 0.6, 0])
        lib = box("libc, the library", 5.2, 0.7, PURPLE, size=22).move_to([2.9, -1.35, 0])
        a1 = Arrow([-3.5, 1.6, 0], [-0.4, 1.0, 0], buff=0.1, color=DIM, stroke_width=4)
        a2 = arrow(k, h, how="down")
        a3 = Arrow([-3.3, -0.9, 0], [0.2, -1.35, 0], buff=0.1, color=DIM, stroke_width=4)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(k))
        self.L(2, FadeIn(m), FadeIn(ml))
        self.L(3, GrowArrow(a1), LaggedStart(*[FadeIn(s) for s in segs], lag_ratio=0.4, run_time=1.4))
        self.L(4)
        self.L(5, FadeIn(h))
        self.L(6)
        self.L(7, GrowArrow(a2))
        self.L(8, FadeIn(lib), GrowArrow(a3))
        self.L(9, segs[0][0].animate.set_stroke(YELLOW))
        self.L(10)


class Random(Sec):
    SID = "random"

    def body(self):
        t = title("A new place every time")
        o1 = term(["$ ./prog", "main     0x56a2cd284180  (.text)"], 25, head=ENV + "  # shortened")
        o2 = term(["$ ./prog.stripped", "main     0x592e4fa3e180  (.text)"], 25, head="a copy of the same program  # shortened")
        n = chip("another corner, same wardrobe", GREEN, 26)
        fit(stack(o1, o2, n, buff=0.45))

        def tail(panel):               # the last three digits of the address (characters 20..23)
            ln = panel.lines[1]
            w = ln.width / 32
            return hl(Rectangle(width=3 * w, height=ln.height).move_to([ln.get_left()[0] + 21.5 * w, ln.get_y(), 0]), YELLOW, 0.05)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(o1))
        self.L(2, FadeIn(o2))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, Create(tail(o1)), Create(tail(o2)))
        self.L(8, up(n))
        self.L(9)


class Blanks(Sec):
    SID = "blanks"

    def body(self):
        t = title("The compiler leaves a blank")
        a, b = box("prog.o", 3.2, 1.0, BLUE, size=26, sub="calls add", subsize=18), box("util.o", 3.2, 1.0, PURPLE, size=26, sub="has add", subsize=18)
        r = row(a, b, buff=2.6)
        tm = term(["$ objdump -d -r --no-show-raw-insn prog.o", "  1e:   call   23 <main+0x23>", "        1f: R_X86_64_PLT32   add-0x4"], 24,
                  head=ENV + "  # shortened")
        n = chip("a relocation: please fill in add here", YELLOW, 24)
        fit(stack(r, tm, n, buff=0.45))
        q = T("where?", 24, RED).move_to([(a.get_right()[0] + b.get_left()[0]) / 2, a.get_y(), 0])
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1)
        self.L(2, Create(hl(a, BLUE)))
        self.L(3, FadeIn(q))
        self.L(4)
        self.L(5, FadeIn(tm), Create(h := hl(tm.lines[1], RED)))
        self.L(6, Transform(h, hl(tm.lines[2])))
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Filled(Sec):
    SID = "filled"

    def body(self):
        t = title("The linker fills it in")
        a, b = box("prog.o", 2.8, 0.9, BLUE, size=24).move_to([-5.0, 1.8, 0]), box("util.o", 2.8, 0.9, PURPLE, size=24).move_to([-5.0, 0.6, 0])
        ln = box("the linker", 3.0, 1.2, GREEN, size=26).move_to([0, 1.2, 0])
        p = box("prog", 2.8, 1.2, YELLOW, size=28).move_to([5.0, 1.2, 0])
        ar = VGroup(Arrow(a.get_right(), [-1.5, 1.4, 0], buff=0.1, color=DIM, stroke_width=4),
                    Arrow(b.get_right(), [-1.5, 1.0, 0], buff=0.1, color=DIM, stroke_width=4))
        a3 = arrow(ln, p, how="right")
        c1 = term(["  1e:   call   23 <main+0x23>"], 23, head="prog.o: a blank").move_to([-3.4, -1.3, 0])
        c2 = term(["119e:   call   1520 <add>"], 23, head="prog: filled in").move_to([3.4, -1.3, 0])
        self.add(t)
        self.L(0, FadeIn(ln))
        self.L(1)
        self.L(2, FadeIn(a), FadeIn(b), [GrowArrow(x) for x in ar])
        self.L(3)
        self.L(4, FadeIn(c1))
        self.L(5, GrowArrow(a3, run_time=0.8), FadeIn(p, run_time=0.8))
        self.L(6, FadeIn(c2))
        self.L(7)
        self.L(8, Create(hl(c2.lines[0], GREEN)))
        self.L(9)
        self.L(10)


class BreakIt(Sec):
    SID = "break_it"

    def body(self):
        t = title("Let's break it")
        p = pack(-4.3, 0.0, 4.4, 3.8)
        l1 = T("sections", 20, PURPLE).next_to(p.lists[0], DOWN, buff=0.28)
        l2 = T("segments", 20, GREEN).next_to(p.lists[1], DOWN, buff=0.28)
        tm = VGroup(term(["$ readelf -S prog.nosh", "There are no sections in this file."], 20, head=ENV + "  # shortened", max_w=8.2),
                    term(["$ ./prog.nosh", "hello, ELF: counter = 43, calls = 1"], 20, head="the broken file  # shortened", max_w=8.2)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        tm.move_to([2.7, 0.1, 0])
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(l1), FadeIn(l2))
        self.L(2, Indicate(p.lists[0], color=PURPLE))
        self.L(3)
        self.L(4, FadeOut(p.lists[0]), FadeOut(l1))
        self.L(5)
        self.L(6, FadeIn(tm[0]))
        self.L(7)
        self.L(8)
        self.L(9, FadeIn(tm[1]))
        self.L(10, Create(hl(p.lists[1], GREEN)))


class Strip(Sec):
    SID = "strip"

    def body(self):
        t = title("strip: throw away the names")
        nm = row(*[chip(s, PURPLE, 24) for s in ("main", "add", "counter", "calls")], buff=0.4).move_to([0, 1.7, 0])
        nl = T("names of functions and variables", 20, DIM).next_to(nm, DOWN, buff=0.2)
        tm = term(["$ stat -c '%n %s bytes' prog prog.stripped", "prog 16600 bytes", "prog.stripped 14480 bytes"], 23, head=ENV).move_to([0, -0.5, 0])
        n = chip("still runs, but a debugger sees bare numbers", YELLOW, 24).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(nm), FadeIn(nl))
        self.L(3, FadeOut(nm), FadeOut(nl))
        self.L(4)
        self.L(5, FadeIn(tm))
        self.L(6)
        self.L(7, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("label", "what is this, where do I start", BLUE),
                ("sections", "the linker's list", PURPLE),
                ("segments", "the loader's list", GREEN),
                (".bss", "don't ship air", YELLOW),
                ("relocations", "blanks for the linker", RED)]
        g = VGroup()
        for n, d, c in rows:
            g.add(row(box(n, 2.8, 0.65, c, size=22), T(d, 24), buff=0.4))
        g.arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        nx = chip("Next  ·  linking and loading", BLUE, 24)
        fit(stack(g, nx, buff=0.4))
        self.add(t)
        self.L(0)
        for k in range(5):
            self.L(k + 1, up(g[k]))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(nx))
        self.L(10)
