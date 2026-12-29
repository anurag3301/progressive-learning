"""rust05 scenes. Terminal panels are copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, rustc 1.75, g++ 13.3); code panels are excerpts of the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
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


def cmd(prefix, nth=0):
    """The nth command of demo/out.txt that starts with prefix, plus its output."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def part(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def rs(lines, name, size=22, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}", language="rust")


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


def rows(items, w=10.5):
    return stack(*[box(s, w, 0.8, c, size=24) for s, c in items], buff=0.25)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  05", 20, BLUE, weight="BOLD")
        big = T("Traits and generics", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c, r = box("circle", 2.6, 1.0, BLUE), box("rectangle", 2.6, 1.0, GREEN)
        q = box("?", 2.6, 1.0, DIM)
        s = row(c, r, q, buff=0.6)
        f = chip("one function that prints the area", YELLOW, 24)
        fit(stack(kick, big, bar, s, f, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(c))
        self.L(1, FadeIn(r))
        self.L(2)
        self.L(3, FadeIn(q))
        self.L(4, up(f))
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6)
        self.L(7)


class Socket(Sec):
    SID = "socket"

    def body(self):
        t = title("A socket only cares about the plug")
        dev = stack(box("lamp", 2.8, 0.9, BLUE), box("toaster", 2.8, 0.9, GREEN), buff=0.7)
        so = box("wall socket", 3.6, 1.6, YELLOW, size=26, sub="does the plug fit?", subsize=18)
        g = row(dev, so, buff=3.2)
        n = chip("can you tell me your area?", GREEN, 26)
        fit(stack(g, n, buff=0.9))
        a = [arrow(d, so, how="right") for d in dev]
        fn = box("our function", 3.6, 1.6, YELLOW, size=26, sub="is it a shape?", subsize=18).move_to(so)
        sh = [box(x, 2.8, 0.9, c).move_to(d) for x, c, d in (("circle", BLUE, dev[0]), ("rectangle", GREEN, dev[1]))]
        self.add(t)
        self.L(0, FadeIn(so))
        self.L(1, FadeIn(dev), [GrowArrow(x) for x in a])
        self.L(2, Indicate(so, color=YELLOW))
        self.L(3)
        self.L(4, [FadeOut(so), FadeIn(fn), FadeOut(dev), FadeIn(sh[0]), FadeIn(sh[1])])
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class TraitDef(Sec):
    SID = "trait_def"

    def body(self):
        t = title("The plug: trait Shape")
        l = part("shapes.rs", "trait Shape", "String::from") + ["    }", "}"]
        c = rs(l, "shapes.rs", 25)
        a, b = chip("a promise, no code", YELLOW, 23), chip("a default, with code", GREEN, 23)
        fit(row(c, stack(a, b, buff=0.7), buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, up(a))
        self.L(3)
        self.L(4, Transform(h, hl(VGroup(*c.lines[2:6]), GREEN)))
        self.L(5, up(b))
        self.L(6, FadeOut(h))
        self.L(7)


class Impls(Sec):
    SID = "impls"

    def body(self):
        t = title("Making the promise")
        s = rs(["struct Circle { r: f64 }", "struct Rect { w: f64, h: f64 }"], "shapes.rs", 22, " (condensed)")
        i = rs(["impl Shape for Circle {", "    fn area(&self) -> f64 { PI * self.r * self.r }", "    ...", "}",
                "impl Shape for Rect {", "    fn area(&self) -> f64 { self.w * self.h }", "}"], "shapes.rs", 22,
               " (condensed, shortened)")
        fit(stack(s, i, buff=0.35, aligned_edge=LEFT))
        hide(s)
        hide(i, 4)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, FadeIn(i), Create(h := hl(i.lines[0])))
        self.L(3, Transform(h, hl(i.lines[1])))
        self.L(4, FadeOut(h), [show(s, 1), show(i, 4, 7)])
        self.L(5)
        self.L(6, Create(h2 := hl(VGroup(*s.lines), BLUE)))
        self.L(7)
        self.L(8, Transform(h2, hl(VGroup(i.lines[0]), GREEN)))


class Generic(Sec):
    SID = "generic"

    def body(self):
        t = title("One function for every shape")
        l = part("shapes.rs", "fn describe<T", "format!") + ["}"]
        c = rs(l, "shapes.rs", 24)
        o = cmd("./shapes")[:3]
        p = tm(o, 24, SHORT)
        fit(stack(c, p, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[1], GREEN)))
        self.L(5, FadeOut(h))
        self.L(6, FadeIn(p))
        self.L(7, show(p, 1, 3))
        self.L(8, Create(hl(p.lines[2], GREEN)))


class Extend(Sec):
    SID = "extend"

    def body(self):
        t = title("A promise for somebody else's type")
        pair = row(box("number", 2.4, 0.9, BLUE), box("number", 2.4, 0.9, BLUE), buff=0)
        c = rs(part("extend.rs", "impl Shape for (f64", "self.0") + ["    }", "}"], "extend.rs", 24)
        l = cmd("./extend")
        p = tm([l[0], l[2]], 24, SHORT)
        fit(stack(pair, c, p, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(pair))
        self.L(3)
        self.L(4, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(5, Transform(h, hl(c.lines[2])))
        self.L(6, FadeOut(h))
        self.L(7, FadeIn(p), show(p, 1))
        self.L(8)
        self.L(9)


class WrongPlug(Sec):
    SID = "wrong_plug"

    def body(self):
        t = title("When the plug doesn't fit")
        c = rs(part("bound_err.rs", "struct Triangle", "no impl"), "bound_err.rs", 22)
        o = cmd("rustc --edition 2021 bound_err.rs")
        i = at(o, "println!")
        p = tm(o[:3] + o[i:i + 2], 18, SHORT)
        fit(stack(c, p, buff=0.5))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, FadeIn(p), show(p, 0))
        self.L(3, show(p, 1))
        self.L(4, Create(h := hl(p.lines[1], RED)))
        self.L(5, show(p, 2, 5), Transform(h, hl(VGroup(*p.lines[3:5]))))
        self.L(6, FadeOut(h))
        self.L(7)


class BodyScene(Sec):
    SID = "body"

    def body(self):
        t = title("The function can't ask for more")
        c = rs(part("body_err.rs", "fn bigger", "else") +
               ["        b.area()", "    }", "}"], "body_err.rs", 22)
        o = cmd("rustc --edition 2021 body_err.rs")
        p = tm(o[:3], 18, SHORT)
        fit(stack(c, p, buff=0.35))
        n = chip("not promised", RED, 22).next_to(c.lines[2], RIGHT, buff=0.8)
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[2], RED)))
        self.L(3, FadeIn(n))
        self.L(4, FadeIn(p), show(p, 0, 3))
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9)


class Copies(Sec):
    SID = "copies"

    def body(self):
        t = title("A cookie cutter")
        g = box("total<T: Shape>", 4.6, 0.95, PURPLE, size=26, sub="you write it once", subsize=17)
        a, b = box("total for Rect", 3.8, 0.8, GREEN), box("total for Circle", 3.8, 0.8, BLUE)
        k = row(a, b, buff=1.2)
        d = stack(g, k, buff=0.9)
        l = cmd("nm -C mono")
        p = tm(l, 22)
        fit(stack(d, p, buff=0.55))
        ar = [arrow(g, x, PURPLE, how="down") for x in (a, b)]
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g))
        self.L(3, [GrowArrow(ar[0]), GrowArrow(ar[1])])
        self.L(4, FadeIn(b), FadeIn(a))
        self.L(5, FadeIn(p))
        self.L(6, show(p, 1, 3), Create(h := hl(VGroup(*p.lines[1:3]), GREEN)))
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9, show(p, 3))


def item(name, w, c):
    return box(name, w, 0.8, c, size=22)


class Mixed(Sec):
    SID = "mixed"

    def body(self):
        t = title("One list, different shapes")
        a, b, c = item("circle", 1.8, BLUE), item("rectangle", 3.2, GREEN), item("circle", 1.8, BLUE)
        r = row(a, b, c, buff=0.5)
        slots = row(*[Rectangle(width=2.2, height=1.0, color=DIM, stroke_width=3) for _ in range(3)], buff=0)
        n = chip("some shape, decided later", YELLOW, 26)
        fit(stack(r, slots, n, buff=0.75))
        x = T("does not fit", 20, RED).next_to(slots, RIGHT, buff=0.35)
        q = VGroup(*[T("?", 36, YELLOW).move_to(s) for s in slots])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r))
        self.L(2, FadeIn(slots))
        self.L(3, Indicate(b, color=GREEN), FadeIn(x))
        self.L(4)
        self.L(5, [FadeOut(x), FadeIn(q)])
        self.L(6, up(n))


class DynIntro(Sec):
    SID = "dyn_intro"

    def body(self):
        t = title("dyn Shape: some shape")
        ptr = row(*[box("pointer", 2.4, 0.7, YELLOW, size=20) for _ in range(3)], buff=0)
        lab = T("the list", 20, DIM)
        it = row(box("Circle", 2.2, 0.8, BLUE, sub="r = 1", subsize=16), box("Rect", 2.2, 0.8, GREEN, sub="2 x 3", subsize=16),
                 box("Circle", 2.2, 0.8, BLUE, sub="r = 0.5", subsize=16), buff=0.8)
        d = stack(lab, ptr, it, buff=0.2)
        it.shift(DOWN * 0.6)
        c = rs(["let all: Vec<Box<dyn Shape>> = ...;", "let total: f64 = all.iter().map(|s| s.area()).sum();"],
               "shapes.rs", 20, " (shortened)")
        o = cmd("./shapes")
        p = tm([o[0], o[4]], 20, SHORT)
        fit(stack(d, c, p, buff=0.35))
        ar = [arrow(ptr[i], it[i], YELLOW, how="down") for i in range(3)]
        hide(p)
        hide(c)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, FadeIn(it))
        self.L(3, [FadeIn(lab), FadeIn(ptr)], [GrowArrow(a) for a in ar])
        self.L(4, FadeOut(h))
        self.L(5, show(c, 1))
        self.L(6, FadeIn(p), show(p, 1))
        self.L(7)
        self.L(8)


class Fat(Sec):
    SID = "fat"

    def body(self):
        t = title("The second address")
        o = cmd("./shapes")
        p = tm([o[0], o[5], o[6]], 22, SHORT)
        lab = T("a reference to a dyn Shape", 20, DIM)
        ref = row(box("address 1", 2.8, 0.8, BLUE, size=22), box("address 2", 2.8, 0.8, YELLOW, size=22), buff=0)
        to = row(box("the circle", 3.2, 0.9, BLUE), box("a small table", 3.2, 0.9, YELLOW, sub="the instruction sheet", subsize=16), buff=1.0)
        d = stack(lab, ref, to, buff=0.2)
        to.shift(DOWN * 0.7)
        fit(stack(p, d, buff=0.45))
        a = [arrow(ref[i], to[i], c, how="down") for i, c in ((0, BLUE), (1, YELLOW))]
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1))
        self.L(3, show(p, 2), Create(h := hl(p.lines[2])))
        self.L(4, FadeOut(h), [FadeIn(lab), FadeIn(ref)])
        self.L(5, GrowArrow(a[0]), FadeIn(to[0]))
        self.L(6, GrowArrow(a[1]), FadeIn(to[1]))
        self.L(7)
        self.L(8)


def sheet(name, c):
    return stack(T(f"table for {name}", 22, c), *[box(s, 3.8, 0.62, k, size=20) for s, k in
                 (("how to clean up", DIM), ("size", DIM), ("alignment", DIM), ("area", YELLOW))], buff=0.1)


class Table(Sec):
    SID = "table"

    def body(self):
        t = title("The instruction sheet")
        a, b = sheet("Circle", BLUE), sheet("Rect", GREEN)
        n = chip("vtable", YELLOW, 26)
        fit(stack(row(a, b, buff=1.6), n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[0]), FadeIn(b[0]))
        self.L(2, [FadeIn(x[1:4]) for x in (a, b)])
        self.L(3, [FadeIn(a[4]), FadeIn(b[4])])
        self.L(4, up(n))
        self.L(5)


class Follow(Sec):
    SID = "follow"

    def body(self):
        t = title("One question, two answers")
        ys = [box(s, 3.0, 0.95, c) for s, c in (("circle", BLUE), ("rectangle", GREEN))]
        ts = [box("table", 2.4, 0.95, YELLOW, sub=f"for {s}", subsize=16) for s in ("Circle", "Rect")]
        fs = [box("area", 3.0, 0.95, c, sub=s, subsize=16) for s, c in (("pi * r * r", BLUE), ("w * h", GREEN))]
        r = [row(ys[i], ts[i], fs[i], buff=1.5) for i in (0, 1)]
        c = code(["area_dyn:", "    jmp     qword ptr [rsi + 24]"], 22, head="dispatch.s (rustc 1.75 -O)", language="nasm")
        fit(stack(*r, c, buff=0.6))
        a = [[arrow(ys[i], ts[i], how="right"), arrow(ts[i], fs[i], YELLOW, how="right")] for i in (0, 1)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ys[0]))
        self.L(2, GrowArrow(a[0][0]), FadeIn(ts[0]))
        self.L(3)
        self.L(4, GrowArrow(a[0][1]), FadeIn(fs[0]))
        self.L(5, FadeIn(ys[1]))
        self.L(6, GrowArrow(a[1][0]), FadeIn(ts[1]))
        self.L(7, GrowArrow(a[1][1]))
        self.L(8, FadeIn(fs[1]))
        self.L(9)
        self.L(10, FadeIn(c))
        self.L(11, Create(hl(c.lines[1])))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("A million circles")
        g = VGroup()
        for name, v, c in (("generic", 4.883, GREEN), ("dyn", 14.497, YELLOW)):
            r = Rectangle(width=v * 0.5, height=0.7, color=c, fill_color=c, fill_opacity=0.45, stroke_width=0)
            g.add(VGroup(T(name, 26, c), r, T(f"{v:.1f} ms", 24, FG)))
        for i, b in enumerate(g):
            b[1].move_to([0, -1.0 * i, 0]).align_to([-3.2, 0, 0], LEFT)
            b[0].next_to(b[1], LEFT, buff=0.3)
            b[2].next_to(b[1], RIGHT, buff=0.3)
        lab = T("one round of ./bench, measured on a small VPS", 18, DIM)
        n = chip("the compiler can't look through the jump", YELLOW, 24)
        m = chip("a function with real work: hardly any difference", GREEN, 24)
        fit(stack(g, lab, n, m, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(lab))
        self.L(2, [FadeIn(g[0][0]), GrowFromEdge(g[0][1], LEFT)], FadeIn(g[0][2]))
        self.L(3, [FadeIn(g[1][0]), GrowFromEdge(g[1][1], LEFT)], FadeIn(g[1][2]))
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7)
        self.L(8, up(m))


class Cpp(Sec):
    SID = "cpp"

    def body(self):
        t = title("The same ideas in C++")
        a = box("template", 3.6, 0.9, PURPLE, sub="the cookie cutter", subsize=16)
        b = box("virtual", 3.6, 0.9, YELLOW, sub="the table", subsize=16)
        tr = box("one trait", 3.6, 1.2, GREEN, size=26, sub="does both", subsize=17)
        top = row(stack(a, b, buff=0.25), tr, buff=2.0)
        co = stack(T("C++ object with virtual functions", 19, DIM),
                   row(box("table address", 2.6, 0.7, YELLOW, size=19), box("r", 1.6, 0.7, BLUE, size=19), buff=0), buff=0.15)
        ro = stack(T("Rust circle", 19, DIM), box("r", 1.6, 0.7, BLUE, size=19), buff=0.15)
        rr = stack(T("dyn reference", 19, DIM),
                   row(box("circle", 1.6, 0.7, BLUE, size=19), box("table", 1.6, 0.7, YELLOW, size=19), buff=0), buff=0.15)
        fit(stack(top, row(co, ro, rr, buff=1.0), buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), FadeIn(b))
        self.L(2)
        self.L(3, FadeIn(tr))
        self.L(4)
        self.L(5, FadeIn(co))
        self.L(6, FadeIn(ro))
        self.L(7, FadeIn(rr))
        self.L(8)


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which one?")
        a = box("generics", 5.2, 1.7, GREEN, size=30, sub="start here: fast, types are known", subsize=19)
        b = box("dyn", 5.2, 1.7, YELLOW, size=30, sub="mixed lists, plugins", subsize=19)
        n = chip("the trait stays the same", BLUE, 26)
        r = row(a, b, buff=1.6)
        fit(stack(r, n, buff=0.9))
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(b))
        self.L(6, GrowArrow(ar), up(n))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = rows((("a trait is a promise", BLUE), ("generics: checked on both sides", GREEN),
                  ("one fast copy for each type", PURPLE), ("dyn: mixed types, and a small table", YELLOW)))
        n = T("Next: rust 06, smart pointers", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
