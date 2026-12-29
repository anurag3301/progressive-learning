"""cpp09 scenes. Terminal panels are read from demo/out.txt (the real run of demo/run.sh on a small
VPS: Ubuntu 24.04, g++ 13.3, valgrind 3.22); code panels are excerpts read from the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Circle, Create, DashedLine, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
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


def light(p, on=True):
    c = Circle(radius=0.32, color=YELLOW, stroke_width=3).move_to(p)
    return c.set_fill(YELLOW if on else PANEL, 0.9 if on else 1)


def board(v, color=YELLOW, w=1.3):
    """The board at the door: a small box with the count on it."""
    r = Rectangle(width=w, height=1.0, color=color, fill_color=PANEL, fill_opacity=1, stroke_width=3)
    return VGroup(r, T("board", 15, DIM).next_to(r, UP, buff=0.08), T(str(v), 36, FG, weight="BOLD").move_to(r))


class Intro(Sec):
    SID = "intro"

    def body(self):
        k, big, bar = intro("09", "Sharing an object")
        a, o, b = box("one part", 3.0, 1.0, BLUE), box("the object", 3.0, 1.0, YELLOW), box("another part", 3.0, 1.0, GREEN)
        r = row(a, o, b, buff=1.3)
        tp = row(chip("shared_ptr", GREEN, 24), chip("weak_ptr", PURPLE, 24), buff=0.6)
        fit(stack(k, big, bar, r, tp, buff=0.5), top=3.3)
        a1, a2 = arrow(a, o, how="right"), arrow(b, o, how="right")
        self.L(0, [FadeIn(k), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(o), GrowArrow(a1)])
        self.L(1)
        self.L(2, [FadeIn(b), GrowArrow(a2)])
        self.L(3)
        self.L(4, o[0].animate.set_stroke(RED))
        self.L(5)
        self.L(6, GrowFromEdge(bar, LEFT), up(tp[0]))
        self.L(7, Indicate(tp[0], color=RED))
        self.L(8, up(tp[1]))


class Room(Sec):
    SID = "room"

    def body(self):
        t = title("Last one out turns off the light")
        rm = Rectangle(width=6.0, height=3.4, color=BLUE, fill_color=PANEL, fill_opacity=1, stroke_width=3).move_to([-1.2, 0.2, 0])
        on, off = light([-1.2, 1.4, 0]), light([-1.2, 1.4, 0], False)
        bs = [board(v).move_to([3.4, 0.2, 0]) for v in (0, 1, 2, 0)]
        p1 = box("A", 1.0, 0.8, GREEN, size=26).move_to([-2.4, -0.5, 0])
        p2 = box("B", 1.0, 0.8, PURPLE, size=26).move_to([0.0, -0.5, 0])
        self.add(t)
        self.L(0, FadeIn(rm), [FadeIn(p1), FadeIn(p2)])
        self.L(1, FadeIn(on))
        self.L(2, Indicate(on, color=YELLOW))
        self.L(3, FadeIn(bs[0][:2]))
        self.L(4, FadeIn(bs[2][2]))
        self.L(5, [FadeOut(p1), FadeOut(bs[2][2]), FadeIn(bs[1][2])])
        self.L(6, [FadeOut(p2), FadeOut(bs[1][2]), FadeIn(bs[3][2])])
        self.L(7, [FadeOut(on), FadeIn(off)])
        self.L(8)
        self.L(9, Indicate(bs[0][:2], color=YELLOW))
        self.L(10, up(T("shared_ptr", 32, GREEN, weight="BOLD").move_to([-1.2, -2.1, 0])))


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("One Widget, several owners")
        l = ["auto a = std::make_shared<Widget>(1);", "{", "    auto b = a;", "    auto c = std::move(b);", "}", "a.reset();"]
        c = code(l, 26, head="demo/counts.cpp (shortened: prints left out)")
        q = T("two owners, or three?", 28, YELLOW)
        fit(stack(c, q, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(c.lines[0], GREEN)))
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4, Transform(h, hl(c.lines[3])))
        self.L(5, up(q))
        self.L(6)
        self.L(7, [FadeOut(q), Transform(h, hl(c.lines[4]))])
        self.L(8, Transform(h, hl(c.lines[5], RED)))


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Follow the count")
        l = out("Widget(1) constructed", "a.reset()")
        l = [x for x in l if "weak" not in x]
        p = tm(["$ ./counts"] + l, 23, SHORT)
        ref = box("owners", 2.4, 1.9, YELLOW, size=20)
        fit(row(p, ref, buff=0.6))
        ref[1].move_to([ref.get_x(), ref.get_top()[1] - 0.35, 0])
        n = [num(ref, v, dy=-0.25, size=52) for v in (1, 2, 1, 0)]
        i = {k: at(l, s) + 1 for k, s in (("con", "constructed"), ("a", "a       "), ("b", "b = a"), ("c", "c = move"), ("s", "after scope"), ("d", "destroyed"))}
        hide(p)
        self.add(t)
        self.L(0, [FadeIn(p), FadeIn(ref)])
        self.L(1, show(p, i["con"], i["a"] + 1), FadeIn(n[0]))
        self.L(2, [show(p, i["b"]), *swap(n[0], n[1])])
        self.L(3, show(p, i["c"]))
        self.L(4)
        self.L(5, Create(h := hl(p.lines[i["c"]])))
        self.L(6, FadeOut(h), [show(p, i["s"]), *swap(n[1], n[2])])
        self.L(7, [show(p, i["d"]), *swap(n[2], n[3])], Create(hl(p.lines[i["d"]], GREEN)))
        self.L(8)
        self.L(9)


def two_ptr(name, color):
    r = row(box("object", 1.6, 0.7, color, size=17), box("control", 1.6, 0.7, color, size=17), buff=0)
    return VGroup(T(name, 26, color, weight="BOLD"), r).arrange(LEFT, buff=0.3)


class TwoPointers(Sec):
    SID = "two_pointers"

    def body(self):
        t = title("Where does the count live?")
        a = two_ptr("a", BLUE).move_to([-4.2, 1.3, 0])
        b = two_ptr("b", GREEN).move_to([-4.2, -0.9, 0])
        o = box("Widget", 3.0, 1.1, FG, size=26).move_to([3.8, 1.3, 0])
        cb = box("control block", 3.0, 1.5, YELLOW, size=20).move_to([3.8, -0.9, 0])
        cb[1].move_to([3.8, -0.42, 0])
        n1, n2 = num(cb, 1, dy=-0.2, size=36), num(cb, 2, dy=-0.2, size=36)
        s = T("shared_ptr: 16 bytes     unique_ptr: 8 bytes", 24, DIM).move_to([0, -2.25, 0])

        def link(p, i, target, c, dy=0.0, up_=False):
            q = p[1][i]
            st = q.get_top() if up_ else q.get_bottom()
            return Line(st, target.get_left() + UP * dy, color=c, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        ao = VGroup(Line(a[1][0].get_top(), a[1][0].get_top() + UP * 0.35, color=BLUE, stroke_width=4),
                    Line(a[1][0].get_top() + UP * 0.35, [o.get_left()[0], a[1][0].get_top()[1] + 0.1, 0], color=BLUE, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18))
        ac = link(a, 1, cb, BLUE, 0.4)
        bo = link(b, 0, o, GREEN, -0.3, True)
        bc = Line(b[1][1].get_right(), cb.get_left(), color=GREEN, stroke_width=4).add_tip(tip_length=0.18, tip_width=0.18)
        q = T("?", 60, YELLOW, weight="BOLD").move_to(cb)
        self.add(t)
        self.L(0, [FadeIn(o), FadeIn(q)])
        self.L(1, [FadeIn(a[0]), FadeIn(b[0])])
        self.L(2, [FadeOut(q), FadeIn(cb[0]), FadeIn(n1)])
        self.L(3, FadeIn(cb[1]))
        self.L(4, FadeIn(a[1]))
        self.L(5, Create(ao))
        self.L(6, Create(ac))
        self.L(7, FadeIn(b[1]), [Create(bo), Create(bc), *swap(n1, n2)])
        self.L(8, Indicate(cb[0], color=YELLOW))
        self.L(9, up(s))


class MakeShared(Sec):
    SID = "make_shared"

    def body(self):
        t = title("Two trips to the heap, or one")
        i = OUT.index("shared_ptr<Big>(new Big):")
        j = OUT.index("make_shared<Big>():")
        new = lambda k: [x for x in OUT[k:k + 7] if "operator new" in x]
        p = tm([OUT[i]] + new(i), 23, SHORT)
        q = tm([OUT[j]] + new(j)[:1], 23, SHORT)
        b1 = row(box("Big", 4.2, 0.8, BLUE, size=22), box("control", 1.6, 0.8, YELLOW, size=18), buff=0.8)
        b2 = row(box("control", 1.6, 0.8, YELLOW, size=18), box("Big", 4.2, 0.8, BLUE, size=22), buff=0)
        fit(stack(p, b1, q, b2, buff=0.3))
        self.add(t)
        hide(p)
        hide(q)
        self.L(0, FadeIn(b1))
        self.L(1)
        self.L(2, Indicate(b1[0], color=BLUE))
        self.L(3, FadeIn(p))
        self.L(4, show(p, 1), show(p, 2))
        self.L(5, FadeIn(q))
        self.L(6, show(q, 1))
        self.L(7, FadeIn(b2))
        self.L(8)
        self.L(9, Create(hl(q.lines[0], GREEN)))


class Cycle(Sec):
    SID = "cycle"

    def body(self):
        t = title("A parent and a child")
        p, c = box("Parent", 3.0, 1.1, BLUE, size=26), box("Child", 3.0, 1.1, GREEN, size=26)
        r = row(p, c, buff=3.6)
        l = part("cycle.cpp", "auto p = std::make_shared", "c->parent = p", 8)
        cd = src(l, "cycle.cpp", 25)
        fit(stack(r, cd, buff=0.7))
        y = UP * 0.25
        a1 = Arrow(p.get_right() + y, c.get_left() + y, buff=0.1, color=BLUE, stroke_width=5)
        a2 = Arrow(c.get_left() - y, p.get_right() - y, buff=0.1, color=GREEN, stroke_width=5)
        s1 = T("shared_ptr", 18, BLUE).next_to(a1, UP, buff=0.08)
        s2 = T("shared_ptr", 18, GREEN).next_to(a2, DOWN, buff=0.08)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(p), FadeIn(c)])
        self.L(2, [GrowArrow(a1), FadeIn(s1)])
        self.L(3, Indicate(c, color=GREEN))
        self.L(4, [GrowArrow(a2), FadeIn(s2)])
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(cd), Create(h := hl(VGroup(*cd.lines[2:4]))))
        self.L(8, FadeOut(h))
        self.L(9)


class Stuck(Sec):
    SID = "stuck"

    def body(self):
        t = title("Nobody is destroyed")
        pn = tm(["$ ./cycle", *out("p.use_count 2, c.use_count 2", "end of scope")], 23)
        p, c = box("Parent", 3.0, 1.5, BLUE, size=24), box("Child", 3.0, 1.5, GREEN, size=24)
        r = row(p, c, buff=3.0)
        vs = VGroup(chip("p in main", BLUE, 19), chip("c in main", GREEN, 19))
        g = stack(pn, r, buff=1.35)
        fit(g)
        for b, v in ((p, vs[0]), (c, vs[1])):
            v.next_to(b, UP, buff=0.5)
            b[1].move_to([b.get_x(), b.get_top()[1] - 0.35, 0])
        y = UP * 0.25
        a1 = Arrow(p.get_right() + y, c.get_left() + y, buff=0.1, color=BLUE, stroke_width=5)
        a2 = Arrow(c.get_left() - y, p.get_right() - y, buff=0.1, color=GREEN, stroke_width=5)
        m = [arrow(vs[0], p, BLUE, how="down"), arrow(vs[1], c, GREEN, how="down")]
        two = [num(b, 2, dy=-0.25, size=36) for b in (p, c)]
        one = [num(b, 1, RED, dy=-0.25, size=36) for b in (p, c)]
        hide(pn)
        self.add(t)
        self.L(0, FadeIn(pn))
        self.L(1, show(pn, 1))
        self.L(2, show(pn, 2))
        self.L(3)
        self.L(4)
        self.L(5, Create(h := hl(pn.lines[2], RED)))
        self.L(6, FadeOut(h), [FadeIn(p), FadeIn(c)])
        self.L(7, [FadeIn(vs[0]), GrowArrow(m[0])], [GrowArrow(a2), FadeIn(two[0])])
        self.L(8, [FadeIn(vs[1]), GrowArrow(m[1])], [GrowArrow(a1), FadeIn(two[1])])
        self.L(9, [FadeOut(vs), FadeOut(m[0]), FadeOut(m[1])])
        self.L(10, [*swap(two[0], one[0]), *swap(two[1], one[1])])


class TwoPeople(Sec):
    SID = "two_people"

    def body(self):
        t = title("After you. No, after you.")
        rm = Rectangle(width=7.0, height=2.6, color=BLUE, fill_color=PANEL, fill_opacity=1, stroke_width=3)
        l = tm(["$ valgrind --leak-check=full ./cycle", *[x for x in OUT[:OUT.index("+ ./cycle_weak")] if x.startswith("128 (64")]], 21, SHORT)
        fit(stack(rm, l, buff=0.45))
        y = rm.get_y() - 0.45
        a, b = box("Parent", 1.9, 0.9, BLUE, size=22).move_to([-1.9, y, 0]), box("Child", 1.9, 0.9, GREEN, size=22).move_to([1.9, y, 0])
        lt = light([0, rm.get_top()[1] - 0.5, 0])
        s1 = T("after you", 20, BLUE).next_to(a, UP, buff=0.15)
        s2 = T("after you", 20, GREEN).next_to(b, UP, buff=0.15)
        hide(l)
        self.add(t)
        self.L(0, [FadeIn(rm), FadeIn(lt)])
        self.L(1, [FadeIn(a), FadeIn(b)])
        self.L(2, FadeIn(s1))
        self.L(3, FadeIn(s2))
        self.L(4, Indicate(lt, color=YELLOW))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(l), show(l, 1))
        self.L(8, Create(h := hl(l.lines[1], RED)))
        self.L(9, FadeOut(h))


class Weak(Sec):
    SID = "weak"

    def body(self):
        t = title("Looking in through the window")
        rm = Rectangle(width=5.4, height=3.2, color=BLUE, fill_color=PANEL, fill_opacity=1, stroke_width=3).move_to([-1.5, 0.3, 0])
        on, off = light([-1.5, 1.35, 0]), light([-1.5, 1.35, 0], False)
        o = box("owner", 1.8, 0.9, GREEN, size=22).move_to([-1.5, -0.4, 0])
        w = box("weak_ptr", 2.4, 0.9, PURPLE, size=22).move_to([4.8, 0.3, 0])
        win = Rectangle(width=0.18, height=1.2, color=FG, fill_color=FG, fill_opacity=0.6, stroke_width=0).move_to([1.2, 0.3, 0])
        look = DashedLine(w.get_left(), win.get_right(), color=PURPLE, stroke_width=4)
        b1, b0 = board(1).move_to([-5.6, 0.3, 0]), board(0).move_to([-5.6, 0.3, 0])
        n = chip("an observer, not an owner", PURPLE, 25).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0, [FadeIn(rm), FadeIn(on), FadeIn(o), FadeIn(b1)])
        self.L(1)
        self.L(2, FadeIn(w))
        self.L(3, [FadeIn(win), Create(look)])
        self.L(4, Indicate(on, color=YELLOW))
        self.L(5, Indicate(b1, color=YELLOW))
        self.L(6, [FadeOut(o), *swap(b1[2], b0[2])], [FadeOut(on), FadeIn(off)])
        self.L(7, up(n))


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("The way back becomes weak")
        p, c = box("Parent", 2.8, 0.9, BLUE, size=24), box("Child", 2.8, 0.9, GREEN, size=24)
        r = row(p, c, buff=3.6)
        cd = code(["std::weak_ptr<Parent> parent;      // observes, does not own"], 22, head="demo/cycle.cpp, inside Child")
        l = out("p.use_count 1", "end of scope")
        pn = tm(["$ ./cycle_weak"] + l, 21)
        fit(stack(r, cd, pn, buff=0.45))
        y = UP * 0.22
        a1 = Arrow(p.get_right() + y, c.get_left() + y, buff=0.1, color=BLUE, stroke_width=5)
        a2 = Arrow(c.get_left() - y, p.get_right() - y, buff=0.1, color=GREEN, stroke_width=5)
        a3 = DashedLine(c.get_left() - y + LEFT * 0.1, p.get_right() - y + RIGHT * 0.1, color=PURPLE, stroke_width=5).add_tip(tip_length=0.25, tip_width=0.25)
        hide(pn)
        self.add(t)
        self.L(0, [FadeIn(p), FadeIn(c)])
        self.L(1, GrowArrow(a1))
        self.L(2, GrowArrow(a2))
        self.L(3, FadeIn(cd), [FadeOut(a2), Create(a3)])
        self.L(4, FadeIn(pn))
        self.L(5, show(pn, 1, 3))
        self.L(6, [show(pn, 3), FadeOut(a1), FadeOut(a3), p.animate.set_opacity(0.25)])
        self.L(7, [show(pn, 4), c.animate.set_opacity(0.25)])
        self.L(8, show(pn, 5), Create(h := hl(VGroup(*pn.lines[3:5]), GREEN)))
        self.L(9, FadeOut(h), Create(hl(cd.lines[0], PURPLE)))


class LockScene(Sec):
    SID = "lock"

    def body(self):
        t = title("Ask first: lock()")
        l = part("cycle.cpp", "if (auto pp", "child sees", 8)
        cd = src(l, "cycle.cpp", 23)
        q = box("lock()", 2.6, 0.9, PURPLE, size=26)
        y = box("a real shared_ptr", 4.4, 0.9, GREEN, size=23, sub="still there", subsize=16)
        n = box("an empty pointer", 4.4, 0.9, RED, size=23, sub="already gone", subsize=16)
        r = row(q, stack(y, n, buff=0.4), buff=1.8)
        s = row(chip("lock it", PURPLE, 24), chip("check it", YELLOW, 24), chip("use it", GREEN, 24), buff=0.6)
        fit(stack(cd, r, s, buff=0.4))
        a1, a2 = arrow(q, y, GREEN, how="right"), arrow(q, n, RED, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(cd))
        self.L(3, FadeIn(q), Create(h := hl(cd.lines[0], PURPLE)))
        self.L(4, [FadeIn(y), GrowArrow(a1)])
        self.L(5, Indicate(y, color=GREEN))
        self.L(6, [FadeIn(n), GrowArrow(a2)])
        self.L(7, FadeOut(h), LaggedStart(*[up(x) for x in s], lag_ratio=0.5, run_time=2.0))
        self.L(8)
        self.L(9)


class TwoBoards(Sec):
    SID = "two_boards"

    def body(self):
        t = title("One room, two boards")
        cd = code(["return std::shared_ptr<Session>(this);"], 26, head="demo/self.cpp (excerpt, the wrong way)")
        o = box("Session", 3.2, 1.3, BLUE, size=26)
        b1, b2 = board(1), board(1, RED)
        r = row(b1, o, b2, buff=1.8)
        n = chip("each side believes it is the last one out", RED, 24)
        fit(stack(cd, r, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(o))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(cd))
        self.L(4, FadeIn(b1))
        self.L(5, Create(h := hl(cd.lines[0], RED)))
        self.L(6, FadeIn(b2))
        self.L(7, Indicate(VGroup(b1, b2), color=RED))
        self.L(8, FadeOut(h), up(n))
        self.L(9)
        self.L(10)


class Crash(Sec):
    SID = "crash"

    def body(self):
        t = title("Destroyed twice")
        i = OUT.index("s.use_count 1, pending[0].use_count 1")
        err = OUT[i + 3].split("ERROR: ")[1].split(":")
        p = tm(["$ ./self", *OUT[i:i + 3], "ERROR: " + err[0] + ": attempting free on address ..."], 22, SHORT)
        j = OUT.index("s.use_count 2, pending[0].use_count 2")
        cd = code(["struct Session : std::enable_shared_from_this<Session> {", *part("self.cpp", "return shared_from_this()")], 20, head="demo/self.cpp (excerpt, fixed)")
        q = tm(["$ ./self_fixed", *OUT[j:j + 2]], 22)
        fit(stack(p, cd, q, buff=0.25))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2, 4))
        self.L(3, show(p, 4), Create(h := hl(p.lines[4], RED)))
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7, FadeIn(cd), Create(h2 := hl(cd.lines[0], GREEN)))
        self.L(8, Transform(h2, hl(cd.lines[1], GREEN)))
        self.L(9, FadeOut(h2), [FadeIn(q), show(q, 1, 3)])


class Threads(Sec):
    SID = "threads"

    def body(self):
        t = title("The count is safe, the object is not")
        a, b = box("thread 1", 2.6, 0.9, BLUE, size=22), box("thread 2", 2.6, 0.9, GREEN, size=22)
        cb = box("the count", 3.4, 1.1, YELLOW, size=24, sub="safe", subsize=20)
        o = box("the Widget", 3.4, 1.1, RED, size=24, sub="needs a mutex", subsize=20)
        r = row(stack(a, b, buff=0.8), stack(cb, o, buff=0.6), buff=3.0)
        n = chip("just looking? pass a reference", GREEN, 25)
        fit(stack(r, n, buff=0.7))
        a1, a2 = arrow(a, cb, how="right"), arrow(b, cb, how="right")
        a3, a4 = arrow(a, o, RED, how="right"), arrow(b, o, RED, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, [FadeIn(a), FadeIn(b)], [FadeIn(cb), GrowArrow(a1), GrowArrow(a2)])
        self.L(3, Indicate(cb, color=GREEN))
        self.L(4, FadeIn(o))
        self.L(5, [GrowArrow(a3), GrowArrow(a4)])
        self.L(6)
        self.L(7, Indicate(cb, color=YELLOW))
        self.L(8, [FadeOut(x) for x in (a1, a2, a3, a4)])
        self.L(9, up(n))
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, [
            ("the last owner out destroys the object", BLUE),
            ("owners in a circle leak: make the way back weak", RED),
            ("weak_ptr: lock it, check it, use it", PURPLE),
            ("one object, one control block: make_shared", YELLOW),
            ("start with unique_ptr", GREEN)], "Next: cpp 10, writing our own owning type")
        self.L(0)
        self.L(1)
        self.L(2, up(g[0]))
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6, up(g[4]))
        self.L(7)
        self.L(8, up(n))
