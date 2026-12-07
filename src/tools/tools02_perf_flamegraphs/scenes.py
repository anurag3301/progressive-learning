"""tools02 scenes. Terminal text is copied from real runs of demo/run.sh on a small
VPS (Ubuntu 24.04, kernel 6.8, GCC 13.3, valgrind 3.22). The flame graphs are drawn
from demo/out/slow.folded and demo/out/fast.folded (our sampler's real samples).
run_perf.sh panels are commands only: they were not run on the VPS."""
import zlib
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, GCC 13.3, valgrind 3.22)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, centred under it."""
    if g.width > w:
        g.scale_to_fit_width(w)
    top = (t.get_bottom()[1] - buff) if t is not None else 3.3
    if g.height > top - bottom:
        g.scale_to_fit_height(top - bottom)
    g.move_to([0, top - g.height / 2, 0])
    return g


def reveal(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b, **kw):
    return VGroup(*tm.lines[a:b]).animate(**kw).set_opacity(1)


def cc(lines, size=20, head=None, lang="c", **kw):
    return code(lines, size, head=head, language=lang, **kw)


def rows_list(items, color=RED, size=24):
    g = VGroup()
    for i, (a, fix) in enumerate(items):
        row = VGroup(box(str(i + 1), 0.6, 0.6, color, size=22), T(a, size, FG), T("->  " + fix, size - 2, GREEN))
        row[1].next_to(row[0], RIGHT, buff=0.3)
        row[2].next_to(row[1], DOWN, buff=0.08, aligned_edge=LEFT)
        g.add(row)
    return g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)


# ---------------------------------------------------------------- flame graph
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


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  02", 20, BLUE, weight="BOLD")
        big = T("perf and flame graphs", 58, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        q = T("where does my program actually spend its time?", 26, FG)
        steps = VGroup(*[chip(s, c, 20) for s, c in (("slow program", RED), ("sample stacks", YELLOW),
                                                    ("flame graph", PURPLE), ("fix", GREEN), ("measure again", BLUE))])
        steps.arrange(RIGHT, buff=0.25)
        blocked = chip("perf installed, but not allowed: perf_event_paranoid = 4", RED, 20)
        own = chip("so: our own SIGPROF sampler, about 60 lines of C", YELLOW, 20)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  GCC 13.3  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, q, steps, blocked, own, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(q, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in steps], lag_ratio=0.3, run_time=2))
        self.L(3, FadeIn(blocked, shift=UP * 0.2))
        self.L(4, FadeIn(own, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why profile?")
        self.add(t)
        guess = chip("programmers guess hotspots wrong", RED, 24)
        harm = chip("harmless-looking: a container lookup, a conversion, a stream", DIM, 22)
        total = 10.0
        bar = VGroup(Rectangle(width=total * 0.95, height=0.6).set_fill(BLUE, 0.6).set_stroke(BLUE, 2),
                     Rectangle(width=total * 0.05, height=0.6).set_fill(YELLOW, 0.9).set_stroke(YELLOW, 2)).arrange(RIGHT, buff=0)
        blab = T("5% of the runtime: infinitely faster saves at most 5%", 22, YELLOW)
        loop = VGroup(*[chip(s, c, 22) for s, c in (("measure", BLUE), ("biggest consumer", RED),
                                                   ("fix", GREEN), ("measure again", BLUE))]).arrange(RIGHT, buff=0.3)
        two = chip("two ways to build a profiler", PURPLE, 22)
        g = VGroup(guess, harm, VGroup(bar, blab).arrange(DOWN, buff=0.2), loop, two).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.45)
        self.L(0, FadeIn(guess))
        self.L(1, FadeIn(harm, shift=UP * 0.2))
        self.L(2, FadeIn(bar), FadeIn(blab), Indicate(bar[1], color=YELLOW))
        self.L(3, LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in loop], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(two, shift=UP * 0.2))


# ---------------------------------------------------------------- two ways
class TwoWays(Sec):
    SID = "two_ways"

    def body(self):
        t = title("Instrumentation vs sampling")
        self.add(t)
        ins = VGroup(box("instrumentation", 5.4, 0.9, BLUE, 26),
                     T("count every entry, exit or instruction", 20, FG),
                     T("exact, slow, changes the program", 20, DIM),
                     T("valgrind --tool=callgrind", 20, BLUE, mono=True)).arrange(DOWN, buff=0.2)
        smp = VGroup(box("sampling", 5.4, 0.9, YELLOW, 26),
                     T("interrupt regularly, record where it was", 20, FG),
                     T("40% of the time  ->  about 40% of the samples", 20, FG),
                     T("statistical: more samples, better picture", 20, DIM),
                     T("perf record", 20, YELLOW, mono=True)).arrange(DOWN, buff=0.2)
        cols = VGroup(ins, smp).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        tl = VGroup(*[Rectangle(width=0.5, height=0.35).set_stroke(DIM, 1).set_fill(c, 0.7)
                      for c in ([GREEN] * 4 + [RED] * 6)]).arrange(RIGHT, buff=0)
        ticks = VGroup(*[Line(UP * 0.25, DOWN * 0.25, color=YELLOW).move_to(tl[i]) for i in range(0, 10, 1)])
        tll = T("green 40%, red 60% of the run: samples land in proportion", 18, DIM)
        tg = VGroup(VGroup(tl, ticks), tll).arrange(DOWN, buff=0.15)
        g = VGroup(cols, tg).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.4)
        self.L(0, FadeIn(ins[0]), FadeIn(ins[1]))
        self.L(1, FadeIn(ins[2]), FadeIn(ins[3]))
        self.L(2, FadeIn(smp[0]), FadeIn(smp[1]))
        self.L(3, FadeIn(smp[2]), FadeIn(tl), LaggedStart(*[Create(x) for x in ticks], lag_ratio=0.15, run_time=1.5), FadeIn(tll))
        self.L(4, FadeIn(smp[3]))
        self.L(5, FadeIn(smp[4]), Indicate(smp[4], color=YELLOW))


# ---------------------------------------------------------------- perf overview
class Perf(Sec):
    SID = "perf"

    def body(self):
        t = title("perf", "linux/tools/perf, in the kernel tree")
        self.add(t)
        k = box("kernel: perf_events  (perf_event_open syscall)", 9.5, 0.8, BLUE, 22)
        cmds = VGroup(*[box(c, 2.7, 0.8, col, 22, sub=s, subsize=15) for c, col, s in (
            ("perf stat", GREEN, "count events"),
            ("perf record", YELLOW, "sample -> perf.data"),
            ("perf report", PURPLE, "sorted by share"),
            ("perf script", RED, "raw samples"))]).arrange(RIGHT, buff=0.3)
        stat = chip("task-clock, context switches, cycles, instructions, branch-misses", GREEN, 18)
        rec = chip("-g: the call stack of every sample", YELLOW, 18)
        rep = chip("perf script -> flame graphs", RED, 18)
        g = VGroup(cmds, k, stat, rec, rep).arrange(DOWN, buff=0.35)
        fit(g, t, buff=0.45)
        arrs = VGroup(*[arrow(c, k, how="down") for c in cmds])
        self.L(0, FadeIn(cmds))
        self.L(1, FadeIn(k), FadeIn(arrs))
        self.L(2, Indicate(cmds[0], color=GREEN), FadeIn(stat, shift=UP * 0.2))
        self.L(3, Indicate(cmds[1], color=YELLOW), FadeIn(rec, shift=UP * 0.2))
        self.L(4, Indicate(cmds[2], color=PURPLE), Indicate(cmds[3], color=RED), FadeIn(rep, shift=UP * 0.2))


# ---------------------------------------------------------------- paranoid
PAR = ["$ perf --version",
       "perf version 6.8.1",
       "$ perf stat -e task-clock true 2>&1 | head -3",
       "Error:",
       "Access to performance monitoring and observability operations is limited.",
       "Consider adjusting /proc/sys/kernel/perf_event_paranoid setting to open",
       "$ cat /proc/sys/kernel/perf_event_paranoid",
       "4"]


class Paranoid(Sec):
    SID = "paranoid"

    def body(self):
        t = title("perf on this VPS", "installed, and not allowed")
        self.add(t)
        r = term(PAR, 20, head=ENV)
        lv = VGroup(*[T(s, 18, c, mono=True) for s, c in (
            ("-1  allow (almost) all events", GREEN),
            (" 0  no raw / ftrace tracepoints", FG),
            (" 1  no CPU-wide events", FG),
            (" 2  no kernel profiling (normal users)", YELLOW),
            (">2  Ubuntu: no perf without CAP_PERFMON / CAP_SYS_ADMIN", RED))]).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        fix = term(["# as root, until reboot:", "sysctl kernel.perf_event_paranoid=1"], 18,
                   head="not run here (the nightly has no root)")
        right = VGroup(lv, fix).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        g = VGroup(r, right).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.3)
        reveal(r, 0)
        self.add(r)
        self.L(0, show(r, 2, 3))
        self.L(1, show(r, 0, 2), show(r, 3, 6))
        self.L(2, show(r, 6, 8), Create(hl(r.lines[7], RED)))
        self.L(3, FadeIn(lv[:4]))
        self.L(4, FadeIn(lv[4]))
        self.L(5, FadeIn(fix))


# ---------------------------------------------------------------- the program
PROG = [
    "Entry parse(const std::string& line) {",
    "    std::istringstream in(line);   // convenient, and not cheap",
    "    Entry e;",
    "    in >> e.ip >> e.method >> e.path >> e.status;",
    "    return e;",
    "}",
    "size_t count_unique_slow(const std::vector<Entry>& es) {",
    "    std::vector<std::string> seen;",
    "    for (const Entry& e : es)",
    "        if (std::find(seen.begin(), seen.end(), e.ip) == seen.end())",
    "            seen.push_back(e.ip);",
    "    return seen.size();",
    "}",
    "size_t count_unique_fast(const std::vector<Entry>& es) {",
    "    std::unordered_set<std::string> seen;",
    "    seen.reserve(es.size());",
    "    for (const Entry& e : es) seen.insert(e.ip);",
    "    return seen.size();",
    "}",
]


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("The program: logstats")
        self.add(t)
        line = T("10.1.12.33 GET /item/417 200", 22, YELLOW, mono=True)
        c = cc(PROG, 20, head="demo/logstats.cpp  (excerpt; noinline attributes omitted)", lang="cpp")
        bld = T("g++ -O2 -g -fno-omit-frame-pointer -rdynamic -o logstats logstats.cpp", 18, GREEN, mono=True)
        g = VGroup(line, c, bld).arrange(DOWN, buff=0.2)
        fit(g, t, buff=0.25)
        L = c.lines
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(line))
        b = hl(VGroup(L[1], L[3]), BLUE)
        self.L(2, Create(b))
        b2 = hl(VGroup(L[7], L[10]), RED)
        self.L(3, FadeOut(b), Create(b2))
        b3 = hl(VGroup(L[14], L[16]), GREEN)
        self.L(4, FadeOut(b2), Create(b3))
        self.L(5, FadeOut(b3), FadeIn(bld))


# ---------------------------------------------------------------- first run
RUN1 = ["$ ./logstats 100000 slow",
        "100000 lines, 6000 unique IPs, 2015 errors (slow)",
        "make 44 ms, parse 61 ms, unique 1986 ms, errors 1.3 ms"]


class FirstRun(Sec):
    SID = "first_run"

    def body(self):
        t = title("First run", "measured on a small VPS")
        self.add(t)
        r = term(RUN1, 22, head=ENV)
        bars = VGroup()
        for lab, ms, c in (("make", 44, BLUE), ("parse", 61, PURPLE), ("unique", 1986, RED), ("errors", 1.3, GREEN)):
            bar = Rectangle(width=max(0.03, 9.0 * ms / 1986), height=0.4).set_fill(c, 0.8).set_stroke(c, 1)
            bars.add(VGroup(T(lab, 22, c), bar, T(f"{ms:g} ms", 20, FG)))
        for row in bars:
            row[0].set_x(-5.4)
            row[1].next_to([-4.5, 0, 0], RIGHT, buff=0)
            row[2].next_to(row[1], RIGHT, buff=0.2)
        bars.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        note = chip("toy program: timers suffice. Real programs: use a profiler", YELLOW, 20)
        g = VGroup(r, bars, note).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.4)
        reveal(r, 1)
        self.add(r)
        self.L(0, Indicate(r.lines[0], color=YELLOW))
        self.L(1, show(r, 1, 2))
        self.L(2, show(r, 2, 3), LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in bars], lag_ratio=0.3, run_time=1.5))
        self.L(3, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- sampler idea
class SamplerIdea(Sec):
    SID = "sampler_idea"

    def body(self):
        t = title("A sampling profiler in user space")
        self.add(t)
        steps = VGroup(*[box(s, 2.9, 1.1, c, 20, sub=sub, subsize=15) for s, c, sub in (
            ("setitimer", BLUE, "ITIMER_PROF, 1 ms CPU"),
            ("SIGPROF", YELLOW, "1000 per CPU second"),
            ("backtrace()", PURPLE, "return addresses"),
            ("at exit", GREEN, "names, 1 line/sample"))]).arrange(RIGHT, buff=0.45)
        pre = chip("LD_PRELOAD=./libsampler.so ./logstats ...   (no changes to the program)", DIM, 20)
        perf = VGroup(box("perf record", 2.9, 0.9, RED, 22),
                      T("interrupt: hardware counter or kernel timer\nthe kernel records the stack", 20, FG)).arrange(RIGHT, buff=0.4)
        g = VGroup(steps, pre, perf).arrange(DOWN, buff=0.6)
        fit(g, t, buff=0.5)
        arrs = VGroup(*[arrow(steps[i], steps[i + 1]) for i in range(3)])
        self.L(0, FadeIn(steps[0]))
        self.L(1, FadeIn(arrs[0]), FadeIn(steps[1]))
        self.L(2, FadeIn(arrs[1]), FadeIn(steps[2]))
        self.L(3, FadeIn(arrs[2]), FadeIn(steps[3]))
        self.L(4, FadeIn(pre, shift=UP * 0.2))
        self.L(5, FadeIn(perf, shift=UP * 0.2))


# ---------------------------------------------------------------- sampler code
SAMP = [
    "static void on_prof(int sig) {",
    "    int i = nsamp;",
    "    if (i >= MAXS) return;",
    "    depths[i] = backtrace(stacks[i], DEPTH);   // DEPTH = 48",
    "    nsamp = i + 1;",
    "}",
    "__attribute__((constructor)) static void start(void) {",
    "    void *warm[2];",
    "    backtrace(warm, 2);       // load the unwinder now",
    "    /* sigaction(SIGPROF, on_prof) */",
    "    struct itimerval it = {{0, 1000}, {0, 1000}};",
    "    setitimer(ITIMER_PROF, &it, NULL);",
    "}",
    "__attribute__((destructor)) static void stop(void) {",
    "    /* timer off; for each sample: */",
    "    char **syms = backtrace_symbols(stacks[i], depths[i]);",
    "    for (int k = depths[i] - 1; k >= 2; --k)  /* skip 0, 1 */",
    "        /* append name, starting at main */;",
    "}",
]


class SamplerCode(Sec):
    SID = "sampler_code"

    def body(self):
        t = title("sampler.c", "teaching code")
        self.add(t)
        c = cc(SAMP, 20, head="demo/sampler.c  (simplified excerpt)")
        fit(c, t, buff=0.3)
        L = c.lines
        marks = [None, VGroup(L[6], L[11]), VGroup(L[0], L[4]), VGroup(L[7], L[8]), VGroup(L[13], L[15]), VGroup(L[16], L[17])]
        cols = [None, BLUE, YELLOW, RED, GREEN, PURPLE]
        self.L(0, FadeIn(c))
        cur = None
        for k in range(1, 6):
            b = hl(marks[k], cols[k])
            self.L(k, *([FadeOut(cur), Create(b)] if cur is not None else [Create(b)]))
            cur = b


# ---------------------------------------------------------------- folding
FOLD = ["$ LD_PRELOAD=./libsampler.so SAMPLER_OUT=out/samples_slow.txt \\",
        "    ./logstats 100000 slow",
        "sampler: 1891 samples",
        "$ python3 fold.py out/samples_slow.txt out/slow.folded",
        "1891 samples, 36 distinct stacks",
        "$ sort -k2 -n -r out/slow.folded | head -4      # folded stacks",
        "main;count_unique_slow;[libc.so.6] 982",
        "main;count_unique_slow 748",
        "main;count_unique_slow;[logstats] 42",
        "main;make_lines[abi:cxx11];__snprintf_chk;[libc.so.6];[libc.so.6] 12"]


class Folding(Sec):
    SID = "folding"

    def body(self):
        t = title("From samples to folded stacks")
        self.add(t)
        r = term(FOLD, 20, head=ENV + "  # sort line added for the slide")
        fmt = chip("folded format:  root;child;leaf  count   (FlameGraph's input)", YELLOW, 20)
        g = VGroup(r, fmt).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        reveal(r, 0)
        self.add(r)
        self.L(0, show(r, 0, 3))
        self.L(1, Indicate(r[0], color=YELLOW, run_time=0.8))
        self.L(2, show(r, 5, 10), FadeIn(fmt))
        self.L(3, show(r, 3, 4))
        self.L(4, show(r, 4, 5), Create(hl(r.lines[4], GREEN)))


# ---------------------------------------------------------------- report
REP = ["$ python3 fold.py out/samples_slow.txt out/slow.folded",
       "1891 samples, 36 distinct stacks",
       " children    self  symbol",
       "    54.4%   54.4%  [libc.so.6]",
       "    93.8%   39.6%  count_unique_slow",
       "     2.9%    2.6%  [logstats]",
       "     0.4%    0.4%  std::istreambuf_iterator std::num_get::_M_extract_int",
       "   100.0%    0.4%  main",
       "     0.4%    0.4%  std::basic_istream::sentry::sentry"]


class Report(Sec):
    SID = "report"

    def body(self):
        t = title("A report, perf report style")
        self.add(t)
        r = term(REP, 20, head=ENV)
        selfc = chip("self: the function itself was running (top of the stack)", YELLOW, 20)
        child = chip("children: anywhere on the stack (itself + callees)", BLUE, 20)
        g = VGroup(r, VGroup(selfc, child).arrange(DOWN, buff=0.2)).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        L = r.lines
        self.L(0, FadeIn(r))
        self.L(1, FadeIn(selfc, shift=UP * 0.2))
        self.L(2, FadeIn(child, shift=UP * 0.2))
        b = hl(L[4], RED)
        self.L(3, Create(b))
        b2 = hl(L[3], YELLOW)
        self.L(4, FadeOut(b), Create(b2))
        b3 = hl(L[7], DIM)
        self.L(5, FadeOut(b2), Create(b3))


# ---------------------------------------------------------------- how to read a flame graph
class FlameIntro(Sec):
    SID = "flame_intro"

    def body(self):
        t = title("Reading a flame graph", "hand-made example")
        self.add(t)
        W, H = 10.0, 0.6

        def blk(name, x0, x1, d, col):
            r = Rectangle(width=(x1 - x0) * W - 0.03, height=H - 0.05).set_stroke(PANEL, 1).set_fill(col, 0.92)
            r.move_to([-W / 2 + (x0 + x1) / 2 * W, -1.2 + d * H, 0])
            return VGroup(r, T(name, 20, "#1a1a1a").move_to(r))
        root = blk("main", 0, 1, 0, WARM[0])
        a = blk("load", 0, 0.25, 1, WARM[1])
        b = blk("process", 0.25, 1, 1, WARM[2])
        c = blk("hash", 0.25, 0.45, 2, WARM[3])
        d = blk("compare", 0.45, 0.95, 2, WARM[4])
        g = VGroup(root, a, b, c, d)
        xl = T("x: share of samples (NOT time); siblings sorted by name", 20, DIM)
        yl = T("y: stack depth, root at the bottom", 20, DIM)
        lab = VGroup(xl, yl).arrange(DOWN, buff=0.15)
        plat = chip("wide box near the top = a function busy itself (a plateau)", YELLOW, 20)
        allg = VGroup(g, lab, plat).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.6)
        self.L(0, FadeIn(root))
        self.L(1, LaggedStart(FadeIn(a), FadeIn(b), FadeIn(c), FadeIn(d), lag_ratio=0.3, run_time=1.5))
        self.L(2, Indicate(b, color=YELLOW))
        self.L(3, FadeIn(xl), FadeIn(yl))
        self.L(4, Indicate(VGroup(a, b), color=FG, run_time=0.8))
        self.L(5, FadeIn(plat, shift=UP * 0.2), Create(hl(d, YELLOW)))


# ---------------------------------------------------------------- slow flame graph
class FlameSlow(Sec):
    SID = "flame_slow"

    def body(self):
        t = title("Flame graph: the slow run", "1891 samples from demo/out/slow.folded")
        self.add(t)
        fg, rows = flame("demo/out/slow.folded")
        fit(fg, t, buff=0.8)
        fg.set_y(-0.3)
        nm = fg.named
        self.L(0, FadeIn(rows[0]))
        self.L(1, FadeIn(rows[1]), Indicate(nm["count_unique_slow"], color=RED))
        self.L(2, FadeIn(rows[2]), Indicate(nm["[libc.so.6]"], color=YELLOW))
        self.L(3, FadeIn(VGroup(*rows[3:])), Indicate(nm["parse"], color=BLUE))
        self.L(4, Create(hl(nm["count_unique_slow"], RED)))


# ---------------------------------------------------------------- the unnamed frame
class Noname(Sec):
    SID = "noname"

    def body(self):
        t = title("Who is [libc.so.6]?")
        self.add(t)
        q = chip("54.4% self, called from count_unique_slow, no name", YELLOW, 22)
        why = chip("backtrace_symbols: dynamic (exported) symbols only", DIM, 22)
        perf = chip("perf: full symbol table + debug info", GREEN, 22)
        guess = T("std::find on strings  ->  operator==  ->  memcmp ?", 24, FG, mono=True)
        g = VGroup(q, why, perf, guess).arrange(DOWN, buff=0.45)
        fit(g, t, buff=0.6)
        self.L(0, FadeIn(q))
        self.L(1, FadeIn(why, shift=UP * 0.2))
        self.L(2, FadeIn(perf, shift=UP * 0.2))
        self.L(3, Write(guess, run_time=1.5))


# ---------------------------------------------------------------- callgrind
CG = ["$ valgrind --tool=callgrind --callgrind-out-file=cg.out \\",
      "    ./logstats 20000 slow 2>&1 | grep -E \"refs|lines\"",
      "20000 lines, 5776 unique IPs, 424 errors (slow)",
      "==219390== I   refs:      1,120,408,081",
      "$ callgrind_annotate cg.out | grep ...       # shortened",
      "1,120,408,081 (100.0%)  PROGRAM TOTALS",
      "543,145,660 (48.48%)  .../memcmp-avx2-movbe.S:__memcmp_avx2_movbe [libc.so.6]",
      "245,684,889 (21.93%)  .../bits/basic_string.h:count_unique_slow(...)",
      "124,716,059 (11.13%)  .../bits/char_traits.h:count_unique_slow(...)",
      " 31,549,155 ( 2.82%)  .../bits/stl_iterator.h:count_unique_slow(...)",
      " 25,579,269 ( 2.28%)  .../bits/stl_algobase.h:count_unique_slow(...)"]


class Callgrind(Sec):
    SID = "callgrind"

    def body(self):
        t = title("Exact counts: callgrind", "every instruction, on a simulated CPU")
        self.add(t)
        r = term(CG, 20, head=ENV + "  (paths shortened)")
        agree = chip("sampling found WHERE, cheaply; instrumentation confirmed WHAT", GREEN, 20)
        g = VGroup(r, agree).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        reveal(r, 0)
        self.add(r)
        L = r.lines
        self.L(0, show(r, 0, 2))
        self.L(1, show(r, 2, 3))
        self.L(2, show(r, 3, 4))
        self.L(3, show(r, 4, 7), Create(hl(L[6], YELLOW)))
        self.L(4, show(r, 7, 11), Create(hl(VGroup(L[7], L[10]), RED)))
        self.L(5, FadeIn(agree, shift=UP * 0.2))


# ---------------------------------------------------------------- the fix
class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("The fix: a better data structure", "from dsa01")
        self.add(t)
        slow = VGroup(box("vector + std::find", 4.6, 0.9, RED, 24),
                      T("scan up to 6000 strings per line\nO(n x unique)", 22, FG)).arrange(DOWN, buff=0.25)
        fast = VGroup(box("unordered_set", 4.6, 0.9, GREEN, 24),
                      T("one hash, one or two compares\nO(n) expected", 22, FG)).arrange(DOWN, buff=0.25)
        cols = VGroup(slow, fast).arrange(RIGHT, buff=1.4)
        res = chip("seen.reserve(es.size()): no rehashing", BLUE, 22)
        same = chip("same output: 6000 unique IPs, 2015 errors", DIM, 22)
        g = VGroup(cols, res, same).arrange(DOWN, buff=0.5)
        fit(g, t, buff=0.6)
        a = arrow(slow[0], fast[0])
        self.L(0, FadeIn(slow[0]), FadeIn(fast[0]), FadeIn(a))
        self.L(1, FadeIn(slow[1]))
        self.L(2, FadeIn(fast[1]))
        self.L(3, FadeIn(res, shift=UP * 0.2))
        self.L(4, FadeIn(same, shift=UP * 0.2))


# ---------------------------------------------------------------- after
RUN2 = ["$ ./logstats 100000 fast",
        "100000 lines, 6000 unique IPs, 2015 errors (fast)",
        "make 73 ms, parse 73 ms, unique 21 ms, errors 1.7 ms",
        "$ LD_PRELOAD=./libsampler.so ... ./logstats 100000 fast   # shortened",
        "sampler: 149 samples"]


class After(Sec):
    SID = "after"

    def body(self):
        t = title("Measure again", "measured on a small VPS")
        self.add(t)
        r = term(RUN2, 20, head=ENV)
        r.scale_to_fit_height(1.8)
        fit(r, t, buff=0.25)
        reveal(r, 0)
        self.add(r)
        fg, rows = flame("demo/out/fast.folded", size=14)
        lab = T("flame graph: 149 samples from demo/out/fast.folded", 18, DIM)
        grp = VGroup(lab, fg).arrange(DOWN, buff=0.15)
        grp.scale_to_fit_width(12.6)
        avail = r.get_bottom()[1] - 0.25 - BOTTOM
        if grp.height > avail:
            grp.scale_to_fit_height(avail)
        grp.next_to(r, DOWN, buff=0.25)
        nm = fg.named
        self.L(0, show(r, 0, 3), Create(hl(r.lines[2], GREEN)))
        self.L(1, show(r, 3, 5))
        self.L(2, FadeIn(lab), LaggedStart(*[FadeIn(x) for x in rows], lag_ratio=0.3, run_time=1.5))
        self.L(3, Indicate(nm["count_unique_fast"], color=GREEN))
        self.L(4, Indicate(nm["parse"], color=BLUE), Indicate(nm["make_lines[abi:cxx11]"], color=PURPLE))
        self.L(5, Create(hl(nm["parse"], YELLOW)))


# ---------------------------------------------------------------- next hotspot
class NextHotspot(Sec):
    SID = "next_hotspot"

    def body(self):
        t = title("The next box: parse")
        self.add(t)
        seen = VGroup(*[chip(s, c, 20) for s, c in (
            ("std::ios_base::ios_base", BLUE), ("std::locale::locale / ~locale", BLUE),
            ("std::basic_istream::sentry::sentry", PURPLE), ("std::num_get::_M_extract_int", PURPLE))]).arrange(DOWN, buff=0.2)
        lab = T("inside parse, in the fast run's samples:", 22, DIM)
        alt = chip("a stream per line costs more than splitting: hand-written split or std::from_chars", YELLOW, 18)
        stop = chip("the profiler says where; you decide when to stop", GREEN, 22)
        g = VGroup(lab, seen, alt, stop).arrange(DOWN, buff=0.35)
        fit(g, t, buff=0.5)
        self.L(0, FadeIn(lab, run_time=0.8))
        self.L(1, LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in seen], lag_ratio=0.3, run_time=1.6))
        self.L(2, FadeIn(alt, shift=UP * 0.2))
        self.L(3, Indicate(alt, color=YELLOW))
        self.L(4, FadeIn(stop, shift=UP * 0.2))


# ---------------------------------------------------------------- perf on your machine
PERF = ["perf stat ./logstats 100000 slow",
        "perf record -F 999 -g -o perf.data ./logstats 100000 slow",
        "perf report -i perf.data --stdio --children | head -40",
        "perf script -i perf.data > out.perf",
        "FlameGraph/stackcollapse-perf.pl out.perf > out.folded",
        "FlameGraph/flamegraph.pl out.folded > slow.svg"]


class PerfPc(Sec):
    SID = "perf_pc"

    def body(self):
        t = title("The same with perf", "demo/run_perf.sh: commands only, not run on this VPS")
        self.add(t)
        c = code(PERF, 20, head="demo/run_perf.sh  (excerpt)", language="bash")
        dw = chip("--call-graph dwarf: unwind without frame pointers", BLUE, 20)
        vm = chip("inside a VM, hardware counters (cycles) may be missing; task-clock, cpu-clock work", RED, 18)
        g = VGroup(c, dw, vm).arrange(DOWN, buff=0.3)
        fit(g, t, buff=0.35)
        L = c.lines
        self.L(0, FadeIn(c))
        b = hl(L[0], GREEN)
        self.L(1, Create(b))
        b2 = hl(L[1], YELLOW)
        self.L(2, FadeOut(b), Create(b2), FadeIn(dw))
        b3 = hl(L[2], PURPLE)
        self.L(3, FadeOut(b2), Create(b3))
        b4 = hl(VGroup(L[3], L[5]), RED)
        self.L(4, FadeOut(b3), Create(b4))
        self.L(5, FadeIn(vm, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        g = rows_list([("profiling a debug build", "profile what you ship: -O2 -g"),
                       ("no frame pointers, no unwinder", "-fno-omit-frame-pointer or --call-graph dwarf"),
                       ("too few samples", "3 samples tell you almost nothing"),
                       ("optimizing a thin box", "check the width first"),
                       ("not measuring again", "the next profile is the proof")], RED, 24)
        fit(g, t, buff=0.45)
        self.L(0, 0.5)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = VGroup(*[T("•  " + s, 23, FG) for s in (
            "sampling: interrupt, record the stack; instrumentation: exact, costly",
            "perf stat counts, record samples, report summarizes; perf_event_paranoid",
            "our SIGPROF sampler: 1891 samples -> 36 stacks -> a flame graph (93.8%)",
            "callgrind: memcmp from std::find; unordered_set: 1986 ms -> 21 ms",
        )]).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        nxt = chip("next Friday slot: net02  TCP in depth", GREEN, 22)
        g = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(g, t, buff=0.6)
        self.L(0, FadeIn(t, run_time=0.5))
        for i in range(4):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
