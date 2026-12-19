"""linux07 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, kernel 6.8, gcc 13.3, glibc 2.39, strace 6.8). Panels showing part of the
output say so. Code excerpts are from the demo files (condensed where marked)."""
import math

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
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


def c_(lines, size=19, head="example (hand-written)"):
    return code(lines, size, head=head, language="c")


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
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  07", 20, BLUE, weight="BOLD")
        big = T("I/O multiplexing: select, poll, epoll", 54, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        srv = box("server\n1 thread", 2.4, 1.3, GREEN, size=22)
        clients = VGroup(*[chip(f"client {i}", RED if i == 3 else DIM, 16) for i in range(1, 7)]).arrange_in_grid(2, 3, buff=0.15)
        net = VGroup(srv, clients).arrange(RIGHT, buff=1.2)
        q = chip("which one is ready to read?", YELLOW, 22)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("select", "poll", "epoll", "level vs edge")]).arrange(RIGHT, buff=0.25)
        t2 = VGroup(*[chip(s, GREEN, 20) for s in ("1 thread, many pipes", "scaling test", "2 classic traps")]).arrange(RIGHT, buff=0.25)
        env = T("small VPS  ·  kernel 6.8  ·  glibc 2.39  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, net, q, t1, t2, env).arrange(DOWN, buff=0.28), top=3.4)
        lines = VGroup(*[Line(srv.get_right(), c.get_left(), color=DIM, stroke_width=2) for c in clients])
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT),
               [FadeIn(srv), FadeIn(clients), Create(lines)])
        self.L(1, FadeIn(q, shift=UP * 0.2), Indicate(clients[2], color=RED))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.5))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
BLK_SRC = ["writer(a[1], 1000, \"slow A\");",
           "writer(b[1], 100, \"fast B\");",
           "char buf[64];",
           "ssize_t n = read(a[0], buf, sizeof buf);      // blocks for about 1 s",
           "printf(\"%7.1f ms  read A: %.*s\\n\", ms() - t0, (int)n, buf);",
           "n = read(b[0], buf, sizeof buf);              // was ready since 0.1 s"]
BLK_OUT = ["$ ./blocking",
           " 1000.5 ms  read A: slow A",
           " 1000.6 ms  read B: fast B   (it was ready at ~100 ms)"]


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("The problem: blocking reads in a fixed order")
        c = c_(BLK_SRC, 18, head="demo/blocking.c (excerpt)")
        tm = term(BLK_OUT, 18, head=ENV)
        axis = Line(LEFT * 5, RIGHT * 5, color=DIM)
        ticks = VGroup(*[VGroup(Line(UP * 0.1, DOWN * 0.1, color=DIM), T(f"{v} ms", 14, DIM).shift(DOWN * 0.3)).move_to(
            axis.point_from_proportion(v / 1100)).shift(DOWN * 0.15) for v in (0, 100, 1000)])
        tl = VGroup(axis, ticks)
        g = fit(VGroup(c, tl, tm).arrange(DOWN, buff=0.4))
        bmark = chip("B ready", GREEN, 16).next_to(axis.point_from_proportion(100 / 1100), UP, buff=0.15)
        amark = chip("A ready, both read", YELLOW, 16).next_to(axis.point_from_proportion(1000 / 1100), UP, buff=0.15)
        stuck = Line(axis.point_from_proportion(100 / 1100), axis.point_from_proportion(1000 / 1100),
                     color=RED, stroke_width=10)
        sl = T("B waits 900 ms: we are stuck in read(A)", 18, RED).next_to(stuck, UP, buff=0.12)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(tl), [FadeIn(bmark), FadeIn(amark)])
        b = hl(c.lines[3])
        self.L(2, Create(b))
        self.L(3, FadeIn(tm), show(tm, 0, 3), swap(b, hl(VGroup(tm.lines[1], tm.lines[2]))))
        self.L(4, Create(stuck), FadeIn(sl))
        self.L(5, Indicate(sl, color=RED))
        del g


# ---------------------------------------------------------------- options
class Options(Sec):
    SID = "options"

    def body(self):
        t = title("Three ways out")
        b1 = box("a thread per fd", 4.0, 1.6, RED, size=24, sub="a stack + context switches each;\n10,000 threads hurt", subsize=16)
        b2 = box("non-blocking busy loop", 4.0, 1.6, RED, size=24, sub="retry every fd forever;\nburns a whole CPU", subsize=16)
        b3 = box("ask the kernel", 4.0, 1.6, GREEN, size=24, sub="which fds are ready?\nsleep until one is", subsize=16)
        row = VGroup(b1, b2, b3).arrange(RIGHT, buff=0.35)
        mux = chip("I/O multiplexing: the base of event loops and nginx-style servers", GREEN, 22)
        g = fit(VGroup(row, mux).arrange(DOWN, buff=0.6))
        self.add(t)
        self.L(0, Indicate(t, color=BLUE, run_time=1.0))
        self.L(1, FadeIn(b1, shift=UP * 0.2))
        self.L(2, FadeIn(b2, shift=UP * 0.2))
        self.L(3, FadeIn(b3, shift=UP * 0.2))
        self.L(4, FadeIn(mux, shift=UP * 0.2), Indicate(b3, color=GREEN))
        del g


# ---------------------------------------------------------------- ready
class Ready(Sec):
    SID = "ready"

    def body(self):
        t = title("What \"ready\" means")
        rd = box("readable", 5.6, 1.5, GREEN, size=26, sub="read() will not block:\ndata is there, or EOF (read returns 0)", subsize=17)
        wr = box("writable", 5.6, 1.5, BLUE, size=26, sub="write() will not block:\nthere is room in the buffer", subsize=17)
        row = VGroup(rd, wr).arrange(RIGHT, buff=0.5)
        note = chip("ready = a promise about the next call; you still call read()/write()", YELLOW, 20)
        m1 = box("readiness model", 4.6, 1.1, GREEN, size=22, sub="select, poll, epoll: \"you may read now\"", subsize=15)
        m2 = box("completion model", 4.6, 1.1, PURPLE, size=22, sub="io_uring: \"the read is done\" (later)", subsize=15)
        models = VGroup(m1, m2).arrange(RIGHT, buff=0.5)
        g = fit(VGroup(row, note, models).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(rd, shift=UP * 0.2))
        self.L(2, FadeIn(wr, shift=UP * 0.2))
        self.L(3, FadeIn(note, shift=UP * 0.2))
        self.L(4, FadeIn(m1, shift=UP * 0.2), FadeIn(m2, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- select
SEL_SRC = ["fd_set set;",
           "FD_ZERO(&set);                       // rebuilt before every call",
           "int maxfd = -1;",
           "for (int i = 0; i < N; i++) {",
           "    FD_SET(rd[i], &set);",
           "    if (rd[i] > maxfd) maxfd = rd[i];",
           "}",
           "struct timeval tv = {0, 0};",
           "int n = select(maxfd + 1, &set, NULL, NULL, &tv);   // kernel overwrites set",
           "for (int i = 0; i < N; i++)          // scan every fd to find the ready ones",
           "    if (FD_ISSET(rd[i], &set)) printf(\" fd %d\", rd[i]);"]


class Select(Sec):
    SID = "select"

    def body(self):
        t = title("select(): a bitmap of fd numbers")
        c = c_(SEL_SRC, 18, head="demo/three_apis.c, with_select() (excerpt)")
        before = [0, 0, 0, 1, 0, 1, 0, 1]
        after = [0, 0, 0, 0, 0, 1, 0, 1]
        idx = cells(list(range(8)), w=0.55, h=0.4, color=DIM, size=14)
        bits = cells(before, w=0.55, h=0.5, color=BLUE, size=18)
        bits2 = cells(after, w=0.55, h=0.5, color=GREEN, size=18)
        lab = T("fd", 16, DIM)
        lb = T("in", 16, BLUE)
        la = T("out", 16, GREEN)
        bm = VGroup(idx, bits, bits2).arrange(DOWN, buff=0.08)
        lab.next_to(idx, LEFT, buff=0.15)
        lb.next_to(bits, LEFT, buff=0.15)
        la.next_to(bits2, LEFT, buff=0.15)
        bmap = VGroup(bm, lab, lb, la)
        cost = chip("kernel + program: work ~ number of fds, every call", RED, 20)
        right = VGroup(bmap, cost).arrange(DOWN, buff=0.4)
        g = fit(VGroup(c, right).arrange(RIGHT, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:7]))
        self.L(1, Create(b), [FadeIn(idx), FadeIn(lab), FadeIn(bits), FadeIn(lb)])
        self.L(2, swap(b, hl(c.lines[8])))
        self.L(3, TransformFromCopy(bits, bits2), FadeIn(la))
        self.L(4, swap(b, hl(VGroup(c.lines[1], *c.lines[9:11]), YELLOW)))
        self.L(5, FadeIn(cost, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- fdsetsize
FDS_SRC = ["int fd = fcntl(p[0], F_DUPFD, 1100);      // a copy of the read end, numbered >= 1100",
           "struct pollfd pfd = {.fd = fd, .events = POLLIN};",
           "int n = poll(&pfd, 1, 0);",
           "fd_set set;",
           "FD_ZERO(&set);",
           "FD_SET(fd, &set);                         // writes past the end of the 1024-bit set"]
FDS_OUT = ["$ ./fdsetsize; echo exit status $?",
           "FD_SETSIZE = 1024, our fd = 1100",
           "poll() on fd 1100: returned 1, POLLIN set: 1",
           "*** bit out of range 0 - FD_SETSIZE on fd_set ***: terminated",
           "Aborted (core dumped)",
           "exit status 134"]


class FdSetSize(Sec):
    SID = "fdsetsize"

    def body(self):
        t = title("select() and FD_SETSIZE = 1024")
        man = T("select(2): \"an unreasonably low limit for many modern applications\n- and this limitation will not change\"", 20, YELLOW)
        c = c_(FDS_SRC, 18, head="demo/fdsetsize.c (excerpt)")
        tm = term(FDS_OUT, 18, head=ENV)
        g = fit(VGroup(man, c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(man))
        b = hl(c.lines[0])
        self.L(2, Create(b))
        self.L(3, swap(b, hl(c.lines[2], GREEN)), FadeIn(tm), show(tm, 0, 3))
        self.L(4, swap(b, hl(c.lines[5], RED)), show(tm, 3, 6))
        self.L(5, swap(b, hl(tm.lines[3], RED)))
        del g


# ---------------------------------------------------------------- poll
POLL_SRC = ["struct pollfd p[N];",
            "for (int i = 0; i < N; i++)",
            "    p[i] = (struct pollfd){.fd = rd[i], .events = POLLIN};",
            "int n = poll(p, N, 0);               // kernel fills in p[i].revents",
            "for (int i = 0; i < N; i++)",
            "    if (p[i].revents & POLLIN) printf(\" fd %d\", p[i].fd);"]


class Poll(Sec):
    SID = "poll"

    def body(self):
        t = title("poll(): an array instead of a bitmap")
        c = c_(POLL_SRC, 19, head="demo/three_apis.c, with_poll() (excerpt)")
        fields = VGroup(box("fd", 1.8, 0.8, BLUE, size=22), box("events", 2.2, 0.8, BLUE, size=22, sub="you set"),
                        box("revents", 2.2, 0.8, GREEN, size=22, sub="kernel sets")).arrange(RIGHT, buff=0)
        sl = T("struct pollfd", 18, DIM).next_to(fields, UP, buff=0.1)
        arr = VGroup(*[Rectangle(width=0.35, height=0.5, color=DIM, fill_color=GREEN if i == 7 else "#1f232b",
                                 fill_opacity=1, stroke_width=1.5) for i in range(24)]).arrange(RIGHT, buff=0)
        al = T("every call: whole array in, every entry checked, whole array scanned", 18, RED)
        av = VGroup(arr, al).arrange(DOWN, buff=0.15)
        g = fit(VGroup(c, VGroup(sl, fields), av).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(VGroup(sl, fields), shift=UP * 0.2))
        b = hl(c.lines[2], GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[3])), FadeIn(arr))
        self.L(3, swap(b, hl(VGroup(*c.lines[4:6]), YELLOW)), FadeIn(al))
        self.L(4, Indicate(arr[7], color=GREEN, scale_factor=1.6))
        del g


# ---------------------------------------------------------------- three
THREE_OUT = ["$ ./three_apis",
             "select: 2 ready: fd 5 fd 7",
             "poll:   2 ready: fd 5 fd 7",
             "epoll:  2 ready: fd 5 fd 7"]
EPL_LOOP = ["struct epoll_event out[N];",
            "int n = epoll_wait(ep, out, N, 0);   // returns only the ready ones",
            "printf(\"epoll:  %d ready:\", n);",
            "for (int i = 0; i < n; i++) printf(\" fd %d\", out[i].data.fd);"]


class Three(Sec):
    SID = "three"

    def body(self):
        t = title("Same question, three interfaces")
        tm = term(THREE_OUT, 22, head=ENV)
        c = c_(EPL_LOOP, 19, head="demo/three_apis.c, with_epoll() (excerpt)")
        cost = chip("the difference: how much work each call costs", YELLOW, 22)
        g = fit(VGroup(tm, cost, c).arrange(DOWN, buff=0.4))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 4))
        self.L(2, FadeIn(cost, shift=UP * 0.2))
        b = hl(c.lines[3], GREEN)
        self.L(3, FadeIn(c), Create(b))
        del g


# ---------------------------------------------------------------- epoll idea
class EpollIdea(Sec):
    SID = "epoll_idea"

    def body(self):
        t = title("epoll: register once, wait often")
        kern = Rectangle(width=9.0, height=3.4, color=PURPLE, stroke_width=2)
        kl = T("epoll instance (in the kernel)   ->   you hold an fd to it", 18, PURPLE)
        il = T("interest list", 20, BLUE)
        rl = T("ready list", 20, GREEN)
        ints = VGroup(*[chip(f"fd {i}", BLUE, 18) for i in range(4, 10)]).arrange_in_grid(2, 3, buff=0.15)
        slots = VGroup(*[Rectangle(width=1.4, height=0.5, color=DIM, stroke_width=1) for _ in range(3)]).arrange(DOWN, buff=0.1)
        lcol = VGroup(il, ints).arrange(DOWN, buff=0.2)
        rcol = VGroup(rl, slots).arrange(DOWN, buff=0.2)
        cols = VGroup(lcol, rcol).arrange(RIGHT, buff=1.6)
        inside = VGroup(kl, cols).arrange(DOWN, buff=0.3)
        kern.surround(inside, buff=0.3)
        ctl = chip("epoll_ctl(ADD) once per fd", BLUE, 18)
        wt = chip("epoll_wait: take from the ready list, or sleep", GREEN, 18)
        cost = chip("cost of a wait ~ number READY, not number watched", YELLOW, 20)
        g = fit(VGroup(VGroup(kern, inside), VGroup(ctl, wt).arrange(RIGHT, buff=0.4), cost).arrange(DOWN, buff=0.35))
        ready = chip("fd 7", GREEN, 18).move_to(slots[0])
        self.add(t)
        self.L(0, Indicate(t, color=PURPLE, run_time=1.0))
        self.L(1, Create(kern), FadeIn(kl))
        self.L(2, FadeIn(il), FadeIn(rl), FadeIn(slots))
        self.L(3, FadeIn(ctl), LaggedStart(*[FadeIn(x, shift=DOWN * 0.2) for x in ints], lag_ratio=0.15, run_time=1.5),
               TransformFromCopy(ints[3], ready))
        self.L(4, FadeIn(wt), Indicate(ready, color=GREEN))
        self.L(5, FadeIn(cost, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- epoll api
API = ["int epoll_create1(int flags);                 // EPOLL_CLOEXEC",
       "int epoll_ctl(int epfd, int op, int fd, struct epoll_event *ev);",
       "                                              // op: EPOLL_CTL_ADD / _MOD / _DEL",
       "struct epoll_event {",
       "    uint32_t     events;    // EPOLLIN, EPOLLOUT, EPOLLET, ...",
       "    epoll_data_t data;      // union: void *ptr; int fd; uint32_t u32; uint64_t u64",
       "};",
       "int epoll_wait(int epfd, struct epoll_event *evs, int maxevents, int timeout);",
       "                                              // timeout in ms, -1 = forever",
       "                                              // returns how many evs[] it filled"]


class EpollApi(Sec):
    SID = "epoll_api"

    def body(self):
        t = title("The epoll API: three system calls")
        c = c_(API, 20, head="<sys/epoll.h>, simplified (see epoll_ctl(2), epoll_wait(2))")
        g = fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0])
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[1:5]))))
        self.L(3, swap(b, hl(c.lines[5], GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[7:9]))))
        self.L(5, swap(b, hl(c.lines[9], GREEN)))
        del g


# ---------------------------------------------------------------- pipes code
PIPES_SRC = ["for (int i = 0; i < NPIPES; i++) {",
             "    int p[2];",
             "    if (pipe(p) < 0) return 1;",
             "    if (fork() == 0) { close(p[0]); child(i, p[1]); }   // condensed",
             "    close(p[1]);                // keep only the read end in the parent",
             "    struct epoll_event ev = {.events = EPOLLIN, .data.fd = p[0]};",
             "    epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &ev);",
             "}",
             "while (open > 0) {",
             "    int n = epoll_wait(ep, evs, 8, -1);           // sleep until something is ready",
             "    for (int j = 0; j < n; j++) {",
             "        ssize_t r = read(evs[j].data.fd, buf, sizeof buf);",
             "        if (r > 0) printf(...);                   // a message   (condensed)",
             "        else { epoll_ctl(ep, EPOLL_CTL_DEL, fd, NULL); close(fd); open--; }",
             "    }",
             "}"]


class PipesCode(Sec):
    SID = "pipes_code"

    def body(self):
        t = title("One thread, many pipes")
        c = c_(PIPES_SRC, 18, head="demo/epoll_pipes.c, main() (excerpt, condensed)")
        g = fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:7]))))
        self.L(3, swap(b, hl(c.lines[9], GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[11:13]), YELLOW)))
        self.L(5, swap(b, hl(c.lines[13], RED)))
        del g


# ---------------------------------------------------------------- pipes run
RUN_OUT = ["$ ./epoll_pipes   # shortened: the fdinfo lines are on the next slide",
           "  10.3 ms  fd 4  IN      msg 0 from child 0",
           "  35.3 ms  fd 5  IN      msg 0 from child 1",
           "  60.3 ms  fd 6  IN      msg 0 from child 2",
           "  85.3 ms  fd 7  IN      msg 0 from child 3",
           " 110.3 ms  fd 4  IN      msg 1 from child 0",
           " 135.2 ms  fd 5  IN      msg 1 from child 1",
           " 160.4 ms  fd 6  IN      msg 1 from child 2",
           " 185.2 ms  fd 7  IN      msg 1 from child 3",
           " 210.2 ms  fd 4  IN      msg 2 from child 0",
           " 210.4 ms  fd 4  HUP     EOF, removed",
           " 235.2 ms  fd 5  IN      msg 2 from child 1",
           " 235.3 ms  fd 5  HUP     EOF, removed",
           " 260.2 ms  fd 6  IN      msg 2 from child 2",
           " 260.3 ms  fd 6  HUP     EOF, removed",
           " 285.2 ms  fd 7  IN      msg 2 from child 3",
           " 285.4 ms  fd 7  HUP     EOF, removed",
           "16 epoll_wait calls, 1 thread, 4 pipes"]


class PipesRun(Sec):
    SID = "pipes_run"

    def body(self):
        t = title("The event loop at work")
        tm = term(RUN_OUT, 16, head=ENV)
        g = fit(tm)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 5))
        self.L(1, show(tm, 5, 9))
        b = hl(VGroup(tm.lines[9], tm.lines[10]), RED)
        self.L(2, show(tm, 9, 17), Create(b))
        self.L(3, swap(b, hl(tm.lines[10], YELLOW)))
        self.L(4, show(tm, 17, 18), swap(b, hl(tm.lines[17], GREEN)))
        self.L(5, FadeOut(b))
        del g


# ---------------------------------------------------------------- inspect
INS_OUT = ["$ ./epoll_pipes   # first lines",
           "epoll fd 3 watches (from /proc/self/fdinfo):",
           "  tfd:        4 events:       19 data:                4  pos:0 ino:28446a sdev:e",
           "  tfd:        7 events:       19 data:                7  pos:0 ino:28446d sdev:e",
           "  tfd:        5 events:       19 data:                5  pos:0 ino:28446b sdev:e",
           "  tfd:        6 events:       19 data:                6  pos:0 ino:28446c sdev:e",
           "$ strace -e trace=epoll_create1,epoll_ctl,epoll_wait,epoll_pwait ./epoll_pipes 2>&1 >/dev/null | head -8",
           "epoll_create1(EPOLL_CLOEXEC)            = 3",
           "epoll_ctl(3, EPOLL_CTL_ADD, 4, {events=EPOLLIN, data={u32=4, u64=4}}) = 0",
           "epoll_ctl(3, EPOLL_CTL_ADD, 5, {events=EPOLLIN, data={u32=5, u64=5}}) = 0",
           "epoll_ctl(3, EPOLL_CTL_ADD, 6, {events=EPOLLIN, data={u32=6, u64=6}}) = 0",
           "epoll_ctl(3, EPOLL_CTL_ADD, 7, {events=EPOLLIN, data={u32=7, u64=7}}) = 0",
           "epoll_wait(3, [{events=EPOLLIN, data={u32=4, u64=4}}], 8, -1) = 1",
           "epoll_wait(3, [{events=EPOLLIN, data={u32=5, u64=5}}], 8, -1) = 1",
           "epoll_wait(3, [{events=EPOLLIN, data={u32=6, u64=6}}], 8, -1) = 1"]


class Inspect(Sec):
    SID = "inspect"

    def body(self):
        t = title("Looking inside: fdinfo and strace")
        tm = term(INS_OUT, 16, head=ENV)
        hx = chip("0x19 = EPOLLIN (0x1) | EPOLLERR (0x8) | EPOLLHUP (0x10)", YELLOW, 18)
        g = fit(VGroup(tm, hx).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(tm), show(tm, 0, 6))
        b = hl(VGroup(*tm.lines[2:6]))
        self.L(2, Create(b), FadeIn(hx))
        self.L(3, show(tm, 6, 15), swap(b, hl(VGroup(*tm.lines[7:12]))))
        self.L(4, swap(b, hl(VGroup(*tm.lines[12:15]), GREEN)))
        self.L(5, Indicate(VGroup(*tm.lines[12:15]), color=GREEN))
        del g


# ---------------------------------------------------------------- lt vs et
class LtEt(Sec):
    SID = "lt_et"

    def body(self):
        t = title("Level-triggered vs edge-triggered")
        w = 9.0

        def lane(name, col, marks):
            lab = T(name, 22, col).set_width(2.6) if T(name, 22).width > 2.6 else T(name, 22, col)
            base = Line(LEFT * w / 2, RIGHT * w / 2, color=DIM)
            sig = VGroup(Line(LEFT * w / 2, LEFT * 3.5, color=YELLOW, stroke_width=4),
                         Line(LEFT * 3.5, LEFT * 3.5 + UP * 0.6, color=YELLOW, stroke_width=4),
                         Line(LEFT * 3.5 + UP * 0.6, RIGHT * 2.0 + UP * 0.6, color=YELLOW, stroke_width=4),
                         Line(RIGHT * 2.0 + UP * 0.6, RIGHT * 2.0, color=YELLOW, stroke_width=4),
                         Line(RIGHT * 2.0, RIGHT * w / 2, color=YELLOW, stroke_width=4))
            ticks = VGroup(*[Line(UP * 0.9, UP * 1.3, color=col, stroke_width=6).shift(RIGHT * x) for x in marks])
            g = VGroup(base, sig, ticks)
            lab.next_to(g, LEFT, buff=0.3)
            return VGroup(lab, g)
        lvl = lane("level", GREEN, [-3.3, -1.5, 0.3, 1.8])
        edg = lane("edge", BLUE, [-3.3])
        leg = T("yellow: data in the pipe   ·   ticks: epoll_wait reports the fd", 18, DIM)
        elec = chip("electronics: a level lasts, an edge is the moment it changes", PURPLE, 20)
        man = chip("epoll(7): write 2 kB, read 1 kB, wait again -> ET may hang", RED, 20)
        g = fit(VGroup(lvl, edg, leg, elec, man).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(leg))
        self.L(1, FadeIn(lvl[0]), Create(lvl[1][:2]), LaggedStart(*[FadeIn(x) for x in lvl[1][2]], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(edg[0]), Create(edg[1][:2]), FadeIn(edg[1][2]))
        self.L(3, FadeIn(elec, shift=UP * 0.2))
        self.L(4, FadeIn(man, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- lt et run
LTE_SRC = ["write(p[1], \"0123456789\", 10);",
           "for (int i = 1; i <= 4; i++) {",
           "    if (epoll_wait(ep, &out, 1, 100) == 0) { /* timeout: print FIONREAD */ break; }",
           "    do {",
           "        n = read(p[0], buf, sizeof buf);          // char buf[4]",
           "    } while (drain && n > 0);                     // drain: read until EAGAIN",
           "}"]
LTE_OUT = ["$ ./lt_et",
           "level-triggered (default):",
           "  wait 1: ready, read \"0123\"",
           "  wait 2: ready, read \"4567\"",
           "  wait 3: ready, read \"89\"",
           "  wait 4: timeout, 0 bytes still in the pipe",
           "edge-triggered (EPOLLET), one read per wakeup:",
           "  wait 1: ready, read \"0123\"",
           "  wait 2: timeout, 6 bytes still in the pipe",
           "edge-triggered, non-blocking, read until EAGAIN:",
           "  wait 1: ready, read \"0123\" \"4567\" \"89\" EAGAIN",
           "  wait 2: timeout, 0 bytes still in the pipe"]


class LtEtRun(Sec):
    SID = "lt_et_run"

    def body(self):
        t = title("10 bytes, at most 4 per wakeup")
        c = c_(LTE_SRC, 17, head="demo/lt_et.c, run() (excerpt, condensed)")
        tm = term(LTE_OUT, 17, head=ENV)
        hang = chip("client waits for a reply, server waits for data", RED, 18)
        g = fit(VGroup(c, tm, hang).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 6))
        b = hl(VGroup(*tm.lines[6:9]), RED)
        self.L(2, show(tm, 6, 9), Create(b))
        self.L(3, swap(b, hl(tm.lines[8], RED)))
        self.L(4, FadeIn(hang))
        self.L(5, Indicate(hang, color=RED, run_time=1.0))
        del g


# ---------------------------------------------------------------- et right
class EtRight(Sec):
    SID = "et_right"

    def body(self):
        t = title("Edge-triggered, done right")
        rec = VGroup(chip("1. pipe2(p, O_NONBLOCK) / fcntl O_NONBLOCK", BLUE, 20),
                     chip("2. on every event: read until EAGAIN", BLUE, 20)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        tm = term(["$ ./lt_et   # last lines",
                   "edge-triggered, non-blocking, read until EAGAIN:",
                   "  wait 1: ready, read \"0123\" \"4567\" \"89\" EAGAIN",
                   "  wait 2: timeout, 0 bytes still in the pipe"], 19, head=ENV)
        nb = chip("blocking fd: the read after the last byte would freeze the loop", RED, 18)
        stv = chip("busy fd can starve others: keep a ready list, serve round robin", YELLOW, 18)
        adv = chip("ET saves wakeups; LT is simpler. When in doubt: level-triggered", GREEN, 20)
        g = fit(VGroup(rec, tm, nb, stv, adv).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(rec[0], shift=UP * 0.2))
        self.L(1, FadeIn(rec[1], shift=UP * 0.2))
        self.L(2, FadeIn(tm), show(tm, 1, 4))
        self.L(3, FadeIn(nb, shift=UP * 0.2))
        self.L(4, FadeIn(stv, shift=UP * 0.2))
        self.L(5, FadeIn(adv, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- threads
class Threads(Sec):
    SID = "threads"

    def body(self):
        t = title("Many threads, one epoll instance")
        b1 = box("EPOLLONESHOT", 4.0, 1.8, BLUE, size=22, sub="one event, then disabled\nre-arm with EPOLL_CTL_MOD\nno two threads on one fd", subsize=15)
        b2 = box("edge-triggered + many waiters", 4.0, 1.8, GREEN, size=20, sub="an ET event wakes\njust one waiting thread\n(epoll(7))", subsize=15)
        b3 = box("EPOLLEXCLUSIVE (4.5+)", 4.0, 1.8, PURPLE, size=22, sub="one fd in many instances\n(a listening socket per worker):\nnot every instance is woken", subsize=15)
        row = VGroup(b1, b2, b3).arrange(RIGHT, buff=0.3)
        herd = chip("avoid the thundering herd: 100 threads woken for 1 event", YELLOW, 20)
        g = fit(VGroup(row, herd).arrange(DOWN, buff=0.5))
        self.add(t)
        self.L(0, Indicate(t, color=BLUE, run_time=1.0))
        self.L(1, FadeIn(b1, shift=UP * 0.2))
        self.L(2, FadeIn(b2, shift=UP * 0.2), FadeIn(herd))
        self.L(3, FadeIn(b3, shift=UP * 0.2))
        self.L(4, Indicate(b3[1][1], color=PURPLE))
        del g


# ---------------------------------------------------------------- dup gotcha
DUP_OUT = ["$ ./dup_gotcha",
           "registered fd 3, dup'ed it to fd 6, closed fd 3",
           "epoll_wait: 1 event(s), for fd 3 (already closed!)",
           "EPOLL_CTL_DEL fd 3: -1 (Bad file descriptor)",
           "after closing fd 6 too: 0 event(s)"]


class DupGotcha(Sec):
    SID = "dup_gotcha"

    def body(self):
        t = title("The close/dup trap")
        f3 = box("fd 3", 1.6, 0.8, BLUE, size=22)
        f6 = box("fd 6 (dup)", 2.2, 0.8, BLUE, size=22)
        fds = VGroup(f3, f6).arrange(DOWN, buff=0.5)
        ofd = box("open file description", 3.8, 1.0, YELLOW, size=22, sub="pipe read end", subsize=15)
        ep = box("epoll interest entry", 3.6, 1.0, PURPLE, size=22, sub="key: fd 3 + this description", subsize=15)
        dia = VGroup(fds, ofd, ep).arrange(RIGHT, buff=1.0)
        tm = term(DUP_OUT, 18, head=ENV)
        fix = chip("fix: EPOLL_CTL_DEL before close(); fork() duplicates fds too", GREEN, 20)
        g = fit(VGroup(dia, tm, fix).arrange(DOWN, buff=0.4))
        a3, a6 = arrow(f3, ofd), arrow(f6, ofd)
        ae = arrow(ep, ofd, color=PURPLE)
        x3 = VGroup(Line(f3.get_corner(UP + LEFT), f3.get_corner(DOWN + RIGHT), color=RED, stroke_width=5),
                    Line(f3.get_corner(DOWN + LEFT), f3.get_corner(UP + RIGHT), color=RED, stroke_width=5))
        reveal(tm, 0)
        self.add(t)
        self.L(0, Indicate(t, color=RED, run_time=1.0))
        self.L(1, FadeIn(ofd), FadeIn(ep), GrowArrow(ae))
        self.L(2, [FadeIn(f3), GrowArrow(a3)], [FadeIn(f6), GrowArrow(a6)], [Create(x3), FadeOut(a3)])
        self.L(3, FadeIn(tm), show(tm, 0, 3))
        b = hl(tm.lines[3], RED)
        self.L(4, show(tm, 3, 4), Create(b))
        self.L(5, show(tm, 4, 5), swap(b, hl(tm.lines[4], GREEN)), FadeIn(fix, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- scale
SC_OUT = ["$ ./scale",
          "     N    poll us/call  epoll_wait us/call  epoll_ctl ADD us",
          "    10            1.23                0.79                17",
          "   100            5.45                0.82               156",
          "  1000           66.66                0.73              1618",
          " 10000          613.04                0.65             14832",
          "$ cat /proc/sys/fs/epoll/max_user_watches",
          "132763"]
POLL_US = [1.23, 5.45, 66.66, 613.04]
EP_US = [0.79, 0.82, 0.73, 0.65]


class Scale(Sec):
    SID = "scale"

    def body(self):
        t = title("Scaling: N watched pipes, 1 ready (small VPS)")
        tm = term(SC_OUT, 17, head=ENV)

        def h(v):                                   # log scale: 0.1 us .. 1000 us
            return 0.45 * (math.log10(v) + 1)
        groups = VGroup()
        for n, pv, ev in zip((10, 100, 1000, 10000), POLL_US, EP_US):
            rp = Rectangle(width=0.45, height=h(pv), color=RED, fill_color=RED, fill_opacity=0.8)
            re_ = Rectangle(width=0.45, height=h(ev), color=GREEN, fill_color=GREEN, fill_opacity=0.8)
            pair = VGroup(rp, re_).arrange(RIGHT, buff=0.05, aligned_edge=DOWN)
            lab = T(f"N={n}", 15, DIM).next_to(pair, DOWN, buff=0.1)
            groups.add(VGroup(pair, lab))
        groups.arrange(RIGHT, buff=0.4, aligned_edge=DOWN)
        leg = VGroup(T("poll", 16, RED), T("epoll_wait", 16, GREEN), T("us per call, log scale", 14, DIM)).arrange(RIGHT, buff=0.3)
        chart = VGroup(groups, leg).arrange(DOWN, buff=0.2)
        g = fit(VGroup(tm, chart).arrange(RIGHT, buff=0.5))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, FadeIn(leg))
        self.L(2, show(tm, 2, 6), LaggedStart(*[GrowFromEdge(gr[0][0], DOWN) for gr in groups], lag_ratio=0.3, run_time=1.5),
               FadeIn(VGroup(*[gr[1] for gr in groups])))
        b = hl(VGroup(*[ln for ln in tm.lines[2:6]]), GREEN)
        self.L(3, LaggedStart(*[GrowFromEdge(gr[0][1], DOWN) for gr in groups], lag_ratio=0.3, run_time=1.5))
        self.L(4, Create(b))
        self.L(5, show(tm, 6, 8), swap(b, hl(tm.lines[7], YELLOW)))
        del g


# ---------------------------------------------------------------- choose
class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which one to use")
        s = box("select", 3.0, 1.6, RED, size=24, sub="few, low fds;\nold portable code;\nnever fd > 1023", subsize=15)
        p = box("poll", 3.0, 1.6, YELLOW, size=24, sub="portable;\na few dozen\nmostly active fds", subsize=15)
        e = box("epoll", 3.0, 1.6, GREEN, size=24, sub="many connections,\nmostly idle\n(BSD: kqueue)", subsize=15)
        row = VGroup(s, p, e).arrange(RIGHT, buff=0.35)
        reg = chip("regular files are always \"ready\": epoll_ctl -> EPERM; use threads or io_uring", RED, 18)
        libs = chip("usually via a library: libuv, libevent, Boost.Asio, Tokio", BLUE, 20)
        g = fit(VGroup(row, reg, libs).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(s, shift=UP * 0.2))
        self.L(2, FadeIn(p, shift=UP * 0.2))
        self.L(3, FadeIn(e, shift=UP * 0.2))
        self.L(4, FadeIn(reg, shift=UP * 0.2))
        self.L(5, FadeIn(libs, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("blocking reads stall on the slowest fd; ask the kernel what is ready", BLUE),
                 ("select: 1024-bit bitmap, rebuilt each call; poll: array, still O(N)", YELLOW),
                 ("epoll: register once; epoll_wait returns only ready fds", GREEN),
                 ("LT repeats while ready; ET fires per change: O_NONBLOCK + read to EAGAIN", PURPLE),
                 ("epoll tracks open file descriptions: EPOLL_CTL_DEL before close()", RED)]
        rows = VGroup(*[T("·  " + s, 22, c) for s, c in items]).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        nxt = chip("next: mmap and shared memory  ·  networking: an epoll TCP server", BLUE, 22)
        g = fit(VGroup(rows, nxt).arrange(DOWN, buff=0.5))
        self.add(t)
        for i, r in enumerate(rows):
            self.L(i, FadeIn(r, shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
        del g
