"""cpp01 scenes. Terminal text is copied from real runs of demo/run.sh and demo/run2.sh."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

SH = "bash  (WSL Ubuntu 24.04, GCC 13.3)  # shortened"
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


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def intro_card(kicker, name, extra, size=56):
    """Title card: kicker, title, blue bar, then one picture below."""
    kick, big = T(kicker, 20, BLUE, weight="BOLD"), T(name, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, extra, buff=0.55), top=3.3)
    return kick, big, bar


def recap(sec, rows, nxt):
    """Recap: sentence 0 is a lead-in, one row per sentence, the last sentence is the pointer."""
    t = title("What to remember")
    g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in rows], buff=0.22)
    n = T("Next: " + nxt, 22, DIM)
    fit(stack(g, n, buff=0.35))
    sec.add(t)
    sec.L(0)
    for i, r in enumerate(g):
        sec.L(i + 1, up(r))
    sec.L(len(rows) + 1, up(n))


def chapters(a="chapter 1", b="chapter 2", suba="", subb=""):
    return (box(a, 3.8, 1.5, BLUE, size=26, sub=suba or None, subsize=19),
            box(b, 3.8, 1.5, GREEN, size=26, sub=subb or None, subsize=19))


class Intro(Sec):
    SID = "intro"

    def body(self):
        a, q, b = box("source code", 3.2, 1.0, YELLOW), box("?", 2.0, 1.0, DIM, size=36), box("program", 3.2, 1.0, GREEN)
        r = row(a, q, b, buff=1.2)
        e = T("undefined reference to `greet(char const*)'", 26, RED, mono=True)
        kick, big, bar = intro_card("SYSTEMS PROGRAMMING  ·  C++  ·  01", "From source to executable", stack(r, e, buff=0.6))
        a1, a2 = arrow(a, q, how="right"), arrow(q, b, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(r), GrowArrow(a1), GrowArrow(a2)])
        self.L(1)
        self.L(2, up(e))
        self.L(3)
        self.L(4, Indicate(q, color=YELLOW))
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6)


class Book(Sec):
    SID = "book"

    def body(self):
        t = title("Two writers, one book")
        a, b = chapters()
        r = row(a, b, buff=2.4)
        blank = T("for the greeting, see page ___", 26, YELLOW)
        full = T("for the greeting, see page 2", 26, GREEN)
        ed = box("editor", 3.0, 0.9, PURPLE, size=24)
        fit(stack(r, blank, ed, buff=0.7))
        full.move_to(blank)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), FadeIn(b))
        self.L(2, up(blank))
        self.L(3, Indicate(b, color=GREEN))
        self.L(4, Create(h := hl(blank)))
        self.L(5, up(ed))
        self.L(6, FadeOut(h), [FadeOut(blank), FadeIn(full)])
        self.L(7)


class Example(Sec):
    SID = "example"

    def body(self):
        t = title("Two files and a header")
        m = code(['#include "greet.h"', "", "int main() {", '    greet("systems");', "    return 0;", "}"], 21, head="main.cpp")
        g = code(['#include "greet.h"', "#include <cstdio>", "", "void greet(const char* name) {",
                  '    std::printf("Hello, %s!\\n", name);', "}"], 21, head="greet.cpp")
        h = code(["void greet(const char* name);"], 23, head="greet.h (shortened)")
        top = row(m, g, buff=0.6)
        fit(stack(top, h, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(m), Create(b := hl(m.lines[3])))
        self.L(2, FadeOut(b), FadeIn(g))
        self.L(3, up(h))
        self.L(4, Create(p := hl(h.lines[0], GREEN)))
        self.L(5, Create(i := hl(m.lines[0], GREEN)))
        self.L(6, [FadeOut(p), FadeOut(i)], g.animate.set_opacity(0.25))
        self.L(7)


class Stages(Sec):
    SID = "stages"

    def body(self):
        t = title("g++ is a manager")
        g = box("g++", 2.6, 0.9, BLUE, size=30, sub="the manager")
        bs = row(*[box(n, 2.7, 1.3, c, size=23, sub=s, subsize=17) for n, s, c in (
            ("preprocessor", "pastes text", YELLOW), ("compiler", "makes assembly", BLUE),
            ("assembler", "makes machine code", PURPLE), ("linker", "joins the pieces", GREEN))], buff=0.5)
        fit(stack(g, bs, buff=1.3))
        ar = [arrow(bs[i], bs[i + 1], how="right") for i in range(3)]
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1)
        self.L(2, Indicate(g, color=BLUE))
        self.L(3, up(bs[0]))
        for i in range(1, 4):
            self.L(3 + i, GrowArrow(ar[i - 1]), up(bs[i]))
        self.L(7)


class Preprocess(Sec):
    SID = "preprocess"

    def body(self):
        t = title("Step 1: copy and paste")
        ls = ["$ g++ -E main.cpp", '# 1 "main.cpp"', '# 1 "greet.h" 1', "",
              "void greet(const char* name);", '# 2 "main.cpp" 2', "",
              "int main() {", '    greet("systems");', "    return 0;", "}"]
        p = term(ls, 21, head=SH)
        n = chip("#include = copy and paste", YELLOW, 24)
        fit(row(p, n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, len(ls)))
        self.L(2)
        self.L(3, Create(h := hl(p.lines[4], GREEN)))
        self.L(4, up(n))
        self.L(5)
        self.L(6, [FadeOut(h), Create(m := VGroup(*[hl(p.lines[i], DIM, buff=0.03) for i in (1, 2, 5)]))])
        self.L(7)


class Iostream(Sec):
    SID = "iostream"

    def body(self):
        t = title("One line can be a novel")
        p = term(["$ echo '#include <iostream>' | g++ -E -x c++ - | wc -l", "36581"], 23)
        small = Rectangle(width=0.5, height=0.06, color=YELLOW, fill_color=YELLOW, fill_opacity=1)
        big = Rectangle(width=5.0, height=2.0, color=BLUE, fill_color=BLUE, fill_opacity=0.3)
        l1, l2 = T("what you wrote: 1 line", 22, YELLOW), T("what the compiler reads: 36,581 lines", 22, BLUE)
        fit(stack(p, row(stack(small, l1), stack(big, l2), buff=1.4), buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, show(p, 1), Create(hl(p.lines[1])))
        self.L(4, [FadeIn(small), FadeIn(l1)], [GrowFromEdge(big, UP), FadeIn(l2)])
        self.L(5)
        self.L(6)
        self.L(7)


class Alone(Sec):
    SID = "alone"

    def body(self):
        t = title("One file at a time")
        a, b = chapters("main.cpp", "greet.cpp", "+ greet.h", "+ greet.h")
        ca, cb = box("compiler", 2.8, 0.8, DIM, size=22), box("compiler", 2.8, 0.8, DIM, size=22)
        g = row(stack(a, ca, buff=0.9), stack(b, cb, buff=0.9), buff=3.0)
        n = chip("the header said so, and the compiler believes it", YELLOW, 23)
        tu = T("translation unit", 22, DIM)
        fit(stack(tu, g, n, buff=0.35))
        tu.next_to(a, UP, buff=0.15)
        wall = Line([0, a.get_top()[1], 0], [0, ca.get_bottom()[1], 0], color=RED, stroke_width=6)
        a1, a2 = arrow(a, ca, how="down"), arrow(b, cb, how="down")
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(b)], [GrowArrow(a1), FadeIn(ca), GrowArrow(a2), FadeIn(cb)])
        self.L(2, FadeIn(tu))
        self.L(3, Create(wall))
        self.L(4)
        self.L(5, Indicate(a, color=BLUE))
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


class Assembly(Sec):
    SID = "assembly"

    def body(self):
        t = title("Step 2: the compiler")
        ls = ["$ g++ -S -O2 greet.cpp -o -", ".LC0:", '        .string "Hello, %s!\\n"',
              "_Z5greetPKc:", "        movq    %rdi, %rdx", "        leaq    .LC0(%rip), %rsi",
              "        movl    $2, %edi", "        xorl    %eax, %eax", "        jmp     __printf_chk@PLT"]
        p = term(ls, 23, head=SH)
        q = T("greet ?", 34, RED, weight="BOLD")
        fit(row(p, q, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, len(ls)))
        self.L(2, Create(h := hl(VGroup(*p.lines[1:3]))))
        self.L(3, Transform(h, hl(VGroup(*p.lines[4:8]))))
        self.L(4, Transform(h, hl(p.lines[8], PURPLE)))
        self.L(5)
        self.L(6, Transform(h, hl(p.lines[3], RED)))
        self.L(7, FadeIn(q))


class Mangling(Sec):
    SID = "mangling"

    def body(self):
        t = title("A name with its luggage")
        ov = code(["void greet(const char* name);", "void greet(int times);"], 23, head="same name, twice (hand-written)")
        parts = row(*[stack(box(p, 0.5 + 0.34 * len(p), 0.85, c, size=30), T(d, 18, DIM), buff=0.12) for p, d, c in (
            ("_Z", "C++ name", DIM), ("5greet", "greet", GREEN), ("PKc", "pointer to const char", BLUE))],
            buff=0.35, aligned_edge=UP)
        p = term(["$ echo _Z5greetPKc | c++filt", "greet(char const*)"], 23)
        fit(stack(ov, parts, p, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ov))
        self.L(2)
        self.L(3)
        self.L(4, up(parts))
        self.L(5, Indicate(parts[1], color=GREEN))
        self.L(6, Indicate(parts[2], color=BLUE))
        self.L(7, FadeIn(p), show(p, 1))
        self.L(8, Create(hl(p.lines[1], GREEN)))


class Objects(Sec):
    SID = "objects"

    def body(self):
        t = title("Step 3: two object files")
        a = term(["$ nm main.o", "                 U _Z5greetPKc", "0000000000000000 T main"], 20)
        b = term(["$ nm greet.o", "0000000000000000 T _Z5greetPKc", "                 U printf"], 20)
        ma, mb = chip("needs greet", RED, 26), chip("has greet", GREEN, 26)
        g = row(stack(a, ma, buff=0.6), stack(b, mb, buff=0.6), buff=0.5)
        fit(g)
        ar = arrow(ma, mb, YELLOW, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, [FadeIn(a), FadeIn(b)])
        self.L(3, Create(hl(b.lines[1], GREEN)), up(mb))
        self.L(4, Create(hl(a.lines[1], RED)))
        self.L(5, up(ma))
        self.L(6)
        self.L(7, GrowArrow(ar))
        self.L(8)


class Hole(Sec):
    SID = "hole"

    def body(self):
        t = title("A blank, and a note")
        ls = ["$ objdump -dr main.o", "0000000000000000 <main>:",
              "   8:  lea    0x0(%rip),%rax", "   f:  mov    %rax,%rdi",
              "  12:  e8 00 00 00 00    call   17 <main+0x17>",
              "            13: R_X86_64_PLT32  _Z5greetPKc-0x4", "  17:  mov    $0x0,%eax"]
        p = term(ls, 23, head=SH)
        n = row(chip("e8 = call", BLUE, 24), chip("00 00 00 00 = the blank", RED, 24), chip("the note", GREEN, 24), buff=0.5)
        fit(stack(p, n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p), show(p, 1, len(ls)))
        self.L(2, Create(h := hl(p.lines[4], BLUE)), up(n[0]))
        self.L(3, up(n[1]))
        self.L(4)
        self.L(5, Transform(h, hl(p.lines[5], GREEN)))
        self.L(6, up(n[2]))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Link(Sec):
    SID = "link"

    def body(self):
        t = title("Step 4: fill in the blanks")
        a = box("main", 4.2, 1.1, BLUE, size=26, sub="call [ blank ]", subsize=22)
        a2 = box("main", 4.2, 1.1, BLUE, size=26, sub="call greet", subsize=22)
        b = box("greet", 4.2, 1.1, GREEN, size=26, sub="prints the text", subsize=20)
        img = stack(a, b, buff=0)
        p = term(["$ g++ main.o greet.o -o hello", "$ ./hello", "Hello, systems!"], 23)
        fit(row(img, p, buff=1.0))
        a2.move_to(a)
        side = Line(a.get_left() + LEFT * 0.5, b.get_left() + LEFT * 0.5, color=YELLOW, stroke_width=5).add_tip(tip_length=0.18, tip_width=0.18)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(a), FadeIn(b))
        self.L(2)
        self.L(3, Indicate(a, color=RED))
        self.L(4, Indicate(b, color=GREEN))
        self.L(5, [FadeOut(a), FadeIn(a2)], Create(side))
        self.L(6)
        self.L(7, show(p, 1, 3), Create(hl(p.lines[2], GREEN)))


class Startup(Sec):
    SID = "startup"

    def body(self):
        t = title("Who calls main?")
        ls = ["Scrt1.o", "crti.o", "crtbeginS.o", "main.o", "greet.o", "-lm -lgcc_s -lgcc -lc", "crtendS.o", "crtn.o"]
        c = code(ls, 22, head="what the linker was given, in order", language="text")
        s, l, m = box("_start", 3.6, 0.8, PURPLE, size=24), box("C library", 3.6, 0.8, DIM, size=24), box("main", 3.6, 0.8, BLUE, size=24)
        fit(row(c, stack(s, l, m, buff=0.8), buff=1.8))
        a1, a2 = arrow(s, l, how="down"), arrow(l, m, how="down")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(VGroup(*c.lines[3:5]))))
        self.L(3)
        self.L(4, up(s), Transform(h, hl(c.lines[0], PURPLE)))
        self.L(5, [GrowArrow(a1), FadeIn(l)], [GrowArrow(a2), FadeIn(m)])
        self.L(6)
        self.L(7)


class Missing(Sec):
    SID = "missing"

    def body(self):
        t = title("The strange message, again")
        ls = ["$ g++ main.cpp -o broken", "/usr/bin/ld: /tmp/cc6YidKz.o: in function `main':",
              "main.cpp:(.text+0x13): undefined reference to `greet(char const*)'",
              "collect2: error: ld returned 1 exit status"]
        p = term(ls, 21)
        n = row(chip("compiler: happy", GREEN, 25), chip("linker: a piece is missing", RED, 25), buff=0.8)
        fit(stack(p, n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1, 4), Create(h := hl(p.lines[2], RED)))
        self.L(3, Transform(h, hl(p.lines[1])))
        self.L(4, up(n[0]))
        self.L(5)
        self.L(6)
        self.L(7, up(n[1]))
        self.L(8)
        self.L(9)


class Twice(Sec):
    SID = "twice"

    def body(self):
        t = title("Two answers to one question")
        ls = ["$ g++ main.cpp greet.cpp greet2.cpp -o dup",
              "greet2.cpp:(.text+0x0): multiple definition of `greet(char const*)';",
              "    /tmp/ccB917qD.o:greet.cpp:(.text+0x0): first defined here"]
        p = term(ls, 21, head=SH)
        n = row(chip("promise it often", BLUE, 26), chip("write it once", GREEN, 26), buff=0.9)
        fit(stack(p, n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2)
        self.L(3, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(4, show(p, 2), Transform(h, hl(p.lines[2])))
        self.L(5, up(n[0]))
        self.L(6, up(n[1]))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, [("paste, compile, assemble, link", BLUE), ("every file is compiled alone", YELLOW),
                     ("an object file has names and holes", PURPLE), ("the linker fills the holes", GREEN),
                     ("undefined reference: a piece is missing", RED)],
              "C++ 02, when objects are born and when they die")
