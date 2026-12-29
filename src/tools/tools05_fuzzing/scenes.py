"""tools05 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, clang 18.1.3); code panels are excerpts read from the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, clang 18.1.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
PARSE = Path("demo/tlv.c").read_text(encoding="utf-8").splitlines()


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
        res.append(l)
    while res and res[-1].strip() == "":
        res.pop()
    return res


def src(s, dedent=8):
    """The line of tlv.c that contains s, without its BUG comment."""
    return next(l for l in PARSE if s in l).split(" // BUG")[0][dedent:]


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def c_(lines, size=22, head="demo/tlv.c (excerpt)"):
    return code(lines, size, head=head, language="c")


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
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  05", 20, BLUE, weight="BOLD")
        big = T("Fuzzing", 64, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        n = box("nonsense", 3.0, 1.1, YELLOW)
        p = box("a small program", 3.6, 1.1, BLUE)
        r = row(n, p, buff=1.8)
        ok = chip("all tests pass", GREEN, 24)
        bug = chip("two real bugs", RED, 24)
        fit(stack(kick, big, bar, r, row(ok, bug, buff=0.8), buff=0.5), top=3.3)
        a = arrow(n, p, YELLOW, how="right")
        self.L(0, FadeIn(p), up(ok))
        self.L(1)
        self.L(2, up(bug))
        self.L(3)
        self.L(4, FadeIn(n), GrowArrow(a))
        self.L(5, [FadeIn(kick), Write(big, run_time=1.0), GrowFromEdge(bar, LEFT)])
        self.L(6)
        self.L(7)


class Format(Sec):
    SID = "format"

    def body(self):
        t = title("Our victim: a small message parser")
        m = cells("TLV1", 0.8, 0.8, PURPLE, 26)
        r = VGroup(box("kind", 1.6, 0.8, YELLOW), box("length", 1.8, 0.8, YELLOW), box("content", 3.2, 0.8, BLUE)).arrange(RIGHT, buff=0.05)
        msg = row(m, r, buff=0.35)
        k = row(chip("name", BLUE, 25), chip("numbers", BLUE, 25), chip("checksum", BLUE, 25), buff=0.7)
        fit(stack(msg, k, buff=1.4))
        ml = T("password", 22, PURPLE).next_to(m, DOWN, buff=0.2)
        rl = T("a record", 22, YELLOW).next_to(r, DOWN, buff=0.2)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(m))
        self.L(3, FadeIn(ml))
        self.L(4, FadeIn(rl))
        self.L(5, FadeIn(r[0]), FadeIn(r[1]), FadeIn(r[2]))
        self.L(6, up(k[0]), up(k[1]))
        self.L(7, up(k[2]))
        self.L(8, Indicate(r[1], color=YELLOW))
        self.L(9)


class Tests(Sec):
    SID = "tests"

    def body(self):
        t = title("Six tests, all green")
        l = cmd("./test_tlv")
        p = tm(["$ ./test_tlv"] + l, 23)
        n = chip("a test checks a case that somebody thought of", YELLOW, 24)
        fit(stack(p, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(h := hl(VGroup(*p.lines[1:3]))))
        self.L(2, Transform(h, hl(VGroup(*p.lines[4:7]))))
        self.L(3, Transform(h, hl(p.lines[7], GREEN)))
        self.L(4)
        self.L(5, FadeOut(h), up(n))
        self.L(6)
        self.L(7)
        self.L(8)


class Monkey(Sec):
    SID = "monkey"

    def body(self):
        t = title("A monkey at the typewriter")
        mk = box("monkey", 2.8, 1.3, YELLOW, size=28)
        door = box("TLV1 ?", 1.9, 2.4, PURPLE, size=26)
        ins = box("the parser", 4.0, 2.4, BLUE, size=26)
        r = row(mk, VGroup(door, ins).arrange(RIGHT, buff=0.05), buff=2.4)
        n = chip("by pure luck: 1 in 4 billion", RED, 26)
        fit(stack(r, n, buff=0.9))
        ins[1].shift(UP * 0.5)
        bugs = T("bugs", 26, RED, weight="BOLD").move_to(ins).shift(DOWN * 0.5)
        x = (mk.get_right()[0] + door.get_left()[0]) / 2
        w = [T(s, 30, YELLOW, mono=True).move_to([x, r.get_y(), 0]) for s in ("qx7#", "a9Zk")]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(mk))
        self.L(2, [FadeIn(door), FadeIn(ins)])
        self.L(3, FadeIn(w[0], shift=RIGHT * 0.5))
        self.L(4, [FadeOut(w[0]), door[0].animate.set_stroke(RED)])
        self.L(5, FadeIn(w[1], shift=RIGHT * 0.5, run_time=0.6), FadeOut(w[1], run_time=0.6))
        self.L(6, up(n))
        self.L(7)
        self.L(8, FadeIn(bugs))
        self.L(9)


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("Remember the way in")
        rooms = VGroup(*[box(s, 2.3, 1.2, DIM, size=22) for s in ("door", "room", "room", "room", "room")]).arrange(RIGHT, buff=0.25)
        cap = T("which parts of the program did we reach?", 24, DIM)
        a = chip("somewhere new: keep it, change it, try again", GREEN, 24)
        b = chip("nothing new: throw it away", RED, 24)
        c = T("the pile we keep = the corpus", 28, YELLOW)
        fit(stack(cap, rooms, a, b, c, buff=0.42))

        def lit(i):
            return rooms[i][0].animate.set_stroke(GREEN).set_fill("#23402e")
        self.add(t)
        self.L(0, FadeIn(rooms))
        self.L(1, FadeIn(cap))
        self.L(2, lit(0), up(a))
        self.L(3)
        self.L(4, up(b))
        self.L(5, lit(1))
        self.L(6, lit(2))
        self.L(7, lit(3))
        self.L(8)
        self.L(9)
        self.L(10, up(c))


class Harness(Sec):
    SID = "harness"

    def body(self):
        t = title("All we have to write")
        l = Path("demo/fuzz_tlv.c").read_text(encoding="utf-8").splitlines()
        k = next(i for i, x in enumerate(l) if x.startswith("int LLVM"))
        c = c_([x.split(" // ")[0].rstrip() for x in l[k:k + 5]], 23, "demo/fuzz_tlv.c (excerpt)")
        n = chip("does it survive?", YELLOW, 28)
        fit(stack(c, n, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3, Transform(h, hl(c.lines[2], GREEN)))
        self.L(4, FadeOut(h))
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class Build(Sec):
    SID = "build"

    def body(self):
        t = title("One special option")
        o = row(T("-fsanitize=", 40, FG, mono=True), T("fuzzer", 40, YELLOW, mono=True), T(",", 40, FG, mono=True),
                T("address", 40, GREEN, mono=True), buff=0.08)
        a = box("the monkey", 4.6, 1.5, YELLOW, size=28, sub="tries inputs, counts rooms", subsize=20)
        b = box("the watchman", 4.6, 1.5, GREEN, size=28, sub="spots memory mistakes", subsize=20)
        fit(stack(o, row(a, b, buff=1.0), buff=1.2))
        o[2].align_to(o[0], DOWN).shift(DOWN * 0.05)
        aa, ab = arrow(o[1], a, YELLOW, how="down"), arrow(o[3], b, GREEN, how="down")
        self.add(t)
        self.L(0, FadeIn(o))
        self.L(1, GrowArrow(aa), FadeIn(a))
        self.L(2)
        self.L(3, Indicate(a, color=YELLOW))
        self.L(4)
        self.L(5, GrowArrow(ab), FadeIn(b))
        self.L(6)
        self.L(7)


R1 = cmd("./fuzz_tlv -seed=1 -exact")


def prog(n):
    """The start (counter, event, coverage) of a real progress line."""
    l = next(x for x in R1 if x.startswith(f"#{n}\t"))
    return l.replace("\t", "  ").split(" ft:")[0] + " ..."


class Run1(Sec):
    SID = "run1"

    def body(self):
        t = title("The first run")
        p = tm(["$ ./fuzz_tlv -seed=1 corpus"] + [prog(n) for n in (2, 12, 2696, 2699, 3432, 3888)], 25, SHORT)
        end = chip("crash!", RED, 28)
        fit(stack(p, end, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3))
        self.L(2, Create(h := hl(p.lines[2])))
        self.L(3, FadeOut(h))
        self.L(4, Create(h2 := hl(p.lines[1], GREEN)))
        self.L(5, show(p, 3, 5), Transform(h2, hl(p.lines[4], GREEN)))
        self.L(6)
        self.L(7, show(p, 5, 7), Transform(h2, hl(p.lines[6], GREEN)))
        self.L(8, FadeOut(h2))
        self.L(9, up(end))
        self.L(10)


class Crash1(Sec):
    SID = "crash1"

    def body(self):
        t = title("Bug one: an empty list")
        p = tm([l for l in R1 if l.startswith("SUMMARY")], 23, SHORT)
        c = c_([src("unsigned n = len / 2", 12), "...", src("out->avg = total / n;", 12)], 25)
        m = row(chip("a list of numbers", BLUE, 26), chip("length 0", YELLOW, 26), chip("total / 0", RED, 26), buff=0.8)
        fit(stack(p, c, m, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(2)
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[2], RED)))
        self.L(5, up(m[0]), up(m[1]))
        self.L(6, up(m[2]))
        self.L(7)
        self.L(8)


class Minimize(Sec):
    SID = "minimize"

    def body(self):
        t = title("Make it smaller")
        w = 9.6 / 24
        bars = VGroup()
        for n in (24, 22, 12, 9, 6):
            c = cells([""] * n, w, 0.42, RED if n == 6 else BLUE)
            bars.add(c)
        bars.arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        lab = VGroup(*[T(f"{n} bytes", 21, FG) for n in (24, 22, 12, 9, 6)])
        fin = VGroup(cells("TLV1", 0.9, 0.8, PURPLE, 26), cells(["02", "00"], 0.9, 0.8, YELLOW, 26)).arrange(RIGHT, buff=0.15)
        g = stack(bars, fin, buff=0.55)
        fit(g, w=11, bottom=-1.95)
        g.shift(RIGHT * 0.8)
        for l, b in zip(lab, bars):
            l.next_to(b, LEFT, buff=0.25)
        cap = VGroup(T("password", 19, PURPLE).next_to(fin[0], DOWN, buff=0.12), T("numbers, none", 19, YELLOW).next_to(fin[1], DOWN, buff=0.12))

        def b(i):
            return [FadeIn(bars[i], run_time=0.6), FadeIn(lab[i], run_time=0.6)]
        self.add(t)
        self.L(0)
        self.L(1, b(0))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, b(1), b(2), b(3))
        self.L(6, b(4))
        self.L(7, FadeIn(fin), FadeIn(cap[0]))
        self.L(8, FadeIn(cap[1]))
        self.L(9)
        self.L(10, Indicate(fin, color=GREEN))


class NoCmp(Sec):
    SID = "nocmp"

    def body(self):
        t = title("How did it know the password?")
        c = c_([src("memcmp(data", 4)], 25)
        i, m = box("input", 2.4, 0.9, YELLOW), box("compare with TLV1", 4.2, 0.9, PURPLE)
        e = box("the fuzzer listens", 4.0, 0.9, GREEN)
        r = row(i, m, e, buff=0.7)
        done = cmd("./fuzz_tlv -seed=1 -use_cmp=0")[0].replace("\t", "  ").split(" ft:")[0] + " ..."
        p = tm(["$ ./fuzz_tlv -seed=1 -use_cmp=0 -runs=2000000 nocmp", done], 23, SHORT)
        fit(stack(c, r, p, buff=0.6))
        a1, a2 = arrow(i, m, how="right"), arrow(m, e, GREEN, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(c), [FadeIn(i), FadeIn(m), GrowArrow(a1)])
        self.L(5, [FadeIn(e), GrowArrow(a2)])
        self.L(6, Indicate(e, color=GREEN))
        self.L(7, FadeIn(p))
        self.L(8, show(p, 1))
        self.L(9, Create(hl(p.lines[1], RED)))
        self.L(10)
        self.L(11)


def boxes():
    b = cells([str(i) for i in range(1, 9)], 1.05, 0.95, BLUE, 28)
    n = cells(["9"], 1.05, 0.95, RED, 28).next_to(b, RIGHT, buff=0.12)
    return VGroup(b, n)


class Crash2(Sec):
    SID = "crash2"

    def body(self):
        t = title("Bug two: one mailbox too far")
        p = tm([l for l in cmd("./fuzz_tlv2 -seed=1") if l.startswith("SUMMARY")], 22, SHORT)
        b = boxes()
        c = c_([src("if (end - p < 2) // BUG 1"), src("return -3;", 8), "...", src("uint32_t crc =", 12)], 21)
        fit(stack(p, b, c, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, Create(h := hl(p.lines[0], RED)))
        self.L(3)
        self.L(4, FadeOut(h), FadeIn(b[0]))
        self.L(5, FadeIn(b[1]))
        self.L(6, FadeIn(c))
        self.L(7, Create(h2 := hl(c.lines[0])))
        self.L(8, Transform(h2, hl(c.lines[3], RED)))
        self.L(9)
        self.L(10)


class Sanitizers(Sec):
    SID = "sanitizers"

    def body(self):
        t = title("Why we need the watchman")
        b = boxes()
        s = chip("alone: reads garbage, and carries on", DIM, 25)
        w = chip("with AddressSanitizer: stop, right here", GREEN, 25)
        e = row(chip("fuzzer: finds the way", YELLOW, 24), chip("sanitizer: raises the alarm", GREEN, 24), buff=0.6)
        fit(stack(b, s, w, e, buff=0.6))
        g = hl(b[1], GREEN, 0.1)
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1)
        self.L(2, up(s))
        self.L(3)
        self.L(4)
        self.L(5, up(w))
        self.L(6, Create(g))
        self.L(7, Indicate(b[1], color=RED))
        self.L(8, up(e[0]), up(e[1]))
        self.L(9)
        self.L(10)


class Clean(Sec):
    SID = "clean"

    def body(self):
        t = title("Both bugs repaired")
        d = cmd("./fuzz_tlv3 -seed=1")
        p = tm(["$ ./fuzz_tlv3 -seed=1 -max_total_time=10 corpus3", d[0].replace("\t", "  ").split(" ft:")[0] + " ...", d[1]], 23, SHORT)
        r = row(box("tests", 4.2, 1.3, BLUE, size=26, sub="6 messages", subsize=22), box("fuzzer", 4.2, 1.3, GREEN, size=26, sub="2 million messages", subsize=22), buff=0.9)
        n = chip("nothing found is not the same as perfect", YELLOW, 24)
        fit(stack(p, n, r, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 1, 3))
        self.L(3, Create(h := hl(p.lines[1], GREEN)))
        self.L(4, FadeOut(h))
        self.L(5)
        self.L(6, up(n))
        self.L(7, FadeIn(r))
        self.L(8)


class Habits(Sec):
    SID = "habits"

    def body(self):
        t = title("Two good habits")
        a = box("keep the corpus", 5.4, 1.4, BLUE, size=28, sub="so it doesn't start from the street", subsize=19)
        b = box("keep every crash", 5.4, 1.4, RED, size=28, sub="as a test", subsize=19)
        w = row(*[chip(s, YELLOW, 25) for s in ("files", "pictures", "network messages")], buff=0.6)
        q = T("What to fuzz: anything that reads a stranger's bytes", 26, FG)
        fit(stack(row(a, b, buff=0.8), q, w, buff=0.65))
        self.add(t)
        self.L(0)
        self.L(1, up(a))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(b))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(q))
        self.L(9, FadeIn(w))
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("tests check what you thought of; a fuzzer tries the rest", BLUE),
            ("keep what reaches new code, and build on it", YELLOW),
            ("a sanitizer makes silent mistakes loud", GREEN),
            ("a small crash file is a very good test", RED))], buff=0.25)
        n = T("Next: tools 06, a git commit built by hand", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
