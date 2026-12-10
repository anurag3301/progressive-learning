"""linux05 scenes. Terminal text is copied from a real run of demo/run.sh on a
small VPS (Ubuntu 24.04, kernel 6.8, gcc 13.3, strace 6.8); the raw run is in
demo/out/run.txt. Shortened panels say so in their command line or head."""
import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, Cross, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Transform, TransformFromCopy,
    VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, cells, chip, code,
    hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3)"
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


def rows(items, size=24, buff=0.28):
    g = VGroup()
    for c, s in items:
        g.add(VGroup(T("■", size - 6, c), T(s, size)).arrange(RIGHT, buff=0.25))
    return g.arrange(DOWN, buff=buff, aligned_edge=LEFT)


def pipe_cells(n=8, vals=None, color=BLUE, w=0.55):
    return cells(vals if vals else [" "] * n, w=w, h=0.55, color=color, size=18)


def harrow(a, b, color=DIM):
    return Arrow(a, b, buff=0.08, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.2)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  05", 20, BLUE, weight="BOLD")
        big = T("Pipes, FIFOs and IPC", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        sig = chip("signals: a number, almost no data", DIM, 22)
        today = chip("today: real bytes between processes", GREEN, 22)
        sh = T("$ ls /etc | wc -l", 34, YELLOW, mono=True)
        r1 = VGroup(*[chip(s, BLUE, 20) for s in ("pipe()", "end of file", "ls | wc by hand")]).arrange(RIGHT, buff=0.25)
        r2 = VGroup(*[chip(s, PURPLE, 20) for s in ("capacity", "atomic writes", "SIGPIPE", "stdio buffering")]).arrange(RIGHT, buff=0.25)
        r3 = VGroup(*[chip(s, YELLOW, 20) for s in ("FIFOs", "a tour of IPC")]).arrange(RIGHT, buff=0.25)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, sig, today, sh, r1, r2, r3, env).arrange(DOWN, buff=0.22)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT, run_time=0.5),
               FadeIn(sig, shift=UP * 0.2))
        self.L(1, FadeIn(today, shift=UP * 0.2))
        self.L(2, FadeIn(sh, shift=UP * 0.2), Indicate(sh, color=YELLOW))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in r1], lag_ratio=0.3, run_time=1.2))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in r2], lag_ratio=0.3, run_time=1.2))
        self.L(5, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in r3], lag_ratio=0.3, run_time=0.8))
        self.L(6, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- idea
class Idea(Sec):
    SID = "idea"

    def body(self):
        t = title("A pipe: a kernel buffer with two ends")
        buf = pipe_cells(8, list("hello   "))
        klab = T("kernel buffer", 18, DIM).next_to(buf, UP, buff=0.12)
        w = box("writer", 2.0, 0.9, YELLOW)
        r = box("reader", 2.0, 0.9, GREEN)
        diag = VGroup(w, VGroup(klab, buf), r).arrange(RIGHT, buff=1.2)
        notes = VGroup(
            chip("one-way: two directions need two pipes", PURPLE, 21),
            chip("a byte stream: no record of where a write ended", YELLOW, 21),
            chip("both ends are file descriptors: read, write, close", BLUE, 21),
        ).arrange(DOWN, buff=0.22)
        shell = VGroup(box("ls", 1.6, 0.7, DIM, size=22), T("stdout  ->  pipe  ->  stdin", 22, GREEN, mono=True),
                       box("wc -l", 1.6, 0.7, DIM, size=22)).arrange(RIGHT, buff=0.4)
        allg = VGroup(diag, notes, shell).arrange(DOWN, buff=0.45)
        fit(allg, t)
        a1 = harrow(w.get_right(), buf.get_left(), YELLOW)
        a2 = harrow(buf.get_right(), r.get_left(), GREEN)
        f1 = T("fd[1]", 18, YELLOW, mono=True).next_to(a1, DOWN, buff=0.1)
        f0 = T("fd[0]", 18, GREEN, mono=True).next_to(a2, DOWN, buff=0.1)
        self.add(t)
        self.L(0, [FadeIn(buf), FadeIn(klab)])
        self.L(1, [FadeIn(w), FadeIn(r)], [GrowArrow(a1), GrowArrow(a2), FadeIn(f1), FadeIn(f0)])
        self.L(2, FadeIn(notes[0], shift=UP * 0.2))
        self.L(3, FadeIn(notes[1], shift=UP * 0.2))
        self.L(4, FadeIn(notes[2], shift=UP * 0.2))
        self.L(5, FadeIn(shell, shift=UP * 0.2))


# ---------------------------------------------------------------- basic
BASIC_C = ["int fd[2];",
           "pipe(fd);              // fd[0] read end, fd[1] write end",
           "readlink(\"/proc/self/fd/N\", ...);    // for both fds",
           "fstat(fd[0], &st);     // S_ISFIFO(st.st_mode)?",
           "write(fd[1], \"hello\", 5);",
           "read(fd[0], buf, 16);",
           "write(fd[0], \"x\", 1);  // the wrong end"]
BASIC_O = ["$ ./basic",
           "pipe() gave read end fd[0]=3, write end fd[1]=4",
           "/proc/self/fd/3 -> pipe:[1771628]",
           "/proc/self/fd/4 -> pipe:[1771628]",
           "S_ISFIFO(fd[0]) = 1",
           "write(fd[1], \"hello\", 5) = 5",
           "read(fd[0], buf, 16) = 5: \"hello\"",
           "write(fd[0], \"x\", 1) = -1 (Bad file descriptor)"]


class Basic(Sec):
    SID = "basic"

    def body(self):
        t = title("One pipe, one process")
        c = code(BASIC_C, 20, head="demo/basic.c (simplified excerpt)")
        tm = term(BASIC_O, 20, head=ENV)
        allg = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(allg, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(c.lines[1])
        self.L(1, Create(b))
        self.L(2, show(tm, 1, 2), swap(b, hl(tm.lines[1])))
        self.L(3, show(tm, 2, 4), swap(b, VGroup(hl(c.lines[2]), hl(VGroup(*tm.lines[2:4]), GREEN))))
        self.L(4, show(tm, 4, 5), swap(b, VGroup(hl(c.lines[3]), hl(tm.lines[4], PURPLE))))
        self.L(5, show(tm, 5, 7), swap(b, VGroup(hl(VGroup(*c.lines[4:6])), hl(VGroup(*tm.lines[5:7]), GREEN))))
        self.L(6, show(tm, 7, 8), swap(b, VGroup(hl(c.lines[6], RED), hl(tm.lines[7], RED))))


# ---------------------------------------------------------------- fork
class Fork(Sec):
    SID = "fork"

    def body(self):
        t = title("fork: both processes hold both ends")
        buf = pipe_cells(8)
        wl = T("write end", 18, YELLOW).next_to(buf, DOWN, buff=0.12).align_to(buf, LEFT)
        rl = T("read end", 18, GREEN).next_to(buf, DOWN, buff=0.12).align_to(buf, RIGHT)
        pg = VGroup(buf, wl, rl).move_to(UP * 0.1)
        par = box("parent", 2.4, 0.9, YELLOW).move_to(LEFT * 4.2 + UP * 1.7)
        chi = box("child", 2.4, 0.9, GREEN).move_to(RIGHT * 4.2 + UP * 1.7)
        wpt, rpt = buf.get_corner(UP + LEFT) + RIGHT * 0.3, buf.get_corner(UP + RIGHT) + LEFT * 0.3
        pw = Arrow(par.get_bottom(), wpt, buff=0.1, color=YELLOW, stroke_width=4)
        pr = Arrow(par.get_bottom(), rpt, buff=0.1, color=DIM, stroke_width=3)
        cw = Arrow(chi.get_bottom(), wpt, buff=0.1, color=DIM, stroke_width=3)
        cr = Arrow(chi.get_bottom(), rpt, buff=0.1, color=GREEN, stroke_width=4)
        cp = T("copy of the fd table", 18, DIM).next_to(chi, UP, buff=0.12)
        c1 = chip("parent: close(fd[0])", YELLOW, 20)
        c2 = chip("child: close(fd[1])", GREEN, 20)
        cc = VGroup(c1, c2).arrange(RIGHT, buff=0.5).next_to(pg, DOWN, buff=0.4)
        one = chip("parent -> child, one way", BLUE, 22).next_to(cc, DOWN, buff=0.3)
        eof = chip("closing the unused ends decides when EOF comes", RED, 22).move_to(one)
        self.add(t)
        self.L(0, FadeIn(par), FadeIn(pg))
        self.L(1, TransformFromCopy(par, chi), FadeIn(cp))
        self.L(2, LaggedStart(GrowArrow(pw), GrowArrow(pr), GrowArrow(cw), GrowArrow(cr), lag_ratio=0.2, run_time=1.2))
        self.L(3, [FadeOut(pr), FadeOut(cw), FadeIn(c1), FadeIn(c2)])
        self.L(4, FadeIn(one, shift=UP * 0.2), Indicate(buf, color=BLUE))
        self.L(5, [FadeOut(one), FadeIn(eof)])


# ---------------------------------------------------------------- eof
EOF_C = ["if (pid == 0) {                  // child: the reader",
         "    if (!leak) close(fd[1]);     // drop our write end",
         "    while ((n = read(fd[0], buf, 64)) > 0)",
         "        printf(\"child: read %zd bytes\\n\", n);",
         "    printf(\"child: read returned %zd -> EOF ...\", n);",
         "    _exit(0);",
         "}",
         "close(fd[0]);                    // parent: the writer",
         "write(fd[1], \"first line\\n\", 11);",
         "write(fd[1], \"second line\\n\", 12);",
         "close(fd[1]);"]
EOF_O = ["$ ./eof",
         "child: read 23 bytes",
         "child: read returned 0 -> EOF after 23 bytes",
         "parent: wrote 23 bytes and closed its write end",
         "parent: child exited",
         "$ timeout 3 ./eof leak; echo \"exit status $?\"",
         "child: read 23 bytes",
         "parent: wrote 23 bytes and closed its write end",
         "exit status 124"]


class Eof(Sec):
    SID = "eof"

    def body(self):
        t = title("End of file needs every write end closed")
        rule = chip("read() = 0  only when empty AND no write end is open anywhere", YELLOW, 21)
        c = code(EOF_C, 20, head="demo/eof.c (excerpt)")
        tm = term(EOF_O, 21, head=ENV)
        g1 = VGroup(rule, c).arrange(DOWN, buff=0.3)
        fit(g1, t)
        g2 = VGroup(rule.copy(), tm).arrange(DOWN, buff=0.3)
        fit(g2, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(rule, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[7:11]))
        self.L(2, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(3, [FadeOut(c), FadeOut(b), FadeIn(tm)], show(tm, 1, 5))
        b2 = hl(VGroup(*tm.lines[1:3]), GREEN)
        self.L(4, Create(b2), show(tm, 5, 8))
        self.L(5, swap(b2, hl(tm.lines[6], RED)))
        self.L(6, show(tm, 8, 9), swap(b2, hl(tm.lines[8], RED)))


# ---------------------------------------------------------------- ls | wc code
LSWC_C = ["int fd[2];",
          "pipe(fd);",
          "pid_t left = fork();",
          "if (left == 0) {                       // child 1: ls",
          "    dup2(fd[1], STDOUT_FILENO);",
          "    close(fd[0]); close(fd[1]);",
          "    execlp(\"ls\", \"ls\", \"/etc\", (char*)NULL);",
          "}",
          "pid_t right = fork();",
          "if (right == 0) {                      // child 2: wc",
          "    dup2(fd[0], STDIN_FILENO);",
          "    close(fd[0]); close(fd[1]);",
          "    execlp(\"wc\", \"wc\", \"-l\", (char*)NULL);",
          "}",
          "close(fd[0]); close(fd[1]);            // parent",
          "waitpid(left, &st, 0); waitpid(right, &st, 0);"]


class LswcCode(Sec):
    SID = "lswc_code"

    def body(self):
        t = title("ls /etc | wc -l, by hand")
        c = code(LSWC_C, 19, head="demo/lswc.c (excerpt: error checks and prints dropped)")
        ls = box("ls", 1.8, 0.75, YELLOW)
        pp = box("pipe", 1.8, 0.75, BLUE)
        wc = box("wc -l", 1.8, 0.75, GREEN)
        col = VGroup(ls, pp, wc).arrange(DOWN, buff=0.9)
        allg = VGroup(c, col).arrange(RIGHT, buff=0.7)
        fit(allg, t)
        a1 = Arrow(ls.get_bottom(), pp.get_top(), buff=0.08, color=YELLOW, stroke_width=4)
        a2 = Arrow(pp.get_bottom(), wc.get_top(), buff=0.08, color=GREEN, stroke_width=4)
        l1 = T("fd 1", 18, YELLOW, mono=True).next_to(a1, RIGHT, buff=0.1)
        l2 = T("fd 0", 18, GREEN, mono=True).next_to(a2, RIGHT, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:4]))
        self.L(1, Create(b), FadeIn(pp))
        self.L(2, swap(b, hl(c.lines[4], YELLOW)), [FadeIn(ls), GrowArrow(a1), FadeIn(l1)])
        self.L(3, swap(b, hl(c.lines[5], YELLOW)))
        self.L(4, swap(b, hl(c.lines[6], YELLOW)), Indicate(ls, color=YELLOW))
        self.L(5, swap(b, hl(VGroup(*c.lines[9:13]), GREEN)), [FadeIn(wc), GrowArrow(a2), FadeIn(l2)])
        self.L(6, swap(b, hl(VGroup(*c.lines[14:16]), PURPLE)))


# ---------------------------------------------------------------- ls | wc run
RUN1 = ["$ ls /etc | wc -l",
        "206",
        "$ ./lswc",
        "206",
        "ls exited with 0",
        "wc exited with 0"]
STR_O = ["$ strace -ff -o tr -e trace=pipe2,dup2,execve,wait4 ./lswc   # shortened",
         "== tr.313271 (parent)",
         "pipe2([3, 4], 0)                        = 0",
         "wait4(313272, [{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 313272",
         "wait4(313273, [{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 313273",
         "== tr.313272 (child 1)",
         "dup2(4, 1)                              = 1",
         "execve(\"/usr/bin/ls\", [\"ls\", \"/etc\"], envp) = 0",
         "== tr.313273 (child 2)",
         "dup2(3, 0)                              = 0",
         "execve(\"/usr/bin/wc\", [\"wc\", \"-l\"], envp) = 0"]


class LswcRun(Sec):
    SID = "lswc_run"

    def body(self):
        t = title("Same answer as the shell")
        t1 = term(RUN1, 22, head=ENV)
        fit(t1, t)
        t2 = term(STR_O, 19, head=ENV + ", strace 6.8")
        warn = chip("parent forgets close(fd[1])  ->  wc waits forever", RED, 21)
        g2 = VGroup(t2, warn).arrange(DOWN, buff=0.3)
        fit(g2, t)
        reveal(t1, 1)
        reveal(t2, 1)
        self.add(t)
        self.L(0, FadeIn(t1), show(t1, 1, 4))
        self.L(1, show(t1, 4, 6))
        self.L(2, [FadeOut(t1), FadeIn(t2)])
        b = hl(VGroup(*t2.lines[1:5]))
        self.L(3, show(t2, 1, 5), Create(b))
        self.L(4, show(t2, 5, 8), swap(b, hl(VGroup(*t2.lines[6:8]), YELLOW)))
        self.L(5, show(t2, 8, 11), swap(b, hl(VGroup(*t2.lines[9:11]), GREEN)))
        self.L(6, FadeOut(b), FadeIn(warn, shift=UP * 0.2))


# ---------------------------------------------------------------- blocking
class Blocking(Sec):
    SID = "blocking"

    def body(self):
        t = title("Blocking: flow control for free")
        buf = pipe_cells(8)
        full = pipe_cells(8, ["x"] * 8, PURPLE).move_to(buf)
        w = box("writer", 2.0, 0.9, YELLOW)
        r = box("reader", 2.0, 0.9, GREEN)
        diag = VGroup(w, buf, r).arrange(RIGHT, buff=1.0)
        rb = T("empty: read() blocks", 20, GREEN)
        wb = T("full: write() blocks", 20, YELLOW)
        notes = VGroup(chip("a fast producer slows to the speed of its consumer", BLUE, 21),
                       chip("O_NONBLOCK: return at once with EAGAIN", PURPLE, 21),
                       chip("-> lets us measure the capacity", DIM, 21)).arrange(DOWN, buff=0.22)
        allg = VGroup(diag, VGroup(rb, wb).arrange(RIGHT, buff=2.5), notes).arrange(DOWN, buff=0.45)
        fit(allg, t)
        full.move_to(buf)
        rb.next_to(r, DOWN, buff=0.3)
        wb.next_to(w, DOWN, buff=0.3)
        self.add(t)
        self.L(0, [FadeIn(w), FadeIn(buf), FadeIn(r)])
        self.L(1, FadeIn(rb), Indicate(r, color=GREEN))
        self.L(2, LaggedStart(*[FadeIn(x) for x in full], lag_ratio=0.15, run_time=1.0), FadeIn(wb))
        self.L(3, FadeIn(notes[0], shift=UP * 0.2))
        self.L(4, FadeIn(notes[1], shift=UP * 0.2))
        self.L(5, FadeIn(notes[2], shift=UP * 0.2))


# ---------------------------------------------------------------- capacity
CAP_C = ["pipe2(fd, O_NONBLOCK);",
         "while (write(fd[1], \"x\", 1) == 1)   // until EAGAIN",
         "    total++;"]
CAP_O = ["$ ./capacity",
         "PIPE_BUF = 4096",
         "F_GETPIPE_SZ = 65536",
         "  write -> Resource temporarily unavailable after 65536 bytes",
         "read 1 byte, then write 1 byte: -1",
         "read 4096 bytes, then write 1 byte: 1",
         "F_SETPIPE_SZ(1000000) -> 1048576",
         "  write -> Resource temporarily unavailable after 1048576 bytes",
         "F_SETPIPE_SZ(2 MiB) -> -1 (Operation not permitted)",
         "$ cat /proc/sys/fs/pipe-max-size",
         "1048576"]


class Capacity(Sec):
    SID = "capacity"

    def body(self):
        t = title("How much does a pipe hold?")
        c = code(CAP_C, 20, head="demo/capacity.c (excerpt)")
        tm = term(CAP_O, 20, head=ENV)
        rule = chip("do not depend on a capacity: let a full pipe block", YELLOW, 21)
        allg = VGroup(c, tm, rule).arrange(DOWN, buff=0.25)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*tm.lines[2:4]))
        self.L(1, show(tm, 1, 4), Create(b))
        self.L(2, show(tm, 4, 5), swap(b, hl(tm.lines[4], RED)))
        self.L(3, show(tm, 5, 6), swap(b, hl(tm.lines[5], GREEN)))
        self.L(4, show(tm, 6, 8), swap(b, hl(VGroup(*tm.lines[6:8]), PURPLE)))
        self.L(5, show(tm, 8, 11), swap(b, VGroup(hl(tm.lines[8], RED), hl(tm.lines[10], RED))))
        self.L(6, FadeOut(b), FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- kernel
KERN = ["#define PIPE_DEF_BUFFERS   16",
        " ",
        "struct pipe_buffer {",
        "    struct page *page;",
        "    unsigned int offset, len;",
        "    const struct pipe_buf_operations *ops;",
        "    ...",
        "};",
        "struct pipe_inode_info {",
        "    struct mutex mutex;",
        "    wait_queue_head_t rd_wait, wr_wait;",
        "    unsigned int head;",
        "    unsigned int tail;",
        "    ...",
        "};"]


class Kernel(Sec):
    SID = "kernel"

    def body(self):
        t = title("Inside the kernel: a ring of pages")
        c = code(KERN, 19, head="include/linux/pipe_fs_i.h, 6.8 headers (excerpts)", language="c")
        ring = VGroup(pipe_cells(8, ["4K"] * 8, w=0.62), pipe_cells(8, ["4K"] * 8, w=0.62)).arrange(DOWN, buff=0.15)
        rlab = T("16 slots, one page each", 18, DIM).next_to(ring, UP, buff=0.15)
        eq = T("16 x 4096 = 65536 bytes", 22, GREEN).next_to(ring, DOWN, buff=0.5)
        right = VGroup(rlab, ring, eq)
        allg = VGroup(c, right).arrange(RIGHT, buff=0.6)
        fit(allg, t)
        cells_all = [*ring[0], *ring[1]]
        tl = T("tail", 18, GREEN, mono=True).next_to(cells_all[0], UP, buff=0.08)
        hd = T("head", 18, YELLOW, mono=True).next_to(cells_all[5], DOWN, buff=0.08)
        used = VGroup(*[x[0].copy().set_fill(PURPLE, 0.45) for x in cells_all[0:5]])
        n1 = T("writes merge into the last page;\na slot frees when its page is read", 17, FG)
        n2 = T("read 1 byte: no slot freed\nread the rest of the page: freed", 17, YELLOW)
        n1.next_to(eq, DOWN, buff=0.3)
        n2.move_to(n1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0])
        self.L(1, Create(b), FadeIn(rlab), FadeIn(ring))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:5]), BLUE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[11:13]), YELLOW)), FadeIn(used), [FadeIn(tl), FadeIn(hd)])
        self.L(4, FadeOut(b), FadeIn(eq, shift=UP * 0.2))
        self.L(5, FadeIn(n1, shift=UP * 0.2), Indicate(used[-1], color=PURPLE))
        self.L(6, [FadeOut(n1), FadeIn(n2)], Indicate(used[0], color=YELLOW))


# ---------------------------------------------------------------- atomic
ATOM_C = ["// two children: 200 writes of n bytes each, 'A' or 'B'",
          "for (size_t off = 0; off + n <= got; off += n)",
          "    if (memchr(all + off, all[off] == 'A' ? 'B' : 'A', n))",
          "        mixed++;"]


class Atomic(Sec):
    SID = "atomic"

    def body(self):
        t = title("Many writers, one pipe")
        a = box("writer A", 2.1, 0.7, YELLOW, size=20)
        bb = box("writer B", 2.1, 0.7, PURPLE, size=20)
        ws = VGroup(a, bb).arrange(DOWN, buff=0.3)
        buf = pipe_cells(8, list("AAAABBBB"))
        r = box("reader", 2.0, 0.8, GREEN, size=20)
        diag = VGroup(ws, buf, r).arrange(RIGHT, buff=1.0)
        rule = chip("write() of at most PIPE_BUF bytes is atomic", GREEN, 22)
        slot = VGroup(diag, rule).arrange(DOWN, buff=0.35)
        fit(slot, t)
        top = slot.get_bottom()[1] - 0.35
        hdr = term(["$ grep -n 'define PIPE_BUF' /usr/include/linux/limits.h",
                    "14:#define PIPE_BUF        4096\t/* # bytes in atomic write to a pipe */"], 18, head=ENV)
        pos = T("POSIX: at least 512.  Linux: 4096.", 20, DIM).next_to(hdr, DOWN, buff=0.15)
        g_hdr = VGroup(hdr, pos)
        split = pipe_cells(12, list("AAAABBBBBAAA"), w=0.5)
        sl = T("one large write split around another", 20, RED).next_to(split, DOWN, buff=0.15)
        g_split = VGroup(split, sl)
        c = code(ATOM_C, 19, head="demo/atomic.c (excerpt)")
        res = term(["$ ./atomic 512; ./atomic 4096    # shortened",
                    "record    512 bytes: 204800 bytes read,   0 of 400 records mixed",
                    "record   4096 bytes: 1638400 bytes read,   0 of 400 records mixed"], 18, head=ENV)
        g_run = VGroup(c, res).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        for g in (g_hdr, g_split, g_run):
            if g.width > 13.2:
                g.scale_to_fit_width(13.2)
            if g.height > top - BOTTOM:
                g.scale_to_fit_height(top - BOTTOM)
            g.move_to([0, top - g.height / 2, 0])
        aa = harrow(a.get_right(), buf.get_left() + UP * 0.1, YELLOW)
        ab = harrow(bb.get_right(), buf.get_left() + DOWN * 0.1, PURPLE)
        ar = harrow(buf.get_right(), r.get_left(), GREEN)
        self.add(t)
        self.L(0, [FadeIn(ws), FadeIn(buf), FadeIn(r)], [GrowArrow(aa), GrowArrow(ab), GrowArrow(ar)])
        self.L(1, FadeIn(rule, shift=UP * 0.2))
        self.L(2, FadeIn(g_hdr, shift=UP * 0.2))
        self.L(3, [FadeOut(g_hdr), FadeIn(g_split)])
        self.L(4, [FadeOut(g_split), FadeIn(c)])
        self.L(5, FadeIn(res, shift=UP * 0.2), Create(hl(VGroup(*res.lines[1:3]), GREEN)))


# ---------------------------------------------------------------- atomic run
ATOM_O = ["$ for n in 512 4096 4097 65536 100000; do ./atomic $n; done",
          "record    512 bytes: 204800 bytes read,   0 of 400 records mixed",
          "record   4096 bytes: 1638400 bytes read,   0 of 400 records mixed",
          "record   4097 bytes: 1638800 bytes read,   2 of 400 records mixed",
          "record  65536 bytes: 26214400 bytes read,   0 of 400 records mixed",
          "record 100000 bytes: 40000000 bytes read, 267 of 400 records mixed",
          "$ for i in 1 2 3; do ./atomic 4097; done",
          "record   4097 bytes: 1638800 bytes read,   2 of 400 records mixed",
          "record   4097 bytes: 1638800 bytes read,   4 of 400 records mixed",
          "record   4097 bytes: 1638800 bytes read,   0 of 400 records mixed"]


class AtomicRun(Sec):
    SID = "atomic_run"

    def body(self):
        t = title("One byte over the limit")
        tm = term(ATOM_O, 20, head=ENV)
        n1 = chip("2 mixed records = 1 split write (the stream around it shifts)", YELLOW, 20)
        n2 = chip("shared pipe: each message <= PIPE_BUF, in one write() call", GREEN, 20)
        n3 = chip("the reader still needs boundaries: newline or length prefix", BLUE, 20)
        allg = VGroup(tm, n1, n2, n3).arrange(DOWN, buff=0.22)
        fit(allg, t)
        n2.move_to(n1)
        n3.next_to(n2, DOWN, buff=0.22)
        self.add(t)
        b = VGroup(hl(tm.lines[3], YELLOW), hl(VGroup(*tm.lines[7:10]), YELLOW))
        self.L(0, FadeIn(tm), Create(b))
        self.L(1, FadeIn(n1, shift=UP * 0.2))
        self.L(2, swap(b, hl(tm.lines[4], BLUE)))
        self.L(3, swap(b, hl(tm.lines[5], RED)))
        self.L(4, FadeOut(b), [FadeOut(n1), FadeIn(n2)])
        self.L(5, FadeIn(n3, shift=UP * 0.2))


# ---------------------------------------------------------------- SIGPIPE
SP_C = ["if (argc > 1 && strcmp(argv[1], \"ignore\") == 0)",
        "    signal(SIGPIPE, SIG_IGN);",
        "pipe(fd);",
        "close(fd[0]);                       // no reader left",
        "fprintf(stderr, \"writing to a pipe with no reader...\\n\");",
        "ssize_t n = write(fd[1], \"x\", 1);",
        "fprintf(stderr, \"write returned %zd, errno %d (%s)\\n\", ...);"]
SP_O = ["$ ./sigpipe; echo \"exit status $?\"",
        "writing to a pipe with no reader...",
        "exit status 141",
        "$ ./sigpipe ignore; echo \"exit status $?\"",
        "writing to a pipe with no reader...",
        "write returned -1, errno 32 (Broken pipe)",
        "exit status 0",
        "$ kill -l 13",
        "PIPE"]


class Sigpipe(Sec):
    SID = "sigpipe"

    def body(self):
        t = title("No reader: SIGPIPE")
        c = code(SP_C, 19, head="demo/sigpipe.c (excerpt)")
        tm = term(SP_O, 19, head=ENV)
        srv = chip("servers: ignore SIGPIPE (or send with MSG_NOSIGNAL) and handle EPIPE", BLUE, 20)
        allg = VGroup(c, tm, srv).arrange(DOWN, buff=0.22)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 1)
        for i in (3, 7):
            tm.lines[i].set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[3:6]))
        self.L(1, Create(b))
        self.L(2, show(tm, 1, 3), swap(b, hl(tm.lines[2], RED)))
        self.L(3, show(tm, 7, 9), swap(b, VGroup(hl(tm.lines[2], RED), hl(tm.lines[8], RED))))
        self.L(4, show(tm, 3, 7), swap(b, VGroup(hl(VGroup(*c.lines[0:2]), YELLOW), hl(tm.lines[5], YELLOW))))
        self.L(5, FadeOut(b), FadeIn(srv, shift=UP * 0.2))


# ---------------------------------------------------------------- SIGPIPE in the shell
YES_O = ["$ yes | head -2; echo \"PIPESTATUS: ${PIPESTATUS[*]}\"",
         "y",
         "y",
         "PIPESTATUS: 141 0"]


class SigpipeShell(Sec):
    SID = "sigpipe_shell"

    def body(self):
        t = title("SIGPIPE is how pipelines stop early")
        y = box("yes", 2.0, 0.9, YELLOW)
        buf = pipe_cells(6, ["y", "\\n", "y", "\\n", "y", "\\n"])
        h = box("head -2", 2.2, 0.9, GREEN)
        diag = VGroup(y, buf, h).arrange(RIGHT, buff=1.0)
        tm = term(YES_O, 22, head="bash  (small VPS, Ubuntu 24.04)")
        n1 = chip("without SIGPIPE, yes would write into a dead pipe forever", BLUE, 20)
        n2 = chip("set -o pipefail: a 141 on the left is often harmless", PURPLE, 20)
        allg = VGroup(diag, tm, n1, n2).arrange(DOWN, buff=0.3)
        fit(allg, t)
        n2.move_to(n1)
        a1 = harrow(y.get_right(), buf.get_left(), YELLOW)
        a2 = harrow(buf.get_right(), h.get_left(), GREEN)
        reveal(tm, 1)
        gone = T("exited", 20, RED).next_to(h, UP, buff=0.12)
        sp = T("SIGPIPE", 20, RED, weight="BOLD").next_to(y, UP, buff=0.12)
        x = Cross(h, stroke_color=RED, stroke_width=5)
        self.add(t)
        self.L(0, [FadeIn(y), FadeIn(buf), FadeIn(h)], [GrowArrow(a1), GrowArrow(a2)], FadeIn(tm))
        self.L(1, show(tm, 1, 3))
        self.L(2, [Create(x), FadeIn(gone)], FadeIn(sp, shift=DOWN * 0.2))
        self.L(3, show(tm, 3, 4), Create(hl(tm.lines[3], YELLOW)))
        self.L(4, FadeIn(n1, shift=UP * 0.2))
        self.L(5, [FadeOut(n1), FadeIn(n2)])


# ---------------------------------------------------------------- stdio buffering
BUF_C = ["printf(\"1. printf to stdout\\n\");",
         "fprintf(stderr, \"2. fprintf to stderr\\n\");",
         "printf(\"3. printf to stdout\\n\");",
         "fprintf(stderr, \"4. fprintf to stderr (stdout is %s)\\n\", ...);"]
B1 = ["$ ./buffering        # on a terminal (via script -qc)",
      "1. printf to stdout",
      "2. fprintf to stderr",
      "3. printf to stdout",
      "4. fprintf to stderr (stdout is a terminal)"]
B2 = ["$ ./buffering | cat",
      "2. fprintf to stderr",
      "4. fprintf to stderr (stdout is not a terminal)",
      "1. printf to stdout",
      "3. printf to stdout"]
B3 = ["$ ./buffering 2>&1 | cat",
      "2. fprintf to stderr",
      "4. fprintf to stderr (stdout is not a terminal)",
      "1. printf to stdout",
      "3. printf to stdout"]


class Buffering(Sec):
    SID = "buffering"

    def body(self):
        t = title("A trap in the C library: stdio buffering")
        c = code(BUF_C, 18, head="demo/buffering.c (excerpt)")
        t1 = term(B1, 18, head=ENV)
        t2 = term(B2, 18, head=ENV)
        t3 = term(B3, 18, head=ENV)
        fix = chip("fix: fflush(stdout), setvbuf(), or stdbuf -oL", GREEN, 22)
        top = VGroup(c, t1).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        bot = VGroup(t2, t3).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        allg = VGroup(top, bot).arrange(DOWN, buff=0.35)
        fit(allg, t)
        fix.move_to(c)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(c, shift=UP * 0.2))
        self.L(2, FadeIn(t1, shift=UP * 0.2))
        self.L(3, FadeIn(t2, shift=UP * 0.2))
        b = VGroup(hl(t1.lines[4], GREEN), hl(t2.lines[2], RED))
        self.L(4, Create(b))
        self.L(5, FadeOut(b), FadeIn(t3, shift=UP * 0.2))
        self.L(6, [FadeOut(c), FadeIn(fix)])


# ---------------------------------------------------------------- FIFOs
FIFO_O = ["$ mkfifo myfifo; ls -l myfifo | cut -c1-10; stat -c '%F' myfifo",
          "prw-rw-r--",
          "fifo",
          "$ ./fifo           # demo/fifo.c: a writer arrives after sleep(1)",
          "open(O_WRONLY|O_NONBLOCK), no reader: -1 (No such device or address)",
          "open(O_RDONLY) returned fd 3 after 1.00 s",
          "read 21 bytes: hello through a FIFO",
          "read again: 0 (the writer exited: EOF)"]


class Fifo(Sec):
    SID = "fifo"

    def body(self):
        t = title("FIFOs: a pipe with a name")
        p1 = chip("pipe: no name, shared only through fork", DIM, 21)
        p2 = chip("FIFO: a path in the file system, any process can open it", BLUE, 21)
        tm = term(FIFO_O, 19, head=ENV)
        rz = chip("the name is a rendezvous: the data never touches the disk", YELLOW, 20)
        allg = VGroup(VGroup(p1, p2).arrange(DOWN, buff=0.18), tm, rz).arrange(DOWN, buff=0.28)
        fit(allg, t)
        reveal(tm, 1)
        for i in (3,):
            tm.lines[i].set_opacity(0)
        bl = T("open() blocks until the other side opens", 20, GREEN)
        bl.move_to(rz)
        self.add(t)
        self.L(0, FadeIn(p1, shift=UP * 0.2))
        self.L(1, FadeIn(p2, shift=UP * 0.2))
        self.L(2, FadeIn(tm), show(tm, 1, 3))
        self.L(3, FadeIn(rz, shift=UP * 0.2))
        self.L(4, show(tm, 3, 4), [FadeOut(rz), FadeIn(bl)])
        b = hl(VGroup(*tm.lines[5:8]), GREEN)
        self.L(5, show(tm, 5, 8), Create(b))
        self.L(6, show(tm, 4, 5), swap(b, hl(tm.lines[4], RED)))


# ---------------------------------------------------------------- speed
SPD_O = ["$ dd if=/dev/zero bs=64k count=32768 | dd of=/dev/null bs=64k   # 3 runs, shortened",
         "2147483648 bytes (2.1 GB, 2.0 GiB) copied, 3.19461 s, 672 MB/s",
         "2147483648 bytes (2.1 GB, 2.0 GiB) copied, 2.30086 s, 933 MB/s",
         "2147483648 bytes (2.1 GB, 2.0 GiB) copied, 2.7185 s, 790 MB/s"]


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("How fast is a pipe?")
        tm = term(SPD_O, 19, head="bash  (small VPS, 2 vCPU Xeon E5-2680 v4)")
        w = box("writer\nmemory", 2.2, 1.0, YELLOW, size=20)
        k = box("kernel pages", 2.6, 1.0, BLUE, size=20)
        r = box("reader\nmemory", 2.2, 1.0, GREEN, size=20)
        diag = VGroup(w, k, r).arrange(RIGHT, buff=1.3)
        n1 = chip("splice(): move pages between a pipe and a file or socket, no user copy", PURPLE, 19)
        n2 = chip("large shared data: do not copy at all, use shared memory", YELLOW, 19)
        allg = VGroup(tm, diag, n1, n2).arrange(DOWN, buff=0.35)
        fit(allg, t)
        a1 = harrow(w.get_right(), k.get_left(), YELLOW)
        a2 = harrow(k.get_right(), r.get_left(), GREEN)
        c1 = T("copy 1", 18, YELLOW).next_to(a1, UP, buff=0.08)
        c2 = T("copy 2", 18, GREEN).next_to(a2, UP, buff=0.08)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        self.L(1, Create(hl(VGroup(*tm.lines[1:4]), GREEN)))
        self.L(2, [FadeIn(w), FadeIn(k), FadeIn(r)], [GrowArrow(a1), GrowArrow(a2), FadeIn(c1), FadeIn(c2)])
        self.L(3, FadeIn(n1, shift=UP * 0.2))
        self.L(4, FadeIn(n2, shift=UP * 0.2))


# ---------------------------------------------------------------- IPC tour
TOUR = [("pipe / FIFO", "one-way byte stream", "relatives / anyone by path", BLUE),
        ("Unix socket", "two-way: stream or datagram", "can pass open fds", GREEN),
        ("shared memory", "mmap / shm_open: no copy", "bring your own locking", PURPLE),
        ("POSIX mq", "messages with priorities", "kept by the kernel", YELLOW),
        ("signal / eventfd", "a number / a counter", "wake-ups", DIM),
        ("System V IPC", "shmget, msgget, semget", "old: prefer POSIX, sockets", RED)]


class Tour(Sec):
    SID = "tour"

    def body(self):
        t = title("A tour of IPC on one machine")
        hdr = VGroup(T("mechanism", 20, DIM), T("what moves", 20, DIM), T("note", 20, DIM))
        rws = [hdr]
        for name, what, note, col in TOUR:
            rws.append(VGroup(T(name, 22, col, weight="BOLD"), T(what, 21), T(note, 21, DIM)))
        xs = [-4.6, -0.6, 3.6]
        for i, r in enumerate(rws):
            for j, cell in enumerate(r):
                cell.move_to([xs[j], -i * 0.72, 0], aligned_edge=LEFT)
                cell.set_x(xs[j] - 1.6 + cell.width / 2)
        table = VGroup(*rws)
        fit(table, t, buff=0.45)
        line = Line(LEFT * 6.3, RIGHT * 6.3, color=DIM, stroke_width=1.5).next_to(hdr, DOWN, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(hdr), Create(line))
        for k in range(1, 7):
            self.L(k, FadeIn(rws[k], shift=UP * 0.2))


# ---------------------------------------------------------------- choose
CHOOSE = [("feed one program's output to another", "a pipe (every shell does)", BLUE),
          ("a long-lived service, many local clients", "a Unix domain socket", GREEN),
          ("large data shared by cooperating processes", "shared memory + a lock", PURPLE),
          ("just wake another process up", "signal, eventfd or 1 byte in a pipe", YELLOW)]


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which one?")
        rws = VGroup()
        for need, use, col in CHOOSE:
            rws.add(VGroup(T(need, 22), T("->", 22, DIM, mono=True), T(use, 22, col, weight="BOLD")).arrange(RIGHT, buff=0.3))
        rws.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        users = T("systemd, D-Bus, Docker: Unix sockets", 18, DIM)
        later = chip("later in this track: mmap and shared memory, Unix sockets", DIM, 20)
        allg = VGroup(rws, later).arrange(DOWN, buff=0.6)
        fit(allg, t, buff=0.5)
        users.next_to(rws[1], DOWN, buff=0.08).align_to(rws[1][2], LEFT)
        self.add(t)
        self.L(0, Indicate(t, color=BLUE, run_time=0.6))
        self.L(1, FadeIn(rws[0], shift=UP * 0.2))
        self.L(2, FadeIn(rws[1], shift=UP * 0.2))
        self.L(3, FadeIn(rws[2], shift=UP * 0.2))
        self.L(4, FadeIn(rws[3], shift=UP * 0.2))
        self.L(5, FadeIn(later, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Classic pipe mistakes")
        items = rows([(RED, "unused write end left open: the reader never sees EOF"),
                      (RED, "two pipes, both sides write first: both fill, deadlock"),
                      (RED, "a pipe as a message channel: reads split and glue writes"),
                      (RED, "> PIPE_BUF from several writers: records get mixed"),
                      (RED, "stdout fully buffered in a pipe: output 'disappears'")], 24, buff=0.4)
        fit(items, t, buff=0.6)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = rows([(BLUE, "pipe(): fd[0] reads, fd[1] writes, a kernel buffer between"),
                      (GREEN, "fork + dup2 + exec = a shell pipeline"),
                      (YELLOW, "EOF only when every write end is closed; no reader: SIGPIPE / EPIPE"),
                      (PURPLE, "16 pages (64 KiB here); writes <= PIPE_BUF (4096) are atomic"),
                      (BLUE, "FIFO = the same object, with a name in the file system")], 23, buff=0.38)
        nxt = chip("next in Linux: mmap and shared memory", GREEN, 24)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.55)
        fit(allg, t, buff=0.5)
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
