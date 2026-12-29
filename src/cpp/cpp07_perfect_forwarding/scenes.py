"""cpp07 scenes. Terminal text is copied from demo/out.txt (small VPS: Ubuntu 24.04, g++ 13.3,
libstdc++ 13); code panels are excerpts of the demo files."""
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


ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3)"
SHORT = ENV + "  # shortened"


def people(buff=1.7):
    return row(box("caller", 2.8, 1.1, BLUE, size=26), box("messenger", 3.0, 1.1, YELLOW, size=26),
               box("receiver", 2.8, 1.1, GREEN, size=26), buff=buff)


def parcel(sticker):
    b = box("box", 1.7, 0.9, PURPLE, size=22)
    if not sticker:
        return VGroup(b)
    return VGroup(b, T("free to take", 18, GREEN).next_to(b, UP, buff=0.1))



class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card("07", "Passing things on")
        r = people()
        e = chip("emplace_back", GREEN, 28)
        fit(stack(kick, big, bar, r, e, buff=0.55), top=3.3)
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)], FadeIn(r[1]))
        self.L(1, [FadeIn(r[0]), GrowArrow(a1)], [GrowArrow(a2), FadeIn(r[2])])
        self.L(2)
        self.L(3, Indicate(r[1], color=RED))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(e))


class Sticker(Sec):
    SID = "sticker"

    def body(self):
        t = title("The messenger and the sticker")
        r = people()
        n1 = chip("sticker: keep what's inside", GREEN, 23)
        n2 = chip("no sticker: make a copy", BLUE, 23)
        g = stack(r, row(n1, n2, buff=0.6), buff=2.3)
        fit(g)
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        y = r.get_bottom()[1] - 1.0
        p = parcel(True)
        p.move_to([r[0].get_x(), y, 0])
        self.add(t)
        self.L(0, FadeIn(r[0]), FadeIn(r[1]), FadeIn(p[0]))
        self.L(1, FadeIn(p[1]))
        self.L(2, [FadeIn(r[2]), GrowArrow(a1), GrowArrow(a2)], up(n1))
        self.L(3, up(n2))
        self.L(4, Indicate(r[1], color=YELLOW))
        self.L(5, p.animate.set_x(r[1].get_x()), p.animate.set_x(r[2].get_x()))
        self.L(6)
        self.L(7, p.animate.set_x(r[1].get_x()), FadeOut(p[1]))
        self.L(8)


class Wrapper(Sec):
    SID = "wrapper"

    def body(self):
        t = title("Our messenger is a function")
        c = code(["void take(Tracer t) { (void)t; }", "", "template <class T>", "void no_forward(T&& x) { take(x); }"],
                 25, head="demo/forward.cpp (excerpt)")
        a = row(T("a normal variable", 25), chip("copy", BLUE, 25), buff=0.5)
        b = row(T("something temporary", 25), chip("move", GREEN, 25), buff=0.5)
        fit(stack(c, stack(a, b, buff=0.3), buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[3])))
        self.L(2, Transform(h, hl(c.lines[2])))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[0])))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8, up(a))
        self.L(9, up(b))
        self.L(10)


class Lost(Sec):
    SID = "lost"

    def body(self):
        t = title("The lost sticker")
        c = code(["void no_forward(T&& x) { take(x); }"], 24, head="demo/forward.cpp (excerpt)")
        p = term(["$ ./forward", "no_forward(a):", "  copy(a)", 'no_forward(Tracer("t1")):', "  ctor(t1)", "  copy(t1)"], 25, head=SHORT)
        n = chip("correct, but with extra work", YELLOW, 24)
        fit(stack(c, p, n, buff=0.35))
        hide(p)
        self.add(t, c)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, show(p, 2), Create(h := hl(p.lines[2], GREEN)))
        self.L(2, FadeOut(h), show(p, 3, 5))
        self.L(3)
        self.L(4, show(p, 5), Create(hl(p.lines[5], RED)))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Name(Sec):
    SID = "name"

    def body(self):
        t = title("Inside, everything has a name")
        a = box('Tracer("t1")', 4.2, 1.2, GREEN, size=27, sub="outside: no name", subsize=20)
        b = box("x", 4.2, 1.2, RED, size=32, sub="inside: it has a name", subsize=20)
        r = row(a, b, buff=2.2)
        c = code(["void no_forward(T&& x) {", "    take(x);     // x might be used again below", "}"], 24, head="simplified")
        n = chip("has a name: copy it, to be safe", YELLOW, 25)
        fit(stack(r, c, n, buff=0.45))
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0)
        self.L(1, up(n))
        self.L(2, FadeIn(a))
        self.L(3, GrowArrow(ar), FadeIn(b))
        self.L(4)
        self.L(5, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9)


class AlwaysMove(Sec):
    SID = "always_move"

    def body(self):
        t = title("A sticker on every box?")
        c = code(["template <class T>", "void always_move(T&& x) { take(std::move(x)); }"], 24, head="demo/forward.cpp (excerpt)")
        p = term(["$ ./forward", "always_move(a):", "  move(a)", 'a.name is now ""'], 25, head=SHORT)
        n = chip("it takes things that still belong to you", RED, 24)
        fit(stack(c, p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(1)
        self.L(2)
        self.L(3, FadeOut(h))
        self.L(4, FadeIn(p), show(p, 1))
        self.L(5, show(p, 2))
        self.L(6, show(p, 3), Create(hl(p.lines[3], RED)))
        self.L(7)
        self.L(8)
        self.L(9, up(n))
        self.L(10)


class Remember(Sec):
    SID = "remember"

    def body(self):
        t = title("T remembers")
        c = code(["template <class T>", "void show(T&&) { std::puts(__PRETTY_FUNCTION__); }"], 23, head="demo/collapse.cpp (excerpt)")
        p = term(["$ ./collapse", "void show(T&&) [with T = int&]", "void show(T&&) [with T = int]"], 25, head=SHORT)
        a = row(chip("int&", BLUE, 26), T("belongs to somebody", 24), buff=0.35)
        b = row(chip("int", GREEN, 26), T("temporary", 24), buff=0.35)
        fit(stack(c, p, row(a, b, buff=1.2), buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[1])))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), FadeIn(p))
        self.L(7)
        self.L(8, show(p, 1), Create(hl(p.lines[1], BLUE)))
        self.L(9, show(p, 2), Create(hl(p.lines[2], GREEN)))
        self.L(10, up(a), up(b))


class Forward(Sec):
    SID = "forward"

    def body(self):
        t = title("std::forward reads the note")
        c = code(["template <class T>", "void with_forward(T&& x) { take(std::forward<T>(x)); }"], 23, head="demo/forward.cpp (excerpt)")
        a = row(chip("T says: belongs to somebody", BLUE, 24), chip("passed on as a variable: copy", BLUE, 24), buff=1.2)
        b = row(chip("T says: temporary", GREEN, 24), chip("free to take: move", GREEN, 24), buff=1.2)
        fit(stack(c, a, b, buff=0.65))
        a1, a2 = arrow(a[0], a[1], how="right"), arrow(b[0], b[1], how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[1])))
        self.L(3, FadeIn(a[0]), GrowArrow(a1), FadeIn(a[1]))
        self.L(4, FadeIn(b[0]), GrowArrow(a2), FadeIn(b[1]))
        self.L(5, Indicate(b[1], color=GREEN))
        self.L(6, Indicate(a[1], color=BLUE))
        self.L(7)
        self.L(8, Indicate(c.lines[1], color=YELLOW))
        self.L(9)


class ForwardRun(Sec):
    SID = "forward_run"

    def body(self):
        t = title("Copy when needed, move when allowed")
        c = code(["void with_forward(T&& x) { take(std::forward<T>(x)); }"], 23, head="demo/forward.cpp (excerpt)")
        p = term(["$ ./forward", "with_forward(a):", "  copy(a)", 'with_forward(Tracer("t2")):', "  ctor(t2)", "  move(t2)"], 25, head=SHORT)
        n = chip("perfect forwarding", GREEN, 27)
        fit(stack(c, p, n, buff=0.35))
        hide(p)
        self.add(t, c)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3), Create(hl(p.lines[2], BLUE)))
        self.L(2, show(p, 3))
        self.L(3, [show(p, 4, 6), Create(hl(p.lines[5], GREEN))])
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Inside(Sec):
    SID = "inside"

    def body(self):
        t = title("Inside std::forward")
        c = code(["constexpr _Tp&&", "forward(typename std::remove_reference<_Tp>::type& __t) noexcept", "{ return static_cast<_Tp&&>(__t); }"],
                 22, head="libstdc++ 13, bits/move.h:69-71")
        a = box("std::move", 5.4, 1.2, YELLOW, size=28, sub="it's mine, and I'm done with it", subsize=20)
        b = box("std::forward", 5.4, 1.2, GREEN, size=28, sub="I'm only the messenger", subsize=20)
        fit(stack(c, row(a, b, buff=0.8), buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, Create(h := hl(c.lines[2])))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h))
        self.L(7, up(a))
        self.L(8, up(b))
        self.L(9)


class Factory(Sec):
    SID = "factory"

    def body(self):
        t = title("A small factory")
        c = code(["template <class T, class... Args>", "std::unique_ptr<T> make_logged(Args&&... args) {",
                  '    std::printf("%s\\n", __PRETTY_FUNCTION__);',
                  "    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));", "}"], 23, head="demo/make_logged.cpp (excerpt)")
        n = chip("...  means: and so on", YELLOW, 26)
        fit(stack(c, n, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[2])))
        self.L(2, FadeOut(h))
        self.L(3)
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7, Create(k := hl(c.lines[1])))
        self.L(8, Transform(k, hl(c.lines[3], GREEN)))
        self.L(9)
        self.L(10)


class FactoryRun(Sec):
    SID = "factory_run"

    def body(self):
        t = title("Building an order")
        a = term(["  copy(ada)", "  move(ada)", "  Order(ada, 2 items)"], 23, head="make_logged, ada is a variable")
        b = term(["  move(linus)", "  move(linus)", "  Order(linus, 4 items)"], 23, head="make_logged, linus is temporary")
        d = term(["  copy(grace)", "  move(grace)", "  Order(grace, 1 items)"], 23, head="without std::forward, grace is temporary")
        s = T("./make_logged on a small VPS, output shortened", 16, DIM)
        fit(stack(row(a, b, buff=0.7), d, s, buff=0.4))
        self.add(t, s)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, Create(hl(a.lines[0], BLUE)))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(b))
        self.L(6, Create(lines(b, 0, 2, GREEN)))
        self.L(7)
        self.L(8, FadeIn(d))
        self.L(9, Create(hl(d.lines[0], RED)))
        self.L(10)


class EmplaceIdea(Sec):
    SID = "emplace_idea"

    def body(self):
        t = title("Build it where it should stand")

        def side(name, color):
            v = row(*[Rectangle(width=0.9, height=0.9, color=DIM, stroke_width=3) for _ in range(4)], buff=0)
            return stack(T(name, 27, color, weight="BOLD"), v, buff=0.3)
        l, r = side("push_back", YELLOW), side("emplace_back", GREEN)
        el = box("element", 1.9, 0.8, YELLOW, size=20)
        ing = box('"b"', 1.9, 0.8, GREEN, size=22, sub="ingredients", subsize=14)
        g = row(stack(l, el, buff=1.2), stack(r, ing, buff=1.2), buff=1.8)
        fit(g)

        def fill(slot, c):
            return Rectangle(width=slot.width * 0.8, height=slot.height * 0.8, color=c, fill_color=c, fill_opacity=0.5).move_to(slot)
        f1, f2 = fill(l[1][0], YELLOW), fill(r[1][0], GREEN)
        a1, a2 = arrow(el, l[1], YELLOW, how="up"), arrow(ing, r[1], GREEN, how="up")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(l[1]))
        self.L(2, FadeIn(l[0]), FadeIn(el))
        self.L(3)
        self.L(4, GrowArrow(a1), FadeIn(f1))
        self.L(5, FadeIn(r), FadeIn(ing))
        self.L(6, GrowArrow(a2), FadeIn(f2))
        self.L(7)
        self.L(8)


class EmplaceRun(Sec):
    SID = "emplace_run"

    def body(self):
        t = title("push_back or emplace_back?")
        a = term(['push_back(Tracer("a")):', "  ctor(a)", "  move(a)"], 23, head="./emplace")
        b = term(['emplace_back("b"):', "  ctor(b)"], 23, head="./emplace")
        c = term(["push_back(c):", "  copy(c)"], 23, head="./emplace")
        d = term(["emplace_back(c):", "  copy(c)"], 23, head="./emplace")
        n1, n2 = chip("ingredients: emplace_back", GREEN, 23), chip("finished object: push_back", YELLOW, 23)
        g = stack(row(a, b, buff=1.0, aligned_edge=UP), row(c, d, buff=1.0), row(n1, n2, buff=0.6), buff=0.4)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), Create(hl(a.lines[2])))
        self.L(2, FadeIn(b), Create(hl(b.lines[1], GREEN)))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, [FadeIn(c), FadeIn(d)])
        self.L(7)
        self.L(8, up(n1), up(n2))


class Twice(Sec):
    SID = "twice"

    def body(self):
        t = title("You can only give it away once")
        c = code(["void record(S&& s) {", "    names.push_back(std::forward<S>(s));", "    audit.push_back(std::forward<S>(s));   // bug", "}"],
                 23, head="demo/twice.cpp (shortened)")
        p = term(["$ ./twice", 'names[0] = "a name long enough for the heap"', 'audit[0] = "a name long enough for the heap"',
                  'names[1] = "another long name, on the heap"', 'audit[1] = ""'], 21, head=ENV + "  # two columns, wrapped")
        fit(stack(c, p, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[1])), Transform(h, hl(c.lines[2])))
        self.L(3, FadeIn(p), show(p, 1, 3))
        self.L(4, FadeOut(h))
        self.L(5, show(p, 3), show(p, 4), Create(hl(p.lines[4], RED)))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g, n = recap_rows((("inside a function, a plain x is copied", RED),
                           ("with T&&, T remembers what the caller gave you", BLUE),
                           ("std::forward<T>(x) passes it on unchanged", GREEN),
                           ("once for each argument, never twice", YELLOW)),
                          "Next: C++ 08, unique_ptr inside out")
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
