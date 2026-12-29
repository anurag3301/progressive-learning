"""rust07 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, g++ 13.3, rustc 1.75); code panels are excerpts of the demo files."""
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
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  07", 20, BLUE, weight="BOLD")
        big = T("Threads without fear", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, n, b = box("thread 1", 3.0, 1.0, BLUE), box("one number", 3.0, 1.0, YELLOW), box("thread 2", 3.0, 1.0, GREEN)
        r = row(a, n, b, buff=1.3)
        q = row(chip("C++: compiles", RED, 24), chip("Rust: refused", GREEN, 24), buff=0.8)
        fit(stack(kick, big, bar, r, q, buff=0.5), top=3.3)
        x, y = arrow(a, n, how="right"), arrow(b, n, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, GrowFromEdge(bar, LEFT))
        self.L(2, FadeIn(n))
        self.L(3)
        self.L(4, [FadeIn(a), FadeIn(b)], [GrowArrow(x), GrowArrow(y)])
        self.L(5, up(q[0]))
        self.L(6)
        self.L(7, up(q[1]))


class Cpp(Sec):
    SID = "cpp"

    def body(self):
        t = title("Two threads, one counter")
        l = part("racy.cpp", "long counter", "std::thread a", 4)
        l = [x.split("  //")[0].rstrip() for x in l]
        c = code(l, 22, head="demo/racy.cpp (excerpt)")
        o = cmd("./racy; ./racy; ./racy")
        p = tm(o, 21, "bash  (small VPS: Ubuntu 24.04, g++ 13.3 -O0)")
        fit(stack(c, p, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(1, Transform(h, hl(VGroup(*c.lines[1:4]))))
        self.L(2, Transform(h, hl(c.lines[at(l, "std::thread")])))
        self.L(3, FadeOut(h))
        self.L(4)
        self.L(5, FadeIn(p), show(p, 1))
        self.L(6, show(p, 2), show(p, 3))
        self.L(7, Create(hl(VGroup(*p.lines[1:4]), RED)))
        self.L(8)


class Lost(Sec):
    SID = "lost"

    def body(self):
        t = title("Two people at a whiteboard")
        a = box("Anna", 2.8, 1.5, BLUE, size=26, sub=" ", subsize=30)
        w = box("whiteboard", 3.4, 1.9, YELLOW, size=24, sub=" ", subsize=44)
        b = box("Ben", 2.8, 1.5, GREEN, size=26, sub=" ", subsize=30)
        r = row(a, w, b, buff=1.7)
        s = row(chip("read", BLUE, 24), chip("add one", YELLOW, 24), chip("write", GREEN, 24), buff=0.9)
        fit(stack(r, s, buff=1.0))
        for x in (a, w, b):
            x[1][0].move_to([x.get_x(), x.get_top()[1] - 0.4, 0])
            x[1].remove(x[1][1])

        def val(m, v, c, sz=36):
            return T(str(v), sz, c, weight="BOLD").move_to([m.get_x(), m.get_y() - 0.27, 0])
        v0, v1, v2 = val(w, 10, FG, 48), val(w, 11, BLUE, 48), val(w, 11, GREEN, 48)
        a0, b0, a1, b1 = val(a, 10, BLUE), val(b, 10, GREEN), val(a, 11, BLUE), val(b, 11, GREEN)
        ar = [arrow(s[i], s[i + 1], how="right") for i in (0, 1)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(w), FadeIn(v0))
        self.L(2, FadeIn(a), FadeIn(a0))
        self.L(3, FadeIn(b), FadeIn(b0))
        self.L(4, [FadeOut(a0), FadeIn(a1), FadeOut(v0), FadeIn(v1)], [FadeOut(b0), FadeIn(b1), FadeOut(v1), FadeIn(v2)])
        self.L(5)
        self.L(6)
        self.L(7, [FadeIn(s), GrowArrow(ar[0]), GrowArrow(ar[1])])
        self.L(8)
        self.L(9)


class Hidden(Sec):
    SID = "hidden"

    def body(self):
        t = title("The bug goes into hiding")
        o = cmd("./racy2; ./racy2; ./racy2")
        env = "bash  (small VPS: Ubuntu 24.04, g++ 13.3 -O2)"
        p = tm(o, 22, env)
        q = code(["addq    $1000000, (%rax)"], 24, head="the loop, in the machine code", language="gas")
        n = chip("almost never isn't never", RED, 26)
        fit(stack(p, q, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1, 4), Create(h := hl(VGroup(*p.lines[1:4]), GREEN)))
        self.L(3)
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(q))
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class Detective(Sec):
    SID = "detective"

    def body(self):
        t = title("A detective for data races")
        o = cmd("setarch -R")
        r, w = at(o, "Read of size"), at(o, "Previous write")
        frame = "    #0 operator() .../racy.cpp:10 ..."
        assert all("racy.cpp:10" in o[k + 1] for k in (r, w))
        p = tm([o[0], o[at(o, "WARNING")], o[r], frame, o[w], frame], 21,
               "bash  (small VPS, g++ 13.3 -fsanitize=thread)  # shortened")
        a = chip("finds the race while the program runs", YELLOW, 24)
        b = chip("only if the race happens in that run", RED, 24)
        fit(stack(p, a, b, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, up(a))
        self.L(3, show(p, 1))
        self.L(4, show(p, 2, 6))
        self.L(5, Create(hl(p.lines[3])), Create(hl(p.lines[5])))
        self.L(6)
        self.L(7, up(b))
        self.L(8)


class RustTry(Sec):
    SID = "rust_try"

    def body(self):
        t = title("The same program in Rust")
        l = part("racy.rs", "let mut counter", "});", 4)
        c = rs(l + ["let b = thread::spawn(|| { /* the same */ });"], "racy.rs", 21, " (shortened)")
        o = cmd("rustc --edition 2021 racy.rs")
        p = tm([o[0], o[at(o, "error[E0499]")], o[at(o, "aborting")]], 18, SHORT)
        fit(stack(c, p, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, FadeOut(h))
        self.L(3, FadeIn(p))
        self.L(4, show(p, 2))
        self.L(5)
        self.L(6)
        self.L(7, show(p, 1), Create(hl(p.lines[1], RED)))
        self.L(8)


class OldRule(Sec):
    SID = "old_rule"

    def body(self):
        t = title("One pen")
        a, b = box("many may read", 4.4, 1.2, BLUE, size=26), box("one may write, alone", 4.4, 1.2, GREEN, size=26)
        r = row(a, b, buff=1.2)
        an, w, be = box("Anna", 2.4, 1.0, BLUE), box("whiteboard", 3.0, 1.2, YELLOW), box("Ben", 2.4, 1.0, GREEN)
        r2 = row(an, w, be, buff=1.6)
        fit(stack(r, r2, buff=1.3))
        pen = chip("pen", RED, 20).next_to(an, UP, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a), FadeIn(b))
        self.L(3, FadeIn(w), FadeIn(pen))
        self.L(4, FadeIn(an))
        self.L(5, FadeIn(be))
        self.L(6)
        self.L(7, Indicate(b, color=GREEN))
        self.L(8)
        self.L(9)


class Trick(Sec):
    SID = "trick"

    def body(self):
        t = title("Trying to trick the compiler")
        c = rs(["let counter = Cell::new(0u64);", "// in both threads:", "counter.set(counter.get() + 1);"], "cell.rs", 24, " (shortened)")
        o = cmd("rustc --edition 2021 cell.rs")
        p = tm([o[0], o[1], o[at(o, "= help")]], 20, SHORT)
        fit(stack(c, p, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4, FadeOut(h), FadeIn(p))
        self.L(5)
        self.L(6, show(p, 1), Create(h2 := hl(p.lines[1], RED)))
        self.L(7, show(p, 2), Transform(h2, hl(p.lines[2], YELLOW)))
        self.L(8)


class Labels(Sec):
    SID = "labels"

    def body(self):
        t = title("Two invisible stickers")
        k = box("a type", 3.4, 1.5, YELLOW, size=28)
        a = box("Send", 4.8, 1.3, GREEN, size=30, sub="may be handed to another thread", subsize=18)
        b = box("Sync", 4.8, 1.3, BLUE, size=30, sub="may be shared between threads", subsize=18)
        fit(stack(k, row(a, b, buff=1.0), buff=1.0))
        x = [arrow(k, m, how="down") for m in (a, b)]
        self.add(t)
        self.L(0, FadeIn(k))
        self.L(1)
        self.L(2, GrowArrow(x[0]), FadeIn(a))
        self.L(3)
        self.L(4, GrowArrow(x[1]), FadeIn(b))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, Indicate(k, color=YELLOW))
        self.L(9)


class Who(Sec):
    SID = "who"

    def body(self):
        t = title("Who has which sticker?")
        xs = (-3.6, 0.8, 4.0)
        ys = (0.95, 0.0, -0.95, -1.9)
        head = [T(s, 24, c, weight="BOLD").move_to([x, 1.85, 0]) for s, x, c in (("Send", xs[1], GREEN), ("Sync", xs[2], BLUE))]
        data = (("a number", 1, 1), ("Cell", 1, 0), ("Rc", 0, 0), ("Arc of a number", 1, 1))
        rw = []
        for (s, p, q), y in zip(data, ys):
            g = VGroup(box(s, 4.4, 0.75, YELLOW, size=22).move_to([xs[0], y, 0]))
            for v, x in ((p, xs[1]), (q, xs[2])):
                g.add(T("yes" if v else "no", 26, GREEN if v else RED, weight="BOLD").move_to([x, y, 0]))
            rw.append(g)
        self.add(t)
        self.L(0, [FadeIn(h) for h in head])
        self.L(1, FadeIn(rw[0]))
        self.L(2, FadeIn(rw[1]))
        self.L(3)
        self.L(4, FadeIn(rw[2]))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(rw[3]))


class MutexScene(Sec):
    SID = "mutex"

    def body(self):
        t = title("The money is in the safe")
        safe = box("Mutex", 4.0, 2.1, GREEN, size=26, sub=" ", subsize=50)
        cn = chip("counter", YELLOW, 24)
        cpp = row(box("lock", 1.9, 1.0, DIM), box("counter", 2.4, 1.0, YELLOW), buff=0.4)
        l1, l2 = T("Rust: the lock is around the data", 21, GREEN), T("C++: the lock is next to the data", 21, DIM)
        r = row(stack(safe, l1, buff=0.3), stack(cpp, l2, buff=0.5), buff=1.7)
        fit(r)
        safe[1][0].move_to([safe.get_x(), safe.get_top()[1] - 0.45, 0])
        safe[1].remove(safe[1][1])
        cn.move_to([safe.get_x(), safe.get_y() - 0.3, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(safe))
        self.L(2, FadeIn(cn), FadeIn(l1))
        self.L(3, safe[0].animate.set_stroke(YELLOW))
        self.L(4)
        self.L(5, FadeIn(cpp), FadeIn(l2))
        self.L(6)
        self.L(7)
        self.L(8, safe[0].animate.set_stroke(GREEN))
        self.L(9)


class MutexRun(Sec):
    SID = "mutex_run"

    def body(self):
        t = title("The counter, done properly")
        c = rs(["let counter = Arc::new(Mutex::new(0u64));", "// for each thread:", "let c = Arc::clone(&counter);",
                "thread::spawn(move || {", "    for _ in 0..n {", "        *c.lock().unwrap() += 1;", "    }", "});"],
               "fixed.rs", 22, " (shortened)")
        o = cmd("./fixed")
        p = tm(o[:2], 22, SHORT)
        fit(stack(c, p, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[2], BLUE)))
        self.L(4, Transform(h, hl(c.lines[5], GREEN)))
        self.L(5, FadeOut(h), FadeIn(p))
        self.L(6, show(p, 1), Create(hl(p.lines[1], GREEN)))
        self.L(7)
        self.L(8)


class Atomic(Sec):
    SID = "atomic"

    def body(self):
        t = title("Three steps, glued into one")
        s = row(*[box(x, 2.6, 1.0, c, size=26) for x, c in (("read", BLUE), ("add one", YELLOW), ("write", GREEN))], buff=0.9)
        c = rs(["counter.fetch_add(1, Ordering::Relaxed);"], "fixed.rs", 24)
        o = cmd("./fixed")
        p = tm([o[0], o[2]], 22, SHORT)
        fit(stack(s, c, p, buff=0.55))
        g = s.copy().arrange(RIGHT, buff=0).move_to(s)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(s))
        self.L(3, Transform(s, g))
        self.L(4)
        self.L(5, FadeIn(c))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(p), show(p, 1))


class Channel(Sec):
    SID = "channel"

    def body(self):
        t = title("Share nothing, send a note")
        a, b = box("Anna", 3.0, 1.1, BLUE, size=26, sub="counts alone", subsize=17), box("Ben", 3.0, 1.1, GREEN, size=26, sub="counts alone", subsize=17)
        m = box("main thread", 3.4, 1.3, YELLOW, size=26, sub="adds up the notes", subsize=17)
        d = row(stack(a, b, buff=0.6), m, buff=4.0)
        o = cmd("./fixed")
        p = tm([o[0], o[3]], 22, SHORT)
        fit(stack(d, p, buff=0.55))
        x = [arrow(k, m, c, how="right") for k, c in ((a, BLUE), (b, GREEN))]
        n = [chip("1,000,000", c, 19).next_to(k, RIGHT, buff=0.3) for k, c in ((a, BLUE), (b, GREEN))]
        lab = T("channel", 24, FG).next_to(m, UP, buff=0.3)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a), FadeIn(b))
        self.L(3)
        self.L(4, [FadeIn(k) for k in n])
        self.L(5, FadeIn(m), [GrowArrow(k) for k in x])
        self.L(6, FadeIn(lab))
        self.L(7, [n[0].animate.move_to(m).set_opacity(0), n[1].animate.move_to(m).set_opacity(0)])
        self.L(8)
        self.L(9, FadeIn(p), show(p, 1))


class Times(Sec):
    SID = "times"

    def body(self):
        t = title("How long does each one take?")
        g = VGroup()
        for i, (name, v, c) in enumerate((("mutex", 80.53, RED), ("atomic", 26.03, YELLOW), ("channel", 6.71, GREEN))):
            r = Rectangle(width=v * 0.09, height=0.65, color=c, fill_color=c, fill_opacity=0.45, stroke_width=0)
            r.move_to([0, -0.95 * i, 0]).align_to([-3.2, 0, 0], LEFT)
            g.add(VGroup(T(name, 26, c).next_to(r, LEFT, buff=0.3), r, T(f"{v:.1f} ms", 24, FG).next_to(r, RIGHT, buff=0.3)))
        lab = T("first run of ./fixed: 2 threads, 1,000,000 each, small VPS", 18, DIM)
        n = chip("share as little as you can", GREEN, 28)
        fit(stack(g, lab, n, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(lab))
        for i in range(3):
            self.L(i + 2, [FadeIn(g[i][0]), GrowFromEdge(g[i][1], LEFT)], FadeIn(g[i][2], run_time=0.6))
        self.L(5)
        self.L(6, Indicate(g[0], color=RED))
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Limits(Sec):
    SID = "limits"

    def body(self):
        t = title("What Rust doesn't catch")
        a, b = box("Anna", 3.2, 1.2, BLUE, size=26, sub="holds key 1", subsize=18), box("Ben", 3.2, 1.2, GREEN, size=26, sub="holds key 2", subsize=18)
        r = row(a, b, buff=3.6)
        s = row(chip("deadlock: still possible", RED, 22), chip("wrong logic: still possible", RED, 22), buff=0.6)
        n = chip("data race in safe Rust: gone", GREEN, 26)
        fit(stack(r, s, n, buff=0.7))
        x = arrow(a, b, BLUE, how="right").shift(UP * 0.28)
        y = arrow(b, a, GREEN, how="right").shift(DOWN * 0.28)
        lx, ly = T("wants key 2", 18, BLUE).next_to(x, UP, buff=0.08), T("wants key 1", 18, GREEN).next_to(y, DOWN, buff=0.08)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a), FadeIn(b))
        self.L(3, [GrowArrow(x), FadeIn(lx)], [GrowArrow(y), FadeIn(ly)])
        self.L(4, up(s[0]))
        self.L(5, up(s[1]))
        self.L(6, up(n))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = rows((("C++ compiles a data race", RED), ("Rust refuses it: only one writer", GREEN),
                  ("Send: hand it over.  Sync: share it.", BLUE), ("mutex, atomic, or channel", YELLOW),
                  ("share as little as you can", PURPLE)))
        n = T("Next: rust 08, unsafe code", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7, up(n))
