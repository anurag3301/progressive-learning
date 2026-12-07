"""linux04 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS,
Ubuntu 24.04, kernel 6.8, gcc 13.3, glibc 2.39, strace 6.8, gdb 15.1). PIDs differ
per run. Shortened or trimmed output says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3, glibc 2.39)"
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
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  04", 20, BLUE, weight="BOLD")
        big = T("Signals", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("linux03: fork, exec, wait", DIM, 20), chip("+ interrupting a running process", GREEN, 20))
        prev.arrange(RIGHT, buff=0.3).next_to(bar, DOWN, buff=0.4)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("default actions", "how a handler runs", "async-signal-safe")])
        t1.arrange(RIGHT, buff=0.25).next_to(prev, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("masks", "signalfd", "clean shutdown on SIGTERM")])
        t2.arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  gcc 13.3  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, Indicate(big, color=BLUE))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.4))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.4))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- what is
class WhatIs(Sec):
    SID = "what_is"

    def body(self):
        t = title("A signal: a number, delivered asynchronously")
        proc = box("your process", 3.4, 1.3, BLUE, size=26, sub="running anything")
        srcs = [("kernel: faults", "SIGSEGV, SIGPIPE", RED),
                ("kernel: events", "SIGCHLD, SIGALRM", YELLOW),
                ("other processes", "kill(pid, sig)", PURPLE),
                ("terminal", "Ctrl-C: SIGINT", GREEN)]
        bs = VGroup(*[box(a, 3.6, 1.0, c, size=20, sub=b, subsize=17) for a, b, c in srcs]).arrange(DOWN, buff=0.25)
        fit(VGroup(bs, proc).arrange(RIGHT, buff=2.6))
        ars = [arrow(b, proc, color=b[0].get_stroke_color()) for b in bs]
        self.add(t)
        self.L(0, FadeIn(proc))
        self.L(1, FadeIn(bs[0], shift=RIGHT * 0.2), GrowArrow(ars[0]))
        self.L(2, FadeIn(bs[1], shift=RIGHT * 0.2), GrowArrow(ars[1]))
        self.L(3, FadeIn(bs[2], shift=RIGHT * 0.2), GrowArrow(ars[2]))
        self.L(4, FadeIn(bs[3], shift=RIGHT * 0.2), GrowArrow(ars[3]))


# ---------------------------------------------------------------- numbers
KL_OUT = ['$ bash -c "kill -l" | head -4',
          " 1) SIGHUP      2) SIGINT      3) SIGQUIT     4) SIGILL      5) SIGTRAP",
          " 6) SIGABRT     7) SIGBUS      8) SIGFPE      9) SIGKILL    10) SIGUSR1",
          "11) SIGSEGV    12) SIGUSR2    13) SIGPIPE    14) SIGALRM    15) SIGTERM",
          "16) SIGSTKFLT  17) SIGCHLD    18) SIGCONT    19) SIGSTOP    20) SIGTSTP"]


class Numbers(Sec):
    SID = "numbers"

    def body(self):
        t = title("Signal numbers")
        tm = term(KL_OUT, 20, head=ENV + "  (tabs shown as spaces)")
        n1 = chip("x86 and ARM numbers; Alpha, SPARC, MIPS differ", YELLOW, 20)
        n2 = chip("in code and scripts: use the names", GREEN, 20)
        n3 = chip("then real-time signals: SIGRTMIN ... SIGRTMAX", PURPLE, 20)
        notes = VGroup(n1, n2, n3).arrange(DOWN, buff=0.2)
        fit(VGroup(tm, notes).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        idx = [(1, 1), (2, 3), (3, 0), (3, 4), (4, 1)]
        b = VGroup(*[hl(tm.lines[r], YELLOW, buff=0.03) for r, _ in idx[:1]])
        self.L(1, Create(b), Indicate(VGroup(*tm.lines[1:5]), color=YELLOW, scale_factor=1.03))
        self.L(2, FadeOut(b), FadeIn(n1, shift=UP * 0.2))
        self.L(3, FadeIn(n2, shift=UP * 0.2))
        self.L(4, FadeIn(n3, shift=UP * 0.2))


# ---------------------------------------------------------------- dispositions
class Dispositions(Sec):
    SID = "dispositions"

    def body(self):
        t = title("Dispositions and default actions")
        three = VGroup(*[chip(s, c, 22) for s, c in (("default action", BLUE), ("ignore (SIG_IGN)", DIM), ("handler", GREEN))])
        three.arrange(RIGHT, buff=0.4)
        acts = [("Term", "end the process", "SIGTERM, SIGINT, SIGPIPE, SIGALRM, SIGKILL"),
                ("Core", "end + core dump", "SIGSEGV, SIGQUIT, SIGABRT"),
                ("Ign", "ignore", "SIGCHLD, SIGURG, SIGWINCH"),
                ("Stop", "suspend", "SIGSTOP, SIGTSTP"),
                ("Cont", "resume if stopped", "SIGCONT")]
        rows = VGroup()
        for a, d, ex in acts:
            r = VGroup(box(a, 1.5, 0.55, YELLOW, size=20), T(d, 20, FG), T(ex, 18, DIM, mono=True))
            r[1].next_to(r[0], RIGHT, buff=0.3)
            r[2].next_to(r[0], RIGHT, buff=3.0)
            rows.add(r)
        rows.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        q = VGroup(T("signal(7):", 18, DIM),
                   T('"SIGKILL and SIGSTOP cannot be caught, blocked, or ignored."', 22, RED)).arrange(DOWN, buff=0.08)
        fit(VGroup(three, rows, q).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in three], lag_ratio=0.3, run_time=1.2))
        self.L(1, Indicate(three[0], color=BLUE))
        self.L(2, LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows[:3]], lag_ratio=0.3, run_time=1.4))
        self.L(3, LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows[3:]], lag_ratio=0.3, run_time=1.0))
        self.L(4, FadeIn(q, shift=UP * 0.2))
        self.L(5, Indicate(q[1], color=RED))


# ---------------------------------------------------------------- defaults run
DF_SRC = ["pid_t a = fork();",
          "if (a == 0) { pause(); _exit(0); }          // waits forever",
          "kill(a, SIGTERM);",
          "pid_t b = fork();",
          "if (b == 0) { volatile int* p = NULL; *p = 1; _exit(0); }",
          "pid_t c = fork();                           // pipe fd[2]",
          'if (c == 0) { close(fd[0]); write(fd[1], "x", 1); _exit(0); }']
DF_OUT = ["$ ./defaults",
          "child 1: SIGTERM           killed by signal 15 (TERM)",
          "child 2: *NULL = 1         killed by signal 11 (SEGV), core dumped",
          "child 3: write, no reader  killed by signal 13 (PIPE)",
          "$ sleep 100 & pid=$!",
          "$ kill -TERM $pid; wait $pid; echo \"shell: exit status $?\"",
          "Terminated",
          "shell: exit status 143"]


class DefaultsRun(Sec):
    SID = "defaults_run"

    def body(self):
        t = title("Default actions, live")
        c = code(DF_SRC, 18, head="demo/defaults.c (excerpt; the parent waits and decodes each status)")
        tm = term(DF_OUT, 18, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(VGroup(*c.lines[0:3])), hl(tm.lines[1]))
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 3), swap(b, VGroup(hl(VGroup(*c.lines[3:5]), RED), hl(tm.lines[2], RED))))
        self.L(3, show(tm, 3, 4), swap(b, VGroup(hl(VGroup(*c.lines[5:7]), YELLOW), hl(tm.lines[3], YELLOW))))
        self.L(4, show(tm, 4, 8), swap(b, hl(tm.lines[7], GREEN)))
        n = chip("143 = 128 + 15", GREEN, 22).next_to(tm.lines[7], RIGHT, buff=0.6)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(5, FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- delivery
class Delivery(Sec):
    SID = "delivery"

    def body(self):
        t = title("How a signal is delivered")
        nums = ["1", "2", "...", "10", "15", "17"]
        pend = cells(nums, w=0.8, h=0.55, color=YELLOW, size=18)
        mask = cells(nums, w=0.8, h=0.55, color=BLUE, size=18)
        pl = T("pending", 20, YELLOW)
        ml = T("blocked mask (per thread)", 20, BLUE)
        prow = VGroup(pl, pend).arrange(RIGHT, buff=0.3)
        mrow = VGroup(ml, mask).arrange(RIGHT, buff=0.3)
        sets = VGroup(prow, mrow).arrange(DOWN, buff=0.25, aligned_edge=RIGHT)
        flow = VGroup(*[chip(s, c, 19) for s, c in (
            ("return to user space", PURPLE), ("frame on user stack", YELLOW), ("handler()", GREEN),
            ("restorer: rt_sigreturn", RED), ("resume", BLUE))]).arrange(RIGHT, buff=0.45)
        fit(VGroup(sets, flow).arrange(DOWN, buff=0.8))
        ars = VGroup(*[arrow(flow[i], flow[i + 1]) for i in range(4)])
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(prow), pend[4][0].animate.set_fill(YELLOW, opacity=0.5))
        self.L(2, FadeIn(mrow), mask[3][0].animate.set_fill(BLUE, opacity=0.5))
        self.L(3, FadeIn(flow[0], shift=RIGHT * 0.2))
        self.L(4, GrowArrow(ars[0]), FadeIn(flow[1]), GrowArrow(ars[1]), FadeIn(flow[2]))
        self.L(5, GrowArrow(ars[2]), FadeIn(flow[3]), GrowArrow(ars[3]), FadeIn(flow[4]))


# ---------------------------------------------------------------- sigaction
SA_SRC = ["static volatile sig_atomic_t got_sig, got_pid;",
          " ",
          "static void on_signal(int sig, siginfo_t* si, void* ctx) {",
          "    got_sig = sig;",
          "    got_pid = si->si_pid;",
          "}",
          " ",
          "struct sigaction sa;",
          "memset(&sa, 0, sizeof sa);",
          "sa.sa_sigaction = on_signal;",
          "sa.sa_flags = SA_SIGINFO;",
          "sigemptyset(&sa.sa_mask);",
          "sigaction(SIGUSR1, &sa, NULL);"]


class Sigaction(Sec):
    SID = "sigaction"

    def body(self):
        t = title("Installing a handler: sigaction")
        c = code(SA_SRC, 19, head="demo/handler.c (excerpt)")
        w = VGroup(T("signal(2):", 18, DIM), T('"Avoid its use: use sigaction(2) instead."', 22, RED)).arrange(DOWN, buff=0.08)
        fit(VGroup(c, w).arrange(DOWN, buff=0.3))
        self.add(t)
        b = hl(VGroup(*c.lines[7:13]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, VGroup(hl(c.lines[10], GREEN), hl(c.lines[2], GREEN))))
        self.L(2, swap(b, hl(c.lines[4], YELLOW)))
        self.L(3, swap(b, hl(c.lines[11], PURPLE)))
        self.L(4, swap(b, VGroup(hl(c.lines[0], BLUE), hl(VGroup(*c.lines[3:5]), BLUE))))
        self.L(5, FadeOut(b), FadeIn(w, shift=UP * 0.2))


# ---------------------------------------------------------------- strace run
ST_OUT = ["$ ./handler",
          "my pid is 238494, sending myself SIGUSR1",
          "back in main: handler saw signal 10 (USR1) from pid 238494",
          "$ strace -e trace=rt_sigaction,kill,rt_sigreturn ./handler   # program output removed",
          "rt_sigaction(SIGUSR1, {sa_handler=0x5e952a470320, sa_mask=[],",
          "    sa_flags=SA_RESTORER|SA_SIGINFO, sa_restorer=0x7409e1e45330}, NULL, 8) = 0",
          "kill(238499, SIGUSR1)                   = 0",
          "--- SIGUSR1 {si_signo=SIGUSR1, si_code=SI_USER, si_pid=238499, si_uid=1000} ---",
          "rt_sigreturn({mask=[]})                 = 0",
          "+++ exited with 0 +++"]


class StraceRun(Sec):
    SID = "strace_run"

    def body(self):
        t = title("What strace sees")
        tm = term(ST_OUT, 18, head=ENV + "  (one long line wrapped)")
        n = chip("not a normal call: the kernel sets it up and undoes it", BLUE, 20)
        fit(VGroup(tm, n).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[1:3]))
        self.L(1, show(tm, 1, 3), Create(b))
        self.L(2, show(tm, 3, 6), swap(b, hl(VGroup(*tm.lines[4:6]), YELLOW)))
        self.L(3, show(tm, 6, 8), swap(b, hl(tm.lines[7], GREEN)))
        self.L(4, show(tm, 8, 10), swap(b, hl(tm.lines[8], RED)))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- EINTR
EI_SRC = ["static void on_alarm(int sig) {",
          "    int saved = errno;                  // write() may change errno",
          "    if (++ticks == 3)",
          '        write(fds[1], "!", 1);           // async-signal-safe',
          "    errno = saved;",
          "}",
          "...",
          "sa.sa_flags = flags;                    // 0, then SA_RESTART",
          "setitimer(ITIMER_REAL, &it, NULL);      // every 0.2 s",
          "ssize_t n = read(fds[0], &c, 1);        // blocks: pipe is empty"]
EI_OUT = ["$ ./eintr",
          "no SA_RESTART:  read returned -1, errno=EINTR (Interrupted system call) after 1 signal(s)",
          "SA_RESTART:     read returned 1 ('!') after 3 signal(s)"]


class Eintr(Sec):
    SID = "eintr"

    def body(self):
        t = title("Interrupted system calls: EINTR")
        o1 = chip("no SA_RESTART: fails with EINTR", RED, 20)
        o2 = chip("SA_RESTART: restarted by the kernel", GREEN, 20)
        outs = VGroup(o1, o2).arrange(RIGHT, buff=0.5)
        c = code(EI_SRC, 18, head="demo/eintr.c (excerpt)")
        tm = term(EI_OUT, 18, head=ENV)
        fit(VGroup(outs, c, tm).arrange(DOWN, buff=0.25))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[9])
        self.L(1, Create(b))
        self.L(2, FadeIn(o1, shift=UP * 0.2))
        self.L(3, FadeIn(o2, shift=UP * 0.2))
        self.L(4, swap(b, VGroup(hl(c.lines[8], YELLOW), hl(VGroup(*c.lines[2:4]), YELLOW))))
        self.L(5, FadeIn(tm), show(tm, 1, 3), swap(b, VGroup(hl(tm.lines[1], RED), hl(tm.lines[2], GREEN))))
        self.L(6, FadeOut(b), Indicate(o1, color=RED))


# ---------------------------------------------------------------- safety
class Safety(Sec):
    SID = "safety"

    def body(self):
        t = title("Async-signal-safety")
        prog = cells(["...", "lock", "update", "update", "unlock", "..."], w=1.5, h=0.65, color=BLUE, size=18)
        pl = T("main: inside malloc()", 20, BLUE).next_to(prog, UP, buff=0.15)
        hnd = box("handler: malloc() again", 4.2, 0.75, RED, size=20)
        q = VGroup(T("signal-safety(7):", 18, DIM),
                   T('"can be safely called from within a signal handler"', 22, YELLOW)).arrange(DOWN, buff=0.08)
        ok = VGroup(T("safe", 22, GREEN, weight="BOLD"), T("write  _exit  kill\nsigaction  read", 20, FG, mono=True)).arrange(DOWN, buff=0.1)
        no = VGroup(T("not safe", 22, RED, weight="BOLD"), T("printf  malloc  free\nmost of the C++ library", 20, FG, mono=True)).arrange(DOWN, buff=0.1)
        er = chip("save errno on entry, restore it on exit", PURPLE, 20)
        lists = VGroup(ok, no).arrange(RIGHT, buff=1.5, aligned_edge=UP)
        top = VGroup(pl, prog)
        hnd.next_to(prog, DOWN, buff=0.5)
        fit(VGroup(VGroup(top, hnd), q, lists, er).arrange(DOWN, buff=0.3))
        ar = arrow(prog[2], hnd, color=RED, how="down")
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(top), Indicate(prog[2], color=YELLOW))
        self.L(2, GrowArrow(ar), FadeIn(hnd))
        self.L(3, FadeIn(q, shift=UP * 0.2))
        self.L(4, FadeIn(ok, shift=UP * 0.2), FadeIn(no, shift=UP * 0.2))
        self.L(5, FadeIn(er, shift=UP * 0.2))


# ---------------------------------------------------------------- deadlock run
UN_SRC = ["static void on_alarm(int sig) {",
          "    void* q = malloc(5000);          // NOT async-signal-safe",
          "    free(q);",
          "}",
          "...",
          "pthread_create(&t, NULL, idle, NULL);   // one idle thread",
          "struct itimerval it = {{0, 50}, {0, 50}};",
          "setitimer(ITIMER_REAL, &it, NULL);",
          "for (unsigned long i = 1;; ++i) {",
          "    void* p = malloc(4096 + (i % 64) * 16);",
          "    free(p);",
          "}"]
DL_OUT = ["$ timeout 10 ./unsafe2; echo \"exit status $?\"",
          "exit status 124",
          "$ timeout -s INT 6 gdb -q -batch -ex run -ex bt ./unsafe2   # filtered",
          "#0  futex_wait (private=0, expected=2, futex_word=0x7ffff7e04ac0 <main_arena>)",
          "#1  __GI___lll_lock_wait_private (futex=futex@entry=0x7ffff7e04ac0 <main_arena>)",
          "#2  0x00007ffff7cada00 in __GI___libc_malloc (bytes=5000) at ./malloc/malloc.c:3334",
          "#3  0x00005555555553c2 in on_alarm ()",
          "#4  <signal handler called>",
          "#5  0x00007ffff7cad7c3 in __GI___libc_malloc (bytes=4944) at ./malloc/malloc.c:3334",
          "#6  0x0000555555555276 in main ()"]


class DeadlockRun(Sec):
    SID = "deadlock_run"

    def body(self):
        t = title("Breaking the rule: malloc in a handler")
        c = code(UN_SRC, 19, head="demo/unsafe2.c (excerpt)")
        tm = term(DL_OUT, 18, head=ENV + "  (gdb paths trimmed)")
        fit(c)
        fit(tm)
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[8:12]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, VGroup(hl(VGroup(*c.lines[6:8]), YELLOW), hl(VGroup(*c.lines[0:4]), RED))))
        self.L(2, swap(b, hl(c.lines[5], PURPLE)))
        self.L(3, [FadeOut(c), FadeOut(b), FadeIn(tm)], show(tm, 1, 2))
        b2 = VGroup(hl(VGroup(*tm.lines[3:7]), RED), hl(VGroup(*tm.lines[8:10]), YELLOW))
        self.L(4, show(tm, 2, 10), Create(b2))
        self.L(5, Indicate(VGroup(*tm.lines[3:5]), color=RED, scale_factor=1.03))


# ---------------------------------------------------------------- single thread
ST1_OUT = ["$ timeout 3 ./unsafe | tail -1          # no idle thread",
           "64000000 allocations, 57330 signals handled",
           "$ timeout -s INT 3 gdb -q -batch -ex run -ex bt ./unsafe   # filtered",
           "#0  0x00005555555552e0 in on_alarm ()",
           "#1  <signal handler called>",
           "#2  systrim (pad=131072, ...) at ./malloc/malloc.c:2974",
           "#3  0x00007ffff7cade8e in __GI___libc_free (mem=0x5555555592a0)",
           "#4  0x00005555555551ae in main ()",
           "an earlier gdb run of ./unsafe ended in:   # shortened",
           "Fatal glibc error: malloc.c:2599 (sysmalloc): assertion failed: ...",
           "#7  0x00007ffff7cac94f in sysmalloc (av=... <main_arena>, nb=5008)"]


class SingleThread(Sec):
    SID = "single_thread"

    def body(self):
        t = title("One thread: no lock, but no safety either")
        tm = term(ST1_OUT, 18, head=ENV + "  (gdb arguments trimmed)")
        n = chip("undefined: may work for months, then hang or crash", RED, 20)
        fit(VGroup(tm, n).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        b = hl(tm.lines[1], GREEN)
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 8), swap(b, hl(VGroup(*tm.lines[3:7]), YELLOW)))
        self.L(3, show(tm, 8, 11), swap(b, hl(VGroup(*tm.lines[9:11]), RED)))
        self.L(4, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- safe pattern
SP_SRC = ["static volatile sig_atomic_t stop;",
          "static int wake[2];                     // pipe(wake) at startup",
          " ",
          "static void on_term(int sig) {",
          "    int saved = errno;",
          "    stop = 1;                           // 1. set a flag",
          '    write(wake[1], "x", 1);             // 2. wake up poll()',
          "    errno = saved;",
          "}",
          " ",
          "while (!stop) { poll(...wake[0]...); do_work(); }",
          "cleanup();                              // normal code, any function"]


class SafePattern(Sec):
    SID = "safe_pattern"

    def body(self):
        t = title("What a handler should do: almost nothing")
        c = code(SP_SRC, 19, head="example (hand-written): flag + self-pipe")
        n = chip("or: no handler at all. signalfd", GREEN, 22)
        fit(VGroup(c, n).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = VGroup(hl(c.lines[0], BLUE), hl(c.lines[5], BLUE), hl(c.lines[10], BLUE))
        self.L(1, Create(b))
        self.L(2, swap(b, VGroup(hl(c.lines[1], YELLOW), hl(c.lines[6], YELLOW))))
        self.L(3, swap(b, hl(c.lines[11], GREEN)))
        self.L(4, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- masks
MK_SRC = ["sigaddset(&block, SIGUSR1);",
          "sigaddset(&block, SIGRTMIN);",
          "sigprocmask(SIG_BLOCK, &block, NULL);",
          "for (int i = 0; i < 3; ++i) {",
          "    kill(getpid(), SIGUSR1);",
          "    kill(getpid(), SIGRTMIN);",
          "}",
          "sigpending(&pending);",
          "sigprocmask(SIG_UNBLOCK, &block, NULL);   // delivered here"]
MK_OUT = ["$ ./mask",
          "sent 3 x SIGUSR1 and 3 x SIGRTMIN (34) while blocked",
          "pending: SIGUSR1=1 SIGRTMIN=1, handled so far: 0 and 0",
          "after unblocking: SIGUSR1 handled 1 time(s), SIGRTMIN handled 3 time(s)"]


class Masks(Sec):
    SID = "masks"

    def body(self):
        t = title("Blocking, pending, and no queue")
        c = code(MK_SRC, 19, head="demo/mask.c (excerpt)")
        tm = term(MK_OUT, 19, head=ENV)
        n = chip("count events elsewhere; a signal is only a hint", YELLOW, 20)
        fit(VGroup(c, tm, n).arrange(DOWN, buff=0.25))
        reveal(tm, 1)
        self.add(t)
        b = hl(c.lines[2])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(c.lines[8], GREEN)))
        self.L(2, swap(b, hl(VGroup(*c.lines[3:7]), YELLOW)))
        self.L(3, Indicate(c.lines[5], color=PURPLE))
        self.L(4, FadeIn(tm), show(tm, 1, 2), swap(b, hl(tm.lines[1])))
        self.L(5, show(tm, 2, 4), swap(b, VGroup(hl(tm.lines[2], BLUE), hl(tm.lines[3], GREEN))))
        self.L(6, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- inherit
class Inherit(Sec):
    SID = "inherit"

    def body(self):
        t = title("Threads, fork and exec")
        rows = [("kill(pid, sig)", "any one thread that does not block it", BLUE),
                ("fork()", "child inherits handlers and the mask", GREEN),
                ("execve()", "handlers -> default; ignored stays ignored; mask kept", YELLOW)]
        g = VGroup()
        for a, d, col in rows:
            r = VGroup(box(a, 3.2, 0.7, col, size=21), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        tip = chip("block signals in every thread, handle them in one place", BLUE, 20)
        trap = chip("trap: SIGTERM blocked before exec stays blocked in the new program", RED, 20)
        fit(VGroup(g, tip, trap).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2), FadeIn(tip, shift=UP * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(trap, shift=UP * 0.2))


# ---------------------------------------------------------------- signalfd
SF_SRC = ["sigset_t mask;",
          "sigemptyset(&mask);",
          "sigaddset(&mask, SIGTERM);",
          "sigaddset(&mask, SIGINT);",
          "sigprocmask(SIG_BLOCK, &mask, NULL);       // 1. no default action any more",
          "int sfd = signalfd(-1, &mask, SFD_CLOEXEC); // 2. signals become readable",
          "...",
          "struct signalfd_siginfo si;                // 128 bytes",
          "read(sfd, &si, sizeof si);                 // si.ssi_signo, si.ssi_pid"]


class Signalfd(Sec):
    SID = "signalfd"

    def body(self):
        t = title("signalfd: signals as data")
        c = code(SF_SRC, 19, head="demo/graceful.c (excerpt)")
        n1 = chip("works with poll, select and epoll", BLUE, 20)
        n2 = chip("handled where you choose: nothing is interrupted", GREEN, 20)
        fit(VGroup(c, VGroup(n1, n2).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[4], YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[5], GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[7:9]), BLUE)))
        self.L(4, FadeIn(n1, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(n2, shift=UP * 0.2))


# ---------------------------------------------------------------- naive run
NV_SRC = ['FILE* log = fopen("naive.log", "w");',
          "for (int i = 1;; ++i) {",
          '    fprintf(log, "record %d\\n", i);    // sits in a 4 KiB stdio buffer',
          "    usleep(100000);",
          "}"]
NV_OUT = ["$ ./naive & pid=$!",
          "$ sleep 1; kill -TERM $pid; wait $pid; echo \"exit status $?\"",
          "Terminated",
          "exit status 143",
          "$ wc -c naive.log",
          "0 naive.log"]


class NaiveRun(Sec):
    SID = "naive_run"

    def body(self):
        t = title("Shutdown, the naive way")
        c = code(NV_SRC, 20, head="demo/naive.c (excerpt)")
        tm = term(NV_OUT, 20, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 0)
        self.add(t)
        self.L(0, 0.3)
        b = hl(c.lines[2])
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 2), swap(b, hl(tm.lines[1], YELLOW)))
        self.L(3, show(tm, 2, 4), swap(b, hl(tm.lines[3], RED)))
        self.L(4, show(tm, 4, 6), swap(b, VGroup(hl(tm.lines[5], RED), hl(c.lines[2], RED))))
        self.L(5, Indicate(tm.lines[5], color=RED))


# ---------------------------------------------------------------- graceful code
GC_SRC = ["sigprocmask(SIG_BLOCK, &mask, NULL);        // SIGTERM, SIGINT",
          "int sfd = signalfd(-1, &mask, SFD_CLOEXEC);",
          'FILE* pidf = fopen("graceful.pid", "w"); ... fclose(pidf);',
          'FILE* log = fopen("graceful.log", "w");',
          "for (;;) {",
          '    fprintf(log, "record %d\\n", ++i);',
          "    struct pollfd p = {sfd, POLLIN, 0};",
          "    if (poll(&p, 1, 100) == 1) {            // tick, or a signal",
          "        read(sfd, &si, sizeof si);",
          '        fprintf(log, "got %s from pid %u ...", ...);',
          "        break;",
          "    }",
          "}",
          "fclose(log);                                // flush",
          'unlink("graceful.pid");                     // clean up',
          "return 0;                                   // exit status 0"]


class GracefulCode(Sec):
    SID = "graceful_code"

    def body(self):
        t = title("Shutdown, done right")
        c = code(GC_SRC, 19, head="demo/graceful.c (excerpt)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[1], GREEN)))
        self.L(3, swap(b, hl(c.lines[2], DIM)))
        self.L(4, swap(b, hl(VGroup(*c.lines[5:8]), BLUE)))
        self.L(5, swap(b, hl(VGroup(*c.lines[8:11]), GREEN)))
        self.L(6, swap(b, hl(VGroup(*c.lines[13:16]), PURPLE)))


# ---------------------------------------------------------------- graceful run
GR_OUT = ["$ ./graceful & pid=$!",
          "$ sleep 1; cat graceful.pid; kill -TERM $pid; wait $pid; echo \"exit status $?\"",
          "238537",
          "sizeof(struct signalfd_siginfo) = 128",
          "exit status 0",
          "$ wc -l graceful.log; tail -2 graceful.log; ls graceful.pid",
          "11 graceful.log",
          "record 10",
          "got TERM from pid 238438 after 10 records: shutting down",
          "ls: cannot access 'graceful.pid': No such file or directory"]


class GracefulRun(Sec):
    SID = "graceful_run"

    def body(self):
        t = title("The same test, done right")
        tm = term(GR_OUT, 19, head=ENV)
        fit(tm)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        b = hl(tm.lines[2])
        self.L(1, show(tm, 2, 3), Create(b))
        self.L(2, show(tm, 3, 5), swap(b, hl(tm.lines[4], GREEN)))
        self.L(3, show(tm, 5, 9), swap(b, hl(VGroup(*tm.lines[6:9]), GREEN)))
        self.L(4, show(tm, 9, 10), swap(b, hl(tm.lines[9], GREEN)))
        self.L(5, swap(b, hl(tm.lines[3], BLUE)))


# ---------------------------------------------------------------- stop rules
class StopRules(Sec):
    SID = "stop_rules"

    def body(self):
        t = title("How the world stops your program")
        term_b = box("SIGTERM", 2.6, 0.9, YELLOW, size=24, sub="please stop")
        wait_b = box("grace period", 3.4, 0.9, BLUE, size=22, sub="systemd ~90 s, docker 10 s (defaults)")
        kill_b = box("SIGKILL", 2.6, 0.9, RED, size=24, sub="cannot be caught")
        row = VGroup(term_b, wait_b, kill_b).arrange(RIGHT, buff=0.9)
        tips = VGroup(chip("handle SIGTERM and finish quickly", GREEN, 20),
                      chip("servers: ignore SIGPIPE, or send with MSG_NOSIGNAL", PURPLE, 20),
                      chip("you: kill -TERM first, kill -9 last", YELLOW, 20)).arrange(DOWN, buff=0.2)
        fit(VGroup(row, tips).arrange(DOWN, buff=0.6))
        a1, a2 = arrow(term_b, wait_b), arrow(wait_b, kill_b)
        self.add(t)
        self.L(0, FadeIn(term_b))
        self.L(1, GrowArrow(a1), FadeIn(wait_b), GrowArrow(a2), FadeIn(kill_b))
        self.L(2, Indicate(wait_b, color=BLUE))
        self.L(3, FadeIn(tips[0], shift=UP * 0.2))
        self.L(4, FadeIn(tips[1], shift=UP * 0.2))
        self.L(5, FadeIn(tips[2], shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = [("printf / malloc / C++ library in a handler: set a flag or use signalfd", RED),
                 ("signal() instead of sigaction()", YELLOW),
                 ("errno not saved; EINTR not handled", BLUE),
                 ("counting signals: standard signals merge", PURPLE),
                 ("threads: blocking in one thread only; a blocked mask passed through exec", GREEN)]
        g = VGroup(*[VGroup(T("•", 28, col), T(s, 22, FG)).arrange(RIGHT, buff=0.25) for s, col in items])
        fit(g.arrange(DOWN, buff=0.32, aligned_edge=LEFT))
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("signal", "a number; default action, ignore, or handler", BLUE),
                ("KILL / STOP", "uncatchable; exit status > 128 = killed", RED),
                ("handler", "kernel frame on the user stack, rt_sigreturn", YELLOW),
                ("safety", "only async-signal-safe calls (malloc deadlocked)", PURPLE),
                ("masks", "pending, no queue; signalfd for your event loop", GREEN)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.8, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  linux05: pipes, FIFOs and an IPC overview", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
