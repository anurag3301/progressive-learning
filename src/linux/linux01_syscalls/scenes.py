"""linux01 scenes. Terminal text is copied from real runs of demo/run.sh
(WSL2 Ubuntu 24.04, gcc 13.3, strace 6.8). Long traces are shortened and say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedLine, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, gcc 13.3, strace 6.8)"


def reveal(tm, upto):
    """Hide terminal lines with index >= upto (they are revealed later)."""
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  01", 20, BLUE, weight="BOLD")
        big = T("What a syscall really is", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 1.6)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        prog = box("your program", 3.2, 0.9, YELLOW, size=24, sub="user mode")
        kern = box("kernel", 3.2, 0.9, RED, size=24, sub="kernel mode")
        row = VGroup(prog, kern).arrange(RIGHT, buff=3.4).shift(DOWN * 0.5)
        a = arrow(prog, kern, color=FG)
        lab = T("system call", 22, FG).next_to(a, UP, buff=0.1)
        self.L(1, LaggedStart(FadeIn(prog), GrowArrow(a), FadeIn(lab), FadeIn(kern), lag_ratio=0.4, run_time=1.6))
        chips = VGroup(*[chip(s, PURPLE, 20) for s in ("strace", "raw syscalls", "errno", "cost", "vDSO")])
        chips.arrange(RIGHT, buff=0.3).next_to(row, DOWN, buff=0.6)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.25, run_time=2))
        env = T("Ubuntu 24.04 on WSL 2  ·  GCC 13.3  ·  strace 6.8  ·  x86-64  ·  all output is real", 20, GREEN)
        env.next_to(chips, DOWN, buff=0.45)
        self.L(3, FadeIn(env, shift=UP * 0.2))


class Privilege(Sec):
    SID = "privilege"

    def body(self):
        t = title("Two worlds")
        user = Rectangle(width=12.4, height=1.9, color=YELLOW, fill_color=PANEL, fill_opacity=1)
        kern = Rectangle(width=12.4, height=1.9, color=RED, fill_color=PANEL, fill_opacity=1)
        VGroup(user, kern).arrange(DOWN, buff=0.35).next_to(t, DOWN, buff=0.35)
        ul = T("user mode", 26, YELLOW, weight="BOLD").move_to(user.get_corner(UP + LEFT) + RIGHT * 1.3 + DOWN * 0.35)
        kl = T("kernel mode", 26, RED, weight="BOLD").move_to(kern.get_corner(UP + LEFT) + RIGHT * 1.45 + DOWN * 0.35)
        self.add(t)
        self.L(0, [FadeIn(user), FadeIn(kern)], [FadeIn(ul), FadeIn(kl)])
        app = box("your program", 2.8, 0.8, YELLOW, size=22).move_to(user).shift(LEFT * 2.5 + DOWN * 0.2)
        no = T("cannot touch: hardware,\nother processes' memory, page tables", 20, DIM)
        no.next_to(app, RIGHT, buff=0.4)
        self.L(1, FadeIn(app), FadeIn(no, shift=LEFT * 0.2))
        kb = box("kernel", 2.8, 0.8, RED, size=22).move_to(kern).shift(LEFT * 2.5 + DOWN * 0.2)
        yes = T("everything allowed: devices, all memory, scheduling", 20, DIM).next_to(kb, RIGHT, buff=0.4)
        self.L(2, FadeIn(kb), FadeIn(yes, shift=LEFT * 0.2))
        r3 = T("x86: ring 3   ·   ARM: EL0", 20, YELLOW).move_to(user.get_corner(UP + RIGHT) + LEFT * 2.0 + DOWN * 0.35)
        r0 = T("x86: ring 0   ·   ARM: EL1", 20, RED).move_to(kern.get_corner(UP + RIGHT) + LEFT * 2.0 + DOWN * 0.35)
        self.L(3, [FadeIn(r3), FadeIn(r0)])
        gate = box("syscall entry", 2.6, 0.6, GREEN, size=20).move_to((user.get_bottom() + kern.get_top()) / 2)
        gate.set_x(-5.0)
        self.L(4, FadeIn(gate, scale=1.2), Indicate(gate, color=GREEN))


class Mechanism(Sec):
    SID = "mechanism"

    def body(self):
        t = title("The x86-64 calling convention for syscalls")
        regs = [("rax", "1", "number: write"), ("rdi", "1", "fd"), ("rsi", "buf", "pointer"),
                ("rdx", "17", "length"), ("r10", "-", "arg 4"), ("r8", "-", "arg 5"), ("r9", "-", "arg 6")]
        cells = VGroup()
        for r, v, d in regs:
            name = T(r, 22, DIM, mono=True)
            val = box(v, 1.3, 0.75, YELLOW if r == "rax" else BLUE, size=24)
            desc = T(d, 15, DIM)
            g = VGroup(name, val, desc).arrange(DOWN, buff=0.1)
            cells.add(g)
        cells.arrange(RIGHT, buff=0.25).next_to(t, DOWN, buff=0.5)
        self.add(t)
        self.L(0, FadeIn(cells[0], shift=UP * 0.2), FadeIn(T("write(1, buf, 17)", 22, GREEN, mono=True)
                                                         .next_to(cells, DOWN, buff=0.15).to_edge(LEFT, buff=0.9)))
        self.L(1, Indicate(cells[0], color=YELLOW))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cells[1:]], lag_ratio=0.2, run_time=1.6))
        ins = box("syscall", 2.4, 0.8, GREEN, size=26).next_to(cells, DOWN, buff=0.9).to_edge(LEFT, buff=0.6)
        kern = box("kernel entry", 2.6, 0.8, RED, size=22).next_to(ins, RIGHT, buff=1.0)
        self.L(3, FadeIn(ins), [GrowArrow(arrow(ins, kern)), FadeIn(kern)])
        tbl = code(["1   common   write   sys_write"], 18, language="text",
                   head="arch/x86/entry/syscalls/syscall_64.tbl").next_to(kern, RIGHT, buff=0.4)
        ret = T("result -> rax", 20, YELLOW).next_to(kern, DOWN, buff=0.25)
        self.L(4, FadeIn(tbl, shift=LEFT * 0.2), FadeIn(ret))
        arm = T("arm64:  number in x8,  args in x0-x5,  instruction  svc #0,  result in x0", 19, PURPLE)
        arm.next_to(VGroup(ins, kern, tbl), DOWN, buff=0.55).set_x(0)
        self.L(5, FadeIn(arm, shift=UP * 0.2))


class Wrappers(Sec):
    SID = "wrappers"

    def body(self):
        t = title("The C library in between")
        layers = [("printf(\"...\")", "your code", YELLOW), ("stdio buffer", "glibc", BLUE),
                  ("write(fd, buf, n)", "glibc wrapper", BLUE), ("syscall", "instruction", GREEN),
                  ("sys_write", "kernel", RED)]
        st = VGroup(*[box(a, 4.0, 0.7, c, size=22, sub=b, subsize=14) for a, b, c in layers])
        st.arrange(DOWN, buff=0.22).next_to(t, DOWN, buff=0.35).to_edge(LEFT, buff=1.2)
        arrs = VGroup(*[arrow(st[i], st[i + 1], how="down") for i in range(4)])
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(s) for s in st], lag_ratio=0.15, run_time=1.2), FadeIn(arrs))
        b = hl(st[2], YELLOW, buff=0.06)
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(st[0], st[1]), YELLOW, buff=0.06)))
        k = T("kernel returns  -2", 26, RED, mono=True).next_to(st[4], RIGHT, buff=0.8)
        self.L(3, [FadeOut(b), FadeIn(k, shift=LEFT * 0.2)])
        w = T("wrapper returns  -1\nerrno = 2  (ENOENT)", 26, GREEN, mono=True).next_to(st[2], RIGHT, buff=0.8)
        up = arrow(k, w, color=GREEN, how="up")
        self.L(4, GrowArrow(up), FadeIn(w, shift=LEFT * 0.2))


TRACE = ['$ strace ./hello            # shortened',
         'execve("./hello", ["./hello"], 0x7fff27601c20 /* 22 vars */) = 0',
         'openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3',
         'openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3',
         'mmap(NULL, 2174352, PROT_READ, MAP_PRIVATE|MAP_DENYWRITE, 3, 0) = 0x7cb9dec00000',
         '...',
         'arch_prctl(ARCH_SET_FS, 0x7cb9defa2740) = 0',
         'set_robust_list(0x7cb9defa2a20, 24)     = 0',
         'mprotect(0x7cb9dee00000, 16384, PROT_READ) = 0',
         '...',
         'write(1, "Hello, syscalls!\\n", 17) = 17',
         'exit_group(0)                           = ?',
         '+++ exited with 0 +++']


class Trace(Sec):
    SID = "trace"

    def body(self):
        t = title("strace: watch every syscall")
        tm = term(TRACE, 18, head=ENV).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[1])
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(*tm.lines[2:5]))))
        self.L(3, Transform(b, hl(VGroup(*tm.lines[6:9]))))
        self.L(4, Transform(b, hl(tm.lines[10], GREEN)))
        self.L(5, Transform(b, hl(tm.lines[11], RED)))


COUNT = ['$ strace -c ./hello        # rows shortened',
         '% time     seconds  usecs/call     calls    errors syscall',
         '------ ----------- ----------- --------- --------- ----------------',
         '  0.00    0.000000           0         1           write',
         '  0.00    0.000000           0         8           mmap',
         '  0.00    0.000000           0         3           mprotect',
         '  0.00    0.000000           0         2           openat',
         '  0.00    0.000000           0         1         1 access',
         '  0.00    0.000000           0         1           execve',
         '  ...     (12 more rows)',
         '------ ----------- ----------- --------- --------- ----------------',
         '100.00    0.000000           0        34         1 total']


class Count(Sec):
    SID = "count"

    def body(self):
        t = title("Counting the calls")
        tm = term(COUNT, 18, head=ENV).next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[11], YELLOW)
        self.L(1, Create(b))
        self.L(2, Transform(b, VGroup(hl(VGroup(*tm.lines[4:7]), BLUE), hl(tm.lines[8], BLUE))))
        self.L(3, Transform(b, hl(tm.lines[7], RED)))


RAW = ['const char msg[] = "via syscall()\\n";',
       'syscall(SYS_write, 1, msg, sizeof msg - 1);',
       '',
       'const char msg2[] = "via raw asm\\n";',
       'long ret;',
       '__asm__ volatile ("syscall"',
       '    : "=a"(ret)',
       '    : "a"(1L), "D"(1L), "S"(msg2), "d"(sizeof msg2 - 1)',
       '    : "rcx", "r11", "memory");']


class Direct(Sec):
    SID = "direct"

    def body(self):
        t = title("Skipping the wrapper")
        c = code(RAW, 19, head="demo/raw.c (excerpt)").next_to(t, DOWN, buff=0.35)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1])
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(*c.lines[5:9]))))
        self.L(3, Transform(b, hl(c.lines[8], RED)))
        tm = term(["$ ./raw", "via syscall()", "via raw asm",
                   "$ strace -e trace=write ./raw > /dev/null      # shortened",
                   'write(1, "via syscall()\\n", 14)         = 14',
                   'write(1, "via raw asm\\n", 12)           = 12'], 19, head=ENV)
        tm.next_to(t, DOWN, buff=0.35)
        self.L(4, [FadeOut(c), FadeOut(b)], FadeIn(tm, shift=UP * 0.2), Create(hl(VGroup(*tm.lines[4:6]), GREEN)))
        note = T("this is all a wrapper really does", 26, YELLOW).next_to(tm, DOWN, buff=0.4)
        self.L(5, FadeIn(note, shift=UP * 0.2))


OPEN = ['int fd = open("/nope", O_RDONLY);                 // libc wrapper',
        'long a = syscall(SYS_open, "/nope", O_RDONLY);    // generic helper',
        '__asm__ volatile ("syscall" : "=a"(ret)           // raw: rax = 2 (open)',
        '                  : "a"(2L), "D"("/nope"), "S"(0L)',
        '                  : "rcx", "r11", "memory");']


class Errors(Sec):
    SID = "errors"

    def body(self):
        t = title("When a syscall fails")
        c = code(OPEN, 18, head="demo/raw.c (excerpt)").next_to(t, DOWN, buff=0.3)
        out = term(["$ ./raw                  # last three lines",
                    "open() = -1, errno = 2 (No such file or directory)",
                    "syscall(SYS_open) = -1",
                    "raw open = -2 (that is -ENOENT, ENOENT = 2)"], 19, head=ENV)
        out.next_to(c, DOWN, buff=0.3)
        reveal(out, 2)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(out.lines[1], YELLOW)
        self.L(1, FadeIn(out), Create(b))
        self.L(2, show(out, 2, 3), Transform(b, hl(out.lines[2], YELLOW)))
        self.L(3, show(out, 3, 4), Transform(b, hl(out.lines[3], RED)))
        st = term(['$ strace -e trace=open,openat ./raw > /dev/null      # shortened',
                   'openat(AT_FDCWD, "/nope", O_RDONLY)     = -1 ENOENT (No such file or directory)',
                   'open("/nope", O_RDONLY)                 = -1 ENOENT (No such file or directory)',
                   'open("/nope", O_RDONLY)                 = -1 ENOENT (No such file or directory)'],
                  18, head=ENV).next_to(t, DOWN, buff=0.3)
        self.L(4, [FadeOut(c), FadeOut(out), FadeOut(b)], FadeIn(st, shift=UP * 0.2),
               Create(hl(st.lines[1], GREEN)))
        rule = chip("always check the return value", YELLOW, 24).next_to(st, DOWN, buff=0.5)
        self.L(5, FadeIn(rule, shift=UP * 0.2))


class Buffering(Sec):
    SID = "buffering"

    def body(self):
        t = title("Buffering saves syscalls")
        c = code(["for (int i = 1; i <= 3; i++) {", '    printf("line %d\\n", i);',
                  "    if (argc > 1) fflush(stdout);", "}"], 19, head="demo/buffered.c (excerpt)")
        t1 = term(["$ strace -e trace=write ./buffered > out.txt",
                   'write(1, "line 1\\nline 2\\nline 3\\n", 21) = 21'], 19, head=ENV)
        t2 = term(["$ strace -e trace=write ./buffered flush > out.txt",
                   'write(1, "line 1\\n", 7)                 = 7',
                   'write(1, "line 2\\n", 7)                 = 7',
                   'write(1, "line 3\\n", 7)                 = 7'], 19, head=ENV)
        right = VGroup(t1, t2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        both = VGroup(c, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        if both.width > 13.2:
            both.scale_to_fit_width(13.2)
        both.next_to(t, DOWN, buff=0.35).set_x(0)
        reveal(t1, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(t1))
        self.L(1, show(t1, 1, 2), Create(hl(t1.lines[1], GREEN)))
        note = T("output is a file:\nstdio uses a full buffer", 22, YELLOW).next_to(c, DOWN, buff=0.4).align_to(c, LEFT)
        self.L(2, FadeIn(note, shift=LEFT * 0.2))
        self.L(3, FadeIn(t2, shift=UP * 0.2), Create(hl(c.lines[2], BLUE)))
        win = chip("fewer syscalls  =  less overhead", GREEN, 22).next_to(note, DOWN, buff=0.4).align_to(c, LEFT)
        self.L(4, FadeIn(win, shift=LEFT * 0.2))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What does a syscall cost?")
        tm = term(["$ ./cost              # 1,000,000 calls each",
                   "function call        :    1.7 ns",
                   "clock_gettime (vDSO) :   20.7 ns",
                   "getppid (syscall)    :  143.1 ns"], 20, head=ENV)
        tm.next_to(t, DOWN, buff=0.3).to_edge(LEFT, buff=0.8)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        scale = 8.0 / 143.1
        x0 = LEFT * 5.2
        rows = [("function", 1.7, GREEN), ("syscall", 143.1, RED)]
        bars = VGroup()
        for i, (n, v, col) in enumerate(rows):
            lab = T(n, 22, FG).move_to(x0 + DOWN * (0.2 + 0.8 * i), aligned_edge=RIGHT)
            bar = Rectangle(width=max(v * scale, 0.04), height=0.45, color=col, fill_color=col, fill_opacity=0.85)
            bar.next_to(lab, RIGHT, buff=0.3)
            val = T(f"{v} ns", 20, col).next_to(bar, RIGHT, buff=0.15)
            bars.add(VGroup(lab, bar, val))
        bars.next_to(tm, DOWN, buff=0.5).to_edge(LEFT, buff=0.8)
        self.L(1, FadeIn(bars[0][0]), GrowFromEdge(bars[0][1], LEFT), FadeIn(bars[0][2]))
        self.L(2, FadeIn(bars[1][0]), GrowFromEdge(bars[1][1], LEFT, run_time=1.2), FadeIn(bars[1][2]))
        x = T("about 100x", 30, YELLOW, weight="BOLD").next_to(tm, RIGHT, buff=0.8)
        why = T("mode switch +\nentry/exit mitigations", 20, DIM).next_to(x, DOWN, buff=0.15)
        self.L(3, FadeIn(x, scale=1.2), FadeIn(why))
        warn = chip("WSL 2 runs in a VM: measure on your own system", YELLOW, 20)
        warn.next_to(bars, DOWN, buff=0.45).to_edge(LEFT, buff=0.8)
        self.L(4, FadeIn(warn, shift=UP * 0.2))
        st = T("under strace:\n95264.4 ns per getppid", 20, RED, mono=True).next_to(why, DOWN, buff=0.4).align_to(x, LEFT)
        self.L(5, FadeIn(st, shift=LEFT * 0.2))


class Vdso(Sec):
    SID = "vdso"

    def body(self):
        t = title("The vDSO: syscalls without the kernel")
        tm = term(["$ strace -f -c -e trace=clock_gettime,getppid ./cost",
                   "% time     seconds  usecs/call     calls    errors syscall",
                   "------ ----------- ----------- --------- --------- ----------------",
                   "100.00   16.800116          16   1000000           getppid",
                   "------ ----------- ----------- --------- --------- ----------------",
                   "100.00   16.800116          16   1000000           total"], 18, head=ENV)
        tm.next_to(t, DOWN, buff=0.3)
        self.add(t)
        v = T("clock_gettime (vDSO) :   20.7 ns", 24, GREEN, mono=True).next_to(t, DOWN, buff=0.4)
        self.L(0, FadeIn(v, shift=UP * 0.2))
        hb = hl(tm.lines[3], YELLOW)
        self.L(1, [FadeOut(v), FadeIn(tm, shift=UP * 0.2)], Create(hb))
        proc = Rectangle(width=6.0, height=1.9, color=YELLOW, fill_color=PANEL, fill_opacity=1)
        kern = Rectangle(width=6.0, height=0.9, color=RED, fill_color=PANEL, fill_opacity=1)
        grp = VGroup(proc, kern).arrange(DOWN, buff=0.3).next_to(t, DOWN, buff=0.4)
        app = box("your code", 2.2, 0.7, YELLOW, size=20).move_to(proc).shift(LEFT * 1.6)
        vd = box("[vdso]", 2.2, 0.7, GREEN, size=20, sub="clock_gettime").move_to(proc).shift(RIGHT * 1.6)
        kl = T("kernel", 20, RED).move_to(kern)
        self.L(2, [FadeOut(tm), FadeOut(hb), FadeIn(proc), FadeIn(kern), FadeIn(kl)],
               [FadeIn(app), FadeIn(vd), GrowArrow(arrow(app, vd))])
        data = T("kernel updates the time data\nin a page shared read-only\nwith every process", 18, DIM).next_to(grp, RIGHT, buff=0.4)
        self.L(3, FadeIn(data), Indicate(vd, color=GREEN))
        mp = term(["$ grep vdso /proc/self/maps",
                   "79879cbc0000-79879cbc2000 r-xp 00000000 00:00 0      [vdso]"], 18, head=ENV)
        mp.next_to(grp, DOWN, buff=0.35)
        self.L(4, FadeIn(mp, shift=LEFT * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("boundary", "user code asks the kernel through system calls", YELLOW),
                ("mechanism", "number in rax, args in registers, one instruction", BLUE),
                ("libc", "wrappers: -1 + errno, and buffering to save calls", PURPLE),
                ("cost", "~100x a function call here; vDSO skips the kernel", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.6, 0.75, c, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(t, DOWN, buff=0.4)
        self.add(t)
        for i in range(4):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        nx = chip("Next  ·  linux02: file descriptors", BLUE, 22).next_to(g, DOWN, buff=0.45)
        self.L(4, FadeIn(nx, shift=UP * 0.2))
