"""net10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3); code panels are excerpts read from the demo files.
Shortened panels say so. The ring and state diagrams are drawn by hand to explain the idea."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term,
    title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def cmd(prefix, nth=0):
    """The nth command of demo/out.txt that starts with prefix, plus its output."""
    ks = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)]
    res = [OUT[ks[nth]]]
    for l in OUT[ks[nth] + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def part(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def c_(lines, name, size=17):
    return code(lines, size, head=f"demo/{name} (excerpt)")


def tm(lines, size=17, head=ENV):
    return term(lines, size, head=head)


def at(lines, s):
    return next(i for i, l in enumerate(lines) if s in l)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def calls(nth):
    """syscall -> calls from the nth strace table (epoll server, echo, multi)."""
    res = {}
    for l in cmd("head -7 trace.txt", nth)[3:]:
        f = l.split()
        res[f[-1]] = int(f[3])
    return res


C0, C1, C2 = calls(0), calls(1), calls(2)
TOTAL0 = sum(C0.values())
assert C0["read"] == 20104 and C1["io_uring_enter"] == 823 and C2["io_uring_enter"] == 1172


def speeds(name, clients):
    return [int(re.search(r"(\d+) round trips/s", l)[1]) for l in OUT
            if re.match(rf"\./{name}\s+{clients} clients", l)]


def bars(rows, scale, h=0.36, size=19, lab=3.2):
    g = VGroup()
    for i, (name, v, col, txt) in enumerate(rows):
        t = T(name, size, FG)
        r = Rectangle(width=max(0.05, v * scale), height=h, color=col, fill_color=col, fill_opacity=0.7, stroke_width=1)
        n = T(txt, size, col)
        y = -i * (h + 0.2)
        t.move_to([0, y, 0]).align_to([-0.2, 0, 0], RIGHT)
        r.move_to([0, y, 0]).align_to([0, 0, 0], LEFT)
        n.next_to(r, RIGHT, buff=0.15)
        g.add(VGroup(t, r, n))
    return g


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  10", 20, BLUE, weight="BOLD")
        big = T("io_uring for networking", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        b = bars([("epoll server", TOTAL0, RED, f"about {round(TOTAL0, -3):,} syscalls"),
                  ("io_uring server", C1["io_uring_enter"], GREEN, f"{C1['io_uring_enter']} calls to io_uring_enter")], 5.0 / TOTAL0)
        a = row(chip("epoll: is it ready?", RED, 21), chip("io_uring: do it, and tell me when it is done", GREEN, 21), buff=0.5)
        d = row(*[chip(s, PURPLE, 20) for s in ("two rings", "echo server", "multishot", "vs epoll")], buff=0.3)
        n = chip("fewer syscalls = faster?", YELLOW, 21)
        env = T("small VPS  ·  Linux 6.8  ·  all output is real", 20, GREEN)
        fit(stack(kick, big, bar, b, a, d, n, env, buff=0.3), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT), FadeIn(b[0]))
        self.L(1, FadeIn(b[1]))
        self.L(2, up(a[0]), 0.8, up(a[1]))
        self.L(3, LaggedStart(*[up(x) for x in d], lag_ratio=0.5, run_time=2.5))
        self.L(4, up(n))
        self.L(5, up(env))


class Models(Sec):
    SID = "models"

    def body(self):
        t = title("Readiness and completion")
        L = VGroup(T("epoll: readiness", 24, RED, weight="BOLD"),
                   *[box(s, 5.6, 0.62, RED, size=19) for s in ("epoll_wait: which are ready?", "read(fd, buf): you copy the data", "write(fd, buf): you send it")]).arrange(DOWN, buff=0.28)
        R = VGroup(T("io_uring: completion", 24, GREEN, weight="BOLD"),
                   *[box(s, 5.6, 0.62, GREEN, size=19) for s in ("request: recv from fd into buf", "the kernel does it when data arrives", "result: 512 bytes, already in buf")]).arrange(DOWN, buff=0.28)
        no = chip("no EAGAIN, no loop until empty", BLUE, 20)
        ba = row(*[chip(s, PURPLE, 18) for s in ("recv 7", "send 9", "accept 4", "recv 12", "close 8")], buff=0.2)
        bl = T("many descriptions at once", 18, PURPLE)
        fit(stack(row(L, R, buff=0.9, aligned_edge=UP), no, stack(ba, bl, buff=0.12), buff=0.35))
        self.add(t)
        self.L(0, FadeIn(L[0]))
        self.L(1, *[up(L[i]) for i in (1, 2, 3)])
        self.L(2, FadeIn(R[0]), up(R[1]))
        self.L(3, up(R[2]), 1.5, up(R[3]))
        self.L(4, up(no))
        self.L(5, LaggedStart(*[up(x) for x in ba], lag_ratio=0.4, run_time=1.8), FadeIn(bl))


def ring(name, col, filled, n=8):
    c = cells([""] * n, w=0.72, h=0.62, color=col, size=16)
    for i in filled:
        c[i][0].set_fill(col, opacity=0.45)
    return VGroup(T(name, 21, col, weight="BOLD"), c).arrange(DOWN, buff=0.5)


class Rings(Sec):
    SID = "rings"

    def body(self):
        t = title("Two rings in shared memory")
        app = box("your program", 2.5, 4.0, BLUE, size=21)
        ker = box("kernel", 2.5, 4.0, YELLOW, size=21)
        sq = ring("submission queue", GREEN, (2, 3, 4))
        cq = ring("completion queue", PURPLE, (4, 5))
        mid = stack(sq, cq, buff=0.85)
        r = row(app, mid, ker, buff=0.6)
        n = chip("io_uring_enter: submit my requests, wait for n results", RED, 21)
        fit(stack(r, n, buff=0.4))

        def ptr(c, i, s, col):
            return T(s, 15, col).next_to(c[1][i], UP, buff=0.1)

        sh, st = ptr(sq, 2, "head", YELLOW), ptr(sq, 5, "tail", BLUE)
        ch, ct = ptr(cq, 4, "head", BLUE), ptr(cq, 6, "tail", YELLOW)

        def ar(y, right, col):
            a, b = app.get_right()[0], mid.get_left()[0]
            c, d = mid.get_right()[0], ker.get_left()[0]
            g = VGroup()
            for x0, x1 in ((a, b), (c, d)):
                if not right:
                    x0, x1 = x1, x0
                g.add(Line([x0, y, 0], [x1, y, 0], color=col, stroke_width=5).add_tip(tip_length=0.16, tip_width=0.16))
            return g

        a1, a2 = ar(sq[1].get_y(), True, GREEN), ar(cq[1].get_y(), False, PURPLE)
        self.add(t)
        self.L(0, [FadeIn(app), FadeIn(ker)], [FadeIn(sq), FadeIn(cq)])
        self.L(1, FadeIn(a1), FadeIn(st), FadeIn(sh))
        self.L(2, FadeIn(a2), FadeIn(ct), FadeIn(ch))
        self.L(3, [Indicate(st, color=BLUE), Indicate(ch, color=BLUE)], [Indicate(sh, color=YELLOW), Indicate(ct, color=YELLOW)])
        self.L(4, Indicate(sq[1][5], color=GREEN), 1.0, Indicate(cq[1][4], color=PURPLE))
        self.L(5, up(n))


class Entries(Sec):
    SID = "entries"

    def body(self):
        t = title("A request and its result")
        s = row(*[box(a, w, 0.95, GREEN, size=19, sub=b, subsize=14) for a, b, w in (
            ("opcode", "what", 1.8), ("fd", "where", 1.4), ("addr", "buffer", 1.7), ("len", "how much", 1.7),
            ("flags", "how", 1.6), ("user_data", "yours, 64 bits", 2.6))], buff=0.08)
        sl = T("SQE, 64 bytes (the main fields)", 20, GREEN)
        q = row(*[box(a, w, 0.95, PURPLE, size=19, sub=b, subsize=14) for a, b, w in (
            ("user_data", "copied from the request", 3.4), ("res", "the result", 2.2), ("flags", "extra information", 2.6))], buff=0.08)
        ql = T("CQE", 20, PURPLE)
        ops = row(*[chip(x, BLUE, 18) for x in ("ACCEPT", "RECV", "SEND", "CONNECT", "READ", "CLOSE")], buff=0.2)
        e = row(chip("res = 512: bytes", GREEN, 20), chip("res = -9: error EBADF", RED, 20), buff=0.6)
        fit(stack(sl, s, ops, ql, q, e, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(sl), FadeIn(s))
        self.L(1, Indicate(s[0], color=YELLOW), LaggedStart(*[up(x) for x in ops], lag_ratio=0.3, run_time=1.8), Indicate(VGroup(*s[1:4]), color=YELLOW))
        self.L(2, Indicate(s[5], color=YELLOW))
        self.L(3, FadeIn(ql), [FadeIn(q[1]), FadeIn(q[2]), TransformFromCopy(s[5], q[0])])
        self.L(4, up(e[0]), 1.0, up(e[1]))


class Setup(Sec):
    SID = "setup"

    def body(self):
        t = title("The raw interface: uring.h")
        a = c_(part("uring.h", "fd = syscall(SYS_io_uring_setup", "perror", 8) +
               part("uring.h", "char* r = (char*)map", "sqes = ", 8), "uring.h", 16)
        b = c_(part("uring.h", "    int enter(unsigned want)", "int r = syscall", 4), "uring.h", 16)
        d = c_(part("uring.h", "template <class F> int drain", "        }", 4), "uring.h", 16)
        n = chip("real projects: liburing", GREEN, 21)
        fit(stack(a, row(b, d, buff=0.3), n, buff=0.3))
        la = part("uring.h", "    int enter(unsigned want)", "int r = syscall", 4)
        ld = part("uring.h", "template <class F> int drain", "        }", 4)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a), Create(h := hl(a.lines[0])))
        self.L(2, Transform(h, hl(VGroup(*a.lines[2:4]), PURPLE)))
        self.L(3, FadeOut(h), FadeIn(b), Create(g := hl(b.lines[at(la, "store(sq_tail")], GREEN)))
        self.L(4, FadeOut(g), FadeIn(d), Create(k := VGroup(hl(d.lines[at(ld, "load(cq_tail)")], PURPLE), hl(d.lines[at(ld, "store(cq_head")], PURPLE))))
        self.L(5, FadeOut(k), up(n))


# ---------------------------------------------------------------- first program, lifetime
class First(Sec):
    SID = "first"

    def body(self):
        t = title("Four requests, one call")
        l = part("first.cpp", "ring.get(IORING_OP_READ", "int n = ring.enter", 4)
        c = c_(l, "first.cpp", 17)
        o = cmd("g++ -std=c++17 -O2 -Wall -o first")
        a = tm(["$ ./first"] + o[1:], 18)
        s = tm(["$ strace ./first"] + [x for x in cmd("strace ./first") if x.startswith("io_uring_enter")], 17, SHORT)
        fit(stack(c, a, s, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c))
        h = hl(c.lines[0], YELLOW)
        self.L(1, Create(h), 1.5, Transform(h, hl(c.lines[1], DIM)), 0.8, Transform(h, hl(c.lines[2], RED)), 1.2,
               Transform(h, hl(c.lines[3], GREEN)))
        self.L(2, Transform(h, hl(c.lines[at(l, "enter(4)")], BLUE)), FadeIn(s))
        self.L(3, FadeOut(h), FadeIn(a), Create(g := hl(a.lines[5], YELLOW)))
        self.L(4, Transform(g, hl(VGroup(*a.lines[2:6]), PURPLE)))
        self.L(5, Transform(g, hl(a.lines[3], RED)))


class Lifetime(Sec):
    SID = "lifetime"

    def body(self):
        t = title("Who owns the buffer?")
        l = part("lifetime.cpp", "char* buf = new", 'printf("after', 4)
        l = [x for x in l if x.strip()]
        c = c_(l, "lifetime.cpp", 17)
        tl = row(box("submit", 2.2, 0.65, BLUE, size=20), box("the kernel owns buf", 5.0, 0.65, RED, size=20),
                 box("completion", 2.4, 0.65, GREEN, size=20), buff=0.05)
        o = cmd("g++ -std=c++17 -O2 -Wall -o lifetime")
        a = tm(["$ ./lifetime"] + o[1:], 18)
        z = cmd("g++ -std=c++17 -g -fsanitize=address")
        b = tm(["$ ./lifetime_asan"] + z[1:], 18)
        n = chip("keep the buffer until you have seen the completion", GREEN, 21)
        fit(stack(tl, c, row(a, b, buff=0.4, aligned_edge=UP), n, buff=0.27))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(x) for x in tl], lag_ratio=0.6, run_time=2.2))
        self.L(1, FadeIn(c), Create(h := hl(c.lines[at(l, "delete[]")], RED)))
        self.L(2, Transform(h, hl(c.lines[at(l, "char* note")])), 1.2, Transform(h, hl(c.lines[at(l, "write(p[1]")])))
        self.L(3, FadeOut(h), FadeIn(a), Create(g := hl(a.lines[2], RED)))
        self.L(4, FadeOut(g), FadeIn(b))
        self.L(5, up(n))


# ---------------------------------------------------------------- echo server
class EchoState(Sec):
    SID = "echo_state"

    def body(self):
        t = title("The echo server: results lead to requests")
        A = box("ACCEPT", 2.4, 0.9, BLUE, size=22, sub="res = new socket")
        R = box("RECV", 2.4, 0.9, GREEN, size=22, sub="res = bytes in buf")
        S = box("SEND", 2.4, 0.9, PURPLE, size=22, sub="res = bytes taken")
        C = box("CLOSE", 2.4, 0.9, DIM, size=22)
        A.move_to([-5.0, 1.4, 0])
        R.move_to([-1.0, 1.4, 0])
        S.move_to([3.4, 1.4, 0])
        C.move_to([-1.0, -0.6, 0])
        n = row(chip("at most one request in flight per connection", YELLOW, 20), chip("a slow client slows down only itself", GREEN, 20), buff=0.5)
        n.move_to([0, -1.9, 0])

        def ln(p, q, col=DIM):
            return Line(p, q, color=col, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)

        a1 = arrow(A, R, how="right", color=BLUE)
        self_a = T("and accept again", 16, BLUE).next_to(A, UP, buff=0.15)
        d = UP * 0.2
        a2 = ln(R.get_right() + d + RIGHT * 0.1, S.get_left() + d + LEFT * 0.1, GREEN)
        a3 = ln(S.get_left() - d + LEFT * 0.1, R.get_right() - d + RIGHT * 0.1, PURPLE)
        a4 = arrow(R, C, how="down", color=DIM)
        z = T("res = 0: the client is gone", 16, DIM).next_to(a4, RIGHT, buff=0.15)
        pt = T("partial: send the rest", 16, PURPLE).next_to(S, UP, buff=0.15)
        self.add(t)
        self.L(0, [FadeIn(A), FadeIn(R), FadeIn(S), FadeIn(C)])
        self.L(1, Indicate(A, color=BLUE), FadeIn(self_a), GrowArrow(a1))
        self.L(2, FadeIn(a2))
        self.L(3, FadeIn(a3), 1.0, [GrowArrow(a4), FadeIn(z)])
        self.L(4, [up(n[0]), FadeIn(pt)])
        self.L(5, up(n[1]))


class EchoCode(Sec):
    SID = "echo_code"

    def body(self):
        t = title("The main loop")
        top = part("echo.cpp", "ring.enter(1);", "int fd = (int)", 4)
        rc = part("echo.cpp", "case RECV:", "case CLOSE:", 8)[:-1]
        si = part("echo.cpp", "ring.get(IORING_OP_READ, sfd", "ring.get(IORING_OP_READ, sfd", 4)
        lines = top + ["    // ..."] + rc
        c = c_(lines, "echo.cpp", 16)
        s = c_(si, "echo.cpp", 16)
        n = chip("no syscall in any handler: the next enter submits everything", GREEN, 20)
        fit(stack(c, n, s, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(1, Transform(h, hl(VGroup(*c.lines[2:4]), BLUE)))
        i, j = at(lines, "case RECV"), at(lines, "case SEND")
        self.L(2, Transform(h, hl(VGroup(*c.lines[i:j]), GREEN)))
        self.L(3, Transform(h, hl(c.lines[at(lines, "short_sends++")], PURPLE)))
        self.L(4, FadeOut(h), up(n))
        self.L(5, FadeIn(s))


class EchoRun(Sec):
    SID = "echo_run"

    def body(self):
        t = title("It works")
        a = tm(cmd("./load 5601 200")[0:4] + cmd("kill -TERM %1", 0), 17)
        b = tm(cmd("./load 5601 slow") + cmd("kill -TERM %1", 1), 17)
        fit(stack(a, b, buff=0.45, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(a), Create(h := hl(a.lines[1])))
        self.L(1, Transform(h, hl(a.lines[2], GREEN)), 2.0, Transform(h, hl(a.lines[6], BLUE)))
        self.L(2, FadeOut(h), FadeIn(b))
        self.L(3, Create(g := hl(b.lines[1], GREEN)), 0.8, Transform(g, hl(b.lines[3], PURPLE)))


# ---------------------------------------------------------------- measurements
class Syscalls(Sec):
    SID = "syscalls"

    def body(self):
        t = title("System calls for 10,000 round trips")
        a = tm(cmd("head -7 trace.txt", 0), 15, "strace -c, the epoll server (first rows)")
        b = tm(cmd("head -7 trace.txt", 1), 15, "strace -c, the io_uring server (first rows)")
        g = bars([("epoll server", TOTAL0, RED, f"{TOTAL0:,}"), ("io_uring", C1["io_uring_enter"], GREEN, str(C1["io_uring_enter"]))], 7.0 / TOTAL0)
        n = chip("one busy connection: nothing to batch", YELLOW, 20)
        m = chip("many busy connections: more work per call", GREEN, 20)
        fit(stack(row(a, b, buff=0.35), g, row(n, m, buff=0.5), buff=0.45))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a), Create(h := hl(a.lines[3], RED)), 1.5, Transform(h, hl(a.lines[4], RED)))
        self.L(2, FadeOut(h), FadeIn(b), Create(k := hl(b.lines[3], GREEN)), FadeIn(g))
        self.L(3, FadeOut(k), up(n))
        self.L(4, up(m))


class Speed(Sec):
    SID = "speed"

    def body(self):
        t = title("Is it faster?", "round trips per second, 512 bytes, loopback, measured on a small VPS")
        e, r = speeds("server", 100), speeds("echo", 100)
        assert len(e) == 3 and len(r) == 3 and max(r) == 76169
        g = bars([(f"epoll, run {i + 1}", v, BLUE, f"{v:,}") for i, v in enumerate(e)] +
                 [(f"io_uring, run {i + 1}", v, GREEN, f"{v:,}") for i, v in enumerate(r)], 6.5 / 80000, h=0.27, size=18)
        cost = row(box("syscall", 1.5, 0.65, RED, size=18), box("network stack: TCP, copies, wakeups", 5.6, 0.65, YELLOW, size=18),
                   box("the client, on the same 2 CPUs", 4.6, 0.65, DIM, size=18), buff=0.05)
        cl = T("where the time goes (not to scale)", 15, DIM)
        one = T(f"1 client:  epoll {min(speeds('server', 1)):,} to {max(speeds('server', 1)):,}   ·   io_uring {min(speeds('echo', 1)):,} to {max(speeds('echo', 1)):,}", 19, FG)
        st = T("under strace, 100 clients:  epoll 2,262   ·   io_uring 56,709", 19, PURPLE)
        fit(stack(g, stack(cost, cl, buff=0.1), one, st, buff=0.27), top=2.05)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(*[FadeIn(x) for x in g[:3]], lag_ratio=0.3, run_time=1.5), 1.0, LaggedStart(*[FadeIn(x) for x in g[3:]], lag_ratio=0.3, run_time=1.5))
        self.L(2, FadeIn(cost[0]), FadeIn(cost[1]), FadeIn(cl))
        self.L(3, FadeIn(cost[2]))
        self.L(4, up(one))
        self.L(5, up(st))


class Trap(Sec):
    SID = "trap"

    def body(self):
        t = title("A trap in the benchmark")
        c = box("load generator", 3.0, 1.0, BLUE, size=21, sub="many connections")
        f = box("firewall", 3.4, 1.0, RED, size=21, sub="connection table: 5632 entries")
        s = box("ring server", 3.0, 1.0, GREEN, size=21, sub="nothing arrives")
        r = row(c, f, s, buff=1.4)
        q = chip("a bug in the server?  a fresh one, with one client, stalls too", YELLOW, 20)
        d = chip("table full: new connections dropped, for every program", RED, 20)
        m = tm(["$ cat /proc/sys/net/netfilter/nf_conntrack_max"], 18, "bash  (needs connection tracking in the kernel)")
        w = chip("not on a server that others depend on", RED, 20)
        fit(stack(r, q, d, m, w, buff=0.38))
        a1, a2 = arrow(c, f), arrow(f, s)
        self.add(t)
        self.L(0, [FadeIn(c), FadeIn(s)])
        self.L(1, up(q))
        self.L(2, FadeIn(f), GrowArrow(a1), FadeIn(m))
        self.L(3, up(d))
        self.L(4, GrowArrow(a2), 2.5, up(w))


# ---------------------------------------------------------------- multishot, buffers
class Multishot(Sec):
    SID = "multishot"

    def body(self):
        t = title("Multishot: one request, many results")
        q = box("ACCEPT, multishot", 3.8, 0.9, GREEN, size=21)
        rs = VGroup(*[box(f"res = {n}", 1.9, 0.9, PURPLE, size=20, sub="F_MORE") for n in (6, 7, 8)],
                    box("res = 9", 1.9, 0.9, RED, size=20, sub="no F_MORE")).arrange(RIGHT, buff=0.25)
        r = row(q, rs, buff=0.8)
        v = row(chip("accept: since Linux 5.19", BLUE, 20), chip("recv: since Linux 6.0", BLUE, 20), buff=0.5)
        l = part("multi.cpp", "auto accept = [&]", "};", 4)
        c = c_(l, "multi.cpp", 17)
        m = c_([x.strip() for x in part("multi.cpp", "bool more = cq.flags", "bool more = cq.flags")] +
               [x.strip() for x in part("multi.cpp", "if (!more) accept();", "if (!more) accept();")], "multi.cpp", 17)
        fit(stack(r, v, c, m, buff=0.3))
        ar = arrow(q, rs)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(q), GrowArrow(ar), LaggedStart(*[FadeIn(x) for x in rs[:3]], lag_ratio=0.6, run_time=1.8), FadeIn(c))
        self.L(2, up(v))
        self.L(3, *[Indicate(rs[i], color=YELLOW, run_time=0.8) for i in range(3)])
        self.L(4, FadeIn(rs[3]), FadeIn(m), Create(hl(m.lines[1], RED)))


class Buffers(Sec):
    SID = "buffers"

    def body(self):
        t = title("A pool of buffers")
        pool = cells([0, 1, 2, 3, 4, 5, 6, 7], w=0.8, h=0.65, color=BLUE)
        pl = T("buffer group 0, 4 KiB each: the kernel picks one", 18, BLUE)
        ev = row(box("data arrives", 2.6, 0.8, GREEN, size=19), box("result: buffer 2", 3.0, 0.8, PURPLE, size=19),
                 box("send it", 2.0, 0.8, YELLOW, size=19), box("give it back", 2.6, 0.8, BLUE, size=19), buff=0.6)
        two = row(box("one buffer per connection", 5.4, 0.85, RED, size=20, sub="1000 idle clients: 64 MB reserved"),
                  box("a shared pool", 5.4, 0.85, GREEN, size=20, sub="1000 idle clients: no buffers used"), buff=0.4)
        l = part("multi.cpp", "auto recv = [&]", "s->buf_group", 4)
        c = c_(l, "multi.cpp", 16)
        fit(stack(stack(pl, pool, buff=0.12), ev, two, c, buff=0.3))
        ars = [arrow(ev[i], ev[i + 1]) for i in range(3)]
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(pl), FadeIn(pool), FadeIn(ev[0]), [GrowArrow(ars[0]), FadeIn(ev[1]), pool[2][0].animate.set_fill(PURPLE, opacity=0.5)])
        self.L(2, [GrowArrow(ars[1]), FadeIn(ev[2])], [GrowArrow(ars[2]), FadeIn(ev[3]), pool[2][0].animate.set_fill(BLUE, opacity=0.1)])
        self.L(3, FadeIn(two[0]))
        self.L(4, FadeIn(two[1]))
        self.L(5, FadeIn(c), Create(hl(VGroup(*c.lines[2:5]))))


class MultiRun(Sec):
    SID = "multi_run"

    def body(self):
        t = title("Multishot, measured")
        a = tm(cmd("./load 5602 200")[0:3] + cmd("kill -TERM %1", 2), 16)
        v = speeds("multi", 100)
        assert min(v) == 72000 and max(v) == 77120
        s = T(f"100 clients: {', '.join(f'{x:,}' for x in v)} round trips/s", 19, GREEN)
        b = tm(["$ ./multi 5602 8 &      # only 8 buffers"] + cmd("./load 5602 50")[0:3] + cmd("kill -TERM %1", 3), 16)
        n = chip("ENOBUFS: the request ended, the data is still in the socket", YELLOW, 20)
        q = chip("several pieces per connection: queue them, one send at a time", PURPLE, 20)
        fit(stack(a, s, b, n, q, buff=0.24))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(a.lines[-1], GREEN)))
        self.L(2, FadeOut(h), up(s))
        self.L(3, FadeIn(b), Create(g := hl(b.lines[-1], RED)))
        self.L(4, FadeOut(g), up(n))
        self.L(5, up(q))


# ---------------------------------------------------------------- options, availability, choice
class Options(Sec):
    SID = "options"

    def body(self):
        t = title("More options")
        g = VGroup(box("IORING_SETUP_SINGLE_ISSUER", 11.5, 0.78, GREEN, size=21, sub="only one thread submits  (since 6.0)"),
                   box("IORING_SETUP_DEFER_TASKRUN", 11.5, 0.78, GREEN, size=21, sub="finish the work when I wait, not at a random moment  (since 6.1)"),
                   box("IORING_SETUP_SQPOLL", 11.5, 0.78, YELLOW, size=21, sub="a kernel thread watches the queue: no syscall to submit, but CPU time"),
                   box("linked requests, IORING_OP_SEND_ZC", 11.5, 0.78, PURPLE, size=21, sub="one after the other;  zero copy for large sends"),
                   box("measure each one", 11.5, 0.6, RED, size=21))
        fit(g.arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(g[0]), 1.5, up(g[1]))
        self.L(2, up(g[2]))
        self.L(3, up(g[3]))
        self.L(4, up(g[4]))


class Availability(Sec):
    SID = "availability"

    def body(self):
        t = title("Can you use it?")
        v = row(*[box(a, 3.0, 0.9, BLUE, size=20, sub=b) for a, b in (("accept", "Linux 5.5"), ("send, recv", "Linux 5.6"),
                  ("multishot accept", "Linux 5.19"), ("multishot recv", "Linux 6.0"))], buff=0.2)
        a = tm(cmd("uname -r"), 18)
        m = row(chip("0: allowed", GREEN, 19), chip("1: only a group", YELLOW, 19), chip("2: nobody", RED, 19), buff=0.4)
        c = chip("containers: may be blocked by default, check yours", RED, 20)
        f = chip("portable servers: fall back to epoll", GREEN, 20)
        fit(stack(v, a, m, c, f, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(*[up(x) for x in v], lag_ratio=0.8, run_time=4.0))
        self.L(2, FadeIn(a), LaggedStart(*[up(x) for x in m], lag_ratio=0.8, run_time=3.0))
        self.L(3, up(c))
        self.L(4, up(f))


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("epoll or io_uring?")
        e = VGroup(T("epoll", 26, BLUE, weight="BOLD"), box("simple, available everywhere", 5.8, 0.7, BLUE, size=20),
                   box("fast enough for most servers", 5.8, 0.7, BLUE, size=20)).arrange(DOWN, buff=0.25)
        u = VGroup(T("io_uring", 26, GREEN, weight="BOLD"), box("syscalls dominate the profile", 5.8, 0.7, GREEN, size=20),
                   box("sockets and files together", 5.8, 0.7, GREEN, size=20)).arrange(DOWN, buff=0.25)
        r = chip("the kernel owns your buffers: a real risk in C and C++", RED, 21)
        m = chip("measure first, then decide", YELLOW, 21)
        fit(stack(row(e, u, buff=0.8), r, m, buff=0.5))
        self.add(t)
        self.L(0, [FadeIn(e[0]), FadeIn(u[0])])
        self.L(1, up(e[1]), up(e[2]))
        self.L(2, up(u[1]))
        self.L(3, up(u[2]))
        self.L(4, up(r), 1.5, up(m))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("readiness: epoll    completion: io_uring", 11.5, 0.7, BLUE, size=22),
                   box("two rings, one system call for many requests", 11.5, 0.7, GREEN, size=22),
                   box("user_data finds the request;  res < 0 is an error", 11.5, 0.7, PURPLE, size=22),
                   box("the buffer belongs to the kernel until the completion", 11.5, 0.85, RED, size=22, sub="multishot + buffer ring: check F_MORE"),
                   box("far fewer syscalls, but not faster here", 11.5, 0.7, YELLOW, size=22))
        nx = chip("complete code: on the course page", BLUE, 21)
        fit(stack(*g, nx, buff=0.24))
        self.add(t)
        for k in range(5):
            self.L(k, up(g[k]))
        self.L(5, up(nx))
