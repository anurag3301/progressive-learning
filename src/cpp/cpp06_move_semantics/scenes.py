"""cpp06 scenes. Terminal text is copied from demo/out.txt (WSL2 Ubuntu 24.04, g++ 13.3,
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


ENV = "bash  (WSL2 Ubuntu 24.04, g++ 13.3)"
SHORT = ENV + "  # shortened"


def strobj(name, color=BLUE):
    """The small Str object: a frame, its name, and the pointer and length rows."""
    b = box(" ", 3.0, 1.7, color)[0]
    n = T(name, 22, DIM).move_to([0, 0.55, 0])
    p = T("pointer", 22, FG, mono=True).move_to([0, 0.05, 0])
    l = T("length 21", 22, FG, mono=True).move_to([0, -0.42, 0])
    return VGroup(b, n, p, l)


def heap(color=PURPLE):
    return box("hello, move semantics", 5.0, 1.0, color, size=24, sub="the text, on the heap", subsize=16)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card("06", "Copy it, or hand it over?")
        ls = box("a list with 1,000,000 strings", 6.4, 1.0, BLUE, size=26)
        a = box("copy", 4.4, 1.3, RED, size=32, sub="about 100 ms", subsize=22)
        b = box("move", 4.4, 1.3, GREEN, size=32, sub="almost no time", subsize=22)
        fit(stack(kick, big, bar, ls, row(a, b, buff=1.0), buff=0.45), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)], FadeIn(ls))
        self.L(1)
        self.L(2, [FadeIn(a[0]), FadeIn(b[0])])
        self.L(3, FadeIn(a[1][1]), 1.0, FadeIn(b[1][1]))
        self.L(4)
        self.L(5, FadeIn(a[1][0]), FadeIn(b[1][0]))
        self.L(6, Indicate(b, color=GREEN))
        self.L(7, Indicate(a, color=RED))


class Book(Sec):
    SID = "book"

    def body(self):
        t = title("A thick notebook")
        you = box("you", 3.2, 1.0, BLUE, size=26)
        fr = box("your friend", 3.2, 1.0, GREEN, size=26)
        n1 = box("notebook", 2.6, 1.3, YELLOW, size=24)
        n2 = box("photocopy", 2.6, 1.3, YELLOW, size=24)
        g = row(stack(you, n1, buff=0.3), stack(fr, n2, buff=0.3), buff=4.0)
        a = chip("copy: every page, all afternoon", RED, 24)
        b = chip("move: hand it over", GREEN, 24)
        fit(stack(g, a, b, buff=0.45))
        ar = arrow(n1, n2, how="right")
        self.add(t)
        self.L(0, [FadeIn(you), FadeIn(n1), FadeIn(fr)])
        self.L(1, up(a), GrowArrow(ar))
        self.L(2)
        self.L(3, FadeIn(n2))
        self.L(4)
        self.L(5, [FadeOut(n2), FadeOut(ar)])
        self.L(6, up(b), n1.animate.move_to(n2))
        self.L(7)
        self.L(8, Indicate(you, color=BLUE))
        self.L(9)


class Copy(Sec):
    SID = "copy"

    def body(self):
        t = title("What a copy does")
        a, b = strobj("a"), strobj("b", GREEN)
        h1, h2 = heap(), heap(GREEN)
        fit(stack(row(a, h1, buff=2.0), row(b, h2, buff=2.0), buff=0.7))
        a1, a2 = arrow(a, h1, how="right"), arrow(b, h2, how="right")
        self.add(t)
        self.L(0, FadeIn(a[0]), FadeIn(a[1]))
        self.L(1, FadeIn(a[2]), FadeIn(a[3]))
        self.L(2, GrowArrow(a1), FadeIn(h1))
        self.L(3, [FadeIn(b[0]), FadeIn(b[1])])
        self.L(4)
        self.L(5, GrowArrow(a2), FadeIn(h2[0]))
        self.L(6, FadeIn(h2[1]))
        self.L(7, [FadeIn(b[2]), FadeIn(b[3])])
        self.L(8)
        self.L(9)


class Move(Sec):
    SID = "move"

    def body(self):
        t = title("What a move does")
        a, b = strobj("a"), strobj("b", GREEN)
        h = heap()
        c = code(["Str(Str&& o) noexcept : data_(o.data_), len_(o.len_) {",
                  "    o.data_ = nullptr;",
                  "    o.len_ = 0;",
                  "}"], 20, head="demo/mystr.cpp (shortened)")
        fit(stack(row(a, h, b, buff=1.2), c, buff=0.6))
        a1, a2 = arrow(a, h, how="right"), arrow(b, h, how="right")
        nl = T("null", 22, DIM, mono=True).move_to(a[2])
        z = T("length 0", 22, DIM, mono=True).move_to(a[3])
        self.add(t, a, h, a1)
        self.L(0, FadeIn(c))
        self.L(1, [FadeIn(b[0]), FadeIn(b[1])])
        self.L(2, Create(k := hl(c.lines[0], GREEN)), [FadeIn(b[2]), GrowArrow(a2)])
        self.L(3, FadeIn(b[3]))
        self.L(4, Indicate(h, color=PURPLE))
        self.L(5, Transform(k, lines(c, 1, 3)))
        self.L(6, [FadeOut(a1), FadeOut(a[2]), FadeIn(nl)], [FadeOut(a[3]), FadeIn(z)])
        self.L(7)
        self.L(8)
        self.L(9, Indicate(nl, color=YELLOW))
        self.L(10, FadeOut(k))


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Follow the address")
        p = term(["$ ./mystr", "a: buf=0x5db0e437f2b0 len=21", "copy ctor", "b: buf=0x5db0e43802e0 len=21",
                  "move ctor", "c: buf=0x5db0e437f2b0 len=21", "a: buf=(nil) len=0"], 24, head=SHORT)
        c = code(["Str a(\"hello, move semantics\");", "Str b = a;", "Str c = std::move(a);"], 23, head="demo/mystr.cpp (shortened)")
        fit(stack(c, p, buff=0.35, aligned_edge=LEFT))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(p))
        self.L(1, show(p, 1), Create(h := hl(p.lines[1])))
        self.L(2, show(p, 2, 4), Transform(h, hl(p.lines[3], BLUE)))
        self.L(3)
        self.L(4, FadeOut(h), Create(k := hl(c.lines[2], GREEN)))
        self.L(5)
        self.L(6, show(p, 4, 6), [Create(h1 := hl(p.lines[1], GREEN)), Create(h2 := hl(p.lines[5], GREEN))])
        self.L(7)
        self.L(8, [FadeOut(h1), FadeOut(h2), FadeOut(k)], show(p, 6))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("A million strings")
        p = term(["$ ./cost", "copy:  116.723 ms  (1000000 strings)",
                  "move:    0.000 ms  (1000000 strings, source now 0)"], 23, head=ENV + "  one of three runs")
        v = row(*[box(s, 2.6, 0.9, BLUE, size=24) for s in ("begin", "end", "capacity")], buff=0.2)
        n = T("a vector: three pointers", 24, DIM)
        fit(stack(p, stack(v, n, buff=0.25), buff=0.9))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(3, FadeOut(h), FadeIn(v))
        self.L(4, up(n))
        self.L(5, show(p, 2), Create(h := hl(p.lines[2], GREEN)))
        self.L(6)
        self.L(7)
        self.L(8, Indicate(v, color=BLUE))


class When(Sec):
    SID = "when"

    def body(self):
        t = title("Copy or move? Who decides?")
        a = row(code(["Str b = a;"], 26), T("it has a name", 25, FG), chip("copy", BLUE, 26), buff=0.7)
        b = row(code(["Str c = make_text();"], 26), T("only temporary", 25, FG), chip("move", GREEN, 26), buff=0.7)
        c = row(code(["Str d = std::move(a);"], 26), T("you are done with it", 25, FG), chip("move", GREEN, 26), buff=0.7)
        fit(stack(a, b, c, T("example (hand-written)", 16, DIM), buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a[0]), FadeIn(a[1]), FadeIn(a[2]))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(b[0]), FadeIn(b[1]), FadeIn(b[2]))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(c[1]))
        self.L(9, FadeIn(c[0]), FadeIn(c[2]))
        self.L(10)


class StdMove(Sec):
    SID = "std_move"

    def body(self):
        t = title("std::move moves nothing")
        c = code(['std::string s = "a string that lives on the heap!";',
                  "std::move(s);",
                  "std::string t = std::move(s);"], 23, head="demo/nomove.cpp (shortened)")
        p = term(["$ ./nomove", "after std::move(s);      s.size() = 32",
                  "after string t = ...;    s.size() = 0, t.size() = 32"], 22, head=SHORT)
        n = chip("read it as: you may take this", GREEN, 26)
        fit(stack(c, p, n, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, FadeIn(p))
        self.L(4, show(p, 1), Create(k := hl(p.lines[1])))
        self.L(5)
        self.L(6, FadeOut(k))
        self.L(7)
        self.L(8, Transform(h, hl(c.lines[2], GREEN)), show(p, 2))
        self.L(9, up(n))


class After(Sec):
    SID = "after"

    def body(self):
        t = title("After the move")
        c = code(["std::string t2 = std::move(longS);", 'longS = "reused";'], 23, head="demo/moved_from.cpp (shortened)")
        p = term(["$ ./moved_from", 'long  after move: size=0 ""', 'reassigned: "reused"'], 23, head=SHORT)
        n = row(chip("valid", GREEN, 28), chip("but unspecified", YELLOW, 28), buff=0.5)
        fit(stack(c, p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(1)
        self.L(2, Transform(h, hl(c.lines[1], GREEN)))
        self.L(3, FadeIn(p))
        self.L(4, show(p, 2))
        self.L(5)
        self.L(6, show(p, 1), Transform(h, hl(p.lines[1])))
        self.L(7, FadeOut(h))
        self.L(8, 1.5, up(n[0]), up(n[1]))
        self.L(9)


def block(n, full, color, w=1.1):
    return row(*[Rectangle(width=w, height=0.9, color=color, fill_color=color,
                           fill_opacity=0.35 if i < full else 0, stroke_width=3) for i in range(n)], buff=0)


class Growth(Sec):
    SID = "growth"

    def body(self):
        t = title("When a vector is full")
        old = block(4, 4, BLUE)
        new = block(8, 0, GREEN)
        lo, ln = T("old block, full", 22, BLUE), T("bigger block", 22, GREEN)
        q = T("a move fails here?", 24, RED)
        n = chip("copies are safe: the originals stay complete", BLUE, 24)
        fit(stack(stack(lo, old, buff=0.15), stack(new, ln, buff=0.15), n, buff=0.75))
        src = [s.copy() for s in old]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(old))
        self.L(3, up(lo))
        self.L(4)
        self.L(5, [FadeIn(new), FadeIn(ln)])
        self.add(*src)
        self.L(6, src[0].animate.move_to(new[0]), src[1].animate.move_to(new[1]))
        q.next_to(old, RIGHT, buff=0.4)
        self.L(7, FadeIn(q))
        self.L(8)
        self.L(9, [old[0].animate.set_fill(opacity=0), old[1].animate.set_fill(opacity=0)])
        self.L(10)
        self.L(11, [FadeOut(q), up(n)], [old[0].animate.set_fill(opacity=0.35), old[1].animate.set_fill(opacity=0.35)])


class Promise(Sec):
    SID = "promise"

    def body(self):
        t = title("Can your move ever fail?")
        q = box("the vector asks", 3.8, 1.1, YELLOW, size=25)
        a = box("never, I promise", 3.8, 1.0, GREEN, size=24)
        b = box("no promise", 3.8, 1.0, RED, size=24)
        am, bm = chip("move", GREEN, 28), chip("copy, to be safe", RED, 28)
        g = row(q, stack(a, b, buff=0.6), stack(am, bm, buff=1.0), buff=1.2)
        am.set_y(a.get_y())
        bm.set_y(b.get_y())
        c = code(["Str(Str&& o) noexcept"], 28, head="demo/mystr.cpp (excerpt)")
        fit(stack(g, c, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(q))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(a), up(am))
        self.L(4, FadeIn(b), up(bm))
        self.L(5, FadeIn(c))
        self.L(6, Create(hl(c.lines[0], GREEN)))
        self.L(7)
        self.L(8)


class GrowthRun(Sec):
    SID = "growth_run"

    def body(self):
        t = title("Counting copies")
        p = term(["$ ./growth",
                  "move ctor noexcept  (is_nothrow_move_constructible = 1)",
                  "  push  9: capacity  8 -> 16, old elements: 0 copied, 8 moved",
                  "  push 17: capacity 16 -> 32, old elements: 0 copied, 16 moved",
                  "  total for 17 push_backs: 0 copies, 48 moves"], 21, head=SHORT)
        q = term(["move ctor may throw  (is_nothrow_move_constructible = 0)",
                  "  push  9: capacity  8 -> 16, old elements: 8 copied, 0 moved",
                  "  push 17: capacity 16 -> 32, old elements: 16 copied, 0 moved",
                  "  total for 17 push_backs: 31 copies, 17 moves"], 21, head=SHORT)
        fit(stack(p, q, buff=0.3, aligned_edge=LEFT))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1)
        self.L(2, show(p, 2, 4))
        self.L(3, show(p, 4), Create(hl(p.lines[4], GREEN)))
        self.L(4, FadeIn(q))
        self.L(5, show(q, 3), Create(hl(q.lines[3], RED)))
        self.L(6, show(q, 1, 3))
        self.L(7)
        self.L(8)
        self.L(9)


class Dtor(Sec):
    SID = "dtor"

    def body(self):
        t = title("An empty destructor")
        c = code(["struct Plain    { Member m; };",
                  "struct WithDtor { Member m; ~WithDtor() {} };"], 24, head="demo/dtor.cpp (excerpt)")
        p = term(["$ ./dtor", "Plain     1000 emplace_backs: 0 copies, 1023 moves",
                  "WithDtor  1000 emplace_backs: 1023 copies, 0 moves"], 23, head=ENV)
        n = chip("your own destructor: no automatic move", YELLOW, 24)
        fit(stack(c, p, n, buff=0.45))
        hide(c)
        c.lines[0].set_opacity(0)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), show(c, 0))
        self.L(2)
        self.L(3, show(c, 1), Create(h := hl(c.lines[1])))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(p))
        self.L(6)
        self.L(7, show(p, 1), Create(hl(p.lines[1], GREEN)))
        self.L(8, show(p, 2), Create(hl(p.lines[2], RED)))
        self.L(9)
        self.L(10, up(n))
        self.L(11)


class Elision(Sec):
    SID = "elision"

    def body(self):
        t = title("Returning an object")
        c = code(["Tracer make_named() { Tracer t; return t; }", "Tracer b = make_named();"], 24, head="demo/elision.cpp (shortened)")
        p = term(["$ ./elision", "make_named:", "    default ctor"], 24, head=SHORT)
        x = box("b, in the caller", 4.4, 1.5, GREEN, size=26, sub="built right here", subsize=20)
        fit(stack(c, row(p, x, buff=0.8), buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1))
        self.L(4, show(p, 2), Create(hl(p.lines[2], GREEN)))
        self.L(5, FadeIn(x))
        self.L(6)
        self.L(7)
        self.L(8)


class ReturnMove(Sec):
    SID = "return_move"

    def body(self):
        t = title("Helping too much")
        a = code(["return std::move(t);"], 27)
        b = code(["return t;"], 27)
        p = term(["make_moved:", "    default ctor", "    move ctor"], 23, head="./elision  # shortened")
        w = term(["elision.cpp:14:49: warning: moving a local object in a return",
                  "    statement prevents copy elision [-Wpessimizing-move]"], 20, head="g++ -Wall  # shortened, wrapped")
        r = row(stack(a, b, buff=0.5, aligned_edge=LEFT), p, buff=1.2)
        fit(stack(r, w, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(p), show(p, 1, 3), Create(hl(p.lines[2], RED)))
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(w))
        self.L(6, FadeIn(b), Create(hl(b, GREEN)))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g, n = recap_rows((("a copy duplicates, a move hands over", BLUE),
                           ("std::move only says: you may take this", YELLOW),
                           ("noexcept on your moves, or write none", PURPLE),
                           ("return a local object by its name", GREEN)),
                          "Next: C++ 07, perfect forwarding")
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
