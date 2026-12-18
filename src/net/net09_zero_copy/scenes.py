"""net09 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3); code panels are
excerpts of demo/zc.c. Bar charts are drawn from the numbers in demo/out.txt."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, DashedLine, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
ZC = Path("demo/zc.c").read_text(encoding="utf-8").splitlines()
LOOP = "for m in rw mmap sendfile splice zerocopy; do ./zc $m big.bin; done"


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(c, nth=0):
    """Lines printed by the nth `$ c` in demo/out.txt (up to the next blank line)."""
    ks = [i for i, l in enumerate(OUT) if l == "$ " + c]
    res = []
    for l in OUT[ks[nth] + 1:]:
        if l == "" or l.startswith("$ "):
            break
        res.append(l)
    return res


def cmd(c, nth=0):
    return ["$ " + c] + run(c, nth)


def tm(lines, size=18, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def src(first, last):
    """Lines of zc.c from the line containing `first` to the one containing `last`."""
    a = next(i for i, l in enumerate(ZC) if first in l)
    b = next(i for i, l in enumerate(ZC) if i >= a and last in l)
    return ZC[a:b + 1]


def c_(lines, size=18, head=None):
    return code(lines, size, head=head, language="c")


def reveal(t, upto=0):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def chips(items, color=BLUE, size=21, buff=0.2):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


# ---------------------------------------------------------------- the data path diagram
class Path_:
    """User / kernel / hardware bands with the five places a byte can be."""

    def __init__(self):
        self.bands = VGroup()
        for y in (0.8, -0.8):
            self.bands.add(DashedLine([-6.6, y, 0], [6.6, y, 0], color=DIM, stroke_width=2))
        self.tags = VGroup(T("user space", 18, DIM).move_to([-5.8, 1.1, 0]),
                           T("kernel", 18, DIM).move_to([-6.0, 0.5, 0]),
                           T("hardware", 18, DIM).move_to([-5.9, -1.1, 0]))
        self.disk = box("disk", 2.2, 0.7, DIM, size=22).move_to([-4.6, -1.65, 0])
        self.pc = box("page cache", 2.8, 0.8, BLUE, size=22).move_to([-2.4, 0.0, 0])
        self.buf = box("your buffer", 2.8, 0.8, YELLOW, size=22).move_to([0, 1.6, 0])
        self.sk = box("socket buffer", 3.0, 0.8, PURPLE, size=22).move_to([2.4, 0.0, 0])
        self.nic = box("network card", 2.8, 0.7, DIM, size=22).move_to([4.6, -1.65, 0])
        self.all = VGroup(self.bands, self.tags, self.disk, self.pc, self.buf, self.sk, self.nic)

    def hop(self, a, b, color, label, at):
        ar = Arrow(a, b, buff=0.08, color=color, stroke_width=4)
        lb = T(label, 17, color).move_to(at)
        return VGroup(ar, lb)


def h_disk(p):
    return p.hop(p.disk.get_top(), p.pc.get_left(), GREEN, "DMA", [-4.9, -0.45, 0])


def h_nic(p):
    return p.hop(p.sk.get_right(), p.nic.get_top(), GREEN, "DMA", [5.0, -0.45, 0])


def anim_hop(h):
    return [GrowArrow(h[0]), FadeIn(h[1])]


BOTTOM_CHIP = -2.28


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  09", 20, BLUE, weight="BOLD")
        big = T("Zero-copy I/O", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("read + write: every byte copied twice by the CPU", RED, 21)
        t2 = chip("sendfile  ·  splice  ·  MSG_ZEROCOPY", GREEN, 22)
        t3 = chip("one 128 MiB file, served five ways, timed and straced", YELLOW, 21)
        t4 = chip("one result is a surprise", PURPLE, 21)
        env = T("small C program  ·  small VPS  ·  Linux 6.8  ·  loopback  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, t1, t2, t3, t4, env).arrange(DOWN, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, up(t1))
        self.L(2, up(t2))
        self.L(3, up(t3))
        self.L(4, up(t4))
        self.L(5, up(env))


# ---------------------------------------------------------------- classic path
class Classic(Sec):
    SID = "classic"

    def body(self):
        t = title("The classic way: read, then write")
        c = c_(["char buf[65536];",
                "while ((n = read(f, buf, N)) > 0)",
                "    write(s, buf, n);"], 16, head="example (hand-written)")
        c.move_to([4.35, 1.95, 0])
        p = Path_()
        h1 = h_disk(p)
        h2 = p.hop(p.pc.get_top(), p.buf.get_left(), RED, "copy 1 (CPU)", [-2.9, 1.2, 0])
        h3 = p.hop(p.buf.get_right(), p.sk.get_top(), RED, "copy 2 (CPU)", [3.0, 0.95, 0])
        h4 = h_nic(p)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(p.all))
        self.L(1, anim_hop(h1), Indicate(p.pc, color=BLUE))
        self.L(2, anim_hop(h2), Create(x := hl(c.lines[1], RED)))
        self.L(3, anim_hop(h3), Transform(x, hl(c.lines[2], RED)))
        self.L(4, anim_hop(h4), FadeOut(x))
        s = chip("2 CPU copies; the program never reads the bytes", RED, 20)
        s.move_to([0, BOTTOM_CHIP, 0])
        self.L(5, up(s), Indicate(h2[1], color=RED), Indicate(h3[1], color=RED))


# ---------------------------------------------------------------- why it matters
class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("Why copies matter")
        items = chips(["CPU time, in proportion to the bytes: for a file server, most of the work",
                       "memory bandwidth, and useful data pushed out of the CPU caches",
                       "2 syscalls per chunk: 64 KiB chunks x 128 MiB = 4096 calls",
                       "zero copy: the CPU never copies the payload, only descriptors move"], BLUE, 21)
        for ch, col in zip(items, (RED, YELLOW, PURPLE, GREEN)):
            ch[0].set_stroke(col)
        fit(items, top=2.3)
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, up(items[i]))


# ---------------------------------------------------------------- mmap + write
class Mmap(Sec):
    SID = "mmap"

    def body(self):
        t = title("mmap, then write")
        c = c_(["p = mmap(NULL, size, PROT_READ,",
                "         MAP_PRIVATE, f, 0);",
                "write(s, p + off, CHUNK);"], 16, head="example (hand-written)")
        c.move_to([4.35, 1.95, 0])
        p = Path_()
        mp = T("the mapping = the page cache pages", 18, YELLOW).move_to([-1.2, 1.5, 0])
        h1 = h_disk(p)
        h3 = p.hop(p.pc.get_right(), p.sk.get_left(), RED, "the one CPU copy", [0, -0.45, 0])
        h4 = h_nic(p)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(VGroup(p.bands, p.tags, p.disk, p.pc, p.sk, p.nic)), anim_hop(h1))
        self.L(1, FadeIn(mp), Create(x := hl(VGroup(*c.lines[0:2]), YELLOW)))
        self.L(2, anim_hop(h3), Transform(x, hl(c.lines[2], RED)))
        s = chip("1 CPU copy instead of 2", YELLOW, 21).move_to([0, BOTTOM_CHIP, 0])
        self.L(3, anim_hop(h4), FadeOut(x), up(s))
        s2 = chip("costs: setup, page faults, SIGBUS on truncate", RED, 20).move_to(s)
        self.L(4, FadeOut(s), up(s2))


# ---------------------------------------------------------------- sendfile
class Sendfile(Sec):
    SID = "sendfile"

    def body(self):
        t = title("sendfile(2)")
        c = c_(["#include <sys/sendfile.h>",
                "ssize_t sendfile(int out_fd, int in_fd, off_t *offset, size_t count);"],
               20, head="man 2 sendfile (synopsis)")
        q = T("\"Because this copying is done within the kernel, sendfile() is more\n"
              "efficient than the combination of read(2) and write(2)\"", 20, BLUE)
        q2 = T("man-pages 6.7, sendfile(2)", 16, DIM)
        a = chip("in_fd: must support mmap-like operations (a file), not a socket", PURPLE, 20)
        b = chip("out_fd: a socket, or since Linux 2.6.33 any file", PURPLE, 20)
        d = chip("no user buffer: you never see the data", GREEN, 20)
        e = chip("may send less than asked: loop;  at most 0x7ffff000 bytes per call", YELLOW, 20)
        f = chip("header first? TCP_CORK, then sendfile (the man page's advice)", BLUE, 20)
        g = VGroup(c, VGroup(q, q2).arrange(DOWN, buff=0.08), a, b, d, e, f).arrange(DOWN, buff=0.2)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(q), FadeIn(q2))
        self.L(2, up(a), up(b))
        self.L(3, up(d))
        self.L(4, up(e))
        self.L(5, up(f))


# ---------------------------------------------------------------- scatter-gather
class Sg(Sec):
    SID = "sg"

    def body(self):
        t = title("sendfile: the socket points at the page cache")
        p = Path_()
        p.buf.set_opacity(0.25)
        h1 = h_disk(p)
        self.add(t)
        self.L(0, FadeIn(p.all), anim_hop(h1))
        fr = VGroup(*[Rectangle(width=0.5, height=0.35, color=PURPLE, fill_color=PANEL, fill_opacity=1)
                      for _ in range(4)]).arrange(RIGHT, buff=0.08)
        fr.next_to(p.sk, UP, buff=0.2)
        frl = T("fragments: page references", 17, PURPLE).next_to(fr, RIGHT, buff=0.15)
        self.L(1, FadeIn(fr), FadeIn(frl))
        ref = DashedLine(p.pc.get_right() + RIGHT * 0.1, p.sk.get_left() + LEFT * 0.1, color=BLUE, stroke_width=4)
        rl = T("references, no bytes", 17, BLUE).next_to(ref, UP, buff=0.15)
        self.L(2, Create(ref), FadeIn(rl))
        h4 = p.hop(p.pc.get_bottom(), p.nic.get_left(), GREEN, "scatter-gather DMA + checksum offload", [0.6, -1.55, 0])
        self.L(3, anim_hop(h4))
        s = chip("CPU: headers only;  no SG card: one kernel copy", GREEN, 20).move_to([0, BOTTOM_CHIP, 0])
        self.L(4, up(s))
        s2 = chip("keep the file unchanged until it is consumed", RED, 20).move_to(s)
        self.L(5, FadeOut(s), up(s2), Indicate(p.pc, color=RED))


# ---------------------------------------------------------------- splice
class Splice(Sec):
    SID = "splice"

    def body(self):
        t = title("splice(2): through a pipe")
        q = T("\"moves data between two file descriptors without copying between\n"
              "kernel address space and user address space\"  (splice(2))", 19, BLUE)
        f = box("file", 2.0, 0.8, BLUE, size=22)
        pp = box("pipe", 2.6, 0.8, YELLOW, size=22, sub="page references")
        s = box("socket", 2.0, 0.8, PURPLE, size=22)
        row = VGroup(f, pp, s).arrange(RIGHT, buff=1.4)
        g = fit(VGroup(q, row).arrange(DOWN, buff=0.7), top=2.4)
        a1 = arrow(f, pp, GREEN)
        a2 = arrow(pp, s, GREEN)
        l1 = T("splice 1", 17, GREEN).next_to(a1, UP, buff=0.1)
        l2 = T("splice 2", 17, GREEN).next_to(a2, UP, buff=0.1)
        one = chip("one end must be a pipe", YELLOW, 20).next_to(g, DOWN, buff=0.4)
        five = chip("since Linux 5.12, sendfile to a pipe is a splice", BLUE, 20).move_to(one)
        more = chip("also socket -> file, socket -> socket (proxies);  cost: 2 calls per chunk", PURPLE, 20).move_to(one)
        self.add(t)
        self.L(0, FadeIn(q))
        self.L(1, FadeIn(row), up(one))
        self.L(2, GrowArrow(a1), FadeIn(l1), GrowArrow(a2), FadeIn(l2))
        self.L(3, Indicate(pp, color=YELLOW))
        self.L(4, FadeOut(one), up(five))
        self.L(5, FadeOut(five), up(more))


# ---------------------------------------------------------------- MSG_ZEROCOPY
class Zerocopy(Sec):
    SID = "zerocopy"

    def body(self):
        t = title("MSG_ZEROCOPY: your own memory")
        q = chip("data built by your program, not in a file?", YELLOW, 21)
        v = chip("TCP since Linux 4.14 (recalled)", DIM, 20)
        c = c_(["int one = 1;",
                "setsockopt(s, SOL_SOCKET, SO_ZEROCOPY, &one, sizeof one);",
                "send(s, buf, len, MSG_ZEROCOPY);"], 20, head="docs.kernel.org/networking/msg_zerocopy (simplified)")
        pin = chip("the kernel pins your pages; the card reads them by DMA", GREEN, 20)
        dont = chip("send() returns while the card may still read buf: do not touch it", RED, 20)
        th = chip("doc: generally only effective for writes over ~10 KB", BLUE, 20)
        fit(VGroup(q, v, c, pin, dont, th).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, up(q))
        self.L(1, up(v))
        self.L(2, FadeIn(c), Create(x := hl(VGroup(*c.lines[0:3]), YELLOW)))
        self.L(3, up(pin), FadeOut(x))
        self.L(4, up(dont))
        self.L(5, up(th))


# ---------------------------------------------------------------- completions
class Completions(Sec):
    SID = "completions"

    def body(self):
        t = title("Completions on the error queue")
        sends = VGroup(*[box(f"send #{i}", 1.6, 0.7, YELLOW, size=18) for i in range(5)]).arrange(RIGHT, buff=0.2)
        eq = box("error queue: recvmsg(s, &msg, MSG_ERRQUEUE)   never blocks", 9.4, 0.8, BLUE, size=20)
        rng = box("ee_info = 0  ..  ee_data = 2   (inclusive): #0, #1, #2 done", 9.4, 0.8, GREEN, size=20)
        cp = chip("ee_code & SO_EE_CODE_ZEROCOPY_COPIED: the kernel copied after all", PURPLE, 19)
        nb = chip("ENOBUFS: too many pinned pages (optmem_max or the locked-memory ulimit)", RED, 19)
        g = fit(VGroup(eq, sends, rng, cp, nb).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(eq))
        self.L(2, LaggedStart(*[up(s) for s in sends], lag_ratio=0.2, run_time=1.2))
        self.L(3, FadeIn(rng), *[Indicate(s, color=GREEN) for s in sends[:3]])
        self.L(4, up(cp))
        self.L(5, up(nb))


# ---------------------------------------------------------------- code
class Code1(Sec):
    SID = "code1"

    def body(self):
        t = title("The demo: zc.c")
        rx = c_(src("if (fork() == 0)", "_exit(got != size);"), 16, head="demo/zc.c (excerpt: receiver)")
        rw = c_(src("if (strcmp(mode, \"rw\")", "munmap(p, size);"), 16, head="demo/zc.c (excerpt: rw and mmap)")
        sf = c_(src("} else if (strcmp(mode, \"sendfile\")", "calls++;"), 16, head="demo/zc.c (excerpt: sendfile)")
        rs = c_(["getrusage(RUSAGE_SELF, &r0);", "double t0 = now_s();"], 16, head="demo/zc.c (excerpt)")
        left = VGroup(rx, rs).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(VGroup(left, rw).arrange(RIGHT, buff=0.3, aligned_edge=UP))
        sf.move_to(rw, aligned_edge=UP + LEFT)
        if sf.get_right()[0] > 6.9:
            sf.scale_to_fit_width(6.9 - sf.get_left()[0]).move_to(rw, aligned_edge=UP + LEFT)
        self.add(t)
        self.L(0, FadeIn(rx), FadeIn(rs), FadeIn(rw))
        rxs = src("if (fork() == 0)", "_exit(got != size);")
        rws = src("if (strcmp(mode, \"rw\")", "munmap(p, size);")
        i = next(k for k, l in enumerate(rxs) if "MSG_TRUNC" in l)
        j = next(k for k, l in enumerate(rws) if "\"mmap\"" in l)
        self.L(1, Create(x := hl(rx.lines[i], GREEN)))
        self.L(2, Transform(x, hl(VGroup(*rs.lines), BLUE)))
        self.L(3, Transform(x, hl(VGroup(*rw.lines[0:j]), RED)))
        self.L(4, Transform(x, hl(VGroup(*rw.lines[j:]), YELLOW)))
        self.L(5, FadeOut(x), FadeOut(rw), FadeIn(sf), Create(hl(VGroup(*sf.lines), GREEN)))


class Code2(Sec):
    SID = "code2"

    def body(self):
        t = title("zc.c: splice and MSG_ZEROCOPY")
        sp_src = src("} else if (strcmp(mode, \"splice\")", "} else if (strcmp(mode, \"zerocopy\")")[:-1]
        zc_src = src("} else if (strcmp(mode, \"zerocopy\")", "munmap(p, size);")
        sp = c_(sp_src, 16, head="demo/zc.c (excerpt: splice)")
        zc = c_(zc_src, 16, head="demo/zc.c (excerpt: zerocopy)")
        fit(sp)
        fit(zc)

        def at(lines, s):
            return next(k for k, l in enumerate(lines) if s in l)
        self.add(t)
        self.L(0, FadeIn(sp), Create(x := hl(VGroup(*sp.lines[at(sp_src, "splice(f"):at(sp_src, "splice(pp[0]") + 1]), GREEN)))
        self.L(1, Transform(x, hl(sp.lines[at(sp_src, "splice(f")], YELLOW)))
        self.L(2, FadeOut(sp), FadeOut(x), FadeIn(zc),
               Create(y := hl(VGroup(*zc.lines[at(zc_src, "SO_ZEROCOPY"):at(zc_src, "MSG_ZEROCOPY);") + 1]), YELLOW)))
        self.L(3, Transform(y, hl(zc.lines[at(zc_src, "zc_done += zc_completions(s, 0")], BLUE)))
        self.L(4, Transform(y, hl(VGroup(*zc.lines[at(zc_src, "ENOBUFS"):at(zc_src, "continue;") + 1]), RED)))
        self.L(5, Transform(y, hl(VGroup(*zc.lines[at(zc_src, "while (zc_done < zc_sends)"):at(zc_src, "munmap(p, size);") + 1]), GREEN)))


# ---------------------------------------------------------------- results
R2 = run(LOOP, 1)


def parse(lines):
    rows = []
    for l in lines:
        w = l.split()
        if w and w[0] in ("rw", "mmap", "sendfile", "splice", "zerocopy"):
            rows.append((w[0], float(w[4]), float(w[10]), float(w[13])))
    return rows


def bars(rows, k, unit, scale, color_of):
    g = VGroup()
    for r in rows:
        v = r[k]
        lab = T(r[0], 20, FG, mono=True)
        bar = Rectangle(width=max(0.05, v * scale), height=0.42, color=color_of(r[0]),
                        fill_color=color_of(r[0]), fill_opacity=0.8, stroke_width=0)
        val = T(f"{v:g} {unit}", 18, FG)
        lab.move_to([-4.6, 0, 0], aligned_edge=RIGHT)
        bar.move_to([-4.3, 0, 0], aligned_edge=LEFT)
        val.next_to(bar, RIGHT, buff=0.15)
        g.add(VGroup(lab, bar, val))
    g.arrange(DOWN, buff=0.18, aligned_edge=LEFT)
    return g


def col(m):
    return {"rw": RED, "mmap": YELLOW, "sendfile": GREEN, "splice": GREEN, "zerocopy": PURPLE}[m]


class Results(Sec):
    SID = "results"

    def body(self):
        t = title("128 MiB over loopback, five ways")
        a = tm(cmd(LOOP, 1), 16, head=ENV + "  (2nd of 3 runs)")
        rows = parse(R2)
        b = bars(rows, 1, "ms", 0.045, col)
        bl = T("wall time, 2nd run (shorter is better)", 18, DIM)
        bg = VGroup(bl, b).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        fit(VGroup(a, bg).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(bl))
        self.L(1, FadeIn(b[0]), Create(x := hl(a.lines[1], RED)))
        self.L(2, FadeIn(b[1]), Transform(x, hl(a.lines[2], YELLOW)))
        self.L(3, FadeIn(b[2]), Transform(x, hl(a.lines[3], GREEN)))
        self.L(4, FadeIn(b[3]), Transform(x, hl(a.lines[4], GREEN)))
        self.L(5, FadeIn(b[4]), Transform(x, hl(VGroup(*a.lines[5:7]), PURPLE)))


class Results2(Sec):
    SID = "results2"

    def body(self):
        t = title("Where the time goes: system time")
        runs = [parse(run(LOOP, n)) for n in range(3)]
        hdr = VGroup(*[T(s, 18, DIM) for s in ("mode", "wall ms (3 runs)", "user ms", "sys ms (3 runs)")])
        rows = VGroup()
        for i, m in enumerate(("rw", "mmap", "sendfile", "splice", "zerocopy")):
            wall = "  ".join(f"{r[i][1]:.0f}" for r in runs)
            usr = "  ".join(f"{r[i][2]:.0f}" for r in runs)
            sy = "  ".join(f"{r[i][3]:.0f}" for r in runs)
            rows.add(VGroup(T(m, 20, col(m), mono=True), T(wall, 20, FG, mono=True),
                            T(usr, 20, FG, mono=True), T(sy, 20, FG, mono=True)))
        tab = VGroup(hdr, *rows)
        xs = [-4.6, -1.6, 1.4, 4.2]
        for r in tab:
            for j, cell in enumerate(r):
                cell.move_to([xs[j], 0, 0])
        tab.arrange(DOWN, buff=0.22)
        for r in tab:
            for j, cell in enumerate(r):
                cell.set_x(xs[j])
        src_l = T("numbers from demo/out.txt, rounded to whole ms; measured on a small VPS", 16, DIM)
        n1 = chip("user time ~0 everywhere: the work is in the kernel", BLUE, 20)
        n2 = chip("loopback: part of the receive path runs on the sender's CPU too", YELLOW, 20)
        n3 = chip("a real card would most likely widen the gap (DMA does the rest)", GREEN, 20)
        fit(VGroup(tab, src_l, n1, n2, n3).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(tab), FadeIn(src_l))
        self.L(1, Create(x := hl(VGroup(*[r[2] for r in tab]), BLUE)), up(n1))
        self.L(2, Transform(x, hl(rows[0][3], RED)))
        self.L(3, Transform(x, hl(VGroup(rows[2][3], rows[3][3]), GREEN)))
        self.L(4, FadeOut(x), up(n2))
        self.L(5, up(n3))


# ---------------------------------------------------------------- strace
S_RW = "strace -s 0 -e trace=read,write ./zc rw big.bin 2>&1 | grep -E '^(read\\(3|write\\(5)' | head -4"
S_SF = "strace -e signal=none -e trace=sendfile ./zc sendfile big.bin 2>&1"
S_SP = "strace -e trace=splice ./zc splice big.bin 2>&1 | head -4"
S_C1 = "strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc rw big.bin 2>&1 | tail -6"
S_C2 = "strace -c -e trace=read,write,sendfile,splice,sendto,recvmsg ./zc zerocopy big.bin 2>&1 | tail -8"


class Strace1(Sec):
    SID = "strace1"

    def body(self):
        t = title("strace: what each mode asks for")
        a = tm(cmd(S_RW), 16)
        b = tm(cmd(S_SF)[:2], 16, head=ENV + "  (shortened: zc's own output left out)")
        c = tm(cmd(S_SP), 16)
        d = tm(cmd(S_C1), 16)
        g = fit(VGroup(a, b, c).arrange(DOWN, buff=0.25))
        fit(d)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[2:5]), YELLOW)))
        self.L(2, Transform(x, hl(a.lines[1], DIM)))
        self.L(3, FadeIn(b), Transform(x, hl(b.lines[1], GREEN)))
        self.L(4, FadeIn(c), Transform(x, hl(VGroup(*c.lines[1:3]), GREEN)))
        self.L(5, FadeOut(g), FadeOut(x), FadeIn(d), Create(hl(VGroup(*d.lines[3:5]), RED)))


class Loopback(Sec):
    SID = "loopback"

    def body(self):
        t = title("The surprise: MSG_ZEROCOPY over loopback")
        a = tm(cmd(LOOP, 1)[5:7], 16, head="./zc zerocopy big.bin  (2nd run, its two lines)")
        q = T("\"all packets generated with MSG_ZEROCOPY that are looped to a local\n"
              "socket will incur a deferred copy\"  (kernel doc, msg_zerocopy)", 19, BLUE)
        why = chip("a local receiver may never read: pinned pages could stay pinned forever", YELLOW, 20)
        d = tm(cmd(S_C2), 16)
        no = chip("doc: a local test between two processes will not show any improvement", RED, 20)
        g = fit(VGroup(a, q, why).arrange(DOWN, buff=0.3))
        h = fit(VGroup(d, no).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(a.lines[1], PURPLE)))
        self.L(2, FadeIn(q))
        self.L(3, up(why))
        self.L(4, FadeOut(g), FadeOut(x), FadeIn(d), Create(y := hl(d.lines[4], RED)))
        self.L(5, up(no))


# ---------------------------------------------------------------- where used
class Where(Sec):
    SID = "where"

    def body(self):
        t = title("Where it is used")
        items = chips(["static files: nginx `sendfile on;`",
                       "Kafka: log segments to consumers with sendfile (Java transferTo)",
                       "TLS: the CPU must encrypt; kernel TLS lets sendfile work again",
                       "proxies: splice socket -> pipe -> socket, never reading the data",
                       "MSG_ZEROCOPY: big buffers you built; io_uring zero-copy send (~6.0)"], BLUE, 21)
        for ch, c in zip(items, (GREEN, BLUE, YELLOW, PURPLE, RED)):
            ch[0].set_stroke(c)
        fit(items, top=2.3)
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, up(items[i]))


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = chips(["ignoring short transfers: sendfile, splice and send can all stop early",
                       "changing the file or buffer before the kernel is done with it",
                       "MSG_ZEROCOPY for small writes (under ~10 KB it is slower)",
                       "benchmarking zero copy over loopback",
                       "no fallback: sendfile EINVAL or ENOSYS -> read + write"], RED, 21)
        fit(items, top=2.3)
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, up(items[i]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("read + write", "2 CPU copies through a buffer you never read", RED),
                ("mmap + write", "1 copy; page faults and SIGBUS risks", YELLOW),
                ("sendfile", "socket points at the page cache; card DMAs it", GREEN),
                ("splice / MSG_ZEROCOPY", "via a pipe / your pinned pages + error queue", PURPLE),
                ("measured", "sendfile ~3x read+write; MSG_ZEROCOPY slower on loopback", BLUE)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 3.6, 0.7, c, size=20), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        nx = chip("Next in networking  ·  net04: a non-blocking TCP server on epoll", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(g[0]))
        self.L(2, up(g[1]), up(g[2]))
        self.L(3, up(g[3]))
        self.L(4, up(g[4]))
        self.L(5, up(nx))
