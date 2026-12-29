"""net01 scenes. Terminal text is copied from demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3, all on loopback); the '$' command lines are the ones run.sh
runs. Code panels are excerpts from the demo files, simplified where the head says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def recap(self, items, nxt, first=1, gap=0):
    """Title, one box per sentence from `first`, `gap` quiet sentences, then the pointer."""
    t = title("What to remember")
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.25)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.4))
    self.add(t)
    for i in range(first):
        self.L(i)
    for i, b in enumerate(g):
        self.L(first + i, up(b))
    for i in range(gap):
        self.L(first + len(g) + i)
    self.L(first + len(g) + gap, up(n))


def c_(lines, name, size=23, note="excerpt, simplified"):
    return code(lines, size, head=f"demo/{name} ({note})", language="c")


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  01", 20, BLUE, weight="BOLD")
        big = T("How two programs talk", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("client", 3.2, 1.2, BLUE, 28), box("server", 3.2, 1.2, GREEN, 28), buff=4.0)
        q = T("?", 48, YELLOW, weight="BOLD")
        n = chip("just a handful of function calls", GREEN, 24)
        fit(stack(kick, big, bar, r, n, buff=0.55), top=3.3)
        a = arrow(r[0], r[1], how="right")
        q.next_to(a, UP, buff=0.05)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, GrowFromEdge(bar, LEFT), FadeIn(r))
        self.L(2, FadeIn(q))
        self.L(3)
        self.L(4)
        self.L(5, up(n))
        self.L(6, FadeOut(q), GrowArrow(a))
        self.L(7)


class Building(Sec):
    SID = "building"

    def body(self):
        t = title("Finding the right door")
        b = box("one machine", 5.4, 3.6, BLUE, 24)
        doors = VGroup(*[box(p, 1.4, 1.1, c, 22) for p, c in (("80", DIM), ("443", DIM), ("5555", GREEN))]).arrange(RIGHT, buff=0.25)
        left = stack(chip("IP address: which machine", BLUE, 24), chip("port: which program", GREEN, 24), buff=0.8)
        fit(row(left, b, buff=1.2))
        b[1].move_to([b.get_x(), b.get_top()[1] - 0.5, 0])
        doors.move_to([b.get_x(), b.get_y() - 0.4, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b[0]))
        self.L(2, Indicate(b[0], color=BLUE))
        self.L(3, FadeIn(doors))
        self.L(4)
        self.L(5, up(left[0]), FadeIn(b[1]))
        self.L(6, up(left[1]))
        self.L(7, LaggedStart(*[Indicate(d) for d in doors], lag_ratio=0.5, run_time=2))
        self.L(8, Create(hl(doors[2], YELLOW)))


class Home(Sec):
    SID = "home"

    def body(self):
        t = title("Talking to yourself: loopback")
        b = box("this machine", 10.0, 3.0, DIM, 24)
        ip = T("127.0.0.1", 44, YELLOW, mono=True, weight="BOLD")
        fit(stack(ip, b, buff=0.45))
        b[1].move_to([0, b.get_top()[1] - 0.4, 0])
        cl = box("client", 2.8, 1.1, BLUE, 26).move_to([-2.9, b.get_y() - 0.3, 0])
        sv = box("server", 2.8, 1.1, GREEN, 26, sub="port 5555", subsize=19).move_to([2.9, b.get_y() - 0.3, 0])
        a = arrow(cl, sv, YELLOW, how="right")
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1)
        self.L(2, Write(ip, run_time=1))
        self.L(3)
        self.L(4, Indicate(b[0], color=YELLOW))
        self.L(5)
        self.L(6, FadeIn(cl))
        self.L(7, FadeIn(sv), GrowArrow(a))


class Promise(Sec):
    SID = "promise"

    def body(self):
        t = title("The network is messy, TCP is not")
        sent = cells([1, 2, 3, 4], 1.0, 0.8, BLUE, 28)
        wire = cells([2, " ", 1, 4], 1.0, 0.8, RED, 28)
        got = cells([1, 2, 3, 4], 1.0, 0.8, GREEN, 28)
        tcp = box("TCP, in the kernel", 5.6, 0.8, YELLOW, 24)
        g = fit(stack(row(T("sent", 22, DIM), sent), row(T("on the way", 22, DIM), wire), tcp,
                      row(T("we read", 22, DIM), got), buff=0.5))
        for r in (g[0], g[1], g[3]):
            r[1].set_x(0)
            r[0].next_to(r[1], LEFT, buff=0.5)
        resend = chip("send 3 again", YELLOW, 20).next_to(wire, RIGHT, buff=0.4)
        order = chip("back in line", YELLOW, 20).next_to(got, RIGHT, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(g[0]))
        self.L(1, FadeIn(g[1]))
        self.L(2)
        self.L(3, up(tcp))
        self.L(4)
        self.L(5, FadeIn(resend))
        self.L(6, FadeIn(order))
        self.L(7, FadeIn(g[3]))
        self.L(8)


class Phone(Sec):
    SID = "phone"

    def body(self):
        t = title("Setting up a phone line")
        srv = [("socket", "get a phone"), ("bind", "give it a number"), ("listen", "ringer on"), ("accept", "pick up")]
        s = stack(*[box(a, 4.4, 0.8, GREEN, 23, sub=b, subsize=17) for a, b in srv], buff=0.18)
        c = stack(box("socket", 4.4, 0.8, BLUE, 23, sub="get a phone", subsize=17),
                  box("connect", 4.4, 0.8, BLUE, 23, sub="dial", subsize=17), buff=0.18)
        hs, hc = T("server", 24, GREEN, weight="BOLD"), T("client", 24, BLUE, weight="BOLD")
        rw = box("read  and  write", 11.6, 0.65, YELLOW, 23)
        c.move_to([3.6, 0, 0])
        s.move_to([-3.6, 0, 0])
        c.align_to(s, DOWN)
        rw.next_to(VGroup(s, c), DOWN, buff=0.25).set_x(0)
        hs.next_to(s, UP, buff=0.18)
        hc.move_to([3.6, hs.get_y(), 0])
        fit(VGroup(s, c, hs, hc, rw), top=2.75)
        a = arrow(c[1], s[3], YELLOW, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(hs))
        for i in range(4):
            self.L(2 + i, up(s[i]))
        self.L(6, FadeIn(hc), up(c[0]))
        self.L(7, up(c[1]), GrowArrow(a))
        self.L(8, up(rw))
        self.L(9)


SRV_A = ["int lfd = socket(AF_INET, SOCK_STREAM, 0);",
         "struct sockaddr_in addr = {0};",
         "addr.sin_family = AF_INET;",
         "addr.sin_port = htons(port);",
         "addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);",
         "bind(lfd, (struct sockaddr *)&addr, sizeof addr);"]


class ServerA(Sec):
    SID = "server_a"

    def body(self):
        t = title("The server: a phone with a number")
        c = c_(SRV_A, "echo_server.c", 24)
        s = row(chip("socket: 3", GREEN, 26), chip("127.0.0.1, port 5555", YELLOW, 26), buff=1.6)
        fit(stack(c, s, buff=0.8))
        a = arrow(s[0], s[1], how="right")
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], GREEN)))
        self.L(2, up(s[0]))
        self.L(3)
        self.L(4, Transform(h, hl(VGroup(*c.lines[1:5]))), up(s[1]))
        self.L(5, Transform(h, hl(c.lines[5], BLUE)), GrowArrow(a))
        self.L(6)


class ByteOrder(Sec):
    SID = "byteorder"

    def body(self):
        t = title("Which byte comes first?")
        l = c_(["addr.sin_port = htons(port);"], "echo_server.c", 26, "excerpt")
        cap = T("port 5555, as two bytes", 24, DIM)
        m = stack(T("in this machine", 22, YELLOW), cells(["b3", "15"], 1.5, 1.0, YELLOW, 32), buff=0.2)
        n = stack(T("on the network", 22, GREEN), cells(["15", "b3"], 1.5, 1.0, GREEN, 32), buff=0.2)
        mem = row(m, n, buff=3.0)
        w = chip("forgotten: no error, just the wrong port", RED, 24)
        fit(stack(l, cap, mem, w, buff=0.42))
        a = arrow(m[1], n[1], how="right")
        lab = T("htons", 22, FG, mono=True).next_to(a, UP, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(l))
        self.L(1)
        self.L(2, FadeIn(cap))
        self.L(3, FadeIn(m))
        self.L(4, FadeIn(n))
        self.L(5, GrowArrow(a), FadeIn(lab))
        self.L(6)
        self.L(7, up(w))
        self.L(8)


SRV_B = ["listen(lfd, 16);",
         "for (int i = 0; i < clients; ++i) {",
         "    int cfd = accept(lfd, ...);",
         "    /* talk to this client */",
         "}"]


class ServerB(Sec):
    SID = "server_b"

    def body(self):
        t = title("Waiting for a call")
        c = c_(SRV_B, "echo_server.c", 26)
        s = row(chip("lfd: 3", GREEN, 28), chip("cfd: 4", PURPLE, 28), buff=1.6)
        fit(stack(c, s, buff=0.8))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], GREEN)))
        self.L(2, Transform(h, hl(VGroup(*c.lines[1:5]))))
        self.L(3, Transform(h, hl(c.lines[2], BLUE)))
        self.L(4)
        self.L(5)
        self.L(6, Indicate(c.lines[2]))
        self.L(7, up(s[0]), up(s[1]))
        self.L(8)


class TwoSockets(Sec):
    SID = "two_sockets"

    def body(self):
        t = title("The desk and the rooms")
        g = stack(*[box("client", 2.0, 0.75, BLUE, 21) for _ in range(3)], buff=0.5)
        d = box("front desk", 3.4, 1.4, GREEN, 26, sub="listening socket", subsize=18)
        r = stack(*[box("room", 2.8, 0.95, PURPLE, 22, sub="its own socket", subsize=17) for _ in range(3)], buff=0.35)
        fit(row(g, d, r, buff=1.7))
        a1 = VGroup(*[arrow(x, d, how="right") for x in g])
        a2 = VGroup(*[arrow(d, x, PURPLE, how="right") for x in r])
        self.add(t)
        self.L(0, FadeIn(d[0]), FadeIn(d[1][0]))
        self.L(1, FadeIn(g), LaggedStart(*[GrowArrow(a) for a in a1], lag_ratio=0.2, run_time=1.2))
        self.L(2)
        self.L(3, FadeIn(d[1][1]))
        self.L(4)
        self.L(5, LaggedStart(*[FadeIn(x) for x in r], lag_ratio=0.3, run_time=1.4), FadeIn(a2))
        self.L(6, Indicate(r, color=PURPLE))
        self.L(7)
        self.L(8, [r[0].animate.set_opacity(0.2), a2[0].animate.set_opacity(0.2)], Indicate(d, color=GREEN))
        self.L(9)


ECHO = ["while ((n = read(cfd, buf, sizeof buf)) > 0) {",
        "    write(cfd, buf, n);",
        "}",
        "close(cfd);"]


class Echo(Sec):
    SID = "echo"

    def body(self):
        t = title("Say it back")
        c = c_(ECHO, "echo_server.c", 25)
        r = row(box("client", 2.8, 1.1, BLUE, 26), box("server", 2.8, 1.1, GREEN, 26), buff=4.2)
        fit(stack(c, r, buff=1.0))
        x = [r[0].get_right()[0] + 0.15, r[1].get_left()[0] - 0.15]
        y = r.get_y()
        a = Line([x[0], y + 0.25, 0], [x[1], y + 0.25, 0], color=BLUE, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        b = Line([x[1], y - 0.25, 0], [x[0], y - 0.25, 0], color=GREEN, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        la = T("hello", 22, BLUE).next_to(a, UP, buff=0.1)
        lb = T("hello", 22, GREEN).next_to(b, DOWN, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, [Create(a), FadeIn(la)], [Create(b), FadeIn(lb)])
        self.L(2, FadeIn(c), Create(h := hl(VGroup(*c.lines[0:2]))))
        self.L(3, Transform(h, hl(c.lines[0], BLUE)))
        self.L(4, Transform(h, hl(VGroup(*c.lines[0:3]))))
        self.L(5, Transform(h, hl(c.lines[0], RED)))
        self.L(6)
        self.L(7, Transform(h, hl(c.lines[3], GREEN)))


CLI = ["int fd = socket(AF_INET, SOCK_STREAM, 0);",
       "addr.sin_port = htons(port);",
       "inet_pton(AF_INET, \"127.0.0.1\", &addr.sin_addr);",
       "connect(fd, (struct sockaddr *)&addr, sizeof addr);"]


class Client(Sec):
    SID = "client"

    def body(self):
        t = title("The client dials")
        c = c_(CLI, "echo_client.c", 24)
        s = row(box("client", 3.6, 1.2, BLUE, 25, sub="port: any free one", subsize=18),
                box("server", 3.6, 1.2, GREEN, 25, sub="port 5555", subsize=18), buff=3.4)
        fit(stack(c, s, buff=0.9))
        a = arrow(s[0], s[1], YELLOW, how="right")
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], BLUE)))
        self.L(2, Transform(h, hl(VGroup(*c.lines[1:3]))))
        self.L(3, Transform(h, hl(c.lines[3], GREEN)))
        self.L(4, [FadeIn(s[0][0]), FadeIn(s[0][1][0]), FadeIn(s[1])], GrowArrow(a))
        self.L(5, Indicate(s[0][0], color=RED))
        self.L(6)
        self.L(7, FadeIn(s[0][1][1]))
        self.L(8, Indicate(s[1], color=GREEN))


RUN = ["$ ./echo_server 5555 2 &",
       "server: listening on 127.0.0.1:5555 (fd 3)",
       "$ ./echo_client 5555 \"hello, \" \"socket\"",
       "client: connected from 127.0.0.1:48470",
       "server: accepted 127.0.0.1:48470 as fd 4",
       "server: read 13 bytes",
       "client: got 13 bytes: \"hello, socket\""]


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("The first conversation")
        p = fit(term(RUN, 25, head=SHORT))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, Create(h := hl(p.lines[1][-5:], GREEN)))
        self.L(3, FadeOut(h), show(p, 2))
        self.L(4, show(p, 3), Create(h1 := hl(p.lines[3][-5:])))
        self.L(5, show(p, 4), Create(h2 := hl(p.lines[4][-10:-5])))
        self.L(6, [FadeOut(h1), Transform(h2, hl(p.lines[4][-3:], PURPLE))])
        self.L(7, FadeOut(h2), show(p, 5, 7))
        self.L(8, Create(hl(p.lines[6], GREEN)))
        self.L(9)


STREAM = ["$ ./echo_client 5558 \"one \" \"two \" \"three\"",
          "server: read 13 bytes",
          "client: got 13 bytes: \"one two three\""]


class Stream(Sec):
    SID = "stream"

    def body(self):
        t = title("Three writes, how many reads?")
        w = row(*[box(f"write \"{s}\"", 3.2, 0.9, c, 23) for s, c in (("one ", BLUE), ("two ", GREEN), ("three", PURPLE))], buff=0.4)
        q = T("how many reads?", 28, YELLOW)
        p = term(STREAM, 25, head=SHORT)
        fit(stack(w, q, p, buff=0.6))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p), show(p, 0))
        self.L(2, LaggedStart(*[up(x) for x in w], lag_ratio=0.6, run_time=2))
        self.L(3)
        self.L(4, up(q))
        self.L(5, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(6)
        self.L(7, show(p, 2), Transform(h, hl(p.lines[2], GREEN)))
        self.L(8)


class Water(Sec):
    SID = "water"

    def body(self):
        t = title("A pipe, not a mailbox")
        parts = [("one ", BLUE), ("two ", GREEN), ("three", PURPLE)]
        top = row(*[cells(list(s), 0.7, 0.8, c, 26) for s, c in parts], buff=0.7)
        pipe = box("TCP", 11.0, 0.8, YELLOW, 26)
        out = cells(list("one two three"), 0.7, 0.8, FG, 26)
        sips = row(*[cells(list(s), 0.7, 0.8, FG, 26) for s in ("on", "e two t", "hree")], buff=0.7)
        n = chip("one write is not one read", RED, 25)
        fit(stack(top, pipe, out, n, buff=0.6))
        sips.move_to(out)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(pipe))
        self.L(3, LaggedStart(*[FadeIn(x) for x in top], lag_ratio=0.6, run_time=2))
        self.L(4, FadeIn(out))
        self.L(5)
        self.L(6)
        self.L(7, [FadeOut(out), FadeIn(sips)])
        self.L(8, up(n))


class Framing(Sec):
    SID = "framing"

    def body(self):
        t = title("Mark the borders yourself")
        a = row(cells([5], 0.8, 0.9, YELLOW, 28), cells(list("hello"), 0.8, 0.9, BLUE, 28),
                cells([3], 0.8, 0.9, YELLOW, 28), cells(list("you"), 0.8, 0.9, GREEN, 28), buff=0)
        b = row(cells(list("hello"), 0.8, 0.9, BLUE, 28), cells(["\\n"], 0.8, 0.9, YELLOW, 28),
                cells(list("you"), 0.8, 0.9, GREEN, 28), cells(["\\n"], 0.8, 0.9, YELLOW, 28), buff=0)
        g = fit(stack(T("say the length first", 25, YELLOW), a, T("or end with a special sign", 25, YELLOW), b, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g[0]))
        self.L(3, FadeIn(a))
        self.L(4, FadeIn(g[2]), FadeIn(b))
        self.L(5, [Create(h1 := hl(b[0], FG)), Create(h2 := hl(b[2], FG))])
        self.L(6, [FadeOut(h1), FadeOut(h2)])
        self.L(7)
        self.L(8)


class Errors(Sec):
    SID = "errors"

    def body(self):
        t = title("Two messages you will meet")
        a = term(["$ ./echo_client 5559 \"nobody home\"", "connect: Connection refused"], 26, head=ENV)
        b = term(["$ ./echo_server 5560 1", "bind: Address already in use"], 26, head=ENV)
        fit(stack(a, b, buff=0.7, aligned_edge=LEFT))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, show(a, 1), Create(hl(a.lines[1], RED)))
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5, show(b, 1), Create(hl(b.lines[1], RED)))
        self.L(6)
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, (("address: the machine   ·   port: the program", BLUE),
                     ("socket, bind, listen, accept   ·   socket, connect", GREEN),
                     ("accept: a new socket for every client", PURPLE),
                     ("TCP is a pipe: mark your own borders", YELLOW)),
              "Next: net 02, inside a TCP connection", gap=1)
