"""linux06 scenes. Terminal output is copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3, glibc 2.39); code panels are excerpts of the demo files."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, 2 vCPU)"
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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  06", 20, BLUE, weight="BOLD")
        big = T("Two programs, one memory", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("program A", 3.0, 1.0, BLUE), box("memory", 3.0, 1.0, YELLOW), box("program B", 3.0, 1.0, GREEN), buff=1.3)
        tp = row(chip("mmap", PURPLE, 24), chip("shared memory", GREEN, 24), chip("a wrong count", RED, 24), buff=0.5)
        fit(stack(kick, big, bar, r, tp, buff=0.5), top=3.3)
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[2], r[1], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, [FadeIn(r[0]), FadeIn(r[2])])
        self.L(2, GrowFromEdge(bar, LEFT))
        self.L(3, FadeIn(r[1]), [GrowArrow(a1), GrowArrow(a2)])
        self.L(4, up(tp[0]))
        self.L(5, up(tp[1]))
        self.L(6)
        self.L(7, up(tp[2]))


class Letters(Sec):
    SID = "letters"

    def body(self):
        t = title("Letters or a whiteboard")
        a1, m, b1 = box("A", 1.4, 1.0, BLUE, size=30), chip("letter", YELLOW, 24), box("B", 1.4, 1.0, GREEN, size=30)
        r1 = row(a1, m, b1, buff=1.6)
        a2, w, b2 = box("A", 1.4, 1.0, BLUE, size=30), box("whiteboard", 4.4, 1.5, YELLOW, size=28), box("B", 1.4, 1.0, GREEN, size=30)
        r2 = row(a2, w, b2, buff=1.3)
        n1, n2 = T("a pipe", 24, DIM), T("mmap", 32, PURPLE, weight="BOLD")
        fit(stack(r1, n1, r2, n2, buff=0.4))
        p = [arrow(a1, m, how="right"), arrow(m, b1, how="right"), arrow(a2, w, BLUE, how="right"), arrow(b2, w, GREEN, how="right")]
        self.add(t)
        self.L(0, [FadeIn(a1), FadeIn(b1)])
        self.L(1, FadeIn(m))
        self.L(2, GrowArrow(p[0]), GrowArrow(p[1]))
        self.L(3, up(n1))
        self.L(4, [FadeIn(a2), FadeIn(b2)], FadeIn(w))
        self.L(5, GrowArrow(p[2]), GrowArrow(p[3]))
        self.L(6)
        self.L(7)
        self.L(8, Indicate(w, color=YELLOW))
        self.L(9, up(n2))


class Window(Sec):
    SID = "window"

    def body(self):
        t = title("A window onto a file")
        f = box("the file", 3.4, 1.5, YELLOW, size=26)
        m = box("my memory", 4.0, 2.3, BLUE, size=26, sub=" ", subsize=60)
        r = row(f, m, buff=3.0)
        c = code(["char *p = mmap(...);"], 26, head="simplified", language="c")
        s = row(chip("read: p[0]", GREEN, 22), chip("write: p[0] = 'H'", RED, 22), buff=0.6)
        fit(stack(r, row(c, s, buff=0.7), buff=0.6))
        m[1][0].move_to([m.get_x(), m.get_top()[1] - 0.4, 0])
        m[1].remove(m[1][1])
        win = Rectangle(width=2.6, height=0.95, color=YELLOW, fill_color=YELLOW, fill_opacity=0.2, stroke_width=4)
        win.move_to([m.get_x(), m.get_y() - 0.35, 0])
        wl = T("window", 20, YELLOW).move_to(win)
        cp = T("copy", 20, DIM).move_to([(f.get_right()[0] + m.get_left()[0]) / 2, f.get_y() + 0.35, 0])
        ar = arrow(f, m, how="right")
        ln = VGroup(Line(f.get_corner(UP + RIGHT), win.get_corner(UP + LEFT), color=YELLOW, stroke_width=2),
                    Line(f.get_corner(DOWN + RIGHT), win.get_corner(DOWN + LEFT), color=YELLOW, stroke_width=2))
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1, FadeIn(m))
        self.L(2, GrowArrow(ar), FadeIn(cp))
        self.L(3, [FadeOut(ar), FadeOut(cp)])
        self.L(4, FadeIn(win), FadeIn(wl), Create(ln))
        self.L(5, FadeIn(c))
        self.L(6, up(s[0]))
        self.L(7, up(s[1]))
        self.L(8)


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("The kernel is lazy, in a good way")
        f = cells(["page"] * 7, w=1.3, h=0.8, color=YELLOW, size=19)
        m = cells([" "] * 7, w=1.3, h=0.8, color=BLUE, size=19)
        fl, ml = T("the file", 22, YELLOW), T("the window in my memory", 22, BLUE)
        n = chip("you only pay for the pages you touch", GREEN, 25)
        fit(stack(fl, f, m, ml, n, buff=0.45))
        VGroup(fl, f).shift(UP * 0.1)
        ars, got = [], []
        for i in (2, 5):
            ars.append(arrow(f[i], m[i], GREEN, how="down"))
            got.append(T("page", 19, GREEN, mono=True).move_to(m[i]))
        self.add(t)
        self.L(0, [FadeIn(fl), FadeIn(f)])
        self.L(1)
        self.L(2, [FadeIn(ml), FadeIn(m)])
        self.L(3)
        self.L(4, Create(h := hl(m[2], buff=0)), GrowArrow(ars[0]), FadeIn(got[0]))
        self.L(5, FadeOut(h))
        self.L(6, up(n), GrowArrow(ars[1]), FadeIn(got[1]))
        self.L(7)
        self.L(8)


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("Writing to memory")
        f = box("hello, page cache", 6.4, 1.0, YELLOW, size=28, sub="data.txt", subsize=17)
        c = c_(['int fd = open("data.txt", O_RDWR ...);', "char *shr = mmap(NULL, 18, PROT_READ | PROT_WRITE,",
                "                 MAP_SHARED, fd, 0);", " ", 'memcpy(shr, "HELLO", 5);'], "sharedfile.c", 23, " (shortened)")
        q = T("What does the file say now?", 28, YELLOW)
        fit(stack(f, c, q, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(f))
        self.L(2, FadeIn(c), Create(h := hl(VGroup(*c.lines[0:3]), BLUE)))
        self.L(3, Transform(h, hl(c.lines[2], PURPLE)))
        self.L(4, Transform(h, hl(c.lines[4], GREEN)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h), up(q))
        self.L(9)


class Changed(Sec):
    SID = "changed"

    def body(self):
        t = title("The file changed")
        p = tm(["$ ./sharedfile", "start:                       file: hello, page cache",
                "after write via MAP_SHARED:  file: HELLO, page cache",
                "after pwrite() to the file:  map:  HELLO, PAGE cache"], 24, SHORT)
        n = row(chip("memory to file", GREEN, 24), chip("file to memory", BLUE, 24), buff=0.8)
        fit(stack(p, n, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p), show(p, 1))
        self.L(2)
        self.L(3, show(p, 2))
        self.L(4, Create(h := hl(p.lines[2], GREEN)))
        self.L(5, up(n[0]))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9, show(p, 3), Create(hl(p.lines[3], BLUE)))
        self.L(10, up(n[1]))


class Cache(Sec):
    SID = "cache"

    def body(self):
        t = title("One copy, and everybody looks at it")
        a = box("read()", 3.2, 1.1, DIM, size=24, sub="gets a copy", subsize=17)
        b = box("mmap", 3.2, 1.1, GREEN, size=24, sub="looks at it directly", subsize=17)
        pc = box("page cache", 4.2, 1.8, YELLOW, size=28, sub="files, kept in memory", subsize=17)
        d = box("disk", 2.0, 1.1, BLUE, size=24)
        r = row(stack(a, b, buff=0.9), pc, d, buff=1.6)
        fit(r)
        x1, x2 = arrow(pc, a, how="right"), arrow(b, pc, GREEN, how="right")
        x3 = arrow(pc, d, BLUE, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(pc))
        self.L(2, FadeIn(d))
        self.L(3, FadeIn(a), GrowArrow(x1))
        self.L(4, FadeIn(b), GrowArrow(x2))
        self.L(5)
        self.L(6, Indicate(pc, color=YELLOW))
        self.L(7)
        self.L(8, GrowArrow(x3))


class Private(Sec):
    SID = "private"

    def body(self):
        t = title("Private: your own photo")
        w = box("whiteboard", 4.0, 1.2, YELLOW, size=26, sub="the file", subsize=17)
        ph = box("my photo", 4.0, 1.2, PURPLE, size=26, sub="MAP_PRIVATE", subsize=17)
        r = row(w, ph, buff=2.4)
        p = tm(["$ ./sharedfile", "start:                       file: hello, page cache",
                "after write via MAP_PRIVATE: file: hello, page cache",
                "                             map:  PRIVATEpage cache"], 22, SHORT)
        n = chip("copy on write", GREEN, 24)
        fit(stack(r, p, n, buff=0.45))
        ar = arrow(w, ph, how="right")
        hide(p)
        self.add(t)
        self.L(0, FadeIn(w))
        self.L(1)
        self.L(2, GrowArrow(ar), FadeIn(ph))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(p), show(p, 1))
        self.L(6)
        self.L(7, show(p, 3), Create(h := hl(p.lines[3], PURPLE)))
        self.L(8, show(p, 2), Transform(h, hl(p.lines[2])))
        self.L(9, FadeOut(h))
        self.L(10, up(n))


class Edge(Sec):
    SID = "edge"

    def body(self):
        t = title("A window that is too wide")
        x = Rectangle(width=1.0, height=1.1, color=GREEN, fill_color=GREEN, fill_opacity=0.3, stroke_width=3)
        z = Rectangle(width=4.0, height=1.1, color=BLUE, fill_color=BLUE, fill_opacity=0.12, stroke_width=3)
        o = Rectangle(width=5.0, height=1.1, color=RED, fill_color=RED, fill_opacity=0.08, stroke_width=3)
        g = row(x, z, o, buff=0)
        p = tm(["$ ./sigbus", "mmap of 8192 bytes over a 100-byte file: ok", "p[99] = 'x', p[100] = 0, p[4095] = 0",
                "SIGBUS: page 1 lies beyond the end of the file"], 22)
        fit(stack(g, p, buff=1.0))
        l = [T(s, 19, c).move_to(m) for s, c, m in (("file", GREEN, x), ("zeros", BLUE, z), ("nothing here", RED, o))]
        k = [T("first page", 18, DIM).next_to(VGroup(x, z), DOWN, buff=0.15), T("second page", 18, DIM).next_to(o, DOWN, buff=0.15)]
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(x), FadeIn(l[0]))
        self.L(2, [FadeIn(z), FadeIn(o)], [FadeIn(k[0]), FadeIn(k[1])])
        self.L(3)
        self.L(4, FadeIn(p), show(p, 1))
        self.L(5, FadeIn(l[1]), show(p, 2))
        self.L(6, FadeIn(l[2]))
        self.L(7, show(p, 3))
        self.L(8, Create(hl(p.lines[3], RED)))
        self.L(9)


class Shrink(Sec):
    SID = "shrink"

    def body(self):
        t = title("SIGSEGV and SIGBUS")
        a = box("SIGSEGV", 5.2, 1.2, YELLOW, size=28, sub="there is no window here", subsize=19)
        b = box("SIGBUS", 5.2, 1.2, RED, size=28, sub="a window, but nothing behind it", subsize=19)
        r = row(a, b, buff=0.8)
        f = cells(["page"] * 6, w=1.4, h=0.8, color=GREEN, size=20)
        fl = T("a file that somebody else can cut", 22, DIM)
        fit(stack(r, fl, f, buff=0.6))
        cut = Line(f[3].get_corner(UP + RIGHT) + UP * 0.2, f[3].get_corner(DOWN + RIGHT) + DOWN * 0.2, color=RED, stroke_width=7)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b))
        self.L(3)
        self.L(4, [FadeIn(f), FadeIn(fl)])
        self.L(5, Create(cut), VGroup(*f[4:]).animate.set_opacity(0.12))
        self.L(6)
        self.L(7, Indicate(b, color=RED))
        self.L(8)


class Name(Sec):
    SID = "name"

    def body(self):
        t = title("A whiteboard with a name")
        a, w, b = box("program A", 3.0, 1.1, BLUE, size=24), box("/pl_counter", 3.8, 1.3, YELLOW, size=28), box("program B", 3.0, 1.1, GREEN, size=24)
        r = row(a, w, b, buff=1.2)
        c = c_(["int fd = shm_open(NAME, flags, 0600);", "ftruncate(fd, sizeof(struct shared));",
                "struct shared *s = mmap(..., MAP_SHARED, fd, 0);"], "counter.c", 23, " (shortened)")
        fit(stack(r, c, buff=0.7))
        a1, a2 = arrow(a, w, BLUE, how="right"), arrow(b, w, GREEN, how="right")
        w[1].set_opacity(0)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)])
        self.L(1, FadeIn(w[0]))
        self.L(2)
        self.L(3)
        self.L(4, w[1].animate.set_opacity(1))
        self.L(5, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(6, Transform(h, hl(c.lines[1])))
        self.L(7, Transform(h, hl(c.lines[2])), GrowArrow(a1))
        self.L(8, GrowArrow(a2))


class Board(Sec):
    SID = "board"

    def body(self):
        t = title("One number on the board")
        p = tm(["$ ./counter init", "created /pl_counter, 48 bytes", "$ ls -l /dev/shm/pl_counter",
                "-rw------- 1 anurag anurag 48 Dec 20 04:20 /dev/shm/pl_counter", "$ ./counter show", "counter = 0"], 21, SHORT)
        n = row(chip("A: + 1,000,000", BLUE, 24), chip("B: + 1,000,000", GREEN, 24), T("= ?", 34, YELLOW, weight="BOLD"), buff=0.6)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p), show(p, 1))
        self.L(2, show(p, 2, 4), Create(h := hl(p.lines[3])))
        self.L(3)
        self.L(4, FadeOut(h), show(p, 4, 6))
        self.L(5)
        self.L(6)
        self.L(7, [FadeIn(n[0]), FadeIn(n[1])])
        self.L(8, FadeIn(n[2]))


class Race(Sec):
    SID = "race"

    def body(self):
        t = title("Not two million")
        full = Rectangle(width=10.0, height=0.65, color=DIM, stroke_width=2)
        got = Rectangle(width=10.0 * 1134137 / 2000000, height=0.65, color=BLUE, fill_color=BLUE, fill_opacity=0.5, stroke_width=0)
        got.align_to(full, LEFT)
        bars = VGroup(full, got)
        e = T("expected: 2,000,000", 22, DIM)
        p = tm(["$ ./counter add plain 1000000 & ./counter add plain 1000000 & wait; ./counter show",
                "pid 816477: plain x 1000000 in 8 ms", "pid 816478: plain x 1000000 in 8 ms", "counter = 1134137"], 20)
        q = tm(["$ ./counter reset; ./counter add plain 1000000; ./counter show", "counter = 1000000"], 20, SHORT)
        fit(stack(e, bars, p, q, buff=0.3))
        gl = T("1,134,137", 21, FG).move_to(got)
        lo = T("lost", 22, RED).move_to([(got.get_right()[0] + full.get_right()[0]) / 2, full.get_y(), 0])
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, [FadeIn(e), Create(full)], FadeIn(p))
        self.L(1)
        self.L(2, show(p, 3), [GrowFromEdge(got, LEFT), FadeIn(gl)])
        self.L(3, FadeIn(lo))
        self.L(4, show(p, 1, 3))
        self.L(5)
        self.L(6, FadeIn(q), show(q, 1))
        self.L(7, Create(hl(q.lines[1], GREEN)))
        self.L(8)


class Lost(Sec):
    SID = "lost"

    def body(self):
        t = title("One lost step")
        xs = {"A": -4.0, "B": 4.0}
        ys = [1.05, 0.25, -0.55, -1.35]
        hd = [box(s, w, 0.7, c, size=22).move_to([x, 1.95, 0]) for s, w, c, x in
              (("program A", 2.8, BLUE, -4.0), ("board", 2.0, YELLOW, 0), ("program B", 2.8, GREEN, 4.0))]
        ev = [("A", "sees 7", BLUE, "7"), ("B", "sees 7", GREEN, "7"), ("A", "writes 8", BLUE, "8"), ("B", "writes 8", GREEN, "8")]
        w = [chip(s, c, 21).move_to([xs[k], y, 0]) for (k, s, c, _), y in zip(ev, ys)]
        v = [T(n, 28, FG, weight="BOLD").move_to([0, y, 0]) for (*_, n), y in zip(ev, ys)]
        n = chip("nobody takes turns for you", RED, 24).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, [FadeIn(x) for x in hd])
        self.L(1)
        for i, k in enumerate((2, 3, 5, 6)):
            if k == 5:
                self.L(4)
            self.L(k, [FadeIn(w[i]), FadeIn(v[i])])
        self.L(7, Create(hl(VGroup(v[2], v[3]), RED)))
        self.L(8)
        self.L(9, up(n))


class Atomic(Sec):
    SID = "atomic"

    def body(self):
        t = title("One single step")
        three = row(chip("look", BLUE, 24), chip("add", YELLOW, 24), chip("write", GREEN, 24), buff=0.7)
        one = box("atomic add", 6.0, 0.9, GREEN, size=28).move_to(three)
        c = c_(["atomic_fetch_add_explicit(&s->n, 1, memory_order_relaxed);"], "counter.c", 21)
        p = tm(["$ ./counter add atomic 1000000 & ./counter add atomic 1000000 & wait; ./counter show",
                "pid 816483: atomic x 1000000 in 65 ms", "pid 816482: atomic x 1000000 in 68 ms", "counter = 2000000"], 20, SHORT)
        g = stack(VGroup(three, one), c, p, buff=0.5)
        fit(g)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(three))
        self.L(1)
        self.L(2, [FadeOut(three), FadeIn(one)])
        self.L(3)
        self.L(4, FadeIn(c))
        self.L(5, FadeIn(p))
        self.L(6, show(p, 3), Create(h := hl(p.lines[3], GREEN)))
        self.L(7)
        self.L(8, show(p, 1, 3), Transform(h, hl(VGroup(*p.lines[1:3]))))
        self.L(9, FadeOut(h))


class Mutex(Sec):
    SID = "mutex"

    def body(self):
        t = title("One pen for the whole board")
        c = c_(["pthread_mutex_lock(&s->lock);", "s->n = s->n + 1;", "pthread_mutex_unlock(&s->lock);"], "counter.c", 23)
        k = chip("PTHREAD_PROCESS_SHARED", PURPLE, 23)
        p = tm(["$ ./counter add mutex 1000000 & ./counter add mutex 1000000 & wait; ./counter show",
                "pid 816488: mutex x 1000000 in 218 ms", "pid 816487: mutex x 1000000 in 222 ms", "counter = 2000000"], 20, SHORT)
        fit(stack(c, k, p, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(4, Transform(h, hl(c.lines[1], GREEN)))
        self.L(5, FadeOut(h))
        self.L(6, up(k))
        self.L(7, FadeIn(p), show(p, 3))
        self.L(8, show(p, 1, 3))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.75, c, size=24) for s, c in (
            ("mmap: a window onto the real file", BLUE),
            ("shared: everybody sees it; private: your own photo", PURPLE),
            ("past the end of the file: SIGBUS", RED),
            ("shared memory needs an atomic or a mutex", YELLOW),
            ("done? shm_unlink", GREEN))], buff=0.2)
        n = T("Next: linux 07, epoll", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6, up(n))
