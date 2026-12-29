"""tools08 scenes. Source excerpts are read from demo/buggy.c (planted-bug comments removed);
terminal panels come from demo/out.txt (real run on a small VPS: Ubuntu 24.04, GCC 13.3, clang 18),
with long warning lines cut and marked "shortened"."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart,
    Line, Rectangle, Square, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, GCC 13.3, clang 18.1)"
TOP, BOT = 2.55, -2.5
BUGGY = Path("demo/buggy.c").read_text(encoding="utf-8").splitlines()
OUT = Path("demo/out.txt").read_text(encoding="utf-8").split("\n")


def fit(g, top=TOP, bottom=BOT, w=13.0):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.35, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def src(*spans, size=23):
    """Lines a..b (1-based) of buggy.c without the comments that give the bugs away."""
    ls = [re.sub(r"\s*/\*.*?\*/", "", l) for a, b in spans for l in BUGGY[a - 1:b]]
    ind = min(len(l) - len(l.lstrip()) for l in ls if l.strip())
    return code([l[ind:] for l in ls], size, head="demo/buggy.c (excerpt, comments removed)", language="c")


def block(cmd):
    i = OUT.index("$ " + cmd) + 1
    return OUT[i:OUT.index("", i)]


def cut(l, n):
    l = l.replace("/usr/include/x86_64-linux-gnu/bits/", "")
    l = re.sub(r" \[[^\]]*\]$", "", l)
    return l if len(l) <= n else l[:n - 4].rstrip() + " ..."


def warns(cmd, pick=None, size=20, n=74):
    """The command and its warnings, cut to n characters; pick = substrings of the lines to keep."""
    ls = [l for l in block(cmd + " 2>&1 | grep -E 'warning|error'") if " warning:" in l]
    if pick:
        ls = [next(l for l in ls if p in l) for p in pick]
    return term(["$ " + cmd.replace(" -o /dev/null", "")] + [cut(l, n) for l in ls], size, head=ENV + "  # shortened")


class Score(VGroup):
    """Thirteen numbered squares: green = found by some tool so far."""

    def __init__(self, done, y=-2.2):
        super().__init__()
        self.done = set(done)
        self.sq = VGroup()
        for i in range(1, 14):
            r = Square(0.42, color=DIM, stroke_width=2, fill_color=PANEL, fill_opacity=1)
            if i in self.done:
                r.set_fill(GREEN, 0.45).set_stroke(GREEN)
            self.sq.add(VGroup(r, T(str(i), 15).move_to(r)))
        self.sq.arrange(RIGHT, buff=0.1)
        self.lab = self._label().next_to(self.sq, RIGHT, buff=0.4)
        self.add(self.sq, self.lab)
        self.move_to([0, y, 0])

    def _label(self):
        return T(f"{len(self.done)} of 13", 24, GREEN if self.done else DIM, weight="BOLD")

    def hit(self, *new):
        """One parallel step: light up new squares and change the count."""
        self.done |= set(new)
        lab = self._label().move_to(self.lab, aligned_edge=LEFT)
        return [self.sq[i - 1][0].animate.set_fill(GREEN, 0.45).set_stroke(GREEN) for i in new] + [Transform(self.lab, lab)]


ABOVE = -1.8          # content bottom when the score strip is shown


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  08", 20, BLUE, weight="BOLD")
        big = T("Thirteen bugs, and who finds them", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        f = box("buggy.c", 3.4, 1.2, YELLOW, size=30)
        ok = chip("it compiles", GREEN, 24)
        fit(stack(kick, big, bar, f, ok, buff=0.45), top=3.3, bottom=-1.5)
        s = Score([])
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(f))
        self.L(1, GrowFromEdge(bar, LEFT), FadeIn(s.sq))
        self.L(2, up(ok))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(s.lab))
        self.L(6, Indicate(s.lab, color=YELLOW))
        self.L(7)


class Proofreader(Sec):
    SID = "proofreader"

    def body(self):
        t = title("A friend reads your letter")
        a = box("your letter", 3.4, 1.4, YELLOW, size=26)
        b = box("a friend", 3.4, 1.4, BLUE, size=26)
        c = box("send it", 3.4, 1.4, GREEN, size=26)
        r = row(a, b, c, buff=1.2)
        a2, b2, c2 = (T(s, 22, DIM) for s in ("your code", "the compiler", "your users"))
        n = row(chip("found now: seconds", GREEN, 24), chip("found by a customer: a week", RED, 24), buff=0.6)
        fit(stack(r, n, buff=1.5))
        for x, y in ((a, a2), (b, b2), (c, c2)):
            y.next_to(x, DOWN, buff=0.2)
        ar = [arrow(a, b, how="right"), arrow(b, c, how="right")]
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(b), GrowArrow(ar[0]))
        self.L(2, Indicate(b, color=BLUE))
        self.L(3)
        self.L(4, [FadeIn(a2), FadeIn(b2)])
        self.L(5, [FadeIn(c), FadeIn(c2), GrowArrow(ar[1])])
        self.L(6, up(n[0]))
        self.L(7, up(n[1]))


class TheFile(Sec):
    SID = "the_file"

    def body(self):
        t = title("The victim: buggy.c", "hand-written for this video")
        c = src((14, 17), size=25)
        d = src((69, 70), size=25)
        fit(stack(c, d, buff=0.6), top=2.2)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(VGroup(*c.lines[1:3]), BLUE)))
        self.L(4, Transform(h, hl(c.lines[3], RED)))
        self.L(5, FadeOut(h), FadeIn(d), Create(h2 := hl(d.lines[1], RED)))
        self.L(6, FadeOut(h2))
        self.L(7)


class NoFlags(Sec):
    SID = "no_flags"

    def body(self):
        t = title("Round one: just compile it")
        p = warns("gcc -c buggy.c -o /dev/null", size=22, n=66)
        c = src((64, 65), size=24)
        fit(stack(p, c, buff=0.6), bottom=ABOVE)
        s = Score([])
        hide(p)
        self.add(t, s)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, FadeIn(c), Create(h := hl(c.lines[1], RED)))
        self.L(3, s.hit(10))
        self.L(4, FadeOut(h), Indicate(s.lab, color=RED))
        self.L(5)
        self.L(6)
        self.L(7)


class Wall(Sec):
    SID = "wall"

    def body(self):
        t = title("Round two: -Wall")
        p = warns("gcc -Wall -c buggy.c -o /dev/null", size=22)
        c = src((67, 68), size=25)
        fit(stack(p, c, buff=0.5), bottom=ABOVE)
        s = Score([10])
        hide(p)
        self.add(t, s)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 5))
        self.L(2, Create(h := hl(p.lines[3])))
        self.L(3, Transform(h, hl(p.lines[4])))
        self.L(4, Transform(h, hl(p.lines[2])), FadeIn(c))
        self.L(5, Create(h2 := hl(c.lines[0], RED)))
        self.L(6, [FadeOut(h), FadeOut(h2)], s.hit(1, 11, 12))
        self.L(7)
        self.L(8)


class Wextra(Sec):
    SID = "wextra"

    def body(self):
        t = title("Round three: -Wall -Wextra")
        q = T("-1 < 4  ?", 54, weight="BOLD")
        no = T("no", 54, RED, weight="BOLD")
        c = src((35, 37), size=25)
        a = chip("i can be negative", BLUE, 23)
        b = chip("n can't", YELLOW, 23)
        big = chip("-1 becomes a huge positive number", RED, 24)
        r = row(q, no, buff=0.8)
        k = row(a, b, buff=0.5)
        fit(stack(r, c, k, big, buff=0.38), bottom=ABOVE)
        s = Score([1, 10, 11, 12])
        self.add(t, s)
        self.L(0)
        self.L(1, s.hit(2, 4))
        self.L(2, FadeIn(q))
        self.L(3, FadeIn(no))
        self.L(4, FadeIn(c))
        self.L(5, Create(h := hl(c.lines[0])))
        self.L(6, up(a), up(b))
        self.L(7, FadeOut(h), up(big))
        self.L(8, Create(h2 := hl(c.lines[1])))
        self.L(9, FadeOut(h2))


class Optimizer(Sec):
    SID = "optimizer"

    def body(self):
        t = title("The same flags, with -O2")
        p = warns("gcc -O2 -Wall -Wextra -c buggy.c -o /dev/null", ("subscript 4", "level"), 21)
        c = src((61, 63), size=24)
        sl = VGroup(*[VGroup(r := Square(0.75, color=BLUE, fill_color=PANEL, fill_opacity=1), T(str(i), 24).move_to(r)) for i in range(4)]).arrange(RIGHT, buff=0)
        fit(stack(p, c, sl, buff=0.4), bottom=ABOVE)
        r = Square(sl[0].width, color=RED, fill_color=RED, fill_opacity=0.25).next_to(sl, RIGHT, buff=0)
        bad = VGroup(r, T("4", 24).move_to(r))
        lab = T("not ours", 20, RED).next_to(bad, RIGHT, buff=0.2)
        s = Score([1, 2, 4, 10, 11, 12])
        hide(p)
        self.add(t, s)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3), s.hit(3, 9))
        self.L(2, FadeIn(c))
        self.L(3, FadeIn(sl))
        self.L(4, Create(h := hl(c.lines[1])))
        self.L(5, [FadeIn(bad), FadeIn(lab)])
        self.L(6, FadeOut(h))
        self.L(7)
        self.L(8)
        self.L(9)


class Shadow(Sec):
    SID = "shadow"

    def body(self):
        t = title("Two more: -Wshadow and -Wconversion")
        c = src((49, 55), size=25)
        fit(c, bottom=ABOVE)
        s = Score([1, 2, 3, 4, 9, 10, 11, 12])
        self.add(t, s)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[0], BLUE)), Create(h2 := hl(c.lines[2], YELLOW)))
        self.L(4)
        self.L(5, FadeOut(h2), s.hit(7))
        self.L(6, FadeOut(h))
        self.L(7, Create(h3 := hl(c.lines[5], RED)), s.hit(8))
        self.L(8, FadeOut(h3))
        self.L(9, Indicate(s.lab, color=GREEN))


class Clang(Sec):
    SID = "clang"

    def body(self):
        t = title("A second friend: clang")
        p = warns("clang -Wall -Wextra -c buggy.c -o /dev/null", size=21, n=72)
        g = box("GCC", 5.4, 1.2, BLUE, size=26, sub="saw the memory used after free", subsize=18)
        k = box("clang", 5.4, 1.2, PURPLE, size=26, sub="saw the unset variable without -O2", subsize=18)
        fit(stack(p, row(g, k, buff=0.6), buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1, 6))
        self.L(3, Create(h := hl(p.lines[2], GREEN)))
        self.L(4, up(k))
        self.L(5, FadeOut(h), up(g))
        self.L(6)
        self.L(7)
        self.L(8)


class Detective(Sec):
    SID = "detective"

    def body(self):
        t = title("A different kind of reader")
        a = box("a warning", 5.0, 1.1, YELLOW, size=25, sub="checks the spelling", subsize=18)
        b = box("a static analyzer", 5.0, 1.1, PURPLE, size=25, sub="a detective", subsize=18)
        a.move_to([-3.2, 1.8, 0])
        b.move_to([3.2, 1.8, 0])
        q = chip("condition?", BLUE, 22).move_to([0, 0.35, 0])
        y = chip("true", GREEN, 22).move_to([-3.0, -0.8, 0])
        n = chip("false", RED, 22).move_to([3.0, -0.8, 0])
        y2 = T("this memory was given back", 21, DIM).move_to([-3.0, -1.6, 0])
        n2 = T("this pointer could be empty", 21, DIM).move_to([3.0, -1.6, 0])
        l1 = Line(q.get_bottom(), y.get_top(), color=GREEN, stroke_width=4)
        l2 = Line(q.get_bottom(), n.get_top(), color=RED, stroke_width=4)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3, FadeIn(b))
        self.L(4, FadeIn(q))
        self.L(5, [Create(l1), FadeIn(y)], [Create(l2), FadeIn(n)])
        self.L(6)
        self.L(7, FadeIn(y2), FadeIn(n2))
        self.L(8)


class Fanalyzer(Sec):
    SID = "fanalyzer"

    def body(self):
        t = title("gcc -fanalyzer")
        p = warns("gcc -fanalyzer -c buggy.c -o /dev/null", ("possibly-NULL",), 22)
        c = src((39, 41), size=23)
        n = chip("GCC 13: only meant for C code", YELLOW, 23)
        fit(stack(p, c, n, buff=0.45), bottom=ABOVE)
        s = Score([1, 2, 3, 4, 7, 8, 9, 10, 11, 12])
        hide(p)
        self.add(t, s)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, FadeIn(c), Create(h := hl(c.lines[1], BLUE)))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[2], RED)))
        self.L(5, s.hit(5))
        self.L(6, FadeOut(h))
        self.L(7, up(n))


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("clang --analyze")
        p = term(["$ clang --analyze buggy.c",
                  next(cut(l, 80) for l in block("clang --analyze -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'") if "leak" in l)],
                 22, head=ENV + "  # shortened")
        c = src((39, 46), size=22)
        fit(stack(p, c, buff=0.4), bottom=ABOVE)
        s = Score([1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12])
        hide(p)
        self.add(t, s)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, FadeIn(c), Create(h := hl(VGroup(*c.lines[1:4]), BLUE)))
        self.L(3, Transform(h, hl(c.lines[4], RED)))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8, [Create(h1 := hl(c.lines[2], BLUE)), Create(h2 := hl(c.lines[4], PURPLE))])
        self.L(9, [FadeOut(h1), FadeOut(h2), *s.hit(6)])
        self.L(10, Indicate(s.sq[12], color=YELLOW))


class Silence(Sec):
    SID = "silence"

    def body(self):
        t = title("Why was the detective quiet?")
        c = src((62, 63), size=24)
        p = term(["$ clang --analyze -Xanalyzer -analyzer-max-loop -Xanalyzer 6 buggy.c"] +
                 [cut(l, 80) for l in block("clang --analyze -Xanalyzer -analyzer-max-loop -Xanalyzer 6 -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'") if " warning:" in l],
                 20, head=ENV + "  # shortened")
        lap = VGroup(*[Rectangle(width=1.1, height=0.5, color=BLUE, fill_color=BLUE, fill_opacity=0.3) for _ in range(5)]).arrange(RIGHT, buff=0.12)
        end = chip("the code behind it", DIM, 21)
        line = row(lap, end, buff=0.9)
        n = chip("quiet does not mean fine", GREEN, 26)
        fit(stack(c, line, p, n, buff=0.38))
        x = T("X", 34, RED, weight="BOLD").move_to([(lap.get_right()[0] + end.get_left()[0]) / 2, line.get_y(), 0])
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c), LaggedStart(*[FadeIn(q) for q in lap], lag_ratio=0.4, run_time=1.6))
        self.L(4)
        self.L(5, [FadeIn(end), FadeIn(x)])
        self.L(6, FadeIn(p), FadeOut(x))
        self.L(7, show(p, 1, 4), Create(h := hl(p.lines[3], GREEN)))
        self.L(8, FadeOut(h))
        self.L(9, up(n))
        self.L(10)


class Runtime(Sec):
    SID = "runtime"

    def body(self):
        t = title("The last bug")
        c = code([BUGGY[11], BUGGY[59].strip(), "bonus[idx]"], 24, head="demo/buggy.c (shortened)", language="c")
        sl = VGroup(*[VGroup(r := Rectangle(width=1.0, height=0.8, color=BLUE, fill_color=PANEL, fill_opacity=1), T(v, 24).move_to(r)) for v in ("0", "5", "10", "20")])
        gh = VGroup(*[Rectangle(width=1.0, height=0.8, color=DIM, stroke_width=1.5) for _ in range(4)])
        r_ = VGroup(*sl, *gh).arrange(RIGHT, buff=0)
        fit(stack(c, r_, buff=0.8), bottom=-1.3)
        ix = VGroup(*[T(str(i), 18, DIM).next_to(m, DOWN, buff=0.1) for i, m in enumerate(r_)])
        s = Score(range(1, 13))
        self.add(t, s)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, [FadeIn(sl), FadeIn(ix[:4])])
        self.L(3, Create(h := hl(sl[1], GREEN)))
        self.L(4, [FadeIn(gh), FadeIn(ix[4:])], Transform(h, hl(gh[3], RED)))
        self.L(5)
        self.L(6)
        self.L(7, Create(h2 := hl(s.sq[12], RED)))
        self.L(8)
        self.L(9, FadeOut(h2))


COLS = ["gcc\nwarnings", "gcc -O2, all\nfour flags", "clang\nwarnings", "gcc\nanalyzer", "clang\nanalyzer"]
NAMES = {1: "missing return", 2: "switch falls through", 3: "variable never set", 4: "-1 < 4", 5: "empty pointer",
         6: "leak", 7: "two sums", 8: "lost fraction", 9: "past the end", 10: "wrong format", 11: "= instead of ==",
         12: "used after free", 13: "number from the user"}
# 1 = found, 2 = found indirectly or only with a changed loop limit
HIT = {1: {0: 1, 1: 1, 2: 1}, 2: {0: 1, 1: 1, 4: 2}, 3: {1: 1, 2: 1, 3: 1, 4: 1}, 4: {0: 1, 1: 1, 2: 1},
       5: {3: 1}, 6: {4: 1}, 7: {1: 1}, 8: {1: 1}, 9: {1: 1}, 10: {0: 1, 1: 1, 2: 1, 3: 1},
       11: {0: 1, 1: 1, 2: 1}, 12: {0: 1, 1: 1, 3: 1, 4: 2}, 13: {}}


class ScoreScene(Sec):
    SID = "score"

    def body(self):
        t = title("Who found what")
        cw, rh, x0, y0 = 1.75, 0.325, -1.9, 1.55
        hdr = VGroup(*[T(c, 15, DIM).move_to([x0 + k * cw, y0 + 0.6, 0]) for k, c in enumerate(COLS)])
        rows = VGroup()
        for i in range(1, 14):
            y = y0 - (i - 1) * rh
            lab = T(NAMES[i], 17, RED if i == 13 else FG).move_to([x0 - 4.0, y, 0], aligned_edge=LEFT)
            sq = VGroup()
            for k in range(5):
                c = {0: None, 1: GREEN, 2: YELLOW}[HIT[i].get(k, 0)]
                q = Square(0.22, stroke_width=1.3).move_to([x0 + k * cw, y, 0])
                sq.add(q.set_fill(c, 1).set_stroke(c) if c else q.set_fill(opacity=0).set_stroke(DIM))
            rows.add(VGroup(lab, sq))
        key = T("yellow: only indirectly,\nor with a changed setting", 14, DIM).move_to([x0 + 4 * cw + 1.0, -1.3, 0], aligned_edge=LEFT)
        key.set_x(5.75)
        w = VGroup(*[r[1][0:3] for r in rows])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(hdr), LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.08, run_time=1.8), FadeIn(key))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, Create(h := hl(w, BLUE, buff=0.05)))
        self.L(6, Transform(h, hl(VGroup(rows[4], rows[5]), PURPLE, buff=0.04)))
        self.L(7, Transform(h, hl(rows[12], RED, buff=0.04)))
        self.L(8, FadeOut(h))


class Habits(Sec):
    SID = "habits"

    def body(self):
        t = title("Make it a habit")
        cl = "gcc -O2 -Wall -Wextra -Wshadow -Wconversion -Werror -fanalyzer -c fixed.c -o /dev/null && echo gcc: clean"
        p = term(["$ gcc -O2 -Wall -Wextra ... -fanalyzer -c fixed.c && echo gcc: clean"] + block(cl) +
                 ["$ clang --analyze fixed.c && echo clang --analyze: clean"] +
                 block("clang --analyze -o /dev/null fixed.c && echo clang --analyze: clean"), 21, head=ENV + "  # shortened")
        w = T("-Werror", 36, YELLOW, weight="BOLD")
        a = box("your build server", 5.2, 1.2, GREEN, size=25, sub="yes: nobody can ignore a warning", subsize=18)
        b = box("your users' build", 5.2, 1.2, RED, size=25, sub="no: a new compiler would break it", subsize=18)
        fit(stack(p, w, row(a, b, buff=0.6), buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, up(w))
        self.L(4, up(a))
        self.L(5, up(b))
        self.L(6)
        self.L(7, Indicate(b, color=RED))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("ask the compiler: -Wall -Wextra", BLUE),
            ("every tool sees different bugs: use more than one", YELLOW),
            ("silence is not a proof", RED),
            ("run the code with bad input too", GREEN))], buff=0.25)
        n = T("Next: tools 09, reading compiler output", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
