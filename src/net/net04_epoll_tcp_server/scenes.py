"""net04 scenes. Code excerpts are read from demo/server.cpp and demo/load.cpp (comment
spacing condensed); terminal panels are paragraphs of demo/out.txt (real run on a small
VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3, loopback only)."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3, loopback)"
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


SERVER = Path("demo/server.cpp").read_text(encoding="utf-8").splitlines()
LOAD = Path("demo/load.cpp").read_text(encoding="utf-8").splitlines()


def src(lines, a, b):
    return [re.sub(r"(\S)\s{3,}//", r"\1  //", l) for l in lines[a - 1:b]]


def cpp(a, b, size=18, name="server.cpp", lines=SERVER, note=""):
    return code(src(lines, a, b), size, head=f"demo/{name}, lines {a}-{b}{note} (comment spacing condensed)", language="cpp")


# demo/out.txt in paragraphs (separated by blank lines); each starts with "$ " lines
PARAS = [p.split("\n") for p in Path("demo/out.txt").read_text(encoding="utf-8").strip("\n").split("\n\n")]
P = {k: PARAS[k] for k in range(len(PARAS))}
assert P[4][1] == "$ ./load 5600 1000 20 512" and P[6][1] == "$ ./load 5600 slow 16"
assert P[8][0] == "$ ./server 5600 tiny &" and P[10][0] == "$ ./server 5600 naive &"
assert P[12][0] == "$ ./server 5600 naive tiny &" and P[16][0] == "$ head -12 out/strace.txt"
assert all(P[k][0] == "$ kill -TERM %1" for k in (5, 7, 9, 11, 13))


def tpanel(lines, size=18, head=ENV):
    return term(lines, size, head=head)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  04", 20, BLUE, weight="BOLD")
        big = T("A non-blocking TCP server", 56, weight="BOLD")
        sub = T("epoll, one thread, a thousand clients", 28, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("the hard part: a write that sends only part of your data", RED, 21).next_to(bar, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, BLUE, 19) for s in ("partial writes", "backpressure", "signalfd shutdown")]).arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.25)
        t3 = VGroup(chip("load test: 1000 clients", GREEN, 19), chip("a naive server that loses data", RED, 19)).arrange(RIGHT, buff=0.25).next_to(t2, DOWN, buff=0.25)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  g++ 13  ·  all output is real", 20, GREEN).next_to(t3, DOWN, buff=0.3)
        fit(VGroup(card, bar, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], FadeIn(sub), GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(t1, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t3], lag_ratio=0.3, run_time=1.0))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the pieces
class Pieces(Sec):
    SID = "pieces"

    def body(self):
        t = title("We have every piece")
        a = box("Net 01", 3.8, 1.3, BLUE, size=26, sub="blocking echo server, one client at a time")
        b = box("Linux 07", 3.8, 1.3, PURPLE, size=26, sub="epoll: one thread, many fds")
        c = box("C++ 10", 3.8, 1.3, YELLOW, size=26, sub="UniqueFd: owns one fd")
        row = VGroup(a, b, c).arrange(RIGHT, buff=0.45)
        today = box("today: a non-blocking epoll echo server", 8.5, 1.1, GREEN, size=26, sub="demo/server.cpp + demo/unique_fd.h (copied from cpp10)")
        echo = chip("an echo server: the client can check every byte it gets back", BLUE, 20)
        fit(VGroup(row, today, echo).arrange(DOWN, buff=0.7))
        arrs = VGroup(*[arrow(x, today, how="down") for x in (a, b, c)])
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        self.L(1, FadeIn(b, shift=UP * 0.2))
        self.L(2, FadeIn(c, shift=UP * 0.2))
        self.L(3, LaggedStart(*[GrowArrow(x) for x in arrs], lag_ratio=0.2, run_time=1.0), FadeIn(today))
        self.L(4, FadeIn(echo, shift=UP * 0.2))


# ---------------------------------------------------------------- why non-blocking
class WhyNonblocking(Sec):
    SID = "why_nonblocking"

    def body(self):
        t = title("Why every socket must be non-blocking")
        hint = chip("ready is a hint, not a promise", YELLOW, 22)
        rows = VGroup(
            box("accept", 3.9, 1.2, BLUE, size=24, sub="the connection may be gone again"),
            box("read in a loop", 3.9, 1.2, BLUE, size=24, sub="the last read must not block"),
            box("write", 3.9, 1.2, RED, size=24, sub="a client that stops reading fills its buffer"),
        ).arrange(RIGHT, buff=0.3)
        stall = chip("one thread: one slow reader stalls every client", RED, 21)
        rule = chip("rule: O_NONBLOCK everywhere; calls that cannot proceed return EAGAIN", GREEN, 21)
        fit(VGroup(hint, rows, stall, rule).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(hint, shift=UP * 0.2))
        self.L(1, FadeIn(rows[0], shift=UP * 0.2))
        self.L(2, FadeIn(rows[1], shift=UP * 0.2))
        self.L(3, FadeIn(rows[2], shift=UP * 0.2))
        self.L(4, FadeIn(stall, shift=UP * 0.2))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- design
class Design(Sec):
    SID = "design"

    def body(self):
        t = title("One thread, one epoll, one loop")
        ep = box("epoll instance", 3.4, 1.4, PURPLE, size=26, sub="epoll_wait(...)")
        lst = box("listening socket", 3.6, 0.95, BLUE, size=22, sub="readable = connections waiting")
        sig = box("signalfd", 3.6, 0.95, YELLOW, size=22, sub="SIGTERM / SIGINT as events")
        cns = box("client connections", 3.6, 0.95, GREEN, size=22, sub="one Conn each")
        left = VGroup(lst, sig, cns).arrange(DOWN, buff=0.35)
        loop = VGroup(T("for (;;) {", 22, FG, mono=True), T("  wait for events", 22, DIM, mono=True),
                      T("  handle each one", 22, DIM, mono=True), T("  never block elsewhere", 22, RED, mono=True),
                      T("}", 22, FG, mono=True)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        mapb = chip("std::unordered_map<int, Conn>  (key: the fd number)", BLUE, 19)
        body = VGroup(left, ep, loop).arrange(RIGHT, buff=0.9)
        fit(VGroup(body, mapb).arrange(DOWN, buff=0.45))
        arrs = [arrow(x, ep, how="right") for x in (lst, sig, cns)]
        self.add(t)
        self.L(0, FadeIn(ep))
        self.L(1, FadeIn(lst), GrowArrow(arrs[0]))
        self.L(2, FadeIn(sig), GrowArrow(arrs[1]))
        self.L(3, FadeIn(cns), GrowArrow(arrs[2]))
        self.L(4, LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in loop], lag_ratio=0.25, run_time=1.5))
        self.L(5, FadeIn(mapb, shift=UP * 0.2))


# ---------------------------------------------------------------- Conn
class ConnState(Sec):
    SID = "conn"

    def body(self):
        t = title("The state of one connection")
        c = cpp(20, 28, 21)
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1], YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]), BLUE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[4:6]), PURPLE)))
        self.L(4, swap(b, hl(c.lines[6], GREEN)))


# ---------------------------------------------------------------- setup
class Setup(Sec):
    SID = "setup"

    def body(self):
        t = title("Setup")
        c = cpp(116, 137, 17)
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[0:7]), YELLOW)))
        self.L(1, swap(b, hl(VGroup(*c.lines[8:10]), BLUE)))
        self.L(2, swap(b, hl(VGroup(*c.lines[10:18]), BLUE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[19:22]), PURPLE)))
        self.L(4, swap(b, hl(VGroup(c.lines[6], c.lines[8], c.lines[19]), GREEN)))


# ---------------------------------------------------------------- accept
class Accept(Sec):
    SID = "accept"

    def body(self):
        t = title("Accept until EAGAIN")
        c = cpp(152, 168, 18)
        emf = chip("EMFILE: the connection stays queued, the socket stays readable: have a plan", RED, 19)
        fit(VGroup(c, emf).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:7]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[2], BLUE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[11:13]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[3:6]), RED)))
        self.L(5, FadeIn(emf, shift=UP * 0.2))


# ---------------------------------------------------------------- drain
class Drain(Sec):
    SID = "drain"

    def body(self):
        t = title("Reading: drain until EAGAIN")
        c = cpp(85, 106, 17)
        bp = chip("pending > 1 MiB: stop reading. The kernel buffer fills, TCP tells the client to wait", PURPLE, 18)
        fit(VGroup(c, bp).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(c.lines[3], *c.lines[14:16]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[10:12]), BLUE)))
        self.L(3, swap(b, hl(c.lines[7], GREEN)))
        self.L(4, swap(b, hl(c.lines[9], PURPLE)))
        self.L(5, FadeIn(bp, shift=UP * 0.2))


# ---------------------------------------------------------------- partial writes
class Partial(Sec):
    SID = "partial"

    def body(self):
        t = title("Sending: partial writes")
        c = cpp(60, 82, 17)
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2], YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(c.lines[1], c.lines[18]), GREEN)))
        self.L(3, swap(b, hl(c.lines[6], BLUE)))
        self.L(4, swap(b, hl(c.lines[2], RED)))
        self.L(5, swap(b, hl(c.lines[7], RED)))


# ---------------------------------------------------------------- EPOLLOUT
class Epollout(Sec):
    SID = "epollout"

    def body(self):
        t = title("EPOLLOUT only while something is pending")
        lt = chip("level-triggered EPOLLOUT: reported while there is room. Idle socket: always", YELLOW, 19)
        spin = chip("registered on every connection: epoll_wait returns at once, forever: 100% CPU", RED, 19)
        c = cpp(51, 57, 19)
        core = chip("the core rule of every level-triggered server", GREEN, 21)
        fit(VGroup(lt, spin, c, core).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b := hl(c.lines[1], GREEN)))
        self.L(1, FadeIn(lt, shift=UP * 0.2))
        self.L(2, FadeIn(spin, shift=UP * 0.2))
        self.L(3, swap(b, hl(VGroup(*c.lines[1:6]), BLUE)))
        self.L(4, FadeOut(b), FadeIn(core, shift=UP * 0.2))


# ---------------------------------------------------------------- closing
class Closing(Sec):
    SID = "closing"

    def body(self):
        t = title("Closing and shutting down")
        c = cpp(173, 185, 17)
        sigc = cpp(151, 151, 17)
        fit(VGroup(c, sigc).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[5], YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[6], GREEN)))
        self.L(3, Indicate(c.lines[6], color=GREEN))
        self.L(4, FadeIn(sigc, shift=UP * 0.2), swap(b, hl(sigc.lines[0], PURPLE)))


# ---------------------------------------------------------------- load tester
class LoadTool(Sec):
    SID = "load_tool"

    def body(self):
        t = title("load.cpp: a non-blocking load tester")
        c1 = cpp(87, 94, 17, "load.cpp", LOAD)
        c2 = cpp(119, 124, 17, "load.cpp", LOAD)
        c3 = cpp(142, 142, 17, "load.cpp", LOAD)
        stats = chip("every round trip timed: median and 99th percentile", BLUE, 19)
        stall = chip("nothing for 3 s: report a STALL and the missing bytes", RED, 19)
        fit(VGroup(c1, c2, c3, VGroup(stats, stall).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.2, aligned_edge=LEFT))
        stats.set_x(-3.3)
        stall.next_to(stats, RIGHT, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(c1, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(c1.lines[2], c1.lines[7]), YELLOW)))
        self.L(2, FadeIn(c2, shift=UP * 0.2), swap(b, hl(c2.lines[3], YELLOW)))
        self.L(3, FadeIn(c3, shift=UP * 0.2), swap(b, hl(c3.lines[0], GREEN)))
        self.L(4, FadeOut(b), FadeIn(stats, shift=UP * 0.2))
        self.L(5, FadeIn(stall, shift=UP * 0.2))


# ---------------------------------------------------------------- run: 1000 clients
class RunOk(Sec):
    SID = "run_ok"

    def body(self):
        t = title("1000 clients x 20 round trips of 512 bytes")
        tm = tpanel(P[4] + [""] + P[5], 18)
        lim = chip("typical desktop shell: ulimit -n is 1024 (soft): 1000 clients would hit it", YELLOW, 19)
        fit(VGroup(tm, lim).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 3))
        b = hl(tm.lines[3], GREEN)
        self.L(1, show(tm, 3, 5), Create(b))
        self.L(2, swap(b, hl(tm.lines[4], GREEN)))
        self.L(3, show(tm, 5, 11), swap(b, hl(tm.lines[8], BLUE)))
        self.L(4, swap(b, hl(tm.lines[10], BLUE)))
        self.L(5, swap(b, hl(tm.lines[7], YELLOW)), FadeIn(lim, shift=UP * 0.2))


class RunOkNumbers(Sec):
    SID = "run_ok_numbers"

    def body(self):
        t = title("Reading the counters")
        tm = tpanel(P[4][2:] + P[5][2:4], 18)
        f1 = chip("1243 waits for about 21 thousand events: about 17 per call", GREEN, 19)
        f2 = chip("41000 reads = 20000 data + 20000 EAGAIN + 1000 end of file", BLUE, 19)
        f3 = chip("p50 16 ms: a thousand requests in flight on one thread", YELLOW, 19)
        f4 = chip("throughput and latency are different questions", PURPLE, 19)
        fit(VGroup(tm, f1, f2, f3, f4).arrange(DOWN, buff=0.22))
        self.add(t, tm)
        self.L(0, 0.3)
        self.L(1, Create(b := hl(tm.lines[3], GREEN)), FadeIn(f1))
        self.L(2, swap(b, hl(tm.lines[4], BLUE)), FadeIn(f2))
        self.L(3, swap(b, hl(tm.lines[2], YELLOW)), FadeIn(f3))
        self.L(4, FadeOut(b), FadeIn(f4))


# ---------------------------------------------------------------- run: slow reader
class RunSlow(Sec):
    SID = "run_slow"

    def body(self):
        t = title("A client that does not read", "16 MiB sent, reading starts after 1 s")
        tm = tpanel(P[6] + [""] + P[7], 18)
        flow = VGroup(chip("buffers full", RED, 19), chip("EAGAIN", RED, 19), chip("pending > 1 MiB", PURPLE, 19),
                      chip("stop reading", PURPLE, 19), chip("EPOLLOUT", GREEN, 19), chip("drain, resume", GREEN, 19)).arrange(RIGHT, buff=0.12)
        fit(VGroup(tm, flow).arrange(DOWN, buff=0.35), top=2.25)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, FadeIn(flow[0]), FadeIn(flow[1]))
        self.L(2, FadeIn(flow[2]), FadeIn(flow[3]))
        self.L(3, show(tm, 3, 9), Create(b := hl(tm.lines[8], PURPLE)))
        self.L(4, FadeIn(flow[4]), FadeIn(flow[5]))
        self.L(5, show(tm, 2, 3), swap(b, hl(tm.lines[2], GREEN)))


# ---------------------------------------------------------------- run: tiny send buffer
class RunTiny(Sec):
    SID = "run_tiny"

    def body(self):
        t = title("64 KiB messages, SO_SNDBUF 4096")
        tm = tpanel(P[8] + [""] + P[9], 18)
        note = chip("the code path most toy servers never run: thousands of times, every byte arrived", GREEN, 19)
        fit(VGroup(tm, note).arrange(DOWN, buff=0.35))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, show(tm, 5, 11), Create(b := hl(tm.lines[10], RED)))
        self.L(2, Indicate(tm.lines[10], color=GREEN))
        self.L(3, show(tm, 2, 5), swap(b, hl(tm.lines[3], GREEN)))
        self.L(4, FadeOut(b), FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- naive
class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("The naive server")
        c = cpp(70, 77, 18, note=", the naive branch")
        tm = tpanel(P[10] + [""] + P[11], 17)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b := hl(VGroup(*c.lines[2:7]), RED)))
        self.L(1, Indicate(c.lines[2], color=RED))
        self.L(2, FadeOut(b), FadeIn(tm), show(tm, 0, len(tm.lines)), Create(b2 := hl(VGroup(tm.lines[3], tm.lines[11]), GREEN)))
        self.L(3, Indicate(tm.lines[10], color=GREEN))
        self.L(4, FadeOut(b2))


class NaiveFail(Sec):
    SID = "naive_fail"

    def body(self):
        t = title("The naive server, under load")
        tm = tpanel(P[12] + [""] + P[13], 18)
        eq = chip("3276800 in = 931840 out + 2344960 dropped", YELLOW, 20)
        fix = chip("the fix: keep the unsent bytes, wait for EPOLLOUT", GREEN, 20)
        quiet = chip("no error anywhere: a hung client, or a corrupt message far away", RED, 19)
        fit(VGroup(tm, eq, quiet, fix).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, show(tm, 2, 4), Create(b := hl(tm.lines[3], RED)))
        self.L(2, show(tm, 4, 11), swap(b, hl(VGroup(tm.lines[8], tm.lines[9]), RED)))
        self.L(3, swap(b, hl(VGroup(tm.lines[8], tm.lines[10]), YELLOW)), FadeIn(eq))
        self.L(4, FadeOut(b), FadeIn(quiet, shift=UP * 0.2))
        self.L(5, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- strace
class Strace(Sec):
    SID = "strace"

    def body(self):
        t = title("What the server asks the kernel", "strace -c slows the server down: ignore the times")
        tm = tpanel(P[14] + P[16], 17)
        fit(tm, top=2.2)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 5))
        self.L(2, show(tm, 5, 9), Create(b := hl(tm.lines[8], BLUE)))
        self.L(3, show(tm, 9, 10), swap(b, hl(tm.lines[9], YELLOW)))
        self.L(4, show(tm, 10, 12), swap(b, hl(tm.lines[11], GREEN)))
        self.L(5, show(tm, 12, len(tm.lines)), swap(b, hl(tm.lines[13], PURPLE)))


# ---------------------------------------------------------------- limits
class Limits(Sec):
    SID = "limits"

    def body(self):
        t = title("What limits this design")
        rows = VGroup(
            box("file descriptors", 6.2, 0.95, YELLOW, size=21, sub="one per client: check ulimit -n"),
            box("one thread = one core", 6.2, 0.95, BLUE, size=21, sub="more loops + SO_REUSEPORT (net08)"),
            box("listen backlog", 6.2, 0.95, BLUE, size=21, sub="capped by net.core.somaxconn"),
            box("slow work blocks the loop", 6.2, 0.95, RED, size=21, sub="no disk reads, DNS lookups or sleeps inside"),
            box("edge-triggered", 6.2, 0.95, PURPLE, size=21, sub="fewer epoll_ctl calls; always read/write to EAGAIN"),
        )
        grid = VGroup(VGroup(rows[0], rows[1], rows[2]).arrange(DOWN, buff=0.25),
                      VGroup(rows[3], rows[4]).arrange(DOWN, buff=0.25)).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(grid)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Mistakes to avoid")
        items = [("blocking sockets behind epoll: one slow client stalls all", RED),
                 ("ignoring partial writes: fine in tests, data loss under load", RED),
                 ("EPOLLOUT registered all the time: 100% CPU", YELLOW),
                 ("no MSG_NOSIGNAL: a disconnecting client kills the server (SIGPIPE)", YELLOW),
                 ("unbounded buffers: one client that never reads eats all memory", PURPLE)]
        rows = VGroup(*[chip(s, c, 20) for s, c in items]).arrange(DOWN, buff=0.25)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [
            ("one thread, one epoll loop; every socket non-blocking, the listener too", BLUE),
            ("accept and read in loops until EAGAIN; read() == 0: the peer is done", YELLOW),
            ("send() can be partial: buffer the rest, EPOLLOUT only while pending", RED),
            ("too much pending: stop reading. Backpressure bounds memory", PURPLE),
            ("UniqueFd closes on every path; signalfd turns SIGTERM into an event", GREEN),
        ]
        rows = VGroup(*[T("·  " + s, 21, c) for s, c in items]).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- next
class Next(Sec):
    SID = "next"

    def body(self):
        kick = T("NEXT IN THIS TRACK  ·  NET 05", 20, BLUE, weight="BOLD")
        big = T("HTTP from scratch", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        ch = VGroup(*[chip(s, c, 22) for s, c in (("request line + headers", YELLOW), ("keep-alive", GREEN),
                                                   ("parsing pitfalls", RED), ("curl", PURPLE))]).arrange(RIGHT, buff=0.3)
        page = T("code, commands and real output: on the course page", 22, GREEN)
        fit(VGroup(card, ch, page).arrange(DOWN, buff=0.5), top=3.0)
        self.L(0, FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ch], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(page, shift=UP * 0.2))
        self.L(3, 0.3)
