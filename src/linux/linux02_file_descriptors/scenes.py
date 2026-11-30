"""linux02 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, kernel 6.8, gcc 13.3, strace 6.8). The demo programs
print paths through sed (./c.txt) and run with stdout piped through cat, so
fds 0-2 look the same everywhere. Kernel structs: 6.8 headers, tabs -> spaces."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, Linux 6.8, gcc 13.3)"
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


def fdbox(s, color=BLUE, w=1.5):
    return box(s, w, 0.55, color, size=18)


def descbox(off, color=YELLOW, w=2.3):
    return box("open file", w, 0.8, color, size=18, sub=off, subsize=16)


def set_sub(bx, s):
    """Animate a box's sub-caption to new text."""
    old = bx[1][1]
    return Transform(old, T(s, 16, DIM).move_to(old))


def levels(fds, descs, inode):
    """Three columns: fd slots, open file descriptions, inode."""
    left = VGroup(*fds).arrange(DOWN, buff=0.2)
    mid = VGroup(*descs).arrange(DOWN, buff=0.35)
    return VGroup(left, mid, inode).arrange(RIGHT, buff=0.7)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  02", 20, BLUE, weight="BOLD")
        big = T("File descriptors", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 1.7)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        q = T('write(1, "hello\\n", 6);   what is 1?', 28, YELLOW, mono=True).next_to(bar, DOWN, buff=0.45)
        self.L(1, FadeIn(q, shift=UP * 0.2))
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "fd table", "open file description", "dup + fork", "O_CLOEXEC", "partial I/O")])
        topics.arrange(RIGHT, buff=0.25).next_to(q, DOWN, buff=0.45)
        fit(topics)
        topics.next_to(q, DOWN, buff=0.45)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics[:2]], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics[2:]], lag_ratio=0.3, run_time=1.2))
        env = T("C  ·  small VPS  ·  Ubuntu 24.04  ·  Linux 6.8  ·  all output is real", 20, GREEN)
        env.next_to(topics, DOWN, buff=0.45)
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- three fds
class ThreeFds(Sec):
    SID = "three_fds"

    def body(self):
        t = title("A file descriptor is a small integer")
        d = T("fd = an index the process uses to name an open file", 26, FG)
        kinds = VGroup(*[chip(s, PURPLE, 20) for s in ("regular file", "pipe", "socket", "terminal", "device")]).arrange(RIGHT, buff=0.2)
        slots = VGroup()
        for n, s, c in (("0", "standard input", BLUE), ("1", "standard output", GREEN), ("2", "standard error", RED)):
            slots.add(VGroup(box(n, 0.9, 0.7, c, size=26), T(s, 22, FG)).arrange(RIGHT, buff=0.3))
        slots.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        conv = chip("a convention between the shell and programs, not a kernel rule", DIM, 20)
        w = T('write(1, ...)  =  "write to whatever is in slot 1"', 24, YELLOW, mono=True)
        g = fit(VGroup(d, kinds, slots, conv, w).arrange(DOWN, buff=0.3), t)
        self.add(t)
        self.L(0, FadeIn(d, shift=UP * 0.2))
        self.L(1, LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in kinds], lag_ratio=0.2, run_time=1.2))
        self.L(2, FadeIn(slots[0][0]), FadeIn(slots[1][0]), FadeIn(slots[2][0]))
        self.L(3, LaggedStart(*[FadeIn(s[1], shift=LEFT * 0.2) for s in slots], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(conv, shift=UP * 0.2))
        self.L(5, FadeIn(w, shift=UP * 0.2))


# ---------------------------------------------------------------- lowest free
FDT_SRC = ['int a = open("a.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);',
           'int b = open("b.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);',
           "close(a);",
           'int c = open("c.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);',
           'system("ls -l /proc/<pid>/fd | ...");   // simplified']
FDT_OUT = ["$ ./fdtable </dev/null 2>&1 | cat",
           "a.txt -> fd 3, b.txt -> fd 4",
           "closed 3, c.txt -> fd 3 (the lowest free slot)",
           "0 -> /dev/null",
           "1 -> pipe:[1061288]",
           "2 -> pipe:[1061288]",
           "3 -> ./c.txt",
           "4 -> ./b.txt"]


class LowestFree(Sec):
    SID = "lowest_free"

    def body(self):
        t = title("open returns the lowest free descriptor")
        c = code(FDT_SRC, 18, head="demo/fdtable.c (excerpt, printf lines omitted)")
        tm = term(FDT_OUT, 18, head=ENV)
        g = fit(VGroup(c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT), t)
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(1, show(tm, 1, 2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(2, show(tm, 2, 3), swap(b, VGroup(hl(VGroup(*c.lines[2:4])), hl(tm.lines[2], GREEN))))
        rule = chip("POSIX: lowest-numbered fd not currently open", YELLOW, 20)
        rule.next_to(c, RIGHT, buff=0.3).align_to(c, DOWN)
        if rule.get_right()[0] > 6.9:
            rule.next_to(tm, RIGHT, buff=0.3).align_to(tm, UP)
        if rule.get_right()[0] > 6.9:
            rule.move_to(tm.get_corner(UP + RIGHT) + LEFT * (rule.width / 2 + 0.3) + DOWN * 1.1)
        self.L(3, FadeIn(rule, shift=LEFT * 0.2))
        self.L(4, show(tm, 3, 8), swap(b, hl(c.lines[4])))
        self.L(5, swap(b, hl(VGroup(*tm.lines[3:8]), GREEN)))


# ---------------------------------------------------------------- three levels
class ThreeLevels(Sec):
    SID = "three_levels"

    def body(self):
        t = title("Three levels: table, description, inode")
        fds = [fdbox(f"fd {i}", BLUE, 1.3) for i in range(5)]
        tbl = VGroup(*fds).arrange(DOWN, buff=0.08)
        tl = T("process: fd table", 20, BLUE).next_to(tbl, UP, buff=0.15)
        d1 = box("open file description", 3.6, 1.3, YELLOW, size=20, sub="struct file\noffset, status flags\n(O_APPEND, O_NONBLOCK)")
        d2 = box("open file description", 3.6, 1.0, YELLOW, size=20, sub="offset, status flags")
        mid = VGroup(d1, d2).arrange(DOWN, buff=0.5)
        ino = box("inode", 2.6, 1.3, GREEN, size=22, sub="size, owner, mode,\nthe data")
        row = VGroup(VGroup(tl, tbl), mid, ino).arrange(RIGHT, buff=1.2)
        note = chip("many fds -> one description;  many descriptions -> one inode", PURPLE, 20)
        fit(VGroup(row, note).arrange(DOWN, buff=0.4), t)
        a3 = arrow(fds[3], d1, color=YELLOW)
        a4 = arrow(fds[4], d2, color=YELLOW)
        b1 = arrow(d1, ino, color=GREEN)
        b2 = arrow(d2, ino, color=GREEN)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(tl), LaggedStart(*[FadeIn(f) for f in fds], lag_ratio=0.15, run_time=1.0))
        self.L(2, FadeIn(d1), GrowArrow(a3))
        self.L(3, Indicate(d1[1][1], color=YELLOW))
        self.L(4, FadeIn(ino), GrowArrow(b1))
        self.L(5, [FadeIn(d2), GrowArrow(a4)], GrowArrow(b2), FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- kernel structs
FDTABLE_H = ["struct fdtable {",
             "    unsigned int max_fds;",
             "    struct file __rcu **fd;      /* current fd array */",
             "    unsigned long *close_on_exec;",
             "    unsigned long *open_fds;",
             "    unsigned long *full_fds_bits;",
             "    struct rcu_head rcu;",
             "};"]
FILE_H = ["struct file {                          // line 994",
          "    ...",
          "    fmode_t          f_mode;           // line 1008",
          "    loff_t           f_pos;            // line 1011",
          "    unsigned int     f_flags;          // line 1012",
          "    ...",
          "    struct inode     *f_inode;         // line 1017",
          "    ..."]


class KernelStructs(Sec):
    SID = "kernel_structs"

    def body(self):
        t = title("In the kernel (Linux 6.8)")
        a = code(FDTABLE_H, 18, head="include/linux/fdtable.h:27", language="c")
        b_ = code(FILE_H, 18, head="include/linux/fs.h (excerpt, line comments added)", language="c")
        row = VGroup(a, b_).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(row, t)
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        b = hl(VGroup(*a.lines[1:3]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(a.lines[4], GREEN)))
        self.L(3, swap(b, hl(a.lines[3], RED)))
        self.L(4, FadeIn(b_, shift=UP * 0.2), swap(b, hl(VGroup(*b_.lines[2:7]), YELLOW)))
        self.L(5, swap(b, hl(b_.lines[3], YELLOW)))


# ---------------------------------------------------------------- shared-offset cases
def case_layout(t, src, out, diag):
    c = code(src, 18, head="demo/offsets.c (excerpt)")
    tm = term(out, 18, head=ENV)
    low = VGroup(tm, diag).arrange(RIGHT, buff=0.6)
    fit(VGroup(c, low).arrange(DOWN, buff=0.35), t)
    return c, tm


class TwoOpens(Sec):
    SID = "two_opens"

    def body(self):
        t = title("Case 1: open the same file twice")
        f3, f4 = fdbox("fd 3"), fdbox("fd 4")
        d1, d2 = descbox("offset 0"), descbox("offset 0")
        ino = box("two.txt", 1.8, 0.8, GREEN, size=18, sub="inode")
        diag = levels([f3, f4], [d1, d2], ino)
        c, tm = case_layout(t, ['int a = open("two.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);',
                                'int b = open("two.txt", O_WRONLY);',
                                'write(a, "AAAA", 4);',
                                'write(b, "BB", 2);'],
                            ["$ ./offsets          # first case of 4",
                             "open twice: fd 3 at offset 4, fd 4 at offset 2",
                             '  two.txt contains "BBAA"'], diag)
        reveal(tm, 1)
        arrs = [arrow(f3, d1, YELLOW), arrow(f4, d2, YELLOW), arrow(d1, ino, GREEN), arrow(d2, ino, GREEN)]
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[0:2]))
        self.L(1, Create(b), FadeIn(f3), FadeIn(f4))
        self.L(2, [FadeIn(d1), FadeIn(d2), GrowArrow(arrs[0]), GrowArrow(arrs[1])], [FadeIn(ino), GrowArrow(arrs[2]), GrowArrow(arrs[3])])
        self.L(3, swap(b, hl(VGroup(*c.lines[2:4]))))
        self.L(4, show(tm, 1, 2), set_sub(d1, "offset 4"), set_sub(d2, "offset 2"), swap(b, hl(tm.lines[1], YELLOW)))
        self.L(5, show(tm, 2, 3), swap(b, hl(tm.lines[2], RED)))


class Dup(Sec):
    SID = "dup"

    def body(self):
        t = title("Case 2: dup shares one description")
        f5, f6 = fdbox("fd 5"), fdbox("fd 6")
        d = descbox("offset 0")
        ino = box("dup.txt", 1.8, 0.8, GREEN, size=18, sub="inode")
        diag = levels([f5, f6], [d], ino)
        c, tm = case_layout(t, ['int c = open("dup.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);',
                                "int d = dup(c);",
                                'write(c, "AAAA", 4);',
                                'write(d, "BB", 2);'],
                            ["$ ./offsets          # second case of 4",
                             "dup:        fd 5 at offset 6, fd 6 at offset 6",
                             '  dup.txt contains "AAAABB"'], diag)
        reveal(tm, 1)
        a5, a6, ai = arrow(f5, d, YELLOW), arrow(f6, d, YELLOW), arrow(d, ino, GREEN)
        dn = chip("dup2(old, new): close new, then copy, atomically", BLUE, 18)
        cl = chip("description lives until its last fd is closed", PURPLE, 18)
        notes = VGroup(dn, cl).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        if notes.width > tm.width:
            notes.scale_to_fit_width(tm.width)
        notes.move_to(tm).align_to(tm, LEFT)
        self.add(t)
        b = hl(c.lines[0])
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b), [FadeIn(f5), FadeIn(d), GrowArrow(a5), FadeIn(ino), GrowArrow(ai)])
        self.L(1, swap(b, hl(c.lines[1])), FadeIn(f6), GrowArrow(a6))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]))))
        self.L(3, show(tm, 1, 3), set_sub(d, "offset 6"), swap(b, hl(VGroup(*tm.lines[1:3]), GREEN)))
        self.L(4, FadeOut(b), FadeOut(tm), FadeIn(dn, shift=UP * 0.2))
        self.L(5, FadeIn(cl, shift=UP * 0.2), Indicate(d, color=PURPLE))


class Fork(Sec):
    SID = "fork"

    def body(self):
        t = title("Case 3: fork copies the table, not the descriptions")
        fp, fc = fdbox("parent fd 7", BLUE, 2.0), fdbox("child fd 7", PURPLE, 2.0)
        d = descbox("offset 0")
        ino = box("fork.txt", 1.8, 0.8, GREEN, size=18, sub="inode")
        diag = levels([fp, fc], [d], ino)
        c, tm = case_layout(t, ['int e = open("fork.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);',
                                "if (fork() == 0) {",
                                '    write(e, "child ", 6);',
                                "    _exit(0);",
                                "}",
                                "wait(NULL);",
                                'write(e, "parent", 6);'],
                            ["$ ./offsets          # third case of 4",
                             "fork:       parent's fd 7 is at offset 12",
                             "            after the child wrote   (wrapped)",
                             '  fork.txt contains "child parent"'], diag)
        reveal(tm, 1)
        ap, ac, ai = arrow(fp, d, YELLOW), arrow(fc, d, YELLOW), arrow(d, ino, GREEN)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b), [FadeIn(fp), FadeIn(d), GrowArrow(ap), FadeIn(ino), GrowArrow(ai)])
        self.L(1, FadeIn(fc), GrowArrow(ac))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:7]))), set_sub(d, "offset 6"))
        self.L(3, show(tm, 1, 4), set_sub(d, "offset 12"), swap(b, hl(VGroup(*tm.lines[1:4]), GREEN)))
        self.L(4, Indicate(d, color=GREEN))
        self.L(5, swap(b, hl(VGroup(fp, fc, d), YELLOW)))


class Append(Sec):
    SID = "append"

    def body(self):
        t = title("Case 4: O_APPEND")
        f8, f9 = fdbox("fd 8"), fdbox("fd 9")
        d1, d2 = descbox("offset 0  O_APPEND"), descbox("offset 0  O_APPEND")
        ino = box("log.txt", 1.8, 0.8, GREEN, size=18, sub="inode")
        diag = levels([f8, f9], [d1, d2], ino)
        c, tm = case_layout(t, ['int f = open("log.txt", O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0644);',
                                'int g = open("log.txt", O_WRONLY | O_APPEND);',
                                'write(f, "AAAA", 4);',
                                'write(g, "BB", 2);'],
                            ["$ ./offsets          # fourth case of 4",
                             "O_APPEND:   fd 8 at offset 4, fd 9 at offset 6",
                             '  log.txt contains "AAAABB"'], diag)
        reveal(tm, 1)
        arrs = [arrow(f8, d1, YELLOW), arrow(f9, d2, YELLOW), arrow(d1, ino, GREEN), arrow(d2, ino, GREEN)]
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b),
               [FadeIn(VGroup(f8, f9, d1, d2, ino)), *[GrowArrow(a) for a in arrs]])
        self.L(1, Indicate(VGroup(d1, d2), color=YELLOW))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]))))
        self.L(3, show(tm, 2, 3), swap(b, hl(tm.lines[2], GREEN)))
        self.L(4, show(tm, 1, 2), set_sub(d1, "offset 4  O_APPEND"), set_sub(d2, "offset 6  O_APPEND"), swap(b, hl(tm.lines[1], YELLOW)))
        self.L(5, FadeOut(b), Indicate(ino, color=GREEN))


# ---------------------------------------------------------------- fdinfo
class Fdinfo(Sec):
    SID = "fdinfo"

    def body(self):
        t = title("/proc/self/fdinfo")
        tm = term(["$ ./offsets          # last lines of the output",
                   "/proc/self/fdinfo/6:",
                   "pos:    6",
                   "flags:  0100001",
                   "mnt_id: 30",
                   "ino:    675534"], 24, head=ENV)
        dec = VGroup(T("0100001 (octal)  =  0100000  |  01", 24, FG, mono=True),
                     T("O_LARGEFILE (added on 64-bit)   O_WRONLY", 20, DIM, mono=True)).arrange(DOWN, buff=0.12)
        fit(VGroup(tm, dec).arrange(DOWN, buff=0.4), t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 2))
        b = hl(tm.lines[2], GREEN)
        self.L(1, show(tm, 2, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, hl(tm.lines[3], YELLOW)))
        self.L(3, FadeIn(dec, shift=UP * 0.2))
        self.L(4, show(tm, 4, 6), swap(b, hl(VGroup(*tm.lines[4:6]), BLUE)))


# ---------------------------------------------------------------- redirect
RD_OUT = ["$ strace -f -e trace=openat,fcntl,dup2,close,write \\",
          "      sh -c 'echo hi > out.txt' 2>&1 | tail -n +5",
          'openat(AT_FDCWD, "out.txt", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 3',
          "fcntl(1, F_DUPFD, 10)                   = 10",
          "close(1)                                = 0",
          "fcntl(10, F_SETFD, FD_CLOEXEC)          = 0",
          "dup2(3, 1)                              = 1",
          "close(3)                                = 0",
          'write(1, "hi\\n", 3)                     = 3',
          "dup2(10, 1)                             = 1",
          "close(10)                               = 0",
          "+++ exited with 0 +++"]


class Redirect(Sec):
    SID = "redirect"

    def body(self):
        t = title("How the shell does  > out.txt")
        tm = term(RD_OUT, 19, head=ENV + "  (tail skips 4 loader lines)")
        fit(tm, t)
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(tm.lines[2])
        self.L(1, show(tm, 2, 3), Create(b))
        self.L(2, show(tm, 3, 6), swap(b, VGroup(hl(tm.lines[3], BLUE), hl(tm.lines[5], BLUE))))
        self.L(3, show(tm, 6, 8), swap(b, hl(VGroup(*tm.lines[6:8]), YELLOW)))
        self.L(4, show(tm, 8, 9), swap(b, hl(tm.lines[8], GREEN)))
        self.L(5, show(tm, 9, 12), swap(b, hl(VGroup(*tm.lines[9:11]), BLUE)))


# ---------------------------------------------------------------- cloexec why
class CloexecWhy(Sec):
    SID = "cloexec_why"

    def body(self):
        t = title("exec keeps the descriptor table")
        before = VGroup(T("server", 22, BLUE),
                        VGroup(*[fdbox(s, BLUE, 2.6) for s in ("0 1 2", "3  listen socket", "4  client socket", "5  secrets.db", "6  pipe write end")]).arrange(DOWN, buff=0.06)
                        ).arrange(DOWN, buff=0.12)
        after = VGroup(T("helper (after exec)", 22, PURPLE),
                       VGroup(*[fdbox(s, PURPLE, 2.6) for s in ("0 1 2", "3  listen socket", "4  client socket", "5  secrets.db", "6  pipe write end")]).arrange(DOWN, buff=0.06)
                       ).arrange(DOWN, buff=0.12)
        row = VGroup(before, after).arrange(RIGHT, buff=2.2)
        notes = VGroup(chip("redirection depends on it", GREEN, 18),
                       chip("security: the helper can read secrets.db", RED, 18),
                       chip("hang: the reader never sees EOF", RED, 18)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        fix = chip("fix: open(..., O_CLOEXEC)  sets the close-on-exec bit", YELLOW, 22)
        g = fit(VGroup(VGroup(row, notes).arrange(RIGHT, buff=0.5), fix).arrange(DOWN, buff=0.35), t)
        ex = arrow(before, after, color=DIM)
        el = T("execve", 18, DIM).next_to(ex, UP, buff=0.05)
        self.add(t)
        self.L(0, FadeIn(before), GrowArrow(ex), FadeIn(el))
        self.L(1, FadeIn(after, shift=RIGHT * 0.2))
        self.L(2, FadeIn(notes[0], shift=LEFT * 0.2), Indicate(after[1][0], color=GREEN))
        self.L(3, Indicate(after[1][1:3], color=RED))
        self.L(4, FadeIn(notes[1]), FadeIn(notes[2]), Indicate(after[1][3:5], color=RED))
        self.L(5, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- cloexec run
CX_SRC = ['int keep = open("keep.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);',
          'int gone = open("gone.txt", O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644);',
          "int d = dup(gone);       // dup() clears close-on-exec on the copy",
          "printf(..., fcntl(keep, F_GETFD) & FD_CLOEXEC, ...);",
          'execlp("sh", "sh", "-c", "ls -l /proc/$$/fd | ...", (char*)NULL);']
CX_OUT = ["$ ./cloexec </dev/null 2>&1 | cat",
          "keep=3  gone=4 (O_CLOEXEC)  dup(gone)=5",
          "FD_CLOEXEC: keep=0 gone=1 dup=0",
          "0 -> /dev/null",
          "1 -> pipe:[1061307]",
          "2 -> pipe:[1061307]",
          "3 -> ./keep.txt",
          "5 -> ./gone.txt"]


class CloexecRun(Sec):
    SID = "cloexec_run"

    def body(self):
        t = title("Who survives exec?")
        c = code(CX_SRC, 18, head="demo/cloexec.c (excerpt)")
        tm = term(CX_OUT, 18, head=ENV)
        miss = chip("fd 4 is missing", RED, 22)
        low = VGroup(tm, miss).arrange(RIGHT, buff=0.6)
        fit(VGroup(c, low).arrange(DOWN, buff=0.3, aligned_edge=LEFT), t)
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b), show(tm, 1, 2))
        self.L(1, swap(b, hl(c.lines[2])))
        self.L(2, show(tm, 2, 3), swap(b, hl(tm.lines[2], YELLOW)))
        self.L(3, Indicate(c.lines[2], color=YELLOW))
        self.L(4, swap(b, hl(c.lines[4])))
        self.L(5, show(tm, 3, 8), swap(b, hl(VGroup(*tm.lines[6:8]), GREEN)), FadeIn(miss, shift=LEFT * 0.2))


# ---------------------------------------------------------------- cloexec race
class CloexecRace(Sec):
    SID = "cloexec_race"

    def body(self):
        t = title("Why a flag, and not fcntl afterwards?")
        a = VGroup(T("thread A", 22, BLUE),
                   VGroup(*[fdbox(s, BLUE, 3.6) for s in ("fd = open(path, O_RDONLY)", "", "fcntl(fd, F_SETFD, FD_CLOEXEC)")]).arrange(DOWN, buff=0.1)
                   ).arrange(DOWN, buff=0.12)
        b_ = VGroup(T("thread B", 22, RED),
                    VGroup(*[fdbox(s, RED, 3.0) for s in ("", "fork() + exec()", "")]).arrange(DOWN, buff=0.1)
                    ).arrange(DOWN, buff=0.12)
        for gg in (a[1][1], b_[1][0], b_[1][2]):
            gg.set_opacity(0)
        row = VGroup(a, b_).arrange(RIGHT, buff=0.8)
        leak = T("the fd leaks into the child in this window", 20, RED)
        calls = T("O_CLOEXEC   pipe2(O_CLOEXEC)   SOCK_CLOEXEC   accept4   dup3   F_DUPFD_CLOEXEC", 18, YELLOW, mono=True)
        adv = chip("cloexec everywhere; clear it only where a child must inherit", GREEN, 20)
        py = chip("Python 3.4+: new fds are non-inheritable by default (PEP 446)", PURPLE, 18)
        g = fit(VGroup(row, leak, calls, adv, py).arrange(DOWN, buff=0.28), t)
        self.add(t)
        self.L(0, FadeIn(a[0]), FadeIn(a[1][0]), FadeIn(a[1][2]))
        self.L(1, FadeIn(b_[0]), FadeIn(b_[1][1]), FadeIn(leak))
        self.L(2, Indicate(a[1][0], color=YELLOW))
        self.L(3, FadeIn(calls, shift=UP * 0.2))
        self.L(4, FadeIn(adv, shift=UP * 0.2))
        self.L(5, FadeIn(py, shift=UP * 0.2))


# ---------------------------------------------------------------- partial read
PR_SRC = ["int p[2];",
          "pipe(p);",
          'write(p[1], "0123456789", 10);',
          "char buf[4096];",
          "ssize_t n = read(p[0], buf, sizeof buf);"]


class PartialRead(Sec):
    SID = "partial_read"

    def body(self):
        t = title("Short reads")
        c = code(PR_SRC, 20, head="demo/partial.c (excerpt)")
        tm = term(["$ ./partial          # first line of the output",
                   "read(4096) from a pipe holding 10 bytes -> 10"], 20, head=ENV)
        rv = VGroup(*[VGroup(T(a, 24, col, mono=True), T(d, 20, FG)).arrange(RIGHT, buff=0.3)
                      for a, d, col in (("n > 0 ", "got n bytes (maybe fewer than asked)", GREEN),
                                        ("n == 0", "end of file (pipe: all write ends closed)", YELLOW),
                                        ("n < 0 ", "error, reason in errno", RED))]).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        where = chip("normal on pipes, sockets, terminals, and files near EOF", BLUE, 20)
        loop = chip("need exactly N bytes? loop", PURPLE, 22)
        g = fit(VGroup(c, tm, where, rv, loop).arrange(DOWN, buff=0.25), t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2])
        self.L(1, Create(b), swap(b, hl(c.lines[4])))
        self.L(2, FadeIn(tm), show(tm, 1, 2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(3, FadeIn(where, shift=UP * 0.2))
        self.L(4, FadeOut(b), LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in rv], lag_ratio=0.3, run_time=1.2))
        self.L(5, FadeIn(loop, shift=UP * 0.2))


# ---------------------------------------------------------------- partial write
PW_SRC = ['printf("pipe capacity (F_GETPIPE_SZ): %d\\n", fcntl(p[1], F_GETPIPE_SZ));',
          "fcntl(p[1], F_SETFL, fcntl(p[1], F_GETFL) | O_NONBLOCK);",
          "n = write(p[1], big, sizeof big);     // big: 100000 bytes",
          "n = write(p[1], big, sizeof big);     // again, pipe now full"]
PW_OUT = ["$ ./partial          # lines 2-4 of the output",
          "pipe capacity (F_GETPIPE_SZ): 65536",
          "write(100000) to an empty non-blocking pipe -> 65536",
          "write again while it is full -> -1, errno=11 (Resource temporarily unavailable)"]


class PartialWrite(Sec):
    SID = "partial_write"

    def body(self):
        t = title("Short writes")
        c = code(PW_SRC, 18, head="demo/partial.c (excerpt)")
        tm = term(PW_OUT, 18, head=ENV)
        lost = T("34464 bytes not written, and no error", 24, RED)
        blk = chip("blocking pipe: waits for all, but a signal can interrupt it", BLUE, 20)
        sock = chip("sockets: the same. Ignore write's return value = lose data", RED, 20)
        g = fit(VGroup(c, tm, lost, blk, sock).arrange(DOWN, buff=0.25), t)
        reveal(tm, 1)
        self.add(t)
        b = hl(c.lines[0])
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), show(tm, 1, 2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[1:3]))))
        self.L(2, show(tm, 2, 3), swap(b, hl(tm.lines[2], YELLOW)), FadeIn(lost))
        self.L(3, show(tm, 3, 4), swap(b, hl(tm.lines[3], RED)))
        self.L(4, FadeOut(b), FadeIn(blk, shift=UP * 0.2))
        self.L(5, FadeIn(sock, shift=UP * 0.2))


# ---------------------------------------------------------------- write_all
WA_SRC = ["static ssize_t write_all(int fd, const char* p, size_t len) {",
          "    size_t done = 0;",
          "    while (done < len) {",
          "        ssize_t n = write(fd, p + done, len - done);",
          "        if (n < 0) {",
          "            if (errno == EINTR) continue;",
          "            return -1;",
          "        }",
          "        done += (size_t)n;",
          "    }",
          "    return (ssize_t)done;",
          "}"]


class WriteAll(Sec):
    SID = "write_all"

    def body(self):
        t = title("write_all: loop until done")
        c = code(WA_SRC, 19, head="demo/partial.c")
        tm = term(["$ ./partial          # last two lines",
                   "write_all(100000) -> 100000",
                   "reader got 100000 bytes in total"], 19, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25), t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[2:4]))
        self.L(1, Create(b), swap(b, hl(VGroup(*c.lines[2:4]), GREEN)))
        self.L(2, swap(b, hl(c.lines[5], YELLOW)))
        self.L(3, swap(b, hl(c.lines[6], RED)))
        self.L(4, swap(b, hl(c.lines[0])))
        self.L(5, show(tm, 1, 3), swap(b, hl(VGroup(*tm.lines[1:3]), GREEN)))


# ---------------------------------------------------------------- leak
LK_SRC = ["struct rlimit rl;",
          "getrlimit(RLIMIT_NOFILE, &rl);",
          "int opened = 0, fd;",
          'while ((fd = open("/dev/null", O_RDONLY)) >= 0)   // never closed',
          "    opened++;"]
LK_OUT = ["$ ulimit -n",
          "1048576",
          "$ (ulimit -n 1024; ./leak)",
          "RLIMIT_NOFILE: soft 1024, hard 1024",
          "opened 1021 fds, last open failed: errno=24 (Too many open files)"]


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("Forgetting close: EMFILE")
        c = code(LK_SRC, 20, head="demo/leak.c (excerpt)")
        tm = term(LK_OUT, 20, head=ENV)
        m = T("1021 = 1024 - 3   (0, 1, 2 already open)", 24, YELLOW, mono=True)
        srv = chip("one missing close() on an error path, repeated: same result", RED, 20)
        fit(VGroup(c, tm, m, srv).arrange(DOWN, buff=0.28), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:2]))
        self.L(1, Create(b), FadeIn(tm), show(tm, 0, 2))
        self.L(2, show(tm, 2, 4), swap(b, hl(VGroup(*tm.lines[2:4]))))
        self.L(3, show(tm, 4, 5), swap(b, VGroup(hl(VGroup(*c.lines[3:5]), RED), hl(tm.lines[4], RED))))
        self.L(4, FadeIn(m, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(srv, shift=UP * 0.2))


# ---------------------------------------------------------------- rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("Rules to take away")
        rows = [("check every read/write result; loop on short counts", GREEN),
                ("open with O_CLOEXEC (pipe2, SOCK_CLOEXEC, accept4, dup3)", YELLOW),
                ("dup and fork share the offset, a second open does not;\nO_APPEND for shared logs", BLUE),
                ("close every fd exactly once, on every path", RED),
                ("C++: a small RAII type that closes in its destructor", PURPLE)]
        g = VGroup(*[VGroup(T("•", 26, col), T(s, 24, FG)).arrange(RIGHT, buff=0.25, aligned_edge=UP) for s, col in rows])
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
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
        rows = [("fd", "index into the process's table; lowest free wins", BLUE),
                ("description", "struct file: offset + status flags -> inode", YELLOW),
                ("dup / fork", "share the description and the offset", GREEN),
                ("close-on-exec", "a bit per slot; set it with O_CLOEXEC", RED),
                ("read / write", "may do less than asked: loop", PURPLE)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.8, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  linux03: processes, fork, exec, wait", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4), t, buff=0.35)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
