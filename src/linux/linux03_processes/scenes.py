"""linux03 scenes. Terminal text is copied from real runs of demo/run.sh
(WSL2 Ubuntu 24.04, kernel 6.18 WSL2, gcc 13.3, strace 6.8), see demo/out/.
Shortened or wrapped output says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedLine, FadeIn, FadeOut, Flash, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform,
    TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, gcc 13.3)"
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


def node(label, sub=None, color=BLUE, w=2.6, h=0.8, size=20):
    return box(label, w, h, color, size=size, sub=sub, subsize=15)


def set_sub(bx, s, color=DIM):
    old = bx[1][1]
    return Transform(old, T(s, 15, color).move_to(old))


def set_label(bx, s, size=20, color=FG):
    old = bx[1][0]
    return Transform(old, T(s, size, color).move_to(old))


def bullets(rows, size=22):
    g = VGroup(*[VGroup(T("•", size + 2, col), T(s, size, FG)).arrange(RIGHT, buff=0.2, aligned_edge=UP)
                 for s, col in rows])
    return g.arrange(DOWN, buff=0.18, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  03", 20, BLUE, weight="BOLD")
        big = T("Processes", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.25).shift(UP * 2.45)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.25)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        stages = VGroup(*[chip(s, c, 20) for s, c in (
            ("born", GREEN), ("becomes another program", YELLOW), ("dies", RED))]).arrange(RIGHT, buff=0.6)
        stages.next_to(bar, DOWN, buff=0.35)
        calls = VGroup(*[T(s, 30, c, mono=True, weight="BOLD") for s, c in (
            ("fork()", GREEN), ("exec()", YELLOW), ("wait()", RED))])
        for c, s in zip(calls, stages):
            c.next_to(s, DOWN, buff=0.2)
        self.L(1, LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in stages], lag_ratio=0.3, run_time=1.4))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in calls], lag_ratio=0.3, run_time=1.4))
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "copy-on-write", "zombies", "orphans", "printf + fork")]).arrange(RIGHT, buff=0.25)
        topics.next_to(calls, DOWN, buff=0.3)
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.25, run_time=1.4))
        sh = chip("minish: a shell in about 40 lines of C", BLUE, 22).next_to(topics, DOWN, buff=0.25)
        self.L(4, FadeIn(sh, shift=UP * 0.2))
        env = T("C  ·  WSL 2  ·  Ubuntu 24.04  ·  gcc 13.3  ·  all output is real", 20, GREEN)
        env.next_to(sh, DOWN, buff=0.25)
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- what is a process
class WhatIs(Sec):
    SID = "what_is"

    def body(self):
        t = title("Program vs process")
        prog = node("program", "a file: ./forkbasic", DIM, 3.0, 0.9)
        rows = VGroup(*[T(s, 19, c, mono=True) for s, c in (
            ("PID   1125", BLUE), ("PPID  908", BLUE),
            ("address space:", YELLOW), ("  code data heap stack", YELLOW),
            ("fd table, cwd,", GREEN), ("credentials, signals", GREEN))]).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        frame = Rectangle(width=rows.width + 0.6, height=rows.height + 0.9, color=BLUE,
                          fill_color=PANEL, fill_opacity=1, stroke_width=3)
        ptitle = T("process (running)", 20, BLUE, weight="BOLD")
        proc = VGroup(frame, ptitle, rows)
        ptitle.move_to(frame.get_top() + DOWN * 0.3)
        rows.next_to(ptitle, DOWN, buff=0.15)
        statf = T("/proc/1125/stat:  pid (comm) state ppid ...", 17, PURPLE, mono=True)
        left = VGroup(prog, proc, statf).arrange(DOWN, buff=0.45)
        # tree (simplified)
        n1 = node("systemd", "PID 1", GREEN, 2.3, 0.75)
        n2 = node("journald", None, DIM, 1.9, 0.6, 17)
        n3 = node("udevd", None, DIM, 1.9, 0.6, 17)
        n4 = node("... bash", None, BLUE, 1.9, 0.6, 17)
        n5 = node("./forkbasic", "PID 1125", BLUE, 2.3, 0.75)
        lvl2 = VGroup(n2, n3, n4).arrange(RIGHT, buff=0.25)
        tree = VGroup(n1, lvl2, n5).arrange(DOWN, buff=0.7)
        n5.align_to(n4, RIGHT).shift(RIGHT * 0.2)
        thead = T("process tree (simplified)", 18, DIM)
        right = VGroup(thead, tree).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        fit(row, t)
        ar = arrow(prog, proc, color=DIM, how="down")
        tarrs = [arrow(n1, n, color=DIM, how="down") for n in (n2, n3, n4)] + [arrow(n4, n5, color=BLUE, how="down")]
        self.add(t)
        self.L(0, FadeIn(prog), GrowArrow(ar), FadeIn(VGroup(frame, ptitle)))
        self.L(1, FadeIn(rows[0:2], shift=UP * 0.1))
        self.L(2, FadeIn(rows[2:4], shift=UP * 0.1))
        self.L(3, FadeIn(rows[4:6], shift=UP * 0.1))
        self.L(4, FadeIn(statf, shift=UP * 0.2))
        self.L(5, FadeIn(thead), FadeIn(n5), FadeIn(n4), GrowArrow(tarrs[3]))
        self.L(6, FadeIn(n1), [FadeIn(n2), FadeIn(n3), *[GrowArrow(a) for a in tarrs[:3]]], Indicate(n1, color=GREEN))


# ---------------------------------------------------------------- fork idea
class ForkIdea(Sec):
    SID = "fork_idea"

    def body(self):
        t = title("fork: one call, two returns")
        par = node("process 1125", "running the program", BLUE, 3.2, 0.9)
        call = T("pid = fork();", 26, YELLOW, mono=True)
        top = VGroup(par, call).arrange(DOWN, buff=0.25)
        pa = node("parent  1125", "continues after fork()", BLUE, 3.4, 0.8)
        ch = node("child  1127", "continues after fork()", PURPLE, 3.4, 0.8)
        pair = VGroup(pa, ch).arrange(RIGHT, buff=2.4)
        rp = T("fork() returned 1127", 22, BLUE, mono=True)
        rc = T("fork() returned 0", 22, PURPLE, mono=True)
        diag = VGroup(top, pair).arrange(DOWN, buff=0.55)
        rp.next_to(pa, DOWN, buff=0.2)
        rc.next_to(ch, DOWN, buff=0.2)
        fail = chip("on failure: -1, no child", RED, 18)
        c = code(["pid_t pid = fork();",
                  "if (pid < 0)       { /* error: no child */ }",
                  "else if (pid == 0) { /* child */ }",
                  "else               { /* parent: pid = child's PID */ }"],
                 22, head="the pattern (hand-written)", language="c")
        whole = VGroup(diag, VGroup(rp, rc), c)
        whole.arrange(DOWN, buff=0.3)
        rp.next_to(pa, DOWN, buff=0.2)
        rc.next_to(ch, DOWN, buff=0.2)
        c.next_to(VGroup(rp, rc), DOWN, buff=0.25)
        fit(whole, t)
        fail.next_to(call, LEFT, buff=0.6)
        a1 = arrow(call, pa, color=BLUE, how="down")
        a2 = arrow(call, ch, color=PURPLE, how="down")
        self.add(t)
        self.L(0, FadeIn(par), FadeIn(call, shift=UP * 0.2))
        self.L(1, [GrowArrow(a1), GrowArrow(a2)], [TransformFromCopy(par, pa), TransformFromCopy(par, ch)])
        self.L(2, Indicate(call, color=YELLOW))
        self.L(3, FadeIn(rp, shift=UP * 0.2), FadeIn(rc, shift=UP * 0.2))
        self.L(4, FadeIn(fail, shift=LEFT * 0.2))
        self.L(5, FadeIn(c, shift=UP * 0.2))


# ---------------------------------------------------------------- fork code
FB_SRC = ["int x = 10;",
          "int main(void) {",
          '    printf("before fork: pid=%d\\n", getpid());',
          "    fflush(stdout);       // empty the stdio buffer before fork",
          "    pid_t pid = fork();",
          '    if (pid < 0) { perror("fork"); return 1; }',
          "    if (pid == 0) {                       // child",
          "        x += 1;",
          '        printf("child : ... x=%d at %p\\n", ..., x, (void*)&x);',
          "        exit(0);",
          "    }",
          "    waitpid(pid, NULL, 0);                // parent",
          '    printf("parent: ... x=%d at %p\\n", ..., x, (void*)&x);',
          "    return 0;",
          "}"]


class ForkCode(Sec):
    SID = "fork_code"

    def body(self):
        t = title("A first fork")
        c = code(FB_SRC, 19, head="demo/forkbasic.c (simplified: printf arguments shortened)", language="c")
        fit(c, t)
        run = chip("$ ./forkbasic | cat", GREEN, 20)
        run.next_to(c, DOWN, buff=0.1).align_to(c, RIGHT)
        if run.get_bottom()[1] < BOTTOM:
            run.move_to(c.get_corner(DOWN + RIGHT) + LEFT * (run.width / 2 + 0.3) + UP * 0.5)
        self.add(t)
        b = hl(c.lines[0], buff=0.03)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[2:4]), buff=0.03)))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:6]), buff=0.03)))
        self.L(3, swap(b, hl(VGroup(*c.lines[6:11]), PURPLE, buff=0.03)))
        self.L(4, swap(b, hl(VGroup(*c.lines[11:13]), BLUE, buff=0.03)))
        self.L(5, FadeIn(run, run_time=0.5))


# ---------------------------------------------------------------- fork run
FB_OUT = ["$ ./forkbasic | cat",
          "before fork: pid=1125",
          "child : fork returned 0, pid=1127 ppid=1125, x=11 at 0x613aaa09d010",
          "parent: fork returned 1127, pid=1125, x=10 at 0x613aaa09d010"]


class ForkRun(Sec):
    SID = "fork_run"

    def body(self):
        t = title("Same address, different values")
        tm = term(FB_OUT, 19, head=ENV)
        pp = node("parent 1125", "x = 10  at 0x613aaa09d010", BLUE, 4.2, 0.9)
        cp = node("child 1127", "x = 11  at 0x613aaa09d010", PURPLE, 4.2, 0.9)
        procs = VGroup(pp, cp).arrange(RIGHT, buff=1.6)
        f1 = node("physical page A", "x = 10", BLUE, 3.0, 0.8, 18)
        f2 = node("physical page B", "x = 11", PURPLE, 3.0, 0.8, 18)
        phys = VGroup(f1, f2).arrange(RIGHT, buff=2.8)
        diag = VGroup(procs, phys).arrange(DOWN, buff=0.8)
        fit(VGroup(tm, diag).arrange(DOWN, buff=0.4), t)
        a1 = arrow(pp, f1, BLUE, how="down")
        a2 = arrow(cp, f2, PURPLE, how="down")
        vl = T("virtual", 16, DIM).next_to(procs, LEFT, buff=0.2)
        pl = T("physical", 16, DIM).next_to(phys, LEFT, buff=0.2)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 2))
        b = hl(tm.lines[2], PURPLE, buff=0.02)
        self.L(1, show(tm, 2, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, hl(tm.lines[3], BLUE, buff=0.02)))
        self.L(3, FadeOut(b), FadeIn(pp, shift=UP * 0.2), FadeIn(cp, shift=UP * 0.2))
        self.L(4, Indicate(pp[1][1], color=YELLOW), Indicate(cp[1][1], color=YELLOW), FadeIn(vl))
        self.L(5, [FadeIn(f1), FadeIn(f2), GrowArrow(a1), GrowArrow(a2)], FadeIn(pl))


# ---------------------------------------------------------------- what is inherited
class Inherit(Sec):
    SID = "inherit"

    def body(self):
        t = title("What the child gets")
        gh = T("copied or shared", 22, GREEN, weight="BOLD")
        g1 = bullets([("the whole virtual address space", GREEN),
                      ("fds -> the same open file descriptions", GREEN)], 20)
        rh = T("not inherited", 22, RED, weight="BOLD")
        r1 = bullets([("its own new PID", RED),
                      ("pending signals: empty", RED),
                      ("no timers, no memory locks", RED)], 20)
        colg = VGroup(gh, g1).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        colr = VGroup(rh, r1).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        cols = VGroup(colg, colr).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        # threads
        pth = VGroup(*[T("~", 30, BLUE) for _ in range(3)]).arrange(RIGHT, buff=0.35)
        pbx = VGroup(node("parent", "3 threads", BLUE, 2.4, 1.3), pth)
        pth.move_to(pbx[0].get_bottom() + UP * 0.32)
        cth = T("~", 30, PURPLE)
        cbx = VGroup(node("child", "1 thread", PURPLE, 2.4, 1.3), cth)
        cth.move_to(cbx[0].get_bottom() + UP * 0.32)
        thr = VGroup(pbx, cbx).arrange(RIGHT, buff=1.2)
        lock = chip("a lock held by another thread: locked forever in the child", RED, 18)
        clone = chip("glibc fork() -> clone() system call", YELLOW, 20)
        notes = VGroup(lock, clone).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        low = VGroup(thr, notes).arrange(RIGHT, buff=0.6)
        fit(VGroup(cols, low).arrange(DOWN, buff=0.6), t)
        ta = arrow(pbx, cbx, PURPLE)
        fl = T("fork", 16, DIM).next_to(ta, UP, buff=0.05)
        self.add(t)
        self.L(0, FadeIn(gh), FadeIn(g1[0], shift=RIGHT * 0.2))
        self.L(1, FadeIn(g1[1], shift=RIGHT * 0.2))
        self.L(2, FadeIn(rh), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in r1], lag_ratio=0.3, run_time=1.4))
        self.L(3, FadeIn(pbx), [GrowArrow(ta), FadeIn(fl)], FadeIn(cbx))
        self.L(4, FadeIn(lock, shift=UP * 0.2))
        self.L(5, FadeIn(clone, shift=UP * 0.2))


# ---------------------------------------------------------------- copy-on-write idea
def pt_col(color, n=4, label=""):
    cs = VGroup(*[box(f"page {i}", 1.7, 0.55, color, size=17) for i in range(n)]).arrange(DOWN, buff=0.3)
    return cs


class CowIdea(Sec):
    SID = "cow_idea"

    def body(self):
        t = title("Copy-on-write")
        ppt = pt_col(BLUE)
        cpt = pt_col(PURPLE)
        phys = VGroup(*[box(f"frame {c}", 1.9, 0.55, GREEN, size=17, sub=None) for c in "ABCD"]).arrange(DOWN, buff=0.3)
        row = VGroup(ppt, phys, cpt).arrange(RIGHT, buff=3.2)
        heads = VGroup(T("parent page table", 18, BLUE), T("physical memory", 18, GREEN),
                       T("child page table", 18, PURPLE))
        for h, col in zip(heads, row):
            h.next_to(col, UP, buff=0.2)
        note = chip("copy-on-write: share now, copy a page only when it is written", YELLOW, 20)
        grp = VGroup(VGroup(heads, row), note).arrange(DOWN, buff=0.4)
        fit(grp, t)
        copyf = box("frame B'", 1.9, 0.55, PURPLE, size=17)
        copyf.move_to(phys[1]).shift(RIGHT * 2.05)
        copyf.set_x((phys.get_right()[0] + cpt.get_left()[0]) / 2)
        copyf.shift(UP * 0)
        pa = [arrow(ppt[i], phys[i], BLUE) for i in range(4)]
        ca = [arrow(cpt[i], phys[i], PURPLE) for i in range(4)]
        ro = VGroup(*[T("read-only", 14, RED).next_to(phys[i], DOWN, buff=0.03) for i in range(4)])
        self.add(t)
        self.L(0, FadeIn(heads[0]), FadeIn(ppt), FadeIn(heads[1]), [FadeIn(phys), *[GrowArrow(a) for a in pa]])
        self.L(1, FadeIn(note, shift=UP * 0.2))
        self.L(2, FadeIn(heads[2]), TransformFromCopy(ppt, cpt), [GrowArrow(a) for a in ca])
        self.L(3, LaggedStart(*[FadeIn(r) for r in ro], lag_ratio=0.2, run_time=1.0),
               [p[0].animate.set_stroke(RED) for p in phys])
        # child writes page 1
        new_ca = arrow(cpt[1], copyf, PURPLE)
        self.L(4, Flash(cpt[1], color=YELLOW, run_time=0.8), FadeIn(T("write!", 16, YELLOW).next_to(cpt[1], RIGHT, buff=0.1)),
               TransformFromCopy(phys[1], copyf), Transform(ca[1], new_ca),
               [FadeOut(ro[1]), phys[1][0].animate.set_stroke(GREEN), copyf[0].animate.set_stroke(PURPLE)])
        self.L(5, Indicate(VGroup(phys[0], phys[2], phys[3]), color=GREEN))


# ---------------------------------------------------------------- copy-on-write demo
COW_SRC = ["memset(buf, 1, size);       // touch all 65536 pages",
           "pid_t pid = fork();",
           "if (pid == 0) {",
           "    for (i = 0; i < size; i += page) buf[i] = 2;",
           "    for (i = 0; i < size; i += page) buf[i] = 3;"]
COW_OUT = ["$ ./cow | cat",
           "parent: 256 MiB touched = 65536 pages of 4096 bytes",
           "child : fork took 3.90 ms",
           "child : 1st write pass -> 65536 page faults, 170.7 ms",
           "child : 2nd write pass -> 0 page faults, 0.6 ms",
           "parent: buf[0] is still 1"]


class CowDemo(Sec):
    SID = "cow_demo"

    def body(self):
        t = title("Copy-on-write, measured")
        c = code(COW_SRC, 18, head="demo/cow.c (excerpt, simplified; faults from getrusage)", language="c")
        tm = term(COW_OUT, 18, head=ENV)
        scale = 4.2 / 170.7
        bars = VGroup()
        for lab, ms, col in (("fork", 3.90, BLUE), ("1st pass", 170.7, RED), ("2nd pass", 0.6, GREEN)):
            r = Rectangle(width=max(ms * scale, 0.04), height=0.38, color=col, fill_color=col, fill_opacity=0.8, stroke_width=0)
            l = T(lab, 17, FG)
            v = T(f"{ms:g} ms", 17, col, mono=True)
            bars.add(VGroup(l, r, v))
        for b_ in bars:
            b_[0].move_to([0, 0, 0])
        bars.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        for b_ in bars:
            b_[0].align_to(bars, LEFT)
            b_[1].next_to(b_[0], RIGHT, buff=0.2).set_x(bars.get_left()[0] + 1.25 + b_[1].width / 2)
            b_[2].next_to(b_[1], RIGHT, buff=0.15)
        bhead = T("time (ms)", 16, DIM).next_to(bars, UP, buff=0.15).align_to(bars, LEFT)
        bars_g = VGroup(bhead, bars)
        low = VGroup(tm, bars_g).arrange(RIGHT, buff=0.5)
        fit(VGroup(c, low).arrange(DOWN, buff=0.3, aligned_edge=LEFT), t)
        reveal(tm, 1)
        self.add(t)
        b = hl(c.lines[0], buff=0.02)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b), show(tm, 1, 2))
        self.L(1, swap(b, hl(c.lines[1], buff=0.02)), show(tm, 2, 3), FadeIn(bhead), FadeIn(bars[0]))
        self.L(2, swap(b, hl(c.lines[3], RED, buff=0.02)))
        self.L(3, show(tm, 3, 4), GrowFromEdge(bars[1][1], LEFT), FadeIn(bars[1][0]), FadeIn(bars[1][2]),
               swap(b, hl(tm.lines[3], RED, buff=0.02)))
        self.L(4, show(tm, 4, 5), FadeIn(bars[2]), swap(b, hl(tm.lines[4], GREEN, buff=0.02)))
        self.L(5, show(tm, 5, 6), swap(b, hl(tm.lines[5], BLUE, buff=0.02)))


# ---------------------------------------------------------------- printf + fork
BUF_SRC = ["int main(void) {",
           '    printf("hello from %d\\n", getpid());',
           "    if (fork() == 0) return 0;   // child",
           "    wait(NULL);",
           "    return 0;",
           "}"]
BUF_OUT = ["$ ./buffer          # stdout is a terminal",
           "hello from 1130",
           "$ ./buffer | cat    # stdout is a pipe",
           "hello from 1132",
           "hello from 1132"]


class BufferTrap(Sec):
    SID = "buffer_trap"

    def body(self):
        t = title("printf, then fork: the line appears twice")
        c = code(BUF_SRC, 19, head="demo/buffer.c", language="c")
        tm = term(BUF_OUT, 19, head=ENV + "  (terminal via script -qc)")
        left = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        pbuf = node("parent", 'stdio buffer: "hello from 1132\\n"', BLUE, 4.2, 0.9)
        cbuf = node("child", 'stdio buffer: "hello from 1132\\n"', PURPLE, 4.2, 0.9)
        pipe = node("pipe", "-> cat", GREEN, 2.0, 0.8)
        right = VGroup(pbuf, cbuf, pipe).arrange(DOWN, buff=0.6)
        lb = chip("terminal: line buffered", GREEN, 18)
        fb = chip("pipe or file: fully buffered", RED, 18)
        modes = VGroup(lb, fb).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        rcol = VGroup(modes, right).arrange(DOWN, buff=0.4)
        fix = chip("fix: fflush(stdout) before fork()", YELLOW, 22)
        fit(VGroup(VGroup(left, rcol).arrange(RIGHT, buff=0.6), fix).arrange(DOWN, buff=0.3), t)
        ca = arrow(pbuf, cbuf, PURPLE, how="down")
        fl = T("fork copies it", 15, DIM).next_to(ca, RIGHT, buff=0.1)
        e1 = arrow(cbuf, pipe, GREEN, how="down")
        both = T("both copies are\nflushed at exit", 15, GREEN).next_to(pipe, RIGHT, buff=0.2)
        reveal(tm, 0)
        self.add(t)
        b = hl(c.lines[1], buff=0.02)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b), swap(b, hl(VGroup(*c.lines[1:3]), buff=0.02)))
        self.L(1, FadeIn(tm), show(tm, 0, 2))
        self.L(2, show(tm, 2, 5), swap(b, hl(VGroup(*tm.lines[3:5]), RED, buff=0.02)))
        self.L(3, FadeIn(lb, shift=LEFT * 0.2), FadeOut(b))
        self.L(4, FadeIn(fb, shift=LEFT * 0.2), FadeIn(pbuf), [TransformFromCopy(pbuf, cbuf), GrowArrow(ca), FadeIn(fl)])
        self.L(5, FadeIn(pipe), GrowArrow(e1), FadeIn(both), FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- found while making this video
class BufferReal(Sec):
    SID = "buffer_real"

    def body(self):
        t = title("It happened twice while making this video")
        s1 = term(["$ ./status | cat",
                   "exit(3)    status 0x0300: exited, code 3",
                   "exit(3)    status 0x0300: exited, code 3",
                   "..."], 18, head="first run of demo/status.c, before the fix (shortened)")
        s2 = term(["$ ./cow | cat",
                   "parent: 256 MiB touched = 65536 pages of 4096 bytes",
                   "child : fork took 4.05 ms",
                   "...",
                   "parent: 256 MiB touched = 65536 pages of 4096 bytes"], 18,
                  head="an earlier run of demo/cow.c, before the fix (shortened)")
        runs = VGroup(s1, s2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        ex = node("exit()", "atexit handlers, flush stdio,\nthen end", RED, 3.6, 1.2, 22)
        ux = node("_exit()", "end now,\nflush nothing", GREEN, 3.6, 1.2, 22)
        cmp_ = VGroup(ex, ux).arrange(DOWN, buff=0.3)
        rule = chip("child without exec: fflush, then _exit()", YELLOW, 20)
        rcol = VGroup(cmp_, rule).arrange(DOWN, buff=0.35)
        fit(VGroup(runs, rcol).arrange(RIGHT, buff=0.5), t)
        self.add(t)
        self.L(0, 0.3)
        b = hl(VGroup(*s1.lines[1:3]), RED, buff=0.02)
        self.L(1, FadeIn(s1, shift=UP * 0.2), Create(b))
        self.L(2, FadeIn(s2, shift=UP * 0.2), swap(b, VGroup(hl(s2.lines[1], RED, buff=0.02), hl(s2.lines[4], RED, buff=0.02))))
        self.L(3, FadeOut(b), FadeIn(ex, shift=LEFT * 0.2))
        self.L(4, FadeIn(ux, shift=LEFT * 0.2))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- exec
class ExecIdea(Sec):
    SID = "exec_idea"

    def body(self):
        t = title("exec: same process, new program")
        mem_old = VGroup(*[box(s, 2.8, 0.5, YELLOW, size=17) for s in
                           ("code: minish", "data: minish", "heap", "stack")]).arrange(DOWN, buff=0.1)
        mem_new = VGroup(*[box(s, 2.8, 0.5, GREEN, size=17) for s in
                           ("code: /usr/bin/true", "data: true", "heap (new)", "stack (new)")]).arrange(DOWN, buff=0.1)
        fds = VGroup(*[box(s, 2.6, 0.5, BLUE, size=17) for s in
                       ("fd 0", "fd 1", "fd 2", "fd 3  close-on-exec")]).arrange(DOWN, buff=0.1)
        mh = T("memory", 17, DIM)
        fh = T("fd table", 17, DIM)
        mcol = VGroup(mh, mem_old).arrange(DOWN, buff=0.12)
        fcol = VGroup(fh, fds).arrange(DOWN, buff=0.12)
        inner = VGroup(mcol, fcol).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        hdr = T("process   PID 1127   PPID 1125", 22, BLUE, mono=True)
        content = VGroup(hdr, inner).arrange(DOWN, buff=0.3)
        frame = Rectangle(width=content.width + 0.6, height=content.height + 0.5, color=BLUE,
                          fill_color=PANEL, fill_opacity=1, stroke_width=3).move_to(content)
        proc = VGroup(frame, content)
        notes = VGroup(chip("memory mappings: not preserved", RED, 18),
                       chip("caught signals -> default action", RED, 18),
                       chip("success: never returns", YELLOW, 18),
                       chip("returns at all = it failed", YELLOW, 18)).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        call = T('execvp("true", argv)', 22, YELLOW, mono=True)
        rcol = VGroup(call, notes).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        fit(VGroup(proc, rcol).arrange(RIGHT, buff=0.6), t)
        mem_new.move_to(mem_old)
        self.add(t)
        self.L(0, FadeIn(frame), FadeIn(hdr), FadeIn(mcol), FadeIn(fcol), FadeIn(call, shift=UP * 0.2))
        self.L(1, Indicate(call, color=YELLOW), [FadeOut(mem_old, shift=UP * 0.2), FadeIn(mem_new, shift=UP * 0.2)])
        b = hl(hdr, GREEN, buff=0.05)
        self.L(2, Create(b))
        self.L(3, swap(b, hl(VGroup(*fds[0:3]), GREEN, buff=0.05)), [fds[3].animate.set_opacity(0.15)])
        self.L(4, FadeOut(b), FadeIn(notes[0], shift=LEFT * 0.2), FadeIn(notes[1], shift=LEFT * 0.2))
        self.L(5, FadeIn(notes[2], shift=LEFT * 0.2), FadeIn(notes[3], shift=LEFT * 0.2))


# ---------------------------------------------------------------- exec family
ST_EXEC = ['$ strace -f ... ./minish     # input: "true"',
           'execve("/usr/local/sbin/true", ...) = -1 ENOENT',
           'execve("/usr/local/bin/true", ...)  = -1 ENOENT',
           'execve("/usr/sbin/true", ...)       = -1 ENOENT',
           'execve("/usr/bin/true", ["true"], ...) = 0']


class ExecFamily(Sec):
    SID = "exec_family"

    def body(self):
        t = title("The exec family")
        names = ["execl", "execlp", "execle", "execv", "execvp", "execvpe"]
        fams = VGroup(*[chip(n, BLUE, 20) for n in names]).arrange(RIGHT, buff=0.22)
        sysc = node("execve()", "the one system call", YELLOW, 3.2, 0.8, 22)
        letters = VGroup(*[VGroup(T(a, 26, c, mono=True, weight="BOLD"), T(d, 18, FG)).arrange(RIGHT, buff=0.15)
                           for a, d, c in (("l", "list of args", PURPLE), ("v", "vector (array)", PURPLE),
                                           ("p", "search PATH", GREEN), ("e", "new environment", GREEN))]).arrange(RIGHT, buff=0.5)
        tm = term(ST_EXEC, 18, head="strace of demo/minish (shortened: [pid] and envp removed)")
        fit(VGroup(fams, sysc, letters, tm).arrange(DOWN, buff=0.4), t)
        arrs = [Line(f.get_bottom(), sysc.get_top(), color=DIM, stroke_width=2) for f in fams]
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(sysc), LaggedStart(*[FadeIn(f) for f in fams], lag_ratio=0.1, run_time=1.0), [Create(a) for a in arrs])
        self.L(1, FadeIn(letters[0]), FadeIn(letters[1]))
        self.L(2, FadeIn(letters[2]), FadeIn(letters[3]))
        b = hl(fams[4], YELLOW, buff=0.05)
        self.L(3, Create(b))
        self.L(4, FadeIn(tm), show(tm, 1, 5))
        self.L(5, swap(b, VGroup(hl(VGroup(*tm.lines[1:4]), RED, buff=0.02), hl(tm.lines[4], GREEN, buff=0.02))))


# ---------------------------------------------------------------- wait
class WaitIdea(Sec):
    SID = "wait_idea"

    def body(self):
        t = title("wait: collect the child")
        pl = T("parent", 20, BLUE)
        cl = T("child", 20, PURPLE)
        x0, x1, xw, xe, xr = -5.0, 5.5, -1.6, 1.8, 1.8
        pline1 = Line([x0, 0, 0], [xw, 0, 0], color=BLUE, stroke_width=6)
        pwait = DashedLine([xw, 0, 0], [xr, 0, 0], color=BLUE, stroke_width=4)
        pline2 = Line([xr, 0, 0], [x1, 0, 0], color=BLUE, stroke_width=6)
        cline = Line([x0 + 1.4, -1.0, 0], [xe, -1.0, 0], color=PURPLE, stroke_width=6)
        wl = T("waitpid(pid, &st, 0)  blocks", 17, BLUE, mono=True).next_to(pwait, UP, buff=0.12)
        el = T("exit(7)", 17, PURPLE, mono=True).next_to(cline.get_end(), DOWN, buff=0.12)
        rl = T("returns pid, st", 17, GREEN, mono=True).next_to(pline2.get_start(), DOWN, buff=0.15).shift(RIGHT * 1.7)
        pl.next_to(pline1, LEFT, buff=0.15)
        cl.next_to(cline, LEFT, buff=0.15)
        tl = VGroup(pl, cl, pline1, pwait, pline2, cline, wl, el, rl)
        tab = VGroup(*[VGroup(T(a, 20, YELLOW, mono=True), T(d, 19, FG)).arrange(RIGHT, buff=0.25)
                       for a, d in (("pid > 0  ", "that one child"),
                                    ("pid = -1 ", "any child"),
                                    ("0, < -1  ", "a process group (job control)"))]).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        nh = chip("WNOHANG: no child exited yet -> returns 0 at once", GREEN, 18)
        ec = chip("no children left -> -1, errno ECHILD", RED, 18)
        stt = chip("int st: how the child ended", PURPLE, 18)
        notes = VGroup(nh, ec, stt).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        low = VGroup(tab, notes).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        fit(VGroup(tl, low).arrange(DOWN, buff=0.6), t)
        up = Line(cline.get_end(), pline2.get_start(), color=GREEN, stroke_width=3)
        self.add(t)
        self.L(0, FadeIn(pl), Create(pline1), [FadeIn(cl), Create(cline), FadeIn(el)], [Create(pwait), FadeIn(wl)])
        self.L(1, [Create(up), Create(pline2), FadeIn(rl)], FadeIn(tab[0]), FadeIn(tab[1]))
        self.L(2, FadeIn(tab[2], shift=UP * 0.2))
        self.L(3, FadeIn(nh, shift=LEFT * 0.2))
        self.L(4, FadeIn(ec, shift=LEFT * 0.2))
        self.L(5, FadeIn(stt, shift=LEFT * 0.2), Indicate(rl, color=GREEN))


# ---------------------------------------------------------------- status
ST_OUT = ["$ ./status | cat",
          "exit(3)    status 0x0300: exited, code 3",
          "exit(258)  status 0x0200: exited, code 2",
          "NULL read  status 0x008b: signal 11 (Segmentation fault)",
          "SIGKILL    status 0x0009: signal 9 (Killed)"]


class Status(Sec):
    SID = "status"

    def body(self):
        t = title("Decoding the wait status")
        macros = VGroup(*[T(s, 20, c, mono=True) for s, c in (
            ("WIFEXITED(st)   -> WEXITSTATUS(st)", GREEN),
            ("WIFSIGNALED(st) -> WTERMSIG(st)", RED))]).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        tm = term(ST_OUT, 19, head=ENV)
        hi = box("03", 2.8, 0.8, GREEN, size=26)
        lo = box("00", 2.8, 0.8, DIM, size=26)
        bytes_ = VGroup(hi, lo).arrange(RIGHT, buff=0)
        hl_ = T("bits 15..8: exit code", 16, GREEN).next_to(hi, DOWN, buff=0.12)
        ll_ = T("bit 7: core, 6..0: signal", 16, RED).next_to(lo, DOWN, buff=0.12)
        bh = T("status (low 16 bits)", 17, DIM).next_to(bytes_, UP, buff=0.12)
        bg = VGroup(bh, bytes_, hl_, ll_)
        cut = chip("258 = 0x102 -> only 0x02 survives", YELLOW, 18)
        core = chip("0x8b = 0x80 core flag + 11", RED, 18)
        side = VGroup(cut, core).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        low = VGroup(bg, side).arrange(RIGHT, buff=0.8)
        fit(VGroup(macros, tm, low).arrange(DOWN, buff=0.35), t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(macros, shift=UP * 0.2), FadeIn(tm))
        b = hl(macros[0], GREEN, buff=0.04)
        self.L(1, Create(b), FadeIn(bh), FadeIn(bytes_), FadeIn(hl_), FadeIn(ll_))
        self.L(2, show(tm, 1, 2), swap(b, hl(tm.lines[1], GREEN, buff=0.02)), Indicate(hi, color=GREEN))
        self.L(3, show(tm, 2, 3), swap(b, hl(tm.lines[2], YELLOW, buff=0.02)), set_label(hi, "02", 26), FadeIn(cut, shift=LEFT * 0.2))
        self.L(4, show(tm, 3, 4), swap(b, hl(tm.lines[3], RED, buff=0.02)), set_label(hi, "00", 26), set_label(lo, "8b", 26, RED),
               lo[0].animate.set_stroke(RED), hi[0].animate.set_stroke(DIM))
        self.L(5, FadeIn(core, shift=LEFT * 0.2), show(tm, 4, 5), swap(b, hl(tm.lines[4], RED, buff=0.02)), set_label(lo, "09", 26, RED))


# ---------------------------------------------------------------- zombie
ZB_OUT = ["$ ./zombie | cat",
          "child 1140 has exited, the parent has not waited:",
          "    PID    PPID STAT COMMAND",
          "   1138    1083 S+   zombie",
          "   1140    1138 Z+   zombie",
          "   1141    1138 S+   sh",
          "waitpid -> exit code 7. After the wait:",
          "    PID    PPID STAT COMMAND",
          "   1138    1083 S+   zombie",
          "   1143    1138 S+   sh"]


class Zombie(Sec):
    SID = "zombie"

    def body(self):
        t = title("Zombies")
        tm = term(ZB_OUT, 18, head=ENV + "  (sh = system(\"ps ...\"))")
        par = node("parent 1138", "sleep(1), then waitpid", BLUE, 3.4, 0.9)
        kid = node("child 1140", "_exit(7)", PURPLE, 3.4, 0.9)
        diag = VGroup(par, kid).arrange(DOWN, buff=0.9)
        kept = chip("kept: PID, exit status, resource usage", YELLOW, 17)
        rcol = VGroup(diag, kept).arrange(DOWN, buff=0.4)
        leak = chip("never waiting = zombies pile up in the process table, until fork fails", RED, 18)
        fit(VGroup(VGroup(tm, rcol).arrange(RIGHT, buff=0.5), leak).arrange(DOWN, buff=0.3), t)
        a = arrow(par, kid, PURPLE, how="down")
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(par), GrowArrow(a), FadeIn(kid),
               [kid[0].animate.set_stroke(DIM).set_fill(opacity=0.3), set_label(kid, "zombie 1140", 20, DIM)])
        self.L(1, FadeIn(kept, shift=UP * 0.2))
        self.L(2, FadeIn(tm), Indicate(par, color=BLUE))
        b = hl(tm.lines[4], RED, buff=0.02)
        self.L(3, show(tm, 1, 6), Create(b))
        self.L(4, show(tm, 6, 10), swap(b, hl(VGroup(*tm.lines[7:10]), GREEN, buff=0.02)), FadeOut(kid), FadeOut(a))
        self.L(5, FadeIn(leak, shift=UP * 0.2))


# ---------------------------------------------------------------- orphan
OR_OUT = ["$ ./orphan | cat",
          "grandparent: pid=1145",
          "grandchild : ppid=1147 (the middle process)",
          "grandchild : 1147 is gone, ppid=1081 (Relay(1083))",
          "grandparent: waitpid(-1, WNOHANG) -> -1",
          "$ ./orphan sub | cat",
          "grandparent: pid=1152",
          "grandchild : ppid=1154 (the middle process)",
          "grandchild : 1154 is gone, ppid=1152 (orphan)",
          "grandparent: waitpid(-1, WNOHANG) -> 1155"]


class Orphan(Sec):
    SID = "orphan"

    def body(self):
        t = title("Orphans are adopted")
        tm = term(OR_OUT, 17, head=ENV)
        relay = node("Relay  1081", "WSL helper, /init", GREEN, 2.5, 0.8, 18)
        gp = node("grandparent", "1145", BLUE, 2.5, 0.8, 18)
        mid = node("middle", "1147", PURPLE, 2.5, 0.8, 18)
        gc = node("grandchild", None, YELLOW, 2.5, 0.7, 18)
        top = VGroup(relay, gp).arrange(RIGHT, buff=0.5)
        mid.next_to(gp, DOWN, buff=0.8)
        gc.next_to(mid, DOWN, buff=0.8).set_x(top.get_x())
        diag = VGroup(top, mid, gc)
        rule = chip("new parent: init, or the nearest subreaper ancestor", YELLOW, 18)
        sub = T("prctl(PR_SET_CHILD_SUBREAPER, 1)", 18, YELLOW, mono=True)
        rcol = VGroup(diag, sub).arrange(DOWN, buff=0.35)
        fit(VGroup(VGroup(tm, rcol).arrange(RIGHT, buff=0.5), rule).arrange(DOWN, buff=0.3), t)
        a1 = arrow(gp, mid, PURPLE, how="down")
        a2 = Line(mid.get_bottom(), gc.get_top(), color=YELLOW, stroke_width=4)
        a_relay = Line(relay.get_bottom(), gc.get_top(), color=GREEN, stroke_width=4)
        a_gp = Line(gp.get_bottom(), gc.get_top(), color=BLUE, stroke_width=4)
        notpid1 = chip("not PID 1 -> must be a subreaper", GREEN, 16)
        notpid1.move_to(sub)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(gp), FadeIn(mid), GrowArrow(a1), [FadeIn(gc), Create(a2)])
        self.L(1, FadeIn(rule, shift=UP * 0.2))
        self.L(2, FadeIn(tm), show(tm, 0, 3))
        self.L(3, [FadeOut(mid), FadeOut(a1), FadeOut(a2)], [FadeIn(relay), Create(a_relay)], show(tm, 3, 4))
        b = hl(tm.lines[3], GREEN, buff=0.02)
        self.L(4, Create(b), FadeIn(notpid1, shift=DOWN * 0.1))
        # run 2: subreaper
        self.L(5, FadeIn(sub, shift=UP * 0.2), set_sub(gp, "1152"), [relay.animate.set_opacity(0.3), FadeOut(a_relay), FadeOut(notpid1)],
               show(tm, 4, 9), swap(b, hl(tm.lines[8], BLUE, buff=0.02)), Create(a_gp))
        self.L(6, show(tm, 9, 10), swap(b, hl(tm.lines[9], BLUE, buff=0.02)), Indicate(gp, color=BLUE))


# ---------------------------------------------------------------- states
class States(Sec):
    SID = "states"

    def body(self):
        t = title("Process states  (/proc/<pid>/stat, field 3)")
        r = node("R", "running / runnable", GREEN, 2.8, 0.9, 30)
        s = node("S", "interruptible sleep", BLUE, 2.8, 0.9, 30)
        d = node("D", "uninterruptible (disk)", YELLOW, 2.8, 0.9, 30)
        tt = node("T", "stopped by a signal", PURPLE, 2.8, 0.9, 30)
        z = node("Z", "zombie: not reaped", RED, 2.8, 0.9, 30)
        x = node("X", "dead (never seen)", DIM, 2.8, 0.9, 30)
        r.move_to([-1.2, 0.2, 0])
        s.move_to([-5.0, 1.6, 0])
        d.move_to([-5.0, -1.2, 0])
        tt.move_to([2.6, 1.6, 0])
        z.move_to([2.6, -1.2, 0])
        x.move_to([5.6, 0.2, 0])
        allg = VGroup(r, s, d, tt, z, x)
        plus = chip("ps STAT '+': in the foreground process group of its terminal", DIM, 18)
        fit(VGroup(allg, plus).arrange(DOWN, buff=0.35), t)
        ars = VGroup(arrow(r, s, BLUE), arrow(r, d, YELLOW), arrow(r, tt, PURPLE), arrow(r, z, RED), arrow(z, x, DIM))
        back = VGroup(arrow(s, r, BLUE), arrow(d, r, YELLOW), arrow(tt, r, PURPLE))
        for a in back:
            a.shift(DOWN * 0.15)
        for a in ars[:3]:
            a.shift(UP * 0.15)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, FadeIn(s), GrowArrow(ars[0]), GrowArrow(back[0]))
        self.L(2, [FadeIn(d), GrowArrow(ars[1]), GrowArrow(back[1])], [FadeIn(tt), GrowArrow(ars[2]), GrowArrow(back[2])])
        self.L(3, [FadeIn(z), GrowArrow(ars[3])], [FadeIn(x), GrowArrow(ars[4])])
        self.L(4, FadeIn(plus, shift=UP * 0.2))


# ---------------------------------------------------------------- minish code
MS1 = ["for (;;) {",
       '    printf("minish$ ");',
       "    fflush(stdout);",
       "    if (!fgets(line, sizeof line, stdin))",
       "        break;                       // end of input",
       "    char* argv[64];",
       "    int argc = 0;",
       '    for (char* w = strtok(line, " \\t\\n"); w;',
       '         w = strtok(NULL, " \\t\\n"))',
       "        argv[argc++] = w;",
       "    argv[argc] = NULL;",
       "    if (argc == 0) continue;",
       '    if (strcmp(argv[0], "exit") == 0)',
       "        break;                       // a builtin"]
MS2 = ["    pid_t pid = fork();",
       '    if (pid < 0) { perror("fork"); continue; }',
       "    if (pid == 0) {                  // child",
       "        execvp(argv[0], argv);",
       '        fprintf(stderr, "minish: %s: %s\\n",',
       "                argv[0], strerror(errno));",
       "        _exit(127);                  // exec failed",
       "    }",
       "    int st;                          // parent",
       "    while (waitpid(pid, &st, 0) < 0",
       "           && errno == EINTR) {}",
       "    if (WIFEXITED(st)) printf(...);",
       "    else if (WIFSIGNALED(st)) printf(...);",
       "}"]


class MinishCode(Sec):
    SID = "minish_code"

    def body(self):
        t = title("minish: fork + exec + wait")
        c1 = code(MS1, 19, head="demo/minish.c (1/2, simplified: argc < 63 check omitted)", language="c")
        c2 = code(MS2, 19, head="demo/minish.c (2/2, simplified: printf arguments omitted)", language="c")
        steps = VGroup(*[chip(s, c, 18) for s, c in (
            ("prompt + read", BLUE), ("split into argv", BLUE), ("builtin?", YELLOW),
            ("fork", GREEN), ("child: exec", PURPLE), ("parent: wait", GREEN))]).arrange(DOWN, buff=0.18)
        for s_ in steps:
            s_.set_opacity(0.25)
        row = VGroup(c1, steps).arrange(RIGHT, buff=0.5)
        w0 = c1.width
        fit(row, t)
        c2.scale(c1.width / w0).move_to(c1, aligned_edge=UP + LEFT)
        self.add(t)
        self.L(0, FadeIn(c1, shift=UP * 0.2), FadeIn(steps))
        b = hl(VGroup(*c1.lines[0:5]), buff=0.02)
        self.L(1, Create(b), steps[0].animate.set_opacity(1))
        self.L(2, swap(b, hl(VGroup(*c1.lines[5:11]), buff=0.02)), steps[1].animate.set_opacity(1))
        self.L(3, swap(b, hl(VGroup(*c1.lines[12:14]), YELLOW, buff=0.02)), steps[2].animate.set_opacity(1))
        b2 = hl(VGroup(*c2.lines[2:7]), PURPLE, buff=0.02)
        self.L(4, [FadeOut(c1), FadeOut(b), FadeIn(c2)], [Create(b2), steps[3].animate.set_opacity(1), steps[4].animate.set_opacity(1)])
        self.L(5, swap(b2, hl(VGroup(*c2.lines[8:13]), GREEN, buff=0.02)), steps[5].animate.set_opacity(1))


# ---------------------------------------------------------------- minish mistakes
class MinishMistake(Sec):
    SID = "minish_mistake"

    def body(self):
        t = title("Two lines that matter")
        sh1 = node("minish", "reads stdin", BLUE, 2.6, 0.8)
        sh2 = node("child: exec failed", "no _exit: back in the loop", RED, 3.6, 0.8, 18)
        inp = node("stdin", "the same input", DIM, 2.4, 0.8)
        top = VGroup(sh1, sh2).arrange(RIGHT, buff=0.6)
        bad = VGroup(top, inp).arrange(DOWN, buff=0.7)
        codes = VGroup(*[VGroup(T(a, 26, c, mono=True, weight="BOLD"), T(d, 19, FG)).arrange(RIGHT, buff=0.25)
                         for a, d, c in (("127", "command not found", YELLOW), ("126", "found, not executable", YELLOW))]
                       ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        up = VGroup(bad, codes).arrange(RIGHT, buff=1.0)
        flow = VGroup(*[chip(s, c, 18) for s, c in (
            ("fork()", GREEN), ("dup2: redirections", BLUE), ("reset signals", BLUE), ("exec()", PURPLE))]
                      ).arrange(RIGHT, buff=0.5)
        fh = T("in the child, between fork and exec:", 18, DIM)
        why = chip("two calls = room to prepare the child; the parent is untouched", GREEN, 20)
        low = VGroup(fh, flow, why).arrange(DOWN, buff=0.3)
        fit(VGroup(up, low).arrange(DOWN, buff=0.5), t)
        ai = [arrow(inp, sh1, DIM, how="up"), arrow(inp, sh2, DIM, how="up")]
        fa = [arrow(flow[i], flow[i + 1], DIM) for i in range(3)]
        self.add(t)
        self.L(0, [FadeIn(sh1), FadeIn(inp), GrowArrow(ai[0])])
        self.L(1, FadeIn(sh2, shift=LEFT * 0.2), GrowArrow(ai[1]))
        self.L(2, FadeIn(codes, shift=LEFT * 0.2))
        self.L(3, FadeIn(fh), LaggedStart(*[FadeIn(f) for f in flow], lag_ratio=0.3, run_time=1.4), [GrowArrow(a) for a in fa])
        self.L(4, FadeIn(why, shift=UP * 0.2))


# ---------------------------------------------------------------- minish run
MR_IN = ["echo hello world", "ls -d /etc /nope", "nosuchcmd", "sleep 31", "exit"]
MR_OUT = ["$ ./minish < input.txt",
          "minish$ hello world",
          "[pid 1169 exited with 0]",
          "minish$ ls: cannot access '/nope': No such file or directory",
          "/etc",
          "[pid 1170 exited with 2]",
          "minish$ minish: nosuchcmd: No such file or directory",
          "[pid 1171 exited with 127]",
          "minish$ [pid 1172 killed by signal 15]",
          "minish$"]


class MinishRun(Sec):
    SID = "minish_run"

    def body(self):
        t = title("minish, running")
        inp = code(MR_IN, 19, head="input.txt (from run.sh)", language="text")
        tm = term(MR_OUT, 18, head=ENV + "  (sleep killed by pkill after 1 s)")
        fit(VGroup(inp, tm).arrange(RIGHT, buff=0.5, aligned_edge=UP), t)
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*inp.lines[0:5]), buff=0.02)
        self.L(0, FadeIn(inp, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(1, show(tm, 1, 3), swap(b, VGroup(hl(inp.lines[0], buff=0.02), hl(tm.lines[2], GREEN, buff=0.02))))
        self.L(2, show(tm, 3, 6), swap(b, VGroup(hl(inp.lines[1], buff=0.02), hl(tm.lines[5], YELLOW, buff=0.02))))
        self.L(3, show(tm, 6, 8), swap(b, VGroup(hl(inp.lines[2], buff=0.02), hl(tm.lines[7], RED, buff=0.02))))
        self.L(4, show(tm, 8, 9), swap(b, VGroup(hl(inp.lines[3], buff=0.02), hl(tm.lines[8], RED, buff=0.02))))
        self.L(5, show(tm, 9, 10), swap(b, VGroup(hl(inp.lines[4], buff=0.02), hl(tm.lines[9], GREEN, buff=0.02))))


# ---------------------------------------------------------------- minish strace
MS_ST = ["$ printf 'true\\nexit\\n' | strace -f \\",
         "    -e trace=clone,clone3,execve,wait4,exit_group ./minish",
         "clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|",
         "      CLONE_CHILD_SETTID|SIGCHLD, ...) = 1178",
         "[pid  1177] wait4(1178,  <unfinished ...>",
         '[pid  1178] execve("/usr/local/sbin/true", ...) = -1 ENOENT',
         "    ... (2 more ENOENT)",
         '[pid  1178] execve("/usr/bin/true", ["true"], ...) = 0',
         "[pid  1178] exit_group(0)               = ?",
         "<... wait4 resumed>[{WIFEXITED(s) && WEXITSTATUS(s) == 0}],",
         "                   0, NULL) = 1178",
         "--- SIGCHLD {si_signo=SIGCHLD, si_code=CLD_EXITED, ...} ---"]


class MinishStrace(Sec):
    SID = "minish_strace"

    def body(self):
        t = title("The system calls behind one command")
        tm = term(MS_ST, 18, head="bash  (WSL2 Ubuntu 24.04, strace 6.8; shortened and wrapped)")
        fit(tm, t)
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[2:4]), GREEN, buff=0.02)
        self.L(1, show(tm, 2, 4), Create(b))
        self.L(2, show(tm, 4, 5), swap(b, hl(tm.lines[4], BLUE, buff=0.02)))
        self.L(3, show(tm, 5, 8), swap(b, hl(VGroup(*tm.lines[5:8]), PURPLE, buff=0.02)))
        self.L(4, show(tm, 8, 11), swap(b, hl(VGroup(*tm.lines[8:11]), GREEN, buff=0.02)))
        self.L(5, show(tm, 11, 12), swap(b, hl(tm.lines[11], YELLOW, buff=0.02)))


# ---------------------------------------------------------------- rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("Rules to take away")
        rows = [("check fork() for -1; 0 means you are the child", GREEN),
                ("fflush before fork; a child without exec ends with _exit", YELLOW),
                ("after exec, always handle failure (exit 127)", RED),
                ("reap every child; decode st with the W macros", BLUE),
                ("O_CLOEXEC: children inherit only what they should", PURPLE)]
        g = bullets(rows, 24)
        g.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(g, t, buff=0.4)
        self.add(t)
        self.L(0, 0.2)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("fork", "copy of the caller: child PID in the parent, 0 in the child", GREEN),
                ("copy-on-write", "fork is cheap; a page is copied when written", BLUE),
                ("exec", "new program, same process, PID and open fds", YELLOW),
                ("wait", "collect the status; until then, a zombie", RED),
                ("shell", "fork, exec in the child, wait in the parent", PURPLE)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.8, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  linux04: signals, and a clean shutdown on SIGTERM", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4), t, buff=0.35)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
