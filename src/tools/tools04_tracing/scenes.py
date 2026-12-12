"""tools04 scenes. Every terminal panel is cut from demo/out.txt (the real run of
demo/run.sh on a small VPS, Ubuntu 24.04, kernel 6.8, as a normal user). Long lines are
cut and the demo directory is shortened to .../demo/, and the panel head says so."""
import math
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term,
    title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, normal user)"
TOP, BOT = 2.55, -2.5
DEMO = "/home/anurag/progressive-learning/src/tools/tools04_tracing/demo/"
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def block(cmd):
    """The '$ cmd' line and its output from demo/out.txt, up to the blank line."""
    k = OUT.index("$ " + cmd)
    lines = []
    for l in OUT[k:]:
        if not l:
            break
        lines.append(l)
    return lines


def tidy(lines, width=84):
    """Shorten the demo path and cut long lines (the panel head must say so)."""
    res = []
    for l in lines:
        l = l.replace(DEMO, ".../demo/")
        if len(l) > width:
            l = l[:width - 4] + " ..."
        res.append(l)
    return res


def tm(lines, size=18, note="", **kw):
    head = ENV + (f"  ·  {note}" if note else "")
    return term(lines, size, head=head, **kw)


def c_(lines, size=19, head=None):
    return code(lines, size, head=head, language="c")


def sh_(lines, size=20, head=None):
    return code(lines, size, head=head, language="bash")


def reveal(p, upto=0):
    for ln in p.lines[upto:]:
        ln.set_opacity(0)


def show(p, a, b):
    return VGroup(*p.lines[a:b]).animate.set_opacity(1)


def bullets(items, color=BLUE, size=22):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=0.2, aligned_edge=LEFT)


def ns_of(cmd):
    """The ns figure printed by one loop run."""
    line = [l for l in block(cmd) if "getppid calls" in l][0]
    return int(line.split(":")[1].split()[0])


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  04", 20, BLUE, weight="BOLD")
        big = T("Tracing", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("tools03: Valgrind, ASan and massif", DIM, 20).next_to(bar, DOWN, buff=0.4)
        q = chip("what is my program doing right now, without changing its code?", YELLOW, 20).next_to(prev, DOWN, buff=0.3)
        tools = VGroup(*[chip(s, PURPLE, 20) for s in ("strace", "ltrace", "ftrace", "eBPF / bpftrace")]).arrange(RIGHT, buff=0.25)
        tools.next_to(q, DOWN, buff=0.25)
        goals = VGroup(*[chip(s, BLUE, 20) for s in ("a real performance bug", "a process tree", "what tracing costs")]).arrange(RIGHT, buff=0.25)
        goals.next_to(tools, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  no root  ·  all output is real", 20, GREEN).next_to(goals, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, q, tools, goals, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(q, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in tools], lag_ratio=0.3, run_time=1.5))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in goals], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the map
class Map(Sec):
    SID = "map"

    def body(self):
        t = title("Each tracer watches a boundary")
        layers = VGroup(box("your code", 4.2, 0.75, GREEN, size=22),
                        box("libraries (libc)", 4.2, 0.75, BLUE, size=22),
                        box("kernel", 4.2, 0.75, PURPLE, size=22)).arrange(DOWN, buff=0.75)
        b1 = Line(layers[0].get_bottom(), layers[1].get_top(), color=DIM, stroke_width=3)
        b2 = Line(layers[1].get_bottom(), layers[2].get_top(), color=DIM, stroke_width=3)
        l1 = T("library calls", 18, DIM).next_to(b1, LEFT, buff=0.2)
        l2 = T("system calls", 18, DIM).next_to(b2, LEFT, buff=0.2)
        lt = chip("ltrace", YELLOW, 22)
        st = chip("strace", YELLOW, 22)
        ft = chip("ftrace: kernel functions and events", PURPLE, 20)
        bp = chip("eBPF / bpftrace: checked programs, attached anywhere", PURPLE, 20)
        diag = VGroup(layers, b1, b2, l1, l2)
        side = VGroup(ft, bp).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        who = VGroup(chip("strace, ltrace: normal user, own processes", GREEN, 20),
                     chip("ftrace, bpftrace: root", RED, 20)).arrange(RIGHT, buff=0.3)
        fit(VGroup(diag, who).arrange(DOWN, buff=0.4))
        lt.next_to(b1, RIGHT, buff=0.3)
        st.next_to(b2, RIGHT, buff=0.3)
        side.next_to(layers[2], RIGHT, buff=0.3)
        if side.get_right()[0] > 6.9:
            side.scale((6.9 - side.get_left()[0]) / side.width).next_to(layers[2], RIGHT, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(diag))
        self.L(1, FadeIn(lt, shift=LEFT * 0.2), Indicate(b1, color=YELLOW))
        self.L(2, FadeIn(st, shift=LEFT * 0.2), Indicate(b2, color=YELLOW))
        self.L(3, FadeIn(ft, shift=LEFT * 0.2))
        self.L(4, FadeIn(bp, shift=LEFT * 0.2))
        self.L(5, FadeIn(who, shift=UP * 0.2))


# ---------------------------------------------------------------- the program
APP_A = ['static const char *paths[] = {"/etc/demoapp.conf", "app.conf"};',
         "",
         "static int open_config(void) {",
         "    for (int i = 0; i < 2; i++) {",
         "        int fd = open(paths[i], O_RDONLY);",
         "        if (fd >= 0) {",
         '            printf("config: %s\\n", paths[i]);',
         "            return fd;",
         "        }",
         "    }",
         "    return -1;",
         "}"]
APP_B = ["static long count_slow(int fd) {",
         "    long lines = 0;",
         "    char c;",
         "    while (read(fd, &c, 1) == 1)       // one syscall per byte",
         "        if (c == '\\n')",
         "            lines++;",
         "    return lines;",
         "}",
         "static long count_fast(int fd) {",
         '    FILE *f = fdopen(fd, "r");         // stdio reads 4096 bytes at a time',
         "    long lines = 0;",
         "    int c;",
         "    while ((c = fgetc(f)) != EOF)",
         "        if (c == '\\n')",
         "            lines++;",
         "    fclose(f);",
         "    return lines;",
         "}"]


class App(Sec):
    SID = "app"

    def body(self):
        t = title("The program we trace", "demo/app.c")
        a = c_(APP_A, 17, head="demo/app.c (excerpt)")
        b = c_(APP_B, 17, head="demo/app.c (excerpt)")
        g = VGroup(a, b).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(g, top=2.3, bottom=-1.0)
        cfg = chip("run.sh writes app.conf: 200 lines, 3200 bytes", BLUE, 20)
        run = tm(block("./app slow"), 18)
        low = VGroup(cfg, run).arrange(RIGHT, buff=0.4)
        s = min(1.0, 13 / low.width, 1.3 / low.height)
        low.scale(s).move_to([0, -2.45 + low.height / 2, 0])
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2))
        self.L(1, Create(x := hl(a.lines[0], YELLOW)))
        self.L(2, Transform(x, hl(b.lines[3], RED)))
        self.L(3, Transform(x, hl(VGroup(b.lines[9], b.lines[12]), GREEN)))
        self.L(4, FadeOut(x), FadeIn(cfg, shift=UP * 0.2))
        self.L(5, FadeIn(run, shift=UP * 0.2))


# ---------------------------------------------------------------- strace -c
class StraceC(Sec):
    SID = "strace_c"

    def body(self):
        t = title("strace -c: count the system calls", "slow mode")
        lines = block("strace -c ./app slow")
        p = tm(lines[:8] + ["..."] + lines[-2:], 19, note="middle rows left out")
        fit(p)
        reveal(p, 1)
        n = len(p.lines)
        verdict = chip("3202 one-byte reads: the bug, found without the source", RED, 22)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1, n))
        self.L(1, Create(b := hl(p.lines[5], RED)))
        self.L(2, Indicate(p.lines[5], color=RED))
        self.L(3, Transform(b, hl(p.lines[n - 1], YELLOW)))
        verdict.move_to([0, -2.0, 0])
        self.L(4, FadeOut(b), FadeIn(verdict, shift=UP * 0.2))


class StraceLines(Sec):
    SID = "strace_lines"

    def body(self):
        t = title("strace: every call, with arguments and result")
        p = tm(tidy(block("strace -e trace=openat,read ./app slow 2>&1 | head -12"), 78), 18, note="long lines cut")
        fit(p)
        reveal(p, 1)
        q = chip("which config file did it really read?  strace -e trace=openat", GREEN, 21).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(b := hl(p.lines[0], YELLOW)))
        self.L(2, FadeOut(b), show(p, 1, 5), Create(b2 := hl(p.lines[4], RED)))
        self.L(3, show(p, 5, 6), Transform(b2, hl(p.lines[5], GREEN)))
        self.L(4, show(p, 6, 13), Transform(b2, hl(VGroup(*p.lines[6:9]), RED)))
        self.L(5, FadeOut(b2), FadeOut(p), FadeIn(q, shift=UP * 0.2))


class StraceFast(Sec):
    SID = "strace_fast"

    def body(self):
        t = title("The fix: let stdio buffer", "fast mode")
        a = tm(block("strace -c -e trace=read ./app fast"), 18)
        b = tm(tidy(block("strace -T -y -e trace=read ./app fast"), 86), 17, note="paths shortened, long lines cut")
        fit(a)
        fit(b)
        why = chip("stdio asked for 4096 bytes; the 3201 fgetc calls stay in user space", BLUE, 20).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(a), Create(x := hl(a.lines[5], GREEN)))
        self.L(1, Indicate(a.lines[5], color=GREEN))
        self.L(2, FadeOut(x), FadeIn(why, shift=UP * 0.2))
        self.L(3, [FadeOut(a), FadeOut(why)], FadeIn(b), Create(y := hl(b.lines[2], YELLOW)))
        self.L(4, Transform(y, hl(VGroup(b.lines[2], b.lines[3]), GREEN)))


class StraceTips(Sec):
    SID = "strace_tips"

    def body(self):
        t = title("-Z, -k and -f")
        z = tm(block("strace -Z ./app fast"), 18)
        k = tm(tidy(block("strace -k -e trace=openat ./app fast 2>&1 | tail -9")), 17, note="paths shortened")
        f = tm(tidy(block("strace -f -e trace=execve,openat -o tree.txt sh -c 'cat app.conf | wc -l'; grep -E 'execve|app.conf' tree.txt"), 92),
               17, note="long lines cut")
        for p in (z, k, f):
            fit(p)
        inl = chip("open_config was inlined into main at -O2", YELLOW, 20).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(z))
        self.L(1, Create(b := hl(VGroup(z.lines[1], z.lines[2]), RED)))
        self.L(2, FadeOut(b), FadeOut(z), FadeIn(k), Create(b2 := hl(VGroup(k.lines[1], k.lines[2], k.lines[3]), YELLOW)))
        self.L(3, Transform(b2, hl(k.lines[3], YELLOW)), FadeIn(inl))
        self.L(4, [FadeOut(b2), FadeOut(k), FadeOut(inl)], FadeIn(f))
        self.L(5, Create(b3 := hl(VGroup(*f.lines[2:5]), BLUE)), 0.6, Transform(b3, hl(f.lines[5], GREEN)))


# ---------------------------------------------------------------- how strace works
class HowStrace(Sec):
    SID = "how_strace"

    def body(self):
        t = title("How strace works: ptrace stops")
        cols = VGroup(box("tracee (./app)", 3.0, 0.7, GREEN, size=20), box("kernel", 3.0, 0.7, PURPLE, size=20),
                      box("strace", 3.0, 0.7, YELLOW, size=20)).arrange(RIGHT, buff=1.4)
        cols.move_to([0, 2.0, 0])
        lanes = VGroup(*[Line(c.get_bottom(), [c.get_x(), -1.6, 0], color=DIM, stroke_width=2) for c in cols])
        x0, x1, x2 = [c.get_x() for c in cols]

        def msg(xa, xb, y, text, color=FG):
            ar = arrow_xy(xa, xb, y, color)
            lab = T(text, 16, color).next_to(ar, UP, buff=0.04)
            return VGroup(ar, lab)
        steps = [msg(x0, x1, 1.1, "syscall: entry stop", GREEN),
                 msg(x1, x2, 0.6, "wake strace", PURPLE),
                 msg(x2, x1, 0.1, "read registers + memory", YELLOW),
                 msg(x2, x1, -0.4, "continue", YELLOW),
                 msg(x1, x2, -0.9, "exit stop: wake again", PURPLE)]
        seize = chip("attach: PTRACE_SEIZE", YELLOW, 20).move_to([0, -2.05, 0])
        cost = chip("every syscall: two extra trips through the scheduler", RED, 20).move_to([0, -2.05, 0])
        filt = chip("-e trace=openat only hides lines: still a stop per call", RED, 20).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0, FadeIn(cols), Create(lanes))
        self.L(1, FadeIn(seize, shift=UP * 0.2))
        self.L(2, FadeIn(steps[0]))
        self.L(3, LaggedStart(*[FadeIn(s) for s in steps[1:4]], lag_ratio=0.5, run_time=2.4))
        self.L(4, FadeIn(steps[4]), [FadeOut(seize), FadeIn(cost)])
        self.L(5, FadeOut(cost), FadeIn(filt))


def arrow_xy(xa, xb, y, color):
    from manim import Arrow
    return Arrow([xa, y, 0], [xb, y, 0], buff=0.08, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.08)


# ---------------------------------------------------------------- overhead
def log_bars(rows, width=7.0):
    """rows: [(label, ns, color)] -> horizontal bars, length on a log scale (100 ns .. 1 ms)."""
    g = VGroup()
    for lab, ns, col in rows:
        L = max(0.15, width * (math.log10(ns) - 2) / 4)
        r = Rectangle(width=L, height=0.42, stroke_width=0, fill_color=col, fill_opacity=0.85)
        name = T(lab, 18, FG, mono=True)
        val = T(f"{ns} ns", 20, col, mono=True)
        g.add(VGroup(name, r, val))
    names = VGroup(*[row[0] for row in g])
    names.arrange(DOWN, buff=0.42, aligned_edge=RIGHT)
    for row in g:
        row[1].next_to(row[0], RIGHT, buff=0.3)
        row[1].align_to(names.get_right() + RIGHT * 0.3, LEFT)
        row[2].next_to(row[1], RIGHT, buff=0.2)
    return g


class Overhead(Sec):
    SID = "overhead"

    def body(self):
        t = title("What a tracer costs", "./app loop: getppid per call, best of 3, measured on a small VPS")
        rows = [("no tracer", ns_of("./app loop 200000"), GREEN),
                ("strace -e trace=openat", ns_of("strace -o /dev/null -e trace=openat ./app loop 20000"), RED),
                ("  + --seccomp-bpf (no -f)", ns_of("strace -o /dev/null --seccomp-bpf -e trace=openat ./app loop 20000"), RED),
                ("  + -f --seccomp-bpf", ns_of("strace -f -o /dev/null --seccomp-bpf -e trace=openat ./app loop 200000"), GREEN)]
        bars = log_bars(rows)
        axis = T("bar length: log scale, 100 ns to 1 ms", 16, DIM)
        warn = T(block("strace -o /dev/null --seccomp-bpf -e trace=openat ./app loop 20000")[1], 17, YELLOW, mono=True)
        g = VGroup(bars, axis, warn).arrange(DOWN, buff=0.35)
        fit(g)
        warn.set_opacity(0)
        vary = chip("varies run to run; the 100x gap does not", DIM, 20)
        self.add(t)
        self.L(0, FadeIn(axis))
        self.L(1, FadeIn(bars[0]))
        self.L(2, FadeIn(bars[1]))
        self.L(3, FadeIn(bars[2]), warn.animate.set_opacity(1))
        self.L(4, FadeIn(bars[3]), Indicate(bars[3][2], color=GREEN))
        vary.next_to(g, DOWN, buff=0.25)
        if vary.get_bottom()[1] < -2.5:
            vary.move_to([4.2, 2.1, 0])
        self.L(5, FadeIn(vary))


class Seccomp(Sec):
    SID = "seccomp"

    def body(self):
        t = title("--seccomp-bpf: the kernel filters the stops")
        sc = box("every system call", 3.4, 0.75, GREEN, size=21)
        fl = box("strace's seccomp filter", 3.6, 0.9, PURPLE, size=21, sub="classic BPF, runs in the kernel")
        stop = box("openat: stop, tell strace", 3.8, 0.75, RED, size=20)
        go = box("anything else: continue", 3.8, 0.75, GREEN, size=20)
        outs = VGroup(stop, go).arrange(RIGHT, buff=0.8)
        g = VGroup(sc, fl, outs).arrange(DOWN, buff=0.7)
        idea = chip("first BPF sighting: a tiny checked program in the kernel decides", YELLOW, 21)
        fit(VGroup(g, idea).arrange(DOWN, buff=0.45))
        a1 = arrow(sc, fl, how="down")
        a2 = arrow(fl, stop, how="down")
        a3 = arrow(fl, go, how="down")
        self.add(t)
        self.L(0, FadeIn(sc))
        self.L(1, GrowArrow(a1), FadeIn(fl))
        self.L(2, GrowArrow(a2), FadeIn(stop), GrowArrow(a3), FadeIn(go))
        self.L(3, Indicate(go, color=GREEN))
        self.L(4, FadeIn(idea, shift=UP * 0.2))


# ---------------------------------------------------------------- ltrace
class Ltrace(Sec):
    SID = "ltrace"

    def body(self):
        t = title("ltrace: library calls")
        a = tm(block("ltrace -c ./app fast"), 18)
        b = tm(block("ltrace -e fdopen+fgetc ./app fast 2>&1 | head -4"), 18)
        fit(a)
        fit(b)
        sys = chip("ltrace -S: system calls in the same trace", BLUE, 21).move_to([0, -2.0, 0])
        cheap = chip("3201 calls, but cheap ones: no trip into the kernel", GREEN, 21).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(a.lines[5], YELLOW)))
        self.L(2, Transform(x, hl(a.lines[6], BLUE)))
        self.L(3, [FadeOut(a), FadeOut(x)], FadeIn(b), Create(y := hl(VGroup(*b.lines[2:5]), YELLOW)))
        self.L(4, FadeIn(cheap, shift=UP * 0.2))
        self.L(5, FadeOut(cheap), FadeIn(sys, shift=UP * 0.2))


class HowLtrace(Sec):
    SID = "how_ltrace"

    def body(self):
        t = title("How ltrace works: breakpoints")
        app = box("main: call fgetc", 3.2, 0.75, GREEN, size=20)
        plt = box("fgetc@plt", 2.8, 0.75, RED, size=20, sub="breakpoint (int3)")
        lib = box("libc: fgetc", 2.8, 0.75, BLUE, size=20)
        row = VGroup(app, plt, lib).arrange(RIGHT, buff=0.9)
        lt = box("ltrace", 2.6, 0.7, YELLOW, size=20)
        g = VGroup(row, lt).arrange(DOWN, buff=1.0)
        ns = ns_of("ltrace -o /dev/null ./app loop 2000")
        native = ns_of("./app loop 200000")
        bars = log_bars([("no tracer", native, GREEN), ("ltrace", ns, RED)])
        lab = T("getppid per call, best of 3, measured on a small VPS (log scale)", 16, DIM)
        low = VGroup(bars, lab).arrange(DOWN, buff=0.2)
        use = chip("use ltrace to understand behaviour, never to time it", YELLOW, 21)
        fit(VGroup(g, low, use).arrange(DOWN, buff=0.4))
        a1 = arrow(app, plt)
        a2 = arrow(plt, lib)
        a3 = arrow(plt, lt, how="down")
        self.add(t)
        self.L(0, FadeIn(app), FadeIn(lib))
        self.L(1, FadeIn(plt), GrowArrow(a1), GrowArrow(a2))
        self.L(2, FadeIn(lt), GrowArrow(a3), Indicate(plt, color=RED))
        self.L(3, FadeIn(low))
        self.L(4, FadeIn(use, shift=UP * 0.2))


# ---------------------------------------------------------------- attach
class Attach(Sec):
    SID = "attach"

    def body(self):
        t = title("strace -p: attaching to a running process")
        a = tm(block("./app wait & sleep 0.3; strace -p $!; wait") + block("cat /proc/sys/kernel/yama/ptrace_scope"), 18)
        fit(a)
        reveal(a, 1)
        yama = chip("Yama ptrace_scope 1: ptrace only your own descendants", YELLOW, 21)
        ways = chip("strace -p needs root, CAP_SYS_PTRACE or scope 0; strace ./prog always works", GREEN, 20)
        low = VGroup(yama, ways).arrange(DOWN, buff=0.2).move_to([0, -1.7, 0])
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Indicate(a.lines[0], color=YELLOW))
        self.L(2, show(a, 1, 4), Create(b := hl(a.lines[1], RED)))
        self.L(3, show(a, 4, 6), Transform(b, hl(a.lines[5], YELLOW)), FadeIn(yama, shift=UP * 0.2))
        self.L(4, FadeIn(ways, shift=UP * 0.2))


# ---------------------------------------------------------------- ftrace
FT = ["cd /sys/kernel/tracing",
      "cat available_tracers",
      "echo function_graph > current_tracer",
      "echo do_sys_openat2 > set_graph_function",
      "echo 1 > tracing_on",
      "cat trace_pipe",
      "echo nop > current_tracer",
      "echo 1 > events/syscalls/sys_enter_openat/enable"]


class Ftrace(Sec):
    SID = "ftrace"

    def body(self):
        t = title("ftrace: the kernel's built-in tracer")
        a = tm(block("ls /sys/kernel/tracing"), 18)
        b = sh_(FT, 19, head="as root (hand-written, not run here: no root on this VPS)")
        g = VGroup(a, b).arrange(DOWN, buff=0.35)
        fit(g)
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(a), Create(x := hl(a.lines[1], RED)))
        self.L(2, FadeOut(x), FadeIn(b), Create(y := hl(VGroup(b.lines[1], b.lines[2]), YELLOW)))
        self.L(3, Indicate(b.lines[2], color=YELLOW))
        self.L(4, Transform(y, hl(VGroup(b.lines[3], b.lines[5]), BLUE)))
        self.L(5, Transform(y, hl(b.lines[7], GREEN)))


class FtraceHow(Sec):
    SID = "ftrace_how"

    def body(self):
        t = title("Why ftrace is cheap when it is off")
        def fn(state, color):
            return code(["some_kernel_function:", f"    {state}", "    push   %rbp", "    ..."], 19, language="text",
                        head=None)
        a = fn("call   <tracing hook>", YELLOW)
        b = fn("nop                     # 5-byte no-op", GREEN)
        c = fn("call   <tracer>         # patched back in", RED)
        la = T("compiled", 20, YELLOW)
        lb = T("at boot", 20, GREEN)
        lc = T("tracing enabled", 20, RED)
        cols = VGroup(*[VGroup(l, x).arrange(DOWN, buff=0.15) for l, x in ((la, a), (lb, b), (lc, c))]).arrange(RIGHT, buff=0.4)
        src = T("per docs.kernel.org/trace/ftrace.html (dynamic ftrace); simplified", 16, DIM)
        cmd = sh_(["trace-cmd record -p function_graph -g do_sys_openat2 ./app fast",
                   "trace-cmd report | head"], 19, head="trace-cmd (hand-written, not run here)")
        err = chip("trace-cmd here: Permission denied, reading /sys/kernel/tracing/available_events (test run)", RED, 18)
        fit(VGroup(cols, src, cmd, err).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(VGroup(la, a)))
        self.L(2, FadeIn(VGroup(lb, b)), FadeIn(src))
        self.L(3, FadeIn(VGroup(lc, c)))
        self.L(4, FadeIn(cmd, shift=UP * 0.2))
        self.L(5, FadeIn(err, shift=UP * 0.2))


# ---------------------------------------------------------------- eBPF
class Ebpf(Sec):
    SID = "ebpf"

    def body(self):
        t = title("eBPF: checked programs inside the kernel")
        steps = VGroup(box("script", 2.0, 0.8, BLUE, size=20, sub="bpftrace, C"),
                       box("BPF bytecode", 2.3, 0.8, BLUE, size=20),
                       box("bpf() syscall", 2.3, 0.8, PURPLE, size=20),
                       box("verifier", 2.0, 0.8, YELLOW, size=20, sub="safe, finishes"),
                       box("JIT", 1.6, 0.8, GREEN, size=20, sub="native code")).arrange(RIGHT, buff=0.45)
        hooks = VGroup(*[chip(s, PURPLE, 20) for s in ("tracepoints", "kprobes: kernel functions", "uprobes: user functions")]).arrange(RIGHT, buff=0.3)
        maps = chip("maps: hash tables and arrays in the kernel, read by user space", GREEN, 20)
        sysctl = tm(block("cat /proc/sys/kernel/unprivileged_bpf_disabled"), 18)
        fit(VGroup(steps, hooks, maps, sysctl).arrange(DOWN, buff=0.4))
        arrs = VGroup(*[arrow(steps[k], steps[k + 1]) for k in range(4)])
        self.add(t)
        self.L(0, FadeIn(steps[0]))
        self.L(1, LaggedStart(GrowArrow(arrs[0]), FadeIn(steps[1]), GrowArrow(arrs[1]), FadeIn(steps[2]), lag_ratio=0.4, run_time=2))
        self.L(2, LaggedStart(GrowArrow(arrs[2]), FadeIn(steps[3]), GrowArrow(arrs[3]), FadeIn(steps[4]), lag_ratio=0.4, run_time=2))
        self.L(3, LaggedStart(*[FadeIn(h, shift=UP * 0.2) for h in hooks], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(maps, shift=UP * 0.2))
        self.L(5, FadeIn(sysctl, shift=UP * 0.2))


class Bpftrace(Sec):
    SID = "bpftrace"

    def body(self):
        t = title("bpftrace: one line, every openat on the system")
        one = code(["tracepoint:syscalls:sys_enter_openat",
                    '    { printf("%s %s\\n", comm, str(args.filename)); }'], 21, language="text",
                   head="from the bpftrace v0.20.2 one-liner tutorial (split over two lines)")
        err = tm(tidy(block("bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf(\"%s %s\\n\", comm, str(args.filename)); }'")),
                 17, note="long line cut")
        cnt = code(["bpftrace -e 'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); }'"], 19, language="text",
                   head="also from the tutorial: count syscalls per process name (not run here)")
        all_ = chip("every process on the machine, none of them stopped", GREEN, 20)
        g = VGroup(one, all_, err, cnt).arrange(DOWN, buff=0.35)
        fit(g)
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(one), Create(x := hl(one.lines[0], PURPLE)))
        self.L(2, Transform(x, hl(one.lines[1], YELLOW)))
        self.L(3, FadeOut(x), FadeIn(all_, shift=UP * 0.2))
        self.L(4, FadeIn(err, shift=UP * 0.2), Create(y := hl(err.lines[1], RED)))
        self.L(5, FadeOut(y), FadeIn(cnt, shift=UP * 0.2))


# ---------------------------------------------------------------- choosing, recap
class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which tool, when?")
        items = bullets(["odd behaviour, no source: strace -f -e trace=... -Z",
                         "too slow, too many calls: strace -c, then ltrace -c",
                         "must not slow down: strace -f --seccomp-bpf, or bpftrace (root)",
                         "whole system or the kernel itself: ftrace or bpftrace (root)",
                         "never trust timings taken under ptrace"], BLUE)
        items[-1][0].set_stroke(RED)
        fit(items)
        self.add(t)
        self.L(0, 0.4)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = bullets(["ltrace: library calls · strace: syscalls · ftrace, eBPF: the kernel",
                         "strace -c: 3202 one-byte reads; stdio cut them to 3",
                         "ptrace stops: ~100x here (strace), ~1000x (ltrace)",
                         "-f --seccomp-bpf: stops only on traced calls, native speed",
                         "ftrace patches nops; bpftrace compiles verified BPF; both need root"], BLUE)
        nxt = chip("next: tools05, fuzzing with libFuzzer", GREEN, 22)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
