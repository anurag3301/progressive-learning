"""tools07 scenes. Every terminal panel and compile line is copied from demo/out.txt (the
real run of demo/run.sh on a small VPS: Ubuntu 24.04, cmake 3.28.3, g++ 13.3). Compile
lines are shown as their space-separated tokens; long command lines are cut at the right
and the panel head says so. Code panels are the demo files (line ranges in the heads)."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, RoundedRectangle, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, cmake 3.28.3, g++ 13.3)"
CUTH = ENV + "  (shortened)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def src(path, a=0, b=None):
    return Path("demo", path).read_text(encoding="utf-8").splitlines()[a:b]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(cmd):
    """Lines printed by `$ cmd` in demo/out.txt (up to the next command)."""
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


def cut(l, n=78):
    return l if len(l) <= n else l[:n - 3] + "..."


def cmd(c, n=78, keep=None, show=None):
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


def tok(s, color=FG, size=18):
    t = T(s, size, color, mono=True)
    r = RoundedRectangle(width=t.width + 0.3, height=0.5, corner_radius=0.08, color=color,
                         fill_color=PANEL, fill_opacity=1, stroke_width=2)
    return VGroup(r, t.move_to(r))


def tokens(line, colors=None, maxw=11.5):
    """One real compile line split at spaces into token boxes, wrapped into rows."""
    colors = colors or {}
    toks = [tok(s, colors.get(s, FG)) for s in line.split()]
    rows, cur = VGroup(), VGroup()
    for t in toks:
        if len(cur) and cur.width + t.width + 0.15 > maxw:
            rows.add(cur.arrange(RIGHT, buff=0.15))
            cur = VGroup()
        cur.add(t)
    if len(cur):
        rows.add(cur.arrange(RIGHT, buff=0.15))
    g = rows.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
    g.toks = toks
    return g


TOKC = {"-DFDSUM_TRACE": RED, "-I./soup/../lib/src": RED, "-I./lib/src": RED,
        "-I./soup/../lib/include": GREEN, "-I./lib/include": GREEN,
        "-Wall": YELLOW, "-Wextra": YELLOW, "-std=c++17": PURPLE}


def labelled(label, g, color=DIM):
    return VGroup(T(label, 20, color, mono=True), g).arrange(DOWN, aligned_edge=LEFT, buff=0.12)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  07", 20, BLUE, weight="BOLD")
        big = T("CMake done right", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("many CMakeLists fight the tool", DIM, 20).next_to(bar, DOWN, buff=0.4)
        t1 = chip("one library + one app, built two ways", BLUE, 22).next_to(prev, DOWN, buff=0.3)
        t2 = VGroup(chip("variable soup", RED, 21), T("->", 24, DIM), chip("targets", GREEN, 21)).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        t3 = VGroup(*[chip(s, YELLOW, 20) for s in ("real compile lines", "what each target passes on")]).arrange(RIGHT, buff=0.25)
        t3.next_to(t2, DOWN, buff=0.2)
        t4 = VGroup(*[chip(s, PURPLE, 20) for s in ("install", "find_package", "presets")]).arrange(RIGHT, buff=0.25)
        t4.next_to(t3, DOWN, buff=0.2)
        env = T("small VPS  ·  CMake 3.28  ·  g++ 13.3  ·  every output is real", 20, GREEN).next_to(t4, DOWN, buff=0.3)
        fit(VGroup(card, bar, prev, t1, t2, t3, t4, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, up(t1))
        self.L(2, LaggedStart(*[up(c) for c in t2], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[up(c) for c in t3], lag_ratio=0.3, run_time=1.0))
        self.L(4, LaggedStart(*[up(c) for c in t4], lag_ratio=0.3, run_time=1.2))
        self.L(5, up(env))


# ---------------------------------------------------------------- what CMake is
class What(Sec):
    SID = "what"

    def body(self):
        t = title("A build system generator")
        a = box("CMakeLists.txt", 2.8, 1.0, FG, size=22, sub="your description")
        b = box("cmake", 2.3, 1.0, BLUE, size=24, sub="configure")
        c = box("Makefile\nbuild.ninja / .sln", 2.9, 1.2, YELLOW, size=20, sub="generated")
        d = box("make / ninja", 2.5, 1.0, GREEN, size=22, sub="build")
        row = VGroup(a, b, c, d).arrange(RIGHT, buff=0.7)
        gen = chip("not a build system: it writes the build files", BLUE, 21)
        st1 = T("configure step", 20, BLUE)
        st2 = T("build step", 20, GREEN)
        cmds = tm(["$ cmake -S soup -B build-soup", "$ cmake --build build-soup --verbose"],
                  head="the two steps  (from demo/run.sh, shortened)")
        lsb = cmd("ls build")
        bt = tm([lsb[0], "  ".join(lsb[1:])], size=18)
        grp = VGroup(row, gen, VGroup(st1, st2), cmds, bt).arrange(DOWN, buff=0.35)
        fit(grp)
        st1.next_to(VGroup(b, c), DOWN, buff=0.15)
        st2.next_to(d, DOWN, buff=0.15)
        a1, a2, a3 = arrow(a, b), arrow(b, c), arrow(c, d)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)], GrowArrow(a1), up(gen))
        self.L(1, GrowArrow(a2), FadeIn(c))
        self.L(2, GrowArrow(a3), FadeIn(d), [FadeIn(st1), FadeIn(st2)])
        self.L(3, up(cmds))
        self.L(4, up(bt))
        self.L(5, Indicate(bt, color=GREEN), Indicate(b, color=BLUE))


# ---------------------------------------------------------------- the example
class Project(Sec):
    SID = "project"

    def body(self):
        t = title("The running example: fdsum")
        rows_s = [("lib/src/fdsum.cpp", "the library: adler32()", FG),
                  ("lib/include/fdsum/fdsum.h", "public header", GREEN),
                  ("lib/src/detail.h", "private header", RED),
                  ("app/main.cpp", "the app", BLUE),
                  ("soup/CMakeLists.txt", "style 1: variable soup", YELLOW),
                  ("CMakeLists.txt", "style 2: targets", YELLOW)]
        rows = VGroup(*[VGroup(T(p, 20, c, mono=True), T(n, 18, DIM)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
                        for p, n, c in rows_s]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        h = code(src("lib/include/fdsum/fdsum.h"), 18, head="lib/include/fdsum/fdsum.h", max_w=7.2, max_h=4.6)
        d = code(src("lib/src/detail.h"), 18, head="lib/src/detail.h", max_w=7.2, max_h=4.6)
        m = code(src("app/main.cpp"), 18, head="app/main.cpp", max_w=7.2, max_h=4.6)
        priv = chip("only fdsum.cpp may include it", RED, 20)
        tr = chip("FDSUM_TRACE: a macro for the library only", RED, 20)
        right = VGroup(h, d, m)
        lay = VGroup(rows, VGroup(h, VGroup(priv, tr).arrange(DOWN, buff=0.15))).arrange(RIGHT, buff=0.6)
        fit(lay)
        for p in (d, m):
            p.move_to(h, aligned_edge=UP)
        VGroup(priv, tr).arrange(DOWN, buff=0.15).next_to(d, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(rows[0]))
        self.L(1, FadeIn(rows[1]), FadeIn(h))
        self.L(2, FadeIn(rows[2]), FadeOut(h), FadeIn(d))
        self.L(3, up(priv))
        self.L(4, up(tr))
        self.L(5, [FadeIn(rows[3]), FadeIn(rows[4]), FadeIn(rows[5])],
               [FadeOut(d), FadeOut(priv), FadeOut(tr), FadeIn(m)])


# ---------------------------------------------------------------- the soup
class SoupFile(Sec):
    SID = "soup_file"

    def body(self):
        t = title("Style 1: variable soup")
        c = code(src("soup/CMakeLists.txt"), 19, head="demo/soup/CMakeLists.txt", language="cmake")
        n1 = chip("directory-wide: every target in this directory and below", YELLOW, 20)
        n2 = chip("the flags belong to the directory, not to the library", RED, 20)
        fit(VGroup(c, n1, n2).arrange(DOWN, buff=0.25))
        L = c.lines
        h1, h2, h3, h4 = hl(L[5]), hl(L[6], RED), hl(L[7], RED), hl(VGroup(*L[9:12]), BLUE)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h1))
        self.L(2, Create(h2))
        self.L(3, Create(h3), up(n1))
        self.L(4, Create(h4))
        self.L(5, up(n2))


class SoupRun(Sec):
    SID = "soup_run"

    def body(self):
        t = title("What every target gets")
        c = "cmake -S soup -B build-soup > /dev/null && cmake --build build-soup --verbose | grep -E -- '-o .*(fdsum|main)\\.cpp\\.o' | sed -e 's/ -MD.*//' -e \"s|$PWD|.|g\""
        out = run(c)
        head = T(cut("$ " + c, 70) + "   (shortened)", 16, DIM, mono=True)
        lib = labelled("compiling lib/src/fdsum.cpp:", tokens(out[0], TOKC))
        app = labelled("compiling app/main.cpp:", tokens(out[1], TOKC))
        rt = tm(cmd("./build-soup/app"), size=18)
        n1 = chip("50 targets: each one built with the union of all settings", YELLOW, 20)
        n2 = chip("and nothing stops main.cpp from including detail.h", RED, 20)
        fit(VGroup(head, lib, app, rt, VGroup(n1, n2).arrange(DOWN, buff=0.12)).arrange(DOWN, aligned_edge=LEFT, buff=0.25))
        at = app[1].toks
        bad = VGroup(at[1], at[3])
        self.add(t)
        self.L(0, FadeIn(head))
        self.L(1, FadeIn(lib[0]), LaggedStart(*[up(x) for x in lib[1].toks], lag_ratio=0.15, run_time=1.4))
        self.L(2, FadeIn(app[0]), LaggedStart(*[up(x) for x in at], lag_ratio=0.15, run_time=1.4),
               Indicate(bad, color=RED))
        self.L(3, up(rt), Create(hl(rt.lines[2], RED)))
        self.L(4, up(n1))
        self.L(5, up(n2))


# ---------------------------------------------------------------- targets
class Targets(Sec):
    SID = "targets"

    def body(self):
        t = title("Targets carry requirements")
        top = chip("modern CMake (3.0 onward): think in targets", BLUE, 22)
        kinds = VGroup(*[chip(s, FG, 20) for s in ("add_library", "add_executable", "imported package")]).arrange(RIGHT, buff=0.3)
        tgt = box("fdsum", 6.4, 1.5, BLUE, size=28,
                  sub="sources · include dirs · definitions · options · features", subsize=18)
        bld = box("build requirements", 4.6, 1.0, GREEN, size=22, sub="used to compile fdsum itself")
        use = box("usage requirements", 4.6, 1.0, PURPLE, size=22, sub="given to every target that links fdsum")
        pair = VGroup(bld, use).arrange(RIGHT, buff=0.8)
        app = box("app", 2.2, 0.8, FG, size=24)
        lnk = chip("target_link_libraries(app ... fdsum) = give me what I need to use you", YELLOW, 19)
        grp = VGroup(top, kinds, tgt, pair, app, lnk).arrange(DOWN, buff=0.3)
        fit(grp)
        app.set_x(use.get_x())
        a1 = arrow(use, app, PURPLE, how="down")
        self.add(t)
        self.L(0, up(top))
        self.L(1, LaggedStart(*[up(k) for k in kinds], lag_ratio=0.3, run_time=1.0))
        self.L(2, FadeIn(tgt))
        self.L(3, FadeIn(bld))
        self.L(4, FadeIn(use), GrowArrow(a1), FadeIn(app))
        self.L(5, up(lnk))


class Keywords(Sec):
    SID = "keywords"

    def body(self):
        t = title("PRIVATE, INTERFACE, PUBLIC")
        data = [("keyword", "builds me", "my users", "typical use", DIM),
                ("PRIVATE", "yes", "no", "warnings, private headers, impl-only deps", GREEN),
                ("INTERFACE", "no", "yes", "header-only libraries", PURPLE),
                ("PUBLIC", "yes", "yes", "what your public headers need", BLUE)]
        widths = [2.6, 1.9, 1.9, 6.4]
        rows = VGroup()
        for i, (k, a, b, u, col) in enumerate(data):
            cells_ = VGroup()
            for j, s in enumerate((k, a, b, u)):
                c = col if j == 0 else (GREEN if s == "yes" else RED if s == "no" else (DIM if i == 0 else FG))
                tx = T(s, 22 if j < 3 else 20, c, mono=(j == 0 and i > 0), weight="BOLD" if i == 0 or j == 0 else "NORMAL")
                cell = VGroup(RoundedRectangle(width=widths[j], height=0.75, corner_radius=0.06, color=DIM,
                                               stroke_width=1, fill_color=PANEL, fill_opacity=1), tx)
                tx.move_to(cell[0])
                cells_.add(cell)
            rows.add(cells_.arrange(RIGHT, buff=0.08))
        rows.arrange(DOWN, buff=0.08)
        rule = chip("a public header mentions it -> PUBLIC;  only .cpp files -> PRIVATE", YELLOW, 20)
        cmds = VGroup(*[T(s, 18, FG, mono=True) for s in (
            "target_include_directories", "target_compile_definitions", "target_compile_options",
            "target_compile_features", "target_link_libraries")])
        cmds = VGroup(VGroup(*cmds[:3]).arrange(RIGHT, buff=0.4), VGroup(*cmds[3:]).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.12)
        fit(VGroup(rows, rule, cmds).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(rows[0]))
        self.L(1, up(rows[1]))
        self.L(2, up(rows[2]))
        self.L(3, up(rows[3]))
        self.L(4, up(rule))
        self.L(5, LaggedStart(*[FadeIn(x) for x in (*cmds[0], *cmds[1])], lag_ratio=0.2, run_time=1.2))


# ---------------------------------------------------------------- the target version
class TargetFile(Sec):
    SID = "target_file"

    def body(self):
        t = title("Style 2: targets")
        c = code(src("CMakeLists.txt", 2, 17), 19, head="demo/CMakeLists.txt  (lines 3-17)", language="cmake")
        n = chip("nothing global: each setting sits on the target it belongs to", GREEN, 20)
        fit(VGroup(c, n).arrange(DOWN, buff=0.25))
        L = c.lines   # index = file line - 3
        h = [hl(VGroup(*L[3:5]), BLUE), hl(L[5], PURPLE), hl(VGroup(*L[6:9]), GREEN), hl(L[9], RED),
             hl(VGroup(*L[10:12]), RED), hl(VGroup(*L[13:15]), YELLOW)]
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h[0]))
        self.L(2, Create(h[1]))
        self.L(3, Create(h[2]), Create(h[3]))
        self.L(4, Create(h[4]))
        self.L(5, Create(h[5]))
        self.L(6, up(n))


class TargetRun(Sec):
    SID = "target_run"

    def body(self):
        t = title("What each target gets now")
        c = "cmake -S . -B build > /dev/null && cmake --build build --verbose | grep -E -- '-o .*(fdsum|main)\\.cpp\\.o' | sed -e 's/ -MD.*//' -e \"s|$PWD|.|g\""
        out = run(c)
        head = T(cut("$ " + c, 70) + "   (shortened)", 16, DIM, mono=True)
        lib = labelled("compiling lib/src/fdsum.cpp:", tokens(out[0], TOKC))
        app = labelled("compiling app/main.cpp:", tokens(out[1], TOKC))
        rt = tm(cmd("./build/app"), size=18)
        part1 = VGroup(head, lib, app, rt).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        fit(part1)
        g = "grep -E 'CXX_(FLAGS|DEFINES|INCLUDES)' build/CMakeFiles/fdsum.dir/flags.make build/CMakeFiles/app.dir/flags.make | sed \"s|$PWD|.|g\""
        fm = tm([cut("$ " + g, 60)] + [l.replace("build/CMakeFiles/", "") for l in run(g)], size=18,
                head=ENV + "  (shortened: build/CMakeFiles/ left out)")
        fit(fm)
        reveal(fm, 1)
        self.add(t)
        self.L(0, FadeIn(head))
        self.L(1, FadeIn(lib[0]), LaggedStart(*[up(x) for x in lib[1].toks], lag_ratio=0.15, run_time=1.2))
        self.L(2, FadeIn(app[0]), LaggedStart(*[up(x) for x in app[1].toks], lag_ratio=0.3, run_time=0.8),
               Indicate(app[1].toks[1], color=GREEN))
        self.L(3, up(rt))
        self.L(4, FadeOut(part1), FadeIn(fm))
        self.L(5, show(fm, 1, 4), show(fm, 4, 7))


# ---------------------------------------------------------------- PRIVATE holds
class Peek(Sec):
    SID = "peek"

    def body(self):
        t = title("PRIVATE really is private")
        p = code(src("app/peek.cpp"), 18, head="demo/app/peek.cpp", max_w=12.5)
        k = code(src("CMakeLists.txt", 18, 21), 18, head="demo/CMakeLists.txt  (lines 19-21)", language="cmake", max_w=12.5)
        c = "cmake --build build --target peek 2>&1 | grep -E 'error|Error' | sed \"s|$PWD|.|g\""
        e = tm(cmd(c, 70, keep=1), size=18, head=CUTH)
        n1 = chip("detail.h is not on app's include path: fdsum may change it freely", GREEN, 20)
        n2 = chip("the soup version would have compiled this", YELLOW, 20)
        fit(VGroup(p, k, e, VGroup(n1, n2).arrange(DOWN, buff=0.12)).arrange(DOWN, aligned_edge=LEFT, buff=0.25))
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(p), Create(hl(p.lines[3], RED)))
        self.L(2, FadeIn(k))
        self.L(3, up(e), Create(hl(e.lines[1], RED)))
        self.L(4, up(n1))
        self.L(5, up(n2))


class StdFlag(Sec):
    SID = "std_flag"

    def body(self):
        t = title("Where is -std=c++17?")
        c = code(src("CMakeLists.txt", 7, 8), 20, head="demo/CMakeLists.txt  (line 8)", language="cmake")
        q = chip("app's compile line:  /usr/bin/c++  -I./lib/include   (no -std flag)", RED, 20)
        doc = VGroup(T("\"If the compiler's default standard level is at least that of the", 20, FG),
                     T("requested feature, CMake may omit the -std= flag.\"", 20, FG),
                     T("cmake-compile-features(7), CMake 3.28", 16, DIM)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        g = tm(cmd("g++ -dM -E -x c++ /dev/null | grep __cplusplus"), size=20)
        n20 = chip("cxx_std_20 instead: -std=gnu++20 for fdsum and for app (tried on the VPS)", YELLOW, 19)
        n = chip("put the standard on the target that needs it, not in CMAKE_CXX_FLAGS", GREEN, 20)
        fit(VGroup(c, q, doc, g, n20, n).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(c), up(q))
        self.L(1, FadeIn(doc))
        self.L(2, up(g))
        self.L(3, up(n20))
        self.L(4, up(n))


class Transitive(Sec):
    SID = "transitive"

    def body(self):
        t = title("Requirements travel along links")
        cols = VGroup()
        for kw, col, res, why in (("PUBLIC", GREEN, "app gets fdsum's include path", "net's headers include fdsum.h"),
                                  ("PRIVATE", RED, "app gets nothing from fdsum", "only net's .cpp files use fdsum")):
            a = box("app", 2.4, 0.8, FG, size=24)
            n = box("net", 2.4, 0.8, BLUE, size=24, sub="a library")
            f = box("fdsum", 2.4, 0.8, PURPLE, size=24)
            ch = VGroup(a, n, f).arrange(DOWN, buff=0.75)
            lab1 = T("links PRIVATE", 18, DIM).next_to((a.get_bottom() + n.get_top()) / 2, RIGHT, buff=0.25)
            lab2 = T("links " + kw, 20, col, weight="BOLD").next_to((n.get_bottom() + f.get_top()) / 2, RIGHT, buff=0.25)
            w = T(why, 17, DIM)
            r = chip(res, col, 19)
            low = VGroup(w, r).arrange(DOWN, buff=0.12)
            cols.add(VGroup(VGroup(ch, lab1, lab2), low).arrange(DOWN, buff=0.25))
        cols.arrange(RIGHT, buff=1.2, aligned_edge=UP)
        n1 = chip("static libs: libfdsum.a is still on app's link line (linking, not compiling)", YELLOW, 19)
        n2 = chip("the keyword is a statement about your headers", BLUE, 20)
        notes = VGroup(n1, n2).arrange(DOWN, buff=0.12)
        grp = VGroup(cols, notes).arrange(DOWN, buff=0.35)
        fit(grp)
        arrs = []
        for c in cols:
            a, n, f = c[0][0]
            arrs.append((arrow(a, n, how="down"), arrow(n, f, how="down")))
        # c[0] = (chain, lab1, lab2), c[1] = (why, result)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, [FadeIn(cols[0][0][0]), FadeIn(cols[0][0][1]), FadeIn(cols[1][0][0]), FadeIn(cols[1][0][1]),
                   *[GrowArrow(x) for x in (*arrs[0], *arrs[1])]])
        self.L(2, FadeIn(cols[0][0][2]), FadeIn(cols[0][1][0]), up(cols[0][1][1]))
        self.L(3, FadeIn(cols[1][0][2]), FadeIn(cols[1][1][0]), up(cols[1][1][1]))
        self.L(4, up(n1))
        self.L(5, up(n2))


# ---------------------------------------------------------------- out of source
class Oos(Sec):
    SID = "oos"

    def body(self):
        t = title("Out-of-source builds")
        srcb = box("demo/  (sources)", 4.2, 1.6, FG, size=22, sub="app/  lib/  soup/  consumer/\nCMakeLists.txt  CMakePresets.json")
        b1 = box("build/", 2.4, 0.8, GREEN, size=22)
        b2 = box("build-soup/", 2.4, 0.8, YELLOW, size=22)
        outs = VGroup(b1, b2).arrange(DOWN, buff=0.3)
        dia = VGroup(srcb, outs).arrange(RIGHT, buff=2.0)
        f = tm(cmd("find . -name CMakeCache.txt | sort"), size=18)
        lsb = tm(cmd("ls build"), size=18)
        terms = VGroup(f, lsb).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        n1 = chip("clean = delete one directory;  debug and release side by side", GREEN, 20)
        n2 = chip("never run  cmake .  inside the source tree", RED, 20)
        fit(VGroup(dia, terms, VGroup(n1, n2).arrange(DOWN, buff=0.12)).arrange(DOWN, buff=0.3))
        a1, a2 = arrow(srcb, b1), arrow(srcb, b2)
        self.add(t)
        self.L(0, FadeIn(srcb), GrowArrow(a1), GrowArrow(a2), FadeIn(outs))
        self.L(1, up(f))
        self.L(2, up(lsb))
        self.L(3, up(n1))
        self.L(4, up(n2))


class Genex(Sec):
    SID = "genex"

    def body(self):
        t = title("Generator expressions")
        c = code(src("CMakeLists.txt", 8, 12), 19, head="demo/CMakeLists.txt  (lines 9-12)", language="cmake")
        n = chip("$<...> is evaluated when the build files are generated", BLUE, 20)
        r1 = VGroup(chip("BUILD_INTERFACE", GREEN, 20), T("->", 22, DIM),
                    T("<source dir>/lib/include   (building this project)", 20, FG)).arrange(RIGHT, buff=0.25)
        r2 = VGroup(chip("INSTALL_INTERFACE", PURPLE, 20), T("->", 22, DIM),
                    T("<install prefix>/include   (after install)", 20, FG)).arrange(RIGHT, buff=0.25)
        rows = VGroup(r1, r2).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        w = chip("without it the package would point into your source tree; CMake refuses", RED, 19)
        fit(VGroup(c, n, rows, w).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c), Create(hl(VGroup(*c.lines[1:3]), YELLOW)))
        self.L(1, up(n))
        self.L(2, up(r1))
        self.L(3, up(r2))
        self.L(4, up(w))


# ---------------------------------------------------------------- install + find_package
class Install(Sec):
    SID = "install"

    def body(self):
        t = title("Installing a package")
        c = code(src("CMakeLists.txt", 22, 28), 18, head="demo/CMakeLists.txt  (lines 23-28)", language="cmake")
        f = tm(cmd("cmake --install build --prefix $PWD/inst > /dev/null && find inst -type f | sort"), size=18)
        g = tm(cmd("grep -E 'add_library|INTERFACE_' inst/lib/cmake/fdsum/fdsumConfig.cmake"), size=18)
        nd = chip("detail.h was not installed", RED, 20)
        fit(VGroup(c, f, nd).arrange(DOWN, aligned_edge=LEFT, buff=0.3))
        g.move_to(c, aligned_edge=UP + LEFT)
        if g.width > 13.2:
            g.scale_to_fit_width(13.2).move_to(c, aligned_edge=UP + LEFT)
        reveal(g, 2)
        self.add(t)
        self.L(0, FadeIn(c), Create(h1 := hl(VGroup(*c.lines[2:4]), BLUE)))
        self.L(1, FadeOut(h1), Create(h2 := hl(VGroup(*c.lines[4:6]), PURPLE)))
        self.L(2, up(f))
        self.L(3, up(nd), Indicate(VGroup(*f.lines[1:2]), color=GREEN))
        self.L(4, FadeOut(c), FadeOut(h2), FadeIn(g))
        self.L(5, show(g, 2, 4))


class Consumer(Sec):
    SID = "consumer"

    def body(self):
        t = title("find_package from another project")
        c = code(src("consumer/CMakeLists.txt"), 19, head="demo/consumer/CMakeLists.txt", language="cmake")
        r = tm(cmd("cmake -S consumer -B build-consumer -DCMAKE_PREFIX_PATH=$PWD/inst > /dev/null && cmake --build build-consumer > /dev/null && ./build-consumer/consumer", 74),
               size=18, head=CUTH)
        n1 = chip("fdsum::fdsum has '::', so it must be a target: a typo fails at configure time", GREEN, 19)
        n2 = chip("a plain name like fdsum falls back to -lfdsum if no such target exists", YELLOW, 19)
        n3 = chip("real packages also install a version file (left out here)", DIM, 19)
        fit(VGroup(c, r, VGroup(n1, n2, n3).arrange(DOWN, buff=0.12)).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(hl(c.lines[4], BLUE)))
        self.L(2, Create(hl(c.lines[6], GREEN)))
        self.L(3, up(r))
        self.L(4, up(n1))
        self.L(5, up(n2))
        self.L(6, up(n3))


# ---------------------------------------------------------------- presets
class Presets(Sec):
    SID = "presets"

    def body(self):
        t = title("CMakePresets.json")
        top = chip("names for build directories, build types and options; checked in", BLUE, 20)
        j = code(src("CMakePresets.json"), 16, head="demo/CMakePresets.json", language="json", max_w=6.4)
        lp = tm(cmd("cmake --list-presets"), size=18)
        rel = tm(cmd("cmake --preset release > /dev/null && cmake --build --preset release > /dev/null && ./build/release/app hello", 44),
                 size=18, head="bash  (shortened)")
        right = VGroup(lp, rel).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        v = chip("presets: CMake 3.19+;  schema version 3: 3.21+", YELLOW, 19)
        body = VGroup(j, VGroup(right, v).arrange(DOWN, buff=0.3)).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        fit(VGroup(top, body).arrange(DOWN, buff=0.3))
        reveal(rel, 1)
        self.add(t)
        self.L(0, up(top))
        self.L(1, FadeIn(j))
        self.L(2, Create(hl(VGroup(*j.lines[2:14]), GREEN)))
        self.L(3, Create(hl(VGroup(*j.lines[14:18]), PURPLE)), up(v))
        self.L(4, up(lp), FadeIn(rel))
        self.L(5, show(rel, 1, 2))


class BuildTypes(Sec):
    SID = "build_types"

    def body(self):
        t = title("Build types change the flags")
        cap = T("CXX_FLAGS of fdsum, from each build's CMakeFiles/fdsum.dir/flags.make", 20, DIM)
        rel = run("grep CXX_FLAGS build/release/CMakeFiles/fdsum.dir/flags.make")[0]
        dbg = run("cmake --preset debug > /dev/null && cmake --build --preset debug > /dev/null && grep CXX_FLAGS build/debug/CMakeFiles/fdsum.dir/flags.make")[0]
        g = "grep -E 'CXX_(FLAGS|DEFINES|INCLUDES)' build/CMakeFiles/fdsum.dir/flags.make build/CMakeFiles/app.dir/flags.make | sed \"s|$PWD|.|g\""
        none = [l for l in run(g) if "fdsum.dir" in l and "CXX_FLAGS" in l][0].split(":", 1)[1]
        rows_s = [("Release", rel, GREEN), ("Debug", dbg, BLUE), ("(none)", none, RED),
                  ("RelWithDebInfo", "-O2 -g -DNDEBUG  on GCC (from memory, not run here)", DIM)]
        rows = VGroup(*[VGroup(chip(k, c, 20), T(v, 20, FG if c != DIM else DIM, mono=True)).arrange(RIGHT, buff=0.4)
                        for k, v, c in rows_s]).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        for r in rows:
            r[1].set_x(r[1].get_x())
        x0 = max(r[0].get_right()[0] for r in rows) + 0.4
        for r in rows:
            r[0].align_to(rows, LEFT)
            r[1].next_to([x0, r[0].get_y(), 0], RIGHT, buff=0)
        n = chip("no build type with Makefiles or Ninja: unoptimised. Always pick one.", RED, 20)
        fit(VGroup(cap, rows, n).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(cap))
        self.L(1, up(rows[0]))
        self.L(2, up(rows[1]))
        self.L(3, up(rows[2]))
        self.L(4, up(n))
        self.L(5, up(rows[3]))


# ---------------------------------------------------------------- mistakes + recap
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        pairs = [("include_directories, add_definitions, CMAKE_CXX_FLAGS", "target_* commands"),
                 ("everything PUBLIC", "PRIVATE by default"),
                 ("linking a bare name or path", "link a target, ns::name"),
                 ("cmake . in the sources;  no build type", "-B build;  a preset"),
                 ("hard-coded absolute paths", "genex + find_package")]
        rows = VGroup()
        for i, (bad, good) in enumerate(pairs):
            rows.add(VGroup(T(f"{i + 1}", 24, DIM, weight="BOLD"), chip(bad, RED, 19), T("->", 22, DIM),
                            chip(good, GREEN, 19)).arrange(RIGHT, buff=0.25))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        fit(rows)
        self.add(t)
        self.L(0, 0.2)
        for i in range(5):
            self.L(i + 1, up(rows[i]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("configure: cmake -S . -B build;  build: cmake --build build", BLUE),
                 ("targets: build requirements + usage requirements", BLUE),
                 ("PRIVATE me · INTERFACE my users · PUBLIC both, along the links", GREEN),
                 ("app got one include path; detail.h stayed out of reach", GREEN),
                 ("install(EXPORT) -> find_package + one link line", PURPLE),
                 ("presets: named build dirs and build types", PURPLE)]
        cs = VGroup(*[chip(s, c, 20) for s, c in items]).arrange(DOWN, buff=0.15)
        nxt = chip("next in tools: warnings and static analysis (tools08)", YELLOW, 20)
        fit(VGroup(cs, nxt).arrange(DOWN, buff=0.35))
        self.add(t)
        for i in range(6):
            self.L(i, up(cs[i]))
        self.L(6, up(nxt))
