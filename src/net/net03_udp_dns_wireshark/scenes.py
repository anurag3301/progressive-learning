"""net03 scenes. Terminal text and every byte shown come from demo/out.txt (the full run
of demo/run.sh on a small VPS: Ubuntu 24.04, GCC 13.3, strace 6.8, resolver 8.8.8.8).
Panels that drop, cut or wrap lines say so in their header. capture.sh was not run."""
import textwrap
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, CurvedArrow, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write, AnimationGroup,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, GCC 13.3, strace 6.8)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def block(cmd):
    i = OUT.index("$ " + cmd)
    j = i + 1
    while j < len(OUT) and not OUT[j].startswith("$ "):
        j += 1
    b = OUT[i:j]
    while b and not b[-1].strip():
        b.pop()
    return b


def hexbytes(blk, title_):
    """Bytes of the 'query (N bytes):' / 'reply (N bytes):' dump inside a block."""
    i = [k for k, l in enumerate(blk) if l.startswith(title_ + " (")][0]
    out = []
    for l in blk[i + 1:]:
        if not l.startswith("  0"):
            break
        out += l.split()[1:]
    return out


def wrap(lines, n=76):
    res = []
    for l in lines:
        res += textwrap.wrap(l, n, break_on_hyphens=False) or [""]
    return res


def fit(g, top=TOP, bottom=BOT, w=13.2):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def c_(lines, size=19, head=None):
    return code(lines, size, head=head, language="c")


def swap(b, new):
    return Transform(b, new)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def src(name, a, b):
    return Path("demo", name).read_text(encoding="utf-8").splitlines()[a - 1:b]


class Grid(VGroup):
    """Bytes as cells, 16 per row, with the offset on the left."""

    def __init__(self, bs, w=0.66, h=0.5, size=18):
        super().__init__()
        self.cells = VGroup()
        rows = VGroup()
        for r in range(0, len(bs), 16):
            row = cells(bs[r:r + 16], w=w, h=h, color=DIM, size=size)
            off = T(f"{r:04x}", 15, DIM, mono=True).next_to(row, LEFT, buff=0.2)
            rows.add(VGroup(off, row))
            self.cells.add(*row)
        rows.arrange(DOWN, buff=0.08, aligned_edge=RIGHT)
        self.add(rows)

    def paint(self, a, b, color):
        """Colour bytes a..b-1 (a field) as one parallel animation."""
        return AnimationGroup(*[c[0].animate.set_fill(color, 0.45).set_stroke(color) for c in self.cells[a:b]],
                              run_time=0.8)


DG = block("./dgram")
Q = block("./dnsq example.com")
GH = block("./dnsq www.github.com")
NX = block("./dnsq no-such-name.invalid")
ND = block("./dnsq no-such-name.example.com")


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  03", 20, BLUE, weight="BOLD")
        big = T("UDP and DNS", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("so far: TCP, a reliable byte stream", DIM, 20).next_to(bar, DOWN, buff=0.4)
        now = chip("today: UDP, single messages (datagrams)", BLUE, 20).next_to(prev, DOWN, buff=0.2)
        t2 = VGroup(*[chip(s, PURPLE, 20) for s in ("boundaries", "truncation", "late errors")]).arrange(RIGHT, buff=0.25)
        t2.next_to(now, DOWN, buff=0.25)
        dns = chip("a DNS query built by hand, byte by byte", YELLOW, 20).next_to(t2, DOWN, buff=0.25)
        env = T("small VPS  ·  Ubuntu 24.04  ·  all output is real", 20, GREEN).next_to(dns, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, now, t2, dns, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(now, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.4))
        self.L(3, FadeIn(dns, shift=UP * 0.2))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- UDP
class Udp(Sec):
    SID = "udp"

    def body(self):
        t = title("UDP: 8 bytes on top of IP", "RFC 768")
        r1 = VGroup(box("source port", 3.4, 0.7, BLUE, size=20, sub="16 bits", subsize=13),
                    box("destination port", 3.4, 0.7, BLUE, size=20, sub="16 bits", subsize=13)).arrange(RIGHT, buff=0)
        r2 = VGroup(box("length", 3.4, 0.7, PURPLE, size=20, sub="header + data", subsize=13),
                    box("checksum", 3.4, 0.7, PURPLE, size=20, sub="16 bits", subsize=13)).arrange(RIGHT, buff=0)
        data = box("data: one message", 6.8, 0.7, GREEN, size=20)
        hdr = VGroup(r1, r2, data).arrange(DOWN, buff=0)
        adds = chip("adds to IP: ports (which socket) and a checksum", BLUE, 19)
        no = chip("no handshake, ack, retransmit, ordering, congestion control", RED, 19)
        whole = chip("arrives whole or not at all; may be duplicated or reordered", YELLOW, 19)
        gain = chip("no setup cost, independent messages: one question, one answer", GREEN, 19)
        fit(VGroup(hdr, adds, no, whole, gain).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(r1[0]), FadeIn(r1[1]))
        self.L(1, FadeIn(r2), FadeIn(data))
        self.L(2, FadeIn(adds, shift=UP * 0.2))
        self.L(3, FadeIn(no, shift=UP * 0.2))
        self.L(4, FadeIn(whole, shift=UP * 0.2))
        self.L(5, FadeIn(gain, shift=UP * 0.2))


# ---------------------------------------------------------------- boundaries
class Boundaries(Sec):
    SID = "boundaries"

    def body(self):
        t = title("Datagrams keep their boundaries")
        snd = box("sender", 2.2, 1.0, BLUE, size=22, sub="3 x sendto()", subsize=14).move_to([-5.0, 1.0, 0])
        rcv = box("receiver", 2.2, 1.0, GREEN, size=22, sub="127.0.0.1", subsize=14).move_to([5.0, 1.0, 0])
        msgs = VGroup(*[chip(s, YELLOW, 18) for s in ("one", "two two", "three three three")])
        msgs.arrange(DOWN, buff=0.15).move_to([-1.6, 1.0, 0])
        tm = term(DG[0:5], 20, head=SHORT)
        tm.move_to([0, -1.3, 0])
        fit(tm, top=-0.2)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(snd), FadeIn(rcv), LaggedStart(*[FadeIn(m, shift=RIGHT * 0.3) for m in msgs], lag_ratio=0.3, run_time=1.2))
        self.L(1, LaggedStart(*[m.animate.move_to([2.2, m.get_y(), 0]) for m in msgs], lag_ratio=0.3, run_time=1.6),
               [FadeIn(tm), show(tm, 0, 5)])
        self.L(2, Create(h := hl(VGroup(*tm.lines[2:5]), GREEN)))
        self.L(3, Indicate(msgs, color=GREEN, scale_factor=1.05))
        rule = chip("the datagram is the message: no length prefix needed", GREEN, 20).move_to([0, 2.15, 0])
        self.L(4, FadeOut(h), FadeIn(rule, shift=DOWN * 0.2))


# ---------------------------------------------------------------- truncation
class Truncation(Sec):
    SID = "truncation"

    def body(self):
        t = title("A short buffer truncates")
        scale = 0.1
        whole = Rectangle(width=100 * scale, height=0.6).set_stroke(DIM, 2).set_fill(PANEL, 1)
        lab = T("one datagram: 100 bytes", 20, FG).next_to(whole, UP, buff=0.12)
        kept = Rectangle(width=16 * scale, height=0.6).set_stroke(GREEN, 2).set_fill(GREEN, 0.5)
        kept.align_to(whole, LEFT).set_y(whole.get_y())
        lost = Rectangle(width=84 * scale, height=0.6).set_stroke(RED, 2).set_fill(RED, 0.35)
        lost.next_to(kept, RIGHT, buff=0)
        kl = T("16 copied", 18, GREEN).next_to(kept, DOWN, buff=0.12)
        ll = T("84 discarded", 18, RED).next_to(lost, DOWN, buff=0.12)
        pic = VGroup(lab, whole, kept, lost, kl, ll)
        tm = term(["$ ./dgram   # lines 5-6"] + DG[5:7], 19, head=SHORT)
        rule = chip("size the buffer for the largest message: there is no 'read the rest'", YELLOW, 19)
        fit(VGroup(pic, tm, rule).arrange(DOWN, buff=0.4))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(lab), FadeIn(whole))
        self.L(1, FadeIn(kept), FadeIn(kl))
        self.L(2, FadeIn(tm), show(tm, 0, 2), Create(h := hl(tm.lines[1], YELLOW)))
        self.L(3, FadeIn(lost), FadeIn(ll), show(tm, 2, 3), swap(h, hl(tm.lines[2], RED)))
        self.L(4, FadeOut(h), FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- TCP stream
class Stream(Sec):
    SID = "stream"

    def body(self):
        t = title("TCP: a byte stream has no boundaries")
        w = VGroup(*[chip(s, YELLOW, 18) for s in ("one", "two two", "three three three")]).arrange(RIGHT, buff=0.3)
        wl = T("3 x write()", 18, DIM).next_to(w, UP, buff=0.12)
        glued = T("onetwo twothree three three", 24, FG, mono=True)
        gb = Rectangle(width=glued.width + 0.4, height=0.7).set_stroke(BLUE, 2).set_fill(PANEL, 1).move_to(glued)
        gl = T("1 x read(): 27 bytes", 18, DIM)
        gg = VGroup(gl, VGroup(gb, glued)).arrange(DOWN, buff=0.12)
        tm = term(["$ ./dgram   # line 7"] + DG[7:8], 19, head=SHORT)
        frame = chip("protocols on TCP need framing: length prefix, delimiter, fixed size", PURPLE, 19)
        dns = chip("DNS over TCP: a 2-byte length before each message", BLUE, 19)
        fit(VGroup(VGroup(wl, w), gg, tm, frame, dns).arrange(DOWN, buff=0.32))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(wl), LaggedStart(*[FadeIn(c) for c in w], lag_ratio=0.3, run_time=1.2))
        self.L(1, FadeIn(gl), FadeIn(gb), TransformFromCopyAll(w, glued), FadeIn(tm), show(tm, 0, 2))
        self.L(2, Indicate(glued, color=RED))
        self.L(3, FadeIn(frame, shift=UP * 0.2))
        self.L(4, FadeIn(dns, shift=UP * 0.2))


def TransformFromCopyAll(src_, dst):
    from manim import TransformFromCopy
    return TransformFromCopy(src_, dst, run_time=1.2)


# ---------------------------------------------------------------- refused
class Refused(Sec):
    SID = "refused"

    def body(self):
        t = title("UDP errors arrive late")
        app = box("our socket", 2.6, 0.9, BLUE, size=20, sub="connect(127.0.0.1:9)", subsize=13)
        port = box("port 9", 2.6, 0.9, DIM, size=20, sub="nobody listening", subsize=13)
        VGroup(app, port).arrange(RIGHT, buff=5.0).move_to([0, 1.3, 0])
        go = Line(app.get_right() + UP * 0.2, port.get_left() + UP * 0.2, color=YELLOW, stroke_width=4).add_tip(tip_length=0.18)
        gol = T('send("hello?") returns 6', 18, YELLOW).next_to(go, UP, buff=0.08)
        back = Line(port.get_left() + DOWN * 0.2, app.get_right() + DOWN * 0.2, color=RED, stroke_width=4).add_tip(tip_length=0.18)
        bl = T("ICMP port unreachable", 18, RED).next_to(back, DOWN, buff=0.08)
        tm = term(["$ ./dgram   # lines 8-9"] + DG[8:10], 19, head=SHORT)
        rule = chip("a successful send = handed to the network, never 'delivered'", YELLOW, 19)
        g = VGroup(VGroup(app, port, gol, bl), tm, rule).arrange(DOWN, buff=0.35)
        fit(g)
        go.put_start_and_end_on(app.get_right() + UP * 0.2, port.get_left() + UP * 0.2)
        back.put_start_and_end_on(port.get_left() + DOWN * 0.2, app.get_right() + DOWN * 0.2)
        gol.next_to(go, UP, buff=0.08)
        bl.next_to(back, DOWN, buff=0.08)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(app), FadeIn(port))
        self.L(1, Create(go), FadeIn(gol))
        self.L(2, FadeIn(tm), show(tm, 0, 2))
        self.L(3, Create(back), FadeIn(bl))
        self.L(4, show(tm, 2, 3), Create(hl(tm.lines[2], RED)))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- why DNS uses UDP
class WhyDns(Sec):
    SID = "why_dns"

    def body(self):
        t = title("DNS: one question, one answer")
        cl = box("program", 2.6, 0.9, BLUE, size=21, sub="example.com?", subsize=14)
        rs = box("resolver", 2.6, 0.9, GREEN, size=21, sub="8.8.8.8 port 53", subsize=14)
        VGroup(cl, rs).arrange(RIGHT, buff=5.0).move_to([0, 1.4, 0])
        q = Line(cl.get_right() + UP * 0.2, rs.get_left() + UP * 0.2, color=YELLOW, stroke_width=4).add_tip(tip_length=0.18)
        a = Line(rs.get_left() + DOWN * 0.2, cl.get_right() + DOWN * 0.2, color=GREEN, stroke_width=4).add_tip(tip_length=0.18)
        ql = T("1 datagram: the question", 17, YELLOW).next_to(q, UP, buff=0.08)
        al = T("1 datagram: the addresses", 17, GREEN).next_to(a, DOWN, buff=0.08)
        hs = chip("TCP would first spend a round trip on the handshake", DIM, 19)
        retry = chip("no reply? ask again", BLUE, 19)
        tc = chip("RFC 1035: 512 bytes over UDP; bigger -> TC flag -> retry over TCP", PURPLE, 19)
        edns = chip("EDNS0 (RFC 6891): announce a bigger UDP buffer", DIM, 19)
        fit(VGroup(VGroup(cl, rs, ql, al), hs, retry, tc, edns).arrange(DOWN, buff=0.28))
        q.put_start_and_end_on(cl.get_right() + UP * 0.2, rs.get_left() + UP * 0.2)
        a.put_start_and_end_on(rs.get_left() + DOWN * 0.2, cl.get_right() + DOWN * 0.2)
        ql.next_to(q, UP, buff=0.08)
        al.next_to(a, DOWN, buff=0.08)
        self.add(t)
        self.L(0, FadeIn(cl), FadeIn(rs))
        self.L(1, Create(q), FadeIn(ql), Create(a), FadeIn(al))
        self.L(2, FadeIn(hs, shift=UP * 0.2))
        self.L(3, FadeIn(retry, shift=UP * 0.2))
        self.L(4, FadeIn(tc, shift=UP * 0.2))
        self.L(5, FadeIn(edns, shift=UP * 0.2))


# ---------------------------------------------------------------- header
class Header(Sec):
    SID = "header"

    def body(self):
        t = title("The DNS header: 12 bytes", "RFC 1035, section 4.1.1")
        f = [("ID", YELLOW), ("flags", PURPLE), ("QDCOUNT", BLUE), ("ANCOUNT", BLUE), ("NSCOUNT", BLUE), ("ARCOUNT", BLUE)]
        hdr = VGroup(*[box(s, 2.0, 0.8, c, size=19, sub="2 bytes", subsize=12) for s, c in f]).arrange(RIGHT, buff=0.06)
        bits = VGroup(*[box(s, w, 0.6, PURPLE, size=16) for s, w in (("QR", 0.7), ("opcode", 1.6), ("AA", 0.7), ("TC", 0.7),
                                                                   ("RD", 0.7), ("RA", 0.7), ("Z", 1.2), ("rcode", 1.6))]).arrange(RIGHT, buff=0.04)
        bl = T("flags, bit by bit", 17, DIM)
        bg = VGroup(bl, bits).arrange(DOWN, buff=0.1)
        cnt = T("questions, answers, authority records, additional records", 18, BLUE)
        then = VGroup(*[box(s, 2.8, 0.7, c, size=17) for s, c in (("question", GREEN), ("answer RRs", DIM),
                                                                   ("authority RRs", DIM), ("additional RRs", DIM))]).arrange(RIGHT, buff=0.06)
        fit(VGroup(hdr, bg, cnt, then).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(b) for b in hdr], lag_ratio=0.15, run_time=1.2))
        self.L(1, Indicate(hdr[0], color=YELLOW))
        self.L(2, FadeIn(bl), LaggedStart(*[FadeIn(b) for b in bits], lag_ratio=0.1, run_time=1.2),
               Indicate(VGroup(bits[0], bits[4], bits[5], bits[7]), color=YELLOW))
        self.L(3, FadeIn(cnt), Indicate(hdr[2:], color=BLUE))
        self.L(4, LaggedStart(*[FadeIn(b) for b in then], lag_ratio=0.2, run_time=1.2))


# ---------------------------------------------------------------- the query bytes
QB = hexbytes(Q, "query")
RB = hexbytes(Q, "reply")


class QueryBytes(Sec):
    SID = "query_bytes"

    def body(self):
        t = title("Our query: 29 bytes", "from ./dnsq example.com")
        g = Grid(QB)
        legend = VGroup(*[chip(s, c, 17) for s, c in (("ID", YELLOW), ("flags", PURPLE), ("counts", BLUE),
                                                      ("name", GREEN), ("type, class", RED))]).arrange(RIGHT, buff=0.2)
        lab = T("07 'example' 03 'com' 00", 22, GREEN, mono=True)
        fit(VGroup(g, legend, lab).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(c) for c in g.cells], lag_ratio=0.03, run_time=1.5), FadeIn(g[0][0][0]), FadeIn(g[0][1][0]))
        self.L(1, g.paint(0, 2, YELLOW), FadeIn(legend[0]), g.paint(2, 4, PURPLE), FadeIn(legend[1]))
        self.L(2, g.paint(4, 12, BLUE), FadeIn(legend[2]))
        self.L(3, g.paint(12, 25, GREEN), FadeIn(legend[3]), FadeIn(lab, shift=UP * 0.2))
        self.L(4, g.paint(25, 29, RED), FadeIn(legend[4]))


# ---------------------------------------------------------------- code: build
class CodeBuild(Sec):
    SID = "code_build"

    def body(self):
        t = title("Building the query")
        c = fit(c_(src("dnsq.c", 30, 49), 18, head="demo/dnsq.c, lines 30-49"))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(h := hl(VGroup(*c.lines[2:5]), YELLOW)))
        self.L(2, swap(h, hl(VGroup(*c.lines[6:16]), GREEN)))
        self.L(3, swap(h, hl(VGroup(*c.lines[16:18]), RED)))
        self.L(4, swap(h, hl(c.lines[2], YELLOW)))


# ---------------------------------------------------------------- code: send
class CodeSend(Sec):
    SID = "code_send"

    def body(self):
        t = title("Sending it: one datagram to port 53")
        lines = src("dnsq.c", 90, 90) + src("dnsq.c", 98, 105) + src("dnsq.c", 107, 110) + ["    ..."] + src("dnsq.c", 120, 120)
        c = fit(c_(lines, 18, head="demo/dnsq.c (excerpt)"))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(h := hl(c.lines[8], YELLOW)))
        self.L(1, swap(h, hl(c.lines[0], BLUE)))
        self.L(2, swap(h, VGroup(hl(VGroup(*c.lines[2:4]), PURPLE), hl(c.lines[11], PURPLE))))
        self.L(3, swap(h, hl(c.lines[-1], RED)))


# ---------------------------------------------------------------- the reply bytes
class ReplyBytes(Sec):
    SID = "reply_bytes"

    def body(self):
        t = title("The reply: 61 bytes", "from ./dnsq example.com")
        g = Grid(RB)
        dec = T("TTL 00 00 01 04 = 260 s     address 68 14 17 9a = 104.20.23.154", 20, FG, mono=True)
        fit(VGroup(g, dec).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(c) for c in g.cells], lag_ratio=0.02, run_time=1.5), FadeIn(VGroup(*[r[0] for r in g[0]])))
        self.L(1, g.paint(0, 2, YELLOW), g.paint(2, 4, PURPLE))
        self.L(2, g.paint(4, 12, BLUE))
        self.L(3, g.paint(12, 29, GREEN))
        self.L(4, g.paint(29, 31, YELLOW), Indicate(VGroup(*g.cells[29:31]), color=YELLOW))
        self.L(5, g.paint(31, 35, RED), g.paint(35, 39, PURPLE), g.paint(39, 41, BLUE), g.paint(41, 45, GREEN),
               FadeIn(dec, shift=UP * 0.2))


# ---------------------------------------------------------------- compression
GB = hexbytes(GH, "reply")


class Compression(Sec):
    SID = "compression"

    def body(self):
        t = title("Name compression: pointers", "RFC 1035, section 4.1.4")
        bits = VGroup(T("c0 10  =  11 000000 00010000", 24, FG, mono=True),
                      T("top two bits 11: a pointer;  the other 14 bits: offset 16", 19, YELLOW)).arrange(DOWN, buff=0.12)
        g = Grid(GB, w=0.62, h=0.46, size=17)
        q = VGroup(*[T(s, 18, DIM, mono=True) for s in ("offset 12: 03 www 06 github 03 com 00",
                                                         "offset 16:        06 github 03 com 00")]).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        fit(VGroup(bits, g, q).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1, FadeIn(bits[0]), FadeIn(bits[1]))
        self.L(2, g.paint(32, 34, YELLOW), g.paint(12, 13, GREEN), FadeIn(q[0]))
        self.L(3, g.paint(34, 36, PURPLE), g.paint(44, 46, YELLOW))
        self.L(4, g.paint(16, 17, GREEN), FadeIn(q[1]), Indicate(g.cells[16], color=GREEN))
        self.L(5, g.paint(46, 48, YELLOW), Indicate(VGroup(*g.cells[46:48]), color=YELLOW))


# ---------------------------------------------------------------- decoded
class Decoded(Sec):
    SID = "decoded"

    def body(self):
        t = title("Decoded")
        k = Q.index([l for l in Q if l.startswith("header:")][0])
        tm = term(wrap(["$ ./dnsq example.com   # the decoded part"] + Q[k:], 80), 17, head=SHORT + ", long lines wrapped")
        st = block("strace -x -s 128 -e trace=sendto,recvfrom ./dnsq example.com 2>&1 >/dev/null")
        ttl = chip("strace run, moments later: ...\\x00\\x00\\x01\\x2c... = TTL 300", DIM, 17)
        ge = term(block("getent ahostsv4 example.com")[:2] + ["..."], 17, head=SHORT)
        fit(VGroup(tm, ttl, ge).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 4), Create(h := hl(VGroup(*tm.lines[1:3]), PURPLE)))
        self.L(2, show(tm, 4, len(tm.lines)), swap(h, hl(VGroup(*tm.lines[4:]), GREEN)))
        self.L(3, FadeOut(h), FadeIn(ttl, shift=UP * 0.2))
        self.L(4, FadeIn(ge, shift=UP * 0.2))
        assert "\\x01\\x2c" in st[2]


# ---------------------------------------------------------------- errors
class Errors(Sec):
    SID = "errors"

    def body(self):
        t = title("Names that do not exist")
        k1 = NX.index([l for l in NX if l.startswith("header:")][0])
        k2 = ND.index([l for l in ND if l.startswith("header:")][0])
        a = term(wrap(["$ ./dnsq no-such-name.invalid   # decoded part"] + NX[k1:], 84), 16, head=SHORT + ", long lines wrapped")
        b = term(wrap(["$ ./dnsq no-such-name.example.com   # decoded part"] + ND[k2:], 84), 16, head=SHORT + ", long lines wrapped")
        rule = chip("zero answers is a normal result: check ANCOUNT, not only rcode", YELLOW, 19)
        fit(VGroup(a, b, rule).arrange(DOWN, buff=0.25))
        reveal(a, 0)
        reveal(b, 0)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a), show(a, 0, 1))
        self.L(2, show(a, 1, len(a.lines)), Create(h := hl(a.lines[1], RED)))
        self.L(3, FadeIn(b), show(b, 0, len(b.lines)), swap(h, VGroup(hl(b.lines[1], YELLOW), hl(b.lines[2], YELLOW))))
        self.L(4, FadeOut(h), FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- strace
class Strace(Sec):
    SID = "strace"

    def body(self):
        t = title("The same bytes at the system call boundary")
        st = block("strace -x -s 128 -e trace=sendto,recvfrom ./dnsq example.com 2>&1 >/dev/null")
        tm = term(wrap(st, 72), 16, head=ENV + "  # long lines wrapped")
        layers = VGroup(box("IPv4 header", 2.6, 0.6, DIM, size=16, sub="20 bytes", subsize=12),
                        box("UDP header", 2.6, 0.6, BLUE, size=16, sub="8 bytes", subsize=12),
                        box("DNS message", 3.6, 0.6, GREEN, size=16, sub="29 bytes: what sendto got", subsize=12)).arrange(RIGHT, buff=0.05)
        lt = T("what the kernel puts on the wire (plus the link layer)", 16, DIM)
        lg = VGroup(lt, layers).arrange(DOWN, buff=0.1)
        fit(VGroup(tm, lg).arrange(DOWN, buff=0.3))
        n_send = len(wrap(st[:2], 72))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, len(tm.lines)))
        self.L(2, Create(h := hl(VGroup(*tm.lines[1:n_send]), YELLOW)))
        self.L(3, swap(h, hl(VGroup(*tm.lines[n_send:len(tm.lines) - 1]), GREEN)))
        self.L(4, FadeOut(h), FadeIn(lg, shift=UP * 0.2))


# ---------------------------------------------------------------- libc
class Libc(Sec):
    SID = "libc"

    def body(self):
        t = title("What getaddrinfo does", "strace of getent ahostsv4 example.com")
        lb = block("strace -f -e trace=socket,connect,sendto,sendmmsg,recvfrom getent ahostsv4 example.com 2>&1 >/dev/null | grep -v '^+++'")
        sel = [lb[3], lb[4], lb[7], lb[8], lb[9], lb[10], lb[12], lb[14]]
        sel = [l if len(l) <= 96 else l[:93] + "..." for l in sel]
        tm = term(["$ strace -f -e trace=... getent ahostsv4 example.com"] + sel, 15,
                  head=ENV + "  # shortened: lines left out, long lines cut")
        fit(tm, top=2.15)
        reveal(tm, 0)
        spoof = chip("RFC 5452: random ID and random source port", YELLOW, 18)
        spoof.next_to(tm, DOWN, buff=0.2)
        if spoof.get_bottom()[1] < BOT:
            spoof.shift(UP * (BOT - spoof.get_bottom()[1]))
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 3), Create(h := hl(VGroup(*tm.lines[1:3]), DIM)))
        self.L(2, show(tm, 3, 6), swap(h, hl(VGroup(*tm.lines[3:6]), BLUE)))
        self.L(3, show(tm, 6, 7), swap(h, hl(tm.lines[5], YELLOW)))
        self.L(4, FadeOut(h), FadeIn(spoof, shift=UP * 0.2))
        self.L(5, show(tm, 7, 9), Create(hl(VGroup(*tm.lines[7:9]), PURPLE)))


# ---------------------------------------------------------------- wireshark
class Wireshark(Sec):
    SID = "wireshark"

    def body(self):
        t = title("On the wire: tcpdump and Wireshark", "not run here: capturing needs root")
        c = code(src("capture.sh", 1, 9), 18, head="demo/capture.sh (a recipe; not run on the VPS)", language="bash")
        layers = VGroup(box("Ethernet", 2.4, 0.7, DIM, size=18), box("IPv4", 2.0, 0.7, DIM, size=18, sub="20 B", subsize=12),
                        box("UDP", 2.4, 0.7, BLUE, size=18, sub="ports, length, sum", subsize=12),
                        box("DNS", 3.4, 0.7, GREEN, size=18, sub="our 29 bytes", subsize=12)).arrange(RIGHT, buff=0.05)
        same = chip("the DNS bytes match our dump: ID, flags, labels, c0 0c", GREEN, 18)
        fit(VGroup(c, layers, same).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(h := hl(c.lines[4], YELLOW)))
        self.L(2, swap(h, hl(c.lines[6], YELLOW)), LaggedStart(*[FadeIn(b) for b in layers], lag_ratio=0.2, run_time=1.2))
        self.L(3, FadeOut(h), FadeIn(same, shift=UP * 0.2))
        self.L(4, Indicate(layers[2], color=BLUE))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common UDP mistakes")
        items = ["1. a successful send is not delivery: timeouts and retries",
                 "2. a buffer smaller than the datagram: the rest is dropped",
                 "3. accepting any reply: check the source and the ID",
                 "4. lost, duplicated, reordered: requests must be repeatable",
                 "5. datagrams above the path MTU: fragments, all or nothing"]
        rows = VGroup(*[T(s, 24) for s in items]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k, r in enumerate(rows):
            self.L(k + 1, FadeIn(r, shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("UDP: 8 bytes on IP: ports, length, checksum; no reliability", BLUE),
                 ("one recv = one datagram; short buffer truncates; TCP has no boundaries", PURPLE),
                 ("errors (port unreachable) arrive on a later call", RED),
                 ("DNS: 12-byte header, labels, c0 xx pointers, one datagram each way", GREEN),
                 ("real resolvers randomise ID and source port", YELLOW)]
        rows = VGroup(*[chip(s, c, 20) for s, c in items]).arrange(DOWN, buff=0.22)
        nxt = chip("next: net06, IP routing, ARP and the MTU", GREEN, 21)
        fit(VGroup(rows, nxt).arrange(DOWN, buff=0.35))
        self.add(t)
        for k, r in enumerate(rows):
            self.L(k, FadeIn(r, shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
