"""tools04 scenes. Every terminal panel is cut from demo/out.txt (the real run of demo/run.sh on a small
VPS, Ubuntu 24.04, kernel 6.8, as a normal user). Panels say "shortened" where lines or line ends are
left out. The bpftrace one-liner is from the bpftrace v0.20.2 tutorial."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Rectangle,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, normal user)"
SHORT = ENV + "  # shortened"
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def block(cmd):
    """The '$ cmd' line and its output from demo/out.txt, up to the blank line."""
    k = OUT.index("$ " + cmd)
    lines = []
    for l in OUT[k:]:
        if not l:
            break
        lines.append(l)
    return lines
def ns_of(cmd):
    """The ns figure printed by one loop run."""
    line = [l for l in block(cmd) if "getppid calls" in l][0]
    return int(line.split(":")[1].split()[0])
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


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=0):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def lines(panel, a, b, color=YELLOW):
    """Outline lines a..b-1 of a panel."""
    return hl(VGroup(*panel.lines[a:b]), color)


def recap(self, items, nxt):
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.22)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.35))
    self.add(title("What to remember"))
    return g, n


def intro(self, num, name, *body, size=56):
    kick = T(f"SYSTEMS PROGRAMMING  ·  TOOLS  ·  {num}", 20, BLUE, weight="BOLD")
    big = T(name, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, *body, buff=0.5), top=3.3)
    return [FadeIn(kick), Write(big, run_time=1.2), FadeIn(bar)]


LINES = block("strace -e trace=openat,read ./app slow 2>&1 | head -12")
READS = "strace -e trace=openat,read ./app slow"


def room(w=3.6, h=1.6):
    """The picture of the video: a program, the counter, and the kernel behind it."""
    p = box("your program", w, h, GREEN, size=25, sub="in its room", subsize=17)
    c = Rectangle(width=0.35, height=h + 0.5, color=YELLOW, fill_color=YELLOW, fill_opacity=0.35, stroke_width=2)
    k = box("the kernel", w, h, PURPLE, size=25, sub="the clerk", subsize=17)
    return p, c, k


class Intro(Sec):
    SID = "intro"

    def body(self):
        q = row(chip("why is it slow?", RED, 24), chip("which file does it want?", YELLOW, 24), buff=0.7)
        s = chip("strace", GREEN, 32)
        first = intro(self, "04", "Listening to a program", q, s)
        self.L(0, first)
        self.L(1, up(q[0]), up(q[1]))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(s))
        self.L(8)


class Counter(Sec):
    SID = "counter"

    def body(self):
        t = title("The counter")
        p, c, k = room()
        r = row(p, c, k, buff=1.9)
        o = row(*[chip(s, DIM, 22) for s in ("files", "network", "screen")], buff=0.4)
        st = chip("strace: writes down every question", BLUE, 25)
        fit(stack(o, r, st, buff=0.55))
        o.set_x(k.get_x()).align_to([6.6, 0, 0], RIGHT)
        ct = T("counter", 19, YELLOW).next_to(c, UP, buff=0.12)
        a = arrow(p, k, how="right")
        sc = T("system call", 22, FG).next_to(p, RIGHT, buff=0.12).align_to(p, UP)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, FadeIn(o))
        self.L(4, [FadeIn(c), FadeIn(ct)])
        self.L(5, FadeIn(k))
        self.L(6, GrowArrow(a))
        self.L(7, FadeIn(sc))
        self.L(8, up(st))
        self.L(9)


class App(Sec):
    SID = "app"

    def body(self):
        t = title("The program we listen to")
        p = term(block("./app slow"), 28, head=ENV)
        k = row(box("slow version", 4.2, 1.1, RED, size=26), box("fast version", 4.2, 1.1, GREEN, size=26), buff=0.8)
        n = T("same input, same output", 26, DIM)
        fit(stack(p, k, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0))
        self.L(2, show(p, 1, 3))
        self.L(3)
        self.L(4, up(k[0]), up(k[1]))
        self.L(5)
        self.L(6, FadeIn(n))
        self.L(7)
        self.L(8, Indicate(k[0], color=RED))


class Lines(Sec):
    SID = "lines"

    def body(self):
        t = title("One line per question")
        p = term(["$ " + READS] + LINES[4:9], 21, head=SHORT + ": the start-up lines left out")
        fit(p)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 0))
        self.L(1)
        self.L(2, show(p, 1))
        self.L(3, Create(h := hl(p.lines[1], RED)))
        self.L(4, show(p, 2), Transform(h, hl(p.lines[2], GREEN)))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h), show(p, 3, 6))
        self.L(8)
        self.L(9, Create(lines(p, 3, 6)))


class WhichFile(Sec):
    SID = "which_file"

    def body(self):
        t = title("Which file does it really read?")
        p = term(["$ strace -e trace=openat ./app slow"] + LINES[4:6], 22, head=SHORT + ": openat lines only")
        k = row(chip("looked here: not found", RED, 24), chip("then here: found", GREEN, 24), buff=0.8)
        q = T("I changed the settings, and nothing happened!", 28, YELLOW)
        fit(stack(q, p, k, buff=0.75))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(q))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(p), show(p, 0))
        self.L(6, show(p, 1, 3))
        self.L(7, up(k[0]), up(k[1]))
        self.L(8)
        self.L(9)


class OneByte(Sec):
    SID = "one_byte"

    def body(self):
        t = title("One letter at a time")
        p = term(LINES[6:9], 24, head="strace output  # shortened")
        home, shop = box("home", 3.0, 1.2, GREEN, size=26), box("shop", 3.0, 1.2, PURPLE, size=26)
        r = row(home, shop, buff=5.0)
        n = chip("the walking takes all day", RED, 26)
        fit(stack(p, r, n, buff=0.6))
        a = arrow(home, shop, how="right").shift(UP * 0.25)
        b = arrow(shop, home, how="right").shift(DOWN * 0.25)
        e = T("one egg", 20, YELLOW).next_to(b, DOWN, buff=0.08)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0))
        self.L(2, show(p, 1), show(p, 2))
        self.L(3)
        self.L(4, [FadeIn(home), FadeIn(shop)])
        self.L(5, GrowArrow(a))
        self.L(6, GrowArrow(b), FadeIn(e))
        self.L(7, Indicate(a, color=RED))
        self.L(8)
        self.L(9, up(n))
        self.L(10)


class Count(Sec):
    SID = "count"

    def body(self):
        t = title("Just count them: strace -c")
        b = block("strace -c ./app slow")
        i = next(k for k, l in enumerate(b) if l.startswith("% time"))
        p = term([b[0]] + b[i:i + 5] + ["..."] + b[-1:], 23, head=SHORT)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 0), show(p, 1, 8))
        self.L(3, Create(h := hl(p.lines[3], RED)))
        self.L(4)
        self.L(5)
        self.L(6, Transform(h, hl(p.lines[7])))
        self.L(7)
        self.L(8, Transform(h, hl(p.lines[3], RED)))
        self.L(9)


class Fast(Sec):
    SID = "fast"

    def body(self):
        t = title("Bring a basket")
        c = code(["static long count_fast(int fd) {", '    FILE *f = fdopen(fd, "r");', "    ...",
                  "    while ((c = fgetc(f)) != EOF)"], 22, head="demo/app.c  (shortened)", language="c")
        b = block("strace -c -e trace=read ./app fast")
        i = next(k for k, l in enumerate(b) if l.startswith("% time"))
        p = term([b[0]] + b[i:i + 3], 22, head=SHORT)
        n = row(chip("slow: 3202 reads", RED, 25), chip("fast: 3 reads", GREEN, 25), buff=0.8)
        fit(stack(c, p, n, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1], GREEN)))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[3])))
        self.L(4, FadeOut(h), FadeIn(p))
        self.L(5, Create(h := hl(p.lines[3], GREEN)))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9, FadeOut(h))
        self.L(10)


class Ltrace(Sec):
    SID = "ltrace"

    def body(self):
        t = title("Inside the room: ltrace")
        b = block("ltrace -c ./app fast")
        i = next(k for k, l in enumerate(b) if l.startswith("% time"))
        p = term([b[0]] + b[i:i + 4], 23, head=SHORT)
        k = row(box("ltrace", 4.6, 1.1, GREEN, size=26, sub="calls to libraries", subsize=18),
                box("strace", 4.6, 1.1, PURPLE, size=26, sub="calls to the kernel", subsize=18), buff=0.8)
        fit(stack(k, p, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(k[1]))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(k[0]))
        self.L(5)
        self.L(6, FadeIn(p), Create(hl(p.lines[3], GREEN)))
        self.L(7)
        self.L(8)
        self.L(9)


class How(Sec):
    SID = "how"

    def body(self):
        t = title("Two stops for every question")
        s = [box("question", 2.6, 1.0, GREEN, size=23), box("stop", 1.9, 1.0, RED, size=25),
             box("the work", 2.6, 1.0, PURPLE, size=23), box("stop", 1.9, 1.0, RED, size=25),
             box("answer", 2.6, 1.0, GREEN, size=23)]
        r = row(*s, buff=0.45)
        st = box("strace", 6.4, 1.0, YELLOW, size=26, sub="has a look, writes it down", subsize=17)
        fit(stack(r, st, buff=1.4))
        a = [arrow(s[i], s[i + 1], how="right") for i in range(4)]
        d1 = arrow(s[1], st, RED, how="down")
        d1.put_start_and_end_on(s[1].get_bottom() + DOWN * 0.1, [s[1].get_x(), st.get_top()[1] + 0.1, 0])
        d2 = d1.copy().set_x(s[3].get_x())
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(st))
        self.L(2, FadeIn(s[0]), [GrowArrow(a[0]), FadeIn(s[1])])
        self.L(3, GrowArrow(d1))
        self.L(4, Indicate(st, color=YELLOW))
        self.L(5, [GrowArrow(a[1]), FadeIn(s[2])])
        self.L(6, [GrowArrow(a[2]), FadeIn(s[3])], GrowArrow(d2))
        self.L(7, [GrowArrow(a[3]), FadeIn(s[4])])
        self.L(8)


def ns_bars(rows, y0=1.9, gap=1.05):
    """rows: (label, ns, color); returns [(label, bar, value)], length proportional to ns."""
    res, top = [], max(r[1] for r in rows)
    for i, (s, ns, c) in enumerate(rows):
        r = Rectangle(width=max(0.06, 7.0 * ns / top), height=0.7, color=c, fill_color=c, fill_opacity=0.6, stroke_width=2)
        r.move_to([-2.9 + r.width / 2, y0 - i * gap, 0])
        res.append((T(s, 24, FG).next_to([-2.9, r.get_y(), 0], LEFT, buff=0.3), r,
                    T(f"{ns:,} ns", 24, c, weight="BOLD").next_to(r, RIGHT, buff=0.2)))
    return res


NATIVE = ns_of("./app loop 200000")
TRACED = ns_of("strace -o /dev/null -e trace=openat ./app loop 20000")
FILTER = ns_of("strace -f -o /dev/null --seccomp-bpf -e trace=openat ./app loop 200000")
BEST = "time per call, best of 3, measured on a small VPS"


class Overhead(Sec):
    SID = "overhead"

    def body(self):
        t = title("What does listening cost?")
        b = ns_bars([("without strace", NATIVE, GREEN), ("with strace", TRACED, RED)])
        cap = T(BEST, 18, DIM).move_to([0, -0.1, 0])
        n = chip("100 times slower", RED, 28).move_to([0, -1.0, 0])
        w = T("don't trust timings taken under strace", 25, YELLOW).move_to([0, -1.95, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(cap))
        self.L(2, [FadeIn(x) for x in b[0]])
        self.L(3, FadeIn(b[1][0]), [GrowFromEdge(b[1][1], LEFT), FadeIn(b[1][2])])
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(w))
        self.L(9)


class Filter(Sec):
    SID = "filter"

    def body(self):
        t = title("A note for the clerk")
        nt = chip("the note: only call me for open", YELLOW, 27).move_to([0, 2.0, 0])
        b = ns_bars([("without strace", NATIVE, GREEN), ("with strace", TRACED, RED), ("with the note", FILTER, GREEN)], 1.05, 0.95)
        cap = T(BEST, 18, DIM).move_to([0, -1.55, 0])
        c = T("strace -f --seccomp-bpf -e trace=openat ./app loop", 22, FG, mono=True).move_to([0, -2.15, 0])
        self.add(t, *[x for r in b[:2] for x in r], cap)
        self.L(0)
        self.L(1)
        self.L(2, Indicate(b[1][1], color=YELLOW))
        self.L(3)
        self.L(4)
        self.L(5, up(nt))
        self.L(6)
        self.L(7, FadeIn(c))
        self.L(8, [FadeIn(x) for x in b[2]])
        self.L(9)


class Ebpf(Sec):
    SID = "ebpf"

    def body(self):
        t = title("eBPF: small programs inside the kernel")
        s = [box("tiny program", 3.2, 1.2, BLUE, size=24), box("the check", 3.2, 1.2, YELLOW, size=24, sub="safe? does it finish?", subsize=16),
             box("inside the kernel", 3.6, 1.2, GREEN, size=24)]
        r = row(*s, buff=1.1)
        n = chip("eBPF", PURPLE, 34)
        fit(stack(n, r, buff=0.9))
        a = [arrow(s[0], s[1], how="right"), arrow(s[1], s[2], how="right")]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s[0]))
        self.L(2)
        self.L(3, up(n))
        self.L(4)
        self.L(5)
        self.L(6, GrowArrow(a[0]), FadeIn(s[1]))
        self.L(7)
        self.L(8, GrowArrow(a[1]), FadeIn(s[2]))
        self.L(9)


class Bpftrace(Sec):
    SID = "bpftrace"

    def body(self):
        t = title("Listen to the whole machine")
        c = code(["tracepoint:syscalls:sys_enter_openat", '{ printf("%s %s\\n", comm, str(args.filename)); }'], 23,
                 head="bpftrace -e '...'  (from its tutorial, split over two lines)", language="text")
        k = row(chip("strace: one program", BLUE, 24), chip("bpftrace: everybody", GREEN, 24), buff=0.8)
        p = term(["$ bpftrace -e '...'"] + [l for l in OUT if l.startswith("ERROR: bpftrace")], 21, head=SHORT)
        fit(stack(c, k, p, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])), Transform(h, hl(c.lines[1])))
        self.L(3, FadeOut(h))
        self.L(4, up(k[0]), up(k[1]))
        self.L(5)
        self.L(6, FadeIn(p))
        self.L(7, Create(hl(p.lines[1], RED)))
        self.L(8)
        self.L(9)


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which one do you reach for?")
        g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in (
            ("one program is odd: strace", BLUE), ("it's slow: strace -c", GREEN),
            ("busy machine, or who is it?: bpftrace", PURPLE))], buff=0.22)
        p = term([l for l in OUT if l.startswith("strace: attach")], 21, head="strace -p on a running program")
        fit(stack(g, p, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3)
        self.L(4, up(g[1]))
        self.L(5, up(g[2]))
        self.L(6)
        self.L(7, FadeIn(p))
        self.L(8, Create(h := hl(p.lines[0], RED)))
        self.L(9, FadeOut(h))


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, (("a program has to ask the kernel", PURPLE), ("strace writes down every question", BLUE),
                            ("strace -c counts them", GREEN), ("listening is slow: a quick look only", RED),
                            ("the whole machine: eBPF and bpftrace", YELLOW)), "Next: tools 05, fuzzing")
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
