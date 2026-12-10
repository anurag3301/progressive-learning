"""net02 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, kernel 6.8, gcc 13.3, iproute2 ss), all on loopback,
as a normal user. Packet capture needs root, so nothing here is a capture: the
ISNs in the handshake and close diagrams (1000, 5000) are illustrative, and the
cwnd curve in the congestion scene is a hand-drawn shape, labelled as such."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

import numpy as np

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box,
    cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3, no root)"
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


def ladder(events, states_l, states_r, top=1.7, step=0.95, xl=-2.6, xr=2.6):
    """A client/server message ladder. events: (left_to_right, label, colour).
    states_*: (row, text, colour) placed beside the timelines at that row."""
    n = len(events)
    yb = top - step * n - 0.2
    head_l = T("client", 24, BLUE, weight="BOLD").move_to([xl, top + 0.45, 0])
    head_r = T("server", 24, GREEN, weight="BOLD").move_to([xr, top + 0.45, 0])
    vl = Line([xl, top + 0.15, 0], [xl, yb, 0], color=BLUE, stroke_width=3)
    vr = Line([xr, top + 0.15, 0], [xr, yb, 0], color=GREEN, stroke_width=3)
    arrows, labels = VGroup(), VGroup()
    for i, (l2r, lab, col) in enumerate(events):
        y = top - step * i
        a, b = ([xl, y, 0], [xr, y - 0.55, 0]) if l2r else ([xr, y, 0], [xl, y - 0.55, 0])
        ar = Arrow(a, b, buff=0, color=col, stroke_width=4, max_tip_length_to_length_ratio=0.06)
        arrows.add(ar)
        labels.add(T(lab, 19, col, mono=True).move_to([0, y - 0.275 + 0.4, 0]))
    sl = VGroup(*[T(s, 17, c, mono=True).next_to(np.array([xl - 0.15, top - step * r - 0.2, 0]), LEFT, buff=0)
                  for r, s, c in states_l])
    sr = VGroup(*[T(s, 17, c, mono=True).next_to(np.array([xr + 0.15, top - step * r - 0.2, 0]), RIGHT, buff=0)
                  for r, s, c in states_r])
    return VGroup(head_l, head_r, vl, vr), arrows, labels, sl, sr


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  02", 20, BLUE, weight="BOLD")
        big = T("TCP in depth", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        prev = chip("net01: an echo server; the kernel did all of TCP", DIM, 22)
        inside = chip("today: what TCP does with your bytes", YELLOW, 22)
        topics = VGroup(*[chip(s, BLUE, 20) for s in ("segment header", "sequence numbers and ACKs", "three-way handshake")])
        topics.arrange(RIGHT, buff=0.3)
        ctl = VGroup(chip("flow control: protects the receiver", GREEN, 20),
                     chip("congestion control: protects the network", PURPLE, 20)).arrange(RIGHT, buff=0.3)
        end = chip("the end: FIN  ·  TIME_WAIT  ·  RST", RED, 20)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  loopback  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, prev, inside, topics, ctl, end, env).arrange(DOWN, buff=0.28)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar, LEFT, run_time=0.6),
               FadeIn(prev, shift=UP * 0.2))
        self.L(1, FadeIn(inside, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.4))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ctl], lag_ratio=0.4, run_time=1.2))
        self.L(4, FadeIn(end, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- the problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("What TCP has to work with")
        self.add(t)
        ip = box("IP: packets, no promises", 5.2, 0.8, YELLOW, 24)
        bad = VGroup(*[chip(s, RED, 20) for s in ("lost", "duplicated", "delayed", "reordered")]).arrange(RIGHT, buff=0.2)
        left = VGroup(ip, bad).arrange(DOWN, buff=0.3)
        tcp = box("TCP: a reliable, ordered byte stream, both ways", 9.0, 0.8, BLUE, 24)
        tools = rows([(BLUE, "1. a number on every byte: order, and gaps"),
                      (GREEN, "2. acknowledgements, and a timer to resend"),
                      (PURPLE, "3. windows: never more than receiver or network can take")], 22, 0.22)
        rfc = chip("specified in RFC 9293 (2022), which replaced RFC 793 (1981)", DIM, 20)
        allg = VGroup(left, tcp, tools, rfc).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.4)
        self.L(0, FadeIn(ip, shift=UP * 0.2))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in bad], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(tcp, shift=UP * 0.2))
        self.L(3, FadeIn(tools[0], shift=RIGHT * 0.2))
        self.L(4, FadeIn(tools[1], shift=RIGHT * 0.2))
        self.L(5, FadeIn(tools[2], shift=RIGHT * 0.2))
        self.L(6, FadeIn(rfc, shift=UP * 0.2))


# ---------------------------------------------------------------- the header
class Header(Sec):
    SID = "header"

    def body(self):
        t = title("The TCP header", "at least 20 bytes; one row = 32 bits")
        self.add(t)
        W, H = 11.0, 0.72

        def f(label, frac, col, sub=None):
            return box(label, W * frac, H, col, 21, sub=sub, subsize=14)

        r0 = VGroup(f("source port (16)", 0.5, BLUE), f("destination port (16)", 0.5, BLUE)).arrange(RIGHT, buff=0)
        r1 = f("sequence number (32): stream position of the first data byte", 1.0, YELLOW)
        r2 = f("acknowledgement number (32): next byte expected", 1.0, GREEN)
        flags = f("offset · flags", 0.5, RED, sub="SYN  ACK  FIN  RST  PSH  URG ...")
        win = f("window (16): bytes I can still take", 0.5, PURPLE)
        r3 = VGroup(flags, win).arrange(RIGHT, buff=0)
        r4 = VGroup(f("checksum (16)", 0.5, DIM), f("urgent pointer (16)", 0.5, DIM)).arrange(RIGHT, buff=0)
        r5 = f("options: 0 to 40 bytes (MSS, window scale, SACK, timestamps)", 1.0, DIM)
        grid = VGroup(r0, r1, r2, r3, r4, r5).arrange(DOWN, buff=0)
        fit(grid, t, buff=0.4)
        grid.set_opacity(0.25)
        self.L(0, FadeIn(grid, run_time=0.8))
        self.L(1, r0.animate.set_opacity(1))
        self.L(2, r1.animate.set_opacity(1))
        self.L(3, r2.animate.set_opacity(1))
        self.L(4, flags.animate.set_opacity(1))
        self.L(5, win.animate.set_opacity(1))
        self.L(6, [r4.animate.set_opacity(1), r5.animate.set_opacity(1)])


# ---------------------------------------------------------------- sequence numbers
class SeqNums(Sec):
    SID = "seqnums"

    def body(self):
        t = title("Sequence numbers count bytes")
        self.add(t)
        vals = ["SYN", "h", "e", "l", "l", "o", "FIN"]
        strip = cells(vals, 1.15, 0.7, BLUE, 22)
        nums = VGroup(*[T(str(1000 + i), 18, DIM, mono=True).next_to(c, DOWN, buff=0.1) for i, c in enumerate(strip)])
        cap = T("one side's stream (illustrative ISN = 1000)", 20, DIM)
        top = VGroup(cap, VGroup(strip, nums)).arrange(DOWN, buff=0.2)
        isn = chip("ISN: each side picks a random initial sequence number", YELLOW, 21)
        rfc = chip("RFC 6528: ISN = M (a 4 us clock) + F(addresses, ports, secret key)", PURPLE, 20)
        why = chip("defends against blind injection and old segments from a previous connection", GREEN, 20)
        rule = chip("SYN and FIN each use one sequence number, like a byte of data", RED, 21)
        allg = VGroup(top, isn, rfc, why, rule).arrange(DOWN, buff=0.32)
        fit(allg, t, buff=0.4)
        self.L(0, FadeIn(cap), LaggedStart(*[FadeIn(VGroup(c, n)) for c, n in zip(strip, nums)], lag_ratio=0.15, run_time=1.4))
        self.L(1, FadeIn(isn, shift=UP * 0.2), Indicate(nums[0], color=YELLOW))
        self.L(2, FadeIn(rfc, shift=UP * 0.2))
        self.L(3, FadeIn(why, shift=UP * 0.2))
        b = VGroup(hl(strip[0], RED), hl(strip[6], RED))
        self.L(4, FadeIn(rule, shift=UP * 0.2), Create(b))


# ---------------------------------------------------------------- the handshake
class Handshake(Sec):
    SID = "handshake"

    def body(self):
        t = title("The three-way handshake", "ISNs 1000 and 5000 are illustrative")
        self.add(t)
        ev = [(True, "SYN  seq=1000", BLUE), (False, "SYN-ACK  seq=5000 ack=1001", GREEN), (True, "ACK  seq=1001 ack=5001", BLUE)]
        sl = [(0, "SYN_SENT", YELLOW), (2, "ESTABLISHED", GREEN)]
        sr = [(0, "LISTEN", DIM), (1, "SYN_RECV", YELLOW), (2.6, "ESTABLISHED", GREEN)]
        frame, arrows, labels, stl, str_ = ladder(ev, sl, sr, top=1.5, step=1.0)
        why = chip("why three? each side's ISN must be sent and confirmed", PURPLE, 20)
        opts = chip("SYN and SYN-ACK carry the options: MSS, window scale, SACK, timestamps", YELLOW, 20)
        notes = VGroup(why, opts).arrange(DOWN, buff=0.2)
        diag = VGroup(frame, arrows, labels, stl, str_)
        allg = VGroup(diag, notes).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.3)
        ack_b = hl(labels[1][-8:], YELLOW)
        self.L(0, FadeIn(frame), FadeIn(str_[0]), [GrowArrow(arrows[0]), FadeIn(labels[0]), FadeIn(stl[0])])
        self.L(1, [GrowArrow(arrows[1]), FadeIn(labels[1]), FadeIn(str_[1])])
        self.L(2, Create(ack_b))
        self.L(3, FadeOut(ack_b), [GrowArrow(arrows[2]), FadeIn(labels[2])], [FadeIn(stl[1]), FadeIn(str_[2])])
        self.L(4, FadeIn(why, shift=UP * 0.2))
        self.L(5, FadeIn(opts, shift=UP * 0.2))


# ---------------------------------------------------------------- no capture: TCP_INFO
NOCAP = ["$ sudo tcpdump -i lo -nn 'tcp port 6001'    # needs root: not run here"]
ERR = ["$ gcc -O2 -Wall -Wextra handshake.c -o handshake   # with <netinet/tcp.h>",
       "handshake.c:19:53: error: 'struct tcp_info' has no member named",
       "'tcpi_snd_wnd'; did you mean 'tcpi_snd_cwnd'?"]


class NoCapture(Sec):
    SID = "no_capture"

    def body(self):
        t = title("Watching TCP without a capture")
        self.add(t)
        cap = term(NOCAP, 22, head="the usual way (Wireshark is the same idea)")
        root = chip("capturing needs root or CAP_NET_RAW; this demo runs as a normal user", RED, 20)
        gs = code(["struct tcp_info ti;",
                   "socklen_t len = sizeof ti;",
                   "getsockopt(fd, IPPROTO_TCP, TCP_INFO, &ti, &len);  // state + counters"],
                  22, head="ask the kernel instead (demo/common.h, simplified)", language="c")
        same = chip("the same data as ss -i  ·  struct defined in <linux/tcp.h>", BLUE, 20)
        err = term(ERR, 20, head=ENV + "  # wrapped")
        allg = VGroup(cap, root, gs, same, err).arrange(DOWN, buff=0.28)
        fit(allg, t, buff=0.35)
        self.L(0, FadeIn(cap, shift=UP * 0.2))
        self.L(1, FadeIn(root, shift=UP * 0.2))
        self.L(2, FadeIn(gs, shift=UP * 0.2))
        self.L(3, FadeIn(same, shift=UP * 0.2))
        self.L(4, FadeIn(err, shift=UP * 0.2))


# ---------------------------------------------------------------- handshake.c
HS = ["int lfd = listener(0, 16, 1);   // port 0: the kernel picks one",
      "int port = port_of(lfd);",
      "int c = dial(port);             // SYN, SYN-ACK, ACK: done by the kernel",
      "int s = accept(lfd, NULL, NULL);",
      " ",
      "struct tcp_info ti = info(c);   // getsockopt(TCP_INFO)",
      "printf(\"client after connect: %s\\n\", STATES[ti.tcpi_state]);",
      "... ti.tcpi_options & TCPI_OPT_SACK ? \"sack \" : \"\" ...",
      " ",
      "static void seq(const char *when, int fd) {",
      "    struct tcp_info ti = info(fd);",
      "    printf(\"%-22s segs out %u, in %u; bytes_acked %llu\\n\", when,",
      "           ti.tcpi_segs_out, ti.tcpi_segs_in, ti.tcpi_bytes_acked);",
      "}"]


class HsCode(Sec):
    SID = "hs_code"

    def body(self):
        t = title("demo/handshake.c")
        c = code(HS, 20, head="demo/handshake.c (excerpt, simplified; helpers in demo/common.h)", language="c")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:3]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:8]), YELLOW)))
        self.L(4, swap(b, hl(VGroup(*c.lines[9:14]), PURPLE)))


# ---------------------------------------------------------------- handshake run
HSRUN = ["$ ./handshake   # first part",
         "client after connect: ESTABLISHED",
         "  options: timestamps sack wscale",
         "  window scale: send 7, receive 7",
         "  advmss 65483, mss 16640, cwnd 10 segments, rtt 56 us",
         "  peer's receive window 33280 bytes",
         "client, handshake:     segs out 2, in 1; bytes_acked 1",
         "server, handshake:     segs out 0, in 2; bytes_acked 0",
         "server read 5 bytes",
         "client, after hello:   segs out 3, in 2; bytes_acked 6"]


class HsRun(Sec):
    SID = "hs_run"

    def body(self):
        t = title("The handshake, counted by the kernel")
        r = term(HSRUN, 22, head=ENV)
        note = chip("bytes_acked 1 before any data: the SYN's sequence number", RED, 20)
        allg = VGroup(r, note).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 2)
        b = hl(r.lines[1], GREEN)
        self.L(0, FadeIn(r), Create(b))
        self.L(1, [show(r, 6, 8), swap(b, hl(VGroup(*r.lines[6:8]), YELLOW))])
        self.L(2, swap(b, hl(r.lines[7], BLUE)))
        self.L(3, swap(b, hl(r.lines[6], RED)), FadeIn(note, shift=UP * 0.2))
        self.L(4, [show(r, 8, 10), swap(b, hl(r.lines[9], PURPLE))])


# ---------------------------------------------------------------- options
class Options(Sec):
    SID = "options"

    def body(self):
        t = title("What the SYNs negotiated")
        r = term(HSRUN[:6], 22, head=ENV + "  # same run")
        ws = chip("window field: 16 bits, max 65535  ·  RFC 7323 scale: shift 7 = x128", BLUE, 20)
        sack = chip("SACK: 'I also have these blocks'  ·  timestamps: round-trip time", GREEN, 20)
        mss = chip("advmss 65483: loopback MTU is 64 KiB (Ethernet: about 1460)", YELLOW, 20)
        half = chip("mss 16640 = half of the peer's largest window so far (33280)", RED, 20)
        allg = VGroup(r, ws, sack, mss, half).arrange(DOWN, buff=0.28)
        fit(allg, t)
        self.add(t, r)
        b = hl(r.lines[2], GREEN)
        self.L(0, Create(b))
        self.L(1, FadeIn(ws, shift=UP * 0.2))
        self.L(2, swap(b, hl(r.lines[3], BLUE)))
        self.L(3, FadeIn(sack, shift=UP * 0.2), swap(b, hl(r.lines[2], GREEN)))
        self.L(4, FadeIn(mss, shift=UP * 0.2), swap(b, hl(r.lines[4], YELLOW)))
        self.L(5, FadeIn(half, shift=UP * 0.2), swap(b, hl(VGroup(r.lines[4], r.lines[5]), RED)))


# ---------------------------------------------------------------- reliability
class Reliability(Sec):
    SID = "reliability"

    def body(self):
        t = title("Reliability: ACKs and retransmission", "illustrative: segment 3 is lost")
        self.add(t)
        segs = cells(["seg 1", "seg 2", "seg 3", "seg 4", "seg 5"], 1.6, 0.7, BLUE, 20)
        lab_s = T("sender keeps every segment until it is acknowledged", 19, DIM)
        acks = VGroup(*[chip(s, c, 19) for s, c in (("ack 2", GREEN), ("ack 3", GREEN), ("ack 3", YELLOW),
                                                     ("ack 3", YELLOW), ("ack 3", YELLOW))]).arrange(RIGHT, buff=0.15)
        lab_a = T("receiver: 'everything before this one'", 19, DIM)
        top = VGroup(lab_s, segs, lab_a, acks).arrange(DOWN, buff=0.22)
        cum = chip("cumulative: one ACK can confirm many segments", GREEN, 20)
        rto = chip("RTO timer from measured RTT; on timeout resend the oldest, back off x2", PURPLE, 20)
        fast = chip("3 duplicate ACKs: fast retransmit, no waiting for the timer", RED, 20)
        allg = VGroup(top, cum, rto, fast).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.4)
        lost = VGroup(Line(segs[2].get_corner(UP + LEFT), segs[2].get_corner(DOWN + RIGHT), color=RED, stroke_width=5),
                      Line(segs[2].get_corner(DOWN + LEFT), segs[2].get_corner(UP + RIGHT), color=RED, stroke_width=5))
        self.L(0, FadeIn(lab_s), FadeIn(segs))
        self.L(1, FadeIn(lab_a), FadeIn(acks[0]), FadeIn(acks[1]), FadeIn(cum, shift=UP * 0.2))
        self.L(2, FadeIn(rto, shift=UP * 0.2))
        self.L(3, Create(lost), Indicate(segs[2], color=RED))
        self.L(4, LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in acks[2:]], lag_ratio=0.4, run_time=1.2),
               FadeIn(fast, shift=UP * 0.2))


# ---------------------------------------------------------------- accept queue
BL = ["$ ./backlog          # listen(fd, 2), never accept()",
      "client 0: connect() = -1 (Operation now in progress)",
      "client 1: connect() = -1 (Operation now in progress)",
      "client 2: connect() = -1 (Operation now in progress)",
      "client 3: connect() = -1 (Operation now in progress)",
      "client 4: connect() = -1 (Operation now in progress)",
      "client 0 after 0.3 s: ESTABLISHED writable: handshake done",
      "client 1 after 0.3 s: ESTABLISHED writable: handshake done",
      "client 2 after 0.3 s: ESTABLISHED writable: handshake done",
      "client 3 after 0.3 s: SYN_SENT    still waiting",
      "client 4 after 0.3 s: SYN_SENT    still waiting",
      "State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess",
      "LISTEN 3      2          127.0.0.1:41633      0.0.0.0:*"]


class AcceptQueue(Sec):
    SID = "accept_queue"

    def body(self):
        t = title("Handshakes without accept()")
        r = term(BL, 20, head=ENV)
        full = chip("queue 'full' only when it holds more than the backlog: 3 fit", YELLOW, 20)
        allg = VGroup(r, full).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r))
        self.L(1, Indicate(r.lines[0], color=BLUE))
        b = hl(VGroup(*r.lines[1:6]), DIM)
        self.L(2, show(r, 1, 6), Create(b))
        self.L(3, [show(r, 6, 9), swap(b, hl(VGroup(*r.lines[6:9]), GREEN))])
        self.L(4, FadeIn(full, shift=UP * 0.2))
        self.L(5, [show(r, 11, 13), swap(b, hl(VGroup(*r.lines[11:13]), YELLOW))])
        self.L(6, [show(r, 9, 11), swap(b, hl(VGroup(*r.lines[9:11]), RED))])


# ---------------------------------------------------------------- flow control idea
class FlowIdea(Sec):
    SID = "flow_idea"

    def body(self):
        t = title("Flow control: the receive window")
        self.add(t)
        snd = box("sender", 2.6, 1.0, BLUE, 24)
        W = 6.0
        buf = Rectangle(width=W, height=0.9, color=GREEN, fill_color=PANEL, fill_opacity=1)
        used = Rectangle(width=0.01, height=0.9, stroke_width=0, fill_color=YELLOW, fill_opacity=0.7)
        used.align_to(buf, LEFT)
        bl = T("receiver's buffer (unread data in yellow)", 18, DIM)
        app = box("application: read()", 3.4, 0.8, PURPLE, 20)
        rcv = VGroup(bl, VGroup(buf, used), app).arrange(DOWN, buff=0.2)
        row = VGroup(snd, rcv).arrange(RIGHT, buff=1.6)
        c1 = chip("every segment advertises the free space: window = free bytes", GREEN, 20)
        c2 = chip("in flight, unacknowledged <= window", BLUE, 20)
        c3 = chip("app stops reading -> buffer fills -> window 0 -> sender stops", RED, 20)
        c4 = chip("window 0: the sender sends small window probes now and then", YELLOW, 20)
        c5 = chip("app reads -> bigger window advertised -> data flows again", PURPLE, 20)
        allg = VGroup(row, c1, c2, c3, c4, c5).arrange(DOWN, buff=0.25)
        fit(allg, t, buff=0.4)
        data = arrow(snd, buf, BLUE, how="right")
        used.align_to(buf, LEFT).set_y(buf.get_y())
        full = used.copy().stretch_to_fit_width(W).align_to(buf, LEFT)
        part = used.copy().stretch_to_fit_width(W * 0.35).align_to(buf, LEFT)
        self.L(0, FadeIn(snd), FadeIn(bl), FadeIn(buf), FadeIn(app))
        self.L(1, GrowArrow(data), FadeIn(c1, shift=UP * 0.2))
        self.L(2, FadeIn(c2, shift=UP * 0.2), Transform(used, part.copy()))
        self.L(3, FadeIn(c3, shift=UP * 0.2), Transform(used, full.copy(), run_time=1.5), data.animate.set_color(RED))
        self.L(4, FadeIn(c4, shift=UP * 0.2))
        empty = used.copy().stretch_to_fit_width(0.01).align_to(buf, LEFT)
        self.L(5, FadeIn(c5, shift=UP * 0.2), Transform(used, empty, run_time=1.2), data.animate.set_color(BLUE),
               Indicate(app, color=PURPLE))


# ---------------------------------------------------------------- flow control run
FL = ["$ ./flow      # the server never reads; the client writes 64 KiB blocks, non-blocking",
      "write #41: -1 Resource temporarily unavailable",
      "accepted by the kernel: 2578176 bytes in 40 writes",
      "server window advertised to client: 0 bytes",
      "server receive window: 0, client notsent 2462720 bytes",
      "State Recv-Q Send-Q  Local Address:Port  Peer Address:Port Process",
      "ESTAB 115456 0           127.0.0.1:37323    127.0.0.1:43770",
      "ESTAB 0      2462720     127.0.0.1:43770    127.0.0.1:37323",
      "server read 1048576 bytes; client write now = 65536"]


class FlowRun(Sec):
    SID = "flow_run"

    def body(self):
        t = title("A reader that does not read")
        r = term(FL, 21, head=ENV)
        where = chip("the bytes wait in the sender's buffer, not on the network", YELLOW, 20)
        allg = VGroup(r, where).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r))
        b = hl(r.lines[1], RED)
        self.L(1, show(r, 1, 2), Create(b))
        self.L(2, [show(r, 2, 3), swap(b, hl(r.lines[2], YELLOW))])
        self.L(3, [show(r, 3, 5), swap(b, hl(r.lines[3], GREEN))])
        self.L(4, [show(r, 5, 8), swap(b, hl(VGroup(*r.lines[6:8]), PURPLE))])
        self.L(5, FadeIn(where, shift=UP * 0.2))
        self.L(6, [show(r, 8, 9), swap(b, hl(r.lines[8], GREEN))])


# ---------------------------------------------------------------- congestion control
class Congestion(Sec):
    SID = "congestion"

    def body(self):
        t = title("Congestion control: cwnd")
        self.add(t)
        cw = [10, 20, 40, 80, 56, 60, 64, 68, 72]
        cols = [GREEN] * 4 + [RED] + [PURPLE] * 4
        bars = VGroup()
        for v, c in zip(cw, cols):
            bars.add(Rectangle(width=0.55, height=v * 0.03, stroke_width=0, fill_color=c, fill_opacity=0.85))
        bars.arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
        axis = Line(bars.get_corner(DOWN + LEFT) + LEFT * 0.2, bars.get_corner(DOWN + RIGHT) + RIGHT * 0.2, color=DIM)
        xl = T("round trips  (shape only, not measured)", 17, DIM).next_to(axis, DOWN, buff=0.1)
        tags = VGroup(T("slow start: x2 per RTT", 18, GREEN).next_to(bars[1], UP, buff=0.9),
                      T("loss: cut", 18, RED).next_to(bars[4], UP, buff=0.15),
                      T("slower growth", 18, PURPLE).next_to(bars[7], UP, buff=0.15))
        chart = VGroup(bars, axis, xl, tags)
        c1 = chip("flow control protects the receiver; congestion control, the network", BLUE, 20)
        c2 = chip("in flight <= min(cwnd, receive window)", YELLOW, 21)
        c3 = chip("initial window: 10 segments (RFC 6928); we saw cwnd 10", GREEN, 20)
        c4 = chip("algorithm: CUBIC, the Linux default (RFC 9438); tcp_congestion_control = cubic", PURPLE, 19)
        allg = VGroup(c1, c2, chart, c3, c4).arrange(DOWN, buff=0.25)
        fit(allg, t, buff=0.35)
        self.L(0, FadeIn(c1, shift=UP * 0.2))
        self.L(1, FadeIn(c2, shift=UP * 0.2), FadeIn(axis), FadeIn(xl))
        self.L(2, FadeIn(c3, shift=UP * 0.2), GrowFromEdge(bars[0], DOWN))
        self.L(3, LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[1:4]], lag_ratio=0.4, run_time=1.4), FadeIn(tags[0]))
        self.L(4, GrowFromEdge(bars[4], DOWN), FadeIn(tags[1]),
               LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[5:]], lag_ratio=0.3, run_time=1.4), FadeIn(tags[2]))
        self.L(5, FadeIn(c4, shift=UP * 0.2))


# ---------------------------------------------------------------- cwnd run
CW = ["$ ./handshake   # second part: 8 MB on a fresh connection",
      "after 8 MB: mss 65483, cwnd 25 segments, data segs out 281, retransmits 0"]


class CwndRun(Sec):
    SID = "cwnd_run"

    def body(self):
        t = title("cwnd after 8 MB")
        r = term(CW, 22, head=ENV)
        before = term(["  advmss 65483, mss 16640, cwnd 10 segments, rtt 56 us"], 22, head="right after connect (same run)")
        tip = chip("ss -ti: is a slow transfer limited by loss, by the window, or by the app?", BLUE, 20)
        allg = VGroup(before, r, tip).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.5)
        self.add(t, before)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(r.lines[1], YELLOW)
        self.L(1, Create(b), Indicate(before, color=YELLOW))
        self.L(2, swap(b, hl(r.lines[1], GREEN)))
        self.L(3, FadeIn(tip, shift=UP * 0.2))


# ---------------------------------------------------------------- closing
class CloseIdea(Sec):
    SID = "close_idea"

    def body(self):
        t = title("Closing: one direction at a time")
        self.add(t)
        ev = [(True, "FIN", BLUE), (False, "ACK", GREEN), (False, "FIN", GREEN), (True, "ACK", BLUE)]
        sl = [(0, "FIN_WAIT1", YELLOW), (1, "FIN_WAIT2", YELLOW), (3, "TIME_WAIT", RED)]
        sr = [(0.6, "CLOSE_WAIT", YELLOW), (2, "LAST_ACK", YELLOW), (3.6, "CLOSED", DIM)]
        frame, arrows, labels, stl, str_ = ladder(ev, sl, sr, top=1.5, step=0.9)
        frame[0].become(T("active closer", 22, BLUE, weight="BOLD").move_to(frame[0]))
        frame[1].become(T("passive side", 22, GREEN, weight="BOLD").move_to(frame[1]))
        half = chip("FIN_WAIT2 = half closed: it can still receive", PURPLE, 20)
        diag = VGroup(frame, arrows, labels, stl, str_)
        allg = VGroup(diag, half).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.3)
        self.L(0, FadeIn(frame))
        self.L(1, [GrowArrow(arrows[0]), FadeIn(labels[0]), FadeIn(stl[0])])
        self.L(2, [GrowArrow(arrows[1]), FadeIn(labels[1]), FadeIn(str_[0])])
        self.L(3, FadeIn(stl[1]), FadeIn(half, shift=UP * 0.2))
        self.L(4, [GrowArrow(arrows[2]), FadeIn(labels[2]), FadeIn(str_[1])])
        self.L(5, [GrowArrow(arrows[3]), FadeIn(labels[3]), FadeIn(stl[2]), FadeIn(str_[2])])


# ---------------------------------------------------------------- close run
CL = ["$ ./handshake   # the close",
      "client sent FIN:    client FIN_WAIT1   server CLOSE_WAIT",
      "100 ms later:       client FIN_WAIT2   server CLOSE_WAIT",
      "client, FIN acked:     segs out 4, in 3; bytes_acked 7",
      "server read() = 0 (end of file)",
      "server closed too:  client CLOSE",
      "Recv-Q Send-Q Local Address:Port  Peer Address:Port Process",
      "0      0          127.0.0.1:33640    127.0.0.1:41505 timer:(timewait,59sec,0)"]


class CloseRun(Sec):
    SID = "close_run"

    def body(self):
        t = title("The close, step by step")
        r = term(CL, 21, head=ENV + "  # ss -tano state time-wait")
        sep = chip("TIME_WAIT lives in a small separate object; the full socket is freed", PURPLE, 20)
        allg = VGroup(r, sep).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        reveal(r, 1)
        self.L(0, FadeIn(r))
        b = hl(r.lines[1], YELLOW)
        self.L(1, show(r, 1, 2), Create(b))
        self.L(2, [show(r, 2, 3), swap(b, hl(r.lines[2], YELLOW))])
        self.L(3, [show(r, 3, 4), swap(b, hl(r.lines[3], RED))])
        self.L(4, [show(r, 4, 6), swap(b, hl(VGroup(*r.lines[4:6]), GREEN))])
        self.L(5, [show(r, 6, 8), swap(b, hl(r.lines[7], RED))])
        self.L(6, FadeIn(sep, shift=UP * 0.2))


# ---------------------------------------------------------------- TIME_WAIT
TW = ["$ ./timewait          # server closes first, exits, restarts on its port",
      "client: CLOSE_WAIT",
      "Recv-Q Send-Q Local Address:Port  Peer Address:Port Process",
      "0      0          127.0.0.1:42461    127.0.0.1:38284 timer:(timewait,59sec,0)",
      "restart without SO_REUSEADDR: bind: Address already in use",
      "$ ./timewait reuse",
      "restart with SO_REUSEADDR: bind ok        # (ss lines left out)"]


class TimeWait(Sec):
    SID = "time_wait"

    def body(self):
        t = title("Why TIME_WAIT exists")
        self.add(t)
        r1 = chip("1. the last ACK may be lost: the peer resends FIN; someone must answer", BLUE, 20)
        r2 = chip("2. old duplicates must die out before the same 4 numbers are reused", GREEN, 20)
        r3 = chip("RFC: 2 x MSL = 4 minutes  ·  Linux: a fixed 60 s (ss shows 59sec)", YELLOW, 20)
        r4 = chip("always on the active closer: a server that closes first collects them", RED, 20)
        r = term(TW, 20, head=ENV + "  # shortened")
        allg = VGroup(r1, r2, r3, r4, r).arrange(DOWN, buff=0.25)
        fit(allg, t, buff=0.35)
        reveal(r, 4)
        self.L(0, Indicate(t, color=YELLOW))
        self.L(1, FadeIn(r1, shift=UP * 0.2))
        self.L(2, FadeIn(r2, shift=UP * 0.2))
        self.L(3, FadeIn(r3, shift=UP * 0.2))
        self.L(4, FadeIn(r4, shift=UP * 0.2))
        self.L(5, FadeIn(r, shift=UP * 0.2))
        b = hl(r.lines[4], RED)
        self.L(6, show(r, 4, 7), Create(b), b.animate(run_time=0.8).become(hl(r.lines[6], GREEN)))


# ---------------------------------------------------------------- RST
RS = ["$ ./reset      # client sends \"request\"; the server closes without reading it",
      "client read() = -1, Connection reset by peer",
      "client state: CLOSE"]


class Reset(Sec):
    SID = "reset"

    def body(self):
        t = title("RST: the abortive close")
        self.add(t)
        c0 = chip("RST: abort now, no orderly close", RED, 22)
        c1 = chip("net01: connect() to a port nobody listens on -> RST -> ECONNREFUSED", DIM, 20)
        r = term(RS, 22, head=ENV)
        c2 = chip("close() with unread data: Linux sends RST, not FIN (RFC 2525 says so)", YELLOW, 20)
        c3 = chip("close only after reading the whole request", GREEN, 20)
        allg = VGroup(c0, c1, r, c2, c3).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.4)
        reveal(r, 1)
        self.L(0, FadeIn(c0, shift=UP * 0.2))
        self.L(1, FadeIn(c1, shift=UP * 0.2))
        self.L(2, FadeIn(r, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[1:3]), RED)
        self.L(3, show(r, 1, 3), Create(b))
        self.L(4, FadeIn(c2, shift=UP * 0.2))
        self.L(5, FadeIn(c3, shift=UP * 0.2))


# ---------------------------------------------------------------- lessons
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Practical lessons")
        self.add(t)
        items = rows([(YELLOW, "slow write(): the peer is not reading, or congestion: check ss -ti"),
                      (BLUE, "thousands of TIME_WAIT entries: normal, cheap; do not disable blindly"),
                      (RED, "many CLOSE_WAIT sockets: your program forgot close()"),
                      (PURPLE, "full accept queue: SYNs dropped, clients wait a second or more"),
                      (GREEN, "read the whole request before close(), or the client sees a reset")], 22, 0.35)
        fit(items, t, buff=0.6)
        self.L(0, Indicate(t, color=BLUE))
        for i, it in enumerate(items):
            self.L(i + 1, FadeIn(it, shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        self.add(t)
        items = rows([(YELLOW, "every byte numbered; cumulative ACKs; resend on timeout or 3 dup ACKs"),
                      (BLUE, "handshake: both ISNs and the options; SYN and FIN use one number each"),
                      (GREEN, "receive window protects the receiver, cwnd the network: obey the smaller"),
                      (RED, "active closer: TIME_WAIT, 60 s on Linux; unread data at close: RST")], 22, 0.35)
        nxt = chip("next: net03, UDP and DNS: datagrams and a DNS query by hand", PURPLE, 22)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(allg, t, buff=0.6)
        self.L(0, Indicate(t, color=BLUE))
        for i, it in enumerate(items):
            self.L(i + 1, FadeIn(it, shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
