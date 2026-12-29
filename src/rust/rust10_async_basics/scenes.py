"""rust10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, rustc 1.75); code panels are excerpts of the demo files."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, Dot, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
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


def events(prefix, nth=0):
    """[(ms, task, what)] from the output of ./two."""
    return [(int(m[1]), m[2], m[3]) for l in cmd(prefix, nth) if (m := re.match(r"\s*(\d+) ms  ([AB]): (.*)", l))]


def timeline(prefix, busy=False, scale=0.0165):
    """Two lanes, A and B: one bar per wait, drawn from the real output.
    Returns the group; .lane["A"] and .lane["B"] are the bars, .axis the rest."""
    ev = events(prefix)
    g = VGroup()
    g.lane = {"A": VGroup(), "B": VGroup()}
    g.axis = VGroup()
    for lane, (n, col) in enumerate((("A", BLUE), ("B", GREEN))):
        y = -lane * 0.85
        g.axis.add(T(n, 26, col, weight="BOLD").move_to([-0.5, y, 0]))
        e = [x for x in ev if x[1] == n]
        for (a, _, _), (b, _, _) in zip(e, e[1:]):
            c = RED if busy else col
            r = Rectangle(width=(b - a) * scale - 0.05, height=0.6, color=c, fill_color=c, fill_opacity=0.25, stroke_width=2)
            r.move_to([(a + b) / 2 * scale, y, 0])
            g.lane[n].add(VGroup(r, T("blocks" if busy else "waits", 18, FG).move_to(r)))
    g.axis.add(Line([0, -1.4, 0], [500 * scale + 0.2, -1.4, 0], color=DIM, stroke_width=3))
    for ms in range(0, 501, 100):
        g.axis.add(T(f"{ms}", 17, DIM).move_to([ms * scale, -1.65, 0]))
    g.axis.add(T("ms", 17, DIM).move_to([500 * scale + 0.6, -1.65, 0]))
    g.add(g.axis, g.lane["A"], g.lane["B"])
    return g


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  10", 20, BLUE, weight="BOLD")
        big = T("What async really does", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        dots = VGroup(*[Dot(radius=0.07, color=DIM) for _ in range(90)]).arrange_in_grid(rows=3, buff=0.2)
        n = chip("100,000 things, all waiting", YELLOW, 26)
        e = chip("today: we build the engine", GREEN, 26)
        fit(stack(kick, big, bar, dots, n, e, buff=0.42), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(dots), up(n)])
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, GrowFromEdge(bar, LEFT, run_time=0.8))
        self.L(5)
        self.L(6)
        self.L(7, up(e))
        self.L(8)


class Waiter(Sec):
    SID = "waiter"

    def body(self):
        t = title("One waiter, many tables")
        tb = VGroup(*[box(str(i + 1), 1.5, 0.9, BLUE, size=24) for i in range(10)]).arrange_in_grid(rows=2, buff=0.55)
        tb.move_to([0, 1.35, 0])
        many = VGroup(*[Dot(radius=0.13, color=DIM).next_to(b, DOWN, buff=0.1) for b in tb])
        w = Dot(radius=0.22, color=YELLOW).move_to([0, -0.75, 0])
        n = row(chip("the waiter: one thread", YELLOW, 24), chip("a table: a task", BLUE, 24), buff=0.8).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tb))
        self.L(2, FadeIn(many))
        self.L(3)
        self.L(4, FadeOut(many, run_time=0.5), FadeIn(w, run_time=0.5), w.animate.next_to(tb[7], DOWN, buff=0.08), w.animate.next_to(tb[9], DOWN, buff=0.08))
        self.L(5)
        self.L(6)
        self.L(7, up(n[0]))
        self.L(8, up(n[1]))
        self.L(9)
        self.L(10)


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("Calling it doesn't run it")
        c = rs(["async fn launch() -> usize {", '    println!("  launch: started");', "    ...", "}", "", "let mut fut = pin!(launch());"], "lazy.rs", 23, " (shortened)")
        f = box("a future", 4.4, 1.2, YELLOW, size=28, sub="sits there, and waits to be asked", subsize=17)
        fit(stack(c, f, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[5])))
        self.L(2, Transform(h, hl(c.lines[1], BLUE), run_time=0.8))
        self.L(3)
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(f[0]), FadeIn(f[1][0]))
        self.L(6)
        self.L(7, FadeIn(f[1][1]))
        self.L(8)


class PollScene(Sec):
    SID = "poll"

    def body(self):
        t = title("Are you done?")
        o = cmd("rustc -O --edition 2021 lazy.rs")
        p = tm(["$ ./lazy"] + o[2:], 21, SHORT)
        a = stack(box("Pending", 3.4, 1.1, YELLOW, size=28, sub="not yet", subsize=18), box("Ready(7)", 3.4, 1.1, GREEN, size=28, sub="here's your result", subsize=18), buff=0.6)
        fit(row(p, a, buff=1.2))
        i1, i2, i3 = (at(o, f"poll number {k}") - 1 for k in (1, 2, 3))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(a[0]))
        self.L(5, FadeIn(a[1]))
        self.L(6, FadeIn(p))
        self.L(7, show(p, i1, i1 + 2))
        self.L(8, show(p, i1 + 2), Indicate(a[0], color=YELLOW, run_time=0.7))
        self.L(9, show(p, i2, i2 + 2))
        self.L(10, show(p, i3, i3 + 2))
        self.L(11, show(p, i3 + 2), Indicate(a[1], color=GREEN, run_time=0.7))
        self.L(12)


class Pause(Sec):
    SID = "pause"

    def body(self):
        t = title("A bookmark in a function")
        l = ["async fn launch() -> usize {", '    println!("  launch: started");', "    let word = Countdown(2).await;", '    println!("  launch: got {word:?}");', "    word.len()", "}"]
        assert part("lazy.rs", "async fn launch", "word.len()") == l[:5]
        c = rs(l, "lazy.rs", 23)
        f = box("the future", 6.0, 1.2, YELLOW, size=26, sub="where we stopped, and what we still need", subsize=18)
        fit(stack(c, f, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1], BLUE)))
        self.L(2)
        self.L(3)
        self.L(4, Transform(h, hl(c.lines[2])))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(f[0]), FadeIn(f[1][0], run_time=0.5))
        self.L(9, FadeIn(f[1][1]))
        self.L(10)
        self.L(11)


class Bell(Sec):
    SID = "bell"

    def body(self):
        t = title("Every table gets a bell")
        tb = row(*[box(f"table {i}", 2.4, 1.1, BLUE, size=24) for i in (1, 2, 3, 4)], buff=0.6).move_to([0, 1.1, 0])
        w = Dot(radius=0.22, color=YELLOW).move_to([tb[0].get_x(), 0.2, 0])
        bells = VGroup(*[Circle(radius=0.16, color=YELLOW, fill_color=YELLOW, fill_opacity=0.8).move_to(b.get_corner(UP + RIGHT)) for b in tb])
        a = chip("not yet, but I'll ring when I need you", GREEN, 26).move_to([0, -0.95, 0])
        b = chip("the bell = a waker", YELLOW, 26).move_to([0, -1.9, 0])
        step = lambda i: w.animate(run_time=0.6).set_x(tb[i].get_x())
        self.add(t)
        self.L(0, FadeIn(tb), FadeIn(w, run_time=0.7))
        self.L(1, step(1), step(2), step(3))
        self.L(2, step(2), step(1), step(0))
        self.L(3)
        self.L(4, FadeIn(bells))
        self.L(5)
        self.L(6)
        self.L(7, up(a))
        self.L(8, up(b))
        self.L(9, w.animate.set_opacity(0.35))


class Ring(Sec):
    SID = "ring"

    def body(self):
        t = title("The bell, in code")
        l = part("mini.rs", "impl Wake for TaskWaker", "self.ready") + ["    }", "}"]
        c = rs(l, "mini.rs", 23)
        q = row(*[box(s, 1.2, 1.0, BLUE, size=28) for s in ("4", "1")], buff=0.15)
        nw = box("2", 1.2, 1.0, YELLOW, size=28)
        lab = T("needs attention:", 24, DIM)
        g = row(lab, q, buff=0.4)
        fit(stack(c, g, buff=0.9))
        nw.next_to(q, RIGHT, buff=0.15)
        n0 = nw.copy().shift(RIGHT * 2.5)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g))
        self.L(3, FadeIn(c))
        self.L(4, Create(h := hl(c.lines[2])), FadeIn(n0, run_time=0.4), n0.animate.move_to(nw))
        self.L(5)
        self.L(6)
        self.L(7)


class ExecutorScene(Sec):
    SID = "executor"

    def body(self):
        t = title("The waiter is a loop")
        l = ["loop {", "    let id = next_ready_task();", "    let state = tasks[id].poll(&waker);",
             "    if state.is_ready() {", "        tasks.remove(id);", "    }", "}"]
        c = code(l, 25, head="the idea of demo/mini.rs (simplified)", language="rust")
        n = chip("Rust brings no executor: choose one, or write one", BLUE, 24)
        fit(stack(c, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[1])))
        self.L(4, Transform(h, hl(c.lines[2], BLUE)))
        self.L(5, Transform(h, hl(VGroup(*c.lines[3:6]), GREEN)))
        self.L(6)
        self.L(7, FadeOut(h, run_time=0.6))
        self.L(8)
        self.L(9)
        self.L(10, up(n))
        self.L(11)
        self.L(12)


class TimerScene(Sec):
    SID = "timer"

    def body(self):
        t = title("An alarm clock")
        l = ["if Instant::now() >= self.0 {", "    return Poll::Ready(());", "}", "// put the bell on the alarm clock", "TIMERS.insert(self.0, cx.waker().clone());", "Poll::Pending"]
        c = code(l, 23, head="demo/mini.rs, poll of Sleep (simplified)", language="rust")
        r = row(box("list empty", 3.0, 0.9, DIM, size=22), box("sleep", 3.0, 0.9, BLUE, size=22), box("alarm: ring", 3.0, 0.9, YELLOW, size=22), buff=1.0)
        fit(stack(c, r, buff=0.8))
        a = [arrow(r[i], r[i + 1], how="right") for i in (0, 1)]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c), Create(h := hl(c.lines[0], BLUE)))
        self.L(4, Transform(h, hl(c.lines[1], GREEN)))
        self.L(5, Transform(h, hl(VGroup(*c.lines[4:6]))))
        self.L(6, FadeOut(h), FadeIn(r[0]))
        self.L(7, GrowArrow(a[0]), FadeIn(r[1]))
        self.L(8, GrowArrow(a[1]), FadeIn(r[2]))
        self.L(9)
        self.L(10)


class Two(Sec):
    SID = "two"

    def body(self):
        t = title("Two tasks, one thread")
        tl = timeline("rustc -O --edition 2021 two.rs")
        o = cmd("rustc -O --edition 2021 two.rs")
        p = tm(["$ ./two", o[-1]], 24, SHORT)
        fit(stack(tl, p, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(tl.axis))
        self.L(1, GrowFromEdge(tl.lane["A"], LEFT))
        self.L(2, GrowFromEdge(tl.lane["B"], LEFT))
        self.L(3)
        self.L(4, Indicate(VGroup(tl.lane["A"][0], tl.lane["B"][0]), color=FG, scale_factor=1.05))
        self.L(5, FadeIn(p), show(p, 1))
        self.L(6)
        self.L(7)
        self.L(8, Create(hl(p.lines[1], GREEN)))
        self.L(9)


class Slow(Sec):
    SID = "slow"

    def body(self):
        t = title("The first moments, slowly")
        a = box("A", 2.4, 1.1, BLUE, size=30).move_to([-3.6, 1.35, 0])
        b = box("B", 2.4, 1.1, GREEN, size=30).move_to([3.6, 1.35, 0])
        w = VGroup(Circle(radius=0.42, color=YELLOW, fill_color=YELLOW, fill_opacity=0.25), T("waiter", 18, YELLOW))
        w[1].next_to(w[0], DOWN, buff=0.1)
        w.move_to([0, 1.2, 0])
        home = w.get_center()
        ll = T("the list:", 24, DIM).move_to([-4.4, -1.6, 0])
        slots = [[-2.9, -1.6, 0], [-1.9, -1.6, 0]]
        na, nb = box("A", 0.85, 0.8, BLUE, size=24).move_to(slots[0]), box("B", 0.85, 0.8, GREEN, size=24).move_to(slots[1])
        al = [chip(s, YELLOW, 20).next_to(m, DOWN, buff=0.25) for s, m in (("alarm at 100", a), ("alarm at 150", b))]
        a2 = chip("alarm at 200", YELLOW, 20).move_to(al[0])
        zz = T("asleep", 26, DIM).move_to([2.2, -1.6, 0])
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b), FadeIn(w, run_time=0.7))
        self.L(1, FadeIn(ll), [FadeIn(na), FadeIn(nb)])
        self.L(2, [w.animate.move_to([-1.55, home[1], 0]), FadeOut(na)], up(al[0]))
        self.L(3, [w.animate.move_to([1.55, home[1], 0]), FadeOut(nb)], up(al[1]))
        self.L(4)
        self.L(5, [w.animate(run_time=0.9).move_to(home), FadeIn(zz, run_time=0.9)])
        self.L(6, Indicate(al[0], color=RED))
        na2 = box("A", 0.85, 0.8, BLUE, size=24).move_to(slots[0])
        self.L(7, [FadeOut(al[0]), FadeIn(na2)])
        self.L(8, [FadeOut(zz), FadeOut(na2), w.animate.move_to([-1.55, home[1], 0])])
        self.L(9, up(a2))
        self.L(10, [w.animate(run_time=0.9).move_to([1.55, home[1], 0]), Indicate(al[1], color=RED, run_time=0.9)])
        self.L(11)


class Seq(Sec):
    SID = "seq"

    def body(self):
        t = title("Mistake one: one after the other")
        c = rs(['work("A", 100, t0).await;', 'work("B", 150, t0).await;'], "two.rs", 24)
        tl = timeline("./two seq")
        fit(stack(c, tl, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0], BLUE), run_time=0.8))
        self.L(3, Transform(h, hl(c.lines[1], GREEN), run_time=0.8))
        self.L(4)
        self.L(5, [FadeOut(h), FadeIn(tl)])
        self.L(6)
        self.L(7, Indicate(tl.lane["B"], color=FG, scale_factor=1.05))
        self.L(8)
        self.L(9)


class Block(Sec):
    SID = "block"

    def body(self):
        t = title("Mistake two: holding the waiter")
        c = rs(["std::thread::sleep(Duration::from_millis(ms));  // no .await"], "two.rs", 22, " (shortened)")
        tl = timeline("./two block", busy=True)
        n = chip("never block the thread", RED, 26)
        fit(stack(c, tl, n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := hl(c.lines[0], RED)))
        self.L(3, [FadeOut(h), FadeIn(tl)])
        self.L(4, Indicate(tl.lane["A"], color=FG, scale_factor=1.05))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10, up(n))


class Stuck(Sec):
    SID = "stuck"

    def body(self):
        t = title("The bell that never rings")
        o = cmd("./two stuck")
        p = tm(o, 24)
        n = chip("who is going to ring the bell?", YELLOW, 28)
        fit(stack(p, n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1, 4))
        self.L(3)
        self.L(4, show(p, 4), Create(hl(p.lines[4], RED), run_time=0.8))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Many(Sec):
    SID = "many"

    def body(self):
        t = title("A hundred thousand tables")
        o = cmd("./many tasks 100000")
        assert "1.11 s, 1 thread(s)" in o[1] and "peak 21956 kB" in o[1]
        p = tm(o, 20)
        r = row(box("time", 3.4, 1.4, BLUE, size=20, sub="1.1 s", subsize=34), box("threads", 3.4, 1.4, GREEN, size=20, sub="1", subsize=34),
                box("memory", 3.4, 1.4, PURPLE, size=20, sub="22 MB", subsize=34), buff=0.6)
        n = chip("a few hundred? threads are fine", YELLOW, 26)
        fit(stack(p, r, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(p))
        self.L(4, show(p, 1), FadeIn(r[0]))
        self.L(5, FadeIn(r[1]))
        self.L(6)
        self.L(7, FadeIn(r[2]))
        self.L(8)
        self.L(9)
        self.L(10, up(n))
        self.L(11)


class Real(Sec):
    SID = "real"

    def body(self):
        t = title("The same thing, but bigger")
        a = box("our mini.rs", 4.0, 1.0, YELLOW, size=26, sub="one waiter", subsize=17)
        b = box("Tokio", 4.0, 1.0, PURPLE, size=26, sub="many waiters, networks, files", subsize=17)
        k = stack(*[chip(s, c, 26) for s, c in (("a list of tasks", BLUE), ("bells", YELLOW), ("a place to sleep", GREEN))], buff=0.3)
        fit(stack(row(a, b, buff=1.6), k, buff=0.8))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(b[0]), FadeIn(b[1][0], run_time=0.5))
        self.L(4, FadeIn(b[1][1]))
        self.L(5)
        self.L(6, up(k[0]))
        self.L(7, up(k[1], run_time=0.8))
        self.L(8, up(k[2]))
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.7, c, size=23) for s, c in (
            ("async is for waiting: one waiter, many tables", YELLOW),
            ("a future does nothing until somebody asks", BLUE),
            ("it says ready, or pending", GREEN),
            ("pending is a promise to ring the bell", PURPLE),
            ("await in a row runs in a row", DIM),
            ("never block the thread", RED))], buff=0.16)
        n = T("Next: rust 11, lifetimes in real code", 22, DIM)
        fit(stack(g, n, buff=0.3))
        self.add(t)
        self.L(0)
        for i in range(6):
            self.L(i + 1, up(g[i]))
        self.L(7)
        self.L(8, up(n))
