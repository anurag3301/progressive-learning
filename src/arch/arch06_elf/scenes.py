"""arch06 scenes. Terminal panels are cut from demo/out.txt at build time (demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3, binutils 2.42), so they are verbatim; panels
that keep only some lines say "# shortened" (blank lines are always dropped). Code excerpts
are from the demo files (condensed where marked)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Brace, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3, binutils 2.42, glibc 2.39)"
TOP, BOT = 2.55, -2.5
OUT = (Path(__file__).resolve().parent / "demo" / "out.txt").read_text().split("\n")


def after(cmd):
    """Non-blank output lines printed after '$ cmd' in demo/out.txt."""
    i = OUT.index("$ " + cmd) + 1
    res = []
    while i < len(OUT) and not OUT[i].startswith("$ ") and not (
            OUT[i].startswith("--- ") and not OUT[i - 1].strip()):
        if OUT[i].strip():
            res.append(OUT[i])
        i += 1
    return res


def panel(cmd, keys=None, size=16, short=False):
    """Terminal panel for one command; keys keeps only lines containing one of them."""
    lines = after(cmd)
    if keys:
        lines = [l for l in lines if any(k in l for k in keys)]
    head = "$ " + cmd + ("   # shortened" if short or keys else "")
    lines = [head] + lines
    tm = term(lines, size, head=ENV)
    tm.src = lines
    return tm


def ix(tm, needle, start=0):
    for i, l in enumerate(tm.src[start:], start):
        if needle in l:
            return i
    raise ValueError(needle)


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def c_(lines, size=19, head="example (hand-written)", lang="c"):
    return code(lines, size, head=head, language=lang)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  06", 20, BLUE, weight="BOLD")
        big = T("The ELF format", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        f = box("prog (file on disk)", 3.6, 1.0, DIM, size=22)
        k = box("kernel + loader", 3.0, 1.0, PURPLE, size=22)
        m = box("process memory", 3.2, 1.0, GREEN, size=22)
        flow = VGroup(f, k, m).arrange(RIGHT, buff=0.8)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("header", "sections", "segments", "symbols", "relocations")]).arrange(RIGHT, buff=0.2)
        t2 = VGroup(*[chip(s, GREEN, 20) for s in ("a 20-line Python parser", "the linker fills holes", "delete metadata, still runs")]).arrange(RIGHT, buff=0.2)
        env = T("small VPS  ·  gcc 13.3  ·  binutils 2.42  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, flow, t1, t2, env).arrange(DOWN, buff=0.35), top=3.4)
        a1, a2 = arrow(f, k), arrow(k, m)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT),
               FadeIn(f), [GrowArrow(a1), FadeIn(k)], [GrowArrow(a2), FadeIn(m)])
        self.L(1, Indicate(big, color=BLUE, run_time=1.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.25, run_time=1.6))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- what
FILE_OUT = ["$ file prog.o prog   # shortened",
            "prog.o: ELF 64-bit LSB relocatable, x86-64, version 1 (SYSV), not stripped",
            "prog:   ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked,",
            "        interpreter /lib64/ld-linux-x86-64.so.2, ..."]


class What(Sec):
    SID = "what"

    def body(self):
        t = title("ELF: Executable and Linkable Format")
        kinds = VGroup(box("object file", 2.9, 1.1, BLUE, size=22, sub="prog.o  (REL)", subsize=16),
                       box("executable", 2.9, 1.1, GREEN, size=22, sub="prog  (EXEC / PIE)", subsize=16),
                       box("shared library", 2.9, 1.1, PURPLE, size=22, sub="libc.so.6  (DYN)", subsize=16),
                       box("core dump", 2.9, 1.1, RED, size=22, sub="core  (CORE)", subsize=16)).arrange(RIGHT, buff=0.25)
        origin = chip("from Unix System V (late 1980s): Linux, the BSDs, embedded toolchains", DIM, 20)
        tm = term(FILE_OUT, 18, head=ENV)
        lsb = chip("LSB = least significant byte first = little-endian", YELLOW, 20)
        g = fit(VGroup(origin, kinds, tm, lsb).arrange(DOWN, buff=0.35))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(origin, shift=UP * 0.2))
        self.L(1, Indicate(t, color=BLUE, run_time=1.0))
        self.L(2, LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in kinds], lag_ratio=0.3, run_time=2.0))
        self.L(3, FadeIn(tm), show(tm, 0, 2))
        self.L(4, show(tm, 2, 4))
        self.L(5, FadeIn(lsb, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- program
PROG_SRC = ["int add(int a, int b);            // defined in util.c: the linker must patch the call",
            "extern int calls;                 // also defined in util.c",
            " ",
            "int counter = 42;                 // initialized data   -> .data",
            "static char scratch[4096];        // zero-initialized   -> .bss (no bytes in the file)",
            "const char greeting[] = \"hello, ELF\";   // read-only data -> .rodata",
            " ",
            "int main(void) {",
            "    scratch[0] = 1;",
            "    counter = add(counter, 1);",
            "    printf(\"%s: counter = %d, calls = %d\\n\", greeting, counter, calls);",
            "    printf(\"main     %p  (.text)\\n\", (void *)main);   // ... and the others",
            "    show_maps();                  // our lines of /proc/self/maps",
            "}"]


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("The running example: prog.c + util.c")
        c = c_(PROG_SRC, 18, head="demo/prog.c (excerpt, condensed)")
        g = fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[3])
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[4])))
        self.L(3, swap(b, hl(c.lines[5])))
        self.L(4, swap(b, hl(VGroup(*c.lines[0:2]), YELLOW)))
        self.L(5, swap(b, hl(VGroup(*c.lines[10:13]), GREEN)))
        del g


# ---------------------------------------------------------------- header bytes
class HeaderBytes(Sec):
    SID = "header_bytes"

    def body(self):
        t = title("The first 64 bytes")
        rows = [l.split()[1:] for l in after("od -A x -t x1 -N 64 prog")[:4]]
        grid = VGroup(*[cells(r, w=0.62, h=0.5, color=DIM, size=17) for r in rows]).arrange(DOWN, buff=0)
        offs = VGroup(*[T(f"{16 * i:02x}", 15, DIM, mono=True).next_to(grid[i], LEFT, buff=0.15) for i in range(4)])
        cmd = T("$ od -A x -t x1 -N 64 prog", 18, DIM, mono=True)
        labels = VGroup()
        g = fit(VGroup(cmd, VGroup(grid, offs)).arrange(DOWN, buff=0.25), bottom=-1.0)

        def cell(i):
            return grid[i // 16][i % 16]

        def grp(a, b):
            return VGroup(*[cell(i) for i in range(a, b)])
        note = T("", 20)
        notes = [("magic: 0x7f 'E' 'L' 'F'", YELLOW), ("class 2 = 64-bit, data 1 = little-endian, version 1", BLUE),
                 ("type 3 = DYN (PIE)", GREEN), ("machine 0x3e = 62 = x86-64", GREEN),
                 ("entry: 50 12 00 ... read backwards = 0x1250", PURPLE),
                 ("program headers at 0x40, section headers at 0x3918; sizes and counts", DIM)]
        nm = [T(s, 22, c) for s, c in notes]
        for n in nm:
            n.next_to(g, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(cmd), FadeIn(grid), FadeIn(offs))
        b = hl(grp(0, 4), YELLOW)
        self.L(1, Create(b), FadeIn(nm[0]))
        self.L(2, swap(b, hl(grp(4, 7), BLUE)), FadeOut(nm[0]), FadeIn(nm[1]))
        self.L(3, swap(b, hl(grp(16, 18), GREEN)), FadeOut(nm[1]), FadeIn(nm[2]))
        self.L(4, swap(b, hl(grp(18, 20), GREEN)), FadeOut(nm[2]), FadeIn(nm[3]))
        self.L(5, swap(b, hl(grp(24, 32), PURPLE)), FadeOut(nm[3]), FadeIn(nm[4]))
        self.L(6, swap(b, hl(grp(32, 64), DIM)), FadeOut(nm[4]), FadeIn(nm[5]))
        del labels, note


# ---------------------------------------------------------------- readelf -h
class ReadelfH(Sec):
    SID = "readelf_h"

    def body(self):
        t = title("readelf -h: the header, decoded")
        tm = panel("readelf -h prog", size=17)
        g = fit(tm)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, len(tm.src)))
        b = hl(VGroup(tm.lines[ix(tm, "Class:")], tm.lines[ix(tm, "Data:")], tm.lines[ix(tm, "Type:")],
                      tm.lines[ix(tm, "Machine:")]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(tm.lines[ix(tm, "Entry point")], PURPLE)))
        self.L(3, swap(b, hl(VGroup(tm.lines[ix(tm, "Start of program")], tm.lines[ix(tm, "Number of program")]), GREEN)))
        self.L(4, swap(b, hl(VGroup(tm.lines[ix(tm, "Start of section")], tm.lines[ix(tm, "Number of section")]), BLUE)))
        self.L(5, swap(b, hl(tm.lines[ix(tm, "string table index")], BLUE)))
        del g


# ---------------------------------------------------------------- parser
PARSE_SRC = ["data = open(sys.argv[1], \"rb\").read()",
             "assert data[:4] == b\"\\x7fELF\", \"not an ELF file\"",
             "# Elf64_Ehdr: 16-byte e_ident, then 13 fields, 64 bytes in total",
             "(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,",
             " e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(\"<HHIQQQIHHHHHH\", data, 16)",
             "for i in range(e_phnum):",
             "    p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = \\",
             "        struct.unpack_from(\"<IIQQQQQQ\", data, e_phoff + i * e_phentsize)"]


class Parser(Sec):
    SID = "parser"

    def body(self):
        t = title("The header, parsed by hand in Python")
        c = c_(PARSE_SRC, 17, head="demo/elfhdr.py (excerpt)", lang="python")
        tm = panel("python3 elfhdr.py prog", keys=["magic", "type DYN", "program headers at", "  LOAD"], size=16)
        g = fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:5]))
        self.L(1, Create(b))
        legend = chip("H = 2 bytes, I = 4, Q = 8;  < = little-endian", YELLOW, 18).next_to(c, RIGHT, buff=0.2)
        legend.move_to(c.get_corner(UP + RIGHT) + LEFT * legend.width / 2 + DOWN * 0.1)
        self.L(2, FadeIn(legend))
        self.L(3, FadeIn(tm), show(tm, 0, 4), swap(b, hl(VGroup(*tm.lines[1:4]), GREEN)))
        self.L(4, show(tm, 4, len(tm.src)), swap(b, hl(VGroup(*c.lines[5:8]))))
        del g


# ---------------------------------------------------------------- two views
class TwoViews(Sec):
    SID = "two_views"

    def body(self):
        t = title("Two views of the same bytes")
        names = [("ELF header", DIM), ("program headers", GREEN), (".interp  .dynsym ...", DIM),
                 (".text", BLUE), (".rodata", BLUE), (".data", BLUE), (".symtab  .strtab", DIM),
                 ("section headers", BLUE)]
        blocks = VGroup(*[box(n, 3.6, 0.5, c, size=17) for n, c in names]).arrange(DOWN, buff=0)
        fl = T("the file", 18, DIM).next_to(blocks, UP, buff=0.1)
        segs = VGroup(chip("LOAD  r--", GREEN, 18), chip("LOAD  r-x", GREEN, 18),
                      chip("LOAD  r--", GREEN, 18), chip("LOAD  rw-", GREEN, 18))
        right = VGroup(*[T(s, 18, BLUE) for s in ("many small named sections", "for the linker, nm, gdb", "(section header table)")]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        g = fit(VGroup(VGroup(fl, blocks), right).arrange(RIGHT, buff=0.6).shift(RIGHT * 1.5), bottom=-2.0)
        for s, rng in zip(segs, ((0, 3), (3, 4), (4, 5), (5, 6))):
            s.scale(0.8).next_to(VGroup(*blocks[rng[0]:rng[1]]), LEFT, buff=0.35)
        sl = T("a few segments for the loader\n(program header table)", 18, GREEN).next_to(segs, UP, buff=0.15)
        sl.align_to(segs, RIGHT)
        if sl.get_left()[0] < -6.9:
            sl.shift(RIGHT * (-6.9 - sl.get_left()[0]))
        obj = chip(".o: sections only   ·   executable: both   ·   at run time: segments", YELLOW, 18)
        obj.next_to(g, DOWN, buff=0.25).set_x(0)
        self.add(t)
        self.L(0, FadeIn(fl), LaggedStart(*[FadeIn(b) for b in blocks], lag_ratio=0.1, run_time=1.5))
        self.L(1, FadeIn(right), Indicate(blocks[7], color=BLUE))
        self.L(2, LaggedStart(*[FadeIn(s, shift=RIGHT * 0.2) for s in segs], lag_ratio=0.2, run_time=1.2), FadeIn(sl),
               Indicate(blocks[1], color=GREEN))
        self.L(3, Indicate(segs[0], color=GREEN), Indicate(VGroup(*blocks[0:3]), color=GREEN))
        self.L(4, FadeIn(obj, shift=UP * 0.2))
        self.L(5, Indicate(obj, color=YELLOW))
        del g


# ---------------------------------------------------------------- sections in prog.o
class SectionsO(Sec):
    SID = "sections_o"

    def body(self):
        t = title("Sections of the object file")
        tm = panel("readelf -S -W prog.o", keys=["section headers,", "[Nr]", "] ."], size=15)
        rx = panel("readelf -x .rodata prog.o", keys=["0x0000"], size=15)
        g = fit(VGroup(tm, rx).arrange(DOWN, buff=0.2))
        reveal(rx, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(tm.lines[ix(tm, "] .text ")], tm.lines[ix(tm, "] .data ")]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(tm.lines[ix(tm, "] .bss ")], YELLOW)))
        self.L(3, swap(b, hl(tm.lines[ix(tm, "] .rodata ")], GREEN)), FadeIn(rx), show(rx, 0, 2))
        self.L(4, swap(b, hl(tm.lines[ix(tm, "] .text.startup")], PURPLE)))
        self.L(5, swap(b, hl(VGroup(tm.lines[ix(tm, "] .rela.text ")], tm.lines[ix(tm, "] .rela.text.startup")],
                                    tm.lines[ix(tm, "] .symtab")], tm.lines[ix(tm, "] .strtab")]), RED)))
        self.L(6, swap(b, hl(tm.lines[ix(tm, "[Nr]")], DIM)))
        del g


# ---------------------------------------------------------------- sections in prog
class SectionsExe(Sec):
    SID = "sections_exe"

    def body(self):
        t = title("Sections of the executable")
        cmd = "readelf -S -W prog | grep -E '^ +\\[|Nr'"
        tm = panel(cmd, keys=["[Nr]", "] .interp", "] .dynsym", "] .dynstr", "] .plt ", "] .text", "] .rodata",
                              "] .init_array", "] .fini_array", "] .got", "] .data", "] .bss", "] .symtab"], size=15)
        cnt = chip("31 sections in all (readelf -h)", DIM, 18)
        g = fit(VGroup(tm, cnt).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(tm), FadeIn(cnt))
        b = hl(VGroup(tm.lines[ix(tm, "] .interp")], tm.lines[ix(tm, "] .dynsym")], tm.lines[ix(tm, "] .dynstr")],
                      tm.lines[ix(tm, "] .plt ")], tm.lines[ix(tm, "] .got")]), PURPLE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(tm.lines[ix(tm, "] .init_array")], tm.lines[ix(tm, "] .fini_array")]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(tm.lines[ix(tm, "] .text")], tm.lines[ix(tm, "] .rodata")],
                                    tm.lines[ix(tm, "] .data")], tm.lines[ix(tm, "] .bss")]), GREEN)))
        self.L(4, Indicate(VGroup(*[tm.lines[ix(tm, k)] for k in ("] .text", "] .data")]), color=GREEN))
        del g


# ---------------------------------------------------------------- segments
class Segments(Sec):
    SID = "segments"

    def body(self):
        t = title("Segments: readelf -l")
        tm = panel("readelf -l -W prog", keys=["Type ", "INTERP", "Requesting", "LOAD", "GNU_STACK", "GNU_RELRO",
                                               "Segment Sections", "   03 ", "   05 "], size=15)
        g = fit(tm)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(tm.lines[ix(tm, "INTERP")], tm.lines[ix(tm, "Requesting")]), PURPLE)
        self.L(1, Create(b))
        loads = [i for i, l in enumerate(tm.src) if l.strip().startswith("LOAD")]
        self.L(2, swap(b, hl(VGroup(*[tm.lines[i] for i in loads]), GREEN)))
        self.L(3, Indicate(VGroup(*[tm.lines[i] for i in loads]), color=YELLOW))
        self.L(4, swap(b, hl(tm.lines[ix(tm, "   03 ")], BLUE)))
        self.L(5, swap(b, hl(tm.lines[ix(tm, "   05 ")], BLUE)))
        self.L(6, swap(b, hl(VGroup(tm.lines[ix(tm, "GNU_STACK")], tm.lines[ix(tm, "GNU_RELRO")]), RED)))
        del g


# ---------------------------------------------------------------- bss
class Bss(Sec):
    SID = "bss"

    def body(self):
        t = title(".bss costs no space in the file")
        seg = panel("readelf -l -W prog", keys=["Type ", "RW  0x1000"], size=16)
        c = VGroup(c_(["char buf[16 << 20];          // bss.c"], 17, head="demo/bss.c and demo/data.c (excerpts)"),
                   c_(["char buf[16 << 20] = {1};    // data.c"], 17, head=None)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        st = panel("stat -c '%n %s bytes' bss data", size=16)
        sz = panel("size bss data", size=16)
        g = fit(VGroup(seg, c, VGroup(st, sz).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.3))
        reveal(st, 0)
        reveal(sz, 0)
        self.add(t)
        self.L(0, FadeIn(seg), Create(hl(seg.lines[2], YELLOW)))
        zero = chip("memsz - filesz = zero-filled (.bss)", YELLOW, 18).next_to(seg, DOWN, buff=0.05).align_to(seg, RIGHT)
        self.L(1, FadeIn(zero))
        self.L(2, FadeOut(zero), FadeIn(c, shift=UP * 0.2))
        self.L(3, FadeIn(st), show(st, 0, 3))
        self.L(4, Indicate(st.lines[2], color=RED))
        self.L(5, FadeIn(sz), show(sz, 0, 4))
        del g


# ---------------------------------------------------------------- runtime
class Runtime(Sec):
    SID = "runtime"

    def body(self):
        t = title("At run time: where everything landed")
        tm = panel("./prog", size=17)
        g = fit(tm)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        b = hl(tm.lines[ix(tm, "main ")])
        self.L(1, show(tm, 2, 6), Create(b))
        self.L(2, swap(b, hl(VGroup(*tm.lines[3:6]))))
        self.L(3, Indicate(VGroup(*tm.lines[2:6]), color=YELLOW))
        maps = [i for i, l in enumerate(tm.src) if "offset" in l]
        self.L(4, show(tm, 6, len(tm.src)), swap(b, hl(VGroup(*[tm.lines[i] for i in maps]), GREEN)))
        self.L(5, swap(b, hl(tm.lines[maps[3]], RED)))
        del g


# ---------------------------------------------------------------- loading
class Loading(Sec):
    SID = "loading"

    def body(self):
        t = title("Who loads the program")
        steps = [("execve()", "kernel: read headers,\nmap the LOAD segments", PURPLE),
                 ("INTERP", "kernel: map ld-linux,\nstart there", PURPLE),
                 ("ld.so", "read .dynamic:\nNEEDED libc.so.6", BLUE),
                 ("relocate", "map libc, resolve,\nRELRO read-only", BLUE),
                 ("_start", "entry 0x1250 ->\nlibc -> main()", GREEN)]
        bx = VGroup(*[box(a, 2.45, 1.4, c, size=20, sub=s, subsize=13) for a, s, c in steps]).arrange(RIGHT, buff=0.25)
        dy = panel("readelf -d prog | head -8", keys=["Dynamic section", "NEEDED"], size=16)
        nmp = panel("nm prog | grep -w -E '_start|main|add|counter|calls'", keys=[" T "], size=16)
        g = fit(VGroup(bx, VGroup(dy, nmp).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.4))
        arrs = VGroup(*[arrow(bx[i], bx[i + 1]) for i in range(4)])
        reveal(dy, 0)
        reveal(nmp, 0)
        self.add(t)
        self.L(0, Indicate(t, color=PURPLE, run_time=1.0))
        self.L(1, FadeIn(bx[0], shift=UP * 0.2))
        self.L(2, GrowArrow(arrs[0]), FadeIn(bx[1], shift=UP * 0.2))
        self.L(3, GrowArrow(arrs[1]), FadeIn(bx[2], shift=UP * 0.2), FadeIn(dy), show(dy, 0, 3))
        self.L(4, GrowArrow(arrs[2]), FadeIn(bx[3], shift=UP * 0.2))
        self.L(5, GrowArrow(arrs[3]), FadeIn(bx[4], shift=UP * 0.2), FadeIn(nmp), show(nmp, 0, 4))
        self.L(6, Create(hl(nmp.lines[ix(nmp, "_start")], GREEN)))
        del g


# ---------------------------------------------------------------- symbols
class Symbols(Sec):
    SID = "symbols"

    def body(self):
        t = title("Symbols: readelf -s prog.o")
        tm = panel("readelf -s prog.o", keys=["Num:", " scratch", " main", " counter", " greeting", " add",
                                              " calls", "__printf_chk", " puts"], size=16)
        g = fit(tm)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(tm.lines[ix(tm, " main")], tm.lines[ix(tm, " counter")]), GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(tm.lines[ix(tm, " greeting")], tm.lines[ix(tm, " scratch")]), BLUE)))
        self.L(3, swap(b, hl(VGroup(tm.lines[ix(tm, " add")], tm.lines[ix(tm, " calls")]), RED)))
        self.L(4, swap(b, hl(tm.lines[ix(tm, "__printf_chk")], YELLOW)))
        self.L(5, swap(b, hl(tm.lines[ix(tm, " puts")], YELLOW)))
        del g


# ---------------------------------------------------------------- relocations
class Relocs(Sec):
    SID = "relocs"

    def body(self):
        t = title("Relocations: holes for the linker")
        rows = after("readelf -r prog.o")
        k = next(i for i, l in enumerate(rows) if "'.rela.text.startup'" in l)
        src = ["$ readelf -r prog.o   # shortened"] + rows[k:k + 6]
        rl = term(src, 15, head=ENV)
        rl.src = src
        od = panel("objdump -d -r --no-show-raw-insn prog.o | grep -A13 '<main>:'", keys=["<main>:", "counter-", "%rip),%edi",
                                                                                         "call", "add-"], size=15)
        g = fit(VGroup(rl, od).arrange(DOWN, buff=0.25))
        reveal(od, 0)
        self.add(t)
        self.L(0, FadeIn(rl))
        b = hl(rl.lines[ix(rl, "counter - 4")])
        self.L(1, Create(b))
        self.L(2, swap(b, hl(rl.lines[ix(rl, "add - 4")], PURPLE)))
        self.L(3, FadeIn(od), show(od, 0, len(od.src)), swap(b, hl(od.lines[ix(od, "%rip),%edi")], YELLOW)))
        self.L(4, swap(b, hl(od.lines[ix(od, "call")], RED)))
        rip = chip("rip already points past the 4-byte field: hence -4", YELLOW, 18).next_to(g, DOWN, buff=0.1)
        if rip.get_bottom()[1] < BOT:
            rip.shift(UP * (BOT - rip.get_bottom()[1]))
        self.L(5, FadeIn(rip))
        del g


# ---------------------------------------------------------------- linked
class Linked(Sec):
    SID = "linked"

    def body(self):
        t = title("After linking: the holes are filled")
        od = panel("objdump -d --no-show-raw-insn prog | grep -A9 '<main>:'", size=16)
        nmp = panel("nm prog | grep -w -E '_start|main|add|counter|calls'", size=16)
        calc = VGroup(T("S + A - P  =  0x1520 + (-4) - 0x119f  =  0x37d", 22, YELLOW, mono=True),
                      T("next instruction 0x11a3 + 0x37d = 0x1520 = add", 22, GREEN, mono=True)).arrange(DOWN, buff=0.15)
        g = fit(VGroup(VGroup(od, nmp).arrange(RIGHT, buff=0.3, aligned_edge=UP), calc).arrange(DOWN, buff=0.35))
        reveal(nmp, 0)
        self.add(t)
        self.L(0, FadeIn(od))
        b = hl(od.lines[ix(od, "call")], GREEN)
        self.L(1, Create(b), FadeIn(nmp), show(nmp, 0, len(nmp.src)))
        self.L(2, FadeIn(calc[0], shift=UP * 0.2))
        self.L(3, FadeIn(calc[1], shift=UP * 0.2))
        self.L(4, swap(b, hl(od.lines[ix(od, "<counter>")], YELLOW)))
        self.L(5, Indicate(VGroup(*[od.lines[i] for i, l in enumerate(od.src) if "rip" in l]), color=YELLOW))
        del g


# ---------------------------------------------------------------- strip
class Strip(Sec):
    SID = "strip"

    def body(self):
        t = title("strip: sections are for tools")
        a = panel("stat -c '%n %s bytes' prog prog.stripped", size=17)
        h = panel("readelf -h prog prog.stripped | grep -E 'File|Number of section headers'", size=17)
        n = panel("nm prog.stripped", size=17)
        r = panel("./prog.stripped", keys=["hello", "main "], size=17)
        g = fit(VGroup(a, h, n, r).arrange(DOWN, buff=0.2, aligned_edge=LEFT))
        for p in (a, h, n, r):
            reveal(p, 0)
        self.add(t)
        self.L(0, Indicate(t, color=BLUE, run_time=1.0))
        self.L(1, FadeIn(a), show(a, 0, 3), FadeIn(h), show(h, 0, 5))
        self.L(2, FadeIn(n), show(n, 0, 2))
        self.L(3, FadeIn(r), show(r, 0, 3))
        self.L(4, Indicate(r.lines[1], color=GREEN))
        del g


# ---------------------------------------------------------------- no section headers
NOSH_SRC = ["data = bytearray(open(src, \"rb\").read())",
            "struct.pack_into(\"<Q\", data, 0x28, 0)     # e_shoff",
            "struct.pack_into(\"<H\", data, 0x3C, 0)     # e_shnum",
            "struct.pack_into(\"<H\", data, 0x3E, 0)     # e_shstrndx",
            "open(dst, \"wb\").write(data)"]


class NoShdr(Sec):
    SID = "noshdr"

    def body(self):
        t = title("No section headers at all")
        c = c_(NOSH_SRC, 18, head="demo/noshdr.py (excerpt)", lang="python")
        p1 = panel("python3 noshdr.py prog prog.nosh", size=16)
        p2 = panel("readelf -S prog.nosh", size=16)
        p3 = panel("./prog.nosh", keys=["hello", "offset"], size=16)
        g = fit(VGroup(c, p1, p2, p3).arrange(DOWN, buff=0.2, aligned_edge=LEFT))
        for p in (p1, p2, p3):
            reveal(p, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(hl(VGroup(*c.lines[1:4]))))
        self.L(1, FadeIn(p1), show(p1, 0, 2))
        self.L(2, FadeIn(p2), show(p2, 0, 2))
        self.L(3, FadeIn(p3), show(p3, 0, len(p3.src)))
        self.L(4, Indicate(p3, color=GREEN, scale_factor=1.03))
        del g


# ---------------------------------------------------------------- elsewhere
class Elsewhere(Sec):
    SID = "elsewhere"

    def body(self):
        t = title("ELF everywhere")
        items = [box("shared libraries", 3.9, 1.3, PURPLE, size=22, sub="type DYN, like a PIE,\n+ exported symbols", subsize=15),
                 box("core dumps", 3.9, 1.3, RED, size=22, sub="segments = memory snapshot\n(GDB, tools01)", subsize=15),
                 box("debug info", 3.9, 1.3, BLUE, size=22, sub="DWARF in .debug_* sections", subsize=15),
                 box("microcontrollers", 3.9, 1.3, GREEN, size=22, sub="build an ELF, then\nobjcopy -O binary to flash", subsize=15)]
        grid = VGroup(VGroup(*items[:2]).arrange(RIGHT, buff=0.4), VGroup(*items[2:]).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.4)
        g = fit(grid)
        self.add(t)
        self.L(0, 0.3)
        for i, it in enumerate(items, 1):
            self.L(i, FadeIn(it, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("64-byte header: magic, class, endianness, type, machine, entry, 2 tables", BLUE),
                 ("sections = linker's view;  segments = loader's view (what, where, rwx)", GREEN),
                 (".bss: no file bytes; memsz - filesz is zero-filled", YELLOW),
                 ("relocations = holes; the linker writes S + A - P", PURPLE),
                 ("kernel maps LOAD + starts ld.so; ld.so loads libc, relocates, jumps to _start", RED)]
        rows = VGroup(*[T("·  " + s, 22, c) for s, c in items]).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        nxt = chip("next: linking and loading (static vs dynamic, PLT/GOT, lazy binding, LD_PRELOAD)", BLUE, 20)
        g = fit(VGroup(rows, nxt).arrange(DOWN, buff=0.5))
        self.add(t)
        for i, r in enumerate(rows):
            self.L(i, FadeIn(r, shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
        del g
