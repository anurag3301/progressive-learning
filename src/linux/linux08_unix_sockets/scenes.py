"""linux08 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3, strace 6.8). The one very
long strace line is quoted word for word in a wrapped box. Code panels are excerpts of the
demo files. The fd-table diagram follows man 7 unix (SCM_RIGHTS) and linux02."""
import re
import textwrap
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, RoundedRectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3)"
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


def run(c, nth=0):
    ks = [i for i, l in enumerate(OUT) if l == "$ " + c]
    res = []
    for l in OUT[ks[nth] + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res and res[-1] == "":
        res.pop()
    return res


def cmd(c, nth=0):
    return ["$ " + c] + run(c, nth)


def full(prefix):
    return next(l[2:] for l in OUT if l.startswith("$ " + prefix))


def file(name):
    return Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def part(lines, first, last, start=0):
    a = at(lines, first, start)
    return lines[a:at(lines, last, a) + 1]


def c_(lines, size=18, head=None):
    return code(lines, size, head=head, language="c")


def tm(lines, size=17, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def card(text, color=BLUE, size=19, pad=0.25):
    """Multi-line note in a rounded box."""
    t = T(text, size, FG, line_spacing=0.9)
    r = RoundedRectangle(width=t.width + 2 * pad, height=t.height + 2 * pad, corner_radius=0.1,
                         color=color, fill_color=PANEL, fill_opacity=1, stroke_width=2.5)
    r.move_to(t)
    return VGroup(r, t)


def quote(text, head, width=70, size=16, color=YELLOW):
    body = T("\n".join(textwrap.wrap(text, width)), size, FG, mono=True, line_spacing=0.9)
    h = T(head, 14, DIM, mono=True)
    inner = VGroup(h, body).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    r = RoundedRectangle(width=inner.width + 0.4, height=inner.height + 0.3, corner_radius=0.1,
                         color=color, fill_color=PANEL, fill_opacity=1, stroke_width=2)
    r.move_to(inner)
    return VGroup(r, inner)


def chips(items, color=BLUE, size=21, buff=0.2):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  08", 20, BLUE, weight="BOLD")
        big = T("Unix domain sockets", 60, weight="BOLD")
        card_ = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card_, DOWN, buff=0.3)
        row = VGroup(box("pipe", 2.6, 0.9, DIM, size=22, sub="parent <-> child, one way"),
                     box("Unix socket", 3.0, 0.9, GREEN, size=22, sub="sockets API, local"),
                     box("TCP socket", 2.6, 0.9, DIM, size=22, sub="anything, full TCP stack")).arrange(RIGHT, buff=0.4)
        t1 = chip("stream, datagram, seqpacket: who keeps message boundaries", BLUE, 21)
        t2 = chip("socket files, the abstract namespace, peer credentials", PURPLE, 21)
        t3 = chip("passing an open file to another process (SCM_RIGHTS)", YELLOW, 21)
        env = T("small VPS  ·  C, gcc 13.3  ·  kernel 6.8  ·  all output is real", 20, GREEN)
        fit(VGroup(card_, bar, row, t1, t2, t3, env).arrange(DOWN, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT),
               FadeIn(row[0]), FadeIn(row[2]))
        self.L(1, up(row[1]))
        self.L(2, up(t1))
        self.L(3, up(t2))
        self.L(4, up(t3))
        self.L(5, up(env))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why Unix sockets")
        p = chip("pipe: one way; unrelated processes need a FIFO", DIM, 21)
        api = code(["socket()  bind()  listen()  accept()  connect()"], 22, head="the same calls as TCP", language="c")
        sw = chip("switch between local and network clients with little code", BLUE, 21)
        k = box("one kernel sees both ends", 6.0, 0.8, GREEN, size=23)
        cr = chip("1. the server learns the client's PID, UID, GID: unforgeable", PURPLE, 21)
        fd = chip("2. processes can send each other open file descriptors", YELLOW, 21)
        fit(VGroup(p, api, sw, k, cr, fd).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, up(p))
        self.L(1, FadeIn(api))
        self.L(2, up(sw))
        self.L(3, up(k))
        self.L(4, up(cr))
        self.L(5, up(fd))


# ---------------------------------------------------------------- addresses
class Addresses(Sec):
    SID = "addresses"

    def body(self):
        t = title("Addresses: struct sockaddr_un")
        s = c_(["struct sockaddr_un {",
                "    sa_family_t sun_family;   /* AF_UNIX */",
                "    char        sun_path[108];",
                "};"], 20, head="from man 7 unix (layout as documented)")
        o = tm(run("./pathsock")[:1], 18, head=ENV + "  # ./pathsock, first line")
        kinds = VGroup(box("path name", 3.8, 1.1, BLUE, size=23, sub="\"demo.sock\": a socket file"),
                       box("abstract", 3.8, 1.1, PURPLE, size=23, sub="\"\\0pl-demo\": no file, Linux only"),
                       box("unnamed", 3.8, 1.1, GREEN, size=23, sub="socketpair(): two connected ends")
                       ).arrange(RIGHT, buff=0.3)
        first = chip("first: socketpair, no address needed", GREEN, 21)
        fit(VGroup(VGroup(s, o).arrange(RIGHT, buff=0.4, aligned_edge=UP), kinds, first).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(s), Create(x := hl(s.lines[1], BLUE)))
        self.L(1, Transform(x, hl(s.lines[2], YELLOW)), FadeIn(o))
        self.L(2, FadeOut(x), up(kinds[0]))
        self.L(3, up(kinds[1]))
        self.L(4, up(kinds[2]))
        self.L(5, up(first))


# ---------------------------------------------------------------- types
KIN = file("kinds.c")


class Types(Sec):
    SID = "types"

    def body(self):
        t = title("Three socket types")
        m = c_(KIN[at(KIN, "try(SOCK_STREAM"):at(KIN, "try(SOCK_SEQPACKET") + 1], 18, head="demo/kinds.c, main (excerpt)")
        b = VGroup(box("SOCK_STREAM", 3.9, 1.0, BLUE, size=21, sub="a byte stream, like TCP"),
                   box("SOCK_DGRAM", 3.9, 1.0, PURPLE, size=21, sub="separate datagrams, like UDP"),
                   box("SOCK_SEQPACKET", 3.9, 1.0, GREEN, size=21, sub="a connection + message boundaries")
                   ).arrange(RIGHT, buff=0.3)
        tl = KIN[at(KIN, "send(sv[0], \"hello\""):at(KIN, "printf(\"\\n\")") + 1]
        tc = c_(tl, 18, head="demo/kinds.c, try() (excerpt)")
        fit(VGroup(m, b, tc).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(m))
        self.L(1, up(b[0]), Create(x := hl(m.lines[0], BLUE)))
        self.L(2, up(b[1]), Transform(x, hl(m.lines[1], PURPLE)))
        self.L(3, up(b[2]), Transform(x, hl(m.lines[2], GREEN)))
        self.L(4, FadeIn(tc), Transform(x, hl(VGroup(*tc.lines[0:2]), YELLOW)))
        self.L(5, Transform(x, hl(VGroup(*tc.lines[at(tl, "char buf"):at(tl, "while") + 1]), YELLOW)))


class TypesRun(Sec):
    SID = "types_run"

    def body(self):
        t = title("Boundaries, and truncation")
        a = tm(cmd("./kinds"), 18)
        n1 = chip("a stream has no messages: add lengths or delimiters yourself", BLUE, 20)
        n2 = chip("Unix datagrams: reliable and in order (man 7 unix)", GREEN, 20)
        n3 = chip("size the buffer for the largest datagram, or check with MSG_TRUNC", YELLOW, 20)
        fit(VGroup(a, n1, n2, n3).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(a), Create(x := hl(a.lines[1], BLUE)))
        self.L(1, up(n1))
        self.L(2, Transform(x, hl(VGroup(*a.lines[2:4]), GREEN)))
        self.L(3, up(n2))
        self.L(4, Transform(x, hl(a.lines[4], RED)))
        self.L(5, Transform(x, hl(a.lines[5], RED)))
        self.L(6, up(n3))


# ---------------------------------------------------------------- path socket
PS = file("pathsock.c")


class PathsockCode(Sec):
    SID = "pathsock_code"

    def body(self):
        t = title("A socket with a path")
        l1 = part(PS, "struct sockaddr_un a", "listen(s, 8)")
        l2 = part(PS, "pid_t pid = fork()", "return 0;")
        l2 = l2 + ["    }"]
        l3 = part(PS, "int c = accept", "waitpid")
        c1, c2, c3 = (c_(l, 18, head="demo/pathsock.c (excerpt)") for l in (l1, l2, l3))
        for c in (c1, c2, c3):
            fit(c)
        self.add(t)
        self.L(0, FadeIn(c1), Create(x := hl(VGroup(*c1.lines[0:2]), BLUE)))
        self.L(1, Transform(x, hl(VGroup(c1.lines[at(l1, "bind(")], c1.lines[at(l1, "listen")]), BLUE)))
        self.L(2, FadeOut(c1), FadeOut(x), FadeIn(c2),
               Create(y := hl(VGroup(*c2.lines[at(l2, "int c = socket"):at(l2, "write(c") + 1]), PURPLE)))
        self.L(3, FadeOut(c2), FadeOut(y), FadeIn(c3),
               Create(z := hl(VGroup(c3.lines[0], c3.lines[at(l3, "read(c")], c3.lines[at(l3, "write(c")]), GREEN)))
        self.L(4, Indicate(c3.lines[0], color=GREEN))
        self.L(5, Transform(z, hl(VGroup(*c3.lines[at(l3, "struct ucred"):at(l3, "SO_PEERCRED") + 1]), YELLOW)))


class PathsockRun(Sec):
    SID = "pathsock_run"

    def body(self):
        t = title("The socket file outlives the socket")
        k0 = OUT.index("$ ./pathsock")
        k1 = OUT.index("$ rm demo.sock")
        lines = OUT[k0:k1 + 1]
        a = tm(lines, 16)
        c1 = card("connect needs write\npermission on the file:\nfile permissions =\naccess control", BLUE)
        c2 = card("close / exit does not\nremove the file:\nunlink before bind,\nand on shutdown", RED)
        c3 = card("the classic bug: works\nonce, fails after the\nfirst restart", YELLOW)
        right = VGroup(c1, c2, c3).arrange(DOWN, buff=0.25)
        fit(VGroup(a, right).arrange(RIGHT, buff=0.35, aligned_edge=UP))
        L = lambda s, st=0: a.lines[at(lines, s, st)]
        second = [i for i, l in enumerate(lines) if l == "$ ./pathsock"][1]
        self.add(t)
        self.L(0, FadeIn(a), Create(x := hl(VGroup(L("server: got"), L("client: got")), GREEN)))
        self.L(1, Transform(x, hl(VGroup(L("srwx"), L("socket")), BLUE)))
        self.L(2, up(c1))
        self.L(3, Transform(x, hl(VGroup(a.lines[second], L("Address already in use")), RED)))
        self.L(4, up(c2))
        self.L(5, Transform(x, hl(L("$ rm demo.sock"), YELLOW)))
        self.L(6, up(c3))


# ---------------------------------------------------------------- SO_PEERCRED
class Peercred(Sec):
    SID = "peercred"

    def body(self):
        t = title("SO_PEERCRED: the kernel vouches")
        o = tm(["$ ./pathsock"] + [l for l in run("./pathsock") if "peer pid" in l], 17,
               head=SHORT)
        cl = box("client", 2.6, 0.8, BLUE, size=22)
        k = box("kernel", 3.6, 1.0, GREEN, size=22, sub="records pid, uid, gid at connect()")
        sv = box("server", 2.6, 0.8, PURPLE, size=22)
        row = VGroup(cl, k, sv).arrange(RIGHT, buff=1.0)
        n1 = chip("the client never sends these numbers: it cannot lie", YELLOW, 20)
        n2 = chip("authorisation without passwords: D-Bus, systemd", GREEN, 20)
        n3 = chip("TCP, even on loopback: just an address and a port", DIM, 20)
        fit(VGroup(o, row, n1, n2, n3).arrange(DOWN, buff=0.3))
        a1, a2 = arrow(cl, k, how="right"), arrow(k, sv, how="right")
        self.add(t)
        self.L(0, FadeIn(o), Create(x := hl(o.lines[1], PURPLE)))
        self.L(1, FadeIn(row), GrowArrow(a1), GrowArrow(a2))
        self.L(2, up(n1))
        self.L(3, up(n2))
        self.L(4, up(n3))


# ---------------------------------------------------------------- abstract
AB = file("abstract.c")


class Abstract(Sec):
    SID = "abstract"

    def body(self):
        t = title("The abstract namespace")
        l = part(AB, "const char *name", "+ 1 + strlen(name)")
        c = c_(l, 18, head="demo/abstract.c (excerpt)")
        a = tm(cmd("./abstract"), 18)
        n1 = chip("Linux only; file permissions do not apply (as far as I know): check credentials", RED, 19)
        n2 = chip("scoped to a network namespace: a container does not see the host's names", YELLOW, 19)
        fit(VGroup(c, a, n1, n2).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(VGroup(*c.lines[0:2]), PURPLE)))
        self.L(1, Transform(x, hl(VGroup(*c.lines[2:4]), PURPLE)))
        self.L(2, FadeIn(a), Transform(x, hl(VGroup(*a.lines[1:3]), GREEN)))
        self.L(3, Transform(x, hl(a.lines[3], BLUE)))
        self.L(4, Transform(x, hl(VGroup(*a.lines[4:6]), GREEN)))
        self.L(5, up(n1))
        self.L(6, up(n2))


# ---------------------------------------------------------------- the idea of fd passing
class FdIdea(Sec):
    SID = "fd_idea"

    def body(self):
        t = title("Passing a file descriptor")

        def table(name, n, col):
            cs = cells([str(i) for i in range(n)], w=0.6, h=0.55, color=col, size=20).arrange(DOWN, buff=0)
            return VGroup(T(name, 21, col), cs).arrange(DOWN, buff=0.15)

        a = table("fdsend", 4, BLUE)
        b = table("fdrecv", 5, PURPLE)
        ofd = box("open file description", 4.2, 1.2, GREEN, size=21, sub="offset 25, O_RDONLY")
        ino = box("inode: secret.txt", 3.6, 0.8, DIM, size=20, sub="no name left (unlinked)")
        mid = VGroup(ofd, ino).arrange(DOWN, buff=0.6)
        row = VGroup(a, mid, b).arrange(RIGHT, buff=1.3)
        n1 = chip("a number means nothing in another process", RED, 20)
        n2 = chip("like dup() across processes: shared offset; open while either holds it", GREEN, 20)
        n3 = chip("SCM_RIGHTS: ancillary data, next to normal bytes", YELLOW, 20)
        fit(VGroup(row, n1, n2, n3).arrange(DOWN, buff=0.28))
        aa = arrow(a[1][3], ofd, how="right", color=BLUE)
        bb = arrow(b[1][4], ofd, how="right", color=PURPLE)
        oi = arrow(ofd, ino, how="down")
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, FadeIn(ofd), GrowArrow(aa), FadeIn(ino), GrowArrow(oi))
        self.L(2, up(n1), Indicate(a[1][3], color=RED))
        self.L(3, GrowArrow(bb), Indicate(b[1][4], color=PURPLE))
        self.L(4, up(n2))
        self.L(5, up(n3))


# ---------------------------------------------------------------- sending
SND = file("fdsend.c")


class FdsendCode(Sec):
    SID = "fdsend_code"

    def body(self):
        t = title("Sending: sendmsg with SCM_RIGHTS")
        l1 = part(SND, "static int send_fd", ".msg_controllen = sizeof u.buf};")
        l2 = part(SND, "struct cmsghdr *c = CMSG_FIRSTHDR", "return sendmsg") + ["}"]
        l3 = part(SND, "int fd = open", "unlink(")
        c1 = c_(l1, 18, head="demo/fdsend.c (excerpt)")
        c2 = c_(l2, 18, head="demo/fdsend.c (excerpt, continued)")
        c3 = c_(l3, 17, head="demo/fdsend.c, main (excerpt)")
        n = chip("the CMSG_* macros hide padding rules that differ between platforms", YELLOW, 20)
        fit(c1)
        g2 = fit(VGroup(c2, n).arrange(DOWN, buff=0.3))
        g3 = fit(c3)
        L1 = lambda s: c1.lines[at(l1, s)]
        L2 = lambda s: c2.lines[at(l2, s)]
        self.add(t)
        self.L(0, FadeIn(c1), Create(x := hl(L1("static int send_fd"), BLUE)))
        self.L(1, Transform(x, hl(VGroup(L1("char byte"), L1("struct iovec")), YELLOW)))
        self.L(2, Transform(x, hl(VGroup(*c1.lines[at(l1, "union {"):at(l1, "} u;") + 1]), PURPLE)))
        self.L(3, FadeOut(c1), FadeOut(x), FadeIn(c2),
               Create(y := hl(VGroup(*c2.lines[0:at(l2, "cmsg_len") + 1]), GREEN)))
        self.L(4, Transform(y, hl(L2("memcpy"), GREEN)))
        self.L(5, up(n))
        self.L(6, FadeOut(g2), FadeOut(y), FadeIn(g3))


# ---------------------------------------------------------------- receiving
RCV = file("fdrecv.c")


class FdrecvCode(Sec):
    SID = "fdrecv_code"

    def body(self):
        t = title("Receiving: recvmsg")
        l1 = part(RCV, "if (recvmsg", "return fd;")
        l2 = part(RCV, "int fd = recv_fd", "lseek")
        c1 = c_(l1, 18, head="demo/fdrecv.c, recv_fd() (excerpt)")
        c2 = c_(l2, 17, head="demo/fdrecv.c, main (excerpt)")
        fit(VGroup(c1, c2).arrange(DOWN, buff=0.3))
        L1 = lambda s: c1.lines[at(l1, s)]
        L2 = lambda s: c2.lines[at(l2, s)]
        self.add(t)
        self.L(0, FadeIn(c1), Create(x := hl(VGroup(*c1.lines[0:2]), BLUE)))
        self.L(1, Transform(x, hl(VGroup(L1("CMSG_FIRSTHDR"), L1("SCM_RIGHTS")), YELLOW)))
        self.L(2, Transform(x, hl(VGroup(L1("int fd;"), L1("memcpy")), GREEN)))
        self.L(3, FadeIn(c2), Transform(x, hl(VGroup(L2("snprintf"), L2("readlink")), PURPLE)))
        self.L(4, Transform(x, hl(L2("lseek"), YELLOW)))


# ---------------------------------------------------------------- the run
C_FD = "./fdsend & sleep 0.5; ./fdrecv; wait"


class FdRun(Sec):
    SID = "fd_run"

    def body(self):
        t = title("A file with no name, read by another process")
        a = tm(cmd(C_FD) + [""] + cmd("ls secret.txt"), 18)
        n = chip("sockets, pipes, devices, memfds: anything with an fd can be passed", GREEN, 20)
        fit(VGroup(a, n).arrange(DOWN, buff=0.3))
        lines = cmd(C_FD) + [""] + cmd("ls secret.txt")
        L = lambda s: a.lines[at(lines, s)]
        self.add(t)
        self.L(0, FadeIn(a), Create(x := hl(L("fdsend: fd 3, read"), BLUE)))
        self.L(1, Transform(x, hl(VGroup(L("unlinked"), L("client pid")), BLUE)))
        self.L(2, Transform(x, hl(L("got fd 4"), PURPLE)))
        self.L(3, Indicate(L("got fd 4"), color=PURPLE))
        self.L(4, Transform(x, hl(L("offset is 25"), YELLOW)))
        self.L(5, Transform(x, hl(VGroup(L("read 23 bytes"), L("cannot access")), GREEN)))
        self.L(6, up(n))


# ---------------------------------------------------------------- strace
C_ST = full("./fdsend > /dev/null & sleep 0.5; strace")


class Strace(Sec):
    SID = "strace"

    def body(self):
        t = title("strace: the fd arrives as ancillary data")
        res = run(C_ST)
        a = tm(["$ " + C_ST.split(";")[1].strip() + "  # and fdsend runs in the background"]
               + [res[0]], 16, head=SHORT)
        q = quote(res[1], "the next line of the same output, wrapped", width=72)
        n = chip("no file name sent, no path checked: the right to use the file, not its name", YELLOW, 19)
        fit(VGroup(a, q, n).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(a.lines[1], BLUE)))
        self.L(2, FadeOut(x), FadeIn(q))
        self.L(3, Indicate(q[1][1], color=GREEN))
        self.L(4, up(n))


# ---------------------------------------------------------------- uses
C_SS1 = "ss -xl | wc -l"
C_SS2 = full("ss -xl | awk")


class Uses(Sec):
    SID = "uses"

    def body(self):
        t = title("Unix sockets on a real system")
        a = tm(cmd(C_SS1) + [""] + cmd(C_SS2), 16)
        n1 = chip("privilege separation: a privileged helper opens, an unprivileged worker gets the fd", BLUE, 18)
        n2 = chip("Wayland: client buffers arrive as fds over a Unix socket", PURPLE, 18)
        n3 = chip("Docker CLI -> daemon via a socket file: write access to it = root", RED, 18)
        fit(VGroup(a, n1, n2, n3).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a), Create(x := hl(a.lines[1], YELLOW)))
        self.L(2, Transform(x, hl(VGroup(*a.lines[4:]), GREEN)))
        self.L(3, FadeOut(x), up(n1))
        self.L(4, up(n2))
        self.L(5, up(n3))


# ---------------------------------------------------------------- bench
def bench_numbers():
    rows = run("./bench", 0)
    res = {}
    for l in rows:
        m = re.match(r"(AF_UNIX|TCP loopback)\s+round trip\s+([\d.]+) us\s+bulk\s+(\d+) MB/s", l)
        res[m.group(1)] = (float(m.group(2)), int(m.group(3)))
    return res


class Bench(Sec):
    SID = "bench"

    def body(self):
        t = title("AF_UNIX vs TCP loopback", "measured on a small VPS; varies between runs")
        a = tm(cmd("./bench", 0) + [""] + cmd("./bench", 1), 17)
        nums = bench_numbers()

        def bars(idx, unit, scale, label):
            g = VGroup()
            for name, col in (("AF_UNIX", GREEN), ("TCP loopback", RED)):
                v = nums[name][idx]
                r = Rectangle(width=v * scale, height=0.45, color=col, fill_color=col, fill_opacity=0.7)
                row = VGroup(T(name, 17, FG).set_width(1.6) if False else T(name, 17, FG), r,
                             T(f"{v:g} {unit}", 17, col))
                row[1].next_to(row[0], RIGHT, buff=0.2)
                row[2].next_to(row[1], RIGHT, buff=0.15)
                g.add(row)
            g.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
            return VGroup(T(label + "  (first run)", 18, DIM), g).arrange(DOWN, buff=0.12, aligned_edge=LEFT)

        rt = bars(0, "us", 0.045, "round trip, lower is better")
        bw = bars(1, "MB/s", 0.0009, "bulk, higher is better")
        charts = VGroup(rt, bw).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        why = chip("no TCP/IP: no headers, checksums, ACKs, congestion control", BLUE, 19)
        fit(VGroup(a, charts, why).arrange(DOWN, buff=0.3), top=t.get_bottom()[1] - 0.2)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[1:3]), YELLOW)))
        self.L(2, FadeOut(x), FadeIn(rt))
        self.L(3, FadeIn(bw))
        self.L(4, up(why))
        self.L(5, Indicate(VGroup(rt[1][0], bw[1][0]), color=GREEN))


# ---------------------------------------------------------------- pitfalls
class Pitfalls(Sec):
    SID = "pitfalls"

    def body(self):
        t = title("Pitfalls")
        items = chips(["stale socket file: unlink before bind;  sun_path holds 108 bytes",
                       "abstract names: count the length yourself, no trailing NUL",
                       "streams keep no boundaries; an fd rides on the byte it was sent with",
                       "control buffer too small: extra fds closed, MSG_CTRUNC set",
                       "close received fds, or recvmsg(..., MSG_CMSG_CLOEXEC)"], BLUE, 20)
        for ch, col in zip(items, (RED, PURPLE, BLUE, YELLOW, GREEN)):
            ch[0].set_stroke(col)
        fit(items, top=2.3)
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, up(items[i]))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("types", "stream = bytes;  dgram, seqpacket = messages, reliable", BLUE),
                ("addresses", "path: a file to unlink;  abstract: \\0name, gone on close", PURPLE),
                ("SO_PEERCRED", "peer pid, uid, gid, straight from the kernel", GREEN),
                ("SCM_RIGHTS", "pass open fds; shared open file description", YELLOW)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.8, 0.7, c, size=20), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next in Linux  ·  linux09: timerfd, eventfd and signalfd", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, up(nx))
