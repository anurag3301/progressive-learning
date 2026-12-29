"""linux05 scenes. Terminal output is copied from demo/out.txt (a real run of demo/run.sh on WSL2,
Ubuntu 24.04, gcc 13.3, strace 6.8); code panels are excerpts of the demo files."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (WSL2: Ubuntu 24.04, gcc 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def c_(lines, name, size=22, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}", language="c")


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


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


def tube(w=4.4, h=0.9, color=YELLOW):
    """The pipe: a tube open on both sides."""
    r = Rectangle(width=w, height=h, stroke_width=0, fill_color=color, fill_opacity=0.12)
    return VGroup(r, Line(r.get_corner(UP + LEFT), r.get_corner(UP + RIGHT), color=color, stroke_width=5),
                  Line(r.get_corner(DOWN + LEFT), r.get_corner(DOWN + RIGHT), color=color, stroke_width=5))


def marbles(s, size=0.55, color=GREEN):
    return cells(list(s), w=size, h=size, color=color, size=20)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  05", 20, BLUE, weight="BOLD")
        big = T("What does the bar do?", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        l = row(T("ls /etc", 44, BLUE, mono=True), T("|", 60, YELLOW, mono=True, weight="BOLD"),
                T("wc -l", 44, GREEN, mono=True), buff=0.6)
        tp = row(chip("build it in C", GREEN, 24), chip("one famous mistake", RED, 24), buff=0.6)
        fit(stack(kick, big, bar, l, tp, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(l[0]), FadeIn(l[1]), FadeIn(l[2]))
        self.L(2, GrowFromEdge(bar, LEFT))
        self.L(3)
        self.L(4, Indicate(l[1], color=YELLOW))
        self.L(5, up(tp[0]))
        self.L(6, up(tp[1]))


class Tube(Sec):
    SID = "tube"

    def body(self):
        t = title("A pipe is a tube")
        p = tube(5.4, 1.1)
        wl, rl = T("write here", 24, BLUE), T("read here", 24, GREEN)
        r = row(wl, p, rl, buff=0.9)
        k = chip("a small piece of memory inside the kernel", YELLOW, 24)
        fit(stack(r, k, buff=1.0))
        m = marbles("cba").move_to(p)
        m0 = m.copy().next_to(p, LEFT, buff=0.1).set_opacity(0)
        a = Line(p.get_left() + LEFT * 0.75, p.get_left() + LEFT * 0.1, color=BLUE, stroke_width=5).add_tip(tip_length=0.2)
        b = Line(p.get_right() + RIGHT * 0.1, p.get_right() + RIGHT * 0.75, color=GREEN, stroke_width=5).add_tip(tip_length=0.2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, [FadeIn(wl), Create(a)], FadeIn(m, target_position=m0), [FadeIn(rl), Create(b)])
        self.L(3, m.animate.shift(RIGHT * 1.5))
        self.L(4, up(k))
        self.L(5, Indicate(m, color=GREEN))
        self.L(6)
        self.L(7)


class First(Sec):
    SID = "first"

    def body(self):
        t = title("The smallest pipe")
        c = c_(["int fd[2];", "pipe(fd);", 'write(fd[1], "hello", 5);', "read(fd[0], buf, sizeof buf);"],
               "basic.c", 23, " (shortened)")
        p = tm(["$ ./basic", "pipe() gave read end fd[0]=3, write end fd[1]=4", 'write(fd[1], "hello", 5) = 5',
                'read(fd[0], buf, 16) = 5: "hello"'], 23, SHORT)
        fit(stack(c, p, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(2, FadeIn(p), show(p, 1))
        # "pipe() gave read end fd[0]=3, write end fd[1]=4": outline characters 12-28, then 30-47
        ln = p.lines[1]

        def cut(a, b, col):
            m = Rectangle(width=ln.width * (b - a) / 47, height=ln.height)
            return hl(m.move_to([ln.get_left()[0] + ln.width * (a + b) / 94, ln.get_y(), 0]), col, 0.05)
        self.L(3, Create(q := cut(12, 28, GREEN)))
        self.L(4, Transform(q, cut(30, 47, BLUE)))
        self.L(5, [FadeOut(q), Transform(h, hl(c.lines[2], BLUE))], show(p, 2))
        self.L(6, Transform(h, hl(c.lines[3], GREEN)), show(p, 3))
        self.L(7, Create(hl(p.lines[3], GREEN)))
        self.L(8, FadeOut(h))


class Fork(Sec):
    SID = "fork"

    def body(self):
        t = title("Two processes, one tube")
        a = box("the writer", 3.0, 1.3, BLUE, size=24)
        b = box("the reader", 3.0, 1.3, GREEN, size=24, sub="a copy, made by fork", subsize=15)
        p = tube(3.6, 0.9)
        a.move_to([-4.6, 1.2, 0])
        b.move_to([4.6, 1.2, 0])
        p.move_to([0, -1.2, 0])
        L_, R_ = p.get_left(), p.get_right()

        def ln(m, end, c, dx):
            return Line(m.get_bottom() + RIGHT * dx, end, color=c, stroke_width=5)
        aw, ar = ln(a, L_ + LEFT * 0.1, BLUE, -0.5), ln(a, R_ + RIGHT * 0.1 + UP * 0.45, DIM, 1.0)
        br, bw = ln(b, R_ + RIGHT * 0.1, GREEN, 0.5), ln(b, L_ + LEFT * 0.1 + UP * 0.45, DIM, -1.0)
        lw, lr = T("write end", 18, BLUE).next_to(p, DOWN, buff=0.15).align_to(p, LEFT), \
            T("read end", 18, GREEN).next_to(p, DOWN, buff=0.15).align_to(p, RIGHT)
        self.add(t)
        self.L(0, FadeIn(a), [FadeIn(p), FadeIn(lw), FadeIn(lr)], [Create(aw), Create(ar)])
        self.L(1)
        self.L(2, FadeIn(b))
        self.L(3, [Create(br), Create(bw)])
        self.L(4, [Indicate(ar, color=YELLOW), Indicate(bw, color=YELLOW)])
        self.L(5)
        self.L(6, FadeOut(ar))
        self.L(7, FadeOut(bw))
        self.L(8, Indicate(p, color=YELLOW))
        self.L(9)


class Plan(Sec):
    SID = "plan"

    def body(self):
        t = title("Our plan")
        ls = box("ls", 2.8, 1.4, BLUE, size=34)
        wc = box("wc", 2.8, 1.4, GREEN, size=34)
        p = tube(3.4, 0.9)
        r = row(ls, p, wc, buff=1.3)
        s = row(chip("1 = standard output", BLUE, 23), chip("0 = standard input", GREEN, 23), buff=2.2)
        n = T("same programs, other plugs", 28, YELLOW)
        fit(stack(r, s, n, buff=0.7))
        a1, a2 = arrow(ls, p, BLUE, how="right"), arrow(p, wc, GREEN, how="right")
        scr = T("screen", 24, DIM).move_to(p.get_center() + LEFT * 0.8)
        kb = T("keyboard", 24, DIM).move_to(p.get_center() + RIGHT * 0.9)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ls))
        self.L(2, FadeIn(wc))
        self.L(3, FadeIn(scr), GrowArrow(a1))
        self.L(4, FadeIn(kb), GrowArrow(a2))
        self.L(5, FadeIn(s))
        self.L(6, up(n))
        self.L(7, [FadeOut(scr), FadeOut(kb)], FadeIn(p))
        self.L(8)


class Plug(Sec):
    SID = "plug"

    def body(self):
        t = title("Plugging in the pipe: dup2")
        s = box("1", 1.6, 1.3, BLUE, size=40)
        scr = box("the screen", 3.4, 0.9, DIM, size=24)
        pi = box("the pipe", 3.4, 0.9, YELLOW, size=24, sub="writing end", subsize=15)
        r = row(s, stack(scr, pi, buff=0.4), buff=2.4)
        c = c_(["dup2(fd[1], STDOUT_FILENO);", "close(fd[0]);", "close(fd[1]);"], "lswc.c", 24)
        fit(stack(r, c, buff=0.6))
        a1 = Line(s.get_right() + RIGHT * 0.1, scr.get_left() + LEFT * 0.1, color=DIM, stroke_width=6)
        a2 = Line(s.get_right() + RIGHT * 0.1, pi.get_left() + LEFT * 0.1, color=YELLOW, stroke_width=6)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, FadeIn(scr), Create(a1))
        self.L(3, FadeOut(a1), FadeIn(pi), Create(a2))
        self.L(4, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(5, Indicate(pi, color=YELLOW))
        self.L(6, Transform(h, hl(VGroup(*c.lines[1:3]), RED)))
        self.L(7, FadeOut(h))


class Exec(Sec):
    SID = "exec"

    def body(self):
        t = title("And then: become ls")
        c1 = c_(["dup2(fd[1], STDOUT_FILENO);", "close(fd[0]);", "close(fd[1]);", 'execlp("ls", "ls", "/etc", NULL);'],
                "lswc.c, child 1", 19, " (shortened)")
        c2 = c_(["dup2(fd[0], STDIN_FILENO);", "close(fd[0]);", "close(fd[1]);", 'execlp("wc", "wc", "-l", NULL);'],
                "lswc.c, child 2", 19, " (shortened)")
        ls, wc, p = box("ls", 2.2, 1.0, BLUE, size=28), box("wc", 2.2, 1.0, GREEN, size=28), tube(3.0, 0.8)
        r = row(ls, p, wc, buff=1.1)
        n = T("the parent closes both ends, and waits", 22, DIM)
        fit(stack(row(c1, c2, buff=0.5), r, n, buff=0.5))
        a1, a2 = arrow(ls, p, BLUE, how="right"), arrow(p, wc, GREEN, how="right")
        self.add(t)
        self.L(0, FadeIn(c1), Create(h := hl(c1.lines[3])))
        self.L(1)
        self.L(2, FadeIn(ls))
        self.L(3, FadeIn(p), GrowArrow(a1))
        self.L(4, FadeOut(h), FadeIn(c2))
        self.L(5, Create(h2 := hl(c2.lines[0], GREEN)), GrowArrow(a2), FadeIn(wc))
        self.L(6, FadeOut(h2), up(n))
        self.L(7)


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Does it work?")
        p = tm(["$ ls /etc | wc -l", "192", "$ ./lswc", "192", "ls exited with 0", "wc exited with 0"], 22)
        q = tm(["== pid 1238", "dup2(4, 1) = 1", 'execve("/usr/bin/ls", ...) = 0',
                "== pid 1239", "dup2(3, 0) = 0", 'execve("/usr/bin/wc", ...) = 0'], 22, "strace -ff ./lswc  # shortened")
        fit(row(p, q, buff=0.6))
        hide(p)
        hide(q, 0)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2, 4), Create(h := hl(p.lines[3], GREEN)))
        self.L(3, FadeOut(h), FadeIn(q))
        self.L(4, show(q, 0, 3), Create(h2 := hl(q.lines[1], BLUE)))
        self.L(5, show(q, 3, 6), Transform(h2, hl(q.lines[4], GREEN)))
        self.L(6, FadeOut(h2))
        self.L(7, show(p, 4, 6))
        self.L(8)


class When(Sec):
    SID = "when"

    def body(self):
        t = title("How does the reader know it's over?")
        p = tube(4.6, 1.0)
        wc = box("wc", 2.4, 1.2, GREEN, size=30)
        w = stack(*[chip("a writing end", BLUE, 21) for _ in range(3)], buff=0.3)
        r = row(w, p, wc, buff=1.2)
        n = chip("the end = EVERY writing end is closed", YELLOW, 27)
        fit(stack(r, n, buff=0.9))
        e = T("empty", 24, DIM).move_to(p)
        ar = arrow(p, wc, GREEN, how="right")
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(wc), GrowArrow(ar))
        self.L(2)
        self.L(3, FadeIn(e))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(w))
        self.L(8, *[x.animate.set_opacity(0.12) for x in w])
        self.L(9, up(n))


class Hang(Sec):
    SID = "hang"

    def body(self):
        t = title("The famous mistake")
        p = tm(["$ ./eof", "parent: wrote 23 bytes and closed its write end", "child: read 23 bytes",
                "child: read returned 0 -> EOF after 23 bytes", "parent: child exited"], 21)
        q = tm(["$ timeout 3 ./eof leak; echo \"exit status $?\"", "parent: wrote 23 bytes and closed its write end",
                "child: read 23 bytes", "exit status 124"], 21)
        fit(stack(p, q, buff=0.4, aligned_edge=LEFT))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2))
        self.L(3)
        self.L(4, show(p, 3, 5), Create(h := hl(p.lines[3], GREEN)))
        self.L(5, FadeOut(h), FadeIn(q))
        self.L(6, show(q, 1, 3))
        self.L(7)
        self.L(8, show(q, 3), Create(hl(q.lines[3], RED)))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Waiting for itself")
        a = box("parent", 2.6, 1.2, BLUE, size=26, sub="done, closed", subsize=16)
        p = tube(3.6, 0.9)
        b = box("child", 2.6, 1.2, GREEN, size=26, sub="reading", subsize=16)
        r = row(a, p, b, buff=1.3)
        c = c_(["close(fd[1]);     // drop our copy of the write end"], "eof.c, in the child", 23)
        fit(stack(r, c, buff=1.5))
        a1, a2 = arrow(a, p, BLUE, how="right"), arrow(p, b, GREEN, how="right")
        y = p.get_bottom()[1] - 0.45
        loop = VGroup(Line(b.get_bottom(), [b.get_x(), y - 0.1, 0], color=RED, stroke_width=5),
                      Line([b.get_x(), y - 0.1, 0], [p.get_left()[0] - 0.2, y - 0.1, 0], color=RED, stroke_width=5),
                      Line([p.get_left()[0] - 0.2, y - 0.1, 0], [p.get_left()[0] - 0.2, p.get_bottom()[1] + 0.1, 0], color=RED, stroke_width=5))
        ll = T("the forgotten writing end", 20, RED).next_to(loop, DOWN, buff=0.12)
        self.add(t)
        self.L(0, [FadeIn(p), FadeIn(b)], GrowArrow(a2))
        self.L(1, FadeIn(a), GrowArrow(a1), [FadeOut(a1), a.animate.set_opacity(0.35)])
        self.L(2, [Create(x, run_time=0.8) for x in loop])
        self.L(3, FadeIn(ll))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, Indicate(ll, color=RED))
        self.L(8, FadeIn(c), Create(hl(c.lines[0], GREEN)))


class Full(Sec):
    SID = "full"

    def body(self):
        t = title("A fast writer and a slow reader")
        a = box("writer", 2.6, 1.2, BLUE, size=26)
        p = tube(4.4, 0.95)
        b = box("reader", 2.6, 1.2, GREEN, size=26)
        r = row(a, p, b, buff=1.1)
        n = chip("the fast one waits for the slow one", YELLOW, 25)
        fit(stack(r, n, buff=1.2))
        a1, a2 = arrow(a, p, BLUE, how="right"), arrow(p, b, GREEN, how="right")
        m = marbles("       ", 0.58).move_to(p)
        z1 = T("sleeps", 22, DIM).next_to(b, DOWN, buff=0.15)
        z2 = T("sleeps", 22, DIM).next_to(a, DOWN, buff=0.15)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(p), FadeIn(b)], [GrowArrow(a1), GrowArrow(a2)])
        self.L(2, FadeIn(z1))
        self.L(3, FadeOut(z1), FadeIn(m), FadeIn(z2))
        self.L(4, VGroup(*m[4:]).animate.set_opacity(0), FadeOut(z2))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(p, color=YELLOW))


class Size(Sec):
    SID = "size"

    def body(self):
        t = title("How much fits?")
        c = c_(["pipe2(fd, O_NONBLOCK);", 'while (write(fd[1], "x", 1) == 1)', "    total++;"],
               "capacity.c", 23, " (simplified)")
        p = tm(["$ ./capacity", "write -> Resource temporarily unavailable after 65536 bytes"], 22, SHORT)
        n = T("65,536 bytes = 64 KiB", 32, YELLOW, weight="BOLD")
        fit(stack(c, p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(VGroup(*c.lines[1:3]))))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[0], BLUE)))
        self.L(4, FadeOut(h), FadeIn(p), show(p, 1))
        self.L(5, up(n))
        self.L(6)
        self.L(7)


class Gone(Sec):
    SID = "gone"

    def body(self):
        t = title("Nobody is reading any more")
        a = box("writer", 2.6, 1.0, BLUE, size=26)
        p = tube(3.8, 0.8)
        b = box("reader", 2.6, 1.0, GREEN, size=26)
        r = row(a, p, b, buff=1.1)
        q = tm(["$ ./sigpipe; echo \"exit status $?\"", "writing to a pipe with no reader...", "exit status 141",
                "$ ./sigpipe ignore", "writing to a pipe with no reader...", "write returned -1, errno 32 (Broken pipe)"], 20, SHORT)
        fit(stack(r, q, buff=0.65))
        s = T("SIGPIPE", 24, RED, weight="BOLD").next_to(a, DOWN, buff=0.12)
        a1 = arrow(a, p, BLUE, how="right")
        hide(q)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(p), FadeIn(b)], FadeOut(b))
        self.L(1, GrowArrow(a1))
        self.L(2)
        self.L(3, FadeIn(s))
        self.L(4)
        self.L(5, FadeIn(q), show(q, 1))
        self.L(6, show(q, 2), Create(h := hl(q.lines[2], RED)))
        self.L(7, FadeOut(h), show(q, 3, 6))
        self.L(8, Create(hl(q.lines[5])))


class Yes(Sec):
    SID = "yes"

    def body(self):
        t = title("Why that's a good thing")
        a = box("yes", 2.8, 1.2, BLUE, size=30, sub="y, forever", subsize=17)
        p = tube(3.8, 0.9)
        b = box("head -2", 2.8, 1.2, GREEN, size=28, sub="two lines, please", subsize=17)
        r = row(a, p, b, buff=1.1)
        q = tm(["$ yes | head -2; echo \"PIPESTATUS: ${PIPESTATUS[*]}\"", "y", "y", "PIPESTATUS: 141 0"], 22)
        fit(stack(r, q, buff=0.6))
        m = marbles("yyyyy", 0.55, BLUE).move_to(p)
        a1, a2 = arrow(a, p, BLUE, how="right"), arrow(p, b, GREEN, how="right")
        hide(q)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(p), GrowArrow(a1), FadeIn(m))
        self.L(3, FadeIn(b), GrowArrow(a2))
        self.L(4, FadeIn(q), show(q, 1, 3))
        self.L(5, [b.animate.set_opacity(0.2), FadeOut(a2)])
        self.L(6)
        self.L(7, a.animate.set_opacity(0.2), show(q, 3))
        self.L(8)
        self.L(9)


class Fifo(Sec):
    SID = "fifo"

    def body(self):
        t = title("A tube with a name")
        a = box("writer", 2.6, 1.0, BLUE, size=24, sub="a stranger", subsize=15)
        p = tube(3.8, 0.9)
        b = box("reader", 2.6, 1.0, GREEN, size=24, sub="another stranger", subsize=15)
        r = row(a, p, b, buff=1.1)
        q = tm(["$ mkfifo myfifo; ls -l myfifo | cut -c1-10", "prw-r--r--", "$ ./fifo",
                "open(O_RDONLY) returned fd 3 after 1.00 s", "read 21 bytes: hello through a FIFO"], 21, SHORT)
        fit(stack(r, q, buff=0.65))
        nm = T("myfifo", 26, YELLOW, mono=True).move_to(p)
        a1, a2 = arrow(a, p, BLUE, how="right"), arrow(p, b, GREEN, how="right")
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, [FadeIn(a), FadeIn(b)])
        self.L(3)
        self.L(4, FadeIn(nm))
        self.L(5, FadeIn(q), show(q, 1))
        self.L(6)
        self.L(7)
        self.L(8, show(q, 2), GrowArrow(a2))
        self.L(9, GrowArrow(a1), show(q, 3, 5))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("a pipe: one end to write, one end to read", BLUE),
            ("the shell changes the plugs, not the programs", YELLOW),
            ("the end = every writing end is closed", RED),
            ("full: the writer waits; no reader: SIGPIPE", GREEN))], buff=0.25)
        n = T("Next: linux 06, shared memory", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
