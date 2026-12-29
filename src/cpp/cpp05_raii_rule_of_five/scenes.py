"""cpp05 scenes. Terminal text is copied from demo/out.txt (WSL2 Ubuntu 24.04, g++ 13.3
-std=c++20, strace 6.8); strace output starts at the program's first open of /dev/null."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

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


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def lines(panel, a, b, color=YELLOW):
    return hl(VGroup(*panel.lines[a:b]), color)


def obj(name, val, color=BLUE, w=2.4, h=1.3, size=36):
    """An object with its value: VGroup(frame, name, value)."""
    b = box(" ", w, h, color)
    n = T(name, 20, DIM).move_to([0, h / 2 - 0.27, 0])
    v = T("0" if val == " " else str(val), size, FG, weight="BOLD").move_to([0, -0.18, 0])
    if val == " ":                      # empty: an invisible placeholder
        v.set_opacity(0)
    return VGroup(b[0], n, v)


def val(o, s, color=FG, size=36):
    """A value text at the value position of an obj() (works for an empty one too)."""
    return T(str(s), size, color, weight="BOLD").move_to(o[0].get_center() + DOWN * 0.14 * o[0].height)


def chg(o, s, color=FG, size=36):
    """Fade the value of an obj() over to a new one (use inside one parallel step)."""
    v = val(o, s, color, size)
    old = o[2]
    o.remove(old)
    o.add(v)
    return [FadeOut(old), FadeIn(v)]


def dim(o):
    return o.animate.set_opacity(0.25)


def intro_card(num, name, size=54):
    kick = T(f"SYSTEMS PROGRAMMING  ·  C++  ·  {num}", 20, BLUE, weight="BOLD")
    return kick, T(name, size, weight="BOLD"), Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)


def recap_rows(items, nxt):
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.25)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.4))
    return g, n


ENV = "bash  (WSL2 Ubuntu 24.04, g++ 13.3)"
ST = "strace 6.8  (from the first open of /dev/null)"


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card("05", "Who closes the file?")
        c = code(["class Fd {",
                  "    Fd(const char* path);   // opens the file",
                  "    ~Fd();                  // closes the file",
                  "};"], 24, head="simplified")
        r = row(chip("rule of three", YELLOW, 24), chip("rule of five", PURPLE, 24), chip("rule of zero", GREEN, 24), buff=0.6)
        fit(stack(kick, big, bar, c, r, buff=0.45), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)], FadeIn(c))
        h = hl(c.lines[2], RED)
        self.L(1, Create(h))
        self.L(2)
        self.L(3, FadeOut(h))
        self.L(4, up(r[0]), up(r[1]), up(r[2]))
        self.L(5, Indicate(r[2], color=GREEN))


class Ticket(Sec):
    SID = "ticket"

    def body(self):
        t = title("A ticket for your coat")
        tk = obj("ticket", 3, YELLOW, 2.6, 1.6, 48)
        ct = box("your coat", 3.6, 1.6, PURPLE, size=28, sub="behind the counter", subsize=18)
        fd = T("file descriptor", 26, YELLOW)
        kf = T("open file, in the kernel", 26, PURPLE)
        n = chip("hand it back exactly once", GREEN, 28)
        r = row(tk, ct, buff=3.4)
        fit(stack(r, n, buff=1.7))
        fd.next_to(tk, DOWN, buff=0.25)
        kf.next_to(ct, DOWN, buff=0.25)
        a = arrow(tk, ct, how="right")
        self.add(t)
        self.L(0, FadeIn(ct))
        self.L(1, FadeIn(tk))
        self.L(2)
        self.L(3, GrowArrow(a))
        self.L(4)
        self.L(5, up(fd))
        self.L(6, up(kf))
        self.L(7, up(n))
        self.L(8)
        self.L(9, Indicate(tk, color=RED))


class Raii(Sec):
    SID = "raii"

    def body(self):
        t = title("Put the ticket inside an object")
        a = box("constructor", 3.2, 1.2, GREEN, sub="opens the file", subsize=18)
        b = box("the object lives", 3.6, 1.2, BLUE, sub="use the file", subsize=18)
        c = box("destructor", 3.2, 1.2, RED, sub="closes the file", subsize=18)
        r = row(a, b, c, buff=1.0)
        e = row(*[chip(s, YELLOW, 22) for s in ("the function ends", "early return", "an error is thrown")], buff=0.4)
        n = T("RAII", 44, GREEN, weight="BOLD")
        s = T("the object owns the resource", 24, DIM)
        fit(stack(r, e, stack(n, s, buff=0.15), buff=0.7))
        a1, a2 = arrow(a, b, how="right"), arrow(b, c, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b))
        self.L(2, [FadeIn(a), GrowArrow(a1)], [GrowArrow(a2), FadeIn(c)])
        self.L(3, Indicate(c, color=RED))
        self.L(4, up(e[0]), up(e[1]))
        self.L(5, up(e[2]))
        self.L(6)
        self.L(7, up(n))
        self.L(8, up(s))


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("First attempt")
        c = code(["explicit Fd(const char* path)",
                  "    : fd_(::open(path, O_RDONLY)) {}",
                  "~Fd() {",
                  "    if (::close(fd_) != 0)",
                  '        std::printf("close(%d) failed: ...", fd_, ...);',
                  "}",
                  "int fd_;"], 21, head="demo/fd_naive.cpp (shortened)")
        a, b = obj("a", 3, BLUE), obj("b", 3, RED)
        r = row(a, b, buff=2.8)
        fit(stack(c, r, buff=0.4))
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := lines(c, 0, 2, GREEN)))
        self.L(2, Transform(h, lines(c, 2, 6, RED)))
        self.L(3, FadeOut(h))
        self.L(4)
        self.L(5, FadeIn(a))
        self.L(6)
        self.L(7, Create(h2 := hl(c.lines[6])))
        self.L(8, [GrowArrow(ar), FadeIn(b)], FadeOut(h2))


class DoubleClose(Sec):
    SID = "double_close"

    def body(self):
        t = title("Closed twice")
        p = term(["$ ./fd_naive", "a=3 b=3", "close(3) failed: Bad file descriptor"], 23, head=ENV)
        q = term(["$ strace -e trace=openat,close ./fd_naive",
                  'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                  "close(3)                                = 0",
                  "close(3)                                = -1 EBADF (Bad file descriptor)"], 20, head=ST)
        a, b = obj("a", 3, BLUE, 2.0), obj("b", 3, YELLOW, 2.0)
        fit(stack(row(p, a, b, buff=0.5), q, buff=0.6))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)])
        self.L(1, FadeIn(p), show(p, 1))
        self.L(2, dim(b))
        self.L(3, dim(a))
        self.L(4, show(p, 2), Create(h := hl(p.lines[2], RED)))
        self.L(5, FadeOut(h), FadeIn(q))
        self.L(6, show(q, 1, 4), Create(hl(q.lines[3], RED)))
        self.L(7)
        self.L(8)


class Reuse(Sec):
    SID = "reuse"

    def body(self):
        t = title("Closed for somebody else")
        a = obj("a", 3, BLUE, 2.6)
        o = obj("another part of the program", 3, GREEN, 4.0)
        f1 = box("first file", 2.6, 0.9, PURPLE, size=22)
        f2 = box("new file", 4.0, 0.9, GREEN, size=22)
        p = term(["$ ./fd_naive reuse", "a=3 b=3", "other file got fd 3",
                  "read(other) failed: Bad file descriptor"], 22, head=ENV)
        top = row(stack(a, f1, buff=0.8), stack(o, f2, buff=0.8), buff=2.2)
        fit(stack(top, p, buff=0.35))
        hide(p)
        a1, a2 = arrow(a, f1, how="down"), arrow(o, f2, how="down")
        bad = arrow(a, f2, RED, how="right")
        self.add(t, a, f1, a1)
        self.L(0)
        self.L(1, [FadeOut(a1), dim(f1)], [FadeIn(f2), FadeIn(p)])
        self.L(2)
        self.L(3, [FadeIn(o), GrowArrow(a2)], show(p, 1, 3))
        self.L(4, GrowArrow(bad))
        self.L(5)
        self.L(6, dim(f2))
        self.L(7, show(p, 3), Create(hl(p.lines[3], RED)))
        self.L(8, Indicate(o, color=GREEN))
        self.L(9)


class Three(Sec):
    SID = "three"

    def body(self):
        t = title("The rule of three")
        a, b = obj("a", 3, BLUE), obj("b", 4, YELLOW)
        f = box("the same open file", 4.0, 1.0, PURPLE, size=22)
        pic = row(a, f, b, buff=1.6)
        c = code(["~Fd() { if (fd_ >= 0) ::close(fd_); }",
                  "Fd(const Fd& o) : fd_(o.fd_ >= 0 ? ::dup(o.fd_) : -1) {}",
                  "Fd& operator=(Fd o) noexcept {",
                  "    std::swap(fd_, o.fd_);",
                  "    return *this;",
                  "}"], 21, head="demo/fd_three.cpp (excerpt)")
        fit(stack(pic, c, buff=0.5))
        a1, a2 = arrow(a, f, how="right"), arrow(b, f, how="right")
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(f), GrowArrow(a1)])
        self.L(1, FadeIn(b))
        self.L(2, GrowArrow(a2))
        self.L(3)
        self.L(4, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(5, Transform(h, lines(c, 2, 6)))
        self.L(6, Transform(h, hl(c.lines[3])))
        self.L(7, FadeOut(h))
        self.L(8, Create(h := hl(c.lines[0], RED)), Transform(h, lines(c, 0, 6, GREEN)))


class ThreeTrace(Sec):
    SID = "three_trace"

    def body(self):
        t = title("Every ticket goes back once")
        p = term(["$ strace -e trace=openat,dup,close ./fd_three",
                  'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                  "dup(3)                                  = 4",
                  'openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 5',
                  "dup(3)                                  = 6",
                  "close(5)                                = 0",
                  "close(6)                                = 0",
                  "close(4)                                = 0",
                  "close(3)                                = 0"], 22, head=ST)
        n = chip("3, 4, 5, 6: each closed once", GREEN, 24)
        fit(stack(p, n, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), show(p, 2))
        self.L(2, show(p, 3), show(p, 4, 6))
        self.L(3, show(p, 6, 9))
        self.L(4, Create(h := lines(p, 5, 9, GREEN)))
        self.L(5, up(n))
        self.L(6)
        self.L(7, Transform(h, hl(p.lines[2])))


class Move(Sec):
    SID = "move"

    def body(self):
        t = title("Give it away instead")
        a, b = obj("old object", 3, BLUE, 3.0), obj("new object", " ", GREEN, 3.0)
        r = row(a, b, buff=3.6)
        n1 = chip("copy: ask for a new ticket, shred the old one", RED, 24)
        n2 = chip("move: hand it over", GREEN, 24)
        n3 = T("a destructor or a copy of your own switches the automatic moves off", 22, YELLOW)
        fit(stack(r, n1, n2, n3, buff=0.45))
        ar = arrow(a, b, how="right")
        v = val(b, "4", FG)
        w = val(b, "3", FG)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(b))
        self.L(2, GrowArrow(ar))
        self.L(3, FadeIn(v))
        self.L(4, a[2].animate.set_opacity(0))
        self.L(5, up(n1))
        self.L(6, [FadeOut(v), a[2].animate.set_opacity(1)], [a[2].animate.move_to(w)])
        self.L(7, up(n2))
        self.L(8)
        self.L(9, up(n3))
        self.L(10)


class Five(Sec):
    SID = "five"

    def body(self):
        t = title("The rule of five")
        c = code(["Fd(Fd&& o) noexcept : fd_(std::exchange(o.fd_, -1)) {}",
                  "",
                  "Fd& operator=(Fd&& o) noexcept {",
                  "    if (this != &o) { reset(); fd_ = std::exchange(o.fd_, -1); }",
                  "    return *this;",
                  "}",
                  "",
                  "void reset() { if (fd_ >= 0) ::close(fd_); fd_ = -1; }"], 21,
                 head="demo/fd_five.cpp (excerpt; noexcept is a macro there)")
        a, b = obj("other object", 3, BLUE, 2.8), obj("this object", " ", GREEN, 2.8)
        fit(stack(c, row(a, b, buff=2.4), buff=0.4))
        ar = arrow(a, b, how="right")
        v = val(b, "3", FG)
        m = val(a, "-1", DIM)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(1, [FadeIn(a), FadeIn(b)], [GrowArrow(ar), FadeIn(v)])
        self.L(2, [FadeOut(a[2]), FadeIn(m)])
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, Transform(h, hl(c.lines[7], GREEN)))
        self.L(7, Transform(h, lines(c, 2, 6)))
        self.L(8, FadeOut(h))


class MovedFrom(Sec):
    SID = "moved_from"

    def body(self):
        t = title("An empty hand")
        c = code(["Fd b = std::move(a);"], 26, head="demo/fd_five.cpp (excerpt)")
        a, b = obj("a", 3, BLUE), obj("b", " ", GREEN)
        p = term(["$ ./fd_five", "nothrow move: 1", "after move: a=-1 b=3", "v[0]=3 v[1]=4"], 23, head=ENV)
        n = row(chip("let it be destroyed", GREEN, 23), chip("give it a new value", GREEN, 23), buff=0.6)
        fit(stack(row(c, a, b, buff=0.7), p, n, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(c), [FadeIn(a), FadeIn(b)])
        self.L(1, FadeIn(p), Create(h := hl(p.lines[2])), chg(a, -1, DIM) + chg(b, 3))
        self.L(2, FadeOut(h))
        self.L(3, up(n[0]))
        self.L(4)
        self.L(5, up(n[1]))
        self.L(6)


class Noexcept(Sec):
    SID = "noexcept"

    def body(self):
        t = title("A promise: noexcept")
        c = code(["Fd(Fd&& o) noexcept : fd_(std::exchange(o.fd_, -1)) {}"], 21,
                 head="demo/fd_five.cpp (excerpt; noexcept is a macro there)")
        old = VGroup(obj("full vector", 3, BLUE, 2.6))
        new = row(obj("bigger place", " ", GREEN, 2.6), obj(" ", " ", GREEN, 2.6), buff=0)
        g = row(old, new, buff=2.6)
        fit(stack(c, g, buff=0.9))
        ar = arrow(old, new, how="right")
        q = T("move or copy?", 22, YELLOW).next_to(ar, UP, buff=0.12)
        op = 'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3'
        oh = 'openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 4'
        cl = "close({})                                = 0"
        p = term([op, oh, cl.format(3), cl.format(4)], 20, head="with noexcept: " + ST)
        r = term([op, oh, "dup(3)                                  = 5", cl.format(3), cl.format(5), cl.format(4)],
                 20, head="without noexcept: " + ST)
        fit(stack(p, r, buff=0.35, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, FadeOut(h), FadeIn(old))
        self.L(3, FadeIn(new), [GrowArrow(ar), FadeIn(q)])
        self.L(4)
        self.L(5)
        self.L(6, [FadeOut(m) for m in (c, old, new, ar, q)])
        self.L(7, FadeIn(p))
        self.L(8, FadeIn(r), Create(hl(r.lines[2], RED)))
        self.L(9)


class Zero(Sec):
    SID = "zero"

    def body(self):
        t = title("The rule of zero")
        five = row(*[chip(s, YELLOW, 18) for s in ("destructor", "copy constructor", "copy assignment", "move constructor", "move assignment")], buff=0.2)
        u = box("unique_ptr", 4.2, 1.1, GREEN, size=28, sub="moves, never copies, cleans up", subsize=17)
        c = code(["// closes the file (one line of the small helper)",
                  "void operator()(pointer p) const noexcept { ::close(p.fd); }",
                  "using UniqueFd = std::unique_ptr<int, FdCloser>;"], 20, head="demo/fd_zero.cpp (shortened)")
        d = code(["struct Logger {", "    UniqueFd fd;", "    std::string name;", "};"], 23, head="demo/fd_zero.cpp (excerpt)")
        fit(stack(five, u, buff=0.9), top=2.4, bottom=-0.6)
        fit(stack(c, d, buff=0.5))
        self.add(t)
        self.L(0, up(five))
        self.L(1, Indicate(five, color=RED))
        self.L(2)
        self.L(3, FadeIn(u))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, [FadeOut(five), FadeOut(u)], FadeIn(c))
        self.L(8, FadeIn(d))
        self.L(9, Create(h := lines(d, 1, 3, GREEN)))
        self.L(10, FadeOut(h))


class ZeroDemo(Sec):
    SID = "zero_demo"

    def body(self):
        t = title("Safer, with less code")
        p = term(["$ ./fd_zero", "a.fd=-1 b.fd=3", "sizeof(UniqueFd)=4 sizeof(int)=4",
                  "$ strace -e trace=openat,close ./fd_zero",
                  'openat(AT_FDCWD, "/dev/null", O_RDONLY) = 3',
                  "close(3)                                = 0"], 21, head=ENV + "  # shortened")
        e = term(["$ g++ -std=c++20 -DTRY_COPY fd_zero.cpp -o fd_zero_err",
                  "fd_zero.cpp:37:16: error: use of deleted function",
                  "    ‘Logger::Logger(const Logger&)’"], 21, head=ENV + "  # shortened, wrapped")
        fit(stack(p, e, buff=0.35, aligned_edge=LEFT))
        hide(p)
        hide(e)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), Create(h := hl(p.lines[1], GREEN)))
        self.L(2, show(p, 3, 6), Transform(h, lines(p, 4, 6, GREEN)))
        self.L(3, show(p, 2), Transform(h, hl(p.lines[2])))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(e))
        self.L(6, show(e, 1, 3))
        self.L(7, Create(h := lines(e, 1, 3, RED)))
        self.L(8)
        self.L(9)


class Guide(Sec):
    SID = "guide"

    def body(self):
        t = title("Which rule do I use?")
        a = box("most classes: rule of zero", 9.0, 1.0, GREEN, size=27, sub="write nothing", subsize=18)
        m = row(*[chip(s, GREEN, 22) for s in ("string", "vector", "unique_ptr")], buff=0.5)
        b = box("one small owner class: rule of five", 9.0, 1.0, PURPLE, size=27, sub="a file, a lock, a piece of memory", subsize=18)
        c = code(["Fd(const Fd&) = delete;   // no copies, please"], 23, head="example (hand-written)")
        fit(stack(a, m, b, c, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, up(a))
        self.L(2, up(m))
        self.L(3, FadeIn(b[0]))
        self.L(4, FadeIn(b[1][1]))
        self.L(5, FadeIn(b[1][0]))
        self.L(6)
        self.L(7, FadeIn(c))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g, n = recap_rows((("an object owns the resource, and gives it back", BLUE),
                           ("rule of three: decide what a copy means", YELLOW),
                           ("rule of five: a move leaves the old object empty", PURPLE),
                           ("rule of zero: wrap it once, then write nothing", GREEN)),
                          "Next: C++ 06, move semantics")
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
