"""rust02 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS: Ubuntu 24.04,
g++ 13.3, rustc 1.75); wrapped or shortened panels say so in the head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, GREEN, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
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
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  02", 20, BLUE, weight="BOLD")
        big = T("The loop that Rust won't compile", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        cs = cells([1, 2, 3, 4], w=1.1, h=0.9, size=30)
        plus = cells(["+"], w=1.1, h=0.9, color=GREEN, size=30)
        r = row(cs, plus, buff=0.4)
        tags = row(chip("C++: compiles, and runs", YELLOW, 24), chip("Rust: doesn't compile", RED, 24))
        fit(stack(kick, big, bar, r, tags, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)], FadeIn(cs))
        self.L(1, LaggedStart(*[Indicate(c) for c in cs], lag_ratio=0.4, run_time=2), FadeIn(plus))
        self.L(2)
        self.L(3, up(tags[0]))
        self.L(4)
        self.L(5, up(tags[1]))
        self.L(6)
        self.L(7)


class Seats(S):
    SID = "seats"

    def body(self):
        t = title("Four friends on a bench")
        old = cells(["A", "B", "C", "D"], w=1.2, h=0.95, size=30)
        new = cells([" "] * 7, w=1.2, h=0.95, color=GREEN, size=30)
        l1, l2 = T("the old bench", 24, DIM), T("a longer bench", 24, GREEN)
        g = stack(stack(l1, old, buff=0.2), stack(l2, new, buff=0.2), buff=1.35)
        fit(g)
        you = chip("you", YELLOW, 24).next_to(old[0], DOWN, buff=0.2)
        fifth = chip("E", GREEN, 24).next_to(old, RIGHT, buff=0.7)
        tg = [T(s, 30, mono=True).move_to(new[i]) for i, s in enumerate("ABCD")]
        e = T("E", 30, GREEN, mono=True).move_to(new[4])
        q = T("?", 40, RED, weight="BOLD")
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(old), FadeIn(l1)])
        self.L(2, FadeIn(you), you.animate.next_to(old[1], DOWN, buff=0.2))
        self.L(3, FadeIn(fifth))
        self.L(4, [FadeIn(new), FadeIn(l2)],
               [*[TransformFromCopy(old[i][1], tg[i]) for i in range(4)], FadeOut(fifth), FadeIn(e)])
        self.L(5, [old.animate.set_opacity(0.2), l1.animate.set_opacity(0.3)])
        self.L(6, Indicate(you))
        self.L(7, you.animate.next_to(old[2], DOWN, buff=0.2))
        q.next_to(old[2], RIGHT, buff=0.2).align_to(old[2], DOWN).shift(DOWN * 0.8)
        self.L(8, FadeIn(q))
        self.L(9)


CPP = ["std::vector<int> v{1, 2, 3, 4};", "for (int x : v) {", "    if (x % 2 == 0)",
       "        v.push_back(x * 10);", "}"]


class CppBug(S):
    SID = "cpp_bug"

    def body(self):
        t = title("The loop in C++")
        c = code(CPP, 26, head="demo/invalidate.cpp (shortened)")
        want = row(cells([1, 2, 3, 4], size=24), cells([20], color=GREEN, size=24), cells([40], color=GREEN, size=24), buff=0)
        w = row(T("expected:", 24, DIM), want, buff=0.4)
        g = term(["$ g++ -std=c++20 -O1 -g -Wall -Wextra invalidate.cpp -o inval_cpp"], 20, head=ENV)
        fit(stack(c, w, g, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[0]))
        self.L(2, self.m(c.lines[1]))
        self.L(3, self.m(VGroup(*c.lines[2:4]), GREEN))
        self.L(4, [FadeIn(w[0]), FadeIn(want[0])], up(want[1]))
        self.L(5, up(want[2]))
        self.L(6)
        self.L(7)
        self.L(8, self.off(), FadeIn(g))
        self.L(9)
        self.L(10, Indicate(g.lines[0], color=RED))


class CppRun(S):
    SID = "cpp_run"

    def body(self):
        t = title("Two runs, two answers")
        a = term(["$ ./inval_cpp", "size 4, capacity 4, data 0x5f2c794542b0", "size 7, capacity 8, data 0x5f2c794552e0"],
                 26, head=ENV)
        b = term(["$ ./inval_cpp", "size 4, capacity 4, data 0x577560f382b0", "size 6, capacity 8, data 0x577560f392e0"],
                 26, head="the same program, another day")
        fit(stack(a, b, buff=0.6))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, show(a, 1), self.m(a.lines[1], BLUE))
        self.L(2, show(a, 2), self.m(a.lines[2], RED))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(b))
        self.L(6, show(b, 1, 3))
        self.L(7)
        self.L(8, self.m(b.lines[2], YELLOW))
        self.L(9)


class Realloc(S):
    SID = "realloc"

    def body(self):
        t = title("What push_back did to the loop")
        old = cells([1, 2, 3, 4], w=1.15, h=0.9, size=28)
        new = cells([" "] * 8, w=1.15, h=0.9, color=GREEN, size=28)
        l1, l2 = T("old memory, 4 places", 22, DIM), T("new memory, 8 places", 22, GREEN)
        fit(stack(stack(l1, old, buff=0.2), stack(l2, new, buff=0.2), buff=1.4))
        it = chip("the loop", YELLOW, 22).next_to(old[1], DOWN, buff=0.2)
        n20 = chip("20", GREEN, 24).next_to(old, RIGHT, buff=0.6)
        tg = [T(str(i + 1), 28, mono=True).move_to(new[i]) for i in range(4)]
        v20 = T("20", 28, GREEN, mono=True).move_to(new[4])
        uaf = T("not ours any more", 24, RED, weight="BOLD")
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(old), FadeIn(l1)])
        self.L(2, up(it))
        self.L(3, up(n20))
        self.L(4, Indicate(old, color=RED))
        self.L(5, [FadeIn(new), FadeIn(l2)])
        self.L(6, LaggedStart(*[TransformFromCopy(old[i][1], tg[i]) for i in range(4)], lag_ratio=0.2, run_time=1.4),
               [FadeOut(n20), FadeIn(v20)])
        self.L(7, [old.animate.set_opacity(0.2), l1.animate.set_opacity(0.3)])
        self.L(8, Indicate(it))
        self.L(9, it.animate.next_to(old[2], DOWN, buff=0.2))
        uaf.next_to(old[3], RIGHT, buff=0.4)
        self.L(10, FadeIn(uaf))
        self.L(11)


class Asan(S):
    SID = "asan"

    def body(self):
        t = title("Catching it in the act")
        r = term(["$ g++ -std=c++20 -O1 -g -fsanitize=address invalidate.cpp -o inval_asan", "$ ./inval_asan",
                  "ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000018",
                  "READ of size 4 at 0x502000000018 thread T0",
                  "    #0 in main invalidate.cpp:10"], 23, head=SHORT)
        c = code(["for (int x : v) {"], 26, head="demo/invalidate.cpp, line 10")
        n = chip("only when the bad line really runs", YELLOW, 24)
        fit(stack(r, c, n, buff=0.45))
        hide(r, 0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(r), show(r, 0, 2))
        self.L(3, show(r, 2, 5))
        self.L(4, self.m(r.lines[2], RED))
        self.L(5, self.m(r.lines[4]), FadeIn(c))
        self.L(6)
        self.L(7, up(n))


class Rule(S):
    SID = "rule"

    def body(self):
        t = title("Reading, or changing")
        rd, v, wr = box("the loop reads", 3.4, 1.2, GREEN), box("the list", 2.6, 1.5, BLUE, size=28), \
            box("push changes", 3.4, 1.2, RED)
        r = row(rd, v, wr, buff=1.4)
        n = chip("many can look, or one can change", YELLOW, 28)
        fit(stack(r, n, buff=1.0))
        a, b = arrow(rd, v, color=GREEN, how="right"), arrow(wr, v, color=RED, how="right")
        self.add(t)
        self.L(0, FadeIn(v))
        self.L(1, [FadeIn(rd), GrowArrow(a)])
        self.L(2, [FadeIn(wr), GrowArrow(b)])
        self.L(3)
        self.L(4, Indicate(rd, color=GREEN))
        self.L(5, Indicate(wr, color=RED))
        self.L(6, v[0].animate.set_stroke(RED))
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class RustBug(S):
    SID = "rust_bug"

    def body(self):
        t = title("The same loop in Rust")
        c = rs(["let mut v = vec![1, 2, 3, 4];", "for x in &v {", "    if x % 2 == 0 {", "        v.push(x * 10);",
                "    }", "}"], 26, head="demo/invalidate.rs (shortened)")
        e = term(["error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable"], 21,
                 head="rustc 1.75  # shortened")
        rd, wr = chip("reader", GREEN, 24), chip("writer", RED, 24)
        fit(stack(c, e, buff=0.5))
        rd.next_to(c.lines[1], RIGHT, buff=1.0)
        wr.next_to(c.lines[3], RIGHT, buff=1.0).align_to(rd, LEFT)
        VGroup(rd, wr).align_to(c, RIGHT).shift(RIGHT * 2.2)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[1], GREEN))
        self.L(2)
        self.L(3, self.m(c.lines[3], RED))
        self.L(4)
        self.L(5, FadeIn(e))
        self.L(6, self.m(c.lines[1], GREEN), up(rd))
        self.L(7, self.m(c.lines[3], RED), up(wr))
        self.L(8)
        self.L(9)
        self.L(10, self.off(), [Indicate(rd, color=GREEN), Indicate(wr, color=RED)])


class FixCollect(S):
    SID = "fix_collect"

    def body(self):
        t = title("Read first, then write")
        c = rs(["let mut b = vec![1, 2, 3, 4];", "let extra: Vec<i32> = b.iter()", "    .filter(|x| *x % 2 == 0)",
                "    .map(|x| x * 10).collect();", "b.extend(extra);"], 25, head="demo/fixes.rs (excerpt, wrapped)")
        o = term(["collect    : [1, 2, 3, 4, 20, 40]"], 25, head="output  # shortened")
        l = row(c, stack(chip("1  read", GREEN, 24), chip("2  write", RED, 24), buff=0.7), buff=0.8)
        fit(stack(l, o, buff=0.5))
        s1, s2 = l[1]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, up(s1), self.m(VGroup(*c.lines[1:4]), GREEN))
        self.L(4)
        self.L(5, s1.animate.set_opacity(0.35))
        self.L(6, up(s2), self.m(c.lines[4], RED))
        self.L(7)
        self.L(8, self.off(), FadeIn(o))
        self.L(9)
        self.L(10)


class FixIndex(S):
    SID = "fix_index"

    def body(self):
        t = title("Remember the place, not the list")
        c = rs(["let n = a.len();", "for i in 0..n {", "    if a[i] % 2 == 0 {", "        a.push(a[i] * 10);", "    }", "}"],
               26, head="demo/fixes.rs (excerpt)")
        cs = cells([1, 2, 3, 4], w=1.0, h=0.8, size=26)
        ix = VGroup(*[T(str(i), 20, DIM, mono=True) for i in range(4)])
        w = VGroup(cs, ix)
        fit(stack(c, cs, buff=0.8), bottom=-2.0)
        for i in range(4):
            ix[i].next_to(cs[i], DOWN, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, FadeIn(w), self.m(c.lines[1]))
        self.L(3, self.m(c.lines[2], GREEN), LaggedStart(*[Indicate(x, color=GREEN) for x in cs], lag_ratio=0.5, run_time=2))
        self.L(4, self.m(c.lines[3], RED))
        self.L(5)
        self.L(6, Indicate(VGroup(cs[2], ix[2])))
        self.L(7, self.m(c.lines[0], BLUE))
        self.L(8)
        self.L(9)


class LastUse(S):
    SID = "last_use"

    def body(self):
        t = title("A borrow lasts until its last use")
        c = rs(['let mut s = String::from("hi");', "let r = &s;", 'println!("shared     : {}", r);', "s.push('!');",
                'println!("after push : {}", s);'], 25, head="demo/borrows.rs (excerpt)")
        o = term(["shared     : hi", "after push : hi!"], 25, head="output  # shortened")
        fit(stack(c, o, buff=0.5))
        n = chip("r ends here", GREEN, 24).next_to(c.lines[2], RIGHT, buff=0.8)
        n.shift(RIGHT * max(0, c.get_right()[0] + 0.3 - n.get_left()[0]))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, self.m(VGroup(*c.lines[1:3]), GREEN))
        self.L(3, self.m(c.lines[3], RED))
        self.L(4)
        self.L(5)
        self.L(6, self.m(c.lines[2], GREEN), up(n))
        self.L(7, FadeIn(o))
        self.L(8, Indicate(n, color=GREEN))
        self.L(9)
        self.L(10)


class Outlive(S):
    SID = "outlive"

    def body(self):
        t = title("Pointing at something that's gone")
        c = rs(["let r;", "{", "    let x = 5;", "    r = &x;", "}", 'println!("r = {}", r);'], 27,
               head="demo/borrows.rs (excerpt)")
        e = term(["error[E0597]: `x` does not live long enough"], 24, head="rustc 1.75  # shortened")
        fit(stack(c, e, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), self.m(c.lines[0]))
        self.L(2, self.m(VGroup(*c.lines[2:4]), GREEN))
        self.L(3, self.m(c.lines[4], RED), c.lines[2].animate.set_opacity(0.3))
        self.L(4)
        self.L(5)
        self.L(6, self.m(c.lines[5]))
        self.L(7, FadeIn(e))
        self.L(8)
        self.L(9)
        self.L(10)


class Longest(S):
    SID = "longest"

    def body(self):
        t = title("Which one did it come from?")
        c = rs(["fn longest(x: &str, y: &str) -> &str {", "    if x.len() > y.len() { x } else { y }", "}"], 26,
               head="demo/longest.rs")
        e = term(["error[E0106]: missing lifetime specifier",
                  "  = help: ... the signature does not say whether it is borrowed from `x` or `y`"], 21,
                 head="rustc 1.75  # shortened")
        ch = row(chip("x", BLUE, 28), chip("the result", YELLOW, 26), chip("y", GREEN, 28), buff=1.6)
        fit(stack(c, ch, e, buff=0.5))
        a, b = arrow(ch[1], ch[0], how="right"), arrow(ch[1], ch[2], how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, self.m(c.lines[1]))
        self.L(4, FadeIn(ch))
        self.L(5, [GrowArrow(a), GrowArrow(b)])
        self.L(6)
        self.L(7, self.off(), FadeIn(e))
        self.L(8, self.m(e.lines[1]))
        self.L(9)
        self.L(10, self.m(c.lines[0]))


class TickA(S):
    SID = "tick_a"

    def body(self):
        t = title("The note on the function")
        c = rs(["fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {", "    if x.len() > y.len() { x } else { y }", "}"], 26,
               head="demo/longest.rs")
        n = stack(chip("the result may come from x or from y", YELLOW, 26), chip("so don't keep it longer than either", GREEN, 26),
                  T("'a is called a lifetime. It's a note, it extends nothing.", 24, DIM), buff=0.4)
        fit(stack(c, n, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, self.m(c.lines[0]))
        self.L(3)
        self.L(4, up(n[0]))
        self.L(5, up(n[1]))
        self.L(6, up(n[2]))
        self.L(7)
        self.L(8)


class TooLate(S):
    SID = "too_late"

    def body(self):
        t = title("The compiler reads only the note")
        c = rs(['let s1 = String::from("long string is long");', "let result;", "{", '    let s2 = String::from("xyz");',
                "    result = longest(s1.as_str(), s2.as_str());", "}", 'println!("outside: {}", result);'], 24,
               head="demo/longest.rs (shortened)")
        e = term(["error[E0597]: `s2` does not live long enough"], 24, head="rustc 1.75  # shortened")
        fit(stack(c, e, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[0], GREEN))
        self.L(2, self.m(VGroup(*c.lines[2:6]), BLUE))
        self.L(3, self.m(c.lines[4]))
        self.L(4, self.m(c.lines[6], RED))
        self.L(5, FadeIn(e))
        self.L(6, self.m(c.lines[0], GREEN))
        self.L(7)
        self.L(8)
        self.L(9, self.m(c.lines[4]))
        self.L(10)
        self.L(11)


class Everyday(S):
    SID = "everyday"

    def body(self):
        t = title("Most of the time, Rust fills it in")
        c = rs(["fn first_word(s: &str) -> &str {", '    s.split(\' \').next().unwrap_or("")', "}"], 27, head="demo/parser.rs")
        ch = row(chip("one text in", GREEN, 26), chip("one text out", YELLOW, 26), buff=1.8)
        n = chip("many ticks? maybe own the data instead", BLUE, 26)
        fit(stack(c, ch, n, buff=0.65))
        a = arrow(ch[0], ch[1], how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), up(ch[0]), up(ch[1]))
        self.L(3, GrowArrow(a))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("reading?", "then nobody changes it", RED),
                ("who checks", "in C++, you. In Rust, the compiler.", BLUE),
                ("the usual fix", "finish reading, then write", GREEN),
                ("references", "never outlive what they point to", YELLOW)]
        g = VGroup(*[row(box(n, 3.2, 0.8, c, size=24), T(d, 26), buff=0.4) for n, d, c in rows])
        g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        nx = chip("Next  ·  rust03: enums, and states that can't go wrong", BLUE, 24)
        fit(stack(g, nx, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3)
        self.L(4, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(5, FadeIn(g[3], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7, up(nx))
