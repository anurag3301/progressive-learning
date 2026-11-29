"""cpp01 scenes. Terminal text is copied from real runs of demo/run.sh and demo/run2.sh."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedLine, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, ReplacementTransform, Transform,
    VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, code, hl,
    term, title,
)

GREET_H = ["#pragma once", "", "void greet(const char* name);"]
GREET_CPP = ['#include "greet.h"', "#include <cstdio>", "",
             "void greet(const char* name) {",
             '    std::printf("Hello, %s!\\n", name);', "}"]
MAIN_CPP = ['#include "greet.h"', "", "int main() {", '    greet("systems");',
            "    return 0;", "}"]


def chip(s, color=BLUE, size=22):
    return box(s, max(1.6, 0.16 * len(s) + 0.6), 0.6, color, size=size)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  01", 20, BLUE, weight="BOLD")
        big = T("From source to executable", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 1.6)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))

        files = VGroup(chip("main.cpp", YELLOW), chip("greet.cpp", YELLOW)).arrange(DOWN, buff=0.3)
        exe = chip("hello", GREEN)
        row = VGroup(files, exe).arrange(RIGHT, buff=6.2).shift(DOWN * 0.6)
        a = arrow(files, exe)
        self.L(1, LaggedStart(FadeIn(files), GrowArrow(a), FadeIn(exe), lag_ratio=0.5, run_time=1.5))
        stages = VGroup(*[T(s, 18, DIM) for s in ("preprocess", "compile", "assemble", "link")])
        stages.arrange(RIGHT, buff=0.3).next_to(a, UP, buff=0.15)
        self.L(2, LaggedStart(*[FadeIn(s, shift=UP * 0.1) for s in stages], lag_ratio=0.4, run_time=2))
        env = T("GCC 13.3  ·  Ubuntu 24.04 (WSL)  ·  x86-64  ·  all output is real", 20, GREEN)
        env.next_to(row, DOWN, buff=0.7)
        self.L(3, FadeIn(env, shift=UP * 0.2))


class Example(Sec):
    SID = "example"

    def body(self):
        t = title("The example")
        h = code(GREET_H, 20, head="greet.h")
        g = code(GREET_CPP, 20, head="greet.cpp")
        m = code(MAIN_CPP, 20, head="main.cpp")
        left = VGroup(h, g).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        VGroup(left, m).arrange(RIGHT, buff=0.6, aligned_edge=UP).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(h, shift=UP * 0.2))
        self.L(1, FadeIn(g, shift=UP * 0.2))
        self.L(2, FadeIn(m, shift=UP * 0.2))
        b1, b2 = hl(m.lines[3]), hl(h.lines[2])
        self.L(3, Create(b1), Create(b2))
        note = T("main.cpp sees only the declaration", 24, YELLOW).next_to(m, DOWN, buff=0.4)
        self.L(4, FadeIn(note, shift=UP * 0.2))


class Driver(Sec):
    SID = "driver"

    def body(self):
        t = title("g++ is a driver")
        drv = box("g++", 2.4, 0.9, BLUE, size=28, sub="driver")
        drv.next_to(t, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(drv))
        tools = VGroup(box("cc1plus", 2.6, 0.9, PURPLE, sub="compiler"),
                       box("as", 2.6, 0.9, PURPLE, sub="assembler"),
                       box("collect2  ->  ld", 3.2, 0.9, PURPLE, sub="linker"))
        tools.arrange(RIGHT, buff=0.6).next_to(drv, DOWN, buff=0.7)
        arrs = VGroup(*[arrow(drv, x, how="down") for x in tools])
        self.L(1, LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.2, run_time=0.8),
               LaggedStart(*[FadeIn(x) for x in tools], lag_ratio=0.3, run_time=1.2))
        tm = term(["$ g++ -### -c greet.cpp",
                   " .../13/cc1plus -quiet -imultiarch x86_64-linux-gnu -D_GNU_SOURCE greet.cpp ...",
                   " as --64 -o greet.o /tmp/ccuumXEv.s"], 18,
                  head="bash  (WSL Ubuntu 24.04, GCC 13.3)  ·  output shortened")
        tm.next_to(tools, DOWN, buff=0.45)
        self.L(2, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[1])
        self.L(3, [Create(b), Indicate(tools[0], color=YELLOW)], [Transform(b, hl(tm.lines[2])),
                                                                  Indicate(tools[1], color=YELLOW)])
        self.L(4, FadeOut(b), Indicate(tools[2], color=YELLOW))


class Pipeline(Sec):
    SID = "pipeline"

    def body(self):
        t = title("Four stages")
        specs = [("preprocessor", "in .cpp  out .ii"), ("compiler", "in .ii  out .s"),
                 ("assembler", "in .s  out .o"), ("linker", "in .o + libs  out exe")]
        boxes = VGroup(*[box(n, 2.7, 1.2, DIM, size=24, sub=s, subsize=16) for n, s in specs])
        boxes.arrange(RIGHT, buff=0.55).shift(UP * 0.3)
        arrs = VGroup(*[arrow(boxes[i], boxes[i + 1]) for i in range(3)])
        tools = VGroup(*[T(s, 16, DIM, mono=True) for s in ("cc1plus -E", "cc1plus", "as", "ld")])
        for tl, b in zip(tools, boxes):
            tl.next_to(b, DOWN, buff=0.2)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.2, run_time=1.2),
               [*[GrowArrow(a) for a in arrs], FadeIn(tools)])
        cols = [YELLOW, BLUE, PURPLE, GREEN]
        for i in range(4):
            self.L(i + 1, boxes[i][0].animate.set_stroke(cols[i]),
                   Indicate(boxes[i], color=cols[i], scale_factor=1.06))


class Preprocess(Sec):
    SID = "preprocess"

    def body(self):
        t = title("Stage 1: the preprocessor")
        out = ["$ g++ -E main.cpp",
               '# 0 "main.cpp"', '# 0 "<built-in>"', '# 0 "<command-line>"',
               '# 1 "/usr/include/stdc-predef.h" 1 3 4', '# 0 "<command-line>" 2',
               '# 1 "main.cpp"', '# 1 "greet.h" 1', "",
               "void greet(const char* name);", '# 2 "main.cpp" 2', "",
               "int main() {", '    greet("systems");', "    return 0;", "}"]
        tm = term(out[:1], 20)
        tm.next_to(t, DOWN, buff=0.35)
        full = term(out, 18).next_to(t, DOWN, buff=0.35).to_edge(LEFT, buff=0.8)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(full.lines[9], YELLOW)
        self.L(1, [FadeOut(tm), FadeIn(full)], Create(b))
        marks = VGroup(*[hl(full.lines[i], BLUE, buff=0.03) for i in (1, 2, 3, 4, 5, 6, 7, 10)])
        self.L(2, [FadeOut(b), Create(marks)])
        note = T("#include  =  copy and paste", 30, YELLOW, weight="BOLD")
        note.next_to(full, RIGHT, buff=0.8)
        self.L(3, [FadeOut(marks), FadeIn(note, shift=LEFT * 0.2)])
        io = term(["$ echo '#include <iostream>' | g++ -E -x c++ - | wc -l", "36581"], 22)
        io.move_to(DOWN * 0.2)
        self.L(4, [FadeOut(full), FadeOut(note)], FadeIn(io, shift=UP * 0.2),
               Create(hl(io.lines[1], YELLOW)))
        big = T("36,581 lines from one #include", 34, YELLOW, weight="BOLD").next_to(io, DOWN, buff=0.5)
        self.L(5, FadeIn(big, shift=UP * 0.2))


class TU(Sec):
    SID = "tu"

    def body(self):
        t = title("Translation units")
        tu1 = box("translation unit 1", 4.4, 1.3, YELLOW, size=24, sub="main.cpp + greet.h")
        tu2 = box("translation unit 2", 4.4, 1.3, YELLOW, size=24, sub="greet.cpp + greet.h + <cstdio>")
        VGroup(tu1, tu2).arrange(RIGHT, buff=2.2).shift(UP * 1.2)
        self.add(t)
        self.L(0, LaggedStart(FadeIn(tu1), FadeIn(tu2), lag_ratio=0.4, run_time=1.2))
        c1 = box("compiler", 2.6, 0.8, BLUE, size=22).next_to(tu1, DOWN, buff=0.7)
        c2 = box("compiler", 2.6, 0.8, BLUE, size=22).next_to(tu2, DOWN, buff=0.7)
        o1 = box("main.o", 2.0, 0.7, PURPLE, size=22).next_to(c1, DOWN, buff=0.5)
        o2 = box("greet.o", 2.0, 0.7, PURPLE, size=22).next_to(c2, DOWN, buff=0.5)
        self.L(1, [FadeIn(c1), FadeIn(c2), GrowArrow(arrow(tu1, c1)), GrowArrow(arrow(tu2, c2))],
               [FadeIn(o1), FadeIn(o2), GrowArrow(arrow(c1, o1)), GrowArrow(arrow(c2, o2))])
        wall = DashedLine(UP * 2.0, DOWN * 1.7, color=RED, dash_length=0.15)
        lab = T("no shared knowledge", 18, RED).next_to(wall, UP, buff=0.05)
        self.L(2, [Create(wall), FadeIn(lab)])
        note = T("greet: declared, not defined  ->  still compiles", 20, GREEN).next_to(o1, LEFT, buff=0.3)
        note.align_to(tu1, LEFT).next_to(o1, DOWN, buff=0.25).align_to(tu1, LEFT)
        self.L(3, FadeIn(note, shift=UP * 0.2), Indicate(tu1, color=GREEN))
        chk = T("checked later, by the linker", 20, YELLOW).next_to(o2, DOWN, buff=0.25)
        self.L(4, FadeIn(chk, shift=UP * 0.2))


class Assembly(Sec):
    SID = "assembly"

    def body(self):
        t = title("Stage 2: the compiler")
        lines = ["$ g++ -S -O2 greet.cpp -o -     # directives filtered out",
                 ".LC0:", '        .string "Hello, %s!\\n"', "        .text",
                 "_Z5greetPKc:", "        endbr64", "        movq    %rdi, %rdx",
                 "        leaq    .LC0(%rip), %rsi", "        movl    $2, %edi",
                 "        xorl    %eax, %eax", "        jmp     __printf_chk@PLT"]
        cmd = term(lines[:1], 20).next_to(t, DOWN, buff=0.35)
        full = term(lines, 20).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(cmd, shift=UP * 0.2))
        self.L(1, [FadeOut(cmd), FadeIn(full)])
        b = hl(VGroup(full.lines[1], full.lines[2]))
        self.L(2, Create(b))
        self.L(3, Transform(b, hl(VGroup(*full.lines[5:11]))))
        self.L(4, Transform(b, hl(full.lines[10], PURPLE)))
        tag = T("not  greet  !", 30, RED, weight="BOLD").next_to(full.lines[4], RIGHT, buff=1.0)
        self.L(5, [Transform(b, hl(full.lines[4], RED)), FadeIn(tag, shift=LEFT * 0.2)])


class Mangling(Sec):
    SID = "mangling"

    def body(self):
        t = title("Name mangling")
        sym = T("_Z5greetPKc", 60, YELLOW, mono=True).shift(UP * 1.4)
        self.add(t)
        self.L(0, FadeIn(sym, scale=1.2))
        ov = code(["void greet(const char* name);   // _Z5greetPKc",
                   "void greet(int times);          // _Z5greeti"], 20, head="overloads (hand-written)")
        ov.next_to(sym, DOWN, buff=0.5)
        self.L(1, FadeIn(ov, shift=UP * 0.2))
        parts = [("_Z", "C++ symbol"), ("5greet", "name, 5 chars"), ("P", "pointer to"),
                 ("K", "const"), ("c", "char")]
        cells = VGroup(*[VGroup(box(p, 0.45 + 0.32 * len(p), 0.8, BLUE, size=26), T(d, 16, DIM))
                         for p, d in parts])
        for c in cells:
            c[1].next_to(c[0], DOWN, buff=0.12)
        cells.arrange(RIGHT, buff=0.15, aligned_edge=UP).move_to(UP * 1.2)
        self.L(2, [FadeOut(ov), ReplacementTransform(sym, cells)])
        tm = term(["$ echo _Z5greetPKc | c++filt", "greet(char const*)"], 20)
        ex = code(['extern "C" void greet(const char* name);', '// symbol is plain: greet'], 20,
                  head="for C callers (hand-written)")
        VGroup(tm, ex).arrange(RIGHT, buff=0.5, aligned_edge=UP).next_to(cells, DOWN, buff=0.6)
        self.L(3, FadeIn(tm, shift=UP * 0.2), Create(hl(tm.lines[1], GREEN)))
        self.L(4, FadeIn(ex, shift=UP * 0.2))


class Objects(Sec):
    SID = "objects"

    def body(self):
        t = title("Stage 3: object files")
        lines = ["$ g++ -c main.cpp greet.cpp",
                 "$ file greet.o",
                 "greet.o: ELF 64-bit LSB relocatable, x86-64, version 1 (SYSV), not stripped",
                 "$ nm greet.o",
                 "0000000000000000 T _Z5greetPKc",
                 "                 U printf",
                 "$ nm main.o",
                 "                 U _Z5greetPKc",
                 "0000000000000000 T main"]
        full = term(lines, 20).next_to(t, DOWN, buff=0.35)
        for ln in full.lines[1:]:          # reveal the terminal line by line
            ln.set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(full, shift=UP * 0.2))
        self.L(1, VGroup(*full.lines[1:3]).animate.set_opacity(1))
        b = hl(full.lines[2])
        self.L(2, Create(b))
        self.L(3, [VGroup(*full.lines[3:5]).animate.set_opacity(1), Transform(b, hl(full.lines[4], GREEN))])
        self.L(4, [VGroup(*full.lines[5:]).animate.set_opacity(1),
                   Transform(b, VGroup(hl(full.lines[5], RED), hl(full.lines[7], RED)))])
        mo = box("main.o", 3.6, 1.2, PURPLE, size=24, sub="T main     U greet", subsize=20)
        go = box("greet.o", 3.6, 1.2, PURPLE, size=24, sub="T greet     U printf", subsize=20)
        lc = box("libc", 2.4, 1.2, GREEN, size=24, sub="T printf", subsize=20)
        row = VGroup(mo, go, lc).arrange(RIGHT, buff=1.0).move_to(DOWN * 0.3)
        self.L(5, [FadeOut(full), FadeOut(b)], LaggedStart(FadeIn(mo), GrowArrow(arrow(mo, go)), FadeIn(go),
                                                         GrowArrow(arrow(go, lc)), FadeIn(lc),
                                                         lag_ratio=0.3, run_time=1.8))


class Relocation(Sec):
    SID = "relocation"

    def body(self):
        t = title("Relocations: holes to fill")
        q = T("call greet ... but where is greet?", 30, YELLOW).next_to(t, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        lines = ["$ objdump -dr main.o", "0000000000000000 <main>:",
                 "   0:  endbr64", "   4:  push   %rbp", "   5:  mov    %rsp,%rbp",
                 "   8:  lea    0x0(%rip),%rax", "            b: R_X86_64_PC32   .rodata-0x4",
                 "   f:  mov    %rax,%rdi", "  12:  e8 00 00 00 00    call   17 <main+0x17>",
                 "            13: R_X86_64_PLT32  _Z5greetPKc-0x4",
                 "  17:  mov    $0x0,%eax", "  1c:  pop    %rbp", "  1d:  ret"]
        full = term(lines, 19, head="bash  (WSL Ubuntu 24.04)  ·  call bytes from objdump -d")
        full.next_to(t, DOWN, buff=0.35)
        self.L(1, [FadeOut(q), FadeIn(full, shift=UP * 0.2)])
        b = hl(full.lines[8], YELLOW)
        self.L(2, Create(b))
        self.L(3, Transform(b, VGroup(hl(full.lines[8], YELLOW), hl(full.lines[9], GREEN))))
        job = T("linker: patch every hole", 28, GREEN, weight="BOLD").next_to(full, RIGHT, buff=0.4)
        if job.get_right()[0] > 6.9:
            job.next_to(full, DOWN, buff=0.15)
        self.L(4, FadeIn(job, shift=LEFT * 0.2))


class Link(Sec):
    SID = "link"

    def body(self):
        t = title("Stage 4: the linker")
        cmd = term(["$ g++ main.o greet.o -o hello"], 22).next_to(t, DOWN, buff=0.3).to_edge(LEFT, buff=0.8)
        self.add(t)
        self.L(0, FadeIn(cmd, shift=UP * 0.2))
        inputs = ["Scrt1.o", "crti.o", "crtbeginS.o", "main.o", "greet.o",
                  "-lm -lgcc_s -lgcc -lc", "crtendS.o", "crtn.o"]
        inp = code(inputs, 20, head="ld inputs, in order (from g++ -###)", language="text")
        inp.next_to(cmd, DOWN, buff=0.3).to_edge(LEFT, buff=0.8)
        ld = box("ld", 2.0, 1.0, BLUE, size=30).move_to(RIGHT * 1.6 + DOWN * 0.6)
        exe = box("hello", 2.2, 1.0, GREEN, size=28).next_to(ld, RIGHT, buff=1.2)
        b = hl(VGroup(inp.lines[3], inp.lines[4]), YELLOW)
        self.L(1, FadeIn(inp, shift=RIGHT * 0.2), Create(b))
        self.L(2, [FadeIn(ld), GrowArrow(arrow(inp, ld))], [GrowArrow(arrow(ld, exe)), FadeIn(exe)])
        extra = VGroup(hl(VGroup(*inp.lines[0:3]), PURPLE), hl(inp.lines[5], PURPLE),
                       hl(VGroup(*inp.lines[6:8]), PURPLE))
        self.L(3, [FadeOut(b), Create(extra)])
        chain = VGroup(chip("_start", PURPLE, 20), chip("__libc_start_main", PURPLE, 20), chip("main", YELLOW, 20))
        chain.arrange(RIGHT, buff=0.5).next_to(VGroup(ld, exe), DOWN, buff=0.6)
        ca = VGroup(arrow(chain[0], chain[1]), arrow(chain[1], chain[2]))
        self.L(4, LaggedStart(FadeIn(chain[0]), GrowArrow(ca[0]), FadeIn(chain[1]), GrowArrow(ca[1]),
                              FadeIn(chain[2]), lag_ratio=0.3, run_time=2))
        run = term(["$ ./hello", "Hello, systems!"], 22).next_to(cmd, RIGHT, buff=0.8).align_to(cmd, UP)
        self.L(5, FadeIn(run, shift=UP * 0.2), Indicate(run.lines[1], color=GREEN))


class LinkError(Sec):
    SID = "linkerror"

    def body(self):
        t = title("Breaking it on purpose")
        lines = ["$ g++ main.cpp -o broken",
                 "/usr/bin/ld: /tmp/cc6YidKz.o: in function `main':",
                 "main.cpp:(.text+0x13): undefined reference to `greet(char const*)'",
                 "collect2: error: ld returned 1 exit status"]
        e1 = term(lines, 19).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(e1, shift=UP * 0.2))
        b = hl(e1.lines[2], RED)
        self.L(1, Create(b))
        self.L(2, Transform(b, VGroup(hl(e1.lines[1], YELLOW), hl(e1.lines[3], YELLOW))))
        lines2 = ["$ g++ main.cpp greet.cpp greet2.cpp -o dup",
                  "/usr/bin/ld: /tmp/ccDzKvYX.o: in function `greet(char const*)':",
                  "greet2.cpp:(.text+0x0): multiple definition of `greet(char const*)';",
                  "    /tmp/ccB917qD.o:greet.cpp:(.text+0x0): first defined here",
                  "collect2: error: ld returned 1 exit status"]
        e2 = term(lines2, 19).next_to(e1, DOWN, buff=0.3)
        self.L(3, [FadeOut(b), FadeIn(e2, shift=UP * 0.2)], Create(hl(e2.lines[2], RED)))
        odr = chip("One Definition Rule", YELLOW, 24).next_to(t, RIGHT, buff=0.6)
        self.L(4, FadeIn(odr, shift=UP * 0.2))


class Dynamic(Sec):
    SID = "dynamic"

    def body(self):
        t = title("Linking, part two: at run time")
        bt = box("build time", 3.0, 0.9, BLUE, size=24, sub="ld")
        rt = box("load time", 3.0, 0.9, GREEN, size=24, sub="ld-linux")
        VGroup(bt, rt).arrange(RIGHT, buff=2.0).next_to(t, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(bt), GrowArrow(arrow(bt, rt)), FadeIn(rt))
        tm = term(["$ ldd hello",
                   "        linux-vdso.so.1 (0x00007f7658f5c000)",
                   "        libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f7658c00000)",
                   "        /lib64/ld-linux-x86-64.so.2 (0x00007f7658f5e000)"], 19)
        tm.next_to(VGroup(bt, rt), DOWN, buff=0.45)
        self.L(1, FadeIn(tm, shift=UP * 0.2))
        b = VGroup(hl(tm.lines[2], GREEN), hl(tm.lines[3], GREEN))
        self.L(2, Create(b))
        no = T("no libstdc++ here  (linked with --as-needed)", 24, YELLOW).next_to(tm, DOWN, buff=0.35)
        self.L(3, [FadeOut(b), FadeIn(no, shift=UP * 0.2)])
        nx = chip("more in arch07: linking and loading", PURPLE, 20).next_to(no, DOWN, buff=0.3)
        self.L(4, FadeIn(nx, shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("preprocessor", "pastes text: one translation unit per .cpp", YELLOW),
                ("compiler", "TU to assembly, C++ names mangled", BLUE),
                ("assembler", "relocatable .o: defined T and undefined U symbols", PURPLE),
                ("linker", "resolves symbols, patches relocations, adds startup code", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.8, 0.75, c, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(t, DOWN, buff=0.4)
        self.add(t)
        for i in range(4):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp02: object lifetime and storage duration", BLUE, 22).next_to(g, DOWN, buff=0.45)
        self.L(4, FadeIn(nx, shift=UP * 0.2))
