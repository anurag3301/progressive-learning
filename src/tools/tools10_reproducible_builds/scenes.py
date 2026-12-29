"""tools10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, gcc 13.3, binutils 2.42); code panels are read from the demo files.
Shortened panels say so. The diagrams are drawn by hand to explain the idea."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def cmd(prefix, nth=0):
    """The nth command of demo/out.txt that starts with prefix, plus its output."""
    ks = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)]
    res = [OUT[ks[nth]]]
    for l in OUT[ks[nth] + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def src(name, first, last, size=22, language="bash"):
    """Lines of a demo file from the one containing first to the next containing last, dedented."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if first in l)
    j = next(k for k in range(i, len(ls)) if last in ls[k])
    ls = ls[i:j + 1]
    ind = min(len(l) - len(l.lstrip()) for l in ls if l.strip())
    return code([l[ind:] for l in ls], size, head=f"demo/{name} (excerpt)", language=language)


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def pair(hashes, names=("Alice", "Bob"), color=RED):
    """Two builds with the first digits of their real checksums."""
    return row(*[box(n, 5.2, 1.2, color, size=26, sub=h[:18] + " ...", subsize=21) for n, h in zip(names, hashes)], buff=0.6)


PROG = [l.split()[0] for l in cmd("sha256sum alice/shrink/shrink bob")[1:]]
GOOD = [l.split()[0] for l in cmd("sha256sum alice/shrink/shrink bob", 1)[1:]]
assert PROG[0] != PROG[1] and GOOD[0] == GOOD[1]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  10", 20, BLUE, weight="BOLD")
        big = T("Same source, same bytes", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        s = box("the same source code", 5.0, 0.9, BLUE, size=25)
        a, b = box("Alice's file", 3.8, 1.0, RED, size=25), box("Bob's file", 3.8, 1.0, RED, size=25)
        r = row(a, b, buff=2.0)
        fit(stack(kick, big, bar, s, r, buff=0.55), top=3.3)
        ne = T("not equal", 22, RED).move_to(r)
        l1, l2 = Line(s.get_bottom(), a.get_top(), color=DIM, stroke_width=4), Line(s.get_bottom(), b.get_top(), color=DIM, stroke_width=4)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(s))
        self.L(1)
        self.L(2, [Create(l1), FadeIn(a)], [Create(l2), FadeIn(b)])
        self.L(3, FadeIn(ne))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, GrowFromEdge(bar, LEFT))
        eq = T("equal", 22, GREEN).move_to(ne)
        self.L(8, [a[0].animate.set_stroke(GREEN), b[0].animate.set_stroke(GREEN), FadeOut(ne), FadeIn(eq)])


class Cake(Sec):
    SID = "cake"

    def body(self):
        t = title("Two kitchens, one recipe")
        a = box("one recipe", 3.4, 1.2, YELLOW, size=26)
        k = stack(box("kitchen 1", 3.0, 1.0, BLUE, size=24), box("kitchen 2", 3.0, 1.0, PURPLE, size=24), buff=0.6)
        c = stack(box("a cake", 3.0, 1.0, BLUE, size=24), box("another cake", 3.0, 1.0, PURPLE, size=24), buff=0.6)
        r = row(a, k, c, buff=1.4)
        n = chip("programs: same source + same tools = same bytes", GREEN, 25)
        fit(stack(r, n, buff=0.9))
        l = [Line(a.get_right(), x.get_left(), color=DIM, stroke_width=4) for x in k]
        m = [Line(x.get_right(), y.get_left(), color=DIM, stroke_width=4) for x, y in zip(k, c)]
        self.add(t)
        self.L(0, FadeIn(a), [FadeIn(k), Create(l[0]), Create(l[1])])
        self.L(1)
        self.L(2, Indicate(k, color=YELLOW))
        self.L(3, [FadeIn(c), Create(m[0]), Create(m[1])])
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8, Indicate(n, color=GREEN))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("It's about trust")
        a = box("the source", 3.0, 1.2, GREEN, size=25, sub="you can read it", subsize=18)
        b = box("some machine", 3.4, 1.2, RED, size=25, sub="you've never seen it", subsize=18)
        c = box("the program", 3.0, 1.2, BLUE, size=25, sub="you run it", subsize=18)
        r = row(a, b, c, buff=1.2)
        d = box("anybody can build it again, and compare", 9.0, 1.0, GREEN, size=25)
        fit(stack(r, d, buff=1.1))
        a1, a2 = arrow(a, b, how="right"), arrow(b, c, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, FadeIn(a))
        self.L(4, [FadeIn(b), GrowArrow(a1), GrowArrow(a2)])
        self.L(5, Indicate(b, color=RED))
        self.L(6)
        self.L(7, up(d))
        self.L(8)


class App(Sec):
    SID = "app"

    def body(self):
        t = title("A toy program: shrink")
        p = tm(cmd("alice/shrink/shrink"), 28)
        n = T("made for this video", 22, DIM)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1), Create(h := hl(p.lines[1])))
        self.L(3, show(p, 2), Transform(h, hl(p.lines[2])))
        self.L(4, show(p, 3), Transform(h, hl(p.lines[3])))
        self.L(5, FadeOut(h), FadeIn(n))
        self.L(6)
        self.L(7)


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("Build it twice")
        s = src("app/build_naive.sh", "for f in", "gcc -g -o", 23)
        h = pair(PROG)
        n = T("sha256 fingerprints, first digits", 19, DIM)
        fit(stack(s, h, n, buff=0.55))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, Create(b := hl(s.lines[0], BLUE)))
        for m in h:
            m[1][1].set_opacity(0)
        self.L(2, FadeOut(b), FadeIn(h[0]))
        self.L(3, FadeIn(h[1]))
        self.L(4, FadeIn(n), [h[0][1][1].animate.set_opacity(1), h[1][1][1].animate.set_opacity(1)])
        self.L(5)
        self.L(6)
        self.L(7, Indicate(VGroup(h[0][1][1], h[1][1][1]), color=RED))


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Now run them")
        a, b = tm(cmd("alice/shrink/shrink"), 24), tm(cmd("bob/work/shrink/shrink"), 24)
        fit(stack(a, b, buff=0.6, aligned_edge=LEFT))

        def both(i, c):
            return VGroup(hl(a.lines[i], c), hl(b.lines[i], c))
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, Create(h := both(1, YELLOW)))
        self.L(2, Transform(h, both(2, RED)))
        self.L(3, Transform(h, both(3, RED)))
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7, Indicate(VGroup(a.lines[3], b.lines[3]), color=RED))
        self.L(8)


class Hunt(Sec):
    SID = "hunt"

    def body(self):
        t = title("Looking for clues")
        a = tm([cmd("cmp -l alice")[0], cmd("cmp -l alice")[2]], 21, SHORT)
        l = cmd("strings alice")
        keep = [next(x for x in l[1:] if x.startswith(p) and q in x) for q in ("04:02", "registry.c") for p in "<>"]
        s = tm(["$ diff a.txt b.txt      # the readable text of both programs"] + keep, 22, SHORT)
        fit(stack(a, s, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), Create(h := hl(a.lines[1])))
        self.L(2, FadeOut(h))
        self.L(3)
        self.L(4, FadeIn(s))
        self.L(5)
        self.L(6, Create(h := hl(VGroup(*s.lines[1:3]))))
        self.L(7, Transform(h, hl(VGroup(*s.lines[3:5]), RED)))
        self.L(8, FadeOut(h))


class Time(Sec):
    SID = "time"

    def body(self):
        t = title("1. The clock")
        c = src("stamp.c", "int main", "}", 23, "c")
        a = tm(cmd("gcc stamp.c -o s1"), 21)
        n = chip("best fix: no date at all", GREEN, 26)
        fit(stack(c, a, n, buff=0.55))
        hide(a)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3)
        self.L(4, FadeIn(a), show(a, 1, 3))
        self.L(5, show(a, 3), Create(h := hl(a.lines[3], RED)))
        self.L(6)
        self.L(7, FadeOut(h), up(n))
        self.L(8)


class Epoch(Sec):
    SID = "epoch"

    def body(self):
        t = title("Stop the clock")
        l = cmd("export SOURCE_DATE_EPOCH")
        i = l[0].index("; ") + 1
        v = tm([l[0][:i - 1]], 27)
        a = tm(["$ " + l[0][i + 1:]] + l[1:], 21)
        n = chip("which time? the last change to the source", GREEN, 25)
        fit(stack(v, a, n, buff=0.55))
        hide(a)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(v))
        self.L(3)
        self.L(4, FadeIn(a), show(a, 1))
        self.L(5, show(a, 2), Create(h := hl(a.lines[2], GREEN)))
        self.L(6, FadeOut(h))
        self.L(7, up(n))
        self.L(8)


class Paths(Sec):
    SID = "paths"

    def body(self):
        t = title("2. The folder")
        l = cmd("gcc -g -c")
        a = tm(["$ gcc -g -c $PWD/registry.c -o r.o", "$ strings r.o | grep /dev/shm"] + l[1:3], 22, SHORT)
        m = cmd("gcc -g -ffile-prefix-map")
        b = tm(["$ gcc -g -ffile-prefix-map=$PWD=. -c $PWD/registry.c -o r.o", "$ strings r.o | grep -c /dev/shm", m[1]], 22, SHORT)
        fit(stack(a, b, buff=0.55, aligned_edge=LEFT))
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a), Create(h := hl(VGroup(*a.lines[2:4]), RED)))
        self.L(3)
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(b))
        self.L(6, show(b, 1))
        self.L(7, show(b, 2), Create(hl(b.lines[2], GREEN)))
        self.L(8)


class FileOrder(Sec):
    SID = "file_order"

    def body(self):
        t = title("3. The order of the files")
        a = tm(["$ find . -name 'codec_*.c'"] + cmd("cd alice/shrink; find")[1:], 23, "Alice")
        b = tm(["$ find . -name 'codec_*.c'"] + cmd("cd bob/work/shrink; find")[1:], 23, "Bob")
        fx = src("app/build_repro.sh", "for f in", "for f in", 21)
        s = T("sort", 44, GREEN, weight="BOLD")
        fit(stack(row(a, b, buff=0.6), s, fx, buff=0.55))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(b)])
        self.L(2, show(a, 1, 4))
        self.L(3, show(b, 1, 4))
        self.L(4)
        self.L(5)
        self.L(6, Create(h := VGroup(hl(VGroup(*a.lines[1:4])), hl(VGroup(*b.lines[1:4])))))
        self.L(7, FadeOut(h), FadeIn(s), FadeIn(fx))


class HashOrder(Sec):
    SID = "hash_order"

    def body(self):
        t = title("4. The order in a set")
        c = src("app/gen_features.py", "features = {", "order =", 21, "python")
        l = cmd("for i in 1 2 3")
        o = tm(["$ python3 gen_features.py      # three runs, only the names"] +
               [" ".join(re.findall(r'"(\w+)"', x)) for x in l[1:4]], 23, SHORT)
        fit(stack(c, o, buff=0.7))
        hide(o)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2)
        self.L(3, FadeOut(h), FadeIn(o))
        self.L(4, show(o, 1, 4))
        self.L(5)
        self.L(6)
        self.L(7, Create(hl(c.lines[1], GREEN)))


class Steps(Sec):
    SID = "steps"

    def body(self):
        t = title("One fix at a time", "bytes that differ between two builds")
        vals = [int(re.search(r"(\d+) bytes", l)[1]) for l in cmd("sh steps.sh")[1:]]
        assert vals == [6783, 6782, 4498, 48, 0]
        g = VGroup()
        for i, (n, v) in enumerate(zip(("nothing fixed", "+ the clock", "+ the folder", "+ sorted files", "+ sorted features"), vals)):
            col = GREEN if v == 0 else RED
            b = Rectangle(width=max(0.05, v / 6783 * 6), height=0.5, color=col, fill_color=col, fill_opacity=0.6, stroke_width=1)
            y = -0.85 * i
            a = T(n, 25, FG).move_to([0, y, 0]).align_to([-0.25, 0, 0], RIGHT)
            b.move_to([0, y, 0]).align_to([0, 0, 0], LEFT)
            g.add(VGroup(a, b, T(str(v), 25, col, weight="BOLD").next_to(b, RIGHT, buff=0.2)))
        fit(g, top=2.0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g[0]))
        self.L(3, FadeIn(g[1]))
        self.L(4)
        self.L(5, Indicate(g[1][0], color=YELLOW))
        self.L(6, FadeIn(g[2]))
        self.L(7, FadeIn(g[3]))
        self.L(8, FadeIn(g[4]))
        self.L(9, Create(hl(g[4], GREEN, buff=0.12)))
        self.L(10)


class Package(Sec):
    SID = "package"

    def body(self):
        t = title("The box has a label too")
        b = box("the program", 4.4, 1.2, GREEN, size=26)
        lab = row(chip("when", RED, 25), chip("who", RED, 25), buff=0.5)
        a = tm(["$ cmp 1.tar 2.tar", cmd("cp s2 prog")[1]], 22, SHORT)
        f = tm(["$ tar --mtime=@1798416000 --owner=0 --group=0 ...", "$ cmp 1.tar 2.tar && echo identical", cmd("tar $FLAGS")[1]], 22, SHORT)
        fit(stack(row(b, lab, buff=1.0), a, f, buff=0.5))
        hide(f)
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1)
        self.L(2, up(lab[0]), up(lab[1]))
        self.L(3, FadeIn(a), Create(h := hl(a.lines[1], RED)))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(f))
        self.L(6, [lab[0][0].animate.set_stroke(GREEN), lab[1][0].animate.set_stroke(GREEN)])
        self.L(7, show(f, 1, 3), Create(hl(f.lines[2], GREEN)))
        self.L(8)


class Hostile(Sec):
    SID = "hostile"

    def body(self):
        t = title("Make life difficult for Bob")
        ho = row(*[chip(q, YELLOW, 24) for q in ("another folder", "later", "another time zone", "another language")], buff=0.3)
        p = pair(GOOD, color=GREEN)
        b = tm(cmd("bob/work/shrink/shrink", 1), 22)
        fit(stack(ho, p, b, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, up(ho[0]), up(ho[1]))
        self.L(4, up(ho[2]), up(ho[3]))
        self.L(5)
        self.L(6, FadeIn(p))
        self.L(7, Indicate(VGroup(p[0][1][1], p[1][1][1]), color=GREEN))
        self.L(8)
        self.L(9, FadeIn(b), Create(hl(b.lines[3], GREEN)))


class Tools(Sec):
    SID = "tools"

    def body(self):
        t = title("Which oven did you use?")
        s = box("the same source", 4.0, 1.1, YELLOW, size=25)
        k = stack(box("gcc", 2.6, 1.0, BLUE, size=26), box("clang", 2.6, 1.0, PURPLE, size=26), buff=0.5)
        o = stack(box("one program", 3.4, 1.0, BLUE, size=24), box("another program", 3.4, 1.0, PURPLE, size=24), buff=0.5)
        r = row(s, k, o, buff=1.2)
        n = chip("write down: compiler, libraries, versions", GREEN, 26)
        fit(stack(r, n, buff=0.9))
        l = [Line(s.get_right(), x.get_left(), color=DIM, stroke_width=4) for x in k]
        m = [Line(x.get_right(), y.get_left(), color=DIM, stroke_width=4) for x, y in zip(k, o)]
        self.add(t)
        self.L(0, FadeIn(s), [FadeIn(k[0]), Create(l[0])], [FadeIn(o[0]), Create(m[0])])
        self.L(1, [FadeIn(k[1]), Create(l[1])], [FadeIn(o[1]), Create(m[1])])
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(n))
        self.L(6)


class Limits(Sec):
    SID = "limits"

    def body(self):
        t = title("What it checks, and what it doesn't")
        a = box("source", 3.2, 1.2, YELLOW, size=27)
        b = box("program", 3.2, 1.2, BLUE, size=27)
        r = row(a, b, buff=4.6)
        g = stack(chip("nasty source: everybody builds the same nasty program", RED, 24),
                  chip("somebody has to build it again, and compare", YELLOW, 24), buff=0.35)
        fit(stack(r, g, buff=1.0))
        ar = arrow(a, b, color=GREEN, how="right")
        lab = T("this step is checked", 23, GREEN).next_to(ar, UP, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, up(g[0]))
        self.L(3, FadeIn(b), GrowArrow(ar))
        self.L(4, FadeIn(lab))
        self.L(5)
        self.L(6, up(g[1]))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("same source, same bytes", GREEN),
            ("watch the clock, the folder, and the order", YELLOW),
            ("you are done at zero, not before", RED),
            ("test it: change everything that shouldn't matter", BLUE))], buff=0.25)
        n = T("both build scripts are in the slides", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, up(n))
        self.L(6)
