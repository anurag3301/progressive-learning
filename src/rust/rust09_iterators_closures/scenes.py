"""rust09 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, rustc 1.75, x86-64); code panels are excerpts of the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, x86-64)"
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


CHAIN = ["v.iter()", "    .filter(|x| *x % 2 == 0)", "    .map(|x| x * x)", "    .take(2)"]


def rows(items, w=10.5):
    return stack(*[box(s, w, 0.8, c, size=24) for s, c in items], buff=0.22)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  09", 20, BLUE, weight="BOLD")
        big = T("Iterators and closures", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = code(["v.iter().filter(|x| *x % 2 == 0).map(|x| x * x).take(2)"], 22, language="rust")
        q = row(chip("easy to read", GREEN, 24), chip("slow?", RED, 24), buff=0.8)
        fit(stack(kick, big, bar, c, q, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(c))
        self.L(1, GrowFromEdge(bar, LEFT))
        self.L(2, up(q[0]))
        self.L(3)
        self.L(4)
        self.L(5, up(q[1], run_time=0.8))
        self.L(6)
        self.L(7)
        self.L(8)


class Next(Sec):
    SID = "next"

    def body(self):
        t = title("Next, please")
        people = [box(str(i), 1.3, 1.1, BLUE, size=30) for i in (1, 2, 3)]
        door = box("next", 2.6, 1.6, YELLOW, size=30, sub="the door", subsize=17)
        seat = VGroup(*people[::-1]).arrange(RIGHT, buff=0.4)
        r = row(seat, door, buff=1.0).move_to([-2.0, 0.8, 0])
        a, b = chip("something", GREEN, 26), chip("nothing: we're done", DIM, 26)
        row(a, b, buff=1.0).move_to([0, -1.6, 0])
        out = [4.6, r.get_y(), 0]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(seat), FadeIn(door))
        self.L(2, Indicate(door, color=YELLOW))
        self.L(3, people[0].animate.move_to(out))
        self.L(4, FadeOut(people[0], run_time=0.5))
        self.L(5, people[1].animate.move_to(out))
        self.L(6, FadeOut(people[1], run_time=0.5), [people[2].animate(run_time=0.8).move_to(out)])
        self.L(7, FadeOut(people[2]))
        self.L(8, Indicate(door, color=YELLOW))
        self.L(9, up(a), up(b))


class Countdown(Sec):
    SID = "countdown"

    def body(self):
        t = title("Our own iterator")
        l = [x[4:] for x in part("by_hand.rs", "    fn next(&mut self) -> Option<u32>", "Some(self.left + 1)")] + ["}"]
        c = rs(l, "by_hand.rs", 23)
        o = cmd("./by_hand")
        u = rs(["Countdown { left: 4 }.filter(|n| n % 2 == 0).sum()"], "by_hand.rs", 21)
        k = T("4 + 2 = 6", 28, GREEN)
        assert "sum of even: 6" in o
        fit(stack(c, u, k, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(1, FadeOut(h))
        self.L(2, Create(h2 := hl(c.lines[at(l, "-= 1")], BLUE)))
        self.L(3, Transform(h2, hl(VGroup(*c.lines[1:4]))))
        self.L(4)
        self.L(5, Transform(h2, hl(VGroup(*c.lines[at(l, "-= 1"):at(l, "Some") + 1]), GREEN)))
        self.L(6, FadeOut(h2))
        self.L(7)
        self.L(8, FadeIn(u), up(k))
        self.L(9)


class ForLoop(Sec):
    SID = "for_loop"

    def body(self):
        t = title("What a for loop really does")
        a = rs(["for n in (Countdown { left: 3 }) {", '    println!("for:   {n}");', "}"], "by_hand.rs", 22)
        l = part("by_hand.rs", "let mut it = IntoIterator", "println!(\"while", 4) + ["}"]
        b = rs(l, "by_hand.rs", 22)
        o = cmd("./by_hand")
        p = stack(*[T(x, 24, GREEN, mono=True) for x in ("3", "2", "1")], buff=0.3)
        assert [x.split()[-1] for x in o[1:7]] == ["3", "2", "1"] * 2
        g = stack(a, b, buff=0.7, aligned_edge=LEFT)
        fit(row(g, p, buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(a))
        self.L(4, FadeIn(b))
        self.L(5, Create(h := hl(b.lines[1])))
        self.L(6, FadeIn(p))
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9)


class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("Our line, step by step")
        n = cells([1, 2, 3, 4, 5, 6], w=0.9, h=0.7, size=26)
        s = row(box("filter", 3.0, 1.1, YELLOW, size=26, sub="keep the even ones", subsize=16),
                box("map", 3.0, 1.1, PURPLE, size=26, sub="square them", subsize=16),
                box("take(2)", 3.0, 1.1, RED, size=26, sub="two are enough", subsize=16), buff=0.9)
        l = part("lazy.rs", ".filter(", ".map(", 8)
        c = rs(l, "lazy.rs", 20)
        fit(stack(n, s, c, buff=0.65))
        a = [arrow(s[i], s[i + 1], how="right") for i in (0, 1)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(n))
        self.L(2, FadeIn(s[0]))
        self.L(3, GrowArrow(a[0]), FadeIn(s[1]))
        self.L(4, GrowArrow(a[1]), FadeIn(s[2]))
        self.L(5, FadeIn(c))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("Nobody has ordered yet")
        o = cmd("./lazy")
        p = tm(o[:3], 23, SHORT)
        r = row(*[box(s, 2.8, 1.1, c, size=24, sub=u, subsize=16) for s, c, u in
                  (("filter", YELLOW, "ready"), ("map", PURPLE, "ready"), ("collect", GREEN, "the guest"))], buff=1.3)
        fit(stack(p, r, buff=0.9))
        a = [arrow(r[i + 1], r[i], GREEN, how="right") for i in (1, 0)]
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, show(p, 2))
        self.L(2)
        self.L(3, FadeIn(r[0]), FadeIn(r[1]))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(r[2]))
        self.L(8, [GrowArrow(a[0], run_time=0.8), GrowArrow(a[1], run_time=0.8)])


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("One at a time")
        o = cmd("./lazy")
        i = at(o, "filter 1")
        p = tm([o[0]] + o[i:at(o, "collected") + 1], 21, "bash  # shortened")
        n = cells([1, 2, 3, 4, 5, 6], w=0.8, h=0.65, size=24)
        f, m = box("filter", 3.0, 0.8, YELLOW, size=24), box("map", 3.0, 0.8, PURPLE, size=24)
        g = stack(n, f, m, T("4", 34, GREEN), buff=0.55)
        fit(row(p, g, buff=1.2))
        place = g[3].get_center()
        r1, r2 = T("4", 34, GREEN, weight="BOLD").move_to(place + LEFT * 0.6), T("16", 34, GREEN, weight="BOLD").move_to(place + RIGHT * 0.6)
        a = [arrow(n, f, how="down"), arrow(f, m, how="down")]
        k = lambda j: n[j][0].animate.set_stroke(RED).set_fill(RED, 0.25)
        ok = lambda j: n[j][0].animate.set_stroke(GREEN).set_fill(GREEN, 0.25)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(n), [FadeIn(f), FadeIn(m)])
        self.L(2, [GrowArrow(a[0], run_time=0.8), GrowArrow(a[1], run_time=0.8)])
        self.L(3, [show(p, 1), k(0)])
        self.L(4, [show(p, 2), ok(1)], [show(p, 3), FadeIn(r1)])
        self.L(5, [show(p, 4), k(2)], [show(p, 5, 7), ok(3), FadeIn(r2)])
        self.L(6, show(p, 7))
        self.L(7)
        self.L(8, VGroup(n[4], n[5]).animate.set_opacity(0.3))
        self.L(9)
        self.L(10)


class Endless(Sec):
    SID = "endless"

    def body(self):
        t = title("A list that never ends")
        c = rs(["(1u64..).map(|n| n * n).find(|sq| sq % 7 == 4)"], "lazy.rs", 24)
        n = cells(["1", "2", "3", "4", "5", "..."], w=1.1, h=0.8, size=26)
        q = row(chip("1 x 1 = 1", RED, 26), chip("2 x 2 = 4", GREEN, 26), buff=0.8)
        fit(stack(c, n, q, buff=0.75))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), FadeIn(n))
        self.L(2)
        self.L(3)
        self.L(4, Create(h := hl(c.lines[0][0:8])))
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7, [up(q[0]), n[0][0].animate.set_stroke(RED)], [up(q[1]), n[1][0].animate.set_stroke(GREEN)])
        self.L(8, VGroup(*n[2:]).animate.set_opacity(0.3))
        self.L(9)


class Trap(Sec):
    SID = "trap"

    def body(self):
        t = title("The order that never came")
        c = rs(['v.iter().map(|x| println!("never printed {x}"));'], "lazy.rs", 23)
        o = cmd("rustc -O --edition 2021 lazy.rs")
        p = tm([o[0], o[at(o, "warning: unused `Map`")], o[at(o, "= note: iterators are lazy")]], 21, SHORT)
        r = row(chip("do something: a loop", BLUE, 24), chip("make new values: map", GREEN, 24), buff=0.8)
        fit(stack(c, p, r, buff=0.65))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3)
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(p), show(p, 1))
        self.L(6, show(p, 2), Create(hl(p.lines[2])))
        self.L(7, up(r[0]))
        self.L(8, up(r[1]))


class Closure(Sec):
    SID = "closure"

    def body(self):
        t = title("A function with a backpack")
        c = rs(["let n = 10;", "let add = |x| x + n;"], "closures.rs", 28)
        f = box("|x| x + n", 4.0, 1.5, BLUE, size=28)
        b = box("backpack", 3.0, 1.5, YELLOW, size=22, sub="n = 10", subsize=26)
        r = row(f, b, buff=0.15)
        fit(stack(c, r, buff=0.9))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[1]), run_time=0.8))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(f))
        self.L(7)
        self.L(8, Transform(h, hl(c.lines[0], GREEN), run_time=0.8))
        self.L(9)
        self.L(10, FadeIn(b))
        self.L(11, Indicate(b, color=YELLOW))
        self.L(12)


class Backpack(Sec):
    SID = "backpack"

    def body(self):
        t = title("How heavy is the backpack?")
        o = cmd("./closures")
        ls = [o[0]] + [o[at(o, s)] for s in ("captures nothing", "borrows a String", "moves a String")]
        p = tm(ls, 24, SHORT)
        r = row(*[Rectangle(width=max(w, 0.05), height=0.7, color=c, fill_color=c, fill_opacity=0.4) for w, c in ((2.0, YELLOW), (6.0, GREEN))], buff=0.8)
        l1, l2 = T("borrowed", 20, YELLOW), T("moved", 20, GREEN)
        fit(stack(p, r, buff=1.0))
        l1.next_to(r[0], DOWN, buff=0.15)
        l2.next_to(r[1], DOWN, buff=0.15)
        n1, n2 = T("8", 26).move_to(r[0]), T("24", 26).move_to(r[1])
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1))
        self.L(3, show(p, 2), [FadeIn(r[0]), FadeIn(n1), FadeIn(l1)])
        self.L(4)
        self.L(5)
        self.L(6, show(p, 3), [FadeIn(r[1]), FadeIn(n2), FadeIn(l2)])
        self.L(7)
        self.L(8)
        self.L(9)


class Three(Sec):
    SID = "three"

    def body(self):
        t = title("Three ways to use it")
        g = VGroup()
        for n, d, k, c in (("Fn", "just look", "as often as you like", BLUE), ("FnMut", "change something", "total += x", YELLOW), ("FnOnce", "give it away", "only once", RED)):
            g.add(row(box(n, 2.8, 1.0, c, size=28), T(d, 26, FG), T(k, 24, DIM), buff=0.6))
        g.arrange(DOWN, buff=0.5)
        for r in g:
            r[0].set_x(-3.6)
            r[1].set_x(-1.6, LEFT)
            r[2].set_x(2.6, LEFT)
        g.set_y(0.2)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(g[0][1]))
        self.L(4, FadeIn(g[0][0], run_time=0.8))
        self.L(5, FadeIn(g[0][2]))
        self.L(6, FadeIn(g[1][1]), FadeIn(g[1][2]))
        self.L(7, FadeIn(g[1][0], run_time=0.8))
        self.L(8, FadeIn(g[2][1]))
        self.L(9, FadeIn(g[2][0], run_time=0.8))
        self.L(10)
        self.L(11, FadeIn(g[2][2]))
        self.L(12)


class Thread(Sec):
    SID = "thread"

    def body(self):
        t = title("Take it with you: move")
        c = rs(["let data = vec![1, 2, 3];", 'let h = thread::spawn(|| println!("{}", data.len()));'], "bad_thread.rs", 23)
        o = cmd("rustc --edition 2021 bad_thread.rs")
        e = o[at(o, "error[E0373]")]
        p = tm([o[0], e.split(", but")[0] + ", but it borrows `data` ..."], 20, SHORT)
        f = code(['let h = thread::spawn(move || println!("{}", data.len()));'], 23, head="the compiler's own suggestion", language="rust")
        assert any("spawn(move || println!" in x for x in o)
        fit(stack(c, p, f, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3, Transform(h, hl(c.lines[1])))
        self.L(4)
        self.L(5, FadeIn(p, run_time=0.8), show(p, 1))
        self.L(6, FadeOut(h))
        self.L(7, FadeIn(f))
        self.L(8)
        self.L(9)
        self.L(10)


class Question(Sec):
    SID = "question"

    def body(self):
        t = title("Which one is faster?")
        a = rs(["v.iter().filter(|x| *x % 2 == 0)", "    .map(|x| x.wrapping_mul(3))", "    .fold(0, u32::wrapping_add)"], "sums.rs", 21, " (line breaks added)")
        l = part("sums.rs", "let mut total", "total = total", 4) + ["    }", "}"]
        b = rs(l, "sums.rs", 21)
        fit(stack(a, b, buff=0.45, aligned_edge=LEFT))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3, FadeIn(b))
        self.L(4)
        self.L(5, Create(h := hl(a[1])))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9)


class Asm(Sec):
    SID = "asm"

    def body(self):
        t = title("Counting instructions")
        o = cmd("python3 asm.py sums.s stats")
        i, j, k = at(o, "sum_chain "), at(o, "sum_loop "), at(o, "same instruction")
        assert " 53 " in o[i] and " 53 " in o[j]
        r = row(box("the loop", 4.2, 1.8, BLUE, size=26, sub="53", subsize=48), box("the chain", 4.2, 1.8, GREEN, size=26, sub="53", subsize=48), buff=1.0)
        p = tm([o[0], o[k]], 20, SHORT)
        n = chip("zero cost", GREEN, 30)
        fit(stack(r, p, n, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, FadeIn(r[0]))
        self.L(2, FadeIn(r[1]))
        self.L(3, show(p, 1), Create(h := hl(p.lines[1], GREEN)))
        self.L(4, FadeOut(h))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(n))


class Time(Sec):
    SID = "time"

    def body(self):
        t = title("What the clock says")
        o, d = cmd("./bench"), cmd("./bench_debug")
        p, q = tm(o[:3], 22, "optimized  # shortened"), tm(d[:3], 22, "debug build  # shortened")
        n = chip("measure optimized builds only", RED, 26)
        fit(stack(p, q, n, buff=0.5))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3), Create(h := hl(VGroup(*p.lines[1:3]), GREEN)))
        self.L(2)
        self.L(3, FadeOut(h))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(q))
        self.L(7, show(q, 1), show(q, 2))
        self.L(8, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = rows((("an iterator answers one question: next", YELLOW), ("a chain is lazy: it waits for an order", BLUE),
                  ("items go through one at a time", PURPLE), ("a closure is a function with a backpack", GREEN),
                  ("optimized, the chain is as good as the loop", RED)))
        n = T("Next: rust 10, async", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7, up(n))
