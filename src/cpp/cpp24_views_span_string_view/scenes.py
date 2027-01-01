"""cpp24 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
g++ 13.3, clang 18.1, x86-64). Panels that show only some lines or columns say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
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


def window(cs, color=GREEN):
    """A frame around some cells: the view."""
    return hl(cs, color, buff=0.1)


class S(Sec):
    def play_all(self, n, steps):
        """n sentences; steps maps a sentence number to its animations (none = just listen)."""
        for k in range(n):
            self.L(k, *steps.get(k, ()))


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  24", 20, BLUE, weight="BOLD")
        big = T("string_view and span", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("copy the book", 4.0, 1.1, DIM, size=28), box("just point", 4.0, 1.1, GREEN, size=28), buff=1.0)
        fit(stack(kick, big, bar, r, buff=0.6), top=3.3)
        self.play_all(8, {
            0: [[FadeIn(kick), Write(big, run_time=1.2)]],
            1: [FadeIn(r[0])],
            2: [FadeIn(r[1])],
            6: [GrowFromEdge(bar, LEFT)],
        })


class Problem(S):
    SID = "problem"

    def body(self):
        t = title("It only wants to look")
        c = code(["bool is_error_s(const std::string& line)  { return line.find(\"error\") == 0; }",
                  " ",
                  "const char* line = \"error: the disk is full, please delete something\";",
                  "is_error_s(line);"], 22, head="demo/copies.cpp (shortened)")
        r = row(box("plain characters", 3.8, 1.0, BLUE, size=24),
                box("a new std::string", 3.8, 1.0, RED, size=24, sub="a full copy"), buff=1.6)
        fit(stack(c, r, buff=0.8))
        a = arrow(r[0], r[1], how="right")
        hide(c)
        self.add(t)
        h = hl(c.lines[0][15:33])
        self.play_all(10, {
            0: [FadeIn(c)],
            3: [Create(h)],
            7: [[show(c, 2, 4), FadeOut(h)], FadeIn(r[0])],
            8: [[GrowArrow(a), FadeIn(r[1])]],
            9: [r[1].animate.set_opacity(0.25)],
        })


class Count(S):
    SID = "count"

    def body(self):
        t = title("A thousand looks")
        c = code(["bool is_error_s(const std::string& line)  { return line.find(\"error\") == 0; }",
                  "bool is_error_v(std::string_view line)    { return line.find(\"error\") == 0; }"], 22,
                 head="demo/copies.cpp (excerpt)")
        p = term(["$ ./copies", "const string&  1000 allocations", "string_view       0 allocations"], 28, head=ENV)
        fit(stack(c, p, buff=0.8))
        hide(c)
        hide(p)
        self.add(t)
        self.play_all(13, {
            0: [FadeIn(c)],
            1: [FadeIn(p)],
            3: [show(p, 1)],
            5: [show(c, 1)],
            6: [Create(hl(c.lines[1], GREEN))],
            7: [show(p, 2)],
        })


class Window(S):
    SID = "window"

    def body(self):
        t = title("A view is a window")
        house = cells("hello from the other side".replace(" ", "·"), w=0.48, h=0.75, size=24)
        who = T("the owner: a std::string", 24, BLUE)
        v = row(box("place", 2.8, 1.0, GREEN, size=26, sub="where it starts", subsize=18),
                box("length", 2.8, 1.0, GREEN, size=26, sub="how wide it is", subsize=18), buff=0.1)
        cap = T("the view: a std::string_view", 24, GREEN)
        fit(stack(who, house, v, cap, buff=0.55))
        w = window(VGroup(*house[:5]))
        a = arrow(v[0], house[2], GREEN, how="up")
        self.add(t)
        self.play_all(12, {
            2: [FadeIn(house), FadeIn(who)],
            3: [Create(w)],
            5: [FadeIn(v[0]), FadeIn(v[1])],
            6: [FadeIn(cap)],
            7: [GrowArrow(a)],
            10: [Indicate(v, color=GREEN, scale_factor=1.05)],
        })


class Word(S):
    SID = "word"

    def body(self):
        t = title("A smaller window")
        c = code(["std::string_view first_word(std::string_view text) {",
                  "    return text.substr(0, text.find(' '));      // no copy",
                  "}"], 25, head="demo/look.cpp (comment shortened)")
        house = cells("hello from the other side".replace(" ", "·"), w=0.48, h=0.75, size=24)
        fit(stack(c, house, buff=1.1))
        w = window(house)
        self.add(t)
        h = hl(c.lines[0], BLUE)
        self.play_all(11, {
            1: [FadeIn(c)],
            2: [Create(h)],
            3: [Transform(h, hl(c.lines[1]))],
            8: [FadeIn(house), Create(w)],
            9: [Transform(w, window(VGroup(*house[:5])), run_time=2)],
            10: [VGroup(*house[5:]).animate.set_opacity(0.35)],
        })


class WordRun(S):
    SID = "word_run"

    def body(self):
        t = title("The same text in memory")
        c = code(["line[0] = 'J';                              // the owner changes the text"], 23,
                 head="demo/look.cpp (excerpt)")
        p = term(["$ ./look", "the word:  hello", "same text? true", "a view is  16 bytes", "now it is: Jello"], 28, head=ENV)
        fit(stack(p, c, buff=0.6))
        hide(p)
        self.add(t, p)
        self.play_all(10, {
            0: [show(p, 1)],
            2: [show(p, 2)],
            3: [show(p, 3)],
            5: [FadeIn(c)],
            7: [show(p, 4)],
            8: [Create(hl(p.lines[4], GREEN))],
        })


class Span(S):
    SID = "span"

    def body(self):
        t = title("std::span")
        nums = cells([1, 2, 3, 4, 5, 6], w=1.0, h=0.85, size=28)
        c = code(["int sum(std::span<const int> numbers) {",
                  "    int total = 0;",
                  "    for (int n : numbers) total += n;",
                  "    return total;",
                  "}"], 25, head="demo/span.cpp (excerpt)")
        fit(stack(nums, c, buff=0.7))
        w = window(nums)
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(nums)],
            3: [Create(w)],
            5: [FadeIn(c)],
            7: [Create(hl(c.lines[0]))],
        })


class SpanRun(S):
    SID = "span_run"

    def body(self):
        t = title("One function takes them all")
        p = term(["$ ./span  # shortened", "plain array:  6", "std::array:   60", "vector:       21", "middle of it: 7"], 27, head=ENV)
        nums = cells([1, 2, 3, 4, 5, 6], w=0.95, h=0.8, size=26)
        n = chip("place and length, always together", GREEN, 24)
        fit(stack(p, nums, n, buff=0.45))
        hide(p)
        w = window(VGroup(*nums[2:4]))
        self.add(t, p)
        self.play_all(11, {
            1: [show(p, 1)],
            2: [show(p, 2)],
            3: [show(p, 3)],
            5: [FadeIn(nums)],
            6: [Create(w)],
            7: [show(p, 4)],
            10: [up(n)],
        })


class Const(S):
    SID = "const"

    def body(self):
        t = title("Looking, or reaching in")
        r = row(box("span<const int>", 4.6, 1.1, GREEN, size=27, sub="only look", subsize=20),
                box("span<int>", 4.6, 1.1, YELLOW, size=27, sub="look and change", subsize=20), buff=0.8)
        c = code(["std::span<int> window = std::span(vec).first(2);",
                  "window[0] = 100;"], 25, head="demo/span.cpp (shortened)")
        p = term(["$ ./span  # shortened", "vec[0] is     100"], 25, head=ENV)
        fit(stack(r, c, p, buff=0.4))
        hide(p)
        self.add(t)
        self.play_all(8, {
            3: [FadeIn(r[1])],
            4: [FadeIn(c), FadeIn(p), show(p, 1)],
            5: [FadeIn(r[0])],
            7: [Indicate(r[0], color=GREEN, scale_factor=1.06)],
        })


DANGLE = ["std::string_view v = make_greeting(\"Ada\");  // the string dies on this line",
          "std::cout << v << '\\n';                     // and here we look at it"]


class Gone(S):
    SID = "gone"

    def body(self):
        t = title("The house is gone")
        c = code(DANGLE, 23, head="demo/dangle.cpp, lines 11 and 12")
        r = row(box("v", 2.6, 1.2, GREEN, size=30, sub="a window", subsize=20),
                box("a very warm welcome to you, Ada", 6.4, 1.2, BLUE, size=25, sub="owner: nobody", subsize=20), buff=1.6)
        n = chip("a dangling view", RED, 26)
        fit(stack(c, r, n, buff=0.65))
        r[1][1][1].set_opacity(0)
        a = arrow(r[0], r[1], GREEN, how="right")
        c.lines[1].set_opacity(0)
        self.add(t)
        h = hl(c.lines[0])
        self.play_all(13, {
            3: [FadeIn(c), Create(h)],
            5: [[FadeIn(r[1][0]), FadeIn(r[1][1][0])]],
            6: [FadeIn(r[0]), GrowArrow(a)],
            8: [r[1][1][1].animate.set_opacity(1)],
            9: [r[1].animate.set_opacity(0.15)],
            10: [c.lines[1].animate.set_opacity(1), Transform(h, hl(c.lines[1], RED))],
            12: [up(n)],
        })


class Asan(S):
    SID = "asan"

    def body(self):
        t = title("Ask the sanitizer")
        p = term(["$ g++ -std=c++20 -g -fsanitize=address dangle.cpp -o dangle_asan",
                  "$ ./dangle_asan",
                  "ERROR: AddressSanitizer: heap-use-after-free",
                  "READ of size 31",
                  "    #3 in main dangle.cpp:12",
                  "freed by thread T0 here:",
                  "    #7 in main dangle.cpp:11"], 24, head="bash  (small VPS, g++ 13.3; output shortened)")
        fit(p)
        hide(p, 0)
        self.add(t)
        self.play_all(11, {
            0: [FadeIn(p[0]), FadeIn(p[1][0])],
            3: [show(p, 0, 2)],
            4: [show(p, 2)],
            7: [show(p, 3, 5), Create(hl(p.lines[4]))],
            8: [show(p, 5, 7), Create(hl(p.lines[6], RED))],
        })


class Fix(S):
    SID = "fix"

    def body(self):
        t = title("Somebody has to own it")
        c = code(["std::string s = make_greeting(\"Ada\");       // s owns the text",
                  "std::string_view v = s;                     // and v looks at it"], 24,
                 head="demo/dangle_fixed.cpp (excerpt)")
        r = row(box("v", 2.6, 1.0, GREEN, size=28, sub="a window", subsize=18),
                box("s", 2.6, 1.0, BLUE, size=28, sub="the owner", subsize=18), buff=1.8)
        p = term(["$ ./dangle_fixed", "a very warm welcome to you, Ada"], 24, head=ENV)
        fit(stack(c, r, p, buff=0.45))
        a = arrow(r[0], r[1], GREEN, how="right")
        hide(c)
        hide(p)
        self.add(t)
        self.play_all(10, {
            2: [FadeIn(c), FadeIn(r[1])],
            3: [show(c, 1), [FadeIn(r[0]), GrowArrow(a)]],
            8: [FadeIn(p)],
            9: [show(p, 1)],
        })


class Moved(S):
    SID = "moved"

    def body(self):
        t = title("The owner moved")
        c = code(["std::vector<int> vec = {1, 2, 3};",
                  "std::span<int> window = vec;",
                  "vec.push_back(4);                   // no room left"], 24, head="demo/grow.cpp (shortened)")
        old = cells([1, 2, 3], w=0.95, h=0.8, size=26)
        new = cells([1, 2, 3, 4], w=0.95, h=0.8, size=26, color=GREEN)
        places = row(old, new, buff=2.2)
        caps = row(T("the old place", 23, DIM), T("the new place", 23, GREEN))
        fit(stack(c, places, caps, buff=0.5))
        caps[0].set_x(old.get_x())
        caps[1].set_x(new.get_x())
        a = arrow(old, new, how="right")
        w = window(old, YELLOW)
        c.lines[2].set_opacity(0)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(c), FadeIn(old), Create(w)],
            2: [show(c, 2)],
            4: [[GrowArrow(a), FadeIn(new)]],
            6: [[FadeIn(caps[0]), FadeIn(caps[1])], old.animate.set_opacity(0.3)],
            7: [Indicate(w, color=RED, scale_factor=1.08)],
        })


class MovedRun(S):
    SID = "moved_run"

    def body(self):
        t = title("Found again")
        p = term(["$ ./grow",
                  "ERROR: AddressSanitizer: heap-use-after-free",
                  "READ of size 4",
                  "    #0 in main grow.cpp:10",
                  "freed by thread T0 here:",
                  "    #8 in main grow.cpp:9"], 24, head="bash  (small VPS, g++ 13.3; output shortened)")
        c = code(["vec.push_back(4);", "window = vec;      // look at the new place"], 24, head="example (hand-written)")
        fit(stack(p, c, buff=0.45))
        hide(p)
        hide(c)
        self.add(t, p)
        self.play_all(8, {
            0: [show(p, 1)],
            1: [show(p, 2, 4), Create(hl(p.lines[3]))],
            2: [show(p, 4, 6), Create(hl(p.lines[5], RED))],
            3: [FadeIn(c)],
            6: [show(c, 1)],
        })


class Clang(S):
    SID = "clang"

    def body(self):
        t = title("Can the compiler warn us?")
        p = term(["$ clang++ -std=c++20 -fsyntax-only dangle.cpp",
                  "dangle.cpp:11:26: warning: object backing the pointer will be",
                  "destroyed at the end of the full-expression [-Wdangling-gsl]",
                  "$ clang++ -std=c++20 -Wall -Wextra -fsyntax-only grow.cpp"], 23,
                 head="bash  (small VPS, clang 18.1.3; one line wrapped, shortened)")
        r = row(box("the warning", 3.6, 0.95, YELLOW, size=25, sub="finds some", subsize=18),
                T("+", 34), box("the sanitizer", 3.6, 0.95, GREEN, size=25, sub="finds what your tests run", subsize=17), buff=0.5)
        fit(stack(p, r, buff=0.7))
        hide(p, 0)
        self.add(t, p)
        self.play_all(8, {
            2: [show(p, 0), show(p, 1, 3)],
            3: [Create(hl(VGroup(*p.lines[1:3])))],
            5: [show(p, 3)],
            6: [FadeIn(r[0])],
            7: [FadeIn(r[1]), FadeIn(r[2])],
        })


class Rule(S):
    SID = "rule"

    def body(self):
        t = title("Who owns this?")
        q = chip("will the owner live longer than my view?", BLUE, 27)
        items = [("as a parameter", "yes, use it", GREEN), ("as a return value", "think twice", YELLOW),
                 ("stored in a class", "think three times", RED), ("not sure?", "make a copy", PURPLE)]
        rows = VGroup()
        for a, b, c in items:
            left = box(a, 4.6, 0.78, DIM, size=25)
            rows.add(VGroup(left, box(b, 4.6, 0.78, c, size=25).next_to(left, RIGHT, buff=1.0)))
        rows.arrange(DOWN, buff=0.25)
        fit(stack(q, rows, buff=0.45))
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(q)],
            2: [FadeIn(rows[0])],
            5: [FadeIn(rows[1])],
            6: [FadeIn(rows[2])],
            7: [FadeIn(rows[3])],
        })


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("a view", "a window: a place and a length", GREEN),
                 ("two kinds", "string_view for text, span for a row of anything", BLUE),
                 ("parameters", "no copies, and they take what you have", YELLOW),
                 ("the owner", "has to stay, and mustn't move", RED)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in C++: lambdas", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            3: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            4: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            6: [up(nx)],
        })
