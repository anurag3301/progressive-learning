"""rust01 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS: Ubuntu 24.04,
g++ 13.3, rustc 1.75); wrapped or shortened panels say so in the head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, Cross, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, rustc 1.75)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    return g.move_to([0, (top + bottom) / 2, 0])


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.6, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def rs(lines, size=24, head=None):
    return code(lines, size, head=head, language="rust")


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def key(color=YELLOW, s=1.0):
    ring = Circle(0.2, color=color, stroke_width=6)
    bar = Line(ring.get_right(), ring.get_right() + RIGHT * 0.55, color=color, stroke_width=6)
    e = bar.get_end()
    teeth = [Line(e + LEFT * d, e + LEFT * d + DOWN * 0.18, color=color, stroke_width=6) for d in (0.03, 0.2)]
    return VGroup(ring, bar, *teeth).scale(s)


def holder(label, color, w=2.8, h=1.7, size=26):
    """A box with its label on top and room for something it holds."""
    b = box(label, w, h, color, size=size)
    b[1].move_to([b.get_x(), b.get_top()[1] - 0.38, 0])
    return b


def inside(m, b):
    return m.move_to([b.get_x(), b.get_y() - 0.25, 0])


class S(Sec):
    """One moving highlight per scene: self.m(target, color) creates it, then moves it."""
    h = None

    def m(self, mob, color=YELLOW):
        new = hl(mob, color)
        if self.h is None:
            self.h = new
            return Create(new)
        return Transform(self.h, new)

    def off(self):
        h, self.h = self.h, None
        return FadeOut(h)


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  01", 20, BLUE, weight="BOLD")
        big = T("Who owns the key?", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        you, fr = holder("you", BLUE), holder("a friend", GREEN)
        r = row(you, fr, buff=3.0)
        tags = row(chip("C++: finds out while running", PURPLE, 24), chip("Rust: finds out before running", GREEN, 24))
        fit(stack(kick, big, bar, r, tags, buff=0.42), top=3.3)
        k = inside(key(), you)
        a = arrow(you, fr, how="right")
        q = inside(T("?", 44, RED, weight="BOLD"), you)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)], [FadeIn(r), FadeIn(k)])
        self.L(1, GrowArrow(a), k.animate.move_to(inside(key(), fr)))
        self.L(2, FadeIn(q))
        self.L(3)
        self.L(4)
        self.L(5, Indicate(q, color=RED))
        self.L(6)
        self.L(7, up(tags[0]), up(tags[1]))
        self.L(8, Indicate(tags[1], color=GREEN))


class OneKey(S):
    SID = "one_key"

    def body(self):
        t = title("An open file is a key you hold")
        p, f = holder("your program", BLUE, 3.4), box("the file", 3.0, 1.7, DIM, size=26)
        r = row(p, f, buff=3.2)
        c1, c2, c3 = chip("nobody closes it", RED, 24), chip("closed twice", RED, 24), chip("exactly one owner", GREEN, 24)
        cs = row(c1, c2, c3)
        n = chip("RAII: an object that cleans up after itself", YELLOW, 24)
        fit(stack(r, cs, n, buff=0.6))
        k = inside(row(key(), T("3", 34, YELLOW, weight="BOLD"), buff=0.25), p)
        a = arrow(p, f, how="right")
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(f))
        self.L(2, [GrowArrow(a), FadeIn(k)])
        self.L(3, Indicate(k))
        self.L(4)
        self.L(5, up(c1))
        self.L(6, up(c2))
        self.L(7, up(c3))
        self.L(8)
        self.L(9, up(n))


CPP_MAIN = ['FileHandle a("/tmp/rust01_a.txt", "a");',
            'a.write("hello\\n");',
            "FileHandle b = std::move(a);",
            'a.write("oops\\n");']


class CppCode(S):
    SID = "cpp_code"

    def body(self):
        t = title("C++: the mistake")
        c = code(CPP_MAIN, 26, head="demo/handle.cpp, main()  (shortened)")
        g = term(["$ g++ -std=c++20 -O2 -Wall -Wextra handle.cpp -o handle_cpp"], 22, head=ENV)
        n = chip("no warning", RED, 26)
        fit(stack(c, g, n, buff=0.45))
        for i in (2, 3):
            c.lines[i].set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[0]))
        self.L(2, self.m(c.lines[1], GREEN))
        self.L(3, show(c, 2), self.m(c.lines[2], BLUE))
        self.L(4, show(c, 3), self.m(c.lines[3], RED))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(g))
        self.L(8, up(n))


CPP_RUN = ["$ ./handle_cpp", "open  a -> fd 3", "write a: 6", "write a: -1 (failed)", "write a: 9",
           "close a (fd 3)", "end of main", "close a (fd -1)", "close a (fd -1)"]


class CppRun(S):
    SID = "cpp_run"

    def body(self):
        t = title("C++: the mistake shows up while running")
        r = term(CPP_RUN, 24, head=ENV)
        n = chip("it works because we remembered everything", YELLOW, 24)
        fit(stack(r, n, buff=0.35))
        hide(r)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, show(r, 1, 3), self.m(r.lines[2], GREEN))
        self.L(2, show(r, 3), self.m(r.lines[3], RED))
        self.L(3)
        self.L(4)
        self.L(5, show(r, 4, 7), self.m(r.lines[5], GREEN))
        self.L(6, show(r, 7, 9), self.m(VGroup(*r.lines[7:9]), YELLOW))
        self.L(7)
        self.L(8)
        self.L(9, up(n))


RS_MAIN = ['let mut a = FileHandle::create("/tmp/rust01_a.txt", "a");',
           'a.write("hello\\n");',
           "let b = a;",
           "consume(b);",
           'a.write("oops\\n");']


class RustCode(S):
    SID = "rust_code"

    def body(self):
        t = title("Rust: the same story")
        c = rs(RS_MAIN[:3] + [RS_MAIN[4], RS_MAIN[3]], 26, head="demo/handle.rs, main()  (shortened)")
        n = chip("assignment moves", GREEN, 26)
        fit(stack(c, n, buff=0.7))
        for i in (2, 3, 4):
            c.lines[i].set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[0]))
        self.L(2, self.m(c.lines[1], GREEN))
        self.L(3, show(c, 2), self.m(c.lines[2], BLUE))
        self.L(4)
        self.L(5, up(n))
        self.L(6, show(c, 4), self.m(c.lines[4], BLUE))
        self.L(7, show(c, 3), self.m(c.lines[3], RED))


RS_ERR = ["error[E0382]: borrow of moved value: `a`",
          "38 |     let b = a;",
          "   |             - value moved here",
          '40 |     a.write("oops\\n");',
          "   |     ^ value borrowed here after move"]


class RustError(S):
    SID = "rust_error"

    def body(self):
        t = title("Rust: no program, but an explanation")
        e = term(RS_ERR, 25, head="rustc 1.75, demo/handle.rs with the bad line  # shortened")
        cs = row(chip("C++: found while running", PURPLE, 24), chip("Rust: found while compiling", GREEN, 24))
        fit(stack(e, cs, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(e))
        self.L(2, self.m(e.lines[0], RED))
        self.L(3, self.m(VGroup(*e.lines[1:3]), BLUE))
        self.L(4, self.m(VGroup(*e.lines[3:5]), YELLOW))
        self.L(5)
        self.L(6, self.off(), up(cs[0]))
        self.L(7, up(cs[1]))
        self.L(8)
        self.L(9, Indicate(cs[1], color=GREEN))


class MovePicture(S):
    SID = "move_picture"

    def body(self):
        t = title("What a move does")
        a, b = holder("a", BLUE, 3.0, 2.0, 32), holder("b", GREEN, 3.0, 2.0, 32)
        r = row(a, b, buff=3.2)
        l = T("let b = a;", 30, FG, mono=True)
        n = chip("only the compiler keeps track of this", YELLOW, 24)
        fit(stack(l, r, n, buff=0.55))
        k = inside(row(key(), T("3", 34, YELLOW, weight="BOLD"), buff=0.25), a)
        k2 = inside(k.copy(), b)
        ar = arrow(a, b, how="right")
        x = Cross(a, stroke_color=RED, stroke_width=5)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a), FadeIn(k)])
        self.L(2, FadeIn(l), FadeIn(b))
        self.L(3, GrowArrow(ar), TransformFromCopy(k, k2))
        self.L(4, Create(x), k.animate.set_opacity(0.2))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)


RS_RUN = ["$ ./handle_rs", "open  a -> fd 3", "write a: 6", "write a: 9", "close a (fd 3)", "end of main"]


class RustRun(S):
    SID = "rust_run"

    def body(self):
        t = title("One key, one owner, one close")
        r = term(RS_RUN, 25, head="Rust")
        c = term(CPP_RUN, 25, head="C++")
        g = row(r, c, buff=0.9, aligned_edge=UP)
        fit(g)
        hide(r)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, show(r, 1, 4))
        self.L(2, show(r, 4), self.m(r.lines[4], GREEN))
        self.L(3)
        self.L(4, show(r, 5))
        h2 = hl(VGroup(*c.lines[7:9]), RED)
        self.L(5, FadeIn(c), Create(h2))
        self.L(6)
        self.L(7, Indicate(r.lines[4], color=GREEN))
        self.L(8)


class Cleanup(S):
    SID = "cleanup"

    def body(self):
        t = title("The last owner cleans up")
        bs = [holder(n, c, 2.4, 1.6, 28) for n, c in (("a", BLUE), ("b", BLUE), ("h", GREEN))]
        r = row(*bs, buff=1.4)
        c = rs(["fn consume(mut h: FileHandle) {", '    h.write("consumed\\n");', "} // h is dropped here"], 25,
               head="demo/handle.rs")
        n = chip("dropped: the file is closed", YELLOW, 24)
        fit(stack(r, c, n, buff=0.45))
        k = inside(key(), bs[0])
        ars = [arrow(bs[i], bs[i + 1], how="right") for i in (0, 1)]
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(bs[0]), FadeIn(k)])
        self.L(2, [FadeIn(bs[1]), GrowArrow(ars[0]), k.animate.move_to(inside(key(), bs[1]))],
               [FadeIn(bs[2]), GrowArrow(ars[1]), k.animate.move_to(inside(key(), bs[2]))])
        self.L(3, FadeIn(c), self.m(c.lines[0]))
        self.L(4, self.m(c.lines[2], RED))
        self.L(5, [FadeOut(k), bs[2].animate.set_opacity(0.3)])
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Copying(S):
    SID = "copying"

    def body(self):
        t = title("Copy, move, or clone")
        c1 = rs(["let n: i32 = 5;", "let m = n;"], 26)
        c2 = rs(['let s = String::from("heap text");', "let t = s.clone();", "let u = s;"], 26)
        a = row(c1, chip("copied: two fives", GREEN, 24), buff=0.6)
        b = row(c2, stack(chip("clone: a second text", YELLOW, 24), chip("moved: s is gone", BLUE, 24), buff=0.3), buff=0.6)
        head = T("demo/copy.rs (excerpt)", 16, DIM, mono=True)
        fit(stack(head, a, b, buff=0.5, aligned_edge=LEFT))
        cl, mv = b[1]
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(head), FadeIn(c1)])
        self.L(2, up(a[1]))
        self.L(3)
        self.L(4, FadeIn(c2))
        self.L(5, self.m(c2.lines[2], BLUE), up(mv))
        self.L(6, self.m(c2.lines[1]), up(cl))
        self.L(7)
        self.L(8)


class BorrowWhy(S):
    SID = "borrow_why"

    def body(self):
        t = title("Just let someone have a look")
        o, f = holder("the owner", BLUE, 3.4, 1.9), holder("describe", GREEN, 3.4, 1.9)
        r = row(o, f, buff=3.2)
        c = rs(["fn describe(h: &FileHandle) -> &'static str { h.name }"], 24, head="demo/borrow.rs")
        n = chip("&  =  you may look, it's still mine", YELLOW, 26)
        fit(stack(r, c, n, buff=0.5))
        k = inside(key(), o)
        a = arrow(f, o, color=GREEN, how="right")
        lab = T("&h", 30, GREEN, mono=True).next_to(a, UP, buff=0.15)
        self.add(t)
        self.L(0, [FadeIn(o), FadeIn(k)])
        self.L(1, FadeIn(f), FadeIn(c))
        self.L(2)
        self.L(3)
        self.L(4, GrowArrow(a), FadeIn(lab))
        self.L(5, up(n))
        self.L(6, Indicate(c.lines[0], color=GREEN))
        self.L(7, [FadeOut(a), FadeOut(lab)])
        self.L(8, Indicate(k))


class BorrowRule(S):
    SID = "borrow_rule"

    def body(self):
        t = title("Many readers, or one writer")
        wb = box("whiteboard", 3.6, 1.9, BLUE, size=28)
        rd = stack(*[chip("reader", GREEN, 24) for _ in range(3)], buff=0.25)
        wr = chip("writer", RED, 24)
        r = row(rd, wb, wr, buff=1.6)
        ks = row(chip("&h   reader", GREEN, 26), chip("&mut h   writer", RED, 26), buff=1.0)
        fit(stack(r, ks, buff=0.9))
        ar = VGroup(*[arrow(x, wb, color=GREEN, how="right") for x in rd])
        aw = arrow(wr, wb, color=RED, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(wb))
        self.L(2, [FadeIn(rd), Create(ar)])
        self.L(3, [FadeIn(wr), GrowArrow(aw)], [rd.animate.set_opacity(0.25), ar.animate.set_opacity(0.15)])
        self.L(4)
        self.L(5, Indicate(wb[1]))
        self.L(6)
        self.L(7, up(ks[0]))
        self.L(8, up(ks[1]))


BR_ERR = ["error[E0502]: cannot borrow `h` as mutable because",
          "              it is also borrowed as immutable",
          "28 |         let r3 = &h;",
          "   |                  -- immutable borrow occurs here",
          '29 |         log(&mut h, "two\\n");',
          "   |             ^^^^^^ mutable borrow occurs here",
          '30 |         println!("{}", describe(r3));',
          "   |                                 -- immutable borrow later used here"]


class BorrowError(S):
    SID = "borrow_error"

    def body(self):
        t = title("A writer in the middle of reading")
        c = rs(["let r3 = &h;", 'log(&mut h, "two\\n");', 'println!("{}", describe(r3));'], 27,
               head="demo/borrow.rs (excerpt)")
        fit(c)
        e = term(BR_ERR, 24, head="rustc 1.75  # shortened, first line wrapped")
        fit(e)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[0], GREEN))
        self.L(2, self.m(c.lines[1], RED))
        self.L(3, self.m(c.lines[2], GREEN))
        self.L(4, self.m(VGroup(*c.lines[0:3])))
        self.L(5)
        self.L(6, [FadeOut(c), self.off(), FadeIn(e)], self.m(VGroup(*e.lines[0:2]), RED))
        self.L(7)
        self.L(8, self.m(VGroup(*e.lines[2:4]), GREEN), 0.6, self.m(VGroup(*e.lines[4:6]), RED), 0.6,
               self.m(VGroup(*e.lines[6:8]), GREEN))
        self.L(9)


class Dangle(S):
    SID = "dangle"

    def body(self):
        t = title("A borrow can't outlive its owner")
        c = rs(["fn first_line(path: &str) -> &str {",
                "    let text = std::fs::read_to_string(path).unwrap();",
                '    text.lines().next().unwrap_or("")', "}"], 25, head="demo/dangle.rs (excerpt)")
        e = term(["error[E0515]: cannot return value referencing local variable `text`"], 22, head="rustc 1.75  # shortened")
        n = chip("the fix: return an owned String", GREEN, 26)
        fit(stack(c, e, n, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), self.m(c.lines[1]))
        self.L(3)
        self.L(4, self.m(c.lines[2], BLUE))
        self.L(5, self.m(c.lines[3], RED))
        self.L(6)
        self.L(7, FadeIn(e), self.m(e.lines[0], RED))
        self.L(8, self.off(), up(n))


DG_RUN = ["$ ./dangle_cpp | od -c | head -3",
          "0000000   , 362   T   ) 006  \\0  \\0  \\0 365   =   | 001 023 233 340   F",
          "0000020   n   t   u       2   4   .   0   4       L   T   S   \"  \\n",
          "0000037"]


class DangleCpp(S):
    SID = "dangle_cpp"

    def body(self):
        t = title("The same function in C++")
        c = code(["std::string_view first_line(const char* path) {", "    ...",
                  "    std::string text = ss.str();",
                  "    return std::string_view(text).substr(0, text.find('\\n'));", "}"],
                 23, head="demo/dangle.cpp (shortened)")
        r = term(DG_RUN, 21, head=ENV + "  (garbage differs per run)")
        fit(stack(c, r, buff=0.4))
        hide(r)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[3], RED))
        self.L(2, FadeIn(r), show(r, 1, 4))
        self.L(3)
        self.L(4, self.m(r.lines[2], GREEN))
        self.L(5, self.m(r.lines[1], RED))
        self.L(6)
        self.L(7)
        self.L(8)


class Cost(S):
    SID = "cost"

    def body(self):
        t = title("What does it cost?")
        a, b = box("while compiling", 4.4, 1.5, YELLOW, size=28, sub="the rules are checked", subsize=20), \
            box("while running", 4.4, 1.5, GREEN, size=28, sub="nothing left to check", subsize=20)
        r = row(a, b, buff=1.8)
        n1 = chip("no garbage collector", GREEN, 24)
        n2 = chip("open, write, close: same as C++", GREEN, 24)
        n3 = chip("the compiler says no, quite often at first", YELLOW, 24)
        fit(stack(r, row(n1, n2), n3, buff=0.6))
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b))
        self.L(2, FadeIn(a), GrowArrow(ar))
        self.L(3, up(n1))
        self.L(4, up(n2))
        self.L(5)
        self.L(6, up(n3))
        self.L(7)


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("one owner", "an assignment hands it over", BLUE),
                ("after a move", "the old name is gone, and the compiler checks", RED),
                ("clean up", "by the last owner, exactly once", GREEN),
                ("borrow", "many readers, or one writer", YELLOW)]
        g = VGroup(*[row(box(n, 3.2, 0.8, c, size=24), T(d, 25), buff=0.4) for n, d, c in rows])
        g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        nx = chip("Next  ·  rust02: a famous C++ bug that Rust won't compile", BLUE, 24)
        fit(stack(g, nx, buff=0.5))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5)
        self.L(6, up(nx))
