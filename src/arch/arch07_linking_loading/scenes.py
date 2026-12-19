"""arch07 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, gcc 13.3, binutils 2.42, glibc 2.39, gdb 15.1).
Tabs in the output are shown as spaces; long lines are cut at the right and the panel head
says so. Code panels are the demo files; the PLT/GOT and search diagrams are hand-drawn."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, CurvedArrow, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3, binutils 2.42, glibc 2.39)"
CUTH = ENV + "  (shortened)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def src(path, a=0, b=None):
    return Path("demo", path).read_text(encoding="utf-8").splitlines()[a:b]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(cmd):
    k = OUT.index("$ " + cmd)
    res = []
    for i in range(k + 1, len(OUT)):
        l = OUT[i]
        if l.startswith("$ "):
            break
        if l == "" and (i + 1 == len(OUT) or OUT[i + 1].startswith("$ ")):
            break
        res.append(l)
    return res


def cut(l, n=92):
    l = l.replace("\t", "    ")
    return l if len(l) <= n else l[:n - 3] + "..."


def cmd(c, n=92, keep=None, show=None):
    out = run(c)
    if keep is not None:
        out = out[:keep]
    return [cut("$ " + (show or c), n)] + [cut(l, n) for l in out]


def tm(lines, size=18, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def reveal(t, upto=1):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def chips(items, size=20, buff=0.14):
    return VGroup(*[chip(s, c, size) for s, c in items]).arrange(DOWN, buff=buff)


SIZES = "gcc -O2 hello.c -o hello_dyn && gcc -O2 -static hello.c -o hello_static && ls -l hello_dyn hello_static | awk '{print $5, $9}'"
FILE = "file hello_dyn hello_static | sed 's/, BuildID[^,]*//'"
LDD = "ldd hello_dyn hello_static"
COUNT = "strace ./hello_dyn 2>&1 | wc -l; strace ./hello_static 2>&1 | wc -l"
TRACE = "strace ./hello_dyn 2>&1 | grep -E 'execve|openat|mmap.*3, 0' | cut -c1-90"
MKLIB = "gcc -O2 -fPIC -shared -Wl,-soname,libgreet.so.1 greet.c -o libgreet.so.1 && ln -sf libgreet.so.1 libgreet.so && ls libgreet*"
APP1 = "gcc -O2 app.c -L. -lgreet -o app && ./app"
APP2 = "LD_LIBRARY_PATH=. ./app"
RPATH = "gcc -O2 app.c -L. -lgreet -Wl,-rpath,'$ORIGIN' -o app && readelf -d app | grep -E 'NEEDED|RUNPATH|FLAGS' && ./app"
LIBS = "LD_DEBUG=libs ./app 2>&1 | grep -E 'find library|trying file|calling init' | sed -e 's/^ *[0-9]*: *//' -e \"s|$PWD|.|g\""
NOW = "gcc -O1 lazy.c -o now && readelf -d now | grep FLAGS"
LAZY = "gcc -O1 -Wl,-z,lazy lazy.c -o lazy && readelf -d lazy | grep FLAGS"
PLT = "objdump -d --no-show-raw-insn -j .plt.sec lazy | grep -A3 '<puts@plt>:'"
REL = "objdump -R lazy | grep -E 'OFFSET|JUMP_SLOT'"
GDBL = "gdb -q -batch -ex 'break main' -ex run -ex \"x/a &'puts@got.plt'\" -ex 'break after' -ex continue -ex \"x/a &'puts@got.plt'\" ./lazy 2>&1 | grep got.plt"
GDBN = "gdb -q -batch -ex 'break main' -ex run -ex \"x/a &'puts@got.plt'\" ./now 2>&1 | grep got.plt"
SPY = "LD_PRELOAD=./mallocspy.so ./app"
SPYV = "SPY_VERBOSE=1 LD_PRELOAD=./mallocspy.so ./app"
SPYLS = "LD_PRELOAD=./mallocspy.so ls / > /dev/null"
SPYST = "LD_PRELOAD=./mallocspy.so ./hello_static"
BIND = "LD_DEBUG=bindings LD_PRELOAD=./mallocspy.so ./app 2>&1 | grep -E \"symbol \\`(malloc|greet)'\" | sed -e 's/^ *[0-9]*: *//' -e \"s|$PWD|.|g\""


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  07", 20, BLUE, weight="BOLD")
        big = T("Linking and loading", 62, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("last time: ELF sections, segments, symbols, relocations", DIM, 20).next_to(bar, DOWN, buff=0.4)
        t1 = chip("today: the pieces come together, at build time and at run time", BLUE, 22).next_to(prev, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("static vs dynamic", "our own .so", "the loader's search")]).arrange(RIGHT, buff=0.2)
        t2.next_to(t1, DOWN, buff=0.2)
        t3 = VGroup(*[chip(s, GREEN, 20) for s in ("PLT and GOT", "lazy binding in GDB")]).arrange(RIGHT, buff=0.2)
        t3.next_to(t2, DOWN, buff=0.2)
        t4 = chip("LD_PRELOAD: intercept every malloc", PURPLE, 21).next_to(t3, DOWN, buff=0.2)
        env = T("small VPS  ·  GCC 13  ·  glibc 2.39  ·  every output is real", 20, GREEN).next_to(t4, DOWN, buff=0.3)
        fit(VGroup(card, bar, prev, t1, t2, t3, t4, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, up(t1))
        self.L(2, LaggedStart(*[up(c) for c in t2], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[up(c) for c in t3], lag_ratio=0.3, run_time=1.0))
        self.L(4, up(t4), up(env))


class TwoJobs(Sec):
    SID = "two_jobs"

    def body(self):
        t = title("Two programs share the work")
        ld = box("ld, the linker", 4.0, 1.1, BLUE, size=24, sub="at build time")
        so = box("ld.so, the dynamic loader", 4.6, 1.1, GREEN, size=24, sub="at every program start")
        row = VGroup(ld, so).arrange(RIGHT, buff=1.6)
        c1 = chip(".o files -> one executable; fill every address it can", BLUE, 20)
        st = box("static", 5.6, 1.3, YELLOW, size=24, sub="library code copied into the executable\nnothing left for later")
        dy = box("dynamic", 5.6, 1.3, PURPLE, size=24, sub="records 'needs libc.so.6'\nthe rest stays as relocations")
        kinds = VGroup(st, dy).arrange(RIGHT, buff=0.6)
        c2 = chip("at run time: find the libraries, map them, fill the remaining addresses", GREEN, 20)
        fit(VGroup(row, c1, kinds, c2).arrange(DOWN, buff=0.4))
        a = arrow(ld, so)
        self.add(t)
        self.L(0, FadeIn(ld), GrowArrow(a), FadeIn(so))
        self.L(1, up(c1))
        self.L(2, FadeIn(st))
        self.L(3, FadeIn(dy))
        self.L(4, up(c2), Indicate(so, color=GREEN))


# ---------------------------------------------------------------- static vs dynamic
class StaticDyn(Sec):
    SID = "static_dyn"

    def body(self):
        t = title("hello, twice")
        c = code(src("hello.c"), 18, head="demo/hello.c", language="c", max_w=6.0)
        sz = tm(cmd(SIZES, 60), size=18, head="bash  (shortened)")
        top = VGroup(c, sz).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        f = tm(cmd(FILE, 96), size=16)
        l = tm(cmd(LDD), size=17)
        fit(VGroup(top, f, l).arrange(DOWN, buff=0.25))
        reveal(sz, 1)
        reveal(f, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(sz))
        self.L(1, show(sz, 1, 3), Create(hl(sz.lines[2], YELLOW)))
        self.L(2, Indicate(sz.lines[2], color=YELLOW))
        self.L(3, FadeIn(f), show(f, 1, 2))
        self.L(4, show(f, 2, 3))
        self.L(5, up(l))


class Startup(Sec):
    SID = "startup"

    def body(self):
        t = title("What the loader does at startup")
        cnt = tm(cmd(COUNT), size=18)
        tr = tm(cmd(TRACE, 92), size=16, head=ENV + "  (lines cut at 90 columns by the command)")
        segs = VGroup(*[chip(s, c, 18) for s, c in (("headers: r--", DIM), ("code: r-x", GREEN),
                                                    ("constants: r--", BLUE), ("data: rw-", YELLOW))]).arrange(RIGHT, buff=0.2)
        n = chip("the LOAD segments from the ELF video, mapped by ld.so", PURPLE, 19)
        n2 = chip("well under a millisecond; matters only for thousands of starts a second", DIM, 19)
        fit(VGroup(cnt, tr, segs, n, n2).arrange(DOWN, buff=0.22))
        reveal(cnt, 1)
        reveal(tr, 1)
        self.add(t)
        self.L(0, FadeIn(cnt))
        self.L(1, show(cnt, 1, 3))
        self.L(2, FadeIn(tr), show(tr, 1, 4))
        self.L(3, show(tr, 4, 6))
        self.L(4, show(tr, 6, 9), LaggedStart(*[up(s) for s in segs], lag_ratio=0.3, run_time=1.2))
        self.L(5, up(n))
        self.L(6, up(n2))


class Tradeoffs(Sec):
    SID = "tradeoffs"

    def body(self):
        t = title("Static or dynamic?")
        hs = T("static", 28, YELLOW, weight="BOLD")
        hd = T("dynamic", 28, PURPLE, weight="BOLD")
        s1 = chip("+ one self-contained file: containers, rescue tools", GREEN, 19)
        s2 = chip("- each binary carries its own libc; a fix means rebuild all", RED, 19)
        d1 = chip("+ one copy on disk, and shared code pages in RAM", GREEN, 19)
        d2 = chip("+ a security fix reaches every program at next start", GREEN, 19)
        d3 = chip("- loader work at start, one indirection per call,", RED, 19)
        d3b = chip("   and 'cannot open shared object file'", RED, 19)
        left = VGroup(hs, s1, s2).arrange(DOWN, buff=0.25)
        right = VGroup(hd, d1, d2, d3, d3b).arrange(DOWN, buff=0.2)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.5, aligned_edge=UP))
        self.add(t)
        self.L(0, [FadeIn(hs), FadeIn(hd)])
        self.L(1, up(s1))
        self.L(2, up(s2))
        self.L(3, up(d1))
        self.L(4, up(d2))
        self.L(5, up(d3), up(d3b))


# ---------------------------------------------------------------- our own library
class MakeLib(Sec):
    SID = "make_lib"

    def body(self):
        t = title("Our own shared library")
        g = code(src("greet.c", 6, 13), 17, head="demo/greet.c  (lines 7-13)", language="c", max_w=8.0)
        a = code(src("app.c"), 17, head="demo/app.c", language="c", max_w=5.0)
        top = VGroup(g, a).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        b = tm(cmd(MKLIB, 100), size=17)
        flags = VGroup(chip("-fPIC: works at any address", BLUE, 19), chip("-shared: a .so, not an executable", BLUE, 19),
                       chip("-soname libgreet.so.1: the ABI name", PURPLE, 19)).arrange(RIGHT, buff=0.15)
        sym = chip("libgreet.so -> libgreet.so.1: only for the linker's -lgreet", DIM, 19)
        ver = chip("programs record the soname, so a libgreet.so.2 can live beside it", GREEN, 19)
        fit(VGroup(top, b, flags, sym, ver).arrange(DOWN, buff=0.22))
        reveal(b, 1)
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1, FadeIn(b), up(flags[0]))
        self.L(2, up(flags[1]))
        self.L(3, up(flags[2]))
        self.L(4, show(b, 1, 3), up(sym))
        self.L(5, up(ver))
        self.L(6, FadeIn(a))


class NotFound(Sec):
    SID = "not_found"

    def body(self):
        t = title("Linked fine. Fails to start.")
        a = tm(cmd(APP1, 110), size=17)
        b = tm(cmd(APP2), size=19)
        c1 = chip("-L. helps the linker only; it is not stored in the program", YELLOW, 20)
        c2 = chip("ld.so has its own search list: the current directory is not on it", BLUE, 20)
        c3 = chip("LD_LIBRARY_PATH: fine for a test, fragile otherwise", DIM, 20)
        fit(VGroup(a, c1, c2, b, c3).arrange(DOWN, buff=0.3))
        reveal(a, 1)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, show(a, 1, 2), Create(hl(a.lines[1], RED)))
        self.L(2, up(c1))
        self.L(3, up(c2))
        self.L(4, up(b), up(c3))


class Rpath(Sec):
    SID = "rpath"

    def body(self):
        t = title("RUNPATH: the search path inside the program")
        r = tm(cmd(RPATH, 100), size=17)
        o = chip("$ORIGIN = the directory of the executable", BLUE, 20)
        ship = chip("runs from anywhere, with the library next to it", GREEN, 20)
        var = chip("old DT_RPATH vs current DT_RUNPATH (LD_LIBRARY_PATH can override RUNPATH)", DIM, 19)
        fit(VGroup(r, o, ship, var).arrange(DOWN, buff=0.3))
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, up(o))
        self.L(2, show(r, 1, 4), Create(hl(VGroup(*r.lines[1:4]), PURPLE)))
        self.L(3, show(r, 6, 7), up(ship))
        self.L(4, show(r, 4, 6), Create(hl(r.lines[4], YELLOW)))
        self.L(5, up(var))


class Search(Sec):
    SID = "search"

    def body(self):
        t = title("Watching the search: LD_DEBUG=libs")
        r = tm(cmd(LIBS, 70), size=17, head=CUTH)
        order = VGroup(*[chip(s, c, 18) for s, c in (("RPATH (if no RUNPATH)", DIM), ("LD_LIBRARY_PATH", YELLOW),
                                                     ("RUNPATH", PURPLE), ("ld.so.cache", BLUE), ("/lib, /usr/lib", GREEN))])
        arrows = VGroup()
        order.arrange(RIGHT, buff=0.35)
        head = T("ld.so(8): search order", 18, DIM)
        og = VGroup(head, order).arrange(DOWN, buff=0.15)
        n = chip("RUNPATH applies to direct dependencies only", RED, 19)
        tool = chip("cannot find a library?  LD_DEBUG=libs first", GREEN, 19)
        fit(VGroup(r, og, VGroup(n, tool).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.3))
        for i in range(4):
            arrows.add(Arrow(order[i].get_right(), order[i + 1].get_left(), buff=0.05, color=DIM, stroke_width=3,
                             max_tip_length_to_length_ratio=0.4))
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, show(r, 1, 5), Create(h1 := hl(r.lines[4], GREEN)))
        self.L(2, FadeOut(h1), show(r, 5, 8))
        self.L(3, show(r, 8, 11))
        self.L(4, FadeIn(head), LaggedStart(*[FadeIn(x) for x in order], lag_ratio=0.3, run_time=1.5), FadeIn(arrows))
        self.L(5, up(n))
        self.L(6, up(tool))


# ---------------------------------------------------------------- PLT and GOT
class WhyPlt(Sec):
    SID = "why_plt"

    def body(self):
        t = title("Why a table?")
        q = chip("call puts  ->  where is puts?  a new address every run (ASLR)", YELLOW, 20)
        bad = chip("patch every call in the code?  then code pages are modified, not shared", RED, 19)
        code_ = box("code (read-only, shared)", 4.4, 2.2, BLUE, size=22, sub="main:\n  call puts@plt")
        plt = box("PLT stub", 3.0, 1.0, GREEN, size=22, sub="jmp *GOT[puts]")
        got = box("GOT slot for puts", 3.6, 1.0, YELLOW, size=22, sub="data, patched by ld.so")
        libc = box("puts in libc", 3.0, 1.0, PURPLE, size=22)
        right = VGroup(plt, got, libc).arrange(DOWN, buff=0.5)
        dia = VGroup(code_, right).arrange(RIGHT, buff=1.4)
        fit(VGroup(q, bad, dia).arrange(DOWN, buff=0.35))
        a1 = Arrow(code_.get_right(), plt.get_left(), buff=0.1, color=DIM, stroke_width=4)
        a2 = arrow(plt, got, DIM, how="down")
        a3 = arrow(got, libc, DIM, how="down")
        self.add(t)
        self.L(0, 0.2)
        self.L(1, up(q))
        self.L(2, up(bad))
        self.L(3, FadeIn(code_), FadeIn(got))
        self.L(4, Indicate(got, color=YELLOW), FadeIn(libc), GrowArrow(a3))
        self.L(5, FadeIn(plt), GrowArrow(a1), GrowArrow(a2))


class PltCode(Sec):
    SID = "plt_code"

    def body(self):
        t = title("The stub for puts")
        p = tm(cmd(PLT, 80), size=19)
        r = tm(cmd(REL), size=19)
        sec = chip(".plt.sec: Ubuntu builds with control-flow protection (CET)", DIM, 19)
        cost = chip("one extra indirect jump per call; branch prediction usually hides it", GREEN, 19)
        fit(VGroup(p, sec, r, cost).arrange(DOWN, buff=0.3))
        reveal(p, 1)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1, 2))
        self.L(1, up(sec))
        self.L(2, show(p, 2, 5), Create(hl(p.lines[3], YELLOW)))
        self.L(3, FadeIn(r), show(r, 1, 3), Create(hl(r.lines[2], YELLOW)))
        self.L(4, Indicate(r.lines[2], color=YELLOW))
        self.L(5, up(cost))


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("Lazy binding, caught in GDB")
        c = code(src("lazy.c", 7, 12), 17, head="demo/lazy.c  (lines 8-12)", language="c", max_w=5.0)
        b = tm(cmd(LAZY, 60), size=17, head="bash  (shortened)")
        top = VGroup(c, b).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        g = tm(cmd(GDBL, 74), size=17, head=CUTH)
        s1 = box("GOT[puts]", 2.4, 0.8, YELLOW, size=20)
        s2 = box(".plt slot: push 0", 2.9, 0.8, GREEN, size=20, sub="ends in ...030")
        s3 = box("PLT0", 1.6, 0.8, GREEN, size=20)
        s4 = box("ld.so resolver", 2.6, 0.8, PURPLE, size=20, sub="find puts, patch GOT")
        flow = VGroup(s1, s2, s3, s4).arrange(RIGHT, buff=0.55)
        n = chip("later calls jump straight to libc; never-called functions are never looked up", BLUE, 19)
        fit(VGroup(top, g, flow, n).arrange(DOWN, buff=0.3))
        fa = [Arrow(x.get_right(), y.get_left(), buff=0.05, color=DIM, stroke_width=3) for x, y in zip(flow[:-1], flow[1:])]
        reveal(g, 1)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(b), FadeIn(g))
        self.L(2, show(g, 1, 2), Create(h1 := hl(g.lines[1], YELLOW)))
        self.L(3, FadeIn(s1), GrowArrow(fa[0]), FadeIn(s2))
        self.L(4, GrowArrow(fa[1]), FadeIn(s3), GrowArrow(fa[2]), FadeIn(s4))
        self.L(5, FadeOut(h1), show(g, 2, 3), Create(hl(g.lines[2], GREEN)))
        self.L(6, up(n))


class BindNow(Sec):
    SID = "bind_now"

    def body(self):
        t = title("BIND_NOW and full RELRO")
        f1 = tm(cmd(NOW), size=18)
        f2 = tm(cmd(LAZY), size=18)
        g = tm(cmd(GDBN, 70), size=18, head=CUTH)
        c1 = chip("Ubuntu's GCC: -z now and -z relro by default", BLUE, 20)
        c2 = chip("full RELRO: GOT filled at start, then made read-only", GREEN, 20)
        c3 = chip("a writable GOT is an exploit target: overwrite puts' slot", RED, 20)
        c4 = chip("cost: slower start with many symbols;  LD_BIND_NOW=1 at run time", DIM, 19)
        fit(VGroup(VGroup(f1, f2).arrange(DOWN, buff=0.15), g, c1, c2, c3, c4).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, FadeIn(f1), FadeIn(f2))
        self.L(1, up(g), Create(hl(g.lines[1], GREEN)))
        self.L(2, up(c1))
        self.L(3, up(c2))
        self.L(4, up(c3))
        self.L(5, up(c4))


# ---------------------------------------------------------------- LD_PRELOAD
class PreloadIdea(Sec):
    SID = "preload_idea"

    def body(self):
        t = title("The first definition wins")
        names = [("mallocspy.so", PURPLE, "LD_PRELOAD: inserted first"), ("./app", FG, "the program"),
                 ("libgreet.so.1", BLUE, "its libraries, in load order"), ("libc.so.6", BLUE, ""),
                 ("ld-linux-x86-64.so.2", DIM, "")]
        rows = VGroup()
        for n, c, note in names:
            rows.add(VGroup(box(n, 4.0, 0.7, c, size=20), T(note or " ", 18, DIM)).arrange(RIGHT, buff=0.3))
        rows.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        q = chip("lookup of malloc: search top to bottom, stop at the first match", YELLOW, 20)
        n1 = chip("symbol interposition: calls from the program and from every library", GREEN, 20)
        n2 = chip("used by profilers, leak checkers, fake clocks in tests", DIM, 20)
        fit(VGroup(q, rows, n1, n2).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, up(q))
        self.L(1, LaggedStart(*[FadeIn(r) for r in rows[1:]], lag_ratio=0.25, run_time=1.4))
        self.L(2, FadeIn(rows[0], shift=DOWN * 0.3), Indicate(rows[0][0], color=PURPLE))
        self.L(3, up(n1))
        self.L(4, up(n2))


class SpyCode(Sec):
    SID = "spy_code"

    def body(self):
        t = title("mallocspy.c")
        pa = code(src("mallocspy.c", 29, 40), 17, head="demo/mallocspy.c  (lines 30-40)", language="c")
        fr = chip("free() is wrapped the same way (lines 54-61)", DIM, 19)
        pb = code(src("mallocspy.c", 40, 52), 17, head="demo/mallocspy.c  (lines 41-52)", language="c")
        p2 = code(src("mallocspy.c", 18, 28) + [" "] + src("mallocspy.c", 62, 67), 17,
                  head="demo/mallocspy.c  (lines 19-28 and 63-67)", language="c")
        fit(VGroup(pa, fr).arrange(DOWN, buff=0.3))
        fit(pb)
        fit(p2)
        A, B, M = pa.lines, pb.lines, p2.lines   # A: line - 30, B: line - 41
        # M: 0..9 = lines 19-28, 11..15 = lines 63-67
        self.add(t)
        self.L(0, FadeIn(pa), up(fr), Create(h0 := hl(A[0], BLUE)))
        self.L(1, FadeOut(h0), Create(h1 := hl(A[8], GREEN)))
        self.L(2, [FadeOut(pa), FadeOut(fr), FadeOut(h1), FadeIn(pb)], Create(h2 := hl(VGroup(*B[0:11]), YELLOW)))
        self.L(3, FadeOut(h2), Create(h3 := hl(VGroup(*B[7:9]), RED)))
        self.L(4, [FadeOut(pb), FadeOut(h3), FadeIn(pa)], Create(h4 := hl(VGroup(*A[1:8]), PURPLE)))
        self.L(5, [FadeOut(pa), FadeOut(h4), FadeIn(p2)], Create(hl(VGroup(*M[11:16]), GREEN)))
        self.L(6, Create(hl(VGroup(*M[2:5]), YELLOW)))


class SpyRun(Sec):
    SID = "spy_run"

    def body(self):
        t = title("Every malloc, from outside the program")
        b = tm(["$ gcc -O2 -Wall -fPIC -shared mallocspy.c -o mallocspy.so"] + cmd(SPY), size=18)
        v = tm(cmd(SPYV), size=18)
        o = chip("report before the greeting: piped stdout is flushed after our destructor", YELLOW, 19)
        l = tm(cmd(SPYLS), size=18)
        fit(VGroup(b, v, o, l).arrange(DOWN, buff=0.25))
        reveal(b, 1)
        reveal(v, 1)
        self.add(t)
        self.L(0, FadeIn(b), show(b, 1, 2))
        self.L(1, show(b, 2, 4), Create(hl(b.lines[2], GREEN)))
        self.L(2, FadeIn(v), show(v, 1, 3))
        self.L(3, show(v, 3, 5))
        self.L(4, up(o))
        self.L(5, up(l))


class SpyLimits(Sec):
    SID = "spy_limits"

    def body(self):
        t = title("Who binds to whom")
        r = tm(cmd(BIND, 100), size=16, head=CUTH)
        st = tm(cmd(SPYST), size=18)
        n1 = chip("static binary: no loader, so no LD_PRELOAD", RED, 19)
        n2 = chip("set-user-ID programs: secure-execution mode ignores preload paths with '/'", YELLOW, 19)
        n3 = chip("complete spies also wrap calloc, realloc, aligned_alloc ...", DIM, 19)
        fit(VGroup(r, VGroup(st, n1).arrange(RIGHT, buff=0.3), n2, n3).arrange(DOWN, buff=0.3))
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, show(r, 1, 5), [Create(h1 := hl(r.lines[2], BLUE)), Create(h2 := hl(r.lines[1], PURPLE)),
                                  Create(h3 := hl(r.lines[4], PURPLE))])
        self.L(2, [FadeOut(h1), FadeOut(h2), FadeOut(h3)], show(r, 5, 6), Create(hl(r.lines[5], GREEN)))
        self.L(3, FadeIn(st), up(n1))
        self.L(4, up(n2))
        self.L(5, up(n3))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("static: code copied in;  dynamic: NEEDED + ld.so at every start", BLUE),
                 ("soname = ABI;  RPATH, LD_LIBRARY_PATH, RUNPATH, cache, defaults", BLUE),
                 ("call -> PLT stub -> GOT slot: code stays shared and read-only", GREEN),
                 ("lazy: slot filled on first call;  Ubuntu: BIND_NOW + read-only GOT", GREEN),
                 ("first definition wins: LD_PRELOAD interposes malloc (not in static)", PURPLE)]
        cs = VGroup(*[chip(s, c, 20) for s, c in items]).arrange(DOWN, buff=0.18)
        nxt = chip("next in architecture: calling conventions and the stack (arch08)", YELLOW, 20)
        fit(VGroup(cs, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for i in range(5):
            self.L(i, up(cs[i]))
        self.L(5, up(nxt))
