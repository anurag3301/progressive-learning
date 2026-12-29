"""cpp04 scenes. Terminal text is copied from demo/out.txt (real run of demo/run.sh, WSL2 Ubuntu 24.04,
g++ 13.3); code panels are excerpts of the demo files."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

SH = "bash  (WSL Ubuntu 24.04, GCC 13.3)  # shortened"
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


def intro_card(kicker, name, extra, size=56):
    """Title card: kicker, title, blue bar, then one picture below."""
    kick, big = T(kicker, 20, BLUE, weight="BOLD"), T(name, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, extra, buff=0.55), top=3.3)
    return kick, big, bar


def recap(sec, rows, nxt):
    """Recap: sentence 0 is a lead-in, one row per sentence, the last sentence is the pointer."""
    t = title("What to remember")
    g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in rows], buff=0.22)
    n = T("Next: " + nxt, 22, DIM)
    fit(stack(g, n, buff=0.35))
    sec.add(t)
    sec.L(0)
    for i, r in enumerate(g):
        sec.L(i + 1, up(r))
    sec.L(len(rows) + 1, up(n))


def ex(lines, name, size=22, note="excerpt"):
    return code(lines, size, head=f"{name} ({note})")


VEC = ["std::vector<int> v{1, 2, 3};", "int& first = v[0];", "v.push_back(4);", 'std::cout << first << "\\n";']


def beds(vals, color):
    return row(*[box(v, 0.95, 0.85, color, size=28) for v in vals], buff=0.08)


class Intro(Sec):
    SID = "intro"

    def body(self):
        r = beds("123", BLUE)
        w = beds("4", GREEN)
        o = chip("first number:  -1122576816", RED, 28)
        g = stack(row(r, w, buff=0.08), o, buff=0.55)
        kick, big, bar = intro_card("SYSTEMS PROGRAMMING  ·  C++  ·  04", "References, and a promise called const", g, 50)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(r))
        self.L(2, FadeIn(w), Indicate(r[0], color=YELLOW))
        self.L(3)
        self.L(4, up(o))
        self.L(5)
        self.L(6)
        self.L(7, GrowFromEdge(bar, LEFT))
        self.L(8)
        self.L(9)


class Nickname(Sec):
    SID = "nickname"

    def body(self):
        t = title("A reference is a nickname")
        p = box("one person", 3.6, 1.3, YELLOW, size=26)
        l, r = chip("Robert", BLUE, 28), chip("Bob", GREEN, 28)
        top = row(l, p, r, buff=1.4)
        c = code(["int a = 1;", "int& r = a;", "r = 5;        // now a is 5"], 25, head="example (hand-written)")
        fit(stack(top, c, buff=0.8))
        a1, a2 = arrow(l, p, how="right"), arrow(r, p, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p), [FadeIn(l), GrowArrow(a1), FadeIn(r), GrowArrow(a2)])
        self.L(2, Indicate(r, color=GREEN), Indicate(l, color=BLUE))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(c), Create(h := hl(c.lines[1], GREEN)))
        self.L(7)
        self.L(8, Transform(h, hl(c.lines[2])))
        self.L(9)


class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("Two strict rules")
        n = row(chip("1. it needs an object", BLUE, 26), chip("2. it stays with it, for life", GREEN, 26), buff=0.8)
        c = code(["int a = 1, b = 2;", "int& r = a;", "r = b;        // copies 2 into a"], 25, head="example (hand-written)")
        fit(stack(n, c, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, up(n[0]))
        self.L(2)
        self.L(3)
        self.L(4, up(n[1]))
        self.L(5)
        self.L(6, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(7)
        self.L(8)
        self.L(9, Transform(h, hl(c.lines[1], GREEN)))
        self.L(10)


class Asm(Sec):
    SID = "asm"

    def body(self):
        t = title("What the machine sees")
        c = ex(["void inc_ref(int& x) { ++x; }", "void inc_ptr(int* x) { ++*x; }"], "refptr.cpp", 24)
        a = term(["_Z7inc_refRi:", "    addl  $1, (%rdi)", "    ret"], 23, head="reference, -O2 (shortened)")
        b = term(["_Z7inc_ptrPi:", "    addl  $1, (%rdi)", "    ret"], 23, head="pointer, -O2 (shortened)")
        n = chip("same machine code, different rules", GREEN, 25)
        fit(stack(c, row(a, b, buff=0.9), n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])), Transform(h, hl(c.lines[1])))
        self.L(3, [FadeOut(h), FadeIn(a), FadeIn(b)])
        self.L(4, [Create(hl(a.lines[1], GREEN)), Create(hl(b.lines[1], GREEN))])
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Reference or pointer?")
        a = stack(box("pointer", 5.0, 0.9, YELLOW, size=28), T("there may be nothing", 24), T("may point elsewhere later", 24), buff=0.4)
        b = stack(box("reference", 5.0, 0.9, GREEN, size=28), T("always there", 24), T("never changes", 24), buff=0.4)
        q = T("Can the answer be nobody?", 30, BLUE)
        fit(stack(q, row(a, b, buff=1.2), buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, up(q))
        self.L(2, FadeIn(a[0]), FadeIn(a[1]))
        self.L(3, FadeIn(a[2]))
        self.L(4, FadeIn(b[0]), [FadeIn(b[1]), FadeIn(b[2])])
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)


class Local(Sec):
    SID = "local"

    def body(self):
        t = title("A nickname for nobody")
        c = ex(["int& bad() {", "    int x = 42;", "    return x;", "}"], "dangle_local.cpp", 24)
        p = term(["warning: reference to local variable ‘x’ returned [-Wreturn-local-addr]", "$ ./dangle_local", "Segmentation fault (core dumped)"], 21, head=SH)
        fit(stack(c, p, buff=0.7))
        hide(p)
        p.lines[0].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[1])), Transform(h, hl(c.lines[2])))
        self.L(3, Transform(h, hl(c.lines[3], RED)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), FadeIn(p))
        self.L(7, show(p, 0))
        self.L(8, show(p, 1, 3))
        self.L(9)
        self.L(10)


class Vector(Sec):
    SID = "vector"

    def body(self):
        t = title("Four innocent lines")
        c = ex(VEC, "vec_dangle.cpp", 25, "shortened")
        v = beds("123", BLUE)
        n = chip("first", YELLOW, 24)
        g = stack(v, n, buff=0.7)
        fit(stack(c, g, buff=0.6))
        n.set_x(v[0].get_x())
        ar = arrow(n, v[0], YELLOW, how="up")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(v), Create(h := hl(c.lines[1])))
        self.L(3, FadeIn(n), GrowArrow(ar))
        self.L(4, Transform(h, hl(c.lines[2])))
        self.L(5, Transform(h, hl(c.lines[3])))
        self.L(6, FadeOut(h))
        self.L(7)


class Moving(Sec):
    SID = "moving"

    def body(self):
        t = title("Everybody moves out")
        old, new = beds("123", BLUE), beds(["1", "2", "3", "4", " ", " "], GREEN)
        lo, ln = T("old memory, room for 3", 21, DIM), T("new memory, room for 6", 21, DIM)
        n, o = chip("first", YELLOW, 24), chip("prints  -1122576816", RED, 26)
        r = row(stack(lo, old, buff=0.2), stack(ln, new, buff=0.2), buff=1.5)
        fit(stack(r, n, o, buff=0.75))
        n.set_x(old[0].get_x())
        ar = arrow(n, old[0], YELLOW, how="up")
        self.add(t)
        self.L(0, [FadeIn(old), FadeIn(lo)], [FadeIn(n), GrowArrow(ar)])
        self.L(1)
        self.L(2)
        self.L(3, Indicate(old, color=RED, scale_factor=1.05))
        self.L(4)
        self.L(5, FadeIn(ln), FadeIn(new))
        self.L(6)
        self.L(7, old.animate.set_opacity(0.2))
        self.L(8, Indicate(n, color=YELLOW))
        self.L(9)
        self.L(10)
        self.L(11, up(o))


class Asan(Sec):
    SID = "asan"

    def body(self):
        t = title("AddressSanitizer tells the story")
        ls = ["$ g++ -std=c++20 -Wall -g -fsanitize=address vec_dangle.cpp -o vec_asan", "$ ./vec_asan",
              "ERROR: AddressSanitizer: heap-use-after-free", "READ of size 4", "    in main vec_dangle.cpp:10",
              "freed by thread T0 here:", "    in main vec_dangle.cpp:8", "previously allocated by thread T0 here:", "    in main vec_dangle.cpp:5"]
        p = term(ls, 21, head=SH)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(p), Create(h := hl(p.lines[0])))
        self.L(4, FadeOut(h), show(p, 1))
        self.L(5, show(p, 2), Create(h2 := hl(p.lines[2], RED)))
        self.L(6)
        self.L(7, [show(p, 3, 5), FadeOut(h2)])
        self.L(8, show(p, 5, 7), Create(h3 := hl(p.lines[6])))
        self.L(9)
        self.L(10, [show(p, 7, 9), FadeOut(h3)])
        self.L(11)
        self.L(12)


class Habits(Sec):
    SID = "habits"

    def body(self):
        t = title("How to stay safe")
        g = stack(*[box(s, 10.0, 0.9, c, size=25) for s, c in (("take the reference after growing", BLUE), ("or remember the position", GREEN),
                                                              ("no references while it can still grow", YELLOW), ("run the tests with the sanitizer", PURPLE))], buff=0.3)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4)
        self.L(5, up(g[2]))
        self.L(6, up(g[3]))
        self.L(7)


class ConstScene(Sec):
    SID = "const"

    def body(self):
        t = title("Look, but don't touch")
        a, b = box("your object", 3.6, 1.2, BLUE, size=25), box("the function", 3.6, 1.2, GREEN, size=25)
        r = row(a, b, buff=3.6)
        c = ex(["void print(const Buffer& b);"], "overload.cpp", 26, "shortened")
        n = chip("const = I promise not to change it", YELLOW, 26)
        fit(stack(n, r, c, buff=0.65))
        ar = arrow(b, a, how="right")
        lb = T("may read", 21, GREEN).next_to(ar, UP, buff=0.1)
        self.add(t)
        self.L(0)
        self.L(1, up(n))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(a), FadeIn(b))
        self.L(7, FadeIn(c), [GrowArrow(ar), FadeIn(lb)])
        self.L(8)
        self.L(9, Create(hl(c.lines[0])))
        self.L(10)


class Member(Sec):
    SID = "member"

    def body(self):
        t = title("Functions that promise")
        c = ex(["struct Counter {", "    int n = 0;", "    void bump() { ++n; }", "    int get() const { return n; }", "};"], "constmem.cpp", 22, "shortened")
        d = ex(["const Counter c;", "c.get();", "c.bump();"], "constmem.cpp", 22)
        p = term(["error: passing ‘const Counter’ as ‘this’ argument discards qualifiers"], 20, head="g++ 13.3 (shortened)")
        fit(stack(row(c, d, buff=0.7), p, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, Create(h := hl(c.lines[3], GREEN)))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[2], RED)))
        self.L(6, [FadeOut(h), FadeIn(d)])
        self.L(7, Create(hl(d.lines[1], GREEN)))
        self.L(8, Create(hl(d.lines[2], RED)), FadeIn(p))
        self.L(9)
        self.L(10)


class Everywhere(Sec):
    SID = "everywhere"

    def body(self):
        t = title("The forgotten const")
        a = code(["int get();"], 28, head="without const (hand-written)")
        b = code(["int get() const;"], 28, head="with const (hand-written)")
        na, nb = chip("a const object can't call it", RED, 24), chip("everybody can call it", GREEN, 24)
        n = T("only looks?  write const", 30, YELLOW)
        fit(stack(row(stack(a, na, buff=0.5), stack(b, nb, buff=0.5), buff=1.2), n, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3)
        self.L(4, up(na))
        self.L(5)
        self.L(6, FadeIn(b), up(nb))
        self.L(7, up(n))


class Mutable(Sec):
    SID = "mutable"

    def body(self):
        t = title("A note behind the scenes")
        c = ex(["mutable bool cached_ = false;", "mutable std::size_t words_ = 0;", "// ...", "std::size_t words() const {", "    // counts only if not cached_", "}"], "cache.cpp", 21, "shortened")
        p = term(["$ ./cache", "counting...", "7 words", "7 words"], 24)
        n = chip("same document for the caller", GREEN, 25)
        fit(stack(row(c, p, buff=0.7), n, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[3])))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, FadeOut(h), up(n))
        self.L(4)
        self.L(5)
        self.L(6, Create(h2 := hl(VGroup(*c.lines[0:2]))))
        self.L(7, [FadeOut(h2), FadeIn(p)], show(p, 1, 4))
        self.L(8)


class Cast(Sec):
    SID = "cast"

    def body(self):
        t = title("Breaking the promise")
        c = ex(["const int local = 1;", "int* p = const_cast<int*>(&local);", "*p = 2;"], "constcast.cpp", 24)
        p = term(["$ ./cc0", "local = 1, *p = 2"], 26, head="output (excerpt)")
        n = chip("undefined behaviour", RED, 27)
        fit(stack(c, p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[0])))
        self.L(4, Transform(h, hl(c.lines[1])), Transform(h, hl(c.lines[2], RED)))
        self.L(5, FadeOut(h), FadeIn(p))
        self.L(6, show(p, 1))
        self.L(7, Create(hl(p.lines[1], RED)))
        self.L(8)
        self.L(9)
        self.L(10)
        self.L(11, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, [("a reference is a nickname, for life", BLUE), ("it goes bad when the object dies or moves", RED),
                     ("the sanitizer shows you where", PURPLE), ("const: look, don't touch", GREEN),
                     ("a promise given is a promise kept", YELLOW)],
              "C++ 05, how objects clean up after themselves")
