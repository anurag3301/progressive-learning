"""linux11 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
kernel 6.8, gcc 13.3, strace 6.8). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    SurroundingRectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
TOP, BOT = 2.5, -2.45


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def hide(p, start=1):
    for ln in p.lines[start:]:
        ln.set_opacity(0)


def show(p, a, b=None):
    return VGroup(*p.lines[a:b or a + 1]).animate.set_opacity(1)


def stroke(b, c):
    return b[0].animate.set_stroke(c)


def part(panel, i, src, sub, last=False):
    """The glyphs of `sub` in line i (src = that line's text). Manim may leave the spaces
    out of the line's glyphs, so count characters accordingly."""
    ln = panel.lines[i]
    k = src.rindex(sub) if last else src.index(sub)
    a, b = k, k + len(sub)
    if len(ln) != len(src):
        a, b = len(src[:a].replace(" ", "")), len(src[:b].replace(" ", ""))
    return VGroup(*ln[a:b])


def frame(g, color=DIM, buff=0.35):
    return SurroundingRectangle(g, color=color, buff=buff, corner_radius=0.15)


def sign(s, col):
    """The door: a sign with a number."""
    return box(s, 2.6, 1.5, col, size=48, sub={"0": "free", "1": "taken", "2": "taken, somebody waits"}[s],
               subsize=20)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  11", 20, BLUE, weight="BOLD")
        big = T("Threads under the hood", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b = box("thread 1", 3.0, 1.0, BLUE, size=26), box("thread 2", 3.0, 1.0, GREEN, size=26)
        l = box("a lock", 3.0, 1.0, YELLOW, size=26)
        r = row(a, l, b, buff=1.4)
        fit(stack(kick, big, bar, r, buff=0.6), top=3.3)
        a1, a2 = arrow(a, l, how="right"), arrow(b, l, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(b)])
        self.L(1)
        self.L(2, Indicate(b, color=GREEN))
        self.L(3)
        self.L(4, FadeIn(l), [GrowArrow(a1), GrowArrow(a2)])
        self.L(5)
        self.L(6, GrowFromEdge(bar, LEFT))


class House(Sec):
    SID = "house"

    def body(self):
        t = title("A process is a house")
        k = row(box("memory", 3.4, 1.0, BLUE, size=26), box("open files", 3.4, 1.0, BLUE, size=26), buff=0.8)
        p1 = stack(box("thread 1", 3.4, 0.9, GREEN, size=25), box("stack 1", 3.4, 0.9, GREEN, size=25), buff=0.2)
        p2 = stack(box("thread 2", 3.4, 0.9, PURPLE, size=25), box("stack 2", 3.4, 0.9, PURPLE, size=25), buff=0.2)
        ps = row(p1, p2, buff=0.8)
        g = stack(k, ps, buff=0.6)
        f = frame(g)
        lab = T("the process", 24, DIM)
        al = stack(lab, VGroup(f, g), buff=0.2)
        fit(al)
        self.add(t)
        self.L(0, [Create(f), FadeIn(lab)])
        self.L(1, FadeIn(k))
        self.L(2)
        self.L(3, FadeIn(p1[0]))
        self.L(4)
        self.L(5, FadeIn(p2[0]))
        self.L(6)
        self.L(7, Indicate(k, color=BLUE))
        self.L(8, [FadeIn(p1[1]), FadeIn(p2[1])])
        self.L(9)
        self.L(10)
        self.L(11)


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("One number outside, one inside")
        c = code(["int shared = 0;",
                  "",
                  "void *worker(void *arg) {",
                  "    int mine = 0;",
                  "    shared = 42;",
                  "    printf(...);   // where are they?"], 25, head="demo/two.c (shortened)")
        a, b = chip("the fridge", BLUE, 25), chip("the desk", GREEN, 25)
        fit(row(c, stack(a, b, buff=0.9), buff=0.9))
        a.set_y(c.lines[0].get_y())
        b.set_y(c.lines[3].get_y())
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0], BLUE)))
        self.L(2, up(a))
        self.L(3, Transform(h, hl(c.lines[3], GREEN)), up(b))
        self.L(4, Transform(h, hl(c.lines[4])))
        self.L(5, Transform(h, hl(c.lines[5])))
        self.L(6)
        self.L(7)


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Same house, two desks")
        src = ["$ ./two",
               "main:   &shared 0x5f10dc73b014  &mine 0x7ffc79cf854c",
               "worker: &shared 0x5f10dc73b014  &mine 0x76b2d37ffea4",
               "main:   shared is now 42"]
        p = term(src, 25, head=ENV + "  # shortened: without the ids")
        a, b = chip("one fridge", BLUE, 26), chip("two desks", GREEN, 26)
        fit(stack(p, row(a, b, buff=1.6), buff=0.9))
        hide(p, 3)
        self.add(t)
        sh = VGroup(*[part(p, i, src[i], src[i][8:30]) for i in (1, 2)])
        mi = VGroup(*[part(p, i, src[i], src[i][32:]) for i in (1, 2)])
        self.L(0, FadeIn(p))
        self.L(1, Create(h := hl(sh, BLUE)))
        self.L(2, up(a))
        self.L(3)
        self.L(4, Transform(h, hl(mi, GREEN)))
        self.L(5, up(b))
        self.L(6, show(p, 3), Transform(h, hl(p.lines[3])))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Fork(Sec):
    SID = "fork"

    def body(self):
        t = title("fork builds a second house")
        a = box("parent", 4.2, 1.3, BLUE, size=28, sub="shared = 0", subsize=23)
        b = box("child: a copy", 4.2, 1.3, PURPLE, size=28, sub="shared = 42", subsize=23)
        r = row(a, b, buff=2.0)
        p = term(["$ ./forked", "parent: shared is now 0"], 26, head=ENV)
        fit(stack(r, p, buff=0.8))
        hide(p)
        b[1][1].set_opacity(0)
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, GrowArrow(ar), [FadeIn(b[0]), FadeIn(b[1][0])])
        self.L(2)
        self.L(3)
        self.L(4, b[1][1].animate.set_opacity(1))
        self.L(5, FadeIn(p))
        self.L(6, show(p, 1), Create(hl(p.lines[1])))
        self.L(7)


class Clone(Sec):
    SID = "clone"

    def body(self):
        t = title("What does the kernel see?")
        mm = "mmap(NULL, 8392704, PROT_NONE, MAP_PRIVATE|MAP_ANONYMOUS|MAP_STACK, -1, 0)"
        p = term([mm,
                  "clone3({flags=CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|CLONE_THREAD|..."], 22,
                 head="$ strace -f -e trace=mmap,mprotect,clone3 ./two  # shortened")
        a = box("CLONE_VM", 4.4, 1.2, BLUE, size=27, sub="share the memory", subsize=21)
        b = box("CLONE_FILES", 4.4, 1.2, GREEN, size=27, sub="share the open files", subsize=21)
        n = chip("a worker that shares nearly everything", YELLOW, 25)
        fit(stack(p, row(a, b, buff=1.2), n, buff=0.55))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 0), Create(h := hl(part(p, 0, mm, "8392704"))))
        self.L(3, Transform(h, hl(part(p, 0, mm, "MAP_STACK"))))
        self.L(4, show(p, 1), Transform(h, hl(p.lines[1][:6])))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8, FadeIn(a))
        self.L(9, FadeIn(b))
        self.L(10)
        self.L(11, up(n))


class Trouble(Sec):
    SID = "trouble"

    def body(self):
        t = title("Two threads, one number")
        a = box("thread 1", 3.6, 1.0, BLUE, size=26, sub="+1, a million times", subsize=19)
        c = box("count", 3.0, 1.0, YELLOW, size=28)
        b = box("thread 2", 3.6, 1.0, GREEN, size=26, sub="+1, a million times", subsize=19)
        r = row(a, c, b, buff=1.3)
        p = term(["$ ./mini nolock", "without a lock: count = 1115263"], 25, head=ENV)
        s = row(*[chip(x, PURPLE, 25) for x in ("read it", "add one", "write it back")], buff=0.7)
        fit(stack(r, p, s, buff=0.55))
        hide(p)
        a1, a2 = arrow(a, c, how="right"), arrow(b, c, how="right")
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(b), FadeIn(c)], [GrowArrow(a1), GrowArrow(a2)])
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(4)
        self.L(5, *[FadeIn(x, run_time=0.8) for x in s])
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Bathroom(Sec):
    SID = "bathroom"

    def body(self):
        t = title("A sign on the door")
        z, o = sign("0", GREEN), sign("1", RED)
        r = row(z, o, buff=3.0)
        m = chip("a mutex: just a number in memory", YELLOW, 26)
        n = chip("turning the sign: one single move", BLUE, 26)
        fit(stack(r, m, n, buff=0.6))
        ar = arrow(z, o, how="right", color=YELLOW)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(z), FadeIn(o))
        self.L(2)
        self.L(3, GrowArrow(ar))
        self.L(4)
        self.L(5, up(m))
        self.L(6, Indicate(z, color=GREEN), Indicate(o, color=RED))
        self.L(7)
        self.L(8, up(n))
        self.L(9)
        self.L(10)


class Quiet(Sec):
    SID = "quiet"

    def body(self):
        t = title("A lock that nobody fights over")
        c = code(["for (int i = 0; i < 1000000; i++) {",
                  "    pthread_mutex_lock(&m);",
                  "    n++;",
                  "    pthread_mutex_unlock(&m);",
                  "}"], 23, head="demo/quiet.c (excerpt)")
        p = term(["$ strace -f -e trace=futex ./quiet", "locked 1000000 times", "+++ exited with 0 +++"], 23, head=ENV)
        n = chip("0 calls to the kernel", GREEN, 26)
        fit(stack(c, p, n, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(p))
        self.L(6, show(p, 1, 3))
        self.L(7)
        self.L(8, up(n))
        self.L(9)
        self.L(10)
        self.L(11)


class Wait(Sec):
    SID = "wait"

    def body(self):
        t = title("And if the door is taken?")
        a = box("stare at the sign", 5.0, 1.5, RED, size=28, sub="keeps a CPU busy", subsize=21)
        b = box("take a nap", 5.0, 1.5, GREEN, size=28, sub="somebody wakes you up", subsize=21)
        k = box("the kernel", 4.2, 1.0, BLUE, size=27)
        f = T("futex", 30, YELLOW, mono=True, weight="BOLD")
        fit(stack(row(a, b, buff=1.4), k, buff=1.3))
        k.set_x(b.get_x())
        ar = arrow(b, k, how="down")
        f.next_to(ar, RIGHT, buff=0.3)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[0]), FadeIn(a[1][0]))
        self.L(2)
        self.L(3, FadeIn(a[1][1]))
        self.L(4)
        self.L(5, FadeIn(b[0]), FadeIn(b[1][0]))
        self.L(6, FadeIn(b[1][1]))
        self.L(7, FadeIn(k), GrowArrow(ar))
        self.L(8)
        self.L(9, FadeIn(f))


class Trace(Sec):
    SID = "trace"

    def body(self):
        t = title("Falling asleep, waking up")
        p = term(["[pid 1029227]  futex(0x58f3582fd040, FUTEX_WAIT_PRIVATE, 2, NULL <unfinished ...>",
                  "[pid 1029226]  <... clock_nanosleep resumed>0x7ffd1546ace0) = 0",
                  "[pid 1029226]  futex(0x58f3582fd040, FUTEX_WAKE_PRIVATE, 1) = 1",
                  "[pid 1029227]  <... futex resumed>) = 0"], 22,
                 head="$ strace -f -r -e trace=futex,... ./wait  # shortened: some lines, no times")
        a, b = box("main", 3.4, 1.0, BLUE, size=27), box("worker", 3.4, 1.0, GREEN, size=27)
        s1, s2 = T("has the lock", 24, YELLOW), T("asleep", 24, DIM)
        s3, s4 = T("gave it back", 24, FG), T("has the lock", 24, YELLOW)
        r = row(stack(a, s1, buff=0.2), stack(b, s2, buff=0.2), buff=2.4)
        fit(stack(r, p, buff=0.7))
        s3.move_to(s1)
        s4.move_to(s2)
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(s1)])
        self.L(2, FadeIn(b))
        self.L(3)
        self.L(4, FadeIn(p), show(p, 0), Create(h := hl(p.lines[0])))
        self.L(5, FadeIn(s2))
        self.L(6, show(p, 1), [FadeOut(s1), FadeIn(s3)])
        self.L(7, show(p, 2), Transform(h, hl(p.lines[2])))
        self.L(8, show(p, 3), [FadeOut(s2), FadeIn(s4)])
        self.L(9, FadeOut(h))
        self.L(10)


class Gap(Sec):
    SID = "gap"

    def body(self):
        t = title("The moment before you fall asleep")
        s = row(box("I see: taken", 3.4, 1.1, BLUE, size=25), box("it's free now!", 3.4, 1.1, RED, size=25),
                box("I fall asleep", 3.4, 1.1, BLUE, size=25), buff=0.9)
        bad = chip("nobody will ever wake me", RED, 25)
        c = code(["futex(&door, FUTEX_WAIT, 2)"], 28, head="simplified")
        n = chip("only sleep if the sign still says 2", GREEN, 26)
        fit(stack(s, bad, c, n, buff=0.45))
        a1, a2 = arrow(s[0], s[1], how="right"), arrow(s[1], s[2], how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s[0]))
        self.L(2, [GrowArrow(a1), FadeIn(s[1])])
        self.L(3)
        self.L(4, [GrowArrow(a2), FadeIn(s[2])], up(bad))
        self.L(5, FadeIn(c))
        self.L(6, Create(hl(part(c, 0, "futex(&door, FUTEX_WAIT, 2)", "2"))))
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Lock(Sec):
    SID = "lock"

    def body(self):
        t = title("Our own lock")
        c = code(["void lock(void) {",
                  "    int seen = 0;",
                  "    if (atomic_compare_exchange_strong(&door, &seen, 1))",
                  "        return;",
                  "    while (atomic_exchange(&door, 2) != 0)",
                  "        syscall(SYS_futex, &door, FUTEX_WAIT_PRIVATE, 2, NULL);",
                  "}"], 23, head="demo/mini.c (excerpt)")
        s = row(*[chip(x, col, 24) for x, col in (("0: free", GREEN), ("1: taken", RED), ("2: taken, somebody may wait", YELLOW))], buff=0.6)
        fit(stack(c, s, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(s[0]), FadeIn(s[1]))
        self.L(2, Create(h := hl(c.lines[2])))
        self.L(3, Transform(h, hl(c.lines[3], GREEN)))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[4])))
        self.L(6, FadeIn(s[2]))
        self.L(7, Transform(h, hl(c.lines[5], BLUE)))
        self.L(8, Transform(h, hl(c.lines[4])))


class Unlock(Sec):
    SID = "unlock"

    def body(self):
        t = title("And the way out")
        c = code(["void unlock(void) {",
                  "    if (atomic_exchange(&door, 0) == 2)",
                  "        syscall(SYS_futex, &door, FUTEX_WAKE_PRIVATE, 1);",
                  "}"], 25, head="demo/mini.c (excerpt)")
        a = box("it was 1", 4.4, 1.2, GREEN, size=27, sub="just leave", subsize=21)
        b = box("it was 2", 4.4, 1.2, YELLOW, size=27, sub="wake one of them", subsize=21)
        fit(stack(c, row(a, b, buff=1.2), buff=0.8))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(a))
        self.L(5, FadeIn(b), Transform(h, hl(c.lines[2])))
        self.L(6, FadeOut(h))
        self.L(7)


class Story(Sec):
    SID = "story"

    def body(self):
        t = title("Ada and Ben")
        a, b = box("Ada", 3.0, 1.1, BLUE, size=28), box("Ben", 3.0, 1.1, GREEN, size=28)
        d = sign("2", YELLOW)
        fit(row(a, d, b, buff=1.6))
        s0, s1, s2 = [sign(s, c).move_to(d) for s, c in (("0", GREEN), ("1", RED), ("2", YELLOW))]
        s3, s4 = s0.copy(), s2.copy()
        w = [T(s, 25, c).next_to(m, DOWN, buff=0.35) for s, c, m in
             (("inside", BLUE, a), ("asleep", DIM, b), ("done", FG, a), ("awake", FG, b), ("inside", GREEN, b))]
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)])
        self.L(1, FadeIn(s0, run_time=0.8))
        self.L(2, [FadeOut(s0), FadeIn(s1)], FadeIn(w[0]))
        self.L(3, Indicate(b, color=GREEN))
        self.L(4, [FadeOut(s1), FadeIn(s2)])
        self.L(5, FadeIn(w[1]))
        self.L(6, [FadeOut(s2), FadeIn(s3), FadeOut(w[0]), FadeIn(w[2])])
        self.L(7)
        self.L(8, [FadeOut(w[1]), FadeIn(w[3])])
        self.L(9, Indicate(s3, color=GREEN))
        self.L(10, [FadeOut(s3), FadeIn(s4), FadeOut(w[3]), FadeIn(w[4])])
        self.L(11)


class Works(Sec):
    SID = "works"

    def body(self):
        t = title("Count again")
        p = term(["$ ./mini; ./mini; ./mini", "with our lock: count = 2000000", "with our lock: count = 2000000",
                  "with our lock: count = 2000000"], 26, head=ENV)
        a = box("our lock", 4.4, 1.1, BLUE, size=27, sub="to understand it", subsize=20)
        b = box("pthread_mutex", 4.4, 1.1, GREEN, size=27, sub="to use it", subsize=20)
        fit(stack(p, row(a, b, buff=1.2), buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2)
        self.L(3, show(p, 1), show(p, 2), show(p, 3))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(a), FadeIn(b))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("a thread", "a second person in the same house", BLUE),
                 ("its stack", "everyone has their own desk", GREEN),
                 ("a free lock", "just a number, no kernel needed", YELLOW),
                 ("a taken lock", "futex: sleep now, get woken up later", PURPLE)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.2, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in Linux: is my file really saved?", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5)
        self.L(6, up(nx))
        self.L(7)
