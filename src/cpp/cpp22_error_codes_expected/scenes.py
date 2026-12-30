"""cpp22 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
g++ 13.3, x86-64). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, Dot, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3)"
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


class S(Sec):
    def play_all(self, n, steps):
        """n sentences; steps maps a sentence number to its animations (none = just listen)."""
        for k in range(n):
            self.L(k, *steps.get(k, ()))


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  22", 20, BLUE, weight="BOLD")
        big = T("Errors without exceptions", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("a fire", 4.2, 1.3, RED, size=28, sub="throw", subsize=20),
                box("a missing file", 4.2, 1.3, GREEN, size=28, sub="just a Tuesday", subsize=20), buff=1.4)
        fit(stack(kick, big, bar, r, buff=0.6), top=3.3)
        self.play_all(9, {
            0: [[FadeIn(kick), Write(big, run_time=1.2)]],
            1: [FadeIn(r[0])],
            3: [FadeIn(r[1])],
            8: [GrowFromEdge(bar, LEFT)],
        })


OLD = ["class Fd {",
       "    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}",
       "    ~Fd() { if (fd_ >= 0) ::close(fd_); }",
       "    int fd_;                       // -1 means: it didn't work",
       "};"]


class Old(S):
    SID = "old"

    def body(self):
        t = title("The class we had")
        c = code(OLD, 24, head="demo/old.cpp (shortened)")
        n = chip("fd_ = -1, and nobody knows", RED, 26)
        fit(stack(c, n, buff=0.7))
        self.add(t)
        h = hl(VGroup(*c.lines[1:3]), GREEN)
        self.play_all(9, {
            1: [FadeIn(c)],
            2: [Create(h)],
            4: [Transform(h, hl(c.lines[1]))],
            6: [Transform(h, hl(c.lines[3], RED)), up(n)],
        })


class OldRun(S):
    SID = "old_run"

    def body(self):
        t = title("One typo")
        c = code(["Fd f(\"setings.txt\");           // a typo: this file doesn't exist"], 24, head="demo/old.cpp (excerpt)")
        p = term(["$ ./old", "file opened, let's read", "read: Bad file descriptor"], 26, head=ENV)
        n = row(chip("what happened: no such file", GREEN, 24), chip("what we heard: bad descriptor", RED, 24), buff=0.6)
        fit(stack(c, p, n, buff=0.55))
        hide(p)
        self.add(t)
        self.play_all(11, {
            1: [FadeIn(c)],
            3: [FadeIn(p)],
            5: [show(p, 1)],
            6: [show(p, 2), Create(hl(p.lines[2], RED))],
            8: [up(n[0])],
            10: [up(n[1])],
        })


class Parcel(S):
    SID = "parcel"

    def body(self):
        t = title("A parcel, or a card")
        door = box("your door", 3.4, 1.1, BLUE, size=28)
        a = box("the parcel", 4.4, 1.4, GREEN, size=30, sub="what you wanted", subsize=20)
        b = box("the card", 4.4, 1.4, YELLOW, size=30, sub="why you didn't get it", subsize=20)
        n = chip("always one of the two", FG, 26)
        two = row(a, b, buff=1.6)
        fit(stack(door, two, n, buff=0.75))
        a1, a2 = arrow(door, a, how="down"), arrow(door, b, how="down")
        self.add(t)
        self.play_all(11, {
            1: [FadeIn(door)],
            2: [[GrowArrow(a1), FadeIn(a)]],
            3: [[GrowArrow(a2), FadeIn(b)]],
            6: [up(n, run_time=0.5)],
            10: [Indicate(a, color=GREEN, scale_factor=1.08), Indicate(b, color=YELLOW, scale_factor=1.08)],
        })


class Expected(S):
    SID = "expected"

    def body(self):
        t = title("std::expected")
        ln = row(T("std::expected<", 34, mono=True), T("Fd", 34, GREEN, mono=True), T(",", 34, mono=True),
                 T("std::error_code", 34, YELLOW, mono=True), T(">", 34, mono=True), buff=0.12)
        frame = Rectangle(width=5.4, height=1.9, color=BLUE, stroke_width=4)
        good = box("the file", 4.4, 1.2, GREEN, size=28)
        bad = box("the reason", 4.4, 1.2, YELLOW, size=28)
        n = chip("you can see that it may fail", BLUE, 25)
        fit(stack(frame, ln, n, buff=0.65))
        good.move_to(frame)
        bad.move_to(frame)
        self.add(t)
        self.play_all(10, {
            1: [Create(frame)],
            2: [FadeIn(good)],
            3: [[FadeOut(good), FadeIn(bad)]],
            4: [FadeIn(ln)],
            5: [Indicate(ln[1], color=GREEN)],
            6: [Indicate(ln[3], color=YELLOW)],
            7: [up(n)],
        })


class Number(S):
    SID = "number"

    def body(self):
        t = title("What goes on the card?")
        two = T("2", 110, YELLOW, mono=True, weight="BOLD")
        q = T("two what?", 32, DIM)
        r = row(box("building A", 3.8, 1.3, BLUE, size=26, sub="room 2", subsize=22),
                box("building B", 3.8, 1.3, PURPLE, size=26, sub="room 2", subsize=22), buff=1.6)
        fit(stack(two, q, r, buff=0.5))
        self.add(t)
        self.play_all(9, {
            2: [FadeIn(two)],
            4: [up(q)],
            6: [[FadeIn(r[0]), FadeIn(r[1])]],
        })


class CodeScene(S):
    SID = "code"

    def body(self):
        t = title("error_code: the number and the building")
        c = code(["show(std::error_code(2, std::system_category()));",
                  "show(std::error_code(2, std::future_category()));"], 25, head="demo/codes.cpp (excerpt)")
        p = term(["$ ./codes  # shortened", "2 from system: No such file or directory",
                  "2 from future: Promise already satisfied"], 26, head=ENV)
        fit(stack(c, p, buff=0.7))
        hide(p)
        self.add(t)
        h = hl(c.lines[0], BLUE)
        self.play_all(10, {
            2: [FadeIn(c)],
            3: [Create(h), FadeIn(p)],
            4: [show(p, 1)],
            5: [Transform(h, hl(c.lines[1], PURPLE))],
            6: [show(p, 2)],
            8: [FadeOut(h)],
            9: [Create(hl(VGroup(*p.lines[1:3]), GREEN))],
        })


OPEN = ["static std::expected<Fd, std::error_code> open(const char* path) {",
        "    int fd = ::open(path, O_RDONLY);",
        "    if (fd < 0)",
        "        return std::unexpected(last_error());",
        "    return Fd(fd);",
        "}"]


class Open(S):
    SID = "open"

    def body(self):
        t = title("One function, two ways out")
        c = code(OPEN, 24, head="demo/fd.hpp (shortened)")
        r = row(chip("the card", YELLOW, 26), chip("the file", GREEN, 26), buff=1.2)
        fit(stack(c, r, buff=0.7))
        self.add(t)
        h = hl(c.lines[0], BLUE)
        self.play_all(9, {
            2: [FadeIn(c), Create(h)],
            3: [Transform(h, hl(c.lines[1]))],
            4: [Transform(h, hl(VGroup(*c.lines[2:4]))), up(r[0])],
            6: [Transform(h, hl(c.lines[4], GREEN)), up(r[1])],
            7: [FadeOut(h)],
        })


class Private(S):
    SID = "private"

    def body(self):
        t = title("If you have one, it's open")
        c = code(["private:",
                  "    explicit Fd(int fd) : fd_(fd) {}     // private: only open() can make one"], 24,
                 head="demo/fd.hpp (excerpt)")
        a, b, d = box("you", 2.4, 1.1, BLUE, size=28), box("open()", 3.0, 1.1, YELLOW, size=28), \
            box("an Fd that works", 4.2, 1.1, GREEN, size=28)
        r = row(a, b, d, buff=1.1)
        fit(stack(c, r, buff=1.0))
        a1, a2 = arrow(a, b, how="right"), arrow(b, d, how="right")
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(c)],
            3: [FadeIn(a), [GrowArrow(a1), FadeIn(b)]],
            4: [[GrowArrow(a2), FadeIn(d)]],
            6: [Indicate(d, color=GREEN, scale_factor=1.08)],
        })


class Use(S):
    SID = "use"

    def body(self):
        t = title("Look inside first")
        c = code(["auto f = Fd::open(path);",
                  "if (!f) {",
                  "    std::cout << path << \": \" << f.error().message() << '\\n';",
                  "    return;",
                  "}",
                  "std::cout << path << \": open\\n\";"], 25, head="demo/open.cpp (excerpt)")
        r = row(chip("settings.txt", GREEN, 24), chip("setings.txt", YELLOW, 24), chip("locked.txt", RED, 24), buff=0.7)
        fit(stack(c, r, buff=0.6))
        self.add(t)
        h = hl(c.lines[0], BLUE)
        self.play_all(10, {
            0: [FadeIn(c)],
            1: [Create(h)],
            2: [Transform(h, hl(c.lines[1]))],
            4: [Transform(h, hl(c.lines[2]))],
            5: [Transform(h, hl(c.lines[5], GREEN))],
            6: [FadeOut(h)],
            8: [FadeIn(r[0]), FadeIn(r[1]), FadeIn(r[2])],
        })


class UseRun(S):
    SID = "use_run"

    def body(self):
        t = title("Three files, three answers")
        p = term(["$ ./open", "settings.txt: open", "setings.txt: No such file or directory",
                  "locked.txt: Permission denied"], 28, head=ENV)
        o = chip("before: Bad file descriptor", RED, 24)
        fit(stack(p, o, buff=0.8))
        hide(p)
        self.add(t, p)
        self.play_all(10, {
            0: [show(p, 1)],
            2: [show(p, 2), Create(h := hl(p.lines[2], GREEN))],
            4: [FadeOut(h)],
            5: [show(p, 3)],
            8: [up(o)],
        })


class Forget(S):
    SID = "forget"

    def body(self):
        t = title("What if I forget to look?")
        c = code(["Fd::open(\"setings.txt\");                    // nobody takes the box",
                  "Fd f = Fd::open(\"setings.txt\").value(); // takes the file without looking"], 23,
                 head="demo/forget.cpp (excerpt)")
        a = term(["warning: ignoring return value of ... [-Wunused-result]"], 23, head="g++  # shortened")
        b = term(["stopped: bad access to std::expected without expected value"], 23, head="$ ./forget")
        n = chip("*f doesn't check: look first", YELLOW, 25)
        fit(stack(c, a, b, n, buff=0.4))
        self.add(t)
        h = hl(c.lines[0])
        self.play_all(11, {
            2: [FadeIn(c)],
            3: [Create(h)],
            4: [FadeIn(a)],
            5: [Transform(h, hl(c.lines[1], RED))],
            8: [FadeIn(b)],
            9: [FadeOut(h)],
            10: [up(n)],
        })


class Chain(S):
    SID = "chain"

    def body(self):
        t = title("Two steps, by hand")
        c = code(["auto f = Fd::open(path);",
                  "if (!f)",
                  "    return std::unexpected(f.error());      // pass the reason on",
                  "return f->read_some();"], 25, head="demo/chain.cpp, load_by_hand (excerpt)")
        r = row(box("open", 3.0, 1.0, BLUE, size=28), box("read", 3.0, 1.0, BLUE, size=28), buff=1.6)
        fit(stack(r, c, buff=0.7))
        a = arrow(r[0], r[1], how="right")
        self.add(t)
        h = hl(c.lines[1])
        self.play_all(9, {
            1: [FadeIn(r[0]), [GrowArrow(a), FadeIn(r[1])]],
            3: [FadeIn(c), Create(h)],
            4: [Transform(h, hl(c.lines[2]))],
            5: [Transform(h, hl(c.lines[3], GREEN))],
            6: [FadeOut(h)],
        })


class Then(S):
    SID = "then"

    def body(self):
        t = title("Two tracks")
        c = code(["return Fd::open(path)",
                  "    .and_then([](const Fd& f) { return f.read_some(); });"], 24, head="demo/chain.cpp, load (excerpt)")
        c.move_to([0, 1.65, 0])
        yu, yl = -0.35, -1.9
        hi = Line([-4.6, yu, 0], [3.6, yu, 0], color=GREEN, stroke_width=6)
        lo = Line([-2.0, yl, 0], [3.6, yl, 0], color=RED, stroke_width=6)
        sw = Line([-3.2, yu, 0], [-2.0, yl, 0], color=RED, stroke_width=6)
        s1 = T("open", 24).move_to([-4.0, yu + 0.4, 0])
        s2 = T("read", 24).move_to([0.6, yu + 0.4, 0])
        e1 = T("the text", 26, GREEN).next_to(hi, RIGHT, buff=0.3)
        e2 = T("the reason", 26, RED).next_to(lo, RIGHT, buff=0.3)
        train = Dot([-4.6, yu, 0], radius=0.18, color=YELLOW)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(c)],
            2: [[Create(hi), Create(lo)]],
            3: [[FadeIn(s1), FadeIn(s2), FadeIn(e1)]],
            4: [[FadeIn(train), Create(sw)], train.animate(run_time=0.7).move_to([-3.2, yu, 0])],
            5: [train.animate(run_time=0.4).move_to([-2.0, yl, 0])],
            6: [[train.animate(run_time=2.0).move_to([3.6, yl, 0]), FadeIn(e2)]],
            9: [Indicate(e1, color=GREEN), Indicate(e2, color=RED)],
        })


class Cost(S):
    SID = "cost"

    def body(self):
        t = title("A million words", "measured on a small VPS (demo/cost.cpp)")
        w = 7.0
        hd = [T("all fine", 26, GREEN, weight="BOLD"), T("every second one is bad", 26, RED, weight="BOLD")]
        vals = [("expected", 56, BLUE), ("throw", 56, PURPLE), ("expected", 51, BLUE), ("throw", 1260, PURPLE)]
        rows = []
        for (n, v, c), y in zip(vals, (1.0, 0.4, -1.0, -1.6)):
            lab = T(n, 24, FG)
            lab.move_to([-6.0 + lab.width / 2, y, 0])
            bar = Rectangle(width=w * v / 1260, height=0.36, stroke_width=0).set_fill(c, 1)
            bar.move_to([-3.9 + bar.width / 2, y, 0])
            rows.append(VGroup(lab, bar, T(f"{v} ms", 23, FG).next_to(bar, RIGHT, buff=0.2)))
        for h, y in zip(hd, (1.6, -0.4)):
            h.move_to([-6.0 + h.width / 2, y, 0])
        self.add(t)
        self.play_all(11, {
            3: [FadeIn(hd[0])],
            4: [[FadeIn(rows[0]), FadeIn(rows[1])]],
            5: [FadeIn(hd[1])],
            7: [FadeIn(rows[2])],
            8: [FadeIn(rows[3][0], run_time=0.5), GrowFromEdge(rows[3][1], LEFT), FadeIn(rows[3][2], run_time=0.5)],
        })


class Choose(S):
    SID = "choose"

    def body(self):
        t = title("Return it, or throw it?")
        q = box("will my caller deal with it, right here?", 8.6, 1.0, BLUE, size=27)
        a = box("return a box", 4.8, 1.4, GREEN, size=28, sub="missing file, typo", subsize=20)
        b = box("throw", 4.8, 1.4, PURPLE, size=28, sub="out of memory, deep inside", subsize=20)
        two = row(a, b, buff=1.8)
        fit(stack(q, two, buff=1.4))
        a1, a2 = arrow(q, a, how="down"), arrow(q, b, how="down")
        y = T("yes", 24, GREEN).next_to(a1, LEFT, buff=0.3)
        n = T("no", 24, PURPLE).next_to(a2, RIGHT, buff=0.3)
        self.add(t)
        self.play_all(10, {
            2: [FadeIn(q)],
            3: [[GrowArrow(a1), FadeIn(y)]],
            4: [FadeIn(a)],
            7: [[GrowArrow(a2), FadeIn(n)]],
            8: [FadeIn(b)],
        })


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("silent error", "comes back later, with the wrong story", RED),
                 ("expected", "one box: the thing, or the reason", GREEN),
                 ("error_code", "a number, and who it belongs to", YELLOW),
                 ("the choice", "expect it: return it.   rare: throw", BLUE)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in C++: optional and variant", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            4: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            5: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            7: [up(nx)],
        })
