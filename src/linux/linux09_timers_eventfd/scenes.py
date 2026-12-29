"""linux09 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, gcc 13.3); shortened panels and simplified code say so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Rectangle,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  09", 20, BLUE, weight="BOLD")
        big = T("Waiting for everything at once", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = box("the oven", 3.2, 1.1, RED, size=25, sub="time", subsize=18)
        b = box("the door", 3.2, 1.1, YELLOW, size=25, sub="a helper is done", subsize=18)
        c = box("the phone", 3.2, 1.1, PURPLE, size=25, sub="somebody says stop", subsize=18)
        r = row(b, a, c, buff=0.8)
        n = chip("one place to wait", GREEN, 27)
        fit(stack(kick, big, bar, r, n, buff=0.55), top=3.3)
        subs = [x[1][1] for x in (a, b, c)]
        for s in subs:
            s.set_opacity(0)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(b[0]), FadeIn(b[1][0])], [FadeIn(a[0]), FadeIn(a[1][0])])
        self.L(1, [FadeIn(c[0]), FadeIn(c[1][0])])
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, [s.animate.set_opacity(1) for s in subs])
        self.L(7, GrowFromEdge(bar, LEFT), up(n))


class OnePlace(Sec):
    SID = "one_place"

    def body(self):
        t = title("The board only knows files")
        th = box("our thread", 2.8, 1.0, GREEN, size=23)
        bd = box("epoll", 3.0, 1.0, GREEN, size=26, sub="the board", subsize=17)
        f = box("pipes, sockets", 3.4, 1.0, BLUE, size=23)
        r = row(f, bd, th, buff=1.2)
        out = row(*[box(s, 3.4, 1.0, RED, size=23) for s in ("a timer", "a signal", "a helper thread")], buff=0.7)
        q = T("not files: the board can't see them", 24, RED)
        fit(stack(r, out, q, buff=0.8))
        a1, a2 = arrow(f, bd, how="right"), arrow(bd, th, how="right")
        self.add(t)
        self.L(0, FadeIn(bd))
        self.L(1, [FadeIn(f), GrowArrow(a1)])
        self.L(2, [FadeIn(th), GrowArrow(a2)])
        self.L(3)
        self.L(4, Indicate(f, color=BLUE))
        self.L(5, up(out[0]), up(out[1]))
        self.L(6, up(out[2]))
        self.L(7, FadeIn(q))
        self.L(8)


class Trick(Sec):
    SID = "trick"

    def body(self):
        t = title("Make everything a file")
        r = row(box("time", 3.6, 1.5, RED, size=26, sub="timerfd", subsize=22),
                box("waking up", 3.6, 1.5, YELLOW, size=26, sub="eventfd", subsize=22),
                box("signals", 3.6, 1.5, PURPLE, size=26, sub="signalfd", subsize=22), buff=0.7)
        n = chip("something happened = something to read", GREEN, 27)
        fit(stack(r, n, buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(r[0]), up(r[1]), up(r[2]))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


class Timer(Sec):
    SID = "timer"

    def body(self):
        t = title("The kitchen timer: timerfd")
        l = ["int tfd = timerfd_create(CLOCK_MONOTONIC, TFD_CLOEXEC);",
             "struct itimerspec s = {.it_value = ms(50),       // first",
             "                       .it_interval = ms(100)};  // then every",
             "timerfd_settime(tfd, 0, &s, NULL);",
             "uint64_t n;",
             "read(tfd, &n, sizeof n);                 // sleeps until it rings"]
        c = code(l, 23, head="demo/timer.c  # shortened", language="c")
        q = T("What's in n?", 28, YELLOW)
        fit(stack(c, q, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1])))
        self.L(3, Transform(h, hl(c.lines[2])))
        self.L(4, Transform(h, hl(c.lines[5], GREEN)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(q))


class Missed(Sec):
    SID = "missed"

    def body(self):
        t = title("How often did it ring?")
        p = tm(cmd("./timer")[:6], 24, SHORT)
        n = chip("the number of rings since your last look", GREEN, 25)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 4))
        self.L(2, show(p, 4))
        self.L(3, show(p, 5))
        self.L(4, Create(hl(p.lines[5], YELLOW)))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


class Drift(Sec):
    SID = "drift"

    def body(self):
        t = title("Twenty rounds, fifty milliseconds each")
        o = cmd("./drift")
        vals = {l.split(":")[0]: float(l.split(":")[1].split()[0]) for l in o[2:]}
        x0, k = -3.4, 0.0068

        def bar(name, v, c, y):
            r = Rectangle(width=v * k, height=0.7, color=c, fill_color=c, fill_opacity=0.5, stroke_width=0)
            r.move_to([x0 + v * k / 2, y, 0])
            return T(name, 23, c).next_to([x0, y, 0], LEFT, buff=0.3), r, T(f"{v:.0f} ms", 22, c).next_to(r, RIGHT, buff=0.2)
        a = bar("timer", vals["timerfd loop"], GREEN, 1.3)
        b = bar("sleep loop", vals["nanosleep loop"], RED, 0.3)
        mark = Line([x0 + 1000 * k, 2.0, 0], [x0 + 1000 * k, -0.4, 0], color=YELLOW, stroke_width=3)
        ml = T("one second", 19, YELLOW).next_to(mark, DOWN, buff=0.1)
        n = chip("each round: the sleep, plus the work", RED, 24).move_to([0, -1.7, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, [Create(mark), FadeIn(ml)])
        self.L(3)
        self.L(4, FadeIn(a[0]), GrowFromEdge(a[1], LEFT), FadeIn(a[2]))
        self.L(5, FadeIn(b[0]), GrowFromEdge(b[1], LEFT), FadeIn(b[2]))
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


class Event(Sec):
    SID = "event"

    def body(self):
        t = title("The doorbell: eventfd")
        o = cmd("./event")
        p = tm([o[0]] + o[2:6], 24, SHORT)
        b = box("bell", 3.2, 2.2, YELLOW, size=24, sub=" ", subsize=50)
        fit(row(p, b, buff=1.1))
        b[1][0].move_to([b.get_x(), b.get_top()[1] - 0.4, 0])
        b[1].remove(b[1][1])
        v = [T(str(x), 52, YELLOW, weight="BOLD").move_to([b.get_x(), b.get_y() - 0.25, 0]) for x in (0, 1, 2, 7, 0)]
        hide(p)
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1, FadeIn(v[0]))
        self.L(2)
        self.L(3)
        self.L(4, [FadeIn(p), show(p, 1), FadeOut(v[0]), FadeIn(v[1])], [show(p, 2), FadeOut(v[1]), FadeIn(v[2])],
               [show(p, 3), FadeOut(v[2]), FadeIn(v[3])])
        self.L(5, [show(p, 4), FadeOut(v[3]), FadeIn(v[4])])
        self.L(6, Create(hl(p.lines[4], GREEN)))
        self.L(7)
        self.L(8)
        self.L(9)


class Signal(Sec):
    SID = "signal"

    def body(self):
        t = title("The mailbox: signalfd")
        a = box("normal signal", 5.2, 1.4, RED, size=25, sub="grabs your arm, right now", subsize=19)
        b = box("signalfd", 5.2, 1.4, GREEN, size=25, sub="a note, read it when you're ready", subsize=19)
        n = chip("first: block the normal signal", YELLOW, 26)
        fit(stack(row(a, b, buff=0.9), n, buff=0.95))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, up(a))
        self.L(4)
        self.L(5)
        self.L(6, up(b))
        self.L(7)
        self.L(8)
        self.L(9, up(n))
        self.L(10, Indicate(a, color=RED))


class SignalRun(Sec):
    SID = "signal_run"

    def body(self):
        t = title("Seven signals, five notes")
        o = cmd("./sig")
        p = tm([l.split(" from pid")[0] for l in o], 23, SHORT)
        n = chip("it happened, but not how often", YELLOW, 25)
        fit(stack(p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2)
        self.L(3)
        self.L(4, show(p, 2, len(o)))
        self.L(5)
        self.L(6, Create(hl(p.lines[3], RED)))
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class Together(Sec):
    SID = "together"

    def body(self):
        t = title("Three files on one board")
        src = stack(box("timer", 4.0, 0.95, RED, size=24, sub="every tenth of a second", subsize=16),
                    box("doorbell", 4.0, 0.95, YELLOW, size=24, sub="a result is ready", subsize=16),
                    box("mailbox", 4.0, 0.95, PURPLE, size=24, sub="signals", subsize=16), buff=0.5)
        ep = box("epoll", 2.6, 1.4, BLUE, size=28)
        th = box("one thread", 2.8, 1.4, GREEN, size=24)
        fit(row(src, ep, th, buff=1.4))
        ar = [arrow(s, ep, how="right") for s in src]
        a2 = arrow(ep, th, GREEN, how="right")
        self.add(t)
        self.L(0, FadeIn(ep))
        self.L(1, up(src[0]))
        self.L(2, up(src[1]))
        self.L(3, up(src[2]))
        self.L(4)
        self.L(5, [GrowArrow(a) for a in ar])
        self.L(6)
        self.L(7)
        self.L(8, [FadeIn(th), GrowArrow(a2)])


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("One loop for everything")
        l = ["while (running) {",
             "    int n = epoll_wait(ep, ev, 8, -1);   // the only place we sleep",
             "    for (int i = 0; i < n; i++) {",
             "        int fd = ev[i].data.fd;",
             "        if (fd == tfd)      read_ticks();",
             "        else if (fd == efd) collect_results();",
             "        else if (fd == sfd) handle_signal();",
             "    }",
             "}"]
        c = code(l, 23, head="demo/loop.c  # simplified", language="c")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1], GREEN)))
        self.L(2, Transform(h, hl(c.lines[3])))
        self.L(3, Transform(h, hl(c.lines[4], RED)))
        self.L(4, Transform(h, hl(c.lines[5], YELLOW)))
        self.L(5, Transform(h, hl(c.lines[6], PURPLE)))
        self.L(6, FadeOut(h))
        self.L(7)
        self.L(8)


class LoopRun(Sec):
    SID = "loop_run"

    def body(self):
        t = title("The loop at work")
        o = cmd("./loop &")
        p = tm(o, 20)
        fit(p)
        hide(p)
        i = next(k for k, l in enumerate(o) if "counter 3" in l)
        s1 = next(k for k, l in enumerate(o) if l.endswith("signal  1"))
        s2 = next(k for k, l in enumerate(o) if l.endswith("signal  15"))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3))
        self.L(2)
        self.L(3, show(p, 3, i))
        self.L(4, show(p, i))
        self.L(5, Create(h := hl(p.lines[i])))
        self.L(6, show(p, i + 1, s1 + 1), Transform(h, hl(p.lines[s1], PURPLE)))
        self.L(7, show(p, s1 + 1, s2))
        self.L(8, show(p, s2), Transform(h, hl(p.lines[s2], RED)))
        self.L(9, show(p, s2 + 1))
        self.L(10, Transform(h, hl(p.lines[s2 + 1], GREEN)))
        self.L(11)


class Order(Sec):
    SID = "order"

    def body(self):
        t = title("First the parcel, then the bell")
        g1 = row(chip("1. parcel", GREEN, 26), chip("2. bell", GREEN, 26), T("found it", 26, GREEN), buff=0.9)
        g2 = row(chip("1. bell", RED, 26), T("nothing there, back to sleep", 24, RED), chip("2. parcel", RED, 26), buff=0.7)
        fit(stack(g1, g2, buff=1.2))
        a = arrow(g1[0], g1[1], GREEN, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(g1[0]), [GrowArrow(a), up(g1[1])], FadeIn(g1[2]))
        self.L(3)
        self.L(4, up(g2[0]))
        self.L(5, FadeIn(g2[1]))
        self.L(6)
        self.L(7, up(g2[2]))
        self.L(8, Indicate(g1, color=GREEN))


class OrderCode(Sec):
    SID = "order_code"

    def body(self):
        t = title("The same thing in code")
        l1 = ["pthread_mutex_lock(&mu);",
              "queue[queued++ % 64] = result;    // 1. the data",
              "pthread_mutex_unlock(&mu);",
              "write(efd, &one, sizeof one);     // 2. the wakeup"]
        l2 = ["read(efd, &v, sizeof v);          // 1. reset the bell",
              "queued = 0;                       // 2. empty the list"]
        a = code(l1, 23, head="the helper: demo/loop.c  # shortened", language="c")
        b = code(l2, 23, head="the main loop: demo/loop.c  # shortened", language="c")
        fit(stack(a, b, buff=0.45, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(VGroup(*a.lines[0:2]))))
        self.L(2, Transform(h, hl(a.lines[2])))
        self.L(3, Transform(h, hl(a.lines[3], GREEN)))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(b))
        self.L(6, Create(h2 := hl(b.lines[0])))
        self.L(7, Transform(h2, hl(b.lines[1])))
        self.L(8)
        self.L(9, FadeOut(h2))


class Spin(Sec):
    SID = "spin"

    def body(self):
        t = title("The bell that keeps ringing")
        s = row(chip("epoll wakes us", YELLOW, 25), chip("we forget to read", RED, 25), buff=2.2)
        p = tm(cmd("./spin")[:3], 24, SHORT)
        fit(stack(s, p, buff=1.2))
        a = Line(s[0].get_right() + UP * 0.12 + RIGHT * 0.1, s[1].get_left() + UP * 0.12 + LEFT * 0.1, color=RED, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2)
        b = Line(s[1].get_left() + DOWN * 0.12 + LEFT * 0.1, s[0].get_right() + DOWN * 0.12 + RIGHT * 0.1, color=RED, stroke_width=5).add_tip(tip_length=0.2, tip_width=0.2)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, up(s[0]))
        self.L(2, up(s[1]), Create(a))
        self.L(3)
        self.L(4)
        self.L(5, Create(b))
        self.L(6, FadeIn(p))
        self.L(7, show(p, 1))
        self.L(8, show(p, 2))
        self.L(9, Create(hl(p.lines[2], RED)))
        self.L(10)


class SpinFix(Sec):
    SID = "spin_fix"

    def body(self):
        t = title("Switch it off")
        a = T("Whatever wakes you up, read it.", 38, GREEN, weight="BOLD")
        c = code(["uint64_t n;", "read(tfd, &n, sizeof n);"], 26, head="demo/spin.c  # shortened", language="c")
        n = chip("a program eats a whole processor? look for a file nobody reads", YELLOW, 23)
        fit(stack(a, c, n, buff=0.8))
        self.add(t)
        self.L(0, up(a))
        self.L(1, FadeIn(c), Create(hl(c.lines[1], GREEN)))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.72, c, size=23) for s, c in (
            ("one place to sleep, so make everything a file", BLUE),
            ("the timer counts what you missed", RED),
            ("the doorbell: first the parcel, then the bell", YELLOW),
            ("signals: block them first, then read them like mail", PURPLE),
            ("always read what woke you up", GREEN))], buff=0.18)
        n = T("Next: linux 10, two programs and one file", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
