"""net08 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3). Shortened panels say so
in their head."""
from pathlib import Path

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
NODE = Path("demo/nodelay.c").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(cmd):
    """Lines printed by `$ cmd` in demo/out.txt (up to the next blank line)."""
    k = OUT.index("$ " + cmd)
    res = []
    for l in OUT[k + 1:]:
        if l == "" or l.startswith("$ "):
            break
        res.append(l)
    return res


def cmd(c):
    return ["$ " + c] + [l.replace("\t", "  ") for l in run(c)]


def tm(lines, size=18, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def src(first, last):
    """Lines of nodelay.c from the line containing `first` to the one containing `last`."""
    a = next(i for i, l in enumerate(NODE) if first in l)
    b = next(i for i, l in enumerate(NODE) if i >= a and last in l)
    return NODE[a:b + 1]


def c_(lines, size=18, head=None):
    return code(lines, size, head=head, language="c")


def reveal(t, upto=0):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def chips(items, color=BLUE, size=21, buff=0.18):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  08", 20, BLUE, weight="BOLD")
        big = T("Socket options that matter", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("a bug worth exactly 40 ms per request: Nagle + delayed ACK", RED, 21)
        t2 = chip("buffer sizes: why you never get what you asked for", YELLOW, 21)
        t3 = chip("address already in use: SO_REUSEADDR vs SO_REUSEPORT", PURPLE, 21)
        t4 = chip("keepalive and the system-wide settings", BLUE, 21)
        env = T("small C programs  ·  small VPS  ·  Linux 6.8  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, t1, t2, t3, t4, env).arrange(DOWN, buff=0.22), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, up(t1))
        self.L(2, up(t2))
        self.L(3, up(t3))
        self.L(4, up(t4))
        self.L(5, up(env))


class Api(Sec):
    SID = "api"

    def body(self):
        t = title("One call for all of them")
        c = c_(["int one = 1;",
                "setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);",
                " ",
                "int v; socklen_t len = sizeof v;",
                "getsockopt(fd, SOL_SOCKET, SO_RCVBUF, &v, &len);"], 22, head="example (hand-written)")
        l1 = chip("SOL_SOCKET: the socket layer (buffers, reuse, keepalive)", BLUE, 21)
        l2 = chip("IPPROTO_TCP: TCP itself (TCP_NODELAY, keepalive timers)", YELLOW, 21)
        rb = chip("habit: read it back with getsockopt; the kernel may change it", GREEN, 21)
        fit(VGroup(c, l1, l2, rb).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(x := hl(c.lines[1], YELLOW)))
        self.L(2, up(l1), Transform(x, hl(c.lines[4], BLUE)))
        self.L(3, up(l2), Transform(x, hl(c.lines[1], YELLOW)))
        self.L(4, up(rb), Transform(x, hl(VGroup(*c.lines[3:5]), GREEN)))


# ---------------------------------------------------------------- Nagle and delayed ACK
class Nagle(Sec):
    SID = "nagle"

    def body(self):
        t = title("Nagle's algorithm (RFC 896, 1984)")
        pk = VGroup()
        for ch in "ls -l":
            pk.add(VGroup(box("hdr 40 B", 1.5, 0.6, DIM, size=16), box(ch if ch != " " else "' '", 0.7, 0.6, GREEN, size=18)).arrange(RIGHT, buff=0.02))
        pk.arrange(RIGHT, buff=0.15)
        pl = T("one keystroke per packet: 1 byte of data, 40 bytes of headers", 19, DIM)
        rule = chip("data unacknowledged? hold new small writes, send them together on the ACK", YELLOW, 21)
        full = chip("full-sized segments always go; small ones wait only while data is in flight", BLUE, 20)
        dflt = chip("on by default for every Linux TCP socket: TCP_NODELAY = 0", GREEN, 21)
        fit(VGroup(VGroup(pk, pl).arrange(DOWN, buff=0.15), rule, full, dflt).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(*[up(p) for p in pk], lag_ratio=0.3, run_time=2.0), FadeIn(pl))
        self.L(2, up(rule))
        self.L(3, up(full))
        self.L(4, up(dflt))


class Delack(Sec):
    SID = "delack"

    def body(self):
        t = title("Delayed ACKs, and the combination")
        d1 = chip("receiver waits before ACKing: piggyback on a reply, or ACK two segments at once", BLUE, 20)
        d2 = chip("standards allow up to 0.5 s; Linux waits at least 40 ms", BLUE, 20)
        snd = box("sender (Nagle)", 5.0, 1.1, YELLOW, size=22, sub="holds its 2nd small write until the 1st is ACKed")
        rcv = box("receiver (delayed ACK)", 5.0, 1.1, PURPLE, size=22, sub="holds the ACK: no reply yet, request incomplete")
        pair = VGroup(snd, rcv).arrange(RIGHT, buff=0.6)
        both = chip("both wait for the delayed-ACK timer:  write, write, read", RED, 22)
        fit(VGroup(d1, d2, pair, both).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(d1))
        self.L(2, up(d2))
        self.L(3, up(snd))
        self.L(4, up(rcv))
        self.L(5, up(both))


# ---------------------------------------------------------------- the test program
class Code(Sec):
    SID = "code"

    def body(self):
        t = title("The test: nodelay.c")
        srv = c_(src("if (fork() == 0)", "_exit(0);"), 16, head="demo/nodelay.c (excerpt: server)")
        cli = c_(src("int s = socket", "read_full(s, &rep, 1);"), 16, head="demo/nodelay.c (excerpt: client)")
        g = VGroup(srv, cli).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        fit(g)
        ci = lambda s: next(i for i, l in enumerate(src("int s = socket", "read_full(s, &rep, 1);")) if s in l)
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1, Create(x := hl(VGroup(*srv.lines), BLUE)))
        self.L(2, Transform(x, hl(VGroup(*cli.lines[ci("write(s, hdr"):ci("read_full") + 1]), YELLOW)))
        self.L(3, Transform(x, hl(VGroup(*cli.lines[ci("TCP_NODELAY") - 1:ci("TCP_NODELAY") + 1]), GREEN)))
        self.L(4, Transform(x, hl(VGroup(*cli.lines[ci("struct iovec"):ci("writev(") + 1]), PURPLE)))


C_NAGLE = "./nodelay nagle 20"


class RunNagle(Sec):
    SID = "run_nagle"

    def body(self):
        t = title("Default socket: Nagle on")
        a = tm(cmd(C_NAGLE), 22)
        rate = chip("at most ~25 requests per second, on loopback, on an idle machine", RED, 20)
        qa = chip("round 0 is fast: likely Linux's quick-ack mode at connection start", BLUE, 20)
        fit(VGroup(a, rate, qa).arrange(DOWN, buff=0.35))
        reveal(a, 1)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, show(a, 1, 2), Create(x := hl(a.lines[1], GREEN)))
        self.L(2, show(a, 2, 6), Transform(x, hl(VGroup(*a.lines[2:6]), RED)))
        self.L(3, show(a, 6, 7), Transform(x, hl(a.lines[6], RED)), up(rate))
        self.L(4, Transform(x, hl(a.lines[1], GREEN)), up(qa))


class Timeline(Sec):
    SID = "timeline"

    def body(self):
        t = title("Round 1, on a timeline")
        cx, sx, y0, y1 = -3.4, 3.4, 2.2, -1.95
        cl = T("client", 22, YELLOW).move_to([cx, y0 + 0.25, 0])
        sl = T("server", 22, PURPLE).move_to([sx, y0 + 0.25, 0])
        lc = Line([cx, y0, 0], [cx, y1, 0], color=DIM)
        ls = Line([sx, y0, 0], [sx, y1, 0], color=DIM)

        def msg(ya, yb, color, label, rev=False):
            a, b = ([sx, ya, 0], [cx, yb, 0]) if rev else ([cx, ya, 0], [sx, yb, 0])
            ar = Arrow(a, b, buff=0, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.04)
            lb = T(label, 18, color).move_to(ar.get_center() + UP * 0.28)
            return ar, lb

        h, hlb = msg(1.85, 1.5, GREEN, "header (10 bytes)")
        held = T("body: held by Nagle", 18, YELLOW).next_to(np.array([cx, 1.0, 0]), LEFT, buff=0.15)
        note = T("10 of 20 bytes:\nno reply, ACK delayed", 18, PURPLE).next_to(np.array([sx, 0.8, 0]), RIGHT, buff=0.15)
        gap = Line([sx + 0.15, 1.5, 0], [sx + 0.15, -0.35, 0], color=RED, stroke_width=6)
        gl = T("40 ms", 22, RED).next_to(gap, RIGHT, buff=0.12).shift(DOWN * 0.3)
        ack, alb = msg(-0.35, -0.7, BLUE, "ACK", rev=True)
        bd, blb = msg(-0.85, -1.2, GREEN, "body (10 bytes)")
        rp, rlb = msg(-1.35, -1.7, GREEN, "reply: k", rev=True)
        tot = chip("round trip: just over 40 ms", RED, 19).move_to([0, -2.25, 0])
        self.add(t)
        self.L(0, [FadeIn(cl), FadeIn(sl), Create(lc), Create(ls)])
        self.L(1, GrowArrow(h), FadeIn(hlb))
        self.L(2, up(held))
        self.L(3, up(note))
        self.L(4, Create(gap), FadeIn(gl), GrowArrow(ack), FadeIn(alb))
        self.L(5, [GrowArrow(bd), FadeIn(blb)], [GrowArrow(rp), FadeIn(rlb)], up(tot))


C_STRACE = "strace -T -e trace=write,read ./nodelay nagle 3 2>&1 | grep -E '^(write|read)\\(4'"


class Strace(Sec):
    SID = "strace"

    def body(self):
        t = title("strace -T: where the time goes")
        a = tm(cmd(C_STRACE), 18)
        msg = chip("no function is slow: the program waits for a timer in the kernel", PURPLE, 21)
        fit(VGroup(a, msg).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[4:6]), GREEN)))
        self.L(2, Transform(x, hl(a.lines[6], RED)), Create(y := hl(a.lines[9], RED)))
        self.L(3, Transform(x, hl(a.lines[3], GREEN)))
        self.L(4, FadeOut(x), FadeOut(y), up(msg))


class Fixes(Sec):
    SID = "fixes"

    def body(self):
        t = title("Two fixes")
        a = tm(cmd("./nodelay nodelay 20"), 18)
        b = tm(cmd("./nodelay writev 20"), 18)
        row = VGroup(a, b).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        why = chip("writev: one syscall, one segment; no small segment ever waits", PURPLE, 20)
        f1 = chip("fix 1: build the whole message, write it once (writev or your own buffer)", GREEN, 20)
        ck = chip("Linux TCP_CORK: hold partial segments until uncorked (header + sendfile)", BLUE, 20)
        fit(VGroup(row, why, f1, ck).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a), Create(x := hl(a.lines[-1], GREEN)))
        self.L(2, FadeIn(b), Create(y := hl(b.lines[-1], GREEN)))
        self.L(3, up(why))
        self.L(4, up(f1))
        self.L(5, up(ck))


class WhenNodelay(Sec):
    SID = "when_nodelay"

    def body(self):
        t = title("When to set TCP_NODELAY")
        items = chips(["small messages where latency matters: RPC, interactive protocols, games, trading",
                       "many runtimes do it for you: Go's net package turns Nagle off by default",
                       "the cost: many tiny writes become many tiny packets (40 bytes of headers each)",
                       "best: TCP_NODELAY plus your own buffering; you decide when a message is done"], BLUE, 20)
        for c, col in zip(items, (GREEN, BLUE, RED, PURPLE)):
            c[0].set_stroke(col)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, up(items[i]))


# ---------------------------------------------------------------- buffers
class Buffers(Sec):
    SID = "buffers"

    def body(self):
        t = title("Socket buffer sizes")
        sb = box("send buffer", 3.4, 0.9, YELLOW, size=22, sub="SO_SNDBUF")
        rb = box("receive buffer", 3.4, 0.9, BLUE, size=22, sub="SO_RCVBUF")
        k = VGroup(sb, rb).arrange(RIGHT, buff=0.6)
        kl = T("in the kernel, per TCP socket", 18, DIM).next_to(k, UP, buff=0.12)
        a = tm(cmd("./sockopts")[:5], 20, head=ENV + "  (shortened: keepalive lines left out)")
        mx = chip("425984 = rmem_max 212992, doubled", RED, 20)
        req = chip("SO_RCVBUF is a request, not a command: read it back", GREEN, 21)
        fit(VGroup(VGroup(kl, k), a, mx, req).arrange(DOWN, buff=0.3))
        reveal(a, 1)
        self.add(t)
        self.L(0, FadeIn(kl), FadeIn(k))
        self.L(1, FadeIn(a), show(a, 1, 2), Create(x := hl(a.lines[1], BLUE)))
        self.L(2, show(a, 2, 3), Transform(x, hl(a.lines[2], YELLOW)))
        self.L(3, show(a, 3, 4), Transform(x, hl(a.lines[3], GREEN)))
        self.L(4, show(a, 4, 5), Transform(x, hl(a.lines[4], RED)), up(mx))
        self.L(5, up(req))


C_RMEM = "cd /proc/sys/net && grep -H . core/rmem_default core/rmem_max core/wmem_max ipv4/tcp_rmem ipv4/tcp_wmem"


class Autotune(Sec):
    SID = "autotune"

    def body(self):
        t = title("Defaults and auto-tuning")
        a = tm(cmd(C_RMEM), 17)
        c1 = chip("tcp_rmem = min, default, max;  default 131072 = our new socket", BLUE, 20)
        c2 = chip("auto-tuning grows the receive buffer up to max (~4.4 MB here)", GREEN, 20)
        c3 = chip("set SO_RCVBUF yourself: size locked, auto-tuning leaves it alone", RED, 20)
        c4 = chip("and capped by rmem_max: about 200 KB here", RED, 20)
        c5 = chip("needed ~ bandwidth x round trip: 1 Gbit/s x 100 ms = 12.5 MB", YELLOW, 20)
        c6 = chip("not measured a problem? leave TCP buffers to the kernel", PURPLE, 20)
        g = VGroup(a, VGroup(c1, c2, c3, c4, c5, c6).arrange(DOWN, buff=0.12)).arrange(DOWN, buff=0.3)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(a), Create(x := hl(a.lines[4], BLUE)))
        self.L(1, up(c1))
        self.L(2, up(c2))
        self.L(3, up(c3))
        self.L(4, up(c4), Transform(x, hl(a.lines[2], RED)))
        self.L(5, up(c5))
        self.L(6, up(c6), FadeOut(x))


# ---------------------------------------------------------------- reuse
class Restart(Sec):
    SID = "restart"

    def body(self):
        t = title("Restarting a server: address already in use")
        err = chip("bind(): Address already in use", RED, 22)
        tw = chip("TIME_WAIT: the side that closes first keeps the connection for a while", BLUE, 20)
        a = tm(cmd("./reuse restart 0"), 19)
        fit(VGroup(err, tw, a).arrange(DOWN, buff=0.3))
        reveal(a, 1)
        self.add(t)
        self.L(0, up(err))
        self.L(1, up(tw))
        self.L(2, FadeIn(a), show(a, 1, 3))
        self.L(3, show(a, 3, 5), Create(x := hl(a.lines[4], YELLOW)))
        self.L(4, show(a, 5, 7), Transform(x, hl(a.lines[6], RED)))
        self.L(5, show(a, 7, 8), Transform(x, hl(a.lines[7], RED)))


class Restart2(Sec):
    SID = "restart2"

    def body(self):
        t = title("SO_REUSEADDR on both servers")
        why = chip("socket(7): the option must be set in both the earlier and the later program", PURPLE, 20)
        a = tm(cmd("./reuse restart 1"), 19)
        c = c_(["int one = 1;",
                "setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);",
                "bind(ls, ...);   listen(ls, ...);"], 20, head="every listening socket, before bind (hand-written)")
        safe = chip("safe: it does not let two servers listen on one port", GREEN, 20)
        fit(VGroup(why, a, VGroup(c, safe).arrange(DOWN, buff=0.2)).arrange(DOWN, buff=0.3))
        reveal(a, 1)
        self.add(t)
        self.L(0, up(why))
        self.L(1, FadeIn(a), show(a, 1, 5), Create(x := hl(a.lines[2], GREEN)))
        self.L(2, show(a, 5, 7), Transform(x, hl(a.lines[6], RED)))
        self.L(3, show(a, 7, 8), Transform(x, hl(a.lines[7], GREEN)))
        self.L(4, FadeIn(c), FadeOut(x))
        self.L(5, up(safe))


class Reuseport(Sec):
    SID = "reuseport"

    def body(self):
        t = title("SO_REUSEPORT: many listeners, one port")
        a = tm(cmd("./reuse port"), 20)
        port = box("port", 1.8, 0.8, FG, size=22)
        ws = VGroup(*[box(f"listener {i}", 2.4, 0.7, PURPLE, size=20, sub=f"worker {i}") for i in (1, 2, 3)]).arrange(DOWN, buff=0.15)
        dia = VGroup(port, ws).arrange(RIGHT, buff=1.4)
        uid = chip("all sockets: same effective user ID (no port hijacking)", YELLOW, 20)
        ver = chip("Linux 3.9+; nginx offers it as an option", BLUE, 20)
        right = VGroup(dia, uid, ver).arrange(DOWN, buff=0.25)
        fit(VGroup(a, right).arrange(RIGHT, buff=0.5))
        reveal(a, 1)
        arrs = VGroup(*[Arrow(port.get_right(), w.get_left(), buff=0.1, color=DIM, stroke_width=3) for w in ws])
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, show(a, 1, 3), Create(x := hl(a.lines[2], RED)))
        self.L(2, show(a, 3, 5), Transform(x, hl(VGroup(*a.lines[3:5]), GREEN)))
        self.L(3, FadeIn(port), LaggedStart(*[GrowArrow(r) for r in arrs], lag_ratio=0.3, run_time=1.2), FadeIn(ws))
        self.L(4, up(uid))
        self.L(5, up(ver))


# ---------------------------------------------------------------- keepalive
C_KA = "cd /proc/sys/net && grep -H . ipv4/tcp_keepalive_time ipv4/tcp_keepalive_intvl ipv4/tcp_keepalive_probes"


class Keepalive(Sec):
    SID = "keepalive"

    def body(self):
        t = title("Keepalive")
        idle = chip("an idle TCP connection sends nothing: a vanished peer goes unnoticed", BLUE, 20)
        so = run("./sockopts")
        a = tm(["$ ./sockopts"] + so[4:], 19, head=ENV + "  (shortened: buffer lines left out)")
        b = tm(cmd(C_KA), 17)
        slow = chip("7200 s + 9 x 75 s = over 2 hours", RED, 20)
        fast = chip("30 s + 3 x 5 s: about 45 seconds", GREEN, 20)
        more = chip("also: TCP_USER_TIMEOUT (unacked data), or heartbeats in your protocol", PURPLE, 20)
        g = VGroup(idle, a, b, VGroup(slow, fast).arrange(RIGHT, buff=0.3), more).arrange(DOWN, buff=0.25)
        fit(g)
        reveal(a, 1)
        self.add(t)
        self.L(0, up(idle))
        self.L(1, FadeIn(a), show(a, 1, 2), Create(x := hl(a.lines[1], RED)))
        self.L(2, show(a, 2, 3), Transform(x, hl(a.lines[2], YELLOW)), FadeIn(b))
        self.L(3, up(slow))
        self.L(4, show(a, 3, 4), Transform(x, hl(a.lines[3], GREEN)), up(fast))
        self.L(5, up(more), FadeOut(x))


C_SYS = "cd /proc/sys/net && grep -H . core/somaxconn ipv4/tcp_max_syn_backlog ipv4/ip_local_port_range ipv4/tcp_fin_timeout"


class Sysctls(Sec):
    SID = "sysctls"

    def body(self):
        t = title("System-wide settings")
        a = tm(cmd(C_SYS), 17)
        cs = [chip("somaxconn: listen() backlogs above it are silently capped", BLUE, 20),
              chip("tcp_max_syn_backlog: connections still in the handshake", BLUE, 20),
              chip("~28 000 ephemeral ports to one destination address and port", YELLOW, 20),
              chip("tcp_fin_timeout is FIN_WAIT2, not TIME_WAIT (fixed at 60 s)", RED, 20),
              chip("change with sysctl, with a measured reason, in one place", PURPLE, 20)]
        fit(VGroup(a, VGroup(*cs).arrange(DOWN, buff=0.14)).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(a.lines[1], BLUE)), up(cs[0]))
        self.L(2, Transform(x, hl(a.lines[2], BLUE)), up(cs[1]))
        self.L(3, Transform(x, hl(a.lines[3], YELLOW)), up(cs[2]))
        self.L(4, Transform(x, hl(a.lines[4], RED)), up(cs[3]))
        self.L(5, FadeOut(x), up(cs[4]))


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = chips(["one message in several small writes, then a read: write once, or TCP_NODELAY",
                       "setting SO_RCVBUF / SO_SNDBUF by habit: no auto-tuning, capped by rmem_max",
                       "SO_REUSEADDR only on the restarted server: set it on every listener",
                       "SO_REUSEADDR (survive TIME_WAIT) vs SO_REUSEPORT (share a port)",
                       "keepalive defaults to find a dead peer: two hours; tune it or send heartbeats"], RED, 20)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, up(items[i]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = chips(["setsockopt(level, option): SOL_SOCKET or IPPROTO_TCP; read it back",
                       "write, write, read: 41 ms per request;  writev 40 us,  TCP_NODELAY 98 us",
                       "buffer sizes are doubled and capped; setting them stops auto-tuning",
                       "SO_REUSEADDR on every listener; SO_REUSEPORT to share a port",
                       "keepalive: off by default, over two hours by default"], BLUE, 20)
        nxt = chip("next in networking: net09, zero-copy I/O (sendfile, splice, MSG_ZEROCOPY)", PURPLE, 21)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, up(items[i]))
        self.L(6, up(nxt))
