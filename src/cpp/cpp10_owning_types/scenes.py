"""cpp10 scenes. Terminal panels are read from demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, g++ 13.3); code panels are excerpts read from the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, LaggedStart,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def out(a, b=None, start=0):
    """Real lines of demo/out.txt, from the one containing a to the next one containing b."""
    i = next(k for k in range(start, len(OUT)) if a in OUT[k])
    j = i if b is None else next(k for k in range(i, len(OUT)) if b in OUT[k])
    return OUT[i:j + 1]


def part(name, a, b=None, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = i if b is None else next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def src(lines, name, size=22, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}")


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


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def num(where, v, color=FG, size=44, dy=0.0):
    """A big value drawn on top of a box."""
    return T(str(v), size, color, weight="BOLD").move_to([where.get_x(), where.get_y() + dy, 0])


def swap(a, b):
    return [FadeOut(a), FadeIn(b)]


def intro(n, name, size=52):
    k = T(f"SYSTEMS PROGRAMMING  ·  C++  ·  {n}", 20, BLUE, weight="BOLD")
    b = T(name, size, weight="BOLD")
    return k, b, Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)


def recap(sec, items, nxt, first=1):
    """Recap boxes; items = [(text, colour)]. Returns (title, boxes, next line), already placed."""
    t = title("What to remember")
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.25)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.4))
    sec.add(t)
    return g, n


def lockers(n=6, w=1.35, h=1.5):
    """A row of numbered lockers (file descriptors)."""
    g = VGroup()
    for i in range(n):
        r = Rectangle(width=w, height=h, color=DIM, fill_color=PANEL, fill_opacity=1, stroke_width=3)
        g.add(VGroup(r, T(str(i), 22, DIM, mono=True).move_to(r.get_top() + DOWN * 0.28)))
    return g.arrange(RIGHT, buff=0.12)


def thing(locker, s, color, size=18):
    return T(s, size, color, weight="BOLD").move_to([locker.get_x(), locker.get_y() - 0.2, 0])


class Intro(Sec):
    SID = "intro"

    def body(self):
        k, big, bar = intro("10", "Writing your own owner")
        u = box("unique_ptr", 3.4, 1.0, GREEN, size=24, sub="owns a pointer", subsize=16)
        f = box("?", 3.4, 1.0, YELLOW, size=30, sub="owns an open file", subsize=16)
        m = box("UniqueFd", 3.4, 1.0, YELLOW, size=24, sub="owns an open file", subsize=16)
        r = row(u, f, buff=1.4)
        fit(stack(k, big, bar, r, buff=0.55), top=3.0)
        m.move_to(f)
        self.L(0, [FadeIn(k), Write(big, run_time=1.2)])
        self.L(1, FadeIn(u))
        self.L(2)
        self.L(3, FadeIn(f))
        self.L(4, [FadeOut(f), FadeIn(m)], GrowFromEdge(bar, LEFT))
        self.L(5)
        self.L(6, m[0].animate.set_stroke(RED))
        self.L(7, m[0].animate.set_stroke(GREEN))


class Locker(Sec):
    SID = "locker"

    def body(self):
        t = title("An open file is a number")
        ls = lockers().move_to([0, 0.7, 0])
        std = VGroup(*[thing(ls[i], "in use", DIM, 16) for i in range(3)])
        y = thing(ls[3], "yours", GREEN)
        o = thing(ls[3], "theirs", RED)
        key = chip("key 3", YELLOW, 22).next_to(ls[3], DOWN, buff=0.5)
        n = chip("file descriptor (fd)", BLUE, 26).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(x) for x in ls], lag_ratio=0.15, run_time=1.6), FadeIn(std))
        self.L(2, ls[3][0].animate.set_stroke(GREEN))
        self.L(3, FadeIn(y), up(key))
        self.L(4, [FadeOut(y), FadeOut(key)], ls[3][0].animate.set_stroke(DIM))
        self.L(5, FadeIn(o))
        self.L(6, Create(h := hl(ls[3])))
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9, up(n))


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("The first try")
        l = part("bad_copy.cpp", "struct NaiveFd", "};")
        l[0] = "struct NaiveFd {"
        l[2] = "    ~NaiveFd() { ::close(fd); }"
        c = code(l, 25, head="demo/bad_copy.cpp (shortened)")
        d = code(['NaiveFd a{::open("a.txt", ...)};', "NaiveFd b = a;"], 25)
        ls = row(chip("a: 3", BLUE, 26), chip("b: 3", GREEN, 26), buff=1.0)
        fit(stack(c, d, ls, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[2])))
        self.L(2, FadeOut(h))
        hide(d)
        self.L(3, FadeIn(d), FadeIn(ls[0]))
        self.L(4, show(d, 1))
        self.L(5)
        self.L(6, Create(h2 := hl(d.lines[1], RED)))
        self.L(7, FadeIn(ls[1]))
        self.L(8)


class WrongFile(Sec):
    SID = "wrong_file"

    def body(self):
        t = title("Closed twice")
        l = ["$ ./bad_copy", *out("a.fd = 3, b.fd = 3", "write(log) failed")]
        p = tm(l, 26)
        ls = lockers(4, 1.6, 1.3)
        fit(stack(p, ls, buff=0.6))
        a = thing(ls[3], "a.txt", GREEN)
        g = thing(ls[3], "log.txt", BLUE)
        hide(p)
        self.add(t)
        self.L(0, [FadeIn(p), FadeIn(ls)])
        self.L(1, show(p, 1), FadeIn(a))
        self.L(2)
        self.L(3, show(p, 2), FadeOut(a))
        self.L(4)
        self.L(5, Indicate(ls[3], color=YELLOW))
        self.L(6, show(p, 3), FadeIn(g))
        self.L(7, show(p, 4))
        self.L(8, FadeOut(g), Create(h := hl(VGroup(p.lines[3], p.lines[4]))))
        self.L(9, show(p, 5), Transform(h, hl(p.lines[5], RED)))


class Slowly(Sec):
    SID = "slowly"

    def body(self):
        t = title("Two keys, one locker")
        lk = Rectangle(width=2.6, height=2.6, color=YELLOW, fill_color=PANEL, fill_opacity=1, stroke_width=4).move_to([0, 0.6, 0])
        n = T("3", 34, YELLOW, mono=True).move_to([0, 1.5, 0])
        you, me = box("you", 2.0, 1.0, BLUE, size=26).move_to([-4.8, 0.6, 0]), box("me", 2.0, 1.0, GREEN, size=26).move_to([4.8, 0.6, 0])
        k1, k2 = chip("key 3", YELLOW, 20).next_to(you, DOWN, buff=0.2), chip("key 3", YELLOW, 20).next_to(me, DOWN, buff=0.2)
        ours = T("our things", 22, FG).move_to([0, 0.3, 0])
        st = T("a stranger's\nthings", 22, PURPLE).move_to([0, 0.3, 0])
        a1, a2 = arrow(you, lk, BLUE, how="right"), arrow(me, lk, RED, how="right")
        w = chip("the code that breaks isn't the code that's wrong", RED, 24).move_to([0, -1.85, 0])
        self.add(t)
        self.L(0, [FadeIn(lk), FadeIn(n), FadeIn(ours)])
        self.L(1, [FadeIn(you), FadeIn(k1)], [FadeIn(me), FadeIn(k2)])
        self.L(2, GrowArrow(a1), [FadeOut(ours), FadeOut(k1)])
        self.L(3, FadeOut(a1), FadeIn(st))
        self.L(4, Indicate(k2, color=YELLOW))
        self.L(5, GrowArrow(a2), FadeOut(st))
        self.L(6)
        self.L(7, Create(hl(lk, RED)))
        self.L(8)
        self.L(9, up(w))
        self.L(10)


class Rule(Sec):
    SID = "rule"

    def body(self):
        t = title("Every number has exactly one owner")
        p1, p2 = box("no copies", 4.4, 1.0, RED, size=28), box("but you can hand it over", 6.4, 1.0, GREEN, size=28)
        r = row(p1, p2, buff=0.6)
        a, b = box("old owner", 3.2, 1.6, BLUE, size=22), box("new owner", 3.2, 1.6, GREEN, size=22)
        q = row(a, b, buff=2.6)
        n = T("-1 means: I own nothing", 28, YELLOW)
        fit(stack(r, q, n, buff=0.5))
        for x in (a, b):
            x[1].move_to([x.get_x(), x.get_top()[1] - 0.35, 0])
        v1, v2 = num(a, 3, dy=-0.25), num(b, 3, dy=-0.25)
        e, m = num(a, "?", DIM, dy=-0.25), num(a, -1, YELLOW, dy=-0.25)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(v1)])
        self.L(2)
        self.L(3, up(p1))
        self.L(4, up(p2))
        self.L(5, FadeIn(b), [v1.animate.move_to(v2), FadeIn(e)])
        self.L(6, Indicate(e, color=YELLOW))
        self.L(7)
        self.L(8, swap(e, m), up(n))


class ClassScene(Sec):
    SID = "class"

    def body(self):
        t = title("UniqueFd, the first half")
        l = ["class UniqueFd {",
             "    explicit UniqueFd(int fd) noexcept : fd_(fd) {}", "",
             "    UniqueFd(const UniqueFd&) = delete;",
             "    UniqueFd& operator=(const UniqueFd&) = delete;", "",
             "    int fd_ = -1;        // 0 is a valid fd!", "};"]
        c = code(l, 25, head="demo/unique_fd.h (shortened)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[6])))
        self.L(2, Transform(h, hl(c.lines[1], BLUE)))
        self.L(3, Transform(h, hl(VGroup(*c.lines[3:5]), GREEN)))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, Indicate(VGroup(*c.lines[3:5]), color=GREEN))


class Compile(Sec):
    SID = "compile"

    def body(self):
        t = title("The bug that can't be built")
        c = code(["UniqueFd a;", "UniqueFd b = a;"], 28, head="copy_err.cpp (made by demo/run.sh, excerpt)")
        e = out("copy_err.cpp:2:38: error")[0].split(" error: ")
        p = tm([e[0], "error: " + e[1]], 22, ENV + "  # line wrapped")
        r = row(chip("hurts another file, some other day", RED, 23), chip("doesn't compile", GREEN, 23), buff=1.3)
        fit(stack(c, p, r, buff=0.6))
        a = arrow(r[0], r[1], how="right")
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(1, FadeIn(p))
        self.L(2, Create(h2 := hl(p.lines[1], RED)))
        self.L(3)
        self.L(4, [FadeOut(h), FadeOut(h2)])
        self.L(5, up(r[0]))
        self.L(6, GrowArrow(a), up(r[1]))
        self.L(7)


class Move(Sec):
    SID = "move"

    def body(self):
        t = title("Handing it over")
        l = ["int release() noexcept {", "    return std::exchange(fd_, -1);", "}", "",
             "UniqueFd(UniqueFd&& o) noexcept : fd_(o.release()) {}"]
        c = code(l, 24, head="demo/unique_fd.h (shortened)")
        a, b = box("old", 2.6, 1.4, BLUE, size=20), box("new", 2.6, 1.4, GREEN, size=20)
        r = row(a, b, buff=2.6)
        fit(stack(c, r, buff=0.6))
        for x in (a, b):
            x[1].move_to([x.get_x(), x.get_top()[1] - 0.3, 0])
        v, w, m = num(a, 3, dy=-0.2), num(b, 3, dy=-0.2), num(a, -1, YELLOW, dy=-0.2)
        hide(c, 0)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(v)])
        self.L(1, FadeIn(c), show(c, 0, 3))
        self.L(2, Create(h := hl(c.lines[1])))
        self.L(3)
        self.L(4, FadeOut(h), show(c, 4))
        self.L(5, FadeIn(b), [v.animate.move_to(w), FadeIn(m)])
        self.L(6, Indicate(a, color=YELLOW))
        self.L(7)
        self.L(8, Indicate(m, color=YELLOW))
        self.L(9)


class Reset(Sec):
    SID = "reset"

    def body(self):
        t = title("One place that cleans up")
        l = ["void reset(int fd = -1) noexcept {", "    int old = std::exchange(fd_, fd);",
             "    if (old >= 0) ::close(old);", "}", "", "~UniqueFd() { reset(); }", "",
             "UniqueFd& operator=(UniqueFd&& o) noexcept {", "    reset(o.release());", "    return *this;", "}"]
        c = code(l[:6], 24, head="demo/unique_fd.h (excerpt)")
        d = code(l[7:], 24)
        n = row(chip("get", BLUE, 23), chip("release", YELLOW, 23), chip("reset", GREEN, 23), T("same names as unique_ptr", 22, DIM), buff=0.5)
        fit(stack(c, d, n, buff=0.25))
        hide(c, 4)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[1:3]))))
        self.L(2, Transform(h, hl(c.lines[2])))
        self.L(3, FadeOut(h))
        self.L(4, show(c, 5))
        self.L(5, FadeIn(d), Create(h2 := hl(d.lines[1], BLUE)))
        self.L(6, Transform(h2, hl(c.lines[2], GREEN)))
        self.L(7, FadeOut(h2), up(n))
        self.L(8)


class Use(Sec):
    SID = "use"

    def body(self):
        t = title("Watch it work")
        o = out("a=3", "sizeof(UniqueFd)")
        o = [x for x in o if "self-move" not in x and "vector" not in x]
        p = tm(["$ ./basic", *o], 25, SHORT)
        a, b = box("a", 2.2, 1.5, BLUE, size=22), box("b", 2.2, 1.5, GREEN, size=22)
        fit(row(p, stack(a, b, buff=0.5), buff=0.9))
        for x in (a, b):
            x[1].move_to([x.get_x(), x.get_top()[1] - 0.3, 0])
        va, vm = num(a, 3, dy=-0.2), num(a, -1, YELLOW, dy=-0.2)
        v3, v4, v0 = num(b, 3, dy=-0.2), num(b, 4, dy=-0.2), num(b, -1, YELLOW, dy=-0.2)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), [FadeIn(a), FadeIn(va)])
        self.L(2, FadeIn(b))
        self.L(3, show(p, 2), [*swap(va, vm), FadeIn(v3)])
        self.L(4, show(p, 3), swap(v3, v4))
        self.L(5, show(p, 4))
        self.L(6, swap(v4, v0))
        self.L(7)
        self.L(8, show(p, 5), Create(hl(p.lines[5], GREEN)))
        self.L(9)


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("When something throws")
        c = code(["static void load_raw(const char* path) {", "    int fd = ::open(path, O_RDONLY | O_CLOEXEC);",
                  *part("leak.cpp", "parse(fd); ", "}")], 21, head="demo/leak.cpp (shortened: error check left out)")
        d = src(part("leak.cpp", "static void load_owned", "}"), "leak.cpp", 21)
        fit(stack(c, d, buff=0.35, aligned_edge=LEFT))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[2], RED)))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[3], RED)), c.lines[3].animate.set_opacity(0.3))
        self.L(6, FadeOut(h), FadeIn(d))
        self.L(7, Create(h2 := hl(d.lines[2], RED)))
        self.L(8, Transform(h2, hl(d.lines[3], GREEN)))
        self.L(9)


class LeakRun(Sec):
    SID = "leak_run"

    def body(self):
        t = title("A thousand bad days")
        p = tm(["$ ./leak", *out("open fds at start", "after 1000 failed load_owned")], 23)
        s = 9.0 / 1100
        bars = VGroup()
        for n, c, name in ((4, DIM, "at the start"), (1004, RED, "raw: +1000"), (1004, GREEN, "owned: +0")):
            r = Rectangle(width=max(n * s, 0.06), height=0.5, color=c, fill_color=c, fill_opacity=0.5, stroke_width=0)
            bars.add(VGroup(T(name, 20, c), r))
        for k, g in enumerate(bars):
            g[0].move_to([-5.0, -k * 0.75, 0])
            g[1].move_to([-3.6 + g[1].width / 2, -k * 0.75, 0])
        fit(stack(p, bars, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), FadeIn(bars[0]))
        self.L(2, show(p, 2), [FadeIn(bars[1][0]), GrowFromEdge(bars[1][1], LEFT)])
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, show(p, 3), [FadeIn(bars[2][0]), GrowFromEdge(bars[2][1], LEFT)])
        self.L(7)
        self.L(8)
        self.L(9)


class Half(Sec):
    SID = "half"

    def body(self):
        t = title("A job that's only half done")
        lg = box("Log", 7.0, 1.4, BLUE, size=22)
        c = code(["fd_.reset();", "path_ = p;", "fd_ = open_fd(p.c_str(), ...);   // may throw"], 25, head="demo/strong.cpp, reopen_basic (shortened)")
        g = stack(lg, c, buff=0.6)
        n = chip("the old one is closed, the new one never came", RED, 24)
        fit(stack(g, n, buff=0.5))
        lg[1].move_to([lg.get_left()[0] + 0.7, lg.get_y(), 0])
        f, pa = chip("fd 3", GREEN, 23).move_to([-0.8, lg.get_y(), 0]), chip("app.log", GREEN, 23).move_to([1.8, lg.get_y(), 0])
        f2, pb = chip("fd -1", RED, 23).move_to(f), chip("new path", RED, 23).move_to(pa)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(lg), [FadeIn(f), FadeIn(pa)])
        self.L(3)
        self.L(4, FadeIn(c), Create(h := hl(c.lines[0])), Transform(h, hl(c.lines[1])), Transform(h, hl(c.lines[2])))
        self.L(5, Transform(h, hl(c.lines[2], RED)))
        self.L(6, [*swap(f, f2), *swap(pa, pb)])
        self.L(7, up(n))
        self.L(8)


class Strong(Sec):
    SID = "strong"

    def body(self):
        t = title("First collect, then change")
        l = ["UniqueFd nf = open_fd(p.c_str(), ...);   // may throw", "std::string np = p;                      // may throw", "",
             "fd_ = std::move(nf);                     // can't throw", "path_ = std::move(np);"]
        c = code(l, 23, head="demo/strong.cpp, reopen_strong (shortened)")
        r = row(chip("risky work, on the side", RED, 25), chip("then the changes", GREEN, 25), buff=1.4)
        n = T("everything changes, or nothing does", 30, YELLOW)
        fit(stack(c, r, n, buff=0.6))
        a = arrow(r[0], r[1], how="right")
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], RED)))
        self.L(2, Transform(h, hl(VGroup(*c.lines[0:2]), RED)), up(r[0]))
        self.L(3)
        self.L(4, Transform(h, hl(VGroup(*c.lines[3:5]), GREEN)), [GrowArrow(a), up(r[1])])
        self.L(5)
        self.L(6, FadeOut(h), up(n))
        self.L(7, Indicate(n, color=YELLOW))
        self.L(8)
        self.L(9)


class StrongRun(Sec):
    SID = "strong_run"

    def body(self):
        t = title("A folder that doesn't exist")
        a = out("start:  ", "after reopen_basic")
        i = OUT.index(a[-1])
        b = out("start:  ", "after reopen_strong", i)
        p, q = tm(["$ ./strong", *a], 22, SHORT), tm(b, 22, "the same program, reopen_strong")
        n = chip("risky part first, changes last", GREEN, 25)
        fit(stack(p, q, n, buff=0.4, ))
        q.align_to(p, LEFT)
        hide(p)
        hide(q, 0)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1)
        self.L(2, show(p, 2), show(p, 3))
        self.L(3, Create(h := hl(p.lines[3], RED)))
        self.L(4, FadeIn(q), show(q, 0, 2))
        self.L(5, show(q, 2), Create(hl(q.lines[2], GREEN)))
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, [
            ("one thing, one owner: delete the copy", BLUE),
            ("moving leaves the old owner empty", YELLOW),
            ("the destructor cleans up, even after a throw", GREEN),
            ("risky work first, changes last", PURPLE)], "Next: cpp 11, how objects lie in memory")
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
