"""cpp02 scenes. Terminal text is copied from real runs of demo/run.sh
(WSL Ubuntu 24.04, GCC 13.3, valgrind 3.22)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box,
    chip, code, hl, term, title,
)

SH = "bash  (WSL Ubuntu 24.04, GCC 13.3)  ·  output shortened"

TRACER_H = ["#pragma once", "#include <cstdio>", "",
            "struct Tracer {",
            "    const char* name;",
            "    explicit Tracer(const char* n) : name(n) {",
            '        std::printf("  ctor %s\\n", name);',
            "    }",
            '    ~Tracer() { std::printf("  dtor %s\\n", name); }',
            "};"]

STOR_TOP = ['#include "tracer.h"', "#include <thread>", "",
            'Tracer global("global");', "",
            "void f() {",
            '    static Tracer local("static local");',
            '    std::printf("  f() runs\\n");',
            "}", "",
            'thread_local Tracer tl("thread_local");']
STOR_MAIN = ["int main() {",
             '    std::printf("main starts\\n");',
             "    {",
             '        Tracer a("a");',
             '        Tracer b("b");',
             '        std::printf("  leaving scope\\n");',
             "    }",
             "    f();",
             "    f();",
             '    Tracer* p = new Tracer("heap");',
             "    delete p;",
             "    std::thread t([] {",
             '        std::printf("  thread uses %s\\n", tl.name); });',
             "    t.join();",
             '    std::printf("main returns\\n");',
             "}"]

STOR_OUT = ["$ ./storage", "  ctor global", "main starts", "  ctor a", "  ctor b",
            "  leaving scope", "  dtor b", "  dtor a", "  ctor static local", "  f() runs",
            "  f() runs", "  ctor heap", "  dtor heap", "  ctor thread_local",
            "  thread uses thread_local", "  dtor thread_local", "main returns",
            "  dtor static local", "  dtor global"]


def out_panel(idxs, size=19):
    """Excerpt of ./storage output; gaps become '...' lines. Returns (panel, map idx->line)."""
    lines, pos, prev = [], {}, None
    for i in idxs:
        if prev is not None and i != prev + 1:
            lines.append("  ...")
        pos[i] = len(lines)
        lines.append(STOR_OUT[i])
        prev = i
    if idxs[-1] != len(STOR_OUT) - 1:
        lines.append("  ...")
    short = len(lines) != len(STOR_OUT)
    p = term(lines, size, head=SH if short else "bash  (WSL Ubuntu 24.04, GCC 13.3)")
    p.at = {i: p.lines[j] for i, j in pos.items()}
    return p


def two(a, b, t, buff=0.5):
    g = VGroup(a, b).arrange(RIGHT, buff=buff, aligned_edge=UP)
    if g.width > 13.2:
        g.scale_to_fit_width(13.2)
    g.next_to(t, DOWN, buff=0.35).set_x(0)
    return g


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  02", 20, BLUE, weight="BOLD")
        big = T("Object lifetime", 64, weight="BOLD")
        sub = T("and storage duration", 32, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25).shift(UP * 1.7)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.4), FadeIn(sub)])
        line = Line(LEFT * 5, RIGHT * 5, color=DIM, stroke_width=4).shift(UP * 0.35)
        born = VGroup(T("constructor", 22, GREEN), T("born", 18, DIM)).arrange(DOWN, buff=0.08)
        dies = VGroup(T("destructor", 22, RED), T("dies", 18, DIM)).arrange(DOWN, buff=0.08)
        live = Line(LEFT * 2.5, RIGHT * 2.5, color=GREEN, stroke_width=10).move_to(line)
        born.next_to(live.get_start(), DOWN, buff=0.25)
        dies.next_to(live.get_end(), DOWN, buff=0.25)
        self.L(1, Create(line), GrowFromEdge(live, LEFT), [FadeIn(born), FadeIn(dies)])
        kinds = VGroup(chip("automatic", YELLOW), chip("static", BLUE), chip("thread", PURPLE),
                       chip("dynamic", RED)).arrange(RIGHT, buff=0.4).shift(DOWN * 0.9)
        self.L(2, LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in kinds], lag_ratio=0.3, run_time=1.6))
        more = T("+ members  ·  temporaries  ·  a real leak", 24, FG).next_to(kinds, DOWN, buff=0.3)
        self.L(3, FadeIn(more, shift=UP * 0.2))
        env = T("GCC 13.3  ·  Ubuntu 24.04 (WSL)  ·  valgrind 3.22  ·  all output is real", 20, GREEN)
        env.next_to(more, DOWN, buff=0.25)
        self.L(4, FadeIn(env, shift=UP * 0.2))


class Tracer(Sec):
    SID = "tracer"

    def body(self):
        t = title("The running example: Tracer")
        c = code(TRACER_H, 22, head="demo/tracer.h (reformatted)").next_to(t, DOWN, buff=0.35)
        c.to_edge(LEFT, buff=0.8)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[4])
        self.L(1, Create(b))
        c.to_edge(LEFT, buff=0.8)
        c.set_x(0)
        n1 = T("ctor: prints when born", 26, GREEN)
        n2 = T("dtor: prints when destroyed", 26, RED)
        VGroup(n1, n2).arrange(RIGHT, buff=1.0).next_to(c, DOWN, buff=0.35)
        b2 = VGroup(hl(VGroup(*c.lines[5:8]), GREEN), hl(c.lines[8], RED))
        self.L(2, [Transform(b, b2), FadeIn(n1), FadeIn(n2)])
        self.L(3, Indicate(n1), Indicate(n2))
        b3 = hl(c.lines[5], YELLOW)
        self.L(4, [FadeOut(b), Create(b3)])


class Terms(Sec):
    SID = "terms"

    def body(self):
        t = title("Storage vs lifetime")
        self.add(t)
        a = chip("storage duration", BLUE, 26)
        b = chip("lifetime", GREEN, 26)
        VGroup(a, b).arrange(RIGHT, buff=1.4).next_to(t, DOWN, buff=0.5)
        self.L(0, FadeIn(a), FadeIn(b))
        st = Rectangle(width=11, height=0.7, color=BLUE, fill_color=BLUE, fill_opacity=0.25).shift(DOWN * 0.2)
        stl = T("bytes reserved", 20, BLUE).next_to(st, UP, buff=0.12).align_to(st, LEFT)
        self.L(1, [GrowFromEdge(st, LEFT), FadeIn(stl)], Indicate(a))
        lf = Rectangle(width=7, height=0.4, color=GREEN, fill_color=GREEN, fill_opacity=0.7).move_to(st)
        lfl = T("object usable", 20, GREEN).next_to(st, UP, buff=0.12).set_x(lf.get_x())
        self.L(2, [GrowFromEdge(lf, LEFT), FadeIn(lfl)], Indicate(b))
        s1 = VGroup(T("begins", 20, GREEN), T("initialization complete", 18, DIM)).arrange(DOWN, buff=0.05)
        s1.next_to(lf.get_corner(DOWN + LEFT), DOWN, buff=0.35)
        tick1 = Line(lf.get_corner(DOWN + LEFT), lf.get_corner(DOWN + LEFT) + DOWN * 0.3, color=GREEN)
        ref = T("[basic.life]", 22, YELLOW, mono=True).to_edge(DOWN, buff=1.55).to_edge(RIGHT, buff=0.8)
        self.L(3, [Create(tick1), FadeIn(s1), FadeIn(ref)])
        s2 = VGroup(T("ends", 20, RED), T("destructor call starts", 18, DIM)).arrange(DOWN, buff=0.05)
        s2.next_to(lf.get_corner(DOWN + RIGHT), DOWN, buff=0.35)
        tick2 = Line(lf.get_corner(DOWN + RIGHT), lf.get_corner(DOWN + RIGHT) + DOWN * 0.3, color=RED)
        self.L(4, [Create(tick2), FadeIn(s2)])
        g1 = Rectangle(width=2, height=0.7, color=YELLOW, stroke_width=4).align_to(st, LEFT).set_y(st.get_y())
        g2 = Rectangle(width=2, height=0.7, color=YELLOW, stroke_width=4).align_to(st, RIGHT).set_y(st.get_y())
        self.L(5, [Create(g1), Create(g2)])


class Durations(Sec):
    SID = "durations"

    def body(self):
        t = title("Four storage durations", "[basic.stc]")
        specs = [("automatic", "local variables", "until the block exits", YELLOW),
                 ("static", "globals, static vars", "the whole program", BLUE),
                 ("thread", "thread_local vars", "as long as its thread", PURPLE),
                 ("dynamic", "new  /  delete", "until delete", RED)]
        cols = VGroup()
        for n, w, h, c in specs:
            b = box(n, 2.9, 1.0, DIM, size=26)
            d = VGroup(T(w, 20, FG), T(h, 18, DIM)).arrange(DOWN, buff=0.12).next_to(b, DOWN, buff=0.25)
            cols.add(VGroup(b, d))
        cols.arrange(RIGHT, buff=0.3, aligned_edge=UP).next_to(t, DOWN, buff=0.6)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(x[0]) for x in cols], lag_ratio=0.2, run_time=1.2))
        for i, (_, _, _, c) in enumerate(specs):
            self.L(i + 1, [cols[i][0][0].animate.set_stroke(c), FadeIn(cols[i][1], shift=UP * 0.15)])
        nx = chip("demo/storage.cpp: one Tracer in each", GREEN, 22).next_to(cols, DOWN, buff=0.6)
        self.L(5, FadeIn(nx, shift=UP * 0.2))


class Source(Sec):
    SID = "source"

    def body(self):
        t = title("storage.cpp")
        a = code(STOR_TOP, 19, head="demo/storage.cpp (excerpt, comments removed)")
        b = code(STOR_MAIN, 19, head="  ")
        two(a, b, t)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        h = hl(a.lines[3], BLUE)
        self.L(1, Create(h))
        self.L(2, Transform(h, hl(VGroup(*a.lines[5:9]), BLUE)))
        self.L(3, Transform(h, hl(a.lines[10], PURPLE)))
        self.L(4, Transform(h, hl(VGroup(*b.lines[2:7]), YELLOW)))
        self.L(5, Transform(h, hl(VGroup(*b.lines[7:13]), RED)))


class Automatic(Sec):
    SID = "automatic"

    def body(self):
        t = title("Automatic storage: scope")
        c = code(STOR_MAIN[:8], 24, head="demo/storage.cpp (excerpt)")
        o = out_panel(list(range(0, 8)), 24)
        two(c, o, t, buff=0.7)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(o))
        h1 = VGroup(hl(VGroup(c.lines[3], c.lines[4]), GREEN), hl(VGroup(o.at[3], o.at[4]), GREEN))
        self.L(1, Create(h1))
        h2 = VGroup(hl(c.lines[6], RED), hl(VGroup(o.at[6], o.at[7]), RED))
        self.L(2, Create(h2))
        st = VGroup(box("b", 1.8, 0.7, YELLOW, size=24), box("a", 1.8, 0.7, YELLOW, size=24)).arrange(DOWN, buff=0)
        lab = T("built last, dies first", 20, YELLOW).next_to(st, RIGHT, buff=0.3)
        grp = VGroup(st, lab).next_to(VGroup(c, o), DOWN, buff=0.35).set_x(0)
        self.L(3, FadeIn(st[1], shift=DOWN * 0.2), FadeIn(st[0], shift=DOWN * 0.2), FadeIn(lab))
        ways = T("end of block  ·  return  ·  break  ·  goto  ·  exception", 22, GREEN)
        ways.move_to(grp)
        self.L(4, [FadeOut(grp), FadeIn(ways)])
        fr = chip("RAII  ·  usually the stack frame", BLUE, 22).move_to(ways)
        self.L(5, [FadeOut(ways), FadeIn(fr)])


class Globals(Sec):
    SID = "globals"

    def body(self):
        t = title("Static storage: globals")
        o = out_panel([0, 1, 2, 16, 17, 18], 24)
        nm = term(["$ nm -C storage | grep ...   # shortened",
                   "0000000000001a53 t _GLOBAL__sub_I_global",
                   "0000000000004020 B global"], 20, head="bash  (WSL Ubuntu 24.04)")
        two(o, nm, t, buff=0.6)
        self.add(t)
        h = VGroup(hl(o.at[1], GREEN), hl(o.at[2], DIM))
        self.L(0, FadeIn(o), Create(h))
        self.L(1, Indicate(o.at[1], color=GREEN))
        hn = VGroup(hl(nm.lines[1], YELLOW), hl(nm.lines[2], BLUE))
        self.L(2, FadeIn(nm, shift=UP * 0.2), Create(hn))
        h18 = hl(o.at[18], RED)
        self.L(3, [FadeOut(h), FadeOut(hn), Create(h18)])
        fa = box("a.cpp", 3.4, 1.2, BLUE, size=24, sub="Tracer ga(...)")
        fb = box("b.cpp", 3.4, 1.2, BLUE, size=24, sub="uses ga in its init")
        row = VGroup(fa, fb).arrange(RIGHT, buff=2.6).move_to(UP * 0.4)
        ok = T("one file: definition order", 22, GREEN).next_to(row, UP, buff=0.35)
        self.L(4, [FadeOut(o), FadeOut(nm), FadeOut(h18)], [FadeIn(fa), FadeIn(ok)])
        ar = arrow(fb, fa, color=RED)
        q = T("which runs first?  unspecified", 24, RED).next_to(row, DOWN, buff=0.3)
        self.L(5, FadeIn(fb), GrowArrow(ar), FadeIn(q))
        fx = chip("static initialization order fiasco", RED, 24).next_to(q, DOWN, buff=0.45)
        self.L(6, FadeIn(fx, shift=UP * 0.2))


class StaticLocal(Sec):
    SID = "staticlocal"

    def body(self):
        t = title("Static storage: static locals")
        c = code(STOR_TOP[5:9] + [""] + STOR_MAIN[7:9], 22, head="demo/storage.cpp (excerpt)")
        o = out_panel([7, 8, 9, 10, 11, 16, 17, 18], 21)
        two(c, o, t, buff=0.7)
        self.add(t)
        h = hl(c.lines[1], BLUE)
        self.L(0, FadeIn(c), FadeIn(o), Create(h))
        ho = hl(VGroup(o.at[8], o.at[9]), GREEN)
        self.L(1, Create(ho))
        self.L(2, Transform(ho, hl(o.at[10], YELLOW)), Transform(h, hl(c.lines[6], YELLOW)))
        note = VGroup(T("storage: whole program", 22, BLUE), T("lifetime: from first call", 22, GREEN))
        note.arrange(DOWN, buff=0.12, aligned_edge=LEFT).next_to(c, DOWN, buff=0.4).align_to(c, LEFT)
        self.L(3, FadeIn(note, shift=UP * 0.2))
        ho2 = VGroup(hl(o.at[17], RED), hl(o.at[18], RED))
        lab = T("reverse of construction", 20, RED).next_to(o, DOWN, buff=0.25)
        self.L(4, [FadeOut(ho), FadeOut(h), Create(ho2), FadeIn(lab)])
        sg = code(["Tracer& instance() {", '    static Tracer t("singleton");', "    return t;", "}"],
                  20, head="demo/magic.cpp (excerpt)")
        sg.move_to(c).align_to(c, UP)
        self.L(5, [FadeOut(note), FadeOut(c), FadeIn(sg)])


class Magic(Sec):
    SID = "magic"

    def body(self):
        t = title("Magic statics")
        q = T("two threads, first call, same moment?", 28, YELLOW).next_to(t, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        rule = chip("C++11 [stmt.dcl]: one thread initializes, the others wait", GREEN, 22)
        rule.next_to(q, DOWN, buff=0.3)
        self.L(1, FadeIn(rule, shift=UP * 0.2))
        src = code(["Tracer& instance() {", '    static Tracer t("singleton");', "    return t;", "}"],
                   20, head="demo/magic.cpp (excerpt)")
        fast = term(["$ objdump -d --no-show-raw-insn -C magic.o   # shortened",
                     "0000000000000000 <instance()>:",
                     "  11:  movzbl 0x0(%rip),%eax",
                     "  18:  test   %al,%al",
                     "  1a:  je     30 <instance()+0x30>",
                     "  ...",
                     "  25:  ret"], 19, head="bash  (g++ -O2 -c magic.cpp)  ·  output shortened")
        sf = VGroup(src, fast).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        if sf.width > 13.2:
            sf.scale_to_fit_width(13.2)
        sf.next_to(rule, DOWN, buff=0.35).set_x(0)
        self.L(2, FadeIn(src, shift=UP * 0.2))
        hf = VGroup(hl(VGroup(*fast.lines[2:5]), YELLOW), hl(fast.lines[6], GREEN))
        self.L(3, FadeIn(fast, shift=UP * 0.2), Create(hf))
        rel = term(["$ objdump -dr --no-show-raw-insn -C magic.o | grep -E 'R_X86_64_PLT32|>:'",
                    "0000000000000000 <instance()>:",
                    "        42: R_X86_64_PLT32  __cxa_guard_acquire-0x4",
                    "        67: R_X86_64_PLT32  __printf_chk-0x4",
                    "        7d: R_X86_64_PLT32  __cxa_atexit-0x4",
                    "        85: R_X86_64_PLT32  __cxa_guard_release-0x4",
                    "0000000000000000 <Tracer::~Tracer()>:",
                    "        1a: R_X86_64_PLT32  __printf_chk-0x4",
                    "0000000000000000 <instance() [clone .cold]>:",
                    "         4: R_X86_64_PLT32  __cxa_guard_abort-0x4",
                    "         c: R_X86_64_PLT32  _Unwind_Resume-0x4"], 18)
        rel.next_to(t, DOWN, buff=0.35)
        hr = VGroup(hl(rel.lines[2], YELLOW), hl(rel.lines[4], BLUE), hl(rel.lines[5], YELLOW))
        self.L(4, [FadeOut(q), FadeOut(rule), FadeOut(src), FadeOut(fast), FadeOut(hf)],
               FadeIn(rel), Create(hr))
        self.L(5, Transform(hr, hl(VGroup(rel.lines[8], rel.lines[9]), RED)))
        nt = term(["$ g++ -O2 -fno-threadsafe-statics -c magic.cpp -o magic2.o",
                   "$ objdump -dr ... magic2.o | grep ...   # same grep",
                   "0000000000000000 <instance()>:",
                   "        3d: R_X86_64_PLT32  __printf_chk-0x4",
                   "        5a: R_X86_64_PLT32  __cxa_atexit-0x4"], 18)
        nt.next_to(t, DOWN, buff=0.35)
        warn = T("no guard calls: only if no thread can race", 24, RED).next_to(nt, DOWN, buff=0.4)
        self.L(6, [FadeOut(rel), FadeOut(hr), FadeIn(nt)], FadeIn(warn, shift=UP * 0.2))


class Exit(Sec):
    SID = "exit"

    def body(self):
        t = title("When the program ends")
        q = T("static destructors run at normal termination", 26, DIM).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(q))
        src = ['Tracer g1("g1");', 'Tracer g2("g2");', "",
               'Tracer& late() { static Tracer s("late static"); return s; }', "",
               "int main() {", '    std::printf("main starts\\n");', "    late();",
               '    Tracer a("automatic a");', '    std::printf("calling std::exit(0)\\n");',
               "    std::exit(0);", "}"]
        c = code(src, 19, head="demo/exitorder.cpp (excerpt)")
        o = term(["$ ./exitorder", "  ctor g1", "  ctor g2", "main starts", "  ctor late static",
                  "  ctor automatic a", "calling std::exit(0)", "  dtor late static", "  dtor g2",
                  "  dtor g1"], 19)
        g = VGroup(c, o).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        if g.width > 13.2:
            g.scale_to_fit_width(13.2)
        g.next_to(t, DOWN, buff=0.35).set_x(0)
        self.L(1, [FadeOut(q), FadeIn(c)], Create(hl(c.lines[10], RED)))
        h = VGroup(hl(VGroup(o.lines[1], o.lines[2]), GREEN), hl(o.lines[4], BLUE))
        self.L(2, FadeIn(o), Create(h))
        self.L(3, Transform(h, hl(VGroup(*o.lines[7:10]), RED)))
        miss = T("no  dtor automatic a", 24, YELLOW, weight="BOLD").next_to(o, DOWN, buff=0.3)
        self.L(4, [FadeOut(h), Create(hl(o.lines[5], YELLOW)), FadeIn(miss)])
        rows = VGroup(T("return from main: locals, then statics", 22, GREEN),
                      T("std::abort(): no destructors at all", 22, RED)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        rows.next_to(c, DOWN, buff=0.3).align_to(c, LEFT)
        if rows.get_bottom()[1] < -2.6:
            rows.shift(UP * (-2.6 - rows.get_bottom()[1]))
        self.L(5, FadeIn(rows, shift=UP * 0.2))


class ThreadLocal(Sec):
    SID = "threadlocal"

    def body(self):
        t = title("Thread storage: thread_local")
        o = out_panel([11, 12, 13, 14, 15, 16, 17], 22)
        o.next_to(t, DOWN, buff=0.35)
        self.add(t)
        h = hl(VGroup(o.at[13], o.at[14], o.at[15]), PURPLE)
        self.L(0, FadeIn(o), Create(h))
        lab = T("no ctor for main's copy: main never used it", 24, YELLOW).next_to(o, DOWN, buff=0.3)
        self.L(1, FadeIn(lab, shift=UP * 0.2))
        src = ['thread_local Tracer tl("tl");', "thread_local int counter = 0;", "",
               "void work(const char* who) {", "    for (int i = 0; i < 3; ++i) ++counter;",
               '    std::printf("  %s: counter = %d\\n", who, counter);', "}", "",
               "int main() {", '    std::printf("main starts\\n");', '    work("main");',
               "    std::thread t1([] {", '        std::printf("  t1 sees %s\\n", tl.name);',
               '        work("t1"); });', "    t1.join();",
               '    std::thread t2([] { work("t2"); });', "    t2.join();",
               '    std::printf("  main sees %s\\n", tl.name);',
               '    std::printf("main returns\\n");', "}"]
        c = code(src, 18, head="demo/threads.cpp (excerpt, reformatted)")
        r = term(["$ ./threads", "main starts", "  main: counter = 3", "  ctor tl", "  t1 sees tl",
                  "  t1: counter = 3", "  dtor tl", "  t2: counter = 3", "  ctor tl", "  main sees tl",
                  "main returns", "  dtor tl"], 19)
        two(c, r, t, buff=0.4)
        self.L(2, [FadeOut(o), FadeOut(h), FadeOut(lab)], [FadeIn(c), FadeIn(r)])
        hc = VGroup(hl(r.lines[2], YELLOW), hl(r.lines[5], YELLOW), hl(r.lines[7], YELLOW))
        self.L(3, Create(hc))
        self.L(4, Transform(hc, hl(VGroup(*r.lines[3:7]), PURPLE)))
        self.L(5, Transform(hc, hl(r.lines[7], GREEN)), Indicate(c.lines[15], color=GREEN))
        lz = VGroup(T("GCC: a TLS wrapper function", 26, PURPLE), T("constructs it on first use", 26, PURPLE),
                    T("in each thread", 26, PURPLE), T("(the standard allows deferring)", 20, DIM))
        lz.arrange(DOWN, buff=0.15).move_to(c)
        self.L(6, [Transform(hc, hl(VGroup(r.lines[8], r.lines[9], r.lines[11]), PURPLE)), FadeOut(c)], FadeIn(lz))


class Dynamic(Sec):
    SID = "dynamic"

    def body(self):
        t = title("Dynamic storage: new and delete")
        e1 = T('new Tracer("heap")', 26, YELLOW, mono=True)
        n1 = box("operator new", 3.4, 1.0, BLUE, size=22, sub="raw memory")
        n2 = box("constructor", 3.4, 1.0, GREEN, size=22, sub="object is alive")
        e2 = T("delete p", 26, YELLOW, mono=True)
        d1 = box("destructor", 3.4, 1.0, RED, size=22, sub="object is gone")
        d2 = box("operator delete", 3.4, 1.0, BLUE, size=22, sub="memory returned")
        y1, y2 = 2.0, 0.8
        for m, x, y in ((n1, 0.4, y1), (n2, 4.6, y1), (d1, 0.4, y2), (d2, 4.6, y2)):
            m.move_to([x, y, 0])
        e1.to_edge(LEFT, buff=0.7).set_y(y1)
        e2.to_edge(LEFT, buff=0.7).set_y(y2)
        self.add(t)
        self.L(0, FadeIn(e1))
        self.L(1, FadeIn(n1), GrowArrow(arrow(n1, n2)), FadeIn(n2))
        self.L(2, FadeIn(e2), FadeIn(d1), GrowArrow(arrow(d1, d2)), FadeIn(d2))
        o = out_panel([10, 11, 12, 13], 20)
        c = code(STOR_MAIN[9:11], 20, head="demo/storage.cpp (excerpt)")
        g = VGroup(c, o).arrange(RIGHT, buff=0.6, aligned_edge=UP).next_to(d1, DOWN, buff=0.35).set_x(0)
        self.L(3, FadeIn(g), Create(hl(VGroup(o.at[11], o.at[12]), GREEN)))
        nope = VGroup(T("no scope, no thread exit,", 22, RED), T("not even main ends it", 22, RED)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        nope.next_to(c, DOWN, buff=0.3).align_to(c, LEFT)
        self.L(4, FadeIn(nope, shift=UP * 0.2))
        lk = chip("forget delete  =  leak", RED, 22).next_to(c, DOWN, buff=0.25).align_to(c, LEFT)
        self.L(5, [FadeOut(nope), FadeIn(lk)])


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("A real leak, found by valgrind")
        src = ['#include "tracer.h"', "", "int main() {", '    Tracer* p = new Tracer("leaked");',
               '    Tracer* q = new Tracer("freed");', "    delete q;", "    (void)p;   // forgot delete p", "}"]
        c = code(src, 20, head="demo/leak.cpp")
        r = term(["$ g++ -std=c++20 -g -O0 leak.cpp -o leak", "$ ./leak", "  ctor leaked", "  ctor freed",
                  "  dtor freed"], 20)
        two(c, r, t, buff=0.5)
        self.add(t)
        h0 = hl(c.lines[3], RED)
        self.L(0, FadeIn(c), Create(h0))
        self.L(1, FadeIn(r), Indicate(r.lines[2], color=RED))
        v = term(["$ valgrind --leak-check=full ./leak",
                  "==6268== HEAP SUMMARY:",
                  "==6268==     in use at exit: 8 bytes in 1 blocks",
                  "==6268==   total heap usage: 4 allocs, 3 frees, 77,840 bytes allocated",
                  "==6268== 8 bytes in 1 blocks are definitely lost in loss record 1 of 1",
                  "==6268==    at 0x4846FA3: operator new(unsigned long) (in /usr/libexec/...)",
                  "==6268==    by 0x1091C3: main (leak.cpp:4)",
                  "==6268== LEAK SUMMARY:",
                  "==6268==    definitely lost: 8 bytes in 1 blocks"], 18,
                 head="bash  (WSL Ubuntu 24.04, valgrind 3.22)  ·  output shortened")
        v.next_to(t, DOWN, buff=0.35)
        self.L(2, [FadeOut(c), FadeOut(r), FadeOut(h0)], FadeIn(v, shift=UP * 0.2))
        h = hl(v.lines[2], RED)
        self.L(3, Create(h))
        self.L(4, Transform(h, hl(v.lines[6], YELLOW)))
        self.L(5, Transform(h, hl(v.lines[3], BLUE)))
        fx = code(['auto p = std::make_unique<Tracer>("owned");   // deleted for you'], 20,
                  head="the fix (hand-written)").next_to(v, DOWN, buff=0.3)
        self.L(6, [FadeOut(h), FadeIn(fx, shift=UP * 0.2)])


MEMBERS = ["struct Base {", '    Tracer t{"Base"};', "};", "",
           "struct Widget : Base {", '    Tracer y{"member y"};', '    Tracer x{"member x"};',
           '    Widget() : x("member x"), y("member y") {', '        std::printf("  Widget body\\n");', "    }",
           '    ~Widget() { std::printf("  ~Widget body\\n"); }', "};", "",
           "int main() {", "    Widget w;", '    std::printf("--- end of main\\n");', "}"]
MEM_OUT = ["$ ./members", "  ctor Base", "  ctor member y", "  ctor member x", "  Widget body",
           "--- end of main", "  ~Widget body", "  dtor member x", "  dtor member y", "  dtor Base"]


class Members(Sec):
    SID = "members"

    def body(self):
        t = title("Bases and members")
        q = T("when are bases and members built?", 28, YELLOW).next_to(t, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(q))
        c = code(MEMBERS, 18, head="demo/members.cpp (excerpt, reformatted)")
        o = term(MEM_OUT, 20)
        two(c, o, t, buff=0.5)
        h = VGroup(hl(c.lines[4], BLUE), hl(VGroup(c.lines[5], c.lines[6]), YELLOW))
        self.L(1, [FadeOut(q), FadeIn(c)], Create(h))
        ho = hl(VGroup(*o.lines[1:5]), GREEN)
        nums = VGroup(*[T(s, 20, GREEN).next_to(ho, RIGHT, buff=0.2).set_y(o.lines[i].get_y())
                        for s, i in (("1 base", 1), ("2 members", 2), ("3 body", 4))])
        self.L(2, [FadeOut(h), FadeIn(o)], [Create(ho), FadeIn(nums)])
        ho2 = hl(VGroup(*o.lines[6:10]), RED)
        self.L(3, Create(ho2))
        note = VGroup(T("in both bodies:", 22, FG), T("everything is alive", 22, GREEN)).arrange(DOWN, buff=0.1)
        note.next_to(o, DOWN, buff=0.35)
        self.L(4, FadeIn(note, shift=UP * 0.2))


class Reorder(Sec):
    SID = "reorder"

    def body(self):
        t = title("Initializer order is not yours")
        c = code(MEMBERS[4:8], 20, head="demo/members.cpp (excerpt)")
        o = term(MEM_OUT[:4], 20, head="bash  ·  output shortened")
        two(c, o, t, buff=0.5)
        self.add(t)
        self.L(0, FadeIn(c), Create(hl(c.lines[3], YELLOW)))
        self.L(1, FadeIn(o), Create(hl(VGroup(o.lines[2], o.lines[3]), GREEN)))
        win = T("declaration order wins", 28, GREEN, weight="BOLD").next_to(VGroup(c, o), DOWN, buff=0.35)
        self.L(2, FadeIn(win, shift=UP * 0.2))
        w = term(["$ g++ -std=c++20 -Wall members.cpp -o members",
                  "members.cpp: In constructor 'Widget::Widget()':",
                  "members.cpp:9:12: warning: 'Widget::x' will be initialized after [-Wreorder]",
                  "members.cpp:8:12: warning:   'Tracer Widget::y' [-Wreorder]",
                  "members.cpp:11:5: warning:   when initialized here [-Wreorder]"], 18,
                 head="bash  (WSL Ubuntu 24.04, GCC 13.3)  ·  source excerpts removed")
        w.next_to(VGroup(c, o), DOWN, buff=0.35)
        self.L(3, [FadeOut(win), FadeIn(w, shift=UP * 0.2)])
        risk = code(['    Widget() : y(x.name), x("member x") {}   // y reads x: not built yet'], 20,
                    head="the danger (hand-written)").next_to(VGroup(c, o), DOWN, buff=0.4)
        self.L(4, [FadeOut(w), FadeIn(risk)])
        tip = chip("habit: initialize in declaration order", GREEN, 22).next_to(risk, DOWN, buff=0.25)
        self.L(5, FadeIn(tip, shift=UP * 0.2))


TEMPS = ['Tracer make(const char* n) { return Tracer(n); }', "", "int main() {",
         '    std::printf("1: plain temporary\\n");', '    make("temp");',
         '    std::printf("1: next statement\\n");', "",
         '    std::printf("2: bound to const&\\n");', '    const Tracer& r = make("extended");',
         '    std::printf("2: still alive: %s\\n", r.name);', "",
         '    std::printf("3: end of main\\n");', "}"]
TEMP_OUT = ["$ ./temps", "1: plain temporary", "  ctor temp", "  dtor temp", "1: next statement",
            "2: bound to const&", "  ctor extended", "2: still alive: extended", "3: end of main",
            "  dtor extended"]


class Temps(Sec):
    SID = "temps"

    def body(self):
        t = title("Temporaries")
        c = code(TEMPS, 19, head="demo/temps.cpp (excerpt)")
        o = term(TEMP_OUT, 20)
        two(c, o, t, buff=0.5)
        self.add(t)
        h = hl(c.lines[0], BLUE)
        self.L(0, FadeIn(c), Create(h))
        self.L(1, Transform(h, hl(c.lines[4], YELLOW)))
        ho = hl(VGroup(o.lines[2], o.lines[3]), YELLOW)
        self.L(2, FadeIn(o), Create(ho), Indicate(o.lines[4]))
        rule = VGroup(T("dies at the end of the", 24, YELLOW), T("full expression  ( ; )", 24, YELLOW)).arrange(DOWN, buff=0.1)
        rule.next_to(o, DOWN, buff=0.35)
        self.L(3, FadeIn(rule, shift=UP * 0.2))
        one = VGroup(T("1 ctor, 1 dtor: no copy", 24, GREEN), T("(C++17 prvalue)", 22, GREEN)).arrange(DOWN, buff=0.1).move_to(rule)
        self.L(4, [FadeOut(rule), FadeIn(one)])


class Extend(Sec):
    SID = "extend"

    def body(self):
        t = title("Lifetime extension")
        c = code(TEMPS, 19, head="demo/temps.cpp (excerpt)")
        o = term(TEMP_OUT, 20)
        two(c, o, t, buff=0.5)
        self.add(t, c, o)
        h = hl(c.lines[8], GREEN)
        self.L(0, Create(h))
        ho = hl(o.lines[7], GREEN)
        self.L(1, Create(ho))
        self.L(2, Transform(ho, hl(o.lines[9], RED)), Indicate(c.lines[12]))
        note = VGroup(T("also T&&", 22, YELLOW), T("only when bound directly", 22, YELLOW),
                      T("to a local reference", 22, YELLOW)).arrange(DOWN, buff=0.08)
        note.next_to(o, DOWN, buff=0.3)
        self.L(3, FadeIn(note, shift=UP * 0.2))
        dc = code(["const Tracer& pass(const Tracer& t) { return t; }", "",
                   "const Tracer& r = pass(make(\"temp\"));",
                   'std::printf("A: r is now dangling\\n");'], 20, head="demo/dangle.cpp (excerpt)")
        dr = term(["$ ./dangle", "A: extension does not pass through a function", "  ctor temp",
                   "  dtor temp", "A: r is now dangling"], 20)
        g = VGroup(dc, dr).arrange(DOWN, buff=0.35, aligned_edge=LEFT).next_to(t, DOWN, buff=0.35).set_x(0)
        self.L(4, [FadeOut(c), FadeOut(o), FadeOut(h), FadeOut(ho), FadeOut(note)], FadeIn(dc))
        self.L(5, FadeIn(dr), Create(hl(VGroup(dr.lines[3], dr.lines[4]), RED)))


class Dangle(Sec):
    SID = "dangle"

    def body(self):
        t = title("The classic bug: dangling references")
        c = code(["const Tracer& bad() {", '    Tracer t("local");', "    return t;   // reference to a dead object",
                  "}"], 22, head="demo/dangle.cpp (excerpt)")
        c.next_to(t, DOWN, buff=0.4).to_edge(LEFT, buff=0.7)
        self.add(t)
        self.L(0, FadeIn(c))
        h = hl(VGroup(c.lines[1], c.lines[2]), RED)
        self.L(1, Create(h))
        side = lambda *ls: VGroup(*[T(x, 24, col) for x, col in ls]).arrange(DOWN, buff=0.12).next_to(c, RIGHT, buff=0.6)
        dead = side(("t dies here:", RED), ("the caller gets a", RED), ("reference to nothing", RED))
        self.L(2, FadeIn(dead))
        w = term(["$ g++ -std=c++20 -Wall -O0 dangle.cpp -o dangle",
                  "dangle.cpp: In function 'const Tracer& bad()':",
                  "dangle.cpp:8:12: warning: reference to local variable 't' returned [-Wreturn-local-addr]",
                  "dangle.cpp:7:12: note: declared here"], 18,
                 head="bash  (WSL Ubuntu 24.04, GCC 13.3)  ·  source excerpts removed")
        w.next_to(c, DOWN, buff=0.4).set_x(0)
        self.L(3, FadeIn(w, shift=UP * 0.2), Create(hl(w.lines[2], YELLOW)))
        an = side(("pass(make(...)):", PURPLE), ("no warning", PURPLE), ("AddressSanitizer", PURPLE),
                  ("finds more at run time", PURPLE))
        self.L(4, [FadeOut(dead), FadeIn(an)])
        rule = side(("never let a reference", GREEN), ("outlive its object", GREEN))
        self.L(5, [FadeOut(an), FadeIn(rule)])


class Symbols(Sec):
    SID = "symbols"

    def body(self):
        t = title("Where they live in the binary")
        lines = ['$ nm -C storage | grep -E "Tracer|guard|tl$|global$|local$"',
                 "0000000000001a53 t _GLOBAL__sub_I_global",
                 "0000000000004030 b guard variable for f()::local",
                 "00000000000018c2 T TLS init function for tl",
                 "0000000000001b9c t TLS wrapper function for tl",
                 "0000000000004028 b f()::local",
                 "0000000000000008 b __tls_guard",
                 "0000000000004020 B global",
                 "0000000000000000 B tl"]
        o = term(lines, 19, head="bash  (WSL Ubuntu 24.04)  ·  output shortened")
        o.next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(o, shift=UP * 0.2))
        h = VGroup(hl(o.lines[7], BLUE), hl(o.lines[5], BLUE))
        self.L(1, Create(h))
        self.L(2, Transform(h, hl(o.lines[2], YELLOW)))
        self.L(3, Transform(h, VGroup(hl(o.lines[8], PURPLE), hl(VGroup(o.lines[3], o.lines[4]), PURPLE))))
        a = chip("automatic: no symbol, a stack offset", YELLOW, 20)
        d = chip("dynamic: no symbol, wherever new found memory", RED, 20)
        VGroup(a, d).arrange(RIGHT, buff=0.3).next_to(o, DOWN, buff=0.3).set_x(0)
        self.L(4, [FadeOut(h), FadeIn(a)])
        self.L(5, FadeIn(d))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("storage vs life", "memory reserved  vs  object alive", FG),
                ("automatic", "end of scope, reverse order", YELLOW),
                ("static", "globals before/after main; static locals lazy + thread safe", BLUE),
                ("thread / dynamic", "one per thread  ·  until delete (or leak)", PURPLE),
                ("members / temps", "bases, then declaration order  ·  die at ;  unless const&", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 3.2, 0.7, c, size=22), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT).next_to(t, DOWN, buff=0.35)
        if g.width > 13.2:
            g.scale_to_fit_width(13.2)
        g.set_x(0)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp03: value categories (lvalue, prvalue, xvalue)", BLUE, 22).next_to(g, DOWN, buff=0.35)
        self.L(5, FadeIn(nx, shift=UP * 0.2))
