"""cpp03 scenes. Terminal text is copied from demo/out.txt (real run of demo/run.sh, WSL Ubuntu 24.04,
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


KINDS = [("lvalue", "in the living room", BLUE), ("prvalue", "new, from the truck", GREEN), ("xvalue", "in the hallway, with a note", YELLOW)]


def ex(lines, name, size=22):
    return code(lines, size, head=f"{name} (excerpt)")


def kind(i, w=3.9, sub=True):
    n, s, c = KINDS[i]
    return box(n, w, 1.3, c, size=28, sub=s if sub else None, subsize=18)


class Intro(Sec):
    SID = "intro"

    def body(self):
        q = T("std::move(x)", 36, YELLOW, mono=True)
        r = row(*[kind(i, sub=False) for i in range(3)], buff=0.5)
        kick, big, bar = intro_card("SYSTEMS PROGRAMMING  ·  C++  ·  03", "What std::move really does", stack(q, r, buff=0.6))
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], up(q))
        self.L(1)
        self.L(2, Indicate(q, color=RED))
        self.L(3)
        self.L(4, GrowFromEdge(bar, LEFT))
        self.L(5, LaggedStart(*[FadeIn(x) for x in r], lag_ratio=0.5, run_time=2))
        self.L(6)
        self.L(7)


class Sofa(Sec):
    SID = "sofa"

    def body(self):
        t = title("Three sofas")
        r = row(*[box(n, 3.9, 1.6, c, size=26, sub=s, subsize=19) for n, s, c in (
            ("living room", "somebody uses it", BLUE), ("on the truck", "belongs to nobody yet", GREEN), ("in the hallway", "please take me", YELLOW))], buff=0.5)
        n = row(*[box(s, 3.9, 0.75, c, size=23) for s, c in (("hands off", RED), ("yours", GREEN), ("yours, if you want", GREEN))], buff=0.5)
        fit(stack(r, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, up(r[0]))
        self.L(2, up(n[0]))
        self.L(3)
        self.L(4, up(r[1]))
        self.L(5, up(n[1]))
        self.L(6, up(r[2]))
        self.L(7, up(n[2]))
        self.L(8)
        self.L(9)


class Place(Sec):
    SID = "place"

    def body(self):
        t = title("Does it have a place?")
        a, b = T("x", 56, BLUE, mono=True), T("x + 1", 56, GREEN, mono=True)
        pa, pb = box("a place in memory", 4.6, 1.0, BLUE, size=23), box("no place, just a result", 4.6, 1.0, DIM, size=23)
        ka, kb = chip("lvalue", BLUE, 28), chip("prvalue", GREEN, 28)
        fit(row(stack(a, pa, ka, buff=0.6), stack(b, pb, kb, buff=0.6), buff=1.6, aligned_edge=DOWN))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, up(pa))
        self.L(2)
        self.L(3, up(ka))
        self.L(4)
        self.L(5, FadeIn(b))
        self.L(6)
        self.L(7)
        self.L(8, up(pb))
        self.L(9, up(kb))
        self.L(10)
        self.L(11)


class Ask(Sec):
    SID = "ask"

    def body(self):
        t = title("Ask the compiler")
        ls = ["$ ./category", "x                        lvalue", "42                       prvalue", "x + 1                    prvalue",
              "++x                      lvalue", "x++                      prvalue"]
        p = term(ls, 26, head="category.cpp, output (excerpt)")
        fit(p)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3)
        self.L(4)
        self.L(5, show(p, 1))
        self.L(6, show(p, 2))
        self.L(7, show(p, 3))
        self.L(8, show(p, 4), Create(h := hl(p.lines[4], BLUE)))
        self.L(9, show(p, 5), Transform(h, hl(p.lines[5], GREEN)))


class Calls(Sec):
    SID = "calls"

    def body(self):
        t = title("What does the function give back?")
        c = ex(["int  val()  { return 1; }", "int& ref()  { static int g; return g; }"], "category.cpp", 23)
        p = term(["$ ./category", "val()                    prvalue", "ref()                    lvalue"], 23, head="output (excerpt)")
        n = row(chip("hands you a thing", GREEN, 24), chip("points at a thing", BLUE, 24), buff=0.9)
        fit(stack(c, p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, [FadeIn(p), Create(h := hl(c.lines[0], GREEN))], show(p, 1))
        self.L(2, Transform(h, hl(c.lines[1], BLUE)), show(p, 2))
        self.L(3, FadeOut(h), up(n[0]), up(n[1]))
        self.L(4, Indicate(n[0], color=GREEN))
        self.L(5)
        self.L(6)


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Copy it, or take it?")
        a, b = box("original", 3.4, 1.0, BLUE, size=24, sub="still needed", subsize=18), box("copy", 3.4, 1.0, DIM, size=24)
        c, d = box("original", 3.4, 1.0, YELLOW, size=24, sub="about to disappear", subsize=18), box("new owner", 3.4, 1.0, GREEN, size=24)
        r1, r2 = row(a, b, buff=3.4), row(c, d, buff=3.4)
        fit(stack(r1, r2, buff=1.1))
        a1, a2 = arrow(a, b, how="right"), arrow(c, d, GREEN, how="right")
        l1, l2 = T("copy everything", 20, DIM).next_to(a1, UP, buff=0.1), T("take what's inside", 20, GREEN).next_to(a2, UP, buff=0.1)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, GrowArrow(a1), [FadeIn(b), FadeIn(l1)])
        self.L(4)
        self.L(5, FadeIn(c))
        self.L(6, GrowArrow(a2), [FadeIn(d), FadeIn(l2)])
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Two(Sec):
    SID = "two"

    def body(self):
        t = title("The same function, twice")
        c = code(["void g(const Widget&);    // copy", "void g(Widget&&);         // move"], 26, head="two.cpp (shortened)")
        n = row(chip("I'll only look", BLUE, 26), chip("I may take it", GREEN, 26), buff=1.0)
        q = T("the value category decides", 28, YELLOW)
        fit(stack(c, n, q, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], BLUE)), up(n[0]))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[1], GREEN)))
        self.L(4)
        self.L(5, up(n[1]))
        self.L(6, FadeOut(h))
        self.L(7)
        self.L(8, up(q))


class Pick(Sec):
    SID = "pick"

    def body(self):
        t = title("Which one runs?")
        ls = ["$ ./two", "g(w)", "  -> g(const Widget&)  (copy)", "g(Widget{})", "  -> g(Widget&&)       (move)",
              "g(std::move(w))", "  -> g(Widget&&)       (move)"]
        p = term(ls, 25)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2)
        self.L(3, show(p, 2), Create(h := hl(p.lines[2], BLUE)))
        self.L(4, FadeOut(h), show(p, 3))
        self.L(5)
        self.L(6)
        self.L(7, show(p, 4), Create(h2 := hl(p.lines[4], GREEN)))
        self.L(8, FadeOut(h2), show(p, 5))
        self.L(9, show(p, 6), Create(h3 := hl(p.lines[6], GREEN)))
        self.L(10)
        self.L(11)
        self.L(12)
        self.L(13)
        self.L(14, FadeOut(h3), Create(hl(p.lines[5])))


class StdMove(Sec):
    SID = "stdmove"

    def body(self):
        t = title("Inside std::move")
        c = code(["template<typename _Tp>", "  constexpr typename std::remove_reference<_Tp>::type&&", "  move(_Tp&& __t) noexcept",
                  "  { return static_cast<typename std::remove_reference<_Tp>::type&&>(__t); }"], 21, head="bits/move.h, GCC 13 (shortened)")
        n = row(chip("moves nothing", RED, 26), chip("writes a note: please take me", YELLOW, 26), buff=0.7)
        fit(stack(c, n, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[3])))
        self.L(3)
        self.L(4)
        self.L(5, up(n[0]))
        self.L(6)
        self.L(7, up(n[1]))
        self.L(8)
        self.L(9, FadeOut(h))


class XValue(Sec):
    SID = "xvalue"

    def body(self):
        t = title("Two questions, three kinds")
        w = [3.6, 3.6, 3.6]
        rows = [("", "a place?", "may I take?", DIM), ("lvalue", "yes", "no", BLUE), ("prvalue", "no", "yes", GREEN), ("xvalue", "yes", "yes", YELLOW)]
        g = VGroup(*[row(*[box(s, w[i], 0.85, c if i == 0 or k == 0 else DIM, size=25) for i, s in enumerate(r)], buff=0.2)
                     for k, (*r, c) in enumerate(rows)]).arrange(DOWN, buff=0.2)
        fit(g)
        g[0][0].set_opacity(0)
        self.add(t)
        self.L(0, up(g[3][0]))
        self.L(1, FadeIn(g[0][1]), FadeIn(g[3][1]))
        self.L(2, FadeIn(g[0][2]), FadeIn(g[3][2]))
        self.L(3)
        self.L(4)
        self.L(5, Indicate(g[0][1], color=FG), Indicate(g[0][2], color=FG))
        self.L(6, FadeIn(g[1]))
        self.L(7, FadeIn(g[2]))
        self.L(8, Indicate(g[3], color=YELLOW, scale_factor=1.03))


class Named(Sec):
    SID = "named"

    def body(self):
        t = title("It has a name again")
        c = code(["void sink(Widget&& w) {", "    f(w);", "    f(std::move(w));", "}"], 24, head="overloads.cpp (shortened)")
        p = term(["$ ./overloads", "inside sink: f(w)", "  -> f(Widget&)"], 24, head="output (excerpt)")
        n = chip("everything with a name is an lvalue", BLUE, 26)
        fit(stack(row(c, p, buff=0.6), n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[1])))
        self.L(4)
        self.L(5, FadeIn(p))
        self.L(6)
        self.L(7, show(p, 1, 3), Create(hl(p.lines[2], BLUE)))
        self.L(8)
        self.L(9, up(n))
        self.L(10, FadeOut(h))
        self.L(11)


class WhyNamed(Sec):
    SID = "whynamed"

    def body(self):
        t = title("Only the last use may take")
        c = code(["void sink(Widget&& w) {", "    f(w);", "    f(std::move(w));", "}"], 24, head="overloads.cpp (shortened)")
        p = term(["$ ./overloads", "inside sink: f(std::move(w))", "  -> f(Widget&&)"], 24, head="output (excerpt)")
        n = chip("std::move belongs on the last use", GREEN, 26)
        fit(stack(row(c, p, buff=0.6), n, buff=0.9))
        hide(p)
        self.add(t, c)
        self.L(0)
        self.L(1, Create(h := hl(c.lines[1])), Transform(h, hl(c.lines[2])))
        self.L(2, Transform(h, hl(c.lines[1], RED)))
        self.L(3)
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[2], GREEN)))
        self.L(6)
        self.L(7, FadeIn(p), show(p, 1, 3))
        self.L(8, up(n))
        self.L(9)


class ConstMove(Sec):
    SID = "constmove"

    def body(self):
        t = title("A note on a const object")
        c = ex(["const Widget cw;", "f(std::move(cw));"], "overloads.cpp", 25)
        p = term(["$ ./overloads", "f(std::move(cw))", "  -> f(const Widget&)"], 25, head="output (excerpt)")
        n = chip("no error, no warning: just a copy", RED, 26)
        fit(stack(row(c, p, buff=0.7), n, buff=1.0))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, [FadeOut(h), FadeIn(p)], show(p, 1, 3), Create(hl(p.lines[2], RED)))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)
        self.L(10)


class Returning(Sec):
    SID = "returning"

    def body(self):
        t = title("Just return the name")
        c = code(["std::string build() {", '    std::string s = "a fairly long string ...";', "    return std::move(s);", "}"], 22, head="pessimize.cpp (shortened)")
        g = code(["return s;"], 26, head="better (hand-written)")
        p = term(["warning: moving a local object in a return statement", "         prevents copy elision [-Wpessimizing-move]"], 22, head="g++ 13.3 with -Wall  # shortened, line wrapped")
        fit(stack(row(c, g, buff=0.6), p, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(g))
        self.L(5)
        self.L(6)
        self.L(7, Transform(h, hl(c.lines[2], RED)))
        self.L(8, FadeIn(p))
        self.L(9, Create(hl(g.lines[0], GREEN)))


class Recipe(Sec):
    SID = "recipe"

    def body(self):
        t = title("A recipe, not a meal")
        c = ex(["Pinned(const Pinned&) = delete;", "Pinned(Pinned&&)      = delete;", "// ...", "Pinned make() { return Pinned{}; }", "// ...", "Pinned p = make();"], "elision.cpp", 22)
        p = term(["$ ./elision", "Pinned()"], 24, head="output (first line)")
        n = chip("built once, right where it is needed", GREEN, 25)
        fit(stack(row(c, p, buff=0.7), n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(c), Create(h := hl(VGroup(*c.lines[0:2]), RED)))
        self.L(6, Transform(h, hl(c.lines[3])))
        self.L(7, [Transform(h, hl(c.lines[5])), FadeIn(p)], show(p, 1))
        self.L(8)
        self.L(9, FadeOut(h), up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, [("lvalue: has a place, still needed", BLUE), ("prvalue: brand new, yours", GREEN),
                     ("xvalue: has a place, but please take it", YELLOW), ("std::move only writes the note", PURPLE),
                     ("a name makes it an lvalue again", RED)],
              "C++ 04, references and what can go wrong with them")
