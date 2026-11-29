"""arch01 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, gcc 13.3, 2 vCPU Xeon E5-2680 v4). objdump tabs are
expanded to spaces; shortened output says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3, Xeon E5-2680 v4)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, then place it
    under the title, centred."""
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


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def clamp_right(m, xmax=6.9):
    if m.get_right()[0] > xmax:
        m.shift(LEFT * (m.get_right()[0] - xmax))
    return m


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  01", 20, BLUE, weight="BOLD")
        big = T("How a CPU runs your code", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.0)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        seq = VGroup(*[chip(s, DIM, 20) for s in ("mov", "cmp", "jle", "add", "add", "cmp", "jne")])
        seq.arrange(RIGHT, buff=0.2).move_to(UP * 0.0)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT),
               LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in seq], lag_ratio=0.25, run_time=1.6))
        note = T("really: dozens in flight at once, often out of order", 24, YELLOW).next_to(seq, DOWN, buff=0.35)
        self.L(1, [s[0].animate.set_stroke(YELLOW) for s in seq], FadeIn(note, shift=UP * 0.2))
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "fetch / decode / execute", "pipelines", "out-of-order", "branch prediction")]).arrange(RIGHT, buff=0.25)
        topics.move_to(seq)
        self.L(2, [FadeOut(seq), FadeOut(note)],
               LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.4))
        six = chip("same loop, same data, unsorted: ~6x slower", RED, 22).next_to(topics, DOWN, buff=0.45)
        self.L(3, FadeIn(six, shift=UP * 0.2), Indicate(topics[3], color=YELLOW))
        env = T("measured on a small VPS  ·  Ubuntu 24.04  ·  gcc 13.3  ·  all output is real", 20, GREEN)
        env.next_to(six, DOWN, buff=0.45)
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- machine
LSCPU = ["$ lscpu | grep -E 'Model name|^CPU\\(s\\)|L1d|L1i|L2|L3'",
         "CPU(s):                               2",
         "Model name:                           Intel(R) Xeon(R) CPU E5-2680 v4 @ 2.40GHz",
         "L1d cache:                            64 KiB (2 instances)",
         "L1i cache:                            64 KiB (2 instances)",
         "L2 cache:                             8 MiB (2 instances)",
         "L3 cache:                             16 MiB (1 instance)"]


class Machine(Sec):
    SID = "machine"

    def body(self):
        t = title("The machine we measure on")
        tm = term(LSCPU, 20, head=ENV)
        notes = VGroup(chip("Broadwell (Intel, 2016)", BLUE, 22),
                       chip("2 vCPUs, each with its own L1i + L1d", PURPLE, 22),
                       chip("virtual machine: shared hardware, real clock unknown", YELLOW, 22),
                       chip("trust ratios, not absolute times", GREEN, 22))
        notes.arrange(DOWN, buff=0.2)
        fit(VGroup(tm, notes).arrange(DOWN, buff=0.4), t)
        self.add(t)
        b = hl(tm.lines[2])
        self.L(0, FadeIn(tm, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(notes[0], shift=UP * 0.2))
        self.L(2, swap(b, VGroup(hl(tm.lines[1], PURPLE), hl(VGroup(*tm.lines[3:7]), PURPLE))),
               FadeIn(notes[1], shift=UP * 0.2))
        self.L(3, FadeOut(b), FadeIn(notes[2], shift=UP * 0.2))
        self.L(4, FadeIn(notes[3], shift=UP * 0.2))


# ---------------------------------------------------------------- fetch decode execute
class FDE(Sec):
    SID = "fde"

    def body(self):
        t = title("The basic loop: fetch, decode, execute")
        self.add(t)
        names = [("fetch", "read bytes at rip", BLUE), ("decode", "what operation?", PURPLE),
                 ("execute", "ALU, load unit, ...", YELLOW), ("write back", "register / memory", GREEN)]
        st = VGroup(*[box(n, 2.6, 1.2, c, size=26, sub=s, subsize=16) for n, s, c in names]).arrange(RIGHT, buff=0.7)
        st.move_to(UP * 0.4)
        arrs = VGroup(*[arrow(st[i], st[i + 1]) for i in range(3)])
        pc = box("rip = 0x1158", 2.6, 0.7, BLUE, size=20).next_to(st[0], UP, buff=0.6)
        pcl = T("program counter (x86-64: rip)", 18, DIM).next_to(pc, RIGHT, buff=0.3)
        pca = arrow(pc, st[0], how="down")
        self.L(0, LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in st], lag_ratio=0.2, run_time=1.2),
               LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.2, run_time=0.8))
        self.L(1, [FadeIn(pc), FadeIn(pcl), GrowArrow(pca)], Indicate(st[0], color=BLUE))
        self.L(2, Indicate(st[1], color=PURPLE))
        self.L(3, Indicate(st[2], color=YELLOW))
        self.L(4, Indicate(st[3], color=GREEN))
        y = st.get_bottom()[1] - 0.6
        back = VGroup(Line(st[3].get_bottom(), [st[3].get_x(), y, 0], color=DIM, stroke_width=4),
                      Line([st[3].get_x(), y, 0], [st[0].get_x(), y, 0], color=DIM, stroke_width=4),
                      Arrow([st[0].get_x(), y, 0], st[0].get_bottom(), buff=0, color=DIM, stroke_width=4))
        bl = T("rip = next instruction, or a jump target", 20, FG).next_to(back[1], DOWN, buff=0.2)
        self.L(5, Create(back, run_time=1.2), FadeIn(bl, shift=UP * 0.2))


# ---------------------------------------------------------------- instruction bytes
OBJ_JUMP = ["$ objdump -d --no-addresses --disassemble=sum_big branch_jump     # shortened",
            "f3 0f 1e fa             endbr64",
            "85 f6                   test   %esi,%esi",
            "7e 28                   jle    <sum_big+0x30>",
            "48 63 f6                movslq %esi,%rsi",
            "31 d2                   xor    %edx,%edx",
            "48 8d 0c b7             lea    (%rdi,%rsi,4),%rcx",
            "0f 1f 80 00 00 00 00    nopl   0x0(%rax)",
            "48 63 07                movslq (%rdi),%rax",
            "83 f8 7f                cmp    $0x7f,%eax",
            "7e 03                   jle    <sum_big+0x23>",
            "48 01 c2                add    %rax,%rdx",
            "48 83 c7 04             add    $0x4,%rdi",
            "48 39 f9                cmp    %rdi,%rcx",
            "75 ec                   jne    <sum_big+0x18>",
            "48 89 d0                mov    %rdx,%rax",
            "c3                      ret"]


class Bytes(Sec):
    SID = "bytes"

    def body(self):
        t = title("What the CPU fetches: bytes")
        tm = term(OBJ_JUMP, 18, head=ENV + "  (tabs expanded)")
        side = VGroup(chip("x86: 1 to 15 bytes", RED, 20), chip("Arm64: always 4 bytes", GREEN, 20),
                      box("x86 instruction", 2.8, 0.6, BLUE, size=18), box("micro-ops", 2.8, 0.6, PURPLE, size=18),
                      box("micro-op cache", 2.8, 0.6, YELLOW, size=18)).arrange(DOWN, buff=0.3)
        g = VGroup(tm, side).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g, t)
        ua = VGroup(arrow(side[2], side[3], how="down"), arrow(side[3], side[4], how="down"))
        self.add(t)
        b = hl(VGroup(*tm.lines[8:15]))
        self.L(0, FadeIn(tm, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, VGroup(hl(VGroup(*tm.lines[8:15]), DIM))))
        self.L(2, swap(b, VGroup(hl(tm.lines[9], YELLOW), hl(tm.lines[10], YELLOW), hl(tm.lines[7], YELLOW))))
        self.L(3, FadeIn(side[0], shift=LEFT * 0.2))
        self.L(4, FadeIn(side[1], shift=LEFT * 0.2))
        self.L(5, FadeOut(b), LaggedStart(FadeIn(side[2]), GrowArrow(ua[0]), FadeIn(side[3]), GrowArrow(ua[1]),
                                          FadeIn(side[4]), lag_ratio=0.3, run_time=1.6))


# ---------------------------------------------------------------- pipeline
SCOL = {"F": BLUE, "D": PURPLE, "E": YELLOW, "W": GREEN}


def stage_grid(starts, ncols=8, cw=0.95, ch=0.55):
    """Rows of F D E W cells, row i starting at column starts[i]."""
    rows = VGroup()
    for i, s in enumerate(starts):
        r = VGroup()
        for j, ch_ in enumerate("FDEW"):
            rect = Rectangle(width=cw, height=ch, color=SCOL[ch_], fill_color=PANEL, fill_opacity=1, stroke_width=2)
            rect.move_to(RIGHT * (s + j) * cw + DOWN * i * (ch + 0.12))
            r.add(VGroup(rect, T(ch_, 20, SCOL[ch_]).move_to(rect)))
        lab = T(f"instr {i + 1}", 18, DIM).move_to(LEFT * 1.3 * cw + DOWN * i * (ch + 0.12))
        rows.add(VGroup(lab, r))
    heads = VGroup(*[T(str(c + 1), 16, DIM).move_to(RIGHT * c * cw + UP * (ch + 0.05)) for c in range(ncols)])
    cyc = T("cycle", 16, DIM).next_to(heads, LEFT, buff=0.35)
    return VGroup(VGroup(cyc, heads), rows)


class Pipeline(Sec):
    SID = "pipeline"

    def body(self):
        t = title("Pipelining: an assembly line")
        self.add(t)
        seq = stage_grid([0, 4], ncols=8)
        seql = T("one at a time: each unit idle 3 cycles out of 4", 22, RED)
        VGroup(seq, seql).arrange(DOWN, buff=0.4).next_to(t, DOWN, buff=0.5)
        self.L(0, FadeIn(seq), FadeIn(seql, shift=UP * 0.2))
        pip = stage_grid([0, 1, 2, 3, 4], ncols=8, ch=0.48)
        pl = T("assembly line: every stage busy on a different instruction", 22, GREEN)
        n1 = chip("latency: 4 cycles each   ·   throughput: 1 per cycle", BLUE, 22)
        n2 = chip("Broadwell: often described as ~14-19 stages (not documented in detail)", PURPLE, 20)
        fit(VGroup(pip, pl, n1, n2).arrange(DOWN, buff=0.25), t)
        self.L(1, [FadeOut(seq), FadeOut(seql)], FadeIn(pip[0]))
        self.L(2, LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in pip[1][:3]], lag_ratio=0.3, run_time=1.4))
        col = pip[0][1][3]
        rows = pip[1]
        colbox = Rectangle(width=rows[0][1][0][0].width * 1.12, height=rows.height + 0.1, color=YELLOW, stroke_width=3)
        colbox.move_to([col.get_x(), rows.get_y(), 0])
        self.L(3, LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in pip[1][3:]], lag_ratio=0.3, run_time=0.8),
               Create(colbox), FadeIn(pl, shift=UP * 0.2))
        self.L(4, FadeIn(n1, shift=UP * 0.2))
        self.L(5, FadeIn(n2, shift=UP * 0.2))


# ---------------------------------------------------------------- hazards
class Hazards(Sec):
    SID = "hazards"

    def body(self):
        t = title("What stalls a pipeline")
        self.add(t)
        self.L(0, 0.3)
        d = code(["addsd  (%rdi),%xmm0     # s += a[i]",
                  "addsd  8(%rdi),%xmm0    # s += a[i+1]: needs the new s"], 20,
                 head="data dependency  (example, hand-written)")
        c = code(["cmp    $0x7f,%eax",
                  "jle    skip             # next address? unknown until cmp runs",
                  "add    %rax,%rdx"], 20, head="control dependency  (example, hand-written)")
        fr = box("fetch", 2.0, 0.8, BLUE, size=22)
        ex = box("execute", 2.0, 0.8, YELLOW, size=22)
        VGroup(fr, ex).arrange(RIGHT, buff=5.0)
        gap = T("many cycles apart", 20, DIM)
        opts = VGroup(chip("stop and wait", RED, 22), chip("or guess", GREEN, 22)).arrange(RIGHT, buff=0.6)
        allg = VGroup(d, c, VGroup(fr, ex), opts).arrange(DOWN, buff=0.35)
        fit(allg, t)
        line = Line(fr.get_right(), ex.get_left(), color=DIM, stroke_width=3)
        gap.next_to(line, UP, buff=0.1)
        self.L(1, FadeIn(d, shift=UP * 0.2))
        b = hl(d.lines[1], RED)
        self.L(2, Create(b))
        self.L(3, FadeIn(c, shift=UP * 0.2), swap(b, hl(c.lines[1], RED)))
        self.L(4, FadeOut(b), [FadeIn(fr), FadeIn(ex), Create(line), FadeIn(gap)])
        self.L(5, LaggedStart(*[FadeIn(o, shift=UP * 0.2) for o in opts], lag_ratio=0.4, run_time=1.0))


# ---------------------------------------------------------------- out of order
class OOO(Sec):
    SID = "ooo"

    def body(self):
        t = title("Superscalar and out of order")
        self.add(t)
        fe = box("front end", 2.6, 1.0, BLUE, size=22, sub="fetch + decode")
        sch = box("scheduler", 2.6, 1.0, PURPLE, size=22, sub="waits for inputs")
        rob = box("reorder buffer", 2.9, 1.0, GREEN, size=22, sub="~200 entries")
        top = VGroup(fe, sch, rob).arrange(RIGHT, buff=1.2).next_to(t, DOWN, buff=0.6)
        a1, a2 = arrow(fe, sch), arrow(sch, rob)
        ports = VGroup(*[box(f"port {i}", 1.3, 0.6, YELLOW, size=18) for i in range(8)]).arrange(RIGHT, buff=0.18)
        ports.next_to(top, DOWN, buff=1.0)
        pl = T("Broadwell: 8 execution ports (integer ALUs, loads, stores, floating point)", 20, DIM)
        pl.next_to(ports, DOWN, buff=0.2)
        pa = arrow(sch, ports, how="down")
        self.L(0, FadeIn(fe), GrowArrow(a1), FadeIn(sch))
        self.L(1, GrowArrow(pa), LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in ports], lag_ratio=0.1, run_time=1.2),
               FadeIn(pl))
        n1 = chip("each micro-op runs when its inputs are ready", PURPLE, 20).next_to(pl, DOWN, buff=0.3)
        self.L(2, Indicate(sch, color=PURPLE), FadeIn(n1, shift=UP * 0.2))
        self.L(3, GrowArrow(a2), FadeIn(rob))
        n2 = chip("retire in program order", GREEN, 20).next_to(n1, DOWN, buff=0.2)
        self.L(4, Indicate(rob, color=GREEN), FadeIn(n2, shift=UP * 0.2))
        n3 = chip("sequential from outside, parallel inside", YELLOW, 22).move_to(n2)
        self.L(5, [FadeOut(n2), FadeIn(n3)])


# ---------------------------------------------------------------- ILP code
ILP_SRC = ["#define N 4096                 // 32 KiB of doubles",
           "double sum1(const double *a, int n) {",
           "    double s = 0;",
           "    for (int i = 0; i < n; i++)",
           "        s += a[i];             // every add waits for the previous one",
           "    return s;",
           "}",
           "double sum4(const double *a, int n) {",
           "    double s0 = 0, s1 = 0, s2 = 0, s3 = 0;",
           "    for (int i = 0; i < n; i += 4) {",
           "        s0 += a[i];            // four chains that do not depend on each other",
           "        s1 += a[i + 1];",
           "        s2 += a[i + 2];",
           "        s3 += a[i + 3];",
           "    }",
           "    return (s0 + s1) + (s2 + s3);",
           "}"]


class ILPCode(Sec):
    SID = "ilp_code"

    def body(self):
        t = title("Dependency chains")
        c = code(ILP_SRC, 18, head="demo/ilp.c (excerpt, attributes and comments trimmed)")
        cmd = term(["$ gcc -O2 -fno-tree-vectorize -o ilp ilp.c"], 18, head=ENV)
        g = VGroup(c, cmd).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:7]), RED)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[7:17]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[10:14]), GREEN)))
        self.L(4, FadeOut(b), FadeIn(cmd, shift=UP * 0.2))
        n = chip("no -ffast-math: FP adds keep their order", YELLOW, 20)
        n.next_to(cmd, RIGHT, buff=0.4)
        clamp_right(n)
        self.L(5, FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- ILP run
ILP_OUT = ["$ ./ilp",
           "1 chain : 0.544 s  1.33 ns per add  (result 921000000)",
           "4 chains: 0.177 s  0.43 ns per add  (result 921000000)",
           "$ ./ilp",
           "1 chain : 0.508 s  1.24 ns per add  (result 921000000)",
           "4 chains: 0.156 s  0.38 ns per add  (result 921000000)"]
ILP_VEC = ["$ gcc -O2 -o ilp_vec ilp.c",
           "$ ./ilp_vec",
           "1 chain : 0.478 s  1.17 ns per add  (result 921000000)",
           "4 chains: 0.132 s  0.32 ns per add  (result 921000000)",
           "$ objdump -d --no-addresses --disassemble=sum4 ilp_vec | grep -E 'addpd'",
           "66 0f 58 d3             addpd  %xmm3,%xmm2",
           "66 0f 58 cc             addpd  %xmm4,%xmm1"]


class ILPRun(Sec):
    SID = "ilp_run"

    def body(self):
        t = title("One chain vs four, measured")
        a = term(ILP_OUT, 20, head=ENV + "  (100000 calls each)")
        v = term(ILP_VEC, 20, head=ENV)
        g = VGroup(a, v).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        b = VGroup(hl(a.lines[1], RED), hl(a.lines[4], RED))
        self.L(1, Create(b))
        m1 = chip("1.24 ns x 2.4 GHz  =  ~3 cycles  =  add latency", RED, 22).move_to(v).align_to(v, UP)
        self.L(2, FadeIn(m1, shift=UP * 0.2))
        self.L(3, swap(b, VGroup(hl(a.lines[2], GREEN), hl(a.lines[5], GREEN))))
        m2 = chip("~1 add per cycle: throughput, latency hidden", GREEN, 22).next_to(m1, DOWN, buff=0.25)
        self.L(4, FadeIn(m2, shift=UP * 0.2))
        self.L(5, [FadeOut(m1), FadeOut(m2), FadeOut(b)], FadeIn(v, shift=UP * 0.2),
               Create(VGroup(hl(v.lines[3], BLUE), hl(VGroup(*v.lines[5:7]), BLUE))))


# ---------------------------------------------------------------- branch problem
class BranchProblem(Sec):
    SID = "branch_problem"

    def body(self):
        t = title("Branches in a pipeline")
        self.add(t)
        fr = box("fetch", 2.0, 0.8, BLUE, size=22)
        ex = box("execute", 2.0, 0.8, YELLOW, size=22)
        VGroup(fr, ex).arrange(RIGHT, buff=5.5).next_to(t, DOWN, buff=0.5)
        line = Line(fr.get_right(), ex.get_left(), color=DIM, stroke_width=3)
        gap = T("many cycles ahead", 20, DIM).next_to(line, UP, buff=0.1)
        self.L(0, [FadeIn(fr), FadeIn(ex), Create(line), FadeIn(gap)])
        j = box("jle", 1.4, 0.7, RED, size=22).next_to(fr, DOWN, buff=0.6)
        q = T("fetch what next?", 22, RED).next_to(j, RIGHT, buff=0.3)
        ja = arrow(fr, j, how="down")
        self.L(1, GrowArrow(ja), FadeIn(j), FadeIn(q))
        n1 = chip("branches are frequent: roughly one every 5 instructions", DIM, 20)
        n1.next_to(ex, DOWN, buff=0.4).align_to(ex, RIGHT)
        self.L(2, FadeIn(n1, shift=UP * 0.2))
        tk = VGroup(*[chip(s, GREEN, 18) for s in ("add", "add", "cmp", "jne")]).arrange(RIGHT, buff=0.15)
        nt = VGroup(*[chip(s, DIM, 18) for s in ("add", "cmp", "jne")]).arrange(RIGHT, buff=0.15)
        VGroup(tk, nt).arrange(DOWN, buff=0.4, aligned_edge=LEFT).next_to(j, RIGHT, buff=1.2).shift(DOWN * 0.6)
        at, an = arrow(j, tk, color=GREEN), arrow(j, nt)
        pr = T("predicted path", 18, GREEN).next_to(tk, RIGHT, buff=0.25)
        self.L(3, FadeOut(q), [GrowArrow(at), GrowArrow(an)], [FadeIn(tk), FadeIn(nt), FadeIn(pr)])
        sp = T("speculative: executed, not retired", 20, YELLOW).next_to(nt, DOWN, buff=0.25).align_to(tk, LEFT)
        self.L(4, [c[0].animate.set_stroke(YELLOW) for c in tk], FadeIn(sp))
        ok = chip("right guess: keep it, branch ~free", GREEN, 20)
        bad = chip("wrong guess: flush, refetch at the right address", RED, 20)
        VGroup(ok, bad).arrange(RIGHT, buff=0.4).next_to(sp, DOWN, buff=0.3).set_x(0)
        if ok.get_bottom()[1] < BOTTOM:
            VGroup(ok, bad).shift(UP * (BOTTOM - ok.get_bottom()[1]))
        self.L(5, [c[0].animate.set_stroke(GREEN) for c in tk], FadeIn(ok, shift=UP * 0.2))
        self.L(6, [c.animate.set_opacity(0.25) for c in tk], FadeIn(bad, shift=UP * 0.2))


# ---------------------------------------------------------------- predictor
class Predictor(Sec):
    SID = "predictor"

    def body(self):
        t = title("How a predictor guesses")
        self.add(t)
        n1 = chip("remember what each branch did before", BLUE, 22).next_to(t, DOWN, buff=0.35)
        self.L(0, FadeIn(n1, shift=UP * 0.2))
        names = [("00", "strongly\nnot taken", RED), ("01", "weakly\nnot taken", RED),
                 ("10", "weakly\ntaken", GREEN), ("11", "strongly\ntaken", GREEN)]
        st = VGroup(*[box(a, 2.2, 1.2, c, size=24, sub=s, subsize=16) for a, s, c in names]).arrange(RIGHT, buff=1.0)
        st.next_to(n1, DOWN, buff=0.45)
        ar = VGroup()
        for i in range(3):
            a, b = st[i], st[i + 1]
            ar.add(Arrow(a.get_right() + UP * 0.25, b.get_left() + UP * 0.25, buff=0.08, color=GREEN, stroke_width=3))
            ar.add(Arrow(b.get_left() + DOWN * 0.25, a.get_right() + DOWN * 0.25, buff=0.08, color=RED, stroke_width=3))
        leg = T("green: taken (count up)    red: not taken (count down)    top bit = prediction", 18, DIM)
        leg.next_to(st, DOWN, buff=0.25)
        self.L(1, FadeIn(st), Create(ar), FadeIn(leg))
        loop = T("loop branch:  T T T T ... T  N  T T T   ->  stays in 10 / 11, still predicts taken", 20, FG, mono=True)
        loop.next_to(leg, DOWN, buff=0.35)
        if loop.width > 13.2:
            loop.scale_to_fit_width(13.2)
        self.L(2, FadeIn(loop, shift=UP * 0.2), Indicate(st[3], color=GREEN))
        hist = chip("real predictors also use history: T T N  T T N  T T N  ...", PURPLE, 20)
        hist.move_to(loop)
        self.L(3, [FadeOut(loop), FadeIn(hist)])
        n2 = chip("Intel's design is not public: great on patterns, helpless on random data", YELLOW, 20)
        n2.next_to(hist, DOWN, buff=0.25)
        self.L(4, FadeIn(n2, shift=UP * 0.2))
        n3 = chip("miss = pipeline refill, often quoted ~15-20 cycles", RED, 20).move_to(n2)
        self.L(5, [FadeOut(n2), FadeIn(n3)])
        n4 = chip("99% right: nearly free     50% right: expensive", GREEN, 22).move_to(n2)
        self.L(6, [FadeOut(n3), FadeIn(n4)])


# ---------------------------------------------------------------- benchmark code
BR_SRC = ["__attribute__((noinline, noipa))",
          "long long sum_big(const int *data, int n) {",
          "    long long sum = 0;",
          "    for (int i = 0; i < n; i++)",
          "        if (data[i] >= 128)",
          "            sum += data[i];",
          "    return sum;",
          "}",
          "...",
          "    for (int i = 0; i < N; i++)          // N = 32768",
          "        data[i] = rand() % 256;",
          "    if (sorted)",
          "        qsort(data, N, sizeof data[0], cmp);",
          "    double t0 = now();",
          "    for (int r = 0; r < reps; r++)       // reps = 10000",
          "        sum += sum_big(data, N);"]


def pattern(bits, w=0.36):
    g = VGroup()
    for b in bits:
        r = Rectangle(width=w, height=0.42, color=GREEN if b == "T" else RED, fill_opacity=0.6,
                      fill_color=GREEN if b == "T" else RED, stroke_width=1)
        g.add(r)
    return g.arrange(RIGHT, buff=0.04)


class BenchCode(Sec):
    SID = "bench_code"

    def body(self):
        t = title("The experiment: demo/branch.c")
        c = code(BR_SRC, 18, head="demo/branch.c (excerpt, reformatted; N and reps comments added)")
        un = VGroup(T("unsorted: taken?", 18, DIM), pattern("TNNTNTTNNTNNTTNT"))
        so = VGroup(T("sorted: taken?", 18, DIM), pattern("NNNNNNNNTTTTTTTT"))
        for g in (un, so):
            g.arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        right = VGroup(un, so).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        g = VGroup(c, right).arrange(RIGHT, buff=0.5)
        fit(g, t)
        self.add(t)
        b = hl(VGroup(*c.lines[9:11]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[4:6]), YELLOW)))
        self.L(2, FadeIn(un, shift=LEFT * 0.2))
        self.L(3, swap(b, hl(VGroup(*c.lines[11:13]), GREEN)), FadeIn(so, shift=LEFT * 0.2))
        same = chip("same values, same sum", BLUE, 18).next_to(right, DOWN, buff=0.4).align_to(right, LEFT)
        self.L(4, FadeIn(same, shift=UP * 0.2))
        self.L(5, swap(b, hl(VGroup(*c.lines[13:16]), BLUE)))


# ---------------------------------------------------------------- cmov
CMOV_RUN = ["$ gcc -O2 -o branch_cmov branch.c",
            "$ ./branch_cmov unsorted",
            "unsorted 0.289 s   sum=31493160000",
            "$ ./branch_cmov sorted",
            "sorted   0.326 s   sum=31493160000"]
CMOV_OBJ = ["$ objdump -d --no-addresses --disassemble=sum_big branch_cmov   # loop only",
            "48 63 07                movslq (%rdi),%rax",
            "48 89 c1                mov    %rax,%rcx",
            "48 01 d0                add    %rdx,%rax",
            "83 f9 7f                cmp    $0x7f,%ecx",
            "48 0f 4f d0             cmovg  %rax,%rdx",
            "48 83 c7 04             add    $0x4,%rdi",
            "48 39 fe                cmp    %rdi,%rsi",
            "75 e7                   jne    <sum_big+0x18>"]


class Cmov(Sec):
    SID = "cmov"

    def body(self):
        t = title("Plain -O2: no difference?")
        r = term(CMOV_RUN, 19, head=ENV)
        o = term(CMOV_OBJ, 19, head=ENV + "  (tabs expanded)")
        g = VGroup(r, o).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        self.add(t)
        b = VGroup(hl(r.lines[2]), hl(r.lines[4]))
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(o, shift=UP * 0.2), swap(b, hl(o.lines[5], YELLOW)))
        n = chip("sum = (x > 127) ? sum + x : sum", YELLOW, 20)
        n.next_to(r, RIGHT, buff=0.4).align_to(r, UP)
        clamp_right(n)
        self.L(2, FadeIn(n, shift=LEFT * 0.2))
        n2 = chip("always runs: nothing to predict", GREEN, 20).next_to(n, DOWN, buff=0.2).align_to(n, LEFT)
        clamp_right(n2)
        self.L(3, FadeIn(n2, shift=UP * 0.2))
        n3 = chip("if-conversion: control flow -> data flow", BLUE, 20).next_to(n2, DOWN, buff=0.2).align_to(n, LEFT)
        clamp_right(n3)
        self.L(4, FadeIn(n3, shift=UP * 0.2))
        self.L(5, swap(b, hl(o.lines[8], GREEN)))


# ---------------------------------------------------------------- real jump
JUMP_CMD = ["$ gcc -O2 -fno-if-conversion -fno-if-conversion2 -o branch_jump branch.c"]
JUMP_OBJ = ["$ objdump ... branch_jump    # loop only",
            "48 63 07       movslq (%rdi),%rax",
            "83 f8 7f       cmp    $0x7f,%eax",
            "7e 03          jle    <sum_big+0x23>",
            "48 01 c2       add    %rax,%rdx",
            "48 83 c7 04    add    $0x4,%rdi",
            "48 39 f9       cmp    %rdi,%rcx",
            "75 ec          jne    <sum_big+0x18>"]
JUMP_RUN = ["$ ./branch_jump unsorted",
            "unsorted 1.568 s   sum=31493160000",
            "$ ./branch_jump sorted",
            "sorted   0.255 s   sum=31493160000",
            "$ ./branch_jump unsorted",
            "unsorted 1.632 s   sum=31493160000",
            "$ ./branch_jump sorted",
            "sorted   0.222 s   sum=31493160000"]


class Jump(Sec):
    SID = "jump"

    def body(self):
        t = title("With a real branch")
        cmd = term(JUMP_CMD, 19, head=ENV)
        o = term(JUMP_OBJ, 19, head="(tabs expanded, spacing squeezed)")
        r = term(JUMP_RUN, 19, head="(same shell)")
        row = VGroup(o, r).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        g = VGroup(cmd, row).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        reveal(r, 0)
        self.add(t)
        self.L(0, FadeIn(cmd, shift=UP * 0.2))
        b = hl(o.lines[3], RED)
        self.L(1, FadeIn(o, shift=UP * 0.2), Create(b))
        self.L(2, FadeIn(r), show(r, 0, 4), swap(b, VGroup(hl(r.lines[1], RED), hl(r.lines[3], GREEN))))
        self.L(3, show(r, 4, 8), swap(b, VGroup(hl(r.lines[5], RED), hl(r.lines[7], GREEN))))
        n = chip("sorted + branch (0.22-0.26 s) beats cmov (0.29-0.33 s)", BLUE, 20)
        n.next_to(row, DOWN, buff=0.3)
        if n.get_bottom()[1] < BOTTOM:
            n.shift(UP * (BOTTOM - n.get_bottom()[1]))
        self.L(4, FadeOut(b), FadeIn(n, shift=UP * 0.2))
        n2 = chip("predicted branch ~free; cmov chains every iteration on sum", PURPLE, 20).move_to(n)
        self.L(5, [FadeOut(n), FadeIn(n2)])


# ---------------------------------------------------------------- cachegrind
CG_CMD = ["$ valgrind --tool=cachegrind --cache-sim=no --branch-sim=yes \\",
          "      --cachegrind-out-file=cg.unsorted ./branch_jump unsorted 100",
          "$ cg_annotate cg.unsorted | grep -E ' sum_big$'",
          "  (same for sorted)"]


class Cachegrind(Sec):
    SID = "cachegrind"

    def body(self):
        t = title("Counting mispredictions with cachegrind")
        self.add(t)
        n0 = chip("no perf, no hardware counters on this VPS", DIM, 20).next_to(t, DOWN, buff=0.3)
        self.L(0, FadeIn(n0, shift=UP * 0.2))
        cmd = term(CG_CMD, 19, head=ENV)
        cmd.next_to(n0, DOWN, buff=0.3)
        self.L(1, FadeIn(cmd, shift=UP * 0.2))
        n1 = chip("a simple simulated predictor, not Intel's", YELLOW, 20).move_to(n0)
        self.L(2, [FadeOut(n0), FadeIn(n1)])
        hdr = ["", "Ir (instr.)", "Bc (cond. branches)", "Bcm (mispredicted)"]
        rows = [("unsorted", "21,307,700", "6,553,700", "1,640,448", RED),
                ("sorted", "21,307,700", "6,553,700", "223", GREEN)]
        tab = VGroup()
        widths = [1.9, 2.6, 3.4, 3.4]
        def row(vals, cols):
            r = VGroup()
            x = 0
            for v, w, c in zip(vals, widths, cols):
                cell = T(v, 20, c, mono=True)
                cell.move_to([x + w / 2, 0, 0])
                r.add(cell)
                x += w
            return r
        tab.add(row(hdr, [DIM] * 4))
        for name, a, b_, c_, col in rows:
            tab.add(row([name, a, b_, c_], [col, FG, FG, col]))
        tab.arrange(DOWN, buff=0.3)
        cap = T("cg_annotate line for sum_big (Bi and Bim columns were 0)", 16, DIM)
        tg = VGroup(tab, cap).arrange(DOWN, buff=0.2).next_to(cmd, DOWN, buff=0.35)
        if tg.get_bottom()[1] < BOTTOM:
            tg.scale((cmd.get_bottom()[1] - 0.35 - BOTTOM) / tg.height).next_to(cmd, DOWN, buff=0.35)
        self.L(3, FadeIn(tab[0]), FadeIn(cap), FadeIn(VGroup(tab[1][0:3], tab[2][0:3])))
        self.L(4, FadeIn(tab[1][3]), Indicate(tab[1][3], color=RED))
        self.L(5, FadeIn(tab[2][3]), Indicate(tab[2][3], color=GREEN))


# ---------------------------------------------------------------- cost
class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What one misprediction costs")
        self.add(t)
        self.L(0, 0.3)
        lines = [("10000 reps x 32768 = 327,680,000 elements", FG),
                 ("unsorted ~1.6 s,  sorted ~0.24 s   ->  ~4.2 ns extra per element", FG),
                 ("half of them mispredict              ->  ~8.3 ns per misprediction", YELLOW),
                 ("x 2.4 GHz (nominal clock)            ->  ~20 cycles", GREEN)]
        g = VGroup(*[T(s, 22, c, mono=True) for s, c in lines]).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        warn = chip("estimate only: real VPS clock unknown, timings vary", RED, 20)
        allg = VGroup(g, warn).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.5)
        self.L(1, FadeIn(g[0], shift=UP * 0.2), FadeIn(g[1], shift=UP * 0.2))
        self.L(2, FadeIn(g[2], shift=UP * 0.2))
        self.L(3, FadeIn(g[3], shift=UP * 0.2))
        self.L(4, FadeIn(warn, shift=UP * 0.2))


# ---------------------------------------------------------------- -O3
O3_OUT = ["$ gcc -O3 -o branch_O3 branch.c",
          "$ ./branch_O3 unsorted",
          "unsorted 0.187 s   sum=31493160000",
          "$ ./branch_O3 sorted",
          "sorted   0.179 s   sum=31493160000",
          "$ objdump -d --no-addresses --disassemble=sum_big branch_O3 \\",
          "      | grep -E 'pcmpgtd|pand|paddq' | head -4",
          "66 0f 66 e0             pcmpgtd %xmm0,%xmm4",
          "66 41 0f 66 c8          pcmpgtd %xmm8,%xmm1",
          "66 0f 66 e9             pcmpgtd %xmm1,%xmm5",
          "66 0f db df             pand   %xmm7,%xmm3"]


class O3(Sec):
    SID = "o3"

    def body(self):
        t = title("-O3: vectorised, branch gone again")
        tm = term(O3_OUT, 19, head=ENV + "  (tabs expanded)")
        fit(tm, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = VGroup(hl(VGroup(*tm.lines[7:10]), BLUE), hl(tm.lines[10], PURPLE))
        self.L(1, show(tm, 5, 11), Create(b))
        self.L(2, show(tm, 1, 5), swap(b, VGroup(hl(tm.lines[2], GREEN), hl(tm.lines[4], GREEN))))
        n = chip("the effect depends on compiler, flags and loop shape", YELLOW, 20)
        n.next_to(tm, DOWN, buff=0.25)
        if n.get_bottom()[1] < BOTTOM:
            n.shift(UP * (BOTTOM - n.get_bottom()[1]))
        n.align_to(tm, RIGHT)
        self.L(3, FadeOut(b), FadeIn(n, shift=UP * 0.2))
        n2 = chip("read the assembly before explaining a benchmark", GREEN, 20).move_to(n, aligned_edge=RIGHT)
        self.L(4, [FadeOut(n), FadeIn(n2)])
        n3 = chip("clang or another GCC may differ: check yours", BLUE, 20).move_to(n, aligned_edge=RIGHT)
        self.L(5, [FadeOut(n2), FadeIn(n3)])


# ---------------------------------------------------------------- when branchless
BARS = [("branch, unsorted", 1.568, RED), ("branch, sorted", 0.255, GREEN),
        ("cmov, unsorted", 0.289, BLUE), ("cmov, sorted", 0.326, BLUE),
        ("-O3 SIMD, unsorted", 0.187, PURPLE), ("-O3 SIMD, sorted", 0.179, PURPLE)]


class WhenBranchless(Sec):
    SID = "when_branchless"

    def body(self):
        t = title("Is branchless always better?")
        self.add(t)
        scale = 5.5 / 1.6
        rows = VGroup()
        for name, v, c in BARS:
            lab = T(name, 20, FG)
            bar = Rectangle(width=v * scale, height=0.42, color=c, fill_color=c, fill_opacity=0.7, stroke_width=1)
            val = T(f"{v:.3f} s", 18, c, mono=True)
            rows.add(VGroup(lab, bar, val))
        for i, r in enumerate(rows):
            y = -i * 0.62
            r[0].move_to([-1.6, y, 0], aligned_edge=RIGHT)
            r[1].move_to([-1.4, y, 0], aligned_edge=LEFT)
            r[2].next_to(r[1], RIGHT, buff=0.2)
        cap = T("first run of each, 327,680,000 elements (measured on a small VPS)", 16, DIM)
        g = VGroup(rows, cap).arrange(DOWN, buff=0.2)
        fit(g, t)
        self.L(0, FadeIn(cap), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.15, run_time=1.5))
        n = chip("predictable branch ~free; cmov pays both sides + a dependency", BLUE, 20)
        n.next_to(g, DOWN, buff=0.25)
        if n.get_bottom()[1] < BOTTOM:
            sh = BOTTOM - n.get_bottom()[1]
            VGroup(g).shift(UP * sh)
            n.shift(UP * sh)
        self.L(1, FadeIn(n, shift=UP * 0.2))
        b = VGroup(hl(rows[1], GREEN), hl(rows[3], BLUE))
        self.L(2, Create(b))
        n2 = chip("branchless wins: random condition, cheap both sides", GREEN, 20).move_to(n)
        self.L(3, swap(b, VGroup(hl(rows[0], RED), hl(rows[2], BLUE))), [FadeOut(n), FadeIn(n2)])
        n3 = chip("expensive side (call, cache miss): a branch that skips it wins", YELLOW, 20).move_to(n)
        self.L(4, FadeOut(b), [FadeOut(n2), FadeIn(n3)])
        n4 = chip("compilers guess; profile-guided optimisation gives them real data", PURPLE, 20).move_to(n)
        self.L(5, [FadeOut(n3), FadeIn(n4)])


# ---------------------------------------------------------------- practical
class Practical(Sec):
    SID = "practical"

    def body(self):
        t = title("In your own code")
        rows = [("measure", "perf stat -e branch-misses on real hardware; cachegrind here", BLUE),
                ("read the asm", "jump, conditional move, or vector code?", PURPLE),
                ("shape the data", "sort or partition: random branches become long runs", GREEN),
                ("[[likely]]", "C++20 hint: changes code layout, not the predictor", YELLOW),
                ("other threads", "can observe reordering: the memory model, later", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.9, 0.7, col, size=20), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t, buff=0.4)
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- spectre
class Spectre(Sec):
    SID = "spectre"

    def body(self):
        t = title("Speculation leaves traces")
        self.add(t)
        self.L(0, 0.3)
        a = box("mispredicted path", 3.6, 0.9, YELLOW, size=22, sub="results thrown away")
        b = box("cache still changed", 3.6, 0.9, RED, size=22, sub="side effect stays")
        c = box("attacker times loads", 3.6, 0.9, PURPLE, size=22, sub="learns the secret")
        row = VGroup(a, b, c).arrange(RIGHT, buff=0.8).next_to(t, DOWN, buff=0.8)
        a1, a2 = arrow(a, b), arrow(b, c)
        self.L(1, FadeIn(a), GrowArrow(a1), FadeIn(b))
        sp = chip("Spectre (2018): trick the predictor into reading what it should not", RED, 20)
        sp.next_to(row, DOWN, buff=0.6)
        self.L(2, GrowArrow(a2), FadeIn(c), FadeIn(sp, shift=UP * 0.2))
        m = chip("kernels and browsers now ship mitigations, some cost speed", BLUE, 20).next_to(sp, DOWN, buff=0.3)
        self.L(3, FadeIn(m, shift=UP * 0.2))
        nx = chip("side channels: later, in the security track", DIM, 20).next_to(m, DOWN, buff=0.3)
        self.L(4, FadeIn(nx, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("fetch / decode", "x86 bytes become micro-ops", BLUE),
                ("pipeline", "overlapped stages: one instruction per cycle", PURPLE),
                ("out of order", "4 chains beat 1 by over 3x; retire in order", GREEN),
                ("prediction", "speculate; a miss flushes, ~20 cycles here", YELLOW),
                ("branchy loop", "6x slower on random data; read the asm", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.0, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  arch02: caches and the memory hierarchy", BLUE, 22)
        allg = VGroup(g, nx).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.35)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
