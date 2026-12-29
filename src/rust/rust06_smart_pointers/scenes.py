"""rust06 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, rustc 1.75.0, valgrind 3.22); code panels are excerpts of the demo files."""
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


def tree(names=("root", "etc", "app.conf"), w=2.8, h=0.85, gap=1.1):
    return stack(*[box(n, w, h, c, size=24) for n, c in zip(names, (BLUE, GREEN, YELLOW))], buff=gap)


def links(ns, side, color):
    """Arrows between neighbours: side -1 = left, pointing down; +1 = right, pointing up."""
    g = VGroup()
    for a, b in zip(ns[:-1], ns[1:]):
        p, q = a.get_bottom() + RIGHT * 0.6 * side, b.get_top() + RIGHT * 0.6 * side
        s, e = (p, q) if side < 0 else (q, p)
        g.add(Line(s, e, color=color, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2))
    return g


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  06", 20, BLUE, weight="BOLD")
        big = T("Smart pointers", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        d = box("folder", 2.8, 1.1, BLUE, size=26)
        f = box("file", 2.8, 1.1, YELLOW, size=26)
        r = row(d, f, buff=3.0)
        q = chip("who owns this?", GREEN, 28)
        fit(stack(kick, big, bar, r, q, buff=0.55), top=3.3)
        a = arrow(d, f, BLUE, how="right").shift(UP * 0.25)
        b = arrow(f, d, YELLOW, how="right").shift(DOWN * 0.25)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(d))
        self.L(1, FadeIn(f), GrowArrow(a))
        self.L(2, GrowArrow(b))
        self.L(3)
        self.L(4)
        self.L(5, up(q))
        self.L(6, GrowFromEdge(bar, LEFT))
        self.L(7)


class BoxScene(Sec):
    SID = "box"

    def body(self):
        t = title("Box: one owner")
        a = box("your function", 4.2, 1.8, BLUE, size=24, sub=" ", subsize=40)
        b = box("the heap", 4.2, 1.8, GREEN, size=24, sub=" ", subsize=40)
        r = row(a, b, buff=2.2)
        c = rs(["let b = Box::new(7);"], "boxes.rs", 26)
        fit(stack(r, c, buff=0.8))
        for x in (a, b):
            x[1][0].move_to([x.get_x(), x.get_top()[1] - 0.4, 0])
            x[1].remove(x[1][1])
        v0 = T("7", 40, FG, weight="BOLD").move_to([a.get_x(), a.get_y() - 0.25, 0])
        v1 = T("7", 40, FG, weight="BOLD").move_to([b.get_x(), b.get_y() - 0.25, 0])
        n = chip("Box", YELLOW, 24).move_to([a.get_x(), a.get_y() - 0.3, 0])
        ar = Line(n.get_right(), [b.get_left()[0] + 0.15, n.get_y(), 0], color=YELLOW, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), FadeIn(v0))
        self.L(2, FadeIn(b), Transform(v0, v1))
        self.L(3, FadeIn(n), Create(ar))
        self.L(4, FadeIn(c))
        self.L(5)
        self.L(6, [FadeOut(n), FadeOut(ar)], FadeOut(v0))
        self.L(7)
        self.L(8)


class Nested(Sec):
    SID = "nested"

    def body(self):
        t = title("A suitcase inside a suitcase")
        ns = VGroup(*[Rectangle(width=6.0 * 0.72 ** i, height=2.6 * 0.72 ** i, color=RED, stroke_width=4) for i in range(6)])
        c = rs(["enum List {", "    Cons(i32, Box<List>),", "    Nil,", "}"], "boxes.rs", 24)
        s = row(*[box(str(i), 1.9, 1.0, BLUE, size=28) for i in (1, 2, 3)], buff=1.3)
        ns.move_to([0, 0.9, 0])
        fit(stack(s, c, buff=0.8))
        q = T("how big?", 28, RED).move_to([0, -1.2, 0])
        a = [arrow(s[i], s[i + 1], YELLOW, how="right") for i in (0, 1)]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, Create(ns[0]), Create(ns[1]))
        self.L(3, Create(ns[2]))
        self.L(4, [Create(x) for x in ns[3:]], FadeIn(q))
        self.L(5)
        self.L(6, [FadeOut(ns), FadeOut(q)], FadeIn(s))
        self.L(7, GrowArrow(a[0]), GrowArrow(a[1]))
        self.L(8, FadeIn(c), Create(hl(c.lines[1])))
        self.L(9)


class Many(Sec):
    SID = "many"

    def body(self):
        t = title("The last one switches off the light")
        lamp = box("light: on", 3.4, 1.1, YELLOW, size=26)
        off = box("light: off", 3.4, 1.1, DIM, size=26)
        p = row(*[box(s, 2.0, 0.9, c) for s, c in (("Anna", BLUE), ("Ben", GREEN), ("Carla", PURPLE))], buff=0.6)
        n = chip("Rc: reference counted", GREEN, 28)
        fit(stack(lamp, p, n, buff=0.8))
        off.move_to(lamp).scale_to_fit_width(lamp.width)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(lamp))
        self.L(2, FadeIn(p))
        self.L(3, FadeOut(p[0]))
        self.L(4, Indicate(VGroup(p[1], p[2]), color=YELLOW))
        self.L(5, FadeOut(p[1]), FadeOut(p[2]), [FadeOut(lamp), FadeIn(off)])
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


class RcScene(Sec):
    SID = "rc"

    def body(self):
        t = title("Watching the counter")
        o = cmd("./rc")
        l = [o[0], o[1], o[2], o[5], o[6]]
        p = tm(l, 23, SHORT)
        a, b = box("a", 1.5, 0.9, BLUE, size=28), box("b", 1.5, 0.9, GREEN, size=28)
        v = box("Config", 3.4, 1.2, YELLOW, size=24, sub="count", subsize=18)
        d = row(a, v, b, buff=1.6)
        fit(stack(d, p, buff=0.7))
        aa, ab = arrow(a, v, BLUE, how="right"), arrow(b, v, GREEN, how="right")

        def num(k):
            return T(str(k), 40, FG, weight="BOLD").next_to(v, UP, buff=0.1)
        n1, n2, n3 = num(1), num(2), num(1)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, [FadeIn(a), FadeIn(v), FadeIn(n1), GrowArrow(aa)], show(p, 1))
        self.L(2)
        self.L(3, [FadeIn(b), GrowArrow(ab)], [FadeOut(n1), FadeIn(n2)], show(p, 2))
        self.L(4, [FadeOut(a), FadeOut(aa), FadeOut(n2), FadeIn(n3)], show(p, 3))
        self.L(5)
        self.L(6, [FadeOut(b), FadeOut(ab), FadeOut(n3)])
        self.L(7, show(p, 4), FadeOut(v))
        self.L(8)


class Readonly(Sec):
    SID = "readonly"

    def body(self):
        t = title("Look, but don't touch")
        c = rs(part("rc_mut_err.rs", "let a", "b.push", 4), "rc_mut_err.rs", 25)
        o = cmd("rustc --edition 2021 rc_mut_err.rs")
        p = tm(o[:3], 20, SHORT)
        n = chip("Rc alone: everybody can look, nobody can change", YELLOW, 24)
        fit(stack(c, p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(VGroup(*c.lines[:2]))))
        self.L(2, Transform(h, hl(c.lines[2], RED)))
        self.L(3, FadeIn(p), show(p, 1, 3))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), up(n))
        self.L(7)
        self.L(8)


class RefCellScene(Sec):
    SID = "refcell"

    def body(self):
        t = title("RefCell: ask the librarian")
        bk = box("the book", 3.0, 1.1, YELLOW, size=26)
        rd = box("may I read?", 3.8, 1.1, BLUE, size=24, sub="many together", subsize=17)
        wr = box("may I write?", 3.8, 1.1, RED, size=24, sub="only alone", subsize=17)
        r = row(rd, bk, wr, buff=0.8)
        c = rs(["let log = Rc::new(RefCell::new(Vec::new()));", "let writer = Rc::clone(&log);",
                'writer.borrow_mut().push("started");'], "refcell.rs", 22)
        fit(stack(r, c, buff=0.9))
        hide(c, 1)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(bk))
        self.L(2, FadeIn(rd))
        self.L(3, FadeIn(wr))
        self.L(4)
        self.L(5)
        self.L(6, Indicate(bk, color=YELLOW))
        self.L(7, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(8, show(c, 1, 3), Transform(h, hl(c.lines[2], GREEN)))
        self.L(9)


class Panic(Sec):
    SID = "panic"

    def body(self):
        t = title("Breaking the rules at run time")
        c = rs(["let first = log.borrow();", 'println!("first entry: {}", first[0]);', 'log.borrow_mut().push("oops");'],
               "refcell.rs", 23)
        o = cmd("./refcell")
        i = at(o, "first entry")
        p = tm([o[0]] + o[i:i + 3], 21, SHORT)
        n = chip("borrow, do your work, give it back", GREEN, 25)
        fit(stack(c, p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0], BLUE)))
        self.L(2, Transform(h, hl(c.lines[2], RED)))
        self.L(3, FadeOut(h))
        self.L(4, FadeIn(p), show(p, 1, 4))
        self.L(5, Create(h2 := hl(p.lines[3], RED)))
        self.L(6)
        self.L(7, FadeOut(h2))
        self.L(8, up(n))


class Tree(Sec):
    SID = "tree"

    def body(self):
        t = title("The folder tree")
        ns = tree()
        a = chip("down: Rc", GREEN, 24)
        b = chip("up: Rc too?", RED, 24)
        g = row(a, ns, b, buff=1.6)
        fit(g)
        dn, u = links(ns, -1, GREEN), links(ns, 1, RED)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(ns[0]), FadeIn(ns[1]))
        self.L(2, FadeIn(ns[2]))
        self.L(3, [Create(x) for x in dn], FadeIn(a))
        self.L(4)
        self.L(5, [Create(x) for x in u])
        self.L(6, FadeIn(b))
        self.L(7)
        self.L(8)


class Island(Sec):
    SID = "island"

    def body(self):
        t = title("After you. No, after you.")
        a, b = box("root", 3.2, 1.3, BLUE, size=28), box("etc", 3.2, 1.3, GREEN, size=28)
        r = row(a, b, buff=3.2)
        n = chip("the counter never reaches zero", RED, 26)
        fit(stack(r, n, buff=1.2))
        x = arrow(b, a, GREEN, how="right").shift(DOWN * 0.3)
        y = arrow(a, b, BLUE, how="right").shift(UP * 0.3)
        lx, ly = T("needs", 20, GREEN).next_to(x, DOWN, buff=0.1), T("needs", 20, BLUE).next_to(y, UP, buff=0.1)
        self.add(t, a, b)
        self.L(0)
        self.L(1, [GrowArrow(x), FadeIn(lx)])
        self.L(2, [GrowArrow(y), FadeIn(ly)])
        self.L(3)
        self.L(4)
        self.L(5, Indicate(a, color=YELLOW), Indicate(b, color=YELLOW))
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("Nobody ever leaves")
        p = tm(cmd("./cycle"), 21)
        v = cmd("valgrind --leak-check=full ./cycle")
        q = tm(["$ valgrind --leak-check=full ./cycle", v[at(v, "definitely lost:")].strip()], 21, SHORT)
        n = chip("a leak is allowed in safe Rust", YELLOW, 25)
        fit(stack(p, q, n, buff=0.45))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), Create(h := hl(p.lines[1])))
        self.L(2, FadeOut(h), show(p, 2))
        self.L(3)
        self.L(4, show(p, 3))
        self.L(5)
        self.L(6, FadeIn(q), show(q, 1), Create(hl(q.lines[1], RED)))
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Weak(Sec):
    SID = "weak"

    def body(self):
        t = title("Weak: an address, not a key")
        a = box("Weak", 3.0, 1.2, PURPLE, size=28, sub="an address", subsize=18)
        b = box("the value", 3.0, 1.2, GREEN, size=26)
        r = row(a, b, buff=3.2)
        q = chip("upgrade(): anybody there?", YELLOW, 26)
        s = row(chip("Some: yes, come in", GREEN, 24), chip("None: moved out", RED, 24), buff=0.8)
        fit(stack(r, q, s, buff=0.6))
        x = arrow(a, b, PURPLE, how="right")
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1, FadeIn(a))
        self.L(2, GrowArrow(x))
        self.L(3, Indicate(b, color=YELLOW))
        self.L(4)
        self.L(5, b.animate.set_opacity(0.2))
        self.L(6)
        self.L(7, up(q))
        self.L(8, FadeIn(s[0]), FadeIn(s[1]))
        self.L(9)


class Rule(Sec):
    SID = "rule"

    def body(self):
        t = title("Own down, remember up")
        ns = tree(w=2.6, h=0.8, gap=0.8)
        g = row(chip("down: Rc", GREEN, 24), ns, chip("up: Weak", PURPLE, 24), buff=1.5)
        l = [x.split(" //")[0] for x in part("tree.rs", "fn add_child", "}")]
        c = rs(l, "tree.rs", 21)
        fit(stack(g, c, buff=0.4))
        dn, u = links(ns, -1, GREEN), links(ns, 1, PURPLE)
        self.add(t)
        self.L(0, FadeIn(ns))
        self.L(1, [Create(x) for x in dn], FadeIn(g[0]))
        self.L(2, [Create(x) for x in u], FadeIn(g[2]))
        self.L(3, FadeIn(c))
        self.L(4, Create(h := hl(c.lines[1], PURPLE)))
        self.L(5, Transform(h, hl(c.lines[2], GREEN)))
        self.L(6, FadeOut(h))
        self.L(7)
        self.L(8)


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Where's your parent?")
        o = cmd("./tree")
        l = [o[0]] + o[at(o, "path of conf"):at(o, "upgrade: None") + 1]
        p = tm(l, 21, SHORT)
        ns = tree(w=2.4, h=0.8, gap=0.9)
        fit(row(p, ns, buff=1.0))
        dn, u = links(ns, -1, GREEN), links(ns, 1, PURPLE)
        hide(p)
        self.add(t)
        self.L(0, [FadeIn(p), FadeIn(ns), FadeIn(dn), FadeIn(u)])
        self.L(1, Indicate(ns[2], color=YELLOW), Indicate(ns[1], color=YELLOW))
        self.L(2, show(p, 1))
        self.L(3)
        self.L(4, show(p, 2))
        self.L(5, [show(p, 3), FadeOut(ns[0]), FadeOut(dn[0]), FadeOut(u[0])], [show(p, 4), FadeOut(ns[1]), FadeOut(dn[1]), FadeOut(u[1])])
        self.L(6, show(p, 5))
        self.L(7)
        self.L(8, show(p, 6), Create(hl(p.lines[6], GREEN)))
        self.L(9)


class Threads(Sec):
    SID = "threads"

    def body(self):
        t = title("Rc has a twin: Arc")
        a = box("Rc", 4.4, 1.5, GREEN, size=32, sub="an ordinary counter: one thread", subsize=17)
        b = box("Arc", 4.4, 1.5, BLUE, size=32, sub="a thread-safe counter", subsize=17)
        p = tm(cmd("rustc --edition 2021 rc_thread_err.rs")[:2], 20, SHORT)
        fit(stack(row(a, b, buff=1.2), p, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, FadeIn(p), show(p, 1))
        self.L(4, FadeIn(b))
        self.L(5)
        self.L(6)
        self.L(7)


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Who owns this?")
        g = rows((("one owner, on the heap: Box", BLUE), ("several owners: Rc", GREEN),
                  ("several owners who change it: Rc with a RefCell", YELLOW), ("just needs to find it: Weak", PURPLE)))
        n = T("often: none of these, just a value or a reference", 24, FG)
        fit(stack(g, n, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        for i in range(4):
            self.L(i + 2, up(g[i]))
        self.L(6, up(n))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = rows((("Box: one owner", BLUE), ("Rc: the last owner cleans up", GREEN),
                  ("RefCell: the rules, checked at run time", YELLOW), ("Weak: an address that keeps nobody alive", PURPLE)))
        n = T("Next: rust 07, threads without fear", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
