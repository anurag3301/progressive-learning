"""tools02 scenes. Terminal text is copied from real runs of demo/run.sh on a small VPS (Ubuntu
24.04, kernel 6.8, GCC 13.3, valgrind 3.22). The flame graphs are drawn from demo/out/slow.folded and
demo/out/fast.folded (our sampler's real samples). perf commands were not run on the VPS."""
import zlib
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, GCC 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=0):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def lines(panel, a, b, color=YELLOW):
    """Outline lines a..b-1 of a panel."""
    return hl(VGroup(*panel.lines[a:b]), color)


def recap(self, items, nxt):
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.22)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.35))
    self.add(title("What to remember"))
    return g, n


def intro(self, num, name, *body, size=56):
    kick = T(f"SYSTEMS PROGRAMMING  ·  TOOLS  ·  {num}", 20, BLUE, weight="BOLD")
    big = T(name, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, *body, buff=0.5), top=3.3)
    return [FadeIn(kick), Write(big, run_time=1.2), FadeIn(bar)]


WARM = ["#e8743b", "#f2a541", "#e85d4a", "#f0c05a", "#d9534f", "#f39c4a", "#e07b39"]


def load_folded(path):
    tree = {"n": 0, "kids": {}}
    for line in Path(path).read_text().splitlines():
        stack, n = line.rsplit(" ", 1)
        node = tree
        node["n"] += int(n)
        for f in stack.split(";"):
            node = node["kids"].setdefault(f, {"n": 0, "kids": {}})
            node["n"] += int(n)
    return tree


def flame(path, width=12.6, row_h=0.42, max_depth=6, min_w=0.04, size=15):
    """Flame graph like flamegraph.pl: root at the bottom, children sorted by name,
    width = share of samples. Returns (group, rows) where rows[d] is depth d."""
    tree = load_folded(path)
    total = tree["n"]
    rows = [VGroup() for _ in range(max_depth)]
    named = {}

    def draw(node, x, d):
        for name in sorted(node["kids"]):
            k = node["kids"][name]
            w = width * k["n"] / total
            if w >= min_w and d < max_depth:
                col = WARM[zlib.crc32(name.encode()) % len(WARM)]
                r = Rectangle(width=max(w - 0.02, 0.01), height=row_h - 0.04)
                r.set_stroke(PANEL, 1).set_fill(col, 0.92)
                r.move_to([x + w / 2, d * row_h, 0])
                cell = VGroup(r)
                chars = int((w - 0.1) / (size * 0.0105))
                if chars >= 4:
                    s = name if len(name) <= chars else name[:chars - 2] + ".."
                    cell.add(T(s, size, "#1a1a1a").move_to(r))
                rows[d].add(cell)
                named.setdefault(name, cell)
                draw(k, x, d + 1)
            x += w
    draw(tree, 0.0, 0)
    g = VGroup(*rows)
    g.total = total
    g.named = named
    return g, rows


class Intro(Sec):
    SID = "intro"

    def body(self):
        q = T("where does the time go?", 32, YELLOW)
        g = row(chip("don't guess", RED, 24), chip("measure", GREEN, 24), chip("flame graph", PURPLE, 24), buff=0.6)
        first = intro(self, "02", "Why is my program slow?", q, g)
        self.L(0, first)
        self.L(1, FadeIn(q))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(g[0]), up(g[1]))
        self.L(6)
        self.L(7, up(g[2]))
        self.L(8)


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("A small log reader")
        ln = T("10.1.12.33 GET /item/417 200", 28, FG, mono=True)
        cap = T("one line of the log  (example)", 18, DIM)
        p = term(["$ ./logstats 100000 slow", "100000 lines, 6000 unique IPs, 2015 errors (slow)",
                  "make 44 ms, parse 61 ms, unique 1986 ms, errors 1.3 ms"], 24, head=ENV)
        q = T("how many different visitors?", 28, YELLOW)
        fit(stack(stack(cap, ln, buff=0.15), q, p, buff=0.65))
        hide(p, 1)
        b = hl(ln[:10], BLUE)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(cap), FadeIn(ln)])
        self.L(2, Create(b))
        self.L(3, FadeOut(b), FadeIn(p))
        self.L(4, FadeIn(q))
        self.L(5, show(p, 1))
        self.L(6, show(p, 2))
        self.L(7)
        self.L(8)


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Which part is worth my time?")
        w = 11.0
        big = Rectangle(width=w * 0.95, height=1.0, color=BLUE, fill_color=BLUE, fill_opacity=0.5, stroke_width=2)
        thin = Rectangle(width=w * 0.05, height=1.0, color=YELLOW, fill_color=YELLOW, fill_opacity=0.9, stroke_width=2)
        r = row(big, thin, buff=0).move_to([0, 1.1, 0])
        a = T("the whole running time", 24, FG).move_to(big)
        b = T("5%", 26, YELLOW, weight="BOLD").next_to(thin, DOWN, buff=0.2)
        n1 = T("how do I make this faster?", 28, DIM).move_to([0, -0.7, 0])
        n2 = chip("which part is worth my time?", GREEN, 28).move_to([0, -1.7, 0])
        self.add(t)
        self.L(0)
        self.L(1, [GrowFromEdge(big, LEFT), FadeIn(a)])
        self.L(2, FadeIn(thin), FadeIn(b))
        self.L(3)
        self.L(4, thin.animate.set_opacity(0.1))
        self.L(5)
        self.L(6, FadeIn(n1))
        self.L(7, up(n2))
        self.L(8)


class Sampling(Sec):
    SID = "sampling"

    def body(self):
        t = title("Just look up now and then")
        cols = [GREEN, BLUE, BLUE, GREEN, BLUE, BLUE, GREEN, BLUE, GREEN, BLUE]
        day = row(*[Rectangle(width=1.1, height=0.8, color=c, fill_color=c, fill_opacity=0.45, stroke_width=1) for c in cols], buff=0)
        cap = T("your friend's day", 22, DIM)
        ey = VGroup(*[T("look", 18, YELLOW) for _ in cols])
        n = T("meeting: 4 of 10 looks", 28, GREEN)
        m = chip("sampling", YELLOW, 30)
        fit(stack(cap, day, n, m, buff=0.75))
        for e, d in zip(ey, day):
            e.next_to(d, DOWN, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(cap), FadeIn(day)])
        self.L(2)
        self.L(3)
        self.L(4, LaggedStart(*[FadeIn(e) for e in ey], lag_ratio=0.3, run_time=2.5))
        self.L(5, FadeIn(n))
        self.L(6)
        self.L(7)
        self.L(8, up(m))
        self.L(9)


class StackScene(Sec):
    SID = "stack"

    def body(self):
        t = title("Where are you right now?")
        b = [box("compare", 4.6, 0.75, RED, size=22), box("count_unique_slow", 4.6, 0.75, YELLOW, size=22),
             box("main", 4.6, 0.75, BLUE, size=22)]
        s = stack(*b, buff=0.5)
        cap = T("the call stack", 24, DIM)
        left = stack(cap, s, buff=0.3)
        notes = stack(*[T("main ; count_unique_slow ; compare", 18, FG, mono=True) for _ in range(5)], buff=0.32)
        nc = T("our notes  (illustration)", 24, DIM)
        right = stack(nc, notes, buff=0.4)
        fit(row(left, right, buff=1.1))
        a = [arrow(b[2], b[1], how="up"), arrow(b[1], b[0], how="up")]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(b[2]))
        self.L(3)
        self.L(4, [GrowArrow(a[0]), FadeIn(b[1])], [GrowArrow(a[1]), FadeIn(b[0])])
        self.L(5, FadeIn(cap))
        self.L(6, FadeIn(nc), FadeIn(notes[0]))
        self.L(7, FadeIn(notes[1]))
        self.L(8, FadeIn(VGroup(*notes[2:])))


class Paranoid(Sec):
    SID = "paranoid"

    def body(self):
        t = title("perf: installed, but not for us")
        p = term(["$ perf stat -e task-clock true 2>&1 | head -3", "Error:",
                  "Access to performance monitoring and observability operations is limited.", "...",
                  "$ cat /proc/sys/kernel/perf_event_paranoid", "4"], 22, head=SHORT)
        n = chip("an administrator can lower this number", BLUE, 24)
        fit(stack(p, n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p), show(p, 0))
        self.L(3, show(p, 1, 4))
        self.L(4)
        self.L(5, show(p, 4))
        self.L(6, show(p, 5), Create(hl(p.lines[5], RED)))
        self.L(7, up(n))
        self.L(8)


class Sampler(Sec):
    SID = "sampler"

    def body(self):
        t = title("An alarm clock for our program")
        s = [box("alarm", 3.0, 1.1, YELLOW, size=26, sub="every millisecond", subsize=17),
             box("where are you?", 3.4, 1.1, PURPLE, size=24, sub="call stack", subsize=17),
             box("save it", 3.0, 1.1, GREEN, size=26, sub="one note", subsize=17)]
        r = row(*s, buff=1.0)
        c = code(["static void on_prof(int sig) {", "    int i = nsamp;", "    if (i >= MAXS) return;",
                  "    depths[i] = backtrace(stacks[i], DEPTH);", "    nsamp = i + 1;", "}"], 22,
                 head="demo/sampler.c  (simplified; for learning)", language="c")
        fit(stack(r, c, buff=0.55))
        a = [arrow(s[0], s[1], how="right"), arrow(s[1], s[2], how="right")]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s[0]))
        self.L(2, Indicate(s[0], color=YELLOW))
        self.L(3, FadeIn(c))
        self.L(4, [GrowArrow(a[0]), FadeIn(s[1])], [GrowArrow(a[1]), FadeIn(s[2])])
        self.L(5, Create(h := hl(c.lines[3])))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)


class Folding(Sec):
    SID = "folding"

    def body(self):
        t = title("Put the equal notes together")
        a = box("1891", 3.6, 1.3, BLUE, size=40, sub="notes", subsize=20)
        b = box("36", 3.6, 1.3, GREEN, size=40, sub="different ones", subsize=20)
        r = row(a, b, buff=2.4)
        p = term(["main;count_unique_slow;[libc.so.6] 982", "main;count_unique_slow 748",
                  "main;count_unique_slow;[logstats] 42"], 25, head="demo/out/slow.folded  (the biggest piles)")
        fit(stack(r, p, buff=0.8))
        ar = arrow(a, b, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, GrowArrow(ar))
        self.L(6, FadeIn(b))
        self.L(7, FadeIn(p), show(p, 0, 3))
        self.L(8, Create(lines(p, 0, 2)))
        self.L(9)


class FlameIntro(Sec):
    SID = "flame_intro"

    def body(self):
        t = title("How to read a flame graph")
        W, H = 11.0, 0.8

        def blk(name, x0, x1, d, col):
            r = Rectangle(width=(x1 - x0) * W - 0.04, height=H - 0.06).set_stroke(PANEL, 1).set_fill(col, 0.92)
            r.move_to([-W / 2 + (x0 + x1) / 2 * W, -0.5 + d * H, 0])
            return VGroup(r, T(name, 22, "#1a1a1a").move_to(r))
        root = blk("main", 0, 1, 0, WARM[0])
        a, b = blk("load", 0, 0.25, 1, WARM[1]), blk("process", 0.25, 1, 1, WARM[2])
        c, d = blk("compare", 0.25, 0.75, 2, WARM[3]), blk("hash", 0.75, 0.95, 2, WARM[4])
        cap = T("a made-up example", 18, DIM).move_to([0, 2.3, 0])
        w = chip("wide = many notes = a lot of time", YELLOW, 25).move_to([0, -1.45, 0])
        x = T("left to right is sorted by name, not by time", 23, RED).move_to([0, -2.2, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(cap))
        self.L(2, FadeIn(root))
        self.L(3, [FadeIn(a), FadeIn(b)])
        self.L(4, [FadeIn(c), FadeIn(d)])
        self.L(5, up(w))
        self.L(6, Create(h := hl(b)))
        self.L(7, FadeOut(h), FadeIn(x))
        self.L(8)
        self.L(9, Create(hl(c)))


def real(self, name, head):
    """Title, the real flame graph of one run, and its named boxes."""
    self.add(title(head))
    fg, rows = flame(f"demo/out/{name}.folded", row_h=0.55, max_depth=5, size=17)
    fg.move_to([0, 0.9, 0])
    cap = T(f"{fg.total} real samples", 18, DIM).next_to(fg, DOWN, buff=0.2)
    return fg, rows, cap


class FlameSlow(Sec):
    SID = "flame_slow"

    def body(self):
        fg, rows, cap = real(self, "slow", "The slow run")
        nm = fg.named
        n = chip("count_unique_slow: 94% of the notes", RED, 27).move_to([0, -1.7, 0])
        self.L(0, FadeIn(cap))
        self.L(1, FadeIn(rows[0]))
        self.L(2, FadeIn(rows[1]))
        self.L(3, FadeIn(rows[2]), Create(hl(nm["count_unique_slow"], RED)))
        self.L(4, up(n))
        self.L(5, FadeIn(VGroup(*rows[3:])))
        self.L(6)
        self.L(7)
        self.L(8)


class Culprit(Sec):
    SID = "culprit"

    def body(self):
        t = title("The innocent looking line")
        c = code(["std::vector<std::string> seen;", "for (const Entry& e : es)",
                  "    if (std::find(seen.begin(), seen.end(), e.ip) == seen.end())",
                  "        seen.push_back(e.ip);", "return seen.size();"], 22, head="demo/logstats.cpp, count_unique_slow")
        g = row(*[box(" ", 0.55, 0.8, BLUE) for _ in range(14)], buff=0.12)
        cap = T("the guest list: 6,000 names", 22, DIM)
        fit(stack(c, stack(cap, g, buff=0.25), buff=0.8))
        eye = Rectangle(width=0.7, height=1.0, color=YELLOW, stroke_width=5).move_to(g[0])
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], BLUE)))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, Transform(h, hl(c.lines[2], RED)))
        self.L(4, FadeIn(g), FadeIn(eye))
        self.L(5, FadeIn(cap))
        self.L(6, eye.animate(run_time=2.5).move_to(g[-1]))
        self.L(7)
        self.L(8)


class Callgrind(Sec):
    SID = "callgrind"

    def body(self):
        t = title("A second opinion: callgrind")
        q = chip("[libc.so.6]  ...who is that?", YELLOW, 26)
        p = term(["$ valgrind --tool=callgrind ... ./logstats 20000 slow", "$ callgrind_annotate cg.out | grep ...",
                  "1,120,408,081 (100.0%)  PROGRAM TOTALS", "543,145,660 (48.48%)  ...:__memcmp_avx2_movbe [libc.so.6]"],
                 23, head=SHORT)
        n = chip("almost half the work: comparing memory", RED, 26)
        fit(stack(q, p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(q))
        self.L(1)
        self.L(2, FadeIn(p), show(p, 0))
        self.L(3)
        self.L(4, show(p, 1, 3))
        self.L(5, show(p, 3), Create(hl(p.lines[3], RED)))
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("A set instead of a list")
        hooks = row(*[box(str(i), 1.0, 0.9, DIM, size=24) for i in range(1, 9)], buff=0.2)
        coat = box("coat 6", 1.6, 0.7, GREEN, size=22)
        c = code(["std::unordered_set<std::string> seen;", "seen.reserve(es.size());", "for (const Entry& e : es)",
                  "    seen.insert(e.ip);", "return seen.size();"], 23, head="demo/logstats.cpp, count_unique_fast")
        fit(stack(coat, hooks, c, buff=0.55))
        a = arrow(coat, hooks[5], GREEN, how="down")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(hooks), FadeIn(coat))
        self.L(4, GrowArrow(a), hooks[5][0].animate.set_stroke(GREEN))
        self.L(5)
        self.L(6, FadeIn(c), Create(h := hl(c.lines[0], GREEN)))
        self.L(7, Transform(h, hl(c.lines[3], GREEN)))
        self.L(8, FadeOut(h))


class After(Sec):
    SID = "after"

    def body(self):
        t = title("Measure again")
        w = 9.0

        def bar(ms, c, name):
            r = Rectangle(width=w * ms / 1986, height=0.7, color=c, fill_color=c, fill_opacity=0.6, stroke_width=2)
            return r, T(name, 22, DIM), T(f"{ms} ms", 26, c, weight="BOLD")
        r1, l1, v1 = bar(1986, RED, "list")
        r2, l2, v2 = bar(21, GREEN, "set")
        for r, l, v, y in ((r1, l1, v1, 1.7), (r2, l2, v2, 0.7)):
            r.move_to([-5.0 + r.width / 2, y, 0])
            l.next_to([-5.0, y, 0], LEFT, buff=0.3)
            v.next_to(r, RIGHT, buff=0.25)
        p = term(["$ ./logstats 100000 fast", "100000 lines, 6000 unique IPs, 2015 errors (fast)",
                  "make 73 ms, parse 73 ms, unique 21 ms, errors 1.7 ms"], 23, head=ENV).move_to([0, -1.3, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(l1), [GrowFromEdge(r1, LEFT), FadeIn(v1)])
        self.L(2, [FadeIn(l2), FadeIn(r2), FadeIn(v2)])
        self.L(3)
        self.L(4, FadeIn(p), Create(hl(p.lines[1], GREEN)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)


class FlameFast(Sec):
    SID = "flame_fast"

    def body(self):
        fg, rows, cap = real(self, "fast", "The new picture")
        nm = fg.named
        n = chip("fix the biggest box, and the next one shows up", YELLOW, 25).move_to([0, -1.7, 0])
        self.L(0, FadeIn(cap))
        self.L(1, FadeIn(fg))
        self.L(2, Create(h := hl(nm["count_unique_fast"], GREEN)))
        self.L(3, Transform(h, hl(nm["parse"], BLUE)))
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


class PerfPc(Sec):
    SID = "perf_pc"

    def body(self):
        t = title("The same thing with perf")
        c = code(["perf record -F 999 -g -o perf.data ./logstats 100000 slow", "perf report -i perf.data --stdio --children | head -40",
                  "perf script -i perf.data > out.perf", "FlameGraph/stackcollapse-perf.pl out.perf > out.folded",
                  "FlameGraph/flamegraph.pl out.folded > slow.svg"], 22, head="demo/run_perf.sh  (excerpt, not run here)", language="bash")
        n = chip("profile the build you ship: -O2 -g", GREEN, 27)
        fit(stack(c, n, buff=0.8))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3, Transform(h, hl(c.lines[1])))
        self.L(4, Transform(h, lines(c, 2, 5)))
        self.L(5, FadeOut(h))
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, (("don't guess, measure", RED), ("a profiler looks up many times", BLUE),
                            ("flame graph: wide means expensive", YELLOW), ("fix the widest box, measure again", GREEN)),
                     "Next: tools 03, memory debugging with Valgrind")
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)
