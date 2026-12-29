"""tools07 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, cmake 3.28.3, g++ 13.3); CMake code is read from the demo files or marked
as simplified."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, cmake 3.28.3, g++ 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def cmd(prefix, nth=0):
    """Output lines of the nth command of demo/out.txt that starts with prefix."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ "):
            break
        if l.strip():
            res.append(l)
    return res


def lines(name, a, b):
    """Lines of a demo file from the first one starting with a to the next starting with b, no comments."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if l.startswith(a))
    j = next(k for k in range(i, len(ls)) if ls[k].startswith(b))
    return [l.split("  #")[0].rstrip() for l in ls[i:j + 1]]


def cm(ls, size=22, head="demo/CMakeLists.txt (excerpt)"):
    return code(ls, size, head=head, language="cmake")


def flags(line, size=21):
    """The options of one real compile line as chips: red = debug switch, green/purple = public/private header folder."""
    out = []
    for x in line.split()[1:]:
        x = x.replace("/soup/..", "")
        c = RED if x == "-DFDSUM_TRACE" else (GREEN if x.endswith("lib/include") else (PURPLE if x.endswith("lib/src") else DIM))
        out.append(chip(x, c, size))
    return VGroup(*out).arrange(RIGHT, buff=0.15)


def compiled(name, line, note):
    return VGroup(T(name + note, 22, FG), flags(line)).arrange(DOWN, buff=0.18, aligned_edge=LEFT)


SOUP = cmd("cmake -S soup")
MODERN = cmd("cmake -S . -B build")


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  07", 20, BLUE, weight="BOLD")
        big = T("CMake, the calm way", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        f = box("CMakeLists.txt", 4.4, 1.2, DIM, size=26, sub="copied from an old project", subsize=17)
        r = row(chip("the messy way", RED, 26), chip("the calm way", GREEN, 26), buff=1.0)
        fit(stack(kick, big, bar, f, r, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)])
        self.L(1, FadeIn(f))
        self.L(2, Indicate(f, color=YELLOW))
        self.L(3)
        self.L(4)
        self.L(5, f[0].animate.set_stroke(GREEN))
        self.L(6)
        self.L(7, up(r[0]), up(r[1]))
        self.L(8)


class What(Sec):
    SID = "what"

    def body(self):
        t = title("An architect and a builder")
        a = box("your description", 3.6, 1.2, YELLOW, size=24, sub="CMakeLists.txt", subsize=18)
        b = box("the plan", 3.0, 1.2, PURPLE, size=24, sub="Makefile", subsize=18)
        c = box("your program", 3.0, 1.2, GREEN, size=24)
        r = row(a, b, c, buff=1.6)
        s = row(chip("1. configure:  CMake", BLUE, 26), chip("2. build:  make", BLUE, 26), buff=0.9)
        fit(stack(r, s, buff=1.3))
        a1, a2 = arrow(a, b, how="right"), arrow(b, c, how="right")
        l1, l2 = T("architect", 19, DIM), T("builder", 19, DIM)
        l1.move_to([a1.get_x(), r.get_top()[1] + 0.3, 0])
        l2.move_to([a2.get_x(), r.get_top()[1] + 0.3, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(l1), FadeIn(l2))
        self.L(3, FadeIn(b))
        self.L(4, Indicate(l1, color=BLUE))
        self.L(5)
        self.L(6, FadeIn(a), GrowArrow(a1))
        self.L(7, GrowArrow(a2))
        self.L(8)
        self.L(9, up(s[0]), up(s[1]))
        self.L(10)


class Project(Sec):
    SID = "project"

    def body(self):
        t = title("One library, one app")
        app = box("app", 3.0, 1.5, YELLOW, size=30)
        fr = box("public header", 3.8, 0.85, GREEN, size=22, sub="front door", subsize=16)
        ki = box("private header", 3.8, 0.85, PURPLE, size=22, sub="kitchen", subsize=16)
        sw = box("debug switch", 3.8, 0.85, RED, size=22, sub="FDSUM_TRACE", subsize=16)
        lb = T("library: checksum of a text", 24, BLUE)
        lib = stack(lb, fr, ki, sw, buff=0.22)
        g = row(app, lib, buff=2.6)
        al = T("alarm, if the switch leaks", 18, RED)
        fit(g)
        fm = hl(lib, BLUE, 0.2)
        al.next_to(app, DOWN, buff=0.25)
        a = arrow(app, fr, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(lb), Create(fm))
        self.L(2, up(fr))
        self.L(3, up(ki))
        self.L(4)
        self.L(5, up(sw))
        self.L(6, FadeIn(app), GrowArrow(a))
        self.L(7)
        self.L(8, FadeIn(al))


class SoupFile(Sec):
    SID = "soup_file"

    def body(self):
        t = title("Variable soup")
        l = lines("soup/CMakeLists.txt", "set(CMAKE", "add_definitions")
        c = cm(l, 23, "demo/soup/CMakeLists.txt (excerpt)")
        q = T("Who is this for?", 30, YELLOW)
        n = chip("everyone in this folder", RED, 27)
        fit(stack(c, q, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4, FadeOut(h))
        self.L(5, up(q))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class SoupRun(Sec):
    SID = "soup_run"

    def body(self):
        t = title("Everybody eats the same")
        a = compiled("library", SOUP[0], "  (options of the real compile line)")
        b = compiled("app", SOUP[1], "")
        p = tm(["$ ./build-soup/app"] + cmd("./build-soup/app"), 23)
        fit(stack(a, b, p, buff=0.55, aligned_edge=LEFT))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), FadeIn(b))
        self.L(2, [Create(h1 := hl(a[1])), Create(h2 := hl(b[1]))])
        self.L(3, [FadeOut(h1), FadeOut(h2)], [Create(h3 := hl(b[1][0], RED)), Create(h4 := hl(b[1][2], RED))])
        self.L(4, FadeIn(p))
        self.L(5, show(p, 1))
        self.L(6, show(p, 2), Create(hl(p.lines[2], RED)))
        self.L(7, [FadeOut(h3), FadeOut(h4)])
        self.L(8)
        self.L(9)


class Targets(Sec):
    SID = "targets"

    def body(self):
        t = title("Think in targets")
        a = box("library", 5.0, 2.4, BLUE, size=30, sub="its own settings", subsize=20)
        b = box("app", 5.0, 2.4, YELLOW, size=30, sub="its own settings", subsize=20)
        q = T("How does the app get what it needs?", 28, FG)
        g = stack(row(b, a, buff=2.2), q, buff=0.8)
        fit(g)
        ar = arrow(a, b, GREEN, how="right")
        for x in (a, b):
            x[1][1].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a[0]), FadeIn(a[1][0]), [FadeIn(b[0]), FadeIn(b[1][0])])
        self.L(3, [a[1][1].animate.set_opacity(1), b[1][1].animate.set_opacity(1)])
        self.L(4)
        self.L(5, Indicate(a[1], color=BLUE), Indicate(b[1], color=YELLOW))
        self.L(6)
        self.L(7)
        self.L(8, up(q))
        self.L(9, GrowArrow(ar))


class Keywords(Sec):
    SID = "keywords"

    def body(self):
        t = title("Three words")
        g = row(box("PRIVATE", 3.9, 1.5, PURPLE, size=28, sub="only for me", subsize=20),
                box("PUBLIC", 3.9, 1.5, GREEN, size=28, sub="for me and my users", subsize=20),
                box("INTERFACE", 3.9, 1.5, BLUE, size=28, sub="only for my users", subsize=20), buff=0.4)
        a = chip("it shows up in my public header:  PUBLIC", GREEN, 25)
        b = chip("only my own source files use it:  PRIVATE", PURPLE, 25)
        fit(stack(g, a, b, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3, up(g[2]))
        self.L(4, g[2].animate.set_opacity(0.35))
        self.L(5)
        self.L(6, up(a))
        self.L(7, up(b))
        self.L(8, Indicate(g[0], color=PURPLE))
        self.L(9)


class TargetFile(Sec):
    SID = "target_file"

    def body(self):
        t = title("The library, the calm way")
        c = cm(["add_library(fdsum STATIC lib/src/fdsum.cpp)",
                "target_include_directories(fdsum PUBLIC  lib/include)",
                "target_include_directories(fdsum PRIVATE lib/src)",
                "target_compile_definitions(fdsum PRIVATE FDSUM_TRACE)"], 25, "demo/CMakeLists.txt (simplified)")
        k = row(chip("front door: PUBLIC", GREEN, 25), chip("kitchen: PRIVATE", PURPLE, 25), chip("switch: PRIVATE", RED, 25), buff=0.5)
        fit(stack(c, k, buff=0.9))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1], GREEN)), up(k[0]))
        self.L(3, Transform(h, hl(c.lines[2], PURPLE)), up(k[1]))
        self.L(4, Transform(h, hl(c.lines[3], RED)), up(k[2]))
        self.L(5, FadeOut(h))
        self.L(6, Create(h2 := hl(VGroup(*c.lines[1:4]))))
        self.L(7, FadeOut(h2))
        self.L(8)


class AppFile(Sec):
    SID = "app_file"

    def body(self):
        t = title("And the app?")
        c = cm(lines("CMakeLists.txt", "add_executable(app", "target_link_libraries(app"), 25)
        app = box("app", 3.0, 1.2, YELLOW, size=28)
        lib = box("library", 3.4, 1.2, BLUE, size=28)
        r = row(app, lib, buff=4.4)
        n = chip("give me everything I need to use you", GREEN, 25)
        fit(stack(c, r, n, buff=0.7))
        a = arrow(lib, app, GREEN, how="right")
        l = T("public things", 21, GREEN).next_to(a, UP, buff=0.1)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3, Transform(h, hl(c.lines[1])))
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(app), FadeIn(lib))
        self.L(6)
        self.L(7, up(n))
        self.L(8, [GrowArrow(a), FadeIn(l)])
        self.L(9)
        self.L(10)


class TargetRun(Sec):
    SID = "target_run"

    def body(self):
        t = title("Everybody gets their own")
        a = compiled("library", MODERN[0], "  (options of the real compile line)")
        b = compiled("app", MODERN[1], "")
        p = tm(["$ ./build/app"] + cmd("./build/app"), 23)
        fit(stack(a, b, p, buff=0.6, aligned_edge=LEFT))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(b[0]))
        self.L(5, up(b[1]))
        self.L(6, Create(h := hl(b[1], GREEN)))
        self.L(7, FadeOut(h), FadeIn(p), show(p, 1))
        self.L(8)
        self.L(9)
        self.L(10)


class Peek(Sec):
    SID = "peek"

    def body(self):
        t = title("Breaking into the kitchen")
        c = code(['#include "detail.h"      // the private header'], 24, head="demo/app/peek.cpp (excerpt)")
        e = cmd("cmake --build build --target peek")[0]
        p = tm(["$ cmake --build build --target peek", e], 21, SHORT)
        n = chip("the library may change its private things any time", GREEN, 24)
        fit(stack(c, p, n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, FadeIn(p))
        self.L(4, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8, up(n))
        self.L(9)
        self.L(10)
        self.L(11)


class OutOfSource(Sec):
    SID = "oos"

    def body(self):
        t = title("A folder of its own")
        c = tm(["$ cmake -S . -B build", "$ cmake --build build"], 24, "the two steps")
        s = box("your source", 3.8, 1.5, BLUE, size=26, sub="stays clean", subsize=19)
        d, r = box("build/debug", 3.8, 1.0, YELLOW, size=24), box("build/release", 3.8, 1.0, GREEN, size=24)
        g = row(s, stack(d, r, buff=0.4), buff=2.6)
        fit(stack(c, g, buff=0.6))
        a1, a2 = arrow(s, d, how="right"), arrow(s, r, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(3, FadeOut(h))
        self.L(4, FadeIn(s))
        self.L(5)
        self.L(6)
        self.L(7, [GrowArrow(a1), GrowArrow(a2)])
        self.L(8, FadeIn(d), FadeIn(r))
        self.L(9)


class BuildTypes(Sec):
    SID = "build_types"

    def body(self):
        t = title("The classic trap")

        def r_(name, fl, c, new):
            f = T(fl, 25, FG, mono=True)
            if new:
                f[:new].set_color(c)
            return VGroup(box(name, 3.8, 0.95, c, size=23), f).arrange(RIGHT, buff=0.6)
        first = next(l for l in OUT if "fdsum.dir/flags.make:CXX_FLAGS" in l).split(" = ")[1]
        rel = cmd("grep CXX_FLAGS build/release")[0].split(" = ")[1]
        deb = cmd("cmake --preset debug")[0].split(" = ")[1]
        a = r_("no build type", first, RED, 0)
        b = r_("Release", rel, GREEN, 3)
        c = r_("Debug", deb, YELLOW, 2)
        head = T("flags that CMake gave the library", 21, DIM)
        g = fit(stack(head, a, b, c, buff=0.45, aligned_edge=LEFT))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(head), FadeIn(a))
        self.L(3)
        self.L(4, Create(h := hl(a[1], RED)))
        self.L(5)
        self.L(6, FadeOut(h, run_time=0.7))
        self.L(7, up(b))
        self.L(8, up(c))
        self.L(9)
        self.L(10)


class Presets(Sec):
    SID = "presets"

    def body(self):
        t = title("Give the build a name")
        ls = Path("demo/CMakePresets.json").read_text(encoding="utf-8").splitlines()
        i = next(k for k, l in enumerate(ls) if '"name": "release"' in l)
        c = code([l[4:] for l in ls[i - 1:i + 4]], 23, head="demo/CMakePresets.json (excerpt)", language="json")
        p = tm(["$ cmake --preset release", "$ cmake --build --preset release"], 23, "configure, then build")
        fit(stack(c, p, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c))
        self.L(4, Create(h := hl(c.lines[1])))
        self.L(5, Transform(h, hl(VGroup(*c.lines[2:4]))))
        self.L(6, FadeOut(h), FadeIn(p))
        self.L(7)
        self.L(8)
        self.L(9)


class Consumer(Sec):
    SID = "consumer"

    def body(self):
        t = title("Somebody else uses it")
        c = cm(lines("consumer/CMakeLists.txt", "find_package", "target_link"), 24, "demo/consumer/CMakeLists.txt (excerpt)")
        note = box("the installed library", 6.4, 1.1, BLUE, size=24, sub="with a note: what my users need", subsize=19)
        p = tm(["$ ./build-consumer/consumer"] + cmd("cmake -S consumer"), 23, SHORT)
        fit(stack(note, c, p, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(note))
        self.L(2, Indicate(note[1][1], color=YELLOW))
        self.L(3, FadeIn(c))
        self.L(4, Create(h := hl(c.lines[0])), Transform(h, hl(c.lines[2])))
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7, FadeIn(p), show(p, 1))
        self.L(8)
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("CMake draws the plan, another tool builds it", BLUE),
            ("give every setting to a target", YELLOW),
            ("PRIVATE: for me.  PUBLIC: for my users too", PURPLE),
            ("a separate build folder, and always a build type", GREEN))], buff=0.25)
        n = T("Next: tools 08, warnings and static analysis", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
