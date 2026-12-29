"""linux01 scenes. Terminal text comes from demo/out.txt (the real run of demo/run.sh on WSL2 Ubuntu
24.04, kernel 6.18, gcc 13.3, strace 6.8). Long traces and long lines are shortened and say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, gcc 13.3, strace 6.8)"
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


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


SLIP = [("what", "1", "write", YELLOW), ("where to", "1", "the screen", BLUE),
        ("which text", "address", "in memory", BLUE), ("how long", "17", "characters", BLUE)]


def slip():
    """The four values of write(1, text, 17), one column each."""
    return row(*[stack(T(a, 22, DIM), box(v, 2.3, 0.95, c, size=28), T(d, 20, FG), buff=0.18)
                 for a, v, d, c in SLIP], buff=0.45)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  01", 20, BLUE, weight="BOLD")
        big = T("What a syscall really is", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = code(['printf("Hello, syscalls!\\n");'], 26, head="demo/hello.c (excerpt)", language="c")
        r = row(*[chip(s, RED, 24) for s in ("print a line", "read a file", "exit")], buff=0.5)
        n = chip("system call", GREEN, 28)
        fit(stack(kick, big, bar, c, r, n, buff=0.42), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(c))
        self.L(1, GrowFromEdge(bar, LEFT))
        self.L(2)
        self.L(3, up(r))
        self.L(4)
        self.L(5, Indicate(c, color=YELLOW))
        self.L(6, up(n))
        self.L(7)


class Bank(Sec):
    SID = "bank"

    def body(self):
        t = title("A bank with a glass window")
        you = box("you", 3.0, 1.6, YELLOW, size=28)
        safe = box("inside", 3.0, 1.6, RED, size=28, sub="the money", subsize=20)
        r = row(you, safe, buff=5.0)
        n = chip("a slip goes in, an answer comes out", GREEN, 26)
        fit(stack(r, n, buff=1.2))
        glass = Line(UP * 1.4, DOWN * 1.4, color=BLUE, stroke_width=10).move_to([0, r.get_y(), 0])
        gl = T("window", 20, BLUE).next_to(glass, UP, buff=0.12)
        y1, y2 = r.get_y() + 0.45, r.get_y() - 0.45
        s = chip("slip", YELLOW, 22).move_to([-1.5, y1, 0])
        a = chip("answer", GREEN, 22).move_to([1.5, y2, 0])
        self.add(t)
        self.L(0, [Create(glass), FadeIn(gl)])
        self.L(1, FadeIn(you), FadeIn(safe))
        self.L(2, Indicate(glass, color=RED))
        self.L(3)
        self.L(4, FadeIn(s), s.animate.move_to([1.5, y1, 0]))
        self.L(5, Indicate(safe, color=RED))
        self.L(6, FadeIn(a), a.animate.move_to([-1.5, y2, 0]))
        self.L(7, up(n))


class Worlds(Sec):
    SID = "worlds"

    def body(self):
        t = title("Two sides")
        u = box("your program", 4.6, 1.5, YELLOW, size=28, sub="user mode", subsize=22)
        k = box("the kernel", 4.6, 1.5, RED, size=28, sub="kernel mode", subsize=22)
        un, kn = T("only its own memory", 24, DIM), T("everything is allowed", 24, DIM)
        g = row(stack(u, un, buff=0.35), stack(k, kn, buff=0.35), buff=2.6)
        fit(g, top=2.2, bottom=-1.3)
        door = arrow(u, k, GREEN, how="right")
        dl = T("one door", 22, GREEN).next_to(door, UP, buff=0.15)
        cpu = chip("the CPU enforces this", BLUE, 24).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(u))
        self.L(2, FadeIn(un))
        self.L(3)
        self.L(4, FadeIn(k))
        self.L(5, FadeIn(kn))
        self.L(6, up(cpu))
        self.L(7, GrowArrow(door), FadeIn(dl))
        self.L(8)


class Slip(Sec):
    SID = "slip"

    def body(self):
        t = title("Filling in the slip")
        c = code(['write(1, "Hello, syscalls!\\n", 17)'], 26, head="the line we want to print", language="c")
        s = slip()
        n = T("each value sits in a register of the CPU", 24, GREEN)
        fit(stack(c, s, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(s[0][0]))
        self.L(3, FadeIn(s[0][1:]))
        self.L(4, FadeIn(s[1]))
        self.L(5, FadeIn(s[2]))
        self.L(6, FadeIn(s[3]))
        self.L(7)
        self.L(8, up(n))


class Door(Sec):
    SID = "door"

    def body(self):
        t = title("Through the door")
        p = box("your program", 3.2, 1.2, YELLOW, size=24)
        i = box("syscall", 2.6, 1.2, GREEN, size=28, sub="one instruction", subsize=16)
        k = box("the kernel", 3.2, 1.2, RED, size=24)
        r = row(p, i, k, buff=1.2)
        tb = row(chip("number 1", YELLOW, 24), chip("write", RED, 24), buff=1.2)
        out = chip("the text appears on the screen", BLUE, 24)
        res = chip("the result goes back to the program", GREEN, 24)
        fit(stack(r, tb, out, res, buff=0.5))
        tb.set_x(k.get_x() - 1.0)
        a1, a2 = arrow(p, i, how="right"), arrow(i, k, how="right")
        ta = arrow(tb[0], tb[1], how="right")
        self.add(t, p)
        self.L(0, GrowArrow(a1), FadeIn(i))
        self.L(1, Indicate(i, color=GREEN))
        self.L(2, GrowArrow(a2), FadeIn(k))
        self.L(3, FadeIn(tb[0]))
        self.L(4, GrowArrow(ta), FadeIn(tb[1]))
        self.L(5, up(out))
        self.L(6, up(res))
        self.L(7, Indicate(p, color=YELLOW))
        self.L(8)


TRACE = ["$ strace ./hello",
         'execve("./hello", ["./hello"], ...) = 0',
         "...",
         'openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", ...) = 3',
         "mmap(NULL, 2174352, PROT_READ, ...) = 0x71fe34000000",
         "...",
         'write(1, "Hello, syscalls!\\n", 17) = 17',
         "exit_group(0)                      = ?"]


class Trace(Sec):
    SID = "trace"

    def body(self):
        t = title("strace shows every slip")
        p = fit(tm(TRACE, 24, SHORT))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, Indicate(t, color=YELLOW))
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1, len(TRACE)))
        self.L(4)
        self.L(5, Create(h := hl(p.lines[1])))
        self.L(6, Transform(h, hl(p.lines[3])))
        self.L(7, Transform(h, hl(p.lines[4])))
        self.L(8, FadeOut(h))


class OurLine(Sec):
    SID = "our_line"

    def body(self):
        t = title("There it is")
        p = tm(TRACE[-2:], 27, SHORT)
        s = slip()
        n = chip("answer: 17 characters written", GREEN, 24)
        fit(stack(p, s, n, buff=0.55))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(h := hl(p.lines[0])))
        self.L(2, FadeIn(s))
        self.L(3, up(n))
        self.L(4)
        self.L(5, Transform(h, hl(p.lines[1], RED)))
        self.L(6)


COUNT = ["$ strace -c ./hello",
         "% time     seconds  usecs/call     calls    errors syscall",
         "  0.00    0.000000           0         1           write",
         "  0.00    0.000000           0         8           mmap",
         "  0.00    0.000000           0         1         1 access",
         "  ...",
         "100.00    0.000000           0        34         1 total"]


class Count(Sec):
    SID = "count"

    def body(self):
        t = title("How many calls for one line?")
        p = tm(COUNT, 21, SHORT)
        n = T("34", 72, YELLOW, weight="BOLD")
        fit(stack(p, n, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, [show(p, 1, len(COUNT)), FadeIn(n)])
        self.L(3)
        self.L(4, Create(h := hl(p.lines[6])))
        self.L(5, Transform(h, hl(p.lines[2], GREEN)))
        self.L(6, Transform(h, hl(p.lines[4], RED)))
        self.L(7)
        self.L(8, FadeOut(h))


class Layers(Sec):
    SID = "layers"

    def body(self):
        t = title("Who fills in the slip?")
        b = [box(a, 5.2, 0.85, c, size=26) for a, c in
             (("your code", YELLOW), ("printf", BLUE), ("write", BLUE), ("the kernel", RED))]
        g = fit(stack(*b, buff=0.45), bottom=-2.4)
        lib = T("the C library", 22, BLUE).next_to(VGroup(b[1], b[2]), RIGHT, buff=0.6)
        w = T("fills in the four values", 22, GREEN).next_to(b[2], LEFT, buff=0.4)
        a = [arrow(b[i], b[i + 1], how="down", max_tip_length_to_length_ratio=0.5) for i in range(3)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b[0]))
        self.L(2, [FadeIn(b[1]), FadeIn(b[2]), FadeIn(lib)])
        self.L(3, GrowArrow(a[0]), GrowArrow(a[1]))
        self.L(4, FadeIn(w), [GrowArrow(a[2]), FadeIn(b[3])])
        self.L(5, Create(h := hl(b[2], GREEN)))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h))


class Direct(Sec):
    SID = "direct"

    def body(self):
        t = title("Filling it in by hand")
        c = code(['const char msg2[] = "via raw asm\\n";',
                  "long ret;",
                  '__asm__ volatile ("syscall"',
                  '    : "=a"(ret)',
                  '    : "a"(1L), "D"(1L), "S"(msg2), "d"(sizeof msg2 - 1)',
                  '    : "rcx", "r11", "memory");'], 22, head="demo/raw.c (excerpt)", language="c")
        p = tm(["$ ./raw", "via raw asm",
                "$ strace -e trace=write ./raw > /dev/null",
                'write(1, "via raw asm\\n", 12)           = 12'], 21, SHORT)
        fit(stack(c, p, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[2], GREEN)))
        self.L(4, Transform(h, hl(c.lines[4])))
        self.L(5, FadeOut(h), [FadeIn(p), show(p, 1)])
        self.L(6)
        self.L(7, show(p, 2, 4))
        self.L(8, Create(hl(p.lines[3], GREEN)))


FAIL = ["$ ./raw", "open() = -1, errno = 2 (No such file or directory)",
        "raw open = -2 (that is -ENOENT, ENOENT = 2)"]


class Fail(Sec):
    SID = "fail"

    def body(self):
        t = title("When the answer is no")
        c = code(['int fd = open("/nope", O_RDONLY);'], 24, head="demo/raw.c (excerpt)", language="c")
        p = tm(FAIL[:2], 24, SHORT)
        r = row(chip("returns -1", RED, 26), chip("errno = 2", YELLOW, 26), buff=1.0)
        fit(stack(c, p, r, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, [FadeIn(p), show(p, 1)], up(r[0]))
        self.L(4, up(r[1]))
        self.L(5, Create(h := hl(p.lines[1])))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)


class Errno(Sec):
    SID = "errno"

    def body(self):
        t = title("What the kernel really said")
        p = tm(FAIL, 23, SHORT)
        k = box("kernel", 2.6, 1.1, RED, size=24, sub="-2", subsize=26)
        w = box("C library", 2.8, 1.1, BLUE, size=24)
        y = box("your code", 3.2, 1.1, YELLOW, size=24, sub="-1, errno = 2", subsize=22)
        r = row(k, w, y, buff=1.2)
        n = chip("always check what comes back", GREEN, 26)
        fit(stack(p, r, n, buff=0.55))
        a = [arrow(k, w, how="right"), arrow(w, y, how="right")]
        hide(p, 2)
        self.add(t, p)
        self.L(0, show(p, 2))
        self.L(1, Create(h := hl(p.lines[2], RED)), FadeIn(k))
        self.L(2)
        self.L(3, GrowArrow(a[0]), FadeIn(w))
        self.L(4, GrowArrow(a[1]), FadeIn(y))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h), up(n))


LOOP = ["for (int i = 1; i <= 3; i++) {", '    printf("line %d\\n", i);', "    if (argc > 1) fflush(stdout);", "}"]


class Buffer(Sec):
    SID = "buffer"

    def body(self):
        t = title("Three letters, one trip")
        c = code(LOOP, 22, head="demo/buffered.c (excerpt)", language="c")
        p = tm(["$ strace -e trace=write ./buffered > out.txt",
                'write(1, "line 1\\nline 2\\nline 3\\n", 21) = 21'], 23)
        ls = row(*[chip(f"line {i}", BLUE, 22) for i in (1, 2, 3)], buff=0.3)
        fit(stack(ls, c, p, buff=0.4))
        fr = hl(ls, GREEN, buff=0.12)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, up(ls))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(5, FadeOut(h), FadeIn(p))
        self.L(6)
        self.L(7, show(p, 1))
        self.L(8, Create(fr))
        self.L(9, Create(hl(p.lines[1], GREEN)))


class Flush(Sec):
    SID = "flush"

    def body(self):
        t = title("Three letters, three trips")
        c = code(LOOP, 22, head="demo/buffered.c (excerpt)", language="c")
        p = tm(["$ strace -e trace=write ./buffered flush > out.txt",
                'write(1, "line 1\\n", 7)                 = 7',
                'write(1, "line 2\\n", 7)                 = 7',
                'write(1, "line 3\\n", 7)                 = 7'], 22)
        fit(stack(c, p, buff=0.5))
        hide(p)
        self.add(t, c)
        self.L(0)
        self.L(1, Create(h := hl(c.lines[2])))
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1, 4))
        self.L(4, FadeOut(h))
        self.L(5, Create(hl(VGroup(*p.lines[1:4]), RED)))
        self.L(6)
        self.L(7)


COST = ["$ ./cost", "function call        :    1.4 ns", "clock_gettime (vDSO) :   20.9 ns",
        "getppid (syscall)    :  156.5 ns"]


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What does one trip cost?")
        full = 7.0
        rows = []
        for i, (n, v, c) in enumerate((("function call", 1.4, GREEN), ("system call", 156.5, RED))):
            y = 1.7 - i * 1.0
            lab = T(n, 26, FG)
            lab.move_to([-3.4 - lab.width / 2, y, 0])
            b = Rectangle(width=max(full * v / 156.5, 0.05), height=0.55, color=c, fill_color=c, fill_opacity=0.8, stroke_width=0)
            b.move_to([-3.0 + b.width / 2, y, 0])
            rows.append((lab, b, T(f"{v} ns", 24, c).next_to(b, RIGHT, buff=0.2)))
        x = T("about 100 times", 40, YELLOW, weight="BOLD").move_to([0, -0.4, 0])
        n = chip("measured in a virtual machine: yours will differ", BLUE, 22).move_to([0, -1.7, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(rows[0][0]))
        self.L(2, [FadeIn(rows[0][1]), FadeIn(rows[0][2])])
        self.L(3)
        self.L(4, FadeIn(rows[1][0]))
        self.L(5, GrowFromEdge(rows[1][1], LEFT), FadeIn(rows[1][2]))
        self.L(6, FadeIn(x))
        self.L(7)
        self.L(8)
        self.L(9, up(n))


class Vdso(Sec):
    SID = "vdso"

    def body(self):
        t = title("The clock on the wall")
        p = tm(COST, 22)
        prog = box("your program", 3.4, 1.1, YELLOW, size=24)
        lib = box("vDSO", 2.6, 1.1, GREEN, size=26, sub="tiny library", subsize=17)
        mem = box("the time", 3.4, 1.1, BLUE, size=24, sub="written by the kernel", subsize=17)
        r = row(prog, lib, mem, buff=1.0)
        n = T("no trip to the kernel", 26, GREEN)
        fit(stack(p, r, n, buff=0.5))
        a = [arrow(prog, lib, how="right"), arrow(lib, mem, how="right")]
        self.add(t, p)
        self.L(0)
        self.L(1, Create(h := hl(p.lines[2])))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6, FadeIn(prog))
        self.L(7, FadeIn(mem))
        self.L(8, FadeIn(lib), [GrowArrow(a[0]), GrowArrow(a[1])])
        self.L(9, FadeIn(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("a program has to ask the kernel", YELLOW),
            ("a number, a few values, one instruction", BLUE),
            ("the answer is a number: check it", RED),
            ("every trip costs time: bundle them", GREEN))], buff=0.25)
        n = T("Next: linux 02, file descriptors", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, Indicate(t, color=YELLOW))
        self.L(6, up(n))
        self.L(7)
