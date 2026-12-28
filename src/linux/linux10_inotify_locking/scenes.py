"""linux10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3); code panels are excerpts read from the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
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


def section(name):
    """All lines of one '--- name' section of demo/out.txt."""
    i = OUT.index("--- " + name) + 1
    j = next((k for k in range(i, len(OUT)) if OUT[k].startswith("--- ")), len(OUT))
    res = OUT[i:j]
    while res[-1].strip() == "":
        res.pop()
    return res


def part(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def c_(lines, name, size=22, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}", language="c")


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


def slot(mob, val, color=FG, size=34):
    """A value drawn at the place of an (invisible) placeholder."""
    return T(str(val), size, color, weight="BOLD").move_to(mob)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  10", 20, BLUE, weight="BOLD")
        big = T("Sharing a file safely", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, f, b = box("program A", 3.0, 1.0, BLUE), box("one file", 3.0, 1.0, YELLOW), box("program B", 3.0, 1.0, GREEN)
        r = row(a, f, b, buff=1.3)
        tp = row(chip("file locks", GREEN, 24), chip("inotify", PURPLE, 24), buff=0.6)
        fit(stack(kick, big, bar, r, tp, buff=0.5), top=3.3)
        a1, a2 = arrow(a, f, how="right"), arrow(b, f, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(r), GrowArrow(a1), GrowArrow(a2)])
        self.L(1, f[0].animate.set_stroke(RED))
        self.L(2)
        self.L(3)
        self.L(4, GrowFromEdge(bar, LEFT), up(tp[0]))
        self.L(5, Indicate(tp[0], color=RED))
        self.L(6, up(tp[1]))


class Notebook(Sec):
    SID = "notebook"

    def body(self):
        t = title("A notebook on the kitchen table")
        you = box("you", 2.8, 1.5, BLUE, size=26, sub=" ", subsize=30)
        nb = box("notebook", 3.4, 1.9, YELLOW, size=24, sub=" ", subsize=44)
        fr = box("your friend", 2.8, 1.5, GREEN, size=26, sub=" ", subsize=30)
        r = row(you, nb, fr, buff=1.7)
        n = chip("two eggs went in, one was counted", RED, 26)
        fit(stack(r, n, buff=1.0))

        def val(b, v, c, dy=-0.28, s=36):
            return T(str(v), s, c, weight="BOLD").move_to([b.get_x(), b.get_y() + dy, 0])

        for b in (you, nb, fr):
            b[1][0].move_to([b.get_x(), b.get_top()[1] - 0.4, 0])
            b[1].remove(b[1][1])
        v = val(nb, 10, FG, -0.25, 48)
        y1, f1 = val(you, 10, BLUE), val(fr, 10, GREEN)
        y2, f2 = val(you, 11, BLUE), val(fr, 11, GREEN)
        v1, v2 = val(nb, 11, BLUE, -0.25, 48), val(nb, 11, GREEN, -0.25, 48)
        self.add(t)
        self.L(0, FadeIn(nb))
        self.L(1, FadeIn(v))
        self.L(2, FadeIn(you), FadeIn(y1))
        self.L(3, FadeIn(fr), FadeIn(f1))
        self.L(4)
        self.L(5, [FadeOut(y1), FadeIn(y2)], [FadeOut(v), FadeIn(v1)])
        self.L(6, [FadeOut(f1), FadeIn(f2), FadeOut(v1), FadeIn(v2)])
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("Add one to a number in a file")
        l = part("counter.c", "pread(fd", "pwrite(fd", 8)
        c = c_(l, "counter.c", 23)
        s = row(*[chip(x, col, 26) for x, col in (("read", BLUE), ("add one", YELLOW), ("write", GREEN))], buff=1.0)
        fit(stack(c, s, buff=0.9))
        a = VGroup(arrow(s[0], s[1], how="right"), arrow(s[1], s[2], how="right"))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0], BLUE)), up(s[0]))
        self.L(3, Transform(h, hl(c.lines[1])), up(s[1]))
        self.L(4, Transform(h, hl(c.lines[3], GREEN)), up(s[2]))
        self.L(5, FadeOut(h), [GrowArrow(a[0]), GrowArrow(a[1])])
        self.L(6)
        self.L(7)


class Lost(Sec):
    SID = "lost"

    def body(self):
        t = title("Two programs, 100,000 times each")
        l = cmd("echo 00000000") + cmd("./counter count 100000 &") + cmd("cat count")
        p = tm(l, 23)
        full = Rectangle(width=10.0, height=0.6, color=DIM, stroke_width=2)
        got = Rectangle(width=10.0 * 140320 / 200000, height=0.6, color=BLUE, fill_color=BLUE, fill_opacity=0.5, stroke_width=0)
        bars = VGroup(full, got)
        got.align_to(full, LEFT)
        e = T("expected: 200,000", 22, DIM)
        g = stack(p, e, bars, buff=0.4)
        fit(g)
        g1 = T("counted", 20, FG).move_to(got)
        lost = T("lost", 22, RED).move_to([(got.get_right()[0] + full.get_right()[0]) / 2, full.get_y(), 0])
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, up(e), Create(full))
        self.L(2, show(p, 2, 4), [GrowFromEdge(got, LEFT), FadeIn(g1)])
        self.L(3)
        self.L(4, FadeIn(lost))
        self.L(5)
        self.L(6, Indicate(p.lines[1], color=YELLOW))
        self.L(7, Create(h := hl(p.lines[3], RED)))
        self.L(8, FadeOut(h))


class Race(Sec):
    SID = "race"

    def body(self):
        t = title("One lost addition")
        x = {"A": -4.0, "f": 0.0, "B": 4.0}
        ha = box("program A", 2.8, 0.7, BLUE, size=22).move_to([x["A"], 2.05, 0])
        hf = box("file", 2.0, 0.7, YELLOW, size=22).move_to([0, 2.05, 0])
        hb = box("program B", 2.8, 0.7, GREEN, size=22).move_to([x["B"], 2.05, 0])
        ys = [1.2, 0.45, -0.3, -1.05]
        ev = [("A", "read 10", BLUE, "10"), ("B", "read 10", GREEN, "10"), ("A", "write 11", BLUE, "11"), ("B", "write 11", GREEN, "11")]
        w, v, ar = [], [], []
        for (who, s, c, val), y in zip(ev, ys):
            m = chip(s, c, 21).move_to([x[who], y, 0])
            n = T(val, 28, FG, weight="BOLD").move_to([0, y, 0])
            w.append(m)
            v.append(n)
            a = Line(m.get_right() + RIGHT * 0.1, n.get_left() + LEFT * 0.25, color=c, stroke_width=4) if who == "A" else \
                Line(m.get_left() + LEFT * 0.1, n.get_right() + RIGHT * 0.25, color=c, stroke_width=4)
            if "read" in s:
                a = Line(a.get_end(), a.get_start(), color=c, stroke_width=4)
            ar.append(a.add_tip(tip_length=0.16, tip_width=0.16))
        gap = Line([-6.0, ys[0], 0], [-6.0, ys[2], 0], color=RED, stroke_width=8)
        gl = T("gap", 22, RED).next_to(gap, LEFT, buff=0.12)
        n = chip("the bug lives in the gap between read and write", RED, 23).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0, [FadeIn(ha), FadeIn(hf), FadeIn(hb)])
        for i in range(4):
            self.L(i + 1, [FadeIn(w[i]), Create(ar[i]), FadeIn(v[i])])
        self.L(5)
        self.L(6, [Create(gap), FadeIn(gl)])
        self.L(7, up(n))


class Door(Sec):
    SID = "door"

    def body(self):
        t = title("A room with one key")
        a = box("A", 1.4, 1.0, BLUE, size=30)
        rm = box("the room", 4.4, 2.4, YELLOW, size=26, sub="read, add one, write", subsize=19)
        b = box("B", 1.4, 1.0, GREEN, size=30)
        r = row(a, rm, b, buff=1.9)
        n = chip("flock(fd, LOCK_EX)", GREEN, 26)
        fit(stack(r, n, buff=0.9))
        k = chip("key", YELLOW, 20).next_to(rm, UP, buff=0.12)
        a0, b0 = a.get_center(), b.get_center()
        self.add(t)
        self.L(0, FadeIn(rm))
        self.L(1, up(k))
        a_in = [rm.get_x() - 1.3, rm.get_y() - 0.75, 0]
        small = 0.55
        rm[1].shift(UP * 0.45)
        self.L(2, FadeIn(a), [a.animate.scale(small).move_to(a_in), k.animate.scale(0.8).move_to([a_in[0] + 1.3, a_in[1], 0])])
        w = T("waits", 20, DIM).next_to(b, DOWN, buff=0.15)
        self.L(3, FadeIn(b), FadeIn(w))
        self.L(4, [a.animate.scale(1 / small).move_to(a0), k.animate.scale(1 / 0.8).next_to(rm, UP, buff=0.12)], FadeOut(w))
        self.L(5)
        self.L(6, up(n))


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("Two more lines")
        l = part("counter.c", "LOCK_EX", "LOCK_UN", 8)
        c = c_(l, "counter.c", 21)
        o = cmd("./counter count 100000 lock") + cmd("cat count", 1)
        p = tm(o, 20)
        fit(stack(c, p, buff=0.35))
        i, j = at(l, "LOCK_EX"), at(l, "LOCK_UN")
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[i], GREEN)))
        self.L(2)
        self.L(3, Create(h2 := hl(c.lines[j], GREEN)))
        self.L(4, [FadeOut(h), FadeOut(h2)], Create(h3 := hl(VGroup(*c.lines[i:j + 1]))))
        self.L(5, Transform(h3, hl(c.lines[at(l, "pwrite")], RED)))
        self.L(6, FadeOut(h3), FadeIn(p))
        self.L(7, show(p, 1, len(o)))
        self.L(8, Create(hl(p.lines[len(o) - 1], GREEN)))


class Again(Sec):
    SID = "again"

    def body(self):
        t = title("The same moment, with the lock")
        ys = [1.2, 0.55, -0.1, -0.75, -1.4]
        head = [box(s, w, 0.7, c, size=22).move_to([x, 2.05, 0]) for s, w, c, x in
                (("program A", 2.8, BLUE, -4.0), ("file", 2.0, YELLOW, 0), ("program B", 2.8, GREEN, 4.0))]
        ka = chip("key", YELLOW, 19).move_to([-6.0, ys[0], 0])
        kb = chip("key", YELLOW, 19).move_to([6.0, ys[3], 0])
        ar = chip("read 10", BLUE, 21).move_to([-4.0, ys[0], 0])
        bw = chip("waits", DIM, 21).move_to([4.0, ys[1], 0])
        aw = chip("write 11", BLUE, 21).move_to([-4.0, ys[2], 0])
        br = chip("read 11", GREEN, 21).move_to([4.0, ys[3], 0])
        b2 = chip("write 12", GREEN, 21).move_to([4.0, ys[4], 0])
        v = [T(s, 28, FG, weight="BOLD").move_to([0, y, 0]) for s, y in (("10", ys[0]), ("11", ys[2]), ("12", ys[4]))]
        n = T("one at a time", 26, GREEN).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, [FadeIn(x) for x in head])
        self.L(1, FadeIn(ka), [FadeIn(ar), FadeIn(v[0])])
        self.L(2, Indicate(head[2], color=GREEN))
        self.L(3, FadeIn(bw))
        self.L(4, [FadeIn(aw), FadeIn(v[1])], FadeOut(ka))
        self.L(5, FadeIn(kb), FadeIn(br))
        self.L(6, FadeIn(br))
        self.L(7, [FadeIn(b2), FadeIn(v[2])])
        self.L(8, FadeIn(n))


def lanes(lab, b_end=1000, scale=0.0075):
    """Two lanes of ./turns: A holds the lock 0..1000 ms, B waits 200..1000 ms, then holds it."""
    x0 = -4.0
    g = {}

    def bar(a, b, y, c, s, op):
        r = Rectangle(width=(b - a) * scale, height=0.6, color=c, fill_color=c, fill_opacity=op, stroke_width=2)
        r.move_to([x0 + (a + b) / 2 * scale, y, 0])
        return VGroup(r, T(s, 18, FG).move_to(r))
    g["la"], g["lb"] = T("A", 30, BLUE).move_to([x0 - 0.6, 1.9, 0]), T("B", 30, GREEN).move_to([x0 - 0.6, 1.05, 0])
    g["a"] = bar(0, 1000, 1.9, BLUE, lab, 0.35)
    g["w"] = bar(200, 1000, 1.05, DIM, "asleep", 0.15)
    g["b"] = bar(1000, 1400, 1.05, GREEN, "has the lock", 0.35)
    return g


class Turns(Sec):
    SID = "turns"

    def body(self):
        t = title("Waiting for a turn")
        g = lanes("has the lock")
        p = tm(cmd("./turns"), 23).move_to([0, -1.05, 0])
        hide(p)
        self.add(t, g["la"], g["lb"])
        self.L(0, FadeIn(p))
        self.L(1, GrowFromEdge(g["a"], LEFT), show(p, 1))
        self.L(2, show(p, 2))
        self.L(3, GrowFromEdge(g["w"], LEFT))
        self.L(4)
        self.L(5, Indicate(g["w"], color=FG))
        self.L(6)
        self.L(7, show(p, 3), [show(p, 4), GrowFromEdge(g["b"], LEFT)])


class Killed(Sec):
    SID = "killed"

    def body(self):
        t = title("What if the owner dies?")
        g = lanes("has the lock")
        x = T("killed", 22, RED, weight="BOLD").next_to(g["a"], RIGHT, buff=0.3)
        p = tm(cmd("./turns kill"), 23).move_to([0, -1.05, 0])
        hide(p)
        self.add(t, g["la"], g["lb"])
        self.L(0, GrowFromEdge(g["a"], LEFT), GrowFromEdge(g["w"], LEFT))
        self.L(1)
        self.L(2, FadeIn(p), show(p, 1, 3))
        self.L(3, FadeIn(x), show(p, 3))
        self.L(4, [show(p, 4), GrowFromEdge(g["b"], LEFT)])
        self.L(5, Create(h := hl(p.lines[4], GREEN)))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9)


class Promise(Sec):
    SID = "promise"

    def body(self):
        t = title("A lock is a promise, not a wall")
        a, b = cmd("flock count sleep 1", 0), cmd("flock count sleep 1", 1)
        pa, pb = tm(a, 20), tm(b, 20)
        n = row(chip("a wall", RED, 26), chip("a promise", GREEN, 26), buff=1.2)
        fit(stack(pa, n, pb, buff=0.45))
        hide(pa)
        hide(pb)
        x = Line(n[0].get_left(), n[0].get_right(), color=RED, stroke_width=6)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(pa))
        self.L(2, show(pa, 1))
        self.L(3, Create(h := hl(pa.lines[1], RED)))
        self.L(4)
        self.L(5, [FadeIn(n[0]), Create(x)], up(n[1]))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9, FadeIn(pb), show(pb, 1))
        self.L(10, Create(hl(pb.lines[1], GREEN)))


class TwoKinds(Sec):
    SID = "two_kinds"

    def body(self):
        t = title("The older lock: fcntl")
        f = box("the file", 9.0, 0.9, BLUE, size=22)
        c = c_(part("surprise.c", "static void innocent_helper", "}"), "surprise.c", 23)
        n = T("What happens to my lock?", 28, YELLOW)
        fit(stack(f, c, n, buff=0.6))
        r = Rectangle(width=2.6, height=0.9, color=YELLOW, fill_color=YELLOW, fill_opacity=0.25, stroke_width=3)
        r.align_to(f, LEFT).set_y(f.get_y())
        rl = T("my fcntl lock", 18, YELLOW).next_to(r, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1, [FadeIn(r), FadeIn(rl)])
        self.L(2)
        self.L(3, Indicate(r, color=YELLOW))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(7, Transform(h, hl(c.lines[2])))
        self.L(8, FadeOut(h), up(n))


class Surprise(Sec):
    SID = "surprise"

    def body(self):
        t = title("The lock that vanished")
        p = tm(cmd("./surprise fcntl"), 21)
        q = tm(cmd("./surprise flock"), 21)
        fit(stack(p, q, buff=0.35, aligned_edge=LEFT))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, show(p, 2))
        self.L(2, show(p, 3))
        self.L(3)
        self.L(4, show(p, 4))
        self.L(5, Create(h := hl(p.lines[4], RED)))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, Create(h2 := hl(p.lines[3])))
        self.L(10, [FadeOut(h2), FadeIn(q)], Create(hl(q.lines[4], GREEN)))


class Waiting(Sec):
    SID = "waiting"

    def body(self):
        t = title("How do I notice a change?")
        s = box("app.conf", 3.4, 1.2, YELLOW, size=26, sub="settings", subsize=17)
        p = box("my program", 3.4, 1.2, BLUE, size=26)
        r = row(s, p, buff=3.4)
        a = chip("look every second: the mailbox", RED, 24)
        b = chip("sleep until it rings: the doorbell", GREEN, 24)
        n = T("inotify", 38, PURPLE, weight="BOLD")
        fit(stack(r, a, b, n, buff=0.5))
        ar = arrow(p, s, RED, how="right")
        br = arrow(s, p, GREEN, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(s))
        self.L(2, Indicate(s, color=YELLOW))
        self.L(3, FadeIn(p))
        self.L(4, GrowArrow(ar))
        self.L(5)
        self.L(6, up(a))
        self.L(7, [FadeOut(ar), up(b)], GrowArrow(br))
        self.L(8, Write(n, run_time=1.0))


class Watch(Sec):
    SID = "watch"

    def body(self):
        t = title("Sleep until the file changes")
        l = ["int fd = inotify_init1(IN_CLOEXEC);", "inotify_add_watch(fd, path, events);", "read(fd, buf, sizeof buf);    /* sleeps here */"]
        c = code(l, 22, head="demo/watch.c (simplified)", language="c")
        s = section("watching one file")[:3]
        p = tm(s, 23, SHORT)
        fit(stack(c, p, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(1, Transform(h, hl(c.lines[1])))
        self.L(2, Transform(h, hl(c.lines[2], GREEN)))
        self.L(3)
        self.L(4, FadeIn(p))
        self.L(5, show(p, 1))
        self.L(6, show(p, 2), Create(h2 := hl(p.lines[2], GREEN)))
        self.L(7, FadeOut(h), FadeOut(h2))


class Replaced(Sec):
    SID = "replaced"

    def body(self):
        t = title("The doorbell goes silent")
        s = section("watching one file")
        p = tm(s, 21)
        name = chip("name: app.conf", FG, 20)
        old = box("old file", 2.8, 0.9, BLUE, size=22, sub="watched", subsize=15)
        new = box("new file", 2.8, 0.9, GREEN, size=22, sub="nobody watches", subsize=15)
        pic = stack(old, name, new, buff=0.75)
        fit(row(p, pic, buff=0.5))
        a1, a2 = arrow(name, old, how="up"), arrow(name, new, GREEN, how="down")
        hide(p)
        i, j = at(s, "color=green"), at(s, "color=black")
        for k in range(1, i):
            p.lines[k].set_opacity(1)
        self.add(t, p)
        self.L(0, [FadeIn(name), FadeIn(old), GrowArrow(a1)])
        self.L(1, FadeIn(new))
        self.L(2)
        self.L(3, [FadeOut(a1), GrowArrow(a2)], old[0].animate.set_stroke(RED))
        self.L(4, show(p, i, i + 2))
        self.L(5, show(p, i + 2))
        self.L(6, show(p, j))
        self.L(7, show(p, j + 1, len(s)))
        self.L(8, Indicate(old, color=RED))
        self.L(9)
        self.L(10)
        self.L(11, old.animate.set_opacity(0.25))


class Directory(Sec):
    SID = "directory"

    def body(self):
        t = title("Watch the folder instead")
        s = section("watching the directory")
        p = tm(s, 22)
        n = chip("wait for your file's name, then read it again", GREEN, 23)
        fit(stack(p, n, buff=0.45))
        hide(p)
        i, j = at(s, "color=green"), at(s, "color=black")
        self.add(t)
        self.L(0, FadeIn(p), Create(h := hl(p.lines[0])))
        self.L(1, FadeOut(h), show(p, 1, i))
        self.L(2, show(p, i, j), Create(h2 := hl(p.lines[j - 1], GREEN)))
        self.L(3, FadeOut(h2), show(p, j, len(s)))
        self.L(4)
        self.L(5)
        self.L(6, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("lock around read, change and write", BLUE),
            ("a lock is a promise: everybody has to ask", YELLOW),
            ("prefer flock; fcntl locks can vanish", RED),
            ("watch the folder, not the file", GREEN))], buff=0.25)
        n = T("Next: linux 11, what a thread really is", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
