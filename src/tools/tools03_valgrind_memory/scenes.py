"""tools03 scenes. Terminal text is copied from demo/out.txt (the full run of demo/run.sh
on a small VPS: Ubuntu 24.04, kernel 6.8, GCC 13.3, clang 18.1, valgrind 3.22).
Panels that drop lines or cut long lines say "shortened" in their header."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, GCC 13.3, clang 18, valgrind 3.22)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5

OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def block(cmd):
    """The command line '$ cmd' and everything it printed (trailing blanks dropped)."""
    i = OUT.index("$ " + cmd)
    j = i + 1
    while j < len(OUT) and not OUT[j].startswith("$ "):
        j += 1
    b = OUT[i:j]
    while b and not b[-1].strip():
        b.pop()
    return b


def cut(lines, n=86):
    return [l if len(l) <= n else l[:n - 3] + "..." for l in lines]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def c_(lines, size=20, head=None):
    return code(lines, size, head=head, language="c")


def swap(b, new):
    return Transform(b, new)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def src(name, a, b):
    """Lines a..b (1-based, inclusive) of a demo source file."""
    return Path("demo", name).read_text(encoding="utf-8").splitlines()[a - 1:b]


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  03", 20, BLUE, weight="BOLD")
        big = T("Memory debugging", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        silent = chip("memory bugs: right output, passing tests", DIM, 20).next_to(bar, DOWN, buff=0.4)
        later = chip("... until a crash, garbage, or out of memory", RED, 20).next_to(silent, DOWN, buff=0.2)
        tools = VGroup(*[chip(s, c, 20) for s, c in (("Valgrind memcheck", BLUE), ("AddressSanitizer", PURPLE))]).arrange(RIGHT, buff=0.3)
        tools.next_to(later, DOWN, buff=0.3)
        more = VGroup(*[chip(s, YELLOW, 20) for s in ("catches and misses", "massif", "the cost")]).arrange(RIGHT, buff=0.3)
        more.next_to(tools, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  GCC 13  ·  clang 18  ·  Valgrind 3.22  ·  all output is real", 19, GREEN)
        env.next_to(more, DOWN, buff=0.35)
        fit(VGroup(card, bar, silent, later, tools, more, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(silent, shift=UP * 0.2))
        self.L(2, FadeIn(later, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in tools], lag_ratio=0.3, run_time=1.2))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in more], lag_ratio=0.3, run_time=1.4))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- program
class Program(Sec):
    SID = "program"

    def body(self):
        t = title("The program: a tiny inventory")
        a = fit(c_(src("inventory.c", 11, 20), 22, head="demo/inventory.c, lines 11-20"))
        b = fit(c_(src("inventory.c", 22, 35), 20, head="demo/inventory.c, lines 22-35"))
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        self.L(1, Create(h := hl(a.lines[2], BLUE)))
        self.L(2, swap(h, hl(a.lines[8], RED)))
        self.L(3, FadeOut(h), [FadeOut(a), FadeIn(b)], Create(h2 := hl(b.lines[4], BLUE)))
        self.L(4, swap(h2, hl(VGroup(*b.lines[10:12]), RED)))


# ---------------------------------------------------------------- silent
class Silent(Sec):
    SID = "silent"

    def body(self):
        t = title("A normal run shows nothing")
        lines = block("gcc -g -O0 -Wall inventory.c -o inventory") + [""] + block("./inventory")
        tm = term(lines, 22, head=ENV)
        notes = VGroup(chip("no warning from -Wall", DIM, 20), chip("3 x 10, 20, 30 = 60: correct", GREEN, 20),
                       chip("counts[3] read malloc's padding: it was 0", YELLOW, 20),
                       chip("19 bytes leaked, then the process exits", YELLOW, 20),
                       chip("we need tools that check every access", BLUE, 22))
        notes.arrange(DOWN, buff=0.2)
        fit(VGroup(tm, notes).arrange(DOWN, buff=0.35))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 2), FadeIn(notes[0], shift=UP * 0.2))
        self.L(2, show(tm, 2, 4), FadeIn(notes[1], shift=UP * 0.2))
        self.L(3, FadeIn(notes[2], shift=UP * 0.2))
        self.L(4, FadeIn(notes[3], shift=UP * 0.2))
        self.L(5, FadeIn(notes[4], shift=UP * 0.2))


# ---------------------------------------------------------------- two ways
class TwoWays(Sec):
    SID = "two_ways"

    def body(self):
        t = title("Two ways to check every access")
        vg = VGroup(box("your binary", 2.6, 0.8, DIM, size=20),
                    box("Valgrind: translate a block,\nadd checks, run it", 4.2, 1.2, BLUE, size=19),
                    box("synthetic CPU", 2.6, 0.8, BLUE, size=20)).arrange(RIGHT, buff=0.6)
        va = VGroup(arrow(vg[0], vg[1]), arrow(vg[1], vg[2]))
        vnote = chip("no rebuild, sees libraries too  ·  20-30x slower (quick start)", BLUE, 18)
        asn = VGroup(box("your source", 2.6, 0.8, DIM, size=20),
                     box("compiler inserts checks\n-fsanitize=address", 4.2, 1.2, PURPLE, size=19),
                     box("checked binary", 2.6, 0.8, PURPLE, size=20)).arrange(RIGHT, buff=0.6)
        aa = VGroup(arrow(asn[0], asn[1]), arrow(asn[1], asn[2]))
        anote = chip("needs a rebuild  ·  typical slowdown 2x (clang docs)", PURPLE, 18)
        g = VGroup(VGroup(vg, va), vnote, VGroup(asn, aa), anote).arrange(DOWN, buff=0.35)
        fit(g)
        va.become(VGroup(arrow(vg[0], vg[1]), arrow(vg[1], vg[2])))
        aa.become(VGroup(arrow(asn[0], asn[1]), arrow(asn[1], asn[2])))
        self.add(t)
        self.L(0, FadeIn(vg[0]), FadeIn(asn[0]))
        self.L(1, GrowArrow(va[0]), FadeIn(vg[1]), GrowArrow(va[1]), FadeIn(vg[2]))
        self.L(2, FadeIn(vnote, shift=UP * 0.2))
        self.L(3, Indicate(vnote, color=YELLOW))
        self.L(4, GrowArrow(aa[0]), FadeIn(asn[1]), GrowArrow(aa[1]), FadeIn(asn[2]))
        self.L(5, FadeIn(anote, shift=UP * 0.2))


# ---------------------------------------------------------------- memcheck: invalid read
VG = block("valgrind --leak-check=full ./inventory")


class MemcheckRead(Sec):
    SID = "memcheck_read"

    def body(self):
        t = title("memcheck: the invalid read")
        tm = term(VG[:13], 19, head=ENV + "  # first 13 lines")
        fit(tm)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 6), Create(h := hl(VGroup(*tm.lines[1:5]), DIM)))
        self.L(2, show(tm, 6, 7), swap(h, hl(tm.lines[6], RED)))
        self.L(3, show(tm, 7, 8), swap(h, hl(tm.lines[7], YELLOW)))
        self.L(4, show(tm, 8, 13), swap(h, hl(VGroup(*tm.lines[8:11]), YELLOW)))
        self.L(5, Indicate(tm.lines[8], color=RED))


# ---------------------------------------------------------------- memcheck: the leak
class MemcheckLeak(Sec):
    SID = "memcheck_leak"

    def body(self):
        t = title("memcheck: the leak")
        lines = VG[12:28] + VG[-1:]
        tm = term(["$ valgrind --leak-check=full ./inventory   # continued"] + lines, 18, head=SHORT)
        fit(tm)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 4))
        self.L(1, show(tm, 4, 7), Create(h := hl(VGroup(*tm.lines[4:6]), YELLOW)))
        self.L(2, show(tm, 7, 8), swap(h, hl(tm.lines[7], RED)))
        self.L(3, show(tm, 8, 12), swap(h, hl(VGroup(*tm.lines[8:12]), YELLOW)))
        nm = chip('"bolts" "nuts" "washers" + 3 x NUL = 6 + 5 + 8 = 19', GREEN, 18).move_to([3.2, -0.8, 0])
        self.L(4, FadeOut(h), FadeIn(nm, shift=LEFT * 0.2))
        ec = chip("CI: --error-exitcode=1", BLUE, 18).next_to(nm, DOWN, buff=0.2)
        self.L(5, show(tm, 12, len(lines) + 1), FadeOut(nm), FadeIn(ec), Create(hl(tm.lines[-1], RED)))


# ---------------------------------------------------------------- leak kinds
class LeakKinds(Sec):
    SID = "leak_kinds"

    def body(self):
        t = title("Four kinds of leaked blocks")
        rows = [("definitely lost", "no pointer to the block anywhere: a real leak", RED),
                ("indirectly lost", "only pointed to by blocks that are lost", YELLOW),
                ("possibly lost", "only a pointer into the middle of the block", PURPLE),
                ("still reachable", "a pointer still exists at exit (often a global)", DIM)]
        g = VGroup(*[VGroup(box(a, 3.4, 0.8, c, size=21), T(b, 21)).arrange(RIGHT, buff=0.4) for a, b, c in rows])
        g.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for k, r in enumerate(g):
            self.L(k + 1, FadeIn(r, shift=RIGHT * 0.2))


# ---------------------------------------------------------------- fixed
class Fixed(Sec):
    SID = "fixed"

    def body(self):
        t = title("The fix, and a clean report")
        c = c_(src("inventory_fixed.c", 18, 21) + ["..."] + src("inventory_fixed.c", 33, 34), 20,
               head="demo/inventory_fixed.c (excerpt)")
        vg = block("valgrind --leak-check=full ./inventory_fixed")
        tm = term([vg[0]] + vg[6:], 18, head=SHORT)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(h := hl(c.lines[1], GREEN)))
        self.L(2, swap(h, hl(c.lines[5], GREEN)))
        self.L(3, FadeOut(h), FadeIn(tm), show(tm, 0, len(tm.lines) - 2), Create(h2 := hl(tm.lines[7], GREEN)))
        self.L(4, show(tm, len(tm.lines) - 2, len(tm.lines)), swap(h2, VGroup(hl(tm.lines[5], GREEN), hl(tm.lines[-1], GREEN))))


# ---------------------------------------------------------------- how memcheck works
class HowMemcheck(Sec):
    SID = "how_memcheck"

    def body(self):
        t = title("How memcheck knows: shadow memory")
        mem = cells(["10", "20", "30", "?", "·", "·", "·", "·"], w=1.2, h=0.7, size=20)
        cap = T("the counts block: 3 ints written, then what follows it", 18, DIM)
        abits = VGroup(*[T(s, 20, GREEN if s == "yes" else RED, mono=True) for s in ["yes"] * 3 + ["no"] * 5])
        vbits = VGroup(*[T(s, 20, GREEN if s == "def" else YELLOW, mono=True) for s in ["def"] * 3 + ["-"] * 5])
        for row in (abits, vbits):
            for k, m in enumerate(row):
                m.move_to(mem[k]).shift(DOWN * (0.9 if row is abits else 1.6))
        ala = T("A bits: may the program touch it?", 18, GREEN)
        vla = T("V bits: was it written with a defined value?", 18, YELLOW)
        grid = VGroup(cap, mem, abits, vbits)
        cap.next_to(mem, UP, buff=0.2)
        ala.next_to(abits, RIGHT, buff=0.3)
        vla.next_to(vbits, RIGHT, buff=0.3)
        rule = chip("copying junk is fine; a branch, an address or a syscall on it is reported", BLUE, 18)
        g = VGroup(grid, ala, vla, rule)
        rule.next_to(VGroup(grid, ala, vla), DOWN, buff=0.45)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(cap), LaggedStart(*[FadeIn(c) for c in mem], lag_ratio=0.1, run_time=1.2))
        self.L(1, LaggedStart(*[FadeIn(m) for m in abits], lag_ratio=0.1, run_time=1.0), FadeIn(ala))
        self.L(2, Indicate(VGroup(*abits[3:]), color=RED))
        self.L(3, LaggedStart(*[FadeIn(m) for m in vbits], lag_ratio=0.1, run_time=1.0), FadeIn(vla))
        self.L(4, FadeIn(rule, shift=UP * 0.2))
        self.L(5, Indicate(rule, color=YELLOW))


# ---------------------------------------------------------------- ASan report
AS = block("./inventory_asan")


class AsanReport(Sec):
    SID = "asan_report"

    def body(self):
        t = title("AddressSanitizer: the same bug")
        lines = ["$ gcc -g -O0 -fsanitize=address inventory.c -o inventory_asan"] + AS[:13]
        tm = term(cut(lines, 78), 17, head=ENV + "  # shortened: first lines, long lines cut")
        fit(tm)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, show(tm, 2, 5), Create(h := hl(VGroup(*tm.lines[3:5]), RED)))
        self.L(2, show(tm, 5, 9), swap(h, hl(tm.lines[5], YELLOW)))
        self.L(3, show(tm, 9, 14), swap(h, VGroup(hl(tm.lines[10], YELLOW), hl(tm.lines[13], YELLOW))))
        miss = chip("no leak report, no '3 items' line: it stopped here", RED, 20)
        miss.next_to(tm, DOWN, buff=0.2)
        if miss.get_bottom()[1] < BOT:
            miss.shift(UP * (BOT - miss.get_bottom()[1]))
        self.L(4, FadeOut(h), FadeIn(miss, shift=UP * 0.2))


# ---------------------------------------------------------------- shadow bytes
class Shadow(Sec):
    SID = "shadow"

    def body(self):
        t = title("ASan's shadow memory")
        sh = [l for l in AS if l.startswith("=>")][0]
        line = T(sh, 22, FG, mono=True)
        legend = T("one shadow byte = 8 bytes of memory", 20, DIM)
        top = VGroup(line, legend).arrange(DOWN, buff=0.2)
        byte_row = VGroup(*[box(s, 1.6, 0.8, c, size=20, sub=d, subsize=13) for s, c, d in (
            ("fa", RED, "redzone"), ("fa", RED, "redzone"), ("00", GREEN, "8 bytes ok"),
            ("04", YELLOW, "first 4 ok"), ("fa", RED, "redzone"), ("fa", RED, "redzone"))]).arrange(RIGHT, buff=0.08)
        lab = T("counts = 12 bytes  =  one 00  +  one 04", 20, GREEN).next_to(byte_row, DOWN, buff=0.25)
        hit = T("read of counts[3]: bytes 12..15 -> the [04] group, past its 4 valid bytes", 19, RED)
        rule = chip("every load/store: look up its shadow byte first", BLUE, 20)
        g = VGroup(top, VGroup(byte_row, lab), hit, rule).arrange(DOWN, buff=0.35)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(line))
        self.L(1, FadeIn(legend), FadeIn(byte_row[2]))
        self.L(2, FadeIn(byte_row[3]), FadeIn(lab))
        self.L(3, LaggedStart(*[FadeIn(byte_row[k]) for k in (0, 1, 4, 5)], lag_ratio=0.2, run_time=1.0))
        self.L(4, FadeIn(hit, shift=UP * 0.2), Indicate(byte_row[3], color=RED))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- ASan: recover + LeakSanitizer
AS2 = block("ASAN_OPTIONS=halt_on_error=0 ./inventory_asan2")


class AsanRecover(Sec):
    SID = "asan_recover"

    def body(self):
        t = title("Keep going: recover mode and LeakSanitizer")
        k = AS2.index("=================================================================", 2)
        lines = ["$ gcc -g -O0 -fsanitize=address -fsanitize-recover=address inventory.c -o inventory_asan2",
                 AS2[0], AS2[2], AS2[3], "...", AS2[k + 1], "", AS2[k + 3], AS2[k + 4], AS2[k + 5], "...",
                 AS2[-2], AS2[-1]]
        tm = term(cut(lines, 84), 17, head=ENV + "  # shortened: lines left out, long lines cut")
        fit(tm)
        reveal(tm, 0)
        stop = chip("default: abort at the first error", RED, 20).move_to([0, 2.15, 0])
        self.add(t)
        self.L(0, FadeIn(stop, shift=DOWN * 0.2))
        self.L(1, FadeOut(stop), FadeIn(tm), show(tm, 0, 2))
        self.L(2, show(tm, 2, 5), Create(h := hl(tm.lines[2], YELLOW)))
        self.L(3, show(tm, 5, 11), swap(h, VGroup(hl(tm.lines[5], RED), hl(VGroup(*tm.lines[7:10]), YELLOW))))
        self.L(4, show(tm, 11, 13), swap(h, hl(tm.lines[12], GREEN)))


# ---------------------------------------------------------------- uninitialised reads
class Uninit(Sec):
    SID = "uninit"

    def body(self):
        t = title("Uninitialised reads: who sees them?")
        c = c_(src("uninit.c", 5, 12), 19, head="demo/uninit.c, lines 5-12")
        vg = block("valgrind ./uninit")
        t1 = term([vg[0], vg[6], vg[7]], 16, head=SHORT)
        t2 = term(block("./uninit_asan"), 16, head=ENV)
        ms = block("./uninit_msan")
        t3 = term(cut([ms[0], ms[1], ms[2], ms[7], ms[8], ms[9]], 84), 16, head=SHORT)
        right = VGroup(t1, t2, t3).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        g = VGroup(c, right).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        fit(g)
        tags = VGroup(chip("memcheck: yes", GREEN, 16).next_to(t1, RIGHT, buff=0.2),
                      chip("ASan: silent", RED, 16).next_to(t2, RIGHT, buff=0.2),
                      chip("MSan: yes", GREEN, 16).next_to(t3, RIGHT, buff=0.2))
        for tg in tags:
            if tg.get_right()[0] > 6.9:
                tg.shift(LEFT * (tg.get_right()[0] - 6.9))
        msan_note = box("MSan wants every library\ninstrumented, even libc", 4.0, 1.0, YELLOW, size=18)
        msan_note.next_to(c, RIGHT, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(h := hl(c.lines[4], RED)))
        self.L(2, FadeOut(h), FadeIn(t1), FadeIn(tags[0]))
        self.L(3, FadeIn(t2), FadeIn(tags[1]))
        self.L(4, FadeIn(t3), FadeIn(tags[2]))
        self.L(5, FadeIn(msan_note, shift=LEFT * 0.2))


# ---------------------------------------------------------------- stack overrun
class Stack(Sec):
    SID = "stack"

    def body(self):
        t = title("A stack array overrun: who sees it?")
        c = c_(src("stack.c", 4, 15), 18, head="demo/stack.c, lines 4-15")
        sa = block("./stack_asan")
        t1 = term(cut(["$ ./stack_asan", sa[2], sa[4], sa[13], sa[14]], 84), 16, head=SHORT)
        vg = block("valgrind ./stack")
        t2 = term(cut([vg[0], vg[6], vg[7], vg[9], vg[10], "...", vg[32], vg[-1]], 84), 16, head=SHORT)
        g = VGroup(c, t1, t2).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        fit(g)
        reveal(t2, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(h := hl(VGroup(*c.lines[2:4]), RED)))
        self.L(2, FadeOut(h), FadeIn(t1), Create(h1 := hl(VGroup(*t1.lines[3:5]), YELLOW)))
        self.L(3, Indicate(t1.lines[4], color=YELLOW))
        self.L(4, FadeOut(h1), FadeIn(t2), show(t2, 0, 1))
        self.L(5, show(t2, 1, len(t2.lines)), Create(hl(t2.lines[6], RED)))


# ---------------------------------------------------------------- table
class Table(Sec):
    SID = "table"

    def body(self):
        t = title("What each tool catches")
        rows = [("", "memcheck", "ASan", "MSan"),
                ("heap overrun, use-after-free, double free", "yes", "yes", "-"),
                ("leaks", "yes (4 kinds)", "yes (LSan)", "-"),
                ("stack / global array overrun", "no", "yes", "-"),
                ("uninitialised reads", "yes", "no", "yes"),
                ("needs a rebuild", "no", "yes", "yes, all code")]
        xs = [-6.4, 0.4, 3.0, 5.0]
        g = VGroup()
        for k, r in enumerate(rows):
            row = VGroup()
            for j, s in enumerate(r):
                col = FG if j == 0 else (GREEN if s.startswith("yes") else RED if s == "no" else DIM)
                if k == 0:
                    col = BLUE
                if k == 5 and j > 0:
                    col = GREEN if s == "no" else YELLOW
                row.add(T(s or " ", 21, col, weight="BOLD" if k == 0 else "NORMAL").move_to([xs[j], 1.9 - k * 0.75, 0], aligned_edge=LEFT))
            g.add(row)
        rule = chip("never run an ASan binary under Valgrind", RED, 20).move_to([0, 1.9 - 6 * 0.75, 0])
        fit(VGroup(g, rule))
        self.add(t)
        self.L(0, FadeIn(g[0]))
        for k in range(1, 6):
            self.L(k, FadeIn(g[k], shift=UP * 0.1))
        self.L(6, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- massif
class Massif(Sec):
    SID = "massif"

    def body(self):
        t = title("massif: where does the heap go?")
        c = c_(src("cache.c", 9, 13) + ["..."] + src("cache.c", 23, 26), 18, head="demo/cache.c (excerpt)")
        ms = block("ms_print massif.out > out/ms_print.txt; head -36 out/ms_print.txt")
        g0 = ms.index("    MB")
        graph = term(["$ valgrind --tool=massif --massif-out-file=massif.out ./cache",
                      "$ ms_print massif.out   # the graph part"] + ms[g0:g0 + 23], 14, head=SHORT)
        fit(c)
        fit(graph)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(h := hl(VGroup(*c.lines[1:2]), YELLOW)), swap(h, hl(VGroup(*c.lines[6:9]), YELLOW)))
        self.L(2, FadeOut(h), [FadeOut(c), FadeIn(graph)])
        self.L(3, Create(h2 := hl(VGroup(*graph.lines[-2:]), BLUE)))
        self.L(4, swap(h2, hl(graph.lines[3], RED)))


# ---------------------------------------------------------------- massif peak
class MassifPeak(Sec):
    SID = "massif_peak"

    def body(self):
        t = title("massif: the peak snapshot")
        cmd = [l for l in OUT if l.startswith("$ P=$(grep")][0]
        pk = block(cmd[2:])
        hdr = [l for l in OUT if l.startswith("  n        time(i)")][0]
        lines = ["$ ms_print massif.out   # snapshot 62, the peak", hdr] + pk[1:7] + [pk[8]]
        tm = term(lines, 16, head=SHORT)
        fit(tm)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, show(tm, 2, 3), Create(h := hl(tm.lines[2], YELLOW)))
        ex = chip("extra-heap = allocator headers and padding", DIM, 18)
        ex.next_to(tm, DOWN, buff=0.2)
        self.L(2, FadeIn(ex, shift=UP * 0.2))
        self.L(3, show(tm, 3, 6), swap(h, hl(VGroup(*tm.lines[4:6]), RED)))
        self.L(4, show(tm, 6, len(lines)), swap(h, VGroup(hl(tm.lines[7], BLUE), hl(tm.lines[-1], DIM))))
        fix = chip("fix: cap or evict the cache", GREEN, 20).move_to(ex)
        self.L(5, FadeOut(h), FadeOut(ex), FadeIn(fix))


# ---------------------------------------------------------------- cost
class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("The price of checking", "measured on a small VPS, 3 runs each")
        lines = (block("./work; ./work; ./work") + block("./work_asan; ./work_asan; ./work_asan")
                 + block("valgrind -q ./work; valgrind -q ./work; valgrind -q ./work"))
        tm = term(lines, 17, head=ENV)
        reveal(tm, 0)

        def ms(l):
            return float(l.split(",")[1].split()[0])
        runs = [[ms(l) for l in lines[a:a + 3]] for a in (1, 5, 9)]
        unit = 5.0 / 800
        bars = VGroup()
        for name, rs_, col in zip(("native -O2", "ASan -O2", "memcheck"), runs, (GREEN, PURPLE, BLUE)):
            lo, hi = min(rs_), max(rs_)
            r = Rectangle(width=lo * unit, height=0.45).set_stroke(col, 2).set_fill(col, 0.6)
            ext = Rectangle(width=max((hi - lo) * unit, 0.03), height=0.45).set_stroke(col, 1.5).set_fill(col, 0.2)
            ext.next_to(r, RIGHT, buff=0)
            lab = T(name, 18).next_to(r, LEFT, buff=0.25)
            val = T(f"{lo:g} - {hi:g} ms", 17, col, mono=True).next_to(ext, RIGHT, buff=0.15)
            bars.add(VGroup(lab, VGroup(r, ext), val))
        bars.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        for row in bars:
            row[1].align_to(bars[0][1], LEFT)
            row[0].next_to(row[1], LEFT, buff=0.25)
            row[2].next_to(row[1], RIGHT, buff=0.15)
        g = VGroup(tm, bars).arrange(RIGHT, buff=0.5)
        fit(g, top=2.2)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 4), FadeIn(bars[0][0]), GrowFromEdge(bars[0][1], LEFT), FadeIn(bars[0][2]))
        self.L(2, show(tm, 4, 8), FadeIn(bars[1][0]), GrowFromEdge(bars[1][1], LEFT), FadeIn(bars[1][2]))
        self.L(3, show(tm, 8, 12), FadeIn(bars[2][0]), GrowFromEdge(bars[2][1], LEFT), FadeIn(bars[2][2]))
        mem = chip("ASan also keeps redzones and a quarantine of freed blocks", YELLOW, 18)
        mem.next_to(g, DOWN, buff=0.25)
        if mem.get_bottom()[1] < BOT:
            mem.shift(UP * (BOT - mem.get_bottom()[1]))
        self.L(4, FadeIn(mem, shift=UP * 0.2))
        ci = chip("ASan: every CI run   ·   memcheck: a focused hunt", GREEN, 18).move_to(mem)
        self.L(5, FadeOut(mem), FadeIn(ci))


# ---------------------------------------------------------------- workflow
class Workflow(Sec):
    SID = "workflow"

    def body(self):
        t = title("A practical workflow")
        items = [("-g always; -O0 or -O1 while hunting", BLUE),
                 ("tests under ASan + UBSan on every change", PURPLE),
                 ("memcheck: no rebuild possible, uninitialised reads, second opinion", GREEN),
                 ("massif when memory grows without a leak; fix the first error first", YELLOW)]
        rows = VGroup(*[chip(s, c, 21) for s, c in items]).arrange(DOWN, buff=0.35)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k, r in enumerate(rows):
            self.L(k + 1, FadeIn(r, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("memory bugs are silent: total 60, with an overrun and a leak", DIM),
                 ("memcheck: unmodified binary, A and V bits; ~14x slower here", BLUE),
                 ("ASan: compiled in, 1 shadow byte per 8; ~4x slower here", PURPLE),
                 ("memcheck misses stack overruns; ASan misses uninitialised reads (MSan)", YELLOW),
                 ("massif: heap over time, down to the allocation site", GREEN)]
        rows = VGroup(*[chip(s, c, 20) for s, c in items]).arrange(DOWN, buff=0.22)
        nxt = chip("next: tools04, tracing with strace, ltrace, ftrace and eBPF", GREEN, 21)
        fit(VGroup(rows, nxt).arrange(DOWN, buff=0.35))
        self.add(t)
        for k, r in enumerate(rows):
            self.L(k, FadeIn(r, shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
