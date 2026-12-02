"""net01 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, kernel 6.8, gcc 13.3, strace 6.8, iproute2 ss), all on
loopback. Long strace lines are wrapped by hand (panel heads say so); tab
characters in /proc output are shown as spaces."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedLine, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box,
    cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3)"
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


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  01", 20, BLUE, weight="BOLD")
        big = T("Networking from a programmer's view", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        syscalls = chip("not cables and routers: system calls", DIM, 22)
        topics = VGroup(*[chip(s, YELLOW, 20) for s in ("layers", "IP addresses and ports", "what TCP gives you")])
        topics.arrange(RIGHT, buff=0.3)
        api = chip("socket · bind · listen · accept · connect · read / write · close", GREEN, 22)
        demo = chip("a TCP echo server and client in C  ·  ss  ·  strace  ·  errors on purpose", PURPLE, 20)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  loopback only  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, syscalls, topics, api, demo, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.4)], GrowFromEdge(bar, LEFT, run_time=0.6))
        self.L(1, FadeIn(syscalls, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.4))
        self.L(3, FadeIn(api, shift=UP * 0.2))
        self.L(4, FadeIn(demo, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- layers
class Layers(Sec):
    SID = "layers"

    def body(self):
        t = title("Layers")
        self.add(t)
        spec = [("application", GREEN, "HTTP, DNS, SSH, our echo protocol"),
                ("transport", BLUE, "TCP or UDP: to one program, by port"),
                ("network", YELLOW, "IP: host to host, by address; may lose or reorder"),
                ("link", PURPLE, "Ethernet, Wi-Fi: frames on one network")]
        lay = VGroup(*[box(n, 6.4, 0.95, c, 24, sub=s, subsize=17) for n, c, s in spec])
        lay.arrange(DOWN, buff=0.35)
        enc = VGroup(box("Ethernet hdr", 2.2, 0.6, PURPLE, 18), box("IP hdr", 1.6, 0.6, YELLOW, 18),
                     box("TCP hdr", 1.7, 0.6, BLUE, 18), box("data: \"hello\"", 2.4, 0.6, GREEN, 18)).arrange(RIGHT, buff=0)
        enc_cap = T("on the wire: each layer adds its header", 18, DIM)
        encg = VGroup(enc_cap, enc).arrange(DOWN, buff=0.12)
        allg = VGroup(lay, encg).arrange(DOWN, buff=0.4)
        fit(allg, t)
        api_y = (lay[0].get_bottom()[1] + lay[1].get_top()[1]) / 2
        api_line = DashedLine([lay.get_left()[0] - 0.4, api_y, 0], [lay.get_right()[0] + 0.4, api_y, 0], color=RED)
        api_lab = T("sockets API", 20, RED).next_to(api_line, RIGHT, buff=0.15)
        if api_lab.get_right()[0] > 6.9:
            api_lab.next_to(api_line, LEFT, buff=0.15)
        kern = T("kernel", 18, DIM).next_to(lay[1:], LEFT, buff=0.3)
        self.L(0, Indicate(t, color=BLUE))
        self.L(1, FadeIn(lay[3], shift=UP * 0.2))
        self.L(2, FadeIn(lay[2], shift=UP * 0.2))
        self.L(3, FadeIn(lay[1], shift=UP * 0.2))
        self.L(4, FadeIn(lay[0], shift=UP * 0.2))
        self.L(5, FadeIn(encg, shift=UP * 0.2))
        self.L(6, Create(api_line), FadeIn(api_lab), FadeIn(kern))


# ---------------------------------------------------------------- addresses and ports
class Addresses(Sec):
    SID = "addresses"

    def body(self):
        t = title("Addresses and ports")
        self.add(t)
        cl = box("client host", 3.8, 1.2, BLUE, 24, sub="IP 127.0.0.1")
        sv = box("server host", 3.8, 1.2, GREEN, 24, sub="IP 127.0.0.1")
        hosts = VGroup(cl, sv).arrange(RIGHT, buff=4.0)
        cp = chip("port 57718", BLUE, 20).next_to(cl, DOWN, buff=0.15)
        sp = chip("port 5555", GREEN, 20).next_to(sv, DOWN, buff=0.15)
        lo = chip("127.0.0.1 = loopback: traffic never leaves the machine", YELLOW, 20)
        tup = chip("connection = (src addr, src port, dst addr, dst port)", PURPLE, 20)
        many = chip("one server port, many clients: every 4-tuple differs", BLUE, 20)
        priv = chip("ports < 1024 are privileged: ip_unprivileged_port_start = 1024", RED, 20)
        top = VGroup(hosts, cp, sp)
        allg = VGroup(top, lo, tup, many, priv).arrange(DOWN, buff=0.3)
        fit(allg, t)
        link = arrow(cl, sv, DIM, how="right")
        self.L(0, FadeIn(cl), FadeIn(sv), GrowArrow(link))
        self.L(1, FadeIn(cp, shift=UP * 0.2), FadeIn(sp, shift=UP * 0.2))
        self.L(2, FadeIn(lo, shift=UP * 0.2))
        self.L(3, FadeIn(tup, shift=UP * 0.2))
        self.L(4, FadeIn(many, shift=UP * 0.2))
        self.L(5, FadeIn(priv, shift=UP * 0.2))


# ---------------------------------------------------------------- TCP vs UDP
class TcpUdp(Sec):
    SID = "tcp_udp"

    def body(self):
        t = title("TCP and UDP")
        self.add(t)
        th = box("TCP", 5.6, 0.8, BLUE, 28)
        uh = box("UDP", 5.6, 0.8, PURPLE, 28)
        tb = rows([(BLUE, "a connection"), (BLUE, "reliable, ordered byte stream"),
                   (BLUE, "lost packets resent, duplicates dropped")], 22, 0.2)
        ub = rows([(PURPLE, "single datagrams"), (PURPLE, "may be lost or reordered"),
                   (PURPLE, "message boundaries kept")], 22, 0.2)
        tc = VGroup(th, tb).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        uc = VGroup(uh, ub).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        cols = VGroup(tc, uc).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        cost = chip("TCP's price: a handshake before the first byte, buffering, retransmission", YELLOW, 20)
        plan = chip("today: TCP  ·  net02: TCP in depth  ·  net03: UDP and DNS", DIM, 20)
        allg = VGroup(cols, cost, plan).arrange(DOWN, buff=0.45)
        fit(allg, t, buff=0.5)
        self.L(0, FadeIn(th), FadeIn(uh))
        self.L(1, FadeIn(tb, shift=RIGHT * 0.2))
        self.L(2, FadeIn(ub, shift=RIGHT * 0.2))
        self.L(3, FadeIn(cost, shift=UP * 0.2))
        self.L(4, FadeIn(plan, shift=UP * 0.2))


# ---------------------------------------------------------------- the API
class Api(Sec):
    SID = "api"

    def body(self):
        t = title("The sockets API")
        self.add(t)
        W, H, GAP = 4.2, 0.62, 0.22

        def b(label, col):
            return box(label, W, H, col, 22)

        srv = [b("socket()  ->  fd 3", GREEN), b("bind(127.0.0.1:5555)", GREEN), b("listen(16)", GREEN),
               b("accept()  ->  fd 4", GREEN), b("read() / write()", YELLOW), b("close()", DIM)]
        cli = {0: b("socket()  ->  fd 3", BLUE), 3: b("connect(127.0.0.1:5555)", BLUE),
               4: b("read() / write()", YELLOW), 5: b("close()", DIM)}
        hs = T("server", 24, GREEN, weight="BOLD")
        hc = T("client", 24, BLUE, weight="BOLD")
        g = VGroup(hs, hc)
        for i, m in enumerate(srv):
            m.move_to([-3.6, -i * (H + GAP), 0])
            g.add(m)
        for i, m in cli.items():
            m.move_to([3.6, -i * (H + GAP), 0])
            g.add(m)
        hs.next_to(srv[0], UP, buff=0.25)
        hc.move_to([3.6, hs.get_y(), 0])
        fit(g, t, buff=0.4)
        hand = arrow(cli[3], srv[3], RED, how="right")
        hlab = T("TCP handshake (kernel)", 18, RED).next_to(hand, UP, buff=0.08)
        self.L(0, FadeIn(hs), FadeIn(srv[0], shift=UP * 0.2))
        self.L(1, FadeIn(srv[1], shift=UP * 0.2))
        self.L(2, FadeIn(srv[2], shift=UP * 0.2))
        self.L(3, FadeIn(srv[3], shift=UP * 0.2))
        self.L(4, FadeIn(hc), FadeIn(cli[0]), FadeIn(cli[3]), [GrowArrow(hand), FadeIn(hlab)])
        self.L(5, FadeIn(srv[4]), FadeIn(cli[4]))
        self.L(6, FadeIn(srv[5]), FadeIn(cli[5]))


# ---------------------------------------------------------------- server, part 1
SRV_A = ["int lfd = socket(AF_INET, SOCK_STREAM, 0);      // 1. an endpoint: IPv4, TCP",
         "if (lfd < 0) { perror(\"socket\"); return 1; }",
         "int one = 1;",
         "setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);",
         " ",
         "struct sockaddr_in addr = {0};",
         "addr.sin_family = AF_INET;",
         "addr.sin_port = htons(port);                    // network byte order",
         "addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);  // 127.0.0.1 only",
         "if (bind(lfd, (struct sockaddr *)&addr, sizeof addr) < 0) {   // 2. a name",
         "    perror(\"bind\");",
         "    return 1;",
         "}"]


class ServerA(Sec):
    SID = "server_a"

    def body(self):
        t = title("The server, part 1: socket and bind")
        c = code(SRV_A, 21, head="demo/echo_server.c (excerpt)", language="c")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]), PURPLE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:9]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[7:9]), YELLOW)))
        self.L(5, swap(b, hl(c.lines[9], BLUE)))


# ---------------------------------------------------------------- byte order
BYTES = ["$ ./byteorder",
         "5555 = 0x15b3",
         "port in memory (host order): b3 15",
         "htons(5555) in memory:       15 b3",
         "inet_pton(\"127.0.0.1\"):      7f 00 00 01",
         "ntohs(htons(5555)) = 5555"]


class ByteOrder(Sec):
    SID = "byteorder"

    def body(self):
        t = title("Network byte order")
        r = term(BYTES, 24, head="demo/byteorder.c  (small VPS, x86-64)")
        be = chip("big endian: most significant byte first, at the lowest address", BLUE, 20)
        host = VGroup(T("x86 memory, 5555", 20, DIM), cells(["b3", "15"], 1.1, 0.7, YELLOW, 24)).arrange(DOWN, buff=0.12)
        net = VGroup(T("htons(5555)", 20, DIM), cells(["15", "b3"], 1.1, 0.7, GREEN, 24)).arrange(DOWN, buff=0.12)
        mem = VGroup(host, net).arrange(RIGHT, buff=1.6)
        bad = chip("forgot htons on x86: the server listens on 0xb315 = 45845", RED, 20)
        allg = VGroup(be, r, mem, bad).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(r, 2)
        self.add(t)
        self.L(0, FadeIn(be, shift=UP * 0.2), FadeIn(r))
        b = hl(r.lines[2], YELLOW)
        self.L(1, show(r, 2, 3), Create(b), FadeIn(host, shift=UP * 0.2))
        self.L(2, [show(r, 3, 4), swap(b, hl(r.lines[3], GREEN))], FadeIn(net, shift=UP * 0.2))
        self.L(3, [show(r, 4, 5), swap(b, hl(r.lines[4], BLUE))])
        self.L(4, [show(r, 5, 6), swap(b, hl(r.lines[5], PURPLE))])
        self.L(5, FadeIn(bad, shift=UP * 0.2))


# ---------------------------------------------------------------- server, part 2
SRV_B = ["if (listen(lfd, 16) < 0) { perror(\"listen\"); return 1; }      // 3. passive",
         "printf(\"server: listening on 127.0.0.1:%d (fd %d)\\n\", port, lfd);",
         "for (int i = 0; i < clients; ++i) {",
         "    struct sockaddr_in peer;",
         "    socklen_t len = sizeof peer;",
         "    int cfd = accept(lfd, (struct sockaddr *)&peer, &len);     // 4. a connection",
         "    if (cfd < 0) { perror(\"accept\"); continue; }",
         "    char ip[INET_ADDRSTRLEN];",
         "    inet_ntop(AF_INET, &peer.sin_addr, ip, sizeof ip);",
         "    printf(\"server: accepted %s:%d as fd %d\\n\", ip, ntohs(peer.sin_port), cfd);",
         "    char buf[4096];",
         "    ssize_t n;",
         "    while ((n = read(cfd, buf, sizeof buf)) > 0) {",
         "        printf(\"server: read %zd bytes\\n\", n);",
         "        if (write(cfd, buf, n) != n)   // a real server loops on partial writes",
         "            perror(\"write\");",
         "    }",
         "    printf(\"server: read returned %zd, closing fd %d\\n\", n, cfd);",
         "    close(cfd);",
         "}",
         "close(lfd);"]


class ServerB(Sec):
    SID = "server_b"

    def body(self):
        t = title("The server, part 2: listen, accept, echo")
        c = code(SRV_B, 19, head="demo/echo_server.c (excerpt; the 'slow' option left out)", language="c")
        fit(c, t)
        self.add(t)
        b = hl(c.lines[0], BLUE)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[2:7]), GREEN)))
        self.L(2, swap(b, hl(VGroup(*c.lines[7:10]), PURPLE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[12:17]), YELLOW)))
        self.L(4, swap(b, hl(VGroup(c.lines[12], c.lines[17]), RED)))
        self.L(5, swap(b, hl(VGroup(c.lines[18], c.lines[20]), BLUE)))


# ---------------------------------------------------------------- listen vs accept
class ListenAccept(Sec):
    SID = "listen_accept"

    def body(self):
        t = title("Listening socket vs connected socket")
        self.add(t)
        cls = VGroup(*[box("client", 1.7, 0.55, BLUE, 18) for _ in range(3)]).arrange(DOWN, buff=0.2)
        lis = box("listening socket", 3.0, 1.2, GREEN, 22, sub="fd 3: no data, only new connections")
        q = VGroup(T("accept queue", 18, DIM), cells(["conn", "conn", " "], 0.85, 0.6, YELLOW, 18)).arrange(DOWN, buff=0.1)
        con = box("connected socket", 3.0, 1.2, PURPLE, 22, sub="fd 4: read / write")
        row = VGroup(cls, lis, q, con).arrange(RIGHT, buff=0.75)
        q1 = chip("listen(2): backlog = queue for completely established sockets waiting to be accepted", YELLOW, 19)
        q2 = chip("capped at /proc/sys/net/core/somaxconn: 4096 here (the default since Linux 5.4)", DIM, 19)
        q3 = chip("accept(2): extracts the first connection on the queue, returns a new file descriptor", PURPLE, 19)
        allg = VGroup(row, q1, q2, q3).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.5)
        a_in = VGroup(*[arrow(c, lis, DIM, how="right") for c in cls])
        a_q = arrow(lis, q, DIM, how="right")
        a_out = arrow(q, con, PURPLE, how="right")
        self.L(0, FadeIn(lis), FadeIn(con))
        self.L(1, Indicate(lis, color=GREEN))
        self.L(2, FadeIn(cls), LaggedStart(*[GrowArrow(a) for a in a_in], lag_ratio=0.2, run_time=0.8),
               [GrowArrow(a_q), FadeIn(q)])
        self.L(3, FadeIn(q1, shift=UP * 0.2))
        self.L(4, FadeIn(q2, shift=UP * 0.2))
        self.L(5, FadeIn(q3, shift=UP * 0.2), GrowArrow(a_out))
        self.L(6, Indicate(lis, color=GREEN), Indicate(con, color=PURPLE))


# ---------------------------------------------------------------- client
CLI = ["int fd = socket(AF_INET, SOCK_STREAM, 0);",
       "struct sockaddr_in addr = {0};",
       "addr.sin_family = AF_INET;",
       "addr.sin_port = htons(port);",
       "inet_pton(AF_INET, \"127.0.0.1\", &addr.sin_addr);",
       "if (connect(fd, (struct sockaddr *)&addr, sizeof addr) < 0) {  // handshake",
       "    perror(\"connect\");",
       "    return 1;",
       "}",
       "struct sockaddr_in me;",
       "socklen_t len = sizeof me;",
       "getsockname(fd, (struct sockaddr *)&me, &len);   // the port the kernel picked",
       "printf(\"client: connected from 127.0.0.1:%d\\n\", ntohs(me.sin_port));",
       "for (int i = 2; i < argc; ++i)",
       "    if (write(fd, argv[i], strlen(argv[i])) < 0)  // one write() per argument",
       "        perror(\"write\");",
       "shutdown(fd, SHUT_WR);                            // \"I am done sending\"",
       "while ((n = read(fd, buf, sizeof buf)) > 0)",
       "    printf(\"client: got %zd bytes: \\\"%.*s\\\"\\n\", n, (int)n, buf);",
       "close(fd);"]


class ClientCode(Sec):
    SID = "client_code"

    def body(self):
        t = title("The client")
        c = code(CLI, 19, head="demo/echo_client.c (excerpt, simplified: error checks and totals trimmed)", language="c")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:5]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[5:9]), RED)))
        self.L(3, swap(b, hl(VGroup(*c.lines[9:13]), PURPLE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[13:17]), YELLOW)))
        self.L(5, swap(b, hl(VGroup(*c.lines[17:20]), GREEN)))


# ---------------------------------------------------------------- ephemeral ports
EPH = ["$ cat /proc/sys/net/ipv4/ip_local_port_range /proc/sys/net/core/somaxconn \\",
       "      /proc/sys/net/ipv4/ip_unprivileged_port_start",
       "32768   60999",
       "4096",
       "1024"]


class Ephemeral(Sec):
    SID = "ephemeral"

    def body(self):
        t = title("Ephemeral ports")
        self.add(t)
        W = 12.0

        def x(v):
            return -W / 2 + W * v / 65536

        bar = Rectangle(width=W, height=0.5, color=DIM, fill_color=PANEL, fill_opacity=1)
        priv = Rectangle(width=x(1024) - x(0), height=0.5, color=RED, fill_color=RED, fill_opacity=0.8)
        priv.move_to([(x(0) + x(1024)) / 2, 0, 0])
        eph = Rectangle(width=x(61000) - x(32768), height=0.5, color=BLUE, fill_color=BLUE, fill_opacity=0.6)
        eph.move_to([(x(32768) + x(61000)) / 2, 0, 0])
        l0 = T("0", 18, DIM).next_to(bar, DOWN, buff=0.1).align_to(bar, LEFT)
        l1 = T("65535", 18, DIM).next_to(bar, DOWN, buff=0.1).align_to(bar, RIGHT)
        lp = T("0-1023 privileged", 18, RED).next_to(priv, UP, buff=0.12).align_to(bar, LEFT)
        le = T("32768-60999 ephemeral", 18, BLUE).next_to(eph, UP, buff=0.12)
        line = VGroup(bar, priv, eph, l0, l1, lp, le)
        r = term(EPH, 21, head=ENV)
        n = chip("60999 - 32768 + 1 = 28232 local ports, per destination address and port", YELLOW, 20)
        lin = chip("closed connections linger (TIME_WAIT): very fast reconnects can run out", RED, 20)
        allg = VGroup(line, r, n, lin).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.5)
        self.L(0, FadeIn(VGroup(bar, l0, l1)), FadeIn(VGroup(priv, lp)))
        b = hl(r.lines[2], BLUE)
        self.L(1, FadeIn(r, shift=UP * 0.2), FadeIn(VGroup(eph, le)), Create(b))
        self.L(2, FadeIn(n, shift=UP * 0.2))
        self.L(3, FadeIn(lin, shift=UP * 0.2))
        self.L(4, Indicate(eph, color=GREEN))


# ---------------------------------------------------------------- run
RUN = ["$ ./echo_server 5555 2 &",
       "server: listening on 127.0.0.1:5555 (fd 3)",
       "$ ./echo_client 5555 \"hello, \" \"socket\"",
       "client: connected from 127.0.0.1:57718",
       "server: accepted 127.0.0.1:57718 as fd 4",
       "server: read 13 bytes",
       "server: read returned 0, closing fd 4",
       "client: got 13 bytes: \"hello, socket\"",
       "client: EOF after 13 bytes",
       "$ ./echo_client 5555 \"second client\"",
       "client: connected from 127.0.0.1:57734",
       "server: accepted 127.0.0.1:57734 as fd 4",
       "server: read 13 bytes",
       "server: read returned 0, closing fd 4",
       "client: got 13 bytes: \"second client\"",
       "client: EOF after 13 bytes"]


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Running it")
        r = term(RUN, 20, head=ENV + "  (both programs print to one terminal)")
        fit(r, t)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(r.lines[1], GREEN)
        self.L(1, show(r, 1, 2), Create(b))
        self.L(2, [show(r, 2, 4), swap(b, hl(r.lines[3], BLUE))])
        self.L(3, [show(r, 4, 5), swap(b, hl(r.lines[4], GREEN))])
        self.L(4, [show(r, 5, 9), swap(b, hl(VGroup(r.lines[5], r.lines[7]), YELLOW))])
        self.L(5, swap(b, hl(r.lines[6], PURPLE)))
        self.L(6, [show(r, 9, 16), swap(b, hl(VGroup(*r.lines[10:12]), BLUE))])


# ---------------------------------------------------------------- ss
SS = ["$ HOLD=1 ./echo_client 5556 \"hi\" &      # waits 1 s before sending",
      "$ ss -tan '( sport = :5556 or dport = :5556 )'",
      "State  Recv-Q Send-Q Local Address:Port  Peer Address:Port Process",
      "LISTEN 0      16         127.0.0.1:5556       0.0.0.0:*",
      "ESTAB  0      0          127.0.0.1:5556     127.0.0.1:59226",
      "ESTAB  0      0          127.0.0.1:59226    127.0.0.1:5556"]


class Ss(Sec):
    SID = "ss"

    def body(self):
        t = title("The kernel's view: ss")
        r = term(SS, 22, head=ENV + "  (server already running on 5556)")
        fit(r, t, buff=0.6)
        self.add(t)
        b = hl(r.lines[0], DIM)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(r.lines[1], BLUE)))
        self.L(2, swap(b, hl(r.lines[3], GREEN)))
        self.L(3, swap(b, hl(r.lines[3], YELLOW)))
        self.L(4, swap(b, hl(r.lines[4], PURPLE)))
        self.L(5, swap(b, hl(r.lines[5], BLUE)))


# ---------------------------------------------------------------- strace, server
ST_SRV = ["$ strace -o server.strace -e trace=socket,setsockopt,bind,\\",
          "      listen,accept,read,write,close ./echo_server 5557 1 &",
          "socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3",
          "setsockopt(3, SOL_SOCKET, SO_REUSEADDR, [1], 4) = 0",
          "bind(3, {sa_family=AF_INET, sin_port=htons(5557),",
          "         sin_addr=inet_addr(\"127.0.0.1\")}, 16) = 0",
          "listen(3, 16)                           = 0",
          "accept(3, {sa_family=AF_INET, sin_port=htons(38184),",
          "           sin_addr=inet_addr(\"127.0.0.1\")}, [16]) = 4",
          "read(4, \"ping\", 4096)                   = 4",
          "write(4, \"ping\", 4)                     = 4",
          "read(4, \"\", 4096)                       = 0",
          "close(4)                                = 0",
          "close(3)                                = 0",
          "+++ exited with 0 +++"]


class StraceServer(Sec):
    SID = "strace_server"

    def body(self):
        t = title("strace: the server")
        r = term(ST_SRV, 20, head="strace 6.8  (loader lines and stdout writes dropped, long lines wrapped)")
        fit(r, t)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(r.lines[2], BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*r.lines[4:6]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(*r.lines[6:9]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*r.lines[9:11]), PURPLE)))
        self.L(5, swap(b, hl(VGroup(*r.lines[11:14]), RED)))


# ---------------------------------------------------------------- strace, client
ST_CLI = ["$ strace -o client.strace -e trace=socket,connect,getsockname,\\",
          "      write,shutdown,read,close ./echo_client 5557 ping",
          "socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3",
          "connect(3, {sa_family=AF_INET, sin_port=htons(5557),",
          "            sin_addr=inet_addr(\"127.0.0.1\")}, 16) = 0",
          "getsockname(3, {sa_family=AF_INET, sin_port=htons(38184),",
          "                sin_addr=inet_addr(\"127.0.0.1\")}, [16]) = 0",
          "write(3, \"ping\", 4)                     = 4",
          "shutdown(3, SHUT_WR)                    = 0",
          "read(3, \"ping\", 4096)                   = 4",
          "read(3, \"\", 4096)                       = 0",
          "close(3)                                = 0",
          "+++ exited with 0 +++"]


class StraceClient(Sec):
    SID = "strace_client"

    def body(self):
        t = title("strace: the client")
        r = term(ST_CLI, 20, head="strace 6.8  (loader lines and stdout writes dropped, long lines wrapped)")
        fit(r, t)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[2:5]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*r.lines[5:7]), PURPLE)))
        self.L(3, swap(b, hl(VGroup(*r.lines[7:9]), YELLOW)))
        self.L(4, swap(b, hl(VGroup(*r.lines[9:11]), GREEN)))
        self.L(5, swap(b, hl(VGroup(*r.lines[2:12]), BLUE)))


# ---------------------------------------------------------------- byte stream
STREAM = ["$ ./echo_server 5558 1 slow &        # waits 300 ms before its first read",
          "server: listening on 127.0.0.1:5558 (fd 3)",
          "$ ./echo_client 5558 \"one \" \"two \" \"three\"",
          "server: accepted 127.0.0.1:52694 as fd 4",
          "client: connected from 127.0.0.1:52694",
          "server: read 13 bytes",
          "server: read returned 0, closing fd 4",
          "client: got 13 bytes: \"one two three\"",
          "client: EOF after 13 bytes"]


class Stream(Sec):
    SID = "stream"

    def body(self):
        t = title("A byte stream, not messages")
        r = term(STREAM, 20, head=ENV)
        ws = VGroup(*[box(f"write(\"{s}\")", 2.5, 0.6, BLUE, 18) for s in ("one ", "two ", "three")]).arrange(RIGHT, buff=0.2)
        rd = box("read() -> \"one two three\"", 4.2, 0.6, GREEN, 18)
        flow = VGroup(ws, rd).arrange(RIGHT, buff=1.0)
        slot = chip("one write can also arrive as several reads", YELLOW, 20)
        allg = VGroup(flow, r, slot).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(r, 0)
        a = arrow(ws, rd, DIM, how="right")
        frame = chip("so frame your data: a length prefix, or a delimiter (HTTP: newlines)", PURPLE, 20).move_to(slot)
        loop = chip("and loop on read and write: a short count is normal, not an error", RED, 20).move_to(slot)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, show(r, 0, 2))
        self.L(2, show(r, 2, 5), FadeIn(ws, shift=UP * 0.2))
        b = hl(r.lines[5], GREEN)
        self.L(3, show(r, 5, 9), [GrowArrow(a), FadeIn(rd)], Create(b))
        self.L(4, FadeIn(slot, shift=UP * 0.2))
        self.L(5, [FadeOut(slot), FadeIn(frame)])
        self.L(6, [FadeOut(frame), FadeIn(loop)])


# ---------------------------------------------------------------- errors
ERR = ["$ ./echo_client 5559 \"nobody home\"",
       "connect: Connection refused",
       "$ ./echo_server 5560 1 &",
       "server: listening on 127.0.0.1:5560 (fd 3)",
       "$ ./echo_server 5560 1",
       "bind: Address already in use",
       "$ ./echo_server 80 1",
       "bind: Permission denied"]


class Errors(Sec):
    SID = "errors"

    def body(self):
        t = title("Breaking it on purpose")
        r = term(ERR, 22, head=ENV + "  (as a normal user)")
        c1 = chip("nobody listening: the kernel answers with a reset -> ECONNREFUSED", BLUE, 19)
        c2 = chip("SO_REUSEADDR: rebind while old connections sit in TIME_WAIT, not two listeners", YELLOW, 19)
        c3 = chip("ports < 1024 need root or CAP_NET_BIND_SERVICE", RED, 19)
        allg = VGroup(r, c1, c2, c3).arrange(DOWN, buff=0.3)
        fit(allg, t)
        reveal(r, 0)
        self.add(t)
        self.L(0, FadeIn(r))
        b = hl(r.lines[1], RED)
        self.L(1, show(r, 0, 2), Create(b))
        self.L(2, FadeIn(c1, shift=UP * 0.2))
        self.L(3, [show(r, 2, 6), swap(b, hl(r.lines[5], RED))])
        self.L(4, FadeIn(c2, shift=UP * 0.2))
        self.L(5, [show(r, 6, 8), swap(b, hl(r.lines[7], RED))])
        self.L(6, FadeIn(c3, shift=UP * 0.2))


# ---------------------------------------------------------------- getaddrinfo
RES = ["struct addrinfo hints = {0}, *res;",
       "hints.ai_family = AF_UNSPEC;        // IPv4 or IPv6",
       "hints.ai_socktype = SOCK_STREAM;    // TCP",
       "int rc = getaddrinfo(host, \"5555\", &hints, &res);",
       "for (struct addrinfo *p = res; p; p = p->ai_next) {",
       "    // print family, address, port (a client would try connect() here)",
       "}",
       "freeaddrinfo(res);"]
RES_RUN = ["$ ./resolve localhost",
           "localhost -> AF_INET   127.0.0.1 port 5555  (addrlen 16)"]


class Resolve(Sec):
    SID = "resolve"

    def body(self):
        t = title("From a name: getaddrinfo")
        c = code(RES, 21, head="demo/resolve.c (excerpt)", language="c")
        r = term(RES_RUN, 21, head=ENV)
        other = chip("elsewhere also ::1 (AF_INET6): depends on /etc/hosts and the resolver", YELLOW, 19)
        loop = chip("loop over the results and connect: IPv4 and IPv6 alike", GREEN, 20)
        allg = VGroup(c, r, other, loop).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[3], BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:7]), PURPLE)))
        self.L(3, FadeIn(r, shift=UP * 0.2), swap(b, hl(r.lines[1], GREEN)))
        self.L(4, FadeIn(other, shift=UP * 0.2))
        self.L(5, FadeIn(loop, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = rows([
            (RED, "one read = one message: TCP has no messages, frame your data"),
            (RED, "ignoring short writes: write() may send less than asked"),
            (RED, "forgetting htons(): it works, on some other port"),
            (RED, "INADDR_ANY when you meant loopback: reachable from the network"),
            (RED, "unchecked return values: every call can fail, errno says why"),
        ], 24, 0.4)
        fit(items, t, buff=0.6)
        self.L(0, Indicate(t, color=RED))
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = rows([
            (BLUE, "IP picks the host, the port picks the socket; 4 numbers = one TCP connection"),
            (GREEN, "server: socket, bind, listen, accept · client: socket, connect"),
            (YELLOW, "accept returns a new fd per connection; the listener only queues them"),
            (PURPLE, "TCP is a byte stream: frame your data, loop on read and write"),
        ], 23, 0.4)
        nxt = chip("next: TCP in depth (handshake, sequence numbers, flow control, TIME_WAIT)", DIM, 21)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(allg, t, buff=0.6)
        self.L(0, FadeIn(t, run_time=0.5))
        for k in range(4):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
