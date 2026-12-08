"""arch04 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, kernel 6.8, 2 vCPU Xeon E5-2680 v4, gcc 13.3). Kernel excerpts are from
the v6.8 source (core.c, fair.c). The EEVDF timeline is a simplified hand model."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, Triangle, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, 2 vCPU, gcc 13.3)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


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
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE & OS  ·  04", 20, BLUE, weight="BOLD")
        big = T("How Linux schedules threads", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("arch03: virtual memory", DIM, 20).next_to(bar, DOWN, buff=0.35)
        cpus = VGroup(*[box(f"CPU {i}", 1.8, 0.8, GREEN, size=22) for i in (0, 1)]).arrange(RIGHT, buff=0.4)
        thr = VGroup(*[chip(f"T{i}", PURPLE, 18) for i in range(1, 11)]).arrange(RIGHT, buff=0.12)
        row = VGroup(cpus, thr).arrange(RIGHT, buff=0.6).next_to(prev, DOWN, buff=0.4)
        topics = VGroup(*[chip(s, YELLOW, 20) for s in (
            "classes + policies", "nice -> weights", "CFS -> EEVDF", "measured")]).arrange(RIGHT, buff=0.25)
        topics.next_to(row, DOWN, buff=0.35)
        env = T("small VPS  ·  2 vCPU  ·  Linux 6.8  ·  all output is real  ·  timings are noisy", 20, GREEN)
        env.next_to(topics, DOWN, buff=0.3)
        fit(VGroup(card, bar, prev, row, topics, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(cpus, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=LEFT * 0.2) for c in thr], lag_ratio=0.15, run_time=2.0))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=2.0))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- tasks
SCHED_OUT = ["$ sh -c 'cat /proc/$$/sched' | grep -E '...'   # 8 of ~30 fields",
             "sh (258914, #threads: 1)",
             "se.vruntime                 :      75685598.001070",
             "se.sum_exec_runtime         :             0.940292",
             "nr_switches                 :                    2",
             "nr_voluntary_switches       :                    2",
             "nr_involuntary_switches     :                    0",
             "se.load.weight              :               112640",
             "policy                      :                    0",
             "prio                        :                  130"]


class Tasks(Sec):
    SID = "tasks"

    def body(self):
        t = title("What Linux schedules: threads")
        proc = box("", 9.0, 2.6, BLUE)
        pl = T("one process: one address space", 22, BLUE).next_to(proc[0].get_top(), DOWN, buff=0.2)
        ths = VGroup(*[box(f"thread {i}", 2.4, 1.1, PURPLE, size=22, sub="task_struct") for i in (1, 2, 3)])
        ths.arrange(RIGHT, buff=0.4).move_to(proc).shift(DOWN * 0.3)
        diag = VGroup(proc, pl, ths)
        fit(diag)
        tm = term(SCHED_OUT, 18, head=ENV + "  (spacing trimmed)")
        fit(tm)
        self.add(t)
        self.L(0, FadeIn(proc), FadeIn(pl), LaggedStart(*[FadeIn(x) for x in ths], lag_ratio=0.3, run_time=1.2))
        self.L(1, LaggedStart(*[Indicate(x[1][1], color=YELLOW) for x in ths], lag_ratio=0.3, run_time=1.5))
        b = hl(tm.lines[2])
        self.L(2, [FadeOut(diag), FadeIn(tm)], Create(b))
        self.L(3, swap(b, hl(VGroup(*tm.lines[3:7]), GREEN)))
        q = chip("prio 130? weight 112640?  (later)", YELLOW, 20)
        q.next_to(tm, DOWN, buff=0.15).align_to(tm, RIGHT)
        if q.get_bottom()[1] < BOT:
            q.next_to(tm.lines[8], RIGHT, buff=0.5)
        self.L(4, swap(b, VGroup(hl(tm.lines[7], YELLOW), hl(VGroup(*tm.lines[8:10]), YELLOW))), FadeIn(q))


# ---------------------------------------------------------------- states
class States(Sec):
    SID = "states"

    def body(self):
        t = title("Running, runnable, sleeping")
        heads = VGroup(T("running", 26, GREEN, weight="BOLD"), T("runnable", 26, YELLOW, weight="BOLD"),
                       T("sleeping", 26, BLUE, weight="BOLD"))
        cpu = box("CPU 0", 2.2, 1.0, GREEN, size=22, sub="running: A")
        rq = VGroup(*[chip(x, YELLOW, 20) for x in "BCD"]).arrange(RIGHT, buff=0.15)
        rql = T("run queue (one per CPU)", 18, DIM).next_to(rq, DOWN, buff=0.15)
        rqg = VGroup(rq, rql)
        sl = VGroup(*[chip(s, BLUE, 18) for s in ("E: timer", "F: disk read", "G: lock", "H: pipe")]).arrange(DOWN, buff=0.12)
        cols = VGroup(VGroup(heads[0], cpu).arrange(DOWN, buff=0.4),
                      VGroup(heads[1], rqg).arrange(DOWN, buff=0.4),
                      VGroup(heads[2], sl).arrange(DOWN, buff=0.4)).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        qs = VGroup(*[chip(s, PURPLE, 20) for s in ("who runs next?", "for how long?", "on which CPU?")]).arrange(RIGHT, buff=0.3)
        qs.next_to(cols, DOWN, buff=0.5)
        fit(VGroup(cols, qs))
        self.add(t)
        self.L(0, FadeIn(heads))
        self.L(1, FadeIn(cpu, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(x, shift=LEFT * 0.2) for x in rq], lag_ratio=0.3, run_time=1.2), FadeIn(rql))
        self.L(3, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in sl], lag_ratio=0.3, run_time=1.5))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in qs], lag_ratio=0.5, run_time=2.0))


# ---------------------------------------------------------------- classes
class Classes(Sec):
    SID = "classes"

    def body(self):
        t = title("Scheduling classes")
        rows = [("deadline class", "SCHED_DEADLINE: runtime, deadline, period", RED),
                ("real-time class", "SCHED_FIFO, SCHED_RR: static priority 1..99", YELLOW),
                ("fair class", "SCHED_OTHER (default), SCHED_BATCH, SCHED_IDLE", GREEN)]
        bxs = VGroup(*[box(n, 8.2, 1.0, c, size=26, sub=d, subsize=18) for n, d, c in rows]).arrange(DOWN, buff=0.3)
        order = VGroup(T("picked\nfirst", 20, DIM), Line(UP * 1.3, DOWN * 1.3, color=DIM, stroke_width=4).add_tip(),
                       T("picked\nlast", 20, DIM)).arrange(DOWN, buff=0.15)
        order.next_to(bxs, LEFT, buff=0.5)
        rt = chip("RT tasks: at most 950000 us of every 1000000 us  (sched_rt_runtime_us)", PURPLE, 20)
        rt.next_to(bxs, DOWN, buff=0.35)
        fit(VGroup(order, bxs, rt))
        self.add(t)
        self.L(0, FadeIn(order))
        self.L(1, FadeIn(bxs[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(bxs[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(bxs[2], shift=RIGHT * 0.2))
        self.L(4, Indicate(order, color=YELLOW), Indicate(bxs[1], color=YELLOW))
        self.L(5, FadeIn(rt, shift=UP * 0.2))


# ---------------------------------------------------------------- policy
POL_OUT = ["$ gcc -O2 -Wall policy.c -o policy && ./policy",
           "at start:             SCHED_OTHER nice 10  CPUs 0 1  on CPU 1",
           "after setaffinity(1): SCHED_OTHER nice 10  CPUs 1  on CPU 1",
           "RLIMIT_RTPRIO = 0",
           "sched_setscheduler(SCHED_FIFO, 10): Operation not permitted",
           "after SCHED_BATCH:    SCHED_BATCH nice 10  CPUs 1  on CPU 1",
           "after SCHED_IDLE:     SCHED_IDLE  nice 10  CPUs 1  on CPU 1",
           "back to SCHED_OTHER: Operation not permitted",
           "lower our nice by 1: Permission denied"]


class Policy(Sec):
    SID = "policy"

    def body(self):
        t = title("chrt and taskset are system calls")
        m = VGroup(chip("taskset -c 1   =  sched_setaffinity()", BLUE, 20),
                   chip("chrt -f 10   =  sched_setscheduler(SCHED_FIFO)", BLUE, 20)).arrange(RIGHT, buff=0.3)
        tm = term(POL_OUT, 19, head=ENV)
        nt = chip("unprivileged: only downwards", YELLOW, 22)
        g = VGroup(m, tm, nt).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(m, shift=UP * 0.2), FadeIn(tm))
        b = hl(tm.lines[1])
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 3), swap(b, hl(tm.lines[2], BLUE)))
        self.L(3, show(tm, 3, 5), swap(b, hl(VGroup(*tm.lines[3:5]), RED)))
        self.L(4, show(tm, 5, 7), swap(b, hl(VGroup(*tm.lines[5:7]), GREEN)))
        self.L(5, show(tm, 7, 9), swap(b, hl(VGroup(*tm.lines[7:9]), RED)))
        self.L(6, FadeOut(b), FadeIn(nt, shift=UP * 0.2))


# ---------------------------------------------------------------- fair idea
class FairIdea(Sec):
    SID = "fair_idea"

    def body(self):
        t = title("The fair class: an ideal")
        sub = T("SCHED_OTHER  ·  SCHED_BATCH  ·  SCHED_IDLE", 22, DIM)
        ideal = VGroup(*[box(n, 2.4, 0.8, PURPLE, size=22, sub="1/4 of the CPU", subsize=14) for n in "ABCD"]).arrange(RIGHT, buff=0)
        il = T("ideal: n tasks, each a 1/n-speed CPU", 20, PURPLE).next_to(ideal, UP, buff=0.15)
        vals = [("A", 5.0), ("B", 3.0), ("C", 6.0), ("D", 4.0)]
        bars = VGroup()
        for n, v in vals:
            r = Rectangle(width=v * 1.2, height=0.45, color=BLUE, fill_color=BLUE, fill_opacity=0.5)
            bars.add(VGroup(T(n, 22, FG, mono=True), r).arrange(RIGHT, buff=0.25))
        bars.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        bl = T("vruntime: grows while running, frozen while waiting", 20, BLUE).next_to(bars, UP, buff=0.15)
        g = VGroup(sub, VGroup(il, ideal), VGroup(bl, bars)).arrange(DOWN, buff=0.45)
        fit(g)
        pick = chip("smallest vruntime = most behind: run it next", GREEN, 20).next_to(bars, RIGHT, buff=0.4)
        if pick.get_right()[0] > 6.9:
            pick.shift(LEFT * (pick.get_right()[0] - 6.9))
        pick.align_to(bars[1], DOWN)
        self.add(t)
        self.L(0, FadeIn(sub))
        self.L(1, FadeIn(il), LaggedStart(*[FadeIn(x) for x in ideal], lag_ratio=0.3, run_time=1.5))
        self.L(2, FadeIn(bl), LaggedStart(*[GrowFromEdge(x, LEFT) for x in bars], lag_ratio=0.3, run_time=1.5))
        self.L(3, bars[1][1].animate.set_color(GREEN), FadeIn(pick, shift=LEFT * 0.2))


# ---------------------------------------------------------------- weights
WT_SRC = ["const int sched_prio_to_weight[40] = {",
          " /* -20 */  88761,  71755,  56483,  46273,  36291,",
          " /* -15 */  29154,  23254,  18705,  14949,  11916,",
          " /* -10 */   9548,   7620,   6100,   4904,   3906,",
          " /*  -5 */   3121,   2501,   1991,   1586,   1277,",
          " /*   0 */   1024,    820,    655,    526,    423,",
          " /*   5 */    335,    272,    215,    172,    137,",
          " /*  10 */    110,     87,     70,     56,     45,",
          " /*  15 */     36,     29,     23,     18,     15,",
          "};"]


class Weights(Sec):
    SID = "weights"

    def body(self):
        t = title("Nice values become weights")
        n = chip("nice -20 (most CPU)  ...  0 (default)  ...  19 (least CPU)", BLUE, 20)
        c = code(WT_SRC, 19, head="kernel/sched/core.c (v6.8, comment omitted)")
        f1 = T("share = weight / sum of runnable weights on the CPU", 22, YELLOW)
        f2 = T("vruntime += real runtime x 1024 / weight", 22, GREEN, mono=True)
        g = VGroup(n, c, f1, f2).arrange(DOWN, buff=0.22)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(n, shift=UP * 0.2))
        self.L(1, FadeIn(c, shift=UP * 0.2))
        b = VGroup(hl(c.lines[5]), hl(c.lines[6]), hl(c.lines[7]), hl(c.lines[8]), hl(c.lines[1]))
        self.L(2, LaggedStart(*[Create(x) for x in b], lag_ratio=0.4, run_time=3.0))
        self.L(3, FadeOut(b), FadeIn(f1, shift=UP * 0.2))
        self.L(4, FadeIn(f2, shift=UP * 0.2))


# ---------------------------------------------------------------- cfs
class Cfs(Sec):
    SID = "cfs"

    def body(self):
        t = title("2007 to 2023: CFS")
        c0 = chip("Linux 2.6.23: the Completely Fair Scheduler", BLUE, 22)
        pos = {40: (0, 1.0), 25: (-2.2, 0), 60: (2.2, 0), 12: (-3.3, -1.0), 31: (-1.1, -1.0),
               52: (1.1, -1.0), 75: (3.3, -1.0)}
        edges = [(40, 25), (40, 60), (25, 12), (25, 31), (60, 52), (60, 75)]
        nodes = {}
        for v, (x, y) in pos.items():
            cc = Circle(radius=0.36, color=DIM, fill_color=PANEL, fill_opacity=1, stroke_width=3).move_to([x, y, 0])
            nodes[v] = VGroup(cc, T(str(v), 22, FG, mono=True).move_to(cc))
        lines = VGroup(*[Line(nodes[a][0].get_center(), nodes[b][0].get_center(), color=DIM, stroke_width=3)
                         for a, b in edges])
        tree = VGroup(lines, *nodes.values())
        tl = T("red-black tree of runnable tasks, keyed by vruntime", 20, DIM).next_to(tree, UP, buff=0.2)
        h = VGroup(*[chip(s, RED, 18) for s in ("min granularity", "wakeup granularity", "sleeper bonus")]).arrange(RIGHT, buff=0.25)
        no = chip("only shares: no way to ask for 'soon, but briefly'", RED, 20)
        ee = chip("Linux 6.6 (2023): EEVDF picks instead. Still in fair.c", GREEN, 22)
        g = VGroup(c0, VGroup(tl, tree), no, h, ee).arrange(DOWN, buff=0.28)
        fit(g)
        for ln in lines:
            ln.set_z_index(-1)
        pick = T("pick leftmost", 20, GREEN).next_to(nodes[12], DOWN, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(c0, shift=UP * 0.2))
        self.L(1, FadeIn(tl), Create(lines, run_time=1.0), LaggedStart(*[FadeIn(v) for v in nodes.values()], lag_ratio=0.15, run_time=1.5),
               [nodes[12][0].animate.set_stroke(GREEN), FadeIn(pick)])
        self.L(2, FadeIn(no, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in h], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(ee, shift=UP * 0.2))


# ---------------------------------------------------------------- eevdf
EV_SRC = ["/* update_deadline(): EEVDF: vd_i = ve_i + r_i / w_i */",
          "se->deadline = se->vruntime + calc_delta_fair(se->slice, se);",
          "/* entity_before(): the tree is ordered by deadline */",
          "return (s64)(a->deadline - b->deadline) < 0;"]


class Eevdf(Sec):
    SID = "eevdf"

    def body(self):
        t = title("EEVDF")
        name = T("Earliest Eligible Virtual Deadline First  (a 1995 paper)", 26, FG)
        two = VGroup(chip("lag", YELLOW, 22), chip("virtual deadline", PURPLE, 22)).arrange(RIGHT, buff=0.5)
        r1 = T("lag = service the ideal CPU would have given - service received", 21, YELLOW)
        r2 = T("eligible: lag >= 0   (vruntime not ahead of the weighted average)", 21, GREEN)
        r3 = T("deadline = vruntime + slice x 1024 / weight", 21, PURPLE, mono=True)
        r4 = chip("pick: the eligible task with the earliest deadline", GREEN, 22)
        c = code(EV_SRC, 18, head="kernel/sched/fair.c (v6.8, two excerpts)")
        g = VGroup(name, two, r1, r2, r3, r4, c).arrange(DOWN, buff=0.2)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(name, shift=UP * 0.2))
        self.L(1, FadeIn(two, shift=UP * 0.2))
        self.L(2, FadeIn(r1, shift=UP * 0.2))
        self.L(3, FadeIn(r2, shift=UP * 0.2))
        self.L(4, FadeIn(r3, shift=UP * 0.2))
        self.L(5, FadeIn(r4, shift=UP * 0.2))
        self.L(6, FadeIn(c, shift=UP * 0.2), Create(hl(c.lines[3], PURPLE)))


# ---------------------------------------------------------------- eevdf example
class EevdfExample(Sec):
    SID = "eevdf_example"

    def body(self):
        t = title("EEVDF by hand: two tasks, one CPU")
        note = chip("simplified model, not a trace", DIM, 18)
        X0, SC = -5.0, 0.5          # x of vruntime 0, units per ms
        axis = Line([X0, 0, 0], [X0 + 21 * SC, 0, 0], color=DIM, stroke_width=3).add_tip()
        ticks = VGroup(*[VGroup(Line([X0 + v * SC, -0.08, 0], [X0 + v * SC, 0.08, 0], color=DIM),
                                T(str(v), 16, DIM).move_to([X0 + v * SC, -0.3, 0])) for v in range(0, 21, 3)])
        al = T("virtual time (ms)", 18, DIM).next_to(axis, RIGHT, buff=0.1).shift(DOWN * 0.3)
        ya, yb = 1.9, 1.0
        la = T("A  nice 0, w 1024", 20, BLUE).move_to([X0 - 0.2, ya, 0], aligned_edge=RIGHT)
        lb = T("B  nice 5, w 335", 20, YELLOW).move_to([X0 - 0.2, yb, 0], aligned_edge=RIGHT)

        def seg(v, d, y, col):
            dot = Circle(radius=0.1, color=col, fill_color=col, fill_opacity=1).move_to([X0 + v * SC, y, 0])
            bar = Line([X0 + v * SC, y, 0], [X0 + d * SC, y, 0], color=col, stroke_width=8)
            end = Line([X0 + d * SC, y - 0.2, 0], [X0 + d * SC, y + 0.2, 0], color=col, stroke_width=4)
            return VGroup(bar, dot, end)

        a0, b0 = seg(0, 3, ya, BLUE), seg(0, 9.17, yb, YELLOW)
        a1, b1 = seg(3, 6, ya, BLUE), seg(9.17, 18.34, yb, YELLOW)
        da = T("deadline 3", 16, BLUE).next_to(a0[2], UP, buff=0.08)
        db = T("deadline 9.2", 16, YELLOW).next_to(b0[2], UP, buff=0.08)
        da1 = T("deadline 6", 16, BLUE).next_to(a1[2], UP, buff=0.08)
        db1 = T("deadline 18.3", 16, YELLOW).next_to(b1[2], UP, buff=0.08)
        vx = X0 + 2.26 * SC
        vm = VGroup(Triangle(color=GREEN, fill_color=GREEN, fill_opacity=1).scale(0.12).rotate(3.14159).move_to([vx, 0.35, 0]),
                    T("V = 2.26 (weighted average)", 16, GREEN).move_to([vx, 0.35, 0]).shift(RIGHT * 1.9))
        run1 = chip("A runs 3 ms: earliest deadline", BLUE, 18)
        run2 = chip("A is ahead of V: not eligible. B runs 3 ms", YELLOW, 18)
        res = chip("A : B  =  3 slices : 1  =  1024 : 335  =  75% : 25%", GREEN, 22)
        bottom = VGroup(run1, res).arrange(DOWN, buff=0.2)
        diagram = VGroup(la, lb, axis, ticks, al, a0, b0, a1, b1, da, db, da1, db1, vm)
        g = VGroup(note, diagram, bottom).arrange(DOWN, buff=0.35)
        fit(g)
        run2.move_to(run1)
        self.add(t)
        self.L(0, FadeIn(note), Create(axis), FadeIn(ticks), FadeIn(al))
        self.L(1, FadeIn(la), FadeIn(lb))
        self.L(2, FadeIn(a0), FadeIn(b0), [FadeIn(da), FadeIn(db)])
        self.L(3, FadeIn(run1), [Transform(a0, a1), Transform(da, da1)])
        self.L(4, FadeIn(vm), [FadeOut(run1), FadeIn(run2)], [Transform(b0, b1), Transform(db, db1)])
        self.L(5, FadeIn(res, shift=UP * 0.2))


# ---------------------------------------------------------------- slice
SL_SRC = ["/*",
          " * Minimal preemption granularity for CPU-bound tasks:",
          " *",
          " * (default: 0.75 msec * (1 + ilog(ncpus)), units: nanoseconds)",
          " */",
          "unsigned int sysctl_sched_base_slice = 750000ULL;",
          "...",
          "unsigned int cpus = min_t(unsigned int, num_online_cpus(), 8);",
          "...",
          "    factor = 1 + ilog2(cpus);"]
SL_OUT = ["$ ./share 3 +0 +0",
          "nice 10        w 110  cpu 1600 ms  50.0% (predicted 50.0%)  preempted 796",
          "nice 10        w 110  cpu 1600 ms  50.0% (predicted 50.0%)  preempted 797"]


class Slice(Sec):
    SID = "slice"

    def body(self):
        t = title("How long is a slice?")
        c = code(SL_SRC, 19, head="kernel/sched/fair.c (v6.8, excerpts)")
        calc = T("2 CPUs: 0.75 x (1 + 1) = 1.5 ms      8 or more CPUs: 0.75 x 4 = 3 ms", 22, YELLOW)
        g1 = fit(VGroup(c, calc).arrange(DOWN, buff=0.3))
        tick = chip("CONFIG_HZ=1000: a timer tick every 1 ms", BLUE, 22)
        tm = term(SL_OUT, 19, head=ENV)
        res = chip("1600 ms / ~800 turns = about 2 ms per turn", GREEN, 22)
        res2 = T("1.5 ms slice, rounded up to the next tick (our reading, not a trace)", 20, DIM)
        g2 = fit(VGroup(tick, tm, res, res2).arrange(DOWN, buff=0.3))
        self.add(t)
        b = hl(c.lines[5])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[7:10]), YELLOW)))
        self.L(2, FadeIn(calc, shift=UP * 0.2))
        self.L(3, [FadeOut(g1), FadeOut(b)], FadeIn(tick, shift=UP * 0.2))
        self.L(4, FadeIn(tm, shift=UP * 0.2))
        self.L(5, FadeIn(res, shift=UP * 0.2), FadeIn(res2))


# ---------------------------------------------------------------- share code
SH_SRC = ["for (int i = 0; i < n; i++) {",
          "    pid[i] = fork();",
          "    if (pid[i] == 0) {",
          "        CPU_SET(0, &set);                       // everyone on CPU 0",
          "        sched_setaffinity(0, sizeof set, &set);",
          "        if (idle) sched_setscheduler(0, SCHED_IDLE, &p);",
          "        else setpriority(PRIO_PROCESS, 0, nice_of[i]);",
          "        while (!*go) ;                          // start together",
          "        for (;;) work[i * 8]++;                 // burn CPU",
          "    }",
          "}",
          "*go = 1;  sleep(secs);",
          'rt[i]  = proc_field(pid[i], "se.sum_exec_runtime");',
          'inv[i] = proc_field(pid[i], "nr_involuntary_switches");',
          "... 100.0 * w[i] / wsum ...   // predicted share"]


class ShareCode(Sec):
    SID = "share_code"

    def body(self):
        t = title("share.c: who gets how much CPU")
        c = fit(code(SH_SRC, 18, head="demo/share.c (simplified excerpt)"))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:5]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[5:7]), PURPLE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[7:9]), RED)))
        self.L(4, swap(b, hl(VGroup(*c.lines[11:14]), GREEN)))
        self.L(5, swap(b, hl(c.lines[14], YELLOW)))


# ---------------------------------------------------------------- share runs
SR_OUT = ["$ ./share 3 +0 +0",
          "nice 10        w 110  cpu 1600 ms  50.0% (predicted 50.0%)  preempted 796",
          "nice 10        w 110  cpu 1600 ms  50.0% (predicted 50.0%)  preempted 797",
          "$ ./share 3 +0 +1",
          "nice 10        w 110  cpu 1785 ms  55.8% (predicted 55.8%)  preempted 695",
          "nice 11        w  87  cpu 1412 ms  44.2% (predicted 44.2%)  preempted 694",
          "$ ./share 3 +0 +5",
          "nice 10        w 110  cpu 2412 ms  75.3% (predicted 75.3%)  preempted 408",
          "nice 15        w  36  cpu  791 ms  24.7% (predicted 24.7%)  preempted 396"]


class ShareRun(Sec):
    SID = "share_run"

    def body(self):
        t = title("Measured shares, all on CPU 0 for 3 s")
        tm = term(SR_OUT, 19, head=ENV)
        per = VGroup(chip("nice 15: 791 ms / 396 = 2.0 ms per turn", YELLOW, 20),
                     chip("nice 10: 2412 ms / 408 = 5.9 ms per turn", BLUE, 20)).arrange(RIGHT, buff=0.3)
        fit(VGroup(tm, per).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*tm.lines[1:3]), GREEN)
        self.L(0, FadeIn(tm), show(tm, 1, 3), Create(b))
        self.L(1, show(tm, 3, 6), swap(b, hl(VGroup(*tm.lines[4:6]), YELLOW)))
        self.L(2, Indicate(VGroup(*tm.lines[4:6]), color=YELLOW))
        self.L(3, show(tm, 6, 9), swap(b, hl(VGroup(*tm.lines[7:9]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*tm.lines[7:9]), PURPLE)))
        self.L(5, FadeOut(b), LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in per], lag_ratio=0.5, run_time=1.5))


SR2_OUT = ["$ ./share 3 +0 +0 +5",
           "nice 10        w 110  cpu 1373 ms  42.9% (predicted 43.0%)  preempted 687",
           "nice 10        w 110  cpu 1374 ms  43.0% (predicted 43.0%)  preempted 689",
           "nice 15        w  36  cpu  451 ms  14.1% (predicted 14.1%)  preempted 226",
           "$ ./share 3 +0 idle",
           "nice 10        w 110  cpu 3113 ms  97.3% (predicted 97.3%)  preempted  65",
           "SCHED_IDLE     w   3  cpu   86 ms   2.7% (predicted  2.7%)  preempted  45"]


class ShareRun2(Sec):
    SID = "share_run2"

    def body(self):
        t = title("Three tasks, and SCHED_IDLE")
        tm = term(SR2_OUT, 19, head=ENV)
        wi = chip("WEIGHT_IDLEPRIO = 3   (nice 19 = 15)", PURPLE, 20)
        idle = chip("idle = tiny weight, not 'only when idle'", YELLOW, 20)
        free = chip("nice matters only under contention", BLUE, 20)
        row = VGroup(wi, idle).arrange(RIGHT, buff=0.3)
        fit(VGroup(tm, row, free).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*tm.lines[1:4]), GREEN)
        self.L(0, FadeIn(tm), show(tm, 1, 4), Create(b))
        self.L(1, show(tm, 4, 7), swap(b, hl(tm.lines[6], PURPLE)), FadeIn(wi))
        self.L(2, Indicate(tm.lines[6], color=YELLOW), FadeIn(idle, shift=UP * 0.2))
        self.L(3, FadeOut(b), FadeIn(free, shift=UP * 0.2))


# ---------------------------------------------------------------- autogroup
class Autogroup(Sec):
    SID = "autogroup"

    def body(self):
        t = title("Decoding prio 130")
        tm = term(["$ sh -c 'cat /proc/$$/sched' | grep -E '...'   # 2 lines of it",
                   "se.load.weight              :               112640",
                   "prio                        :                  130"], 20, head=ENV + "  (spacing trimmed)")
        r1 = T("prio 120 = nice 0,  so  prio 130 = nice 10", 24, YELLOW)
        r1b = T("(the nightly job runs at nice 10)", 20, DIM)
        r2 = T("112640 = 110 x 1024   (nice 10 weight, fixed point)", 24, GREEN, mono=True)
        ag = term(["$ cat /proc/sys/kernel/sched_autogroup_enabled", "1",
                   "$ cat /proc/self/autogroup", "/autogroup-31432 nice 0"], 19, head=ENV)
        r3 = chip("autogroup: nice compares tasks within one session", PURPLE, 20)
        r4 = chip("our children: one session, so the table holds", GREEN, 20)
        g = VGroup(tm, VGroup(r1, r1b).arrange(DOWN, buff=0.1), r2, VGroup(ag, VGroup(r3, r4).arrange(DOWN, buff=0.2)).arrange(RIGHT, buff=0.4))
        g.arrange(DOWN, buff=0.3)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        self.L(1, FadeIn(r1), FadeIn(r1b))
        self.L(2, FadeIn(r2, shift=UP * 0.2))
        self.L(3, FadeIn(ag, shift=UP * 0.2), FadeIn(r3))
        self.L(4, FadeIn(r4, shift=UP * 0.2))


# ---------------------------------------------------------------- context switch
class Ctxsw(Sec):
    SID = "ctxsw"

    def body(self):
        t = title("A context switch")
        a = box("task A", 2.6, 1.1, BLUE, size=24, sub="registers, stack")
        cpu = box("CPU", 2.0, 1.1, GREEN, size=24)
        bb = box("task B", 2.6, 1.1, PURPLE, size=24, sub="registers, stack")
        row = VGroup(a, cpu, bb).arrange(RIGHT, buff=1.4)
        steps = VGroup(T("1. save A's registers", 22, FG), T("2. switch to B's kernel stack", 22, FG),
                       T("3. restore B's registers", 22, FG)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        mm = chip("other process? also switch page tables: load CR3", YELLOW, 20)
        kinds = VGroup(box("voluntary", 5.2, 1.0, GREEN, size=22, sub="task blocks: empty pipe, sleep, lock"),
                       box("involuntary", 5.2, 1.0, RED, size=22, sub="preempted while it still wanted the CPU")).arrange(RIGHT, buff=0.4)
        ind = chip("hidden cost: caches and TLB now hold the other task's data", PURPLE, 20)
        g = VGroup(row, steps, mm, kinds, ind).arrange(DOWN, buff=0.28)
        fit(g)
        a1 = arrow(a, cpu, color=BLUE)
        a2 = arrow(cpu, bb, color=PURPLE)
        self.add(t)
        self.L(0, FadeIn(row), GrowArrow(a1))
        self.L(1, LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in steps], lag_ratio=0.5, run_time=2.0), GrowArrow(a2))
        self.L(2, FadeIn(mm, shift=UP * 0.2))
        self.L(3, FadeIn(kinds[0], shift=UP * 0.2))
        self.L(4, FadeIn(kinds[1], shift=UP * 0.2))
        self.L(5, FadeIn(ind, shift=UP * 0.2))


# ---------------------------------------------------------------- ping-pong
PP_SRC = ["// parent, pinned to CPU 0                // child: CPU 0 (same) or CPU 1 (split)",
          "for (int i = 0; i < N; i++) {            for (int i = 0; i < N; i++) {",
          "    write(ab[1], &c, 1);                     read(ab[0], &c, 1);",
          "    read(ba[0], &c, 1);                      write(ba[1], &c, 1);",
          "}                                        }"]
PP_OUT = ["$ ./pingpong same",
          "same CPU : 200000 round trips in 1.931 s = 9.65 us per round trip",
          "           voluntary context switches: parent 162441, child 162164",
          "$ ./pingpong split",
          "two CPUs : 200000 round trips in 9.395 s = 46.97 us per round trip",
          "           voluntary context switches: parent 199563, child 199510"]


class Pingpong(Sec):
    SID = "pingpong"

    def body(self):
        t = title("Measuring a switch: pipe ping-pong")
        c = code(PP_SRC, 18, head="demo/pingpong.c (simplified: error checks removed, side by side)")
        tm = term(PP_OUT, 19, head=ENV)
        why = chip("cross-CPU: interrupt + wake an idle vCPU (our explanation)", YELLOW, 20)
        fit(VGroup(c, tm, why).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[2:4]), PURPLE)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(3, Indicate(tm.lines[1], color=GREEN))
        self.L(4, show(tm, 3, 5), swap(b, hl(tm.lines[4], RED)))
        self.L(5, FadeIn(why, shift=UP * 0.2))
        self.L(6, show(tm, 2, 3), show(tm, 5, 6), swap(b, VGroup(hl(tm.lines[2], BLUE), hl(tm.lines[5], BLUE))))


# ---------------------------------------------------------------- wakeup
WK_SRC = ["prctl(PR_SET_TIMERSLACK, 1);            // only with 'slack'",
          "for (int i = 0; i < 2000; i++) {",
          "    clock_gettime(CLOCK_MONOTONIC, &a);",
          "    clock_nanosleep(CLOCK_MONOTONIC, 0, &one_ms, 0);",
          "    clock_gettime(CLOCK_MONOTONIC, &b);",
          "    late[i] = ns(b) - ns(a) - 1000000;",
          "}"]
WK_OUT = ["$ ./wakeup 0; ./wakeup 0 slack; ./wakeup 4 slack; ./wakeup 4 +19 slack",
          "slack 50000 ns  0 hogs        late: median  93 us  p99 1194 us  max  3312 us",
          "slack     1 ns  0 hogs        late: median  43 us  p99  611 us  max  3427 us",
          "slack     1 ns  4 hogs        late: median  10 us  p99 1524 us  max  3765 us",
          "slack     1 ns  4 hogs niced  late: median   8 us  p99   50 us  max  1984 us"]


class Wakeup(Sec):
    SID = "wakeup"

    def body(self):
        t = title("Wakeup latency")
        c = code(WK_SRC, 18, head="demo/wakeup.c (simplified excerpt)")
        tm = term(WK_OUT, 18, head=ENV + "  (one command per line in run.sh)")
        noise = chip("tails vary run to run: the hypervisor schedules our vCPUs too", PURPLE, 20)
        fit(VGroup(c, tm, noise).arrange(DOWN, buff=0.28))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[2:6]))
        self.L(1, Create(b))
        self.L(2, show(tm, 1, 2), swap(b, hl(tm.lines[1], YELLOW)))
        self.L(3, show(tm, 2, 3), swap(b, VGroup(hl(c.lines[0], GREEN), hl(tm.lines[2], GREEN))))
        self.L(4, show(tm, 3, 4), swap(b, hl(tm.lines[3], BLUE)))
        self.L(5, show(tm, 4, 5), swap(b, hl(tm.lines[4], GREEN)))
        self.L(6, FadeOut(b), FadeIn(noise, shift=UP * 0.2))


# ---------------------------------------------------------------- smp
MG_OUT = ["$ ./migrate",
          "hog 0: cpu  2075 ms  migrations    5  involuntary switches   537",
          "hog 1: cpu  2103 ms  migrations    5  involuntary switches   504",
          "hog 2: cpu  1784 ms  migrations   13  involuntary switches   645"]


class Smp(Sec):
    SID = "smp"

    def body(self):
        t = title("Many CPUs: one run queue each")
        c0 = box("CPU 0", 2.2, 0.9, GREEN, size=22)
        c1 = box("CPU 1", 2.2, 0.9, GREEN, size=22)
        q0 = VGroup(*[chip(x, YELLOW, 18) for x in ("A", "B", "C")]).arrange(RIGHT, buff=0.12)
        q1 = T("(idle)", 20, DIM)
        r0 = VGroup(c0, q0).arrange(RIGHT, buff=0.4)
        r1 = VGroup(c1, q1).arrange(RIGHT, buff=0.4)
        rows = VGroup(r0, r1).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        lb = chip("load balancing: periodic, and when a CPU goes idle", BLUE, 20)
        tm = term(MG_OUT, 19, head=ENV)
        fit(VGroup(rows, lb, tm).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c0), FadeIn(c1), FadeIn(q0))
        self.L(1, FadeIn(q1), Indicate(q0, color=RED))
        moved = q0[2].copy().move_to(q1)
        self.L(2, FadeIn(lb), [FadeOut(q1), Transform(q0[2], moved)])
        b = hl(VGroup(*tm.lines[1:4]), GREEN)
        self.L(3, FadeIn(tm, shift=UP * 0.2), Create(b))
        self.L(4, Indicate(VGroup(*tm.lines[1:4]), color=YELLOW))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("tasks", "Linux schedules threads, per-CPU run queues", BLUE),
                ("classes", "deadline > real-time (FIFO, RR) > fair", RED),
                ("nice", "weights, x1.25 per step; shares matched to 0.1%", YELLOW),
                ("EEVDF", "earliest deadline among eligible tasks; 0.75 ms x factor", GREEN),
                ("switches", "~10 us same CPU, ~47 us across CPUs (this VPS)", PURPLE)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.4, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  arch05: how a Linux system boots", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(g[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
