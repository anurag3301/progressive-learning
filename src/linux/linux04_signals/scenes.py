"""linux04 scenes. Terminal output is copied from demo/out.txt (a real run of demo/run.sh on WSL2,
Ubuntu 24.04, gcc 13.3, glibc 2.39); code panels are excerpts of the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (WSL2: Ubuntu 24.04, gcc 13.3, glibc 2.39)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  04", 20, BLUE, weight="BOLD")
        big = T("How to stop a program", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b = box("please stop", 3.2, 1.0, YELLOW), box("my program", 3.2, 1.0, BLUE)
        r = row(a, b, buff=1.6)
        tp = row(chip("signals", PURPLE, 24), chip("a trap", RED, 24), chip("a clean goodbye", GREEN, 24), buff=0.5)
        fit(stack(kick, big, bar, r, tp, buff=0.5), top=3.3)
        ar = arrow(a, b, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(r), GrowArrow(ar)])
        self.L(1, b.animate.set_opacity(0.35))
        self.L(2)
        self.L(3, GrowFromEdge(bar, LEFT))
        self.L(4)
        self.L(5, up(tp[2]))
        self.L(6, up(tp[0]), up(tp[1]))


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("A small worker")
        c = c_(part("naive.c", "for (int i", "usleep", 4) + ["}"], "naive.c", 22)
        p = tm(["$ ./naive & pid=$!", "$ sleep 1; kill -TERM $pid", "$ wc -c naive.log", "0 naive.log"], 22, SHORT)
        fit(stack(c, p, buff=0.5))
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, FadeOut(h), [FadeIn(p), show(p, 0)])
        self.L(3, show(p, 1))
        self.L(4)
        self.L(5, show(p, 2))
        self.L(6, show(p, 3))
        self.L(7, Create(hl(p.lines[3], RED)))
        self.L(8)


class Buffer(Sec):
    SID = "buffer"

    def body(self):
        t = title("Where did the records go?")
        w = box("the worker", 2.8, 1.4, BLUE, size=24)
        pad = box("small pad", 3.4, 1.8, YELLOW, size=24, sub="a buffer in memory", subsize=17)
        nb = box("big notebook", 3.4, 1.8, GREEN, size=24, sub="the file", subsize=17)
        r = row(w, pad, nb, buff=1.4)
        recs = cells(["1", "2", "3", "...", "10"], w=0.8, h=0.6, color=YELLOW, size=20)
        fit(stack(r, recs, buff=0.8))
        recs.set_x(pad.get_x())
        a1, a2 = arrow(w, pad, how="right"), arrow(pad, nb, how="right")
        x = T("never happened", 20, RED).next_to(nb, DOWN, buff=0.25)
        self.add(t)
        self.L(0, FadeIn(w))
        self.L(1, FadeIn(pad))
        self.L(2, FadeIn(nb))
        self.L(3, GrowArrow(a1), GrowArrow(a2))
        self.L(4)
        self.L(5, FadeIn(recs))
        self.L(6, Indicate(a2, color=GREEN))
        self.L(7, [a2.animate.set_color(RED), FadeIn(x)])
        self.L(8, [recs.animate.set_opacity(0.15), pad.animate.set_opacity(0.3)])


class Tap(Sec):
    SID = "tap"

    def body(self):
        t = title("A signal: a tap on the shoulder")
        src = stack(box("the kernel", 3.8, 0.9, RED, size=22, sub="bad memory access", subsize=16),
                    box("the terminal", 3.8, 0.9, GREEN, size=22, sub="Control C", subsize=16),
                    box("another program", 3.8, 0.9, PURPLE, size=22, sub="the kill command", subsize=16), buff=0.45)
        me = box("your program", 3.6, 1.6, BLUE, size=26, sub="busy", subsize=18)
        n = chip("SIGTERM", YELLOW, 26)
        g = row(src, me, buff=2.8)
        fit(stack(g, n, buff=0.5))
        ars = [arrow(s, me, how="right", color=c) for s, c in zip(src, (RED, GREEN, PURPLE))]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(me))
        self.L(3)
        self.L(4, FadeIn(src[0]), GrowArrow(ars[0]))
        self.L(5, FadeIn(src[1]), GrowArrow(ars[1]))
        self.L(6, FadeIn(src[2]), GrowArrow(ars[2]))
        self.L(7)
        self.L(8, up(n))


class Choices(Sec):
    SID = "choices"

    def body(self):
        t = title("Three choices")
        r = row(box("ignore it", 3.4, 1.0, DIM, size=24), box("run a handler", 3.4, 1.0, GREEN, size=24),
                box("the default", 3.4, 1.0, RED, size=24), buff=0.7)
        p = tm(["$ sleep 1; kill -TERM $pid; wait $pid; echo \"exit status $?\"", "Terminated", "exit status 143"], 22)
        n = T("143 = 128 + 15", 30, YELLOW, weight="BOLD")
        fit(stack(r, p, n, buff=0.55))
        end = T("the program ends", 20, RED).next_to(r[2], UP, buff=0.12)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(r[0]))
        self.L(3, up(r[1]))
        self.L(4, up(r[2]))
        self.L(5, FadeIn(end))
        self.L(6)
        self.L(7, Indicate(r[2], color=RED))
        self.L(8, FadeIn(p), show(p, 1, 3))
        self.L(9, up(n))


class Polite(Sec):
    SID = "polite"

    def body(self):
        t = title("The polite one and the rude one")
        a = box("SIGTERM", 5.0, 1.3, GREEN, size=32, sub="kill -TERM", subsize=19)
        b = box("SIGKILL", 5.0, 1.3, RED, size=32, sub="kill -9", subsize=19)
        la = stack(chip("please finish and leave", GREEN, 21), chip("can be caught", GREEN, 21), buff=0.25)
        lb = stack(chip("gone, right now", RED, 21), chip("can't be caught or ignored", RED, 21), buff=0.25)
        g = row(stack(a, la, buff=0.45), stack(b, lb, buff=0.45), buff=1.2)
        n = T("start with the polite one", 28, YELLOW)
        fit(stack(g, n, buff=0.7))
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b)])
        self.L(1, up(la[0]))
        self.L(2, up(la[1]))
        self.L(3, Indicate(b, color=RED))
        self.L(4, up(lb[1]))
        self.L(5, up(lb[0]))
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(a, color=GREEN))


class Handler(Sec):
    SID = "handler"

    def body(self):
        t = title("A handler: answering the phone")
        a = box("your program", 3.2, 0.9, BLUE, size=22)
        h = box("the handler", 3.2, 0.9, GREEN, size=22)
        b = box("same place", 3.2, 0.9, BLUE, size=22)
        r = row(a, h, b, buff=1.2)
        c = code(["static void on_signal(int sig, ...) {", "    got_sig = sig;", "}", "...",
                  "sigaction(SIGUSR1, &sa, NULL);"], 21, head="demo/handler.c (shortened)", language="c")
        p = tm(["$ ./handler", "my pid is 1560, sending myself SIGUSR1",
                "back in main: handler saw signal 10 (USR1) from pid 1560"], 19)
        fit(stack(r, c, p, buff=0.35))
        a1, a2 = arrow(a, h, how="right"), arrow(h, b, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, GrowArrow(a1), FadeIn(h))
        self.L(3, GrowArrow(a2), FadeIn(b))
        self.L(4)
        self.L(5, Indicate(a, color=BLUE))
        self.L(6, Indicate(h, color=GREEN), Indicate(b, color=BLUE))
        self.L(7, FadeIn(c), Create(q := hl(c.lines[4])))
        self.L(8, FadeOut(q), FadeIn(p), show(p, 1, 3))


class Anywhere(Sec):
    SID = "anywhere"

    def body(self):
        t = title("The phone can ring at any moment")
        m = cells(["lock", "change", "change", "unlock"], w=2.2, h=0.9, color=BLUE, size=24)
        ml = T("inside malloc: the list of free memory", 22, BLUE)
        h = box("handler: calls malloc too", 5.4, 1.0, RED, size=24)
        fit(stack(ml, m, h, buff=0.6))
        VGroup(ml, m).shift(UP * 0.35)
        h.shift(DOWN * 0.35)
        x = (m[1].get_right()[0])
        ring = Line([x, m.get_top()[1] + 0.12, 0], [x, m.get_bottom()[1] - 0.12, 0], color=YELLOW, stroke_width=8)
        rl = T("signal!", 24, YELLOW).move_to([x + 0.95, (m.get_bottom()[1] + h.get_top()[1]) / 2, 0])
        ar = arrow(ring, h, color=RED, how="down")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(ml), FadeIn(m))
        self.L(5, m[0][0].animate.set_fill(BLUE, opacity=0.5))
        self.L(6, m[1][0].animate.set_fill(BLUE, opacity=0.5), [Create(ring), FadeIn(rl)])
        self.L(7, GrowArrow(ar), FadeIn(h))
        self.L(8)


class Jam(Sec):
    SID = "jam"

    def body(self):
        t = title("Let's break the rule on purpose")
        c1 = code(["for (;;) {", "    void* p = malloc(...);", "    free(p);", "}"], 23,
                  head="demo/unsafe2.c, main (simplified)", language="c")
        c2 = code(["void on_alarm(int sig) {", "    void* q = malloc(5000);", "    free(q);", "}"], 23,
                  head="the handler (simplified)", language="c")
        p = tm(["$ timeout 10 ./unsafe2; echo \"exit status $?\"", "exit status 124"], 23)
        n = T("(the demo also starts one idle thread: see the slides)", 18, DIM)
        fit(stack(row(c1, c2, buff=0.6), p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c1))
        self.L(2, FadeIn(n))
        self.L(3, FadeIn(c2))
        self.L(4, Create(h := hl(VGroup(*c2.lines[1:3]))))
        self.L(5, FadeOut(h), FadeIn(p))
        self.L(6)
        self.L(7, show(p, 1))
        self.L(8, Create(hl(p.lines[1], RED)))


class Stuck(Sec):
    SID = "stuck"

    def body(self):
        t = title("Waiting for itself")
        l = ["$ gdb -batch -ex run -ex bt ./unsafe2",
             "#0  futex_wait (...)",
             "#1  __GI___lll_lock_wait_private (...)",
             "#2  ... in __GI___libc_malloc (bytes=5000)",
             "#3  ... in on_alarm ()",
             "#4  <signal handler called>",
             "#7  ... in __GI___libc_free (...)",
             "#8  ... in main ()"]
        p = tm(l, 20, "gdb  # shortened: addresses, arguments and frames 5 and 6 left out")
        h = box("handler", 3.2, 1.0, RED, size=24, sub="wants the lock", subsize=17)
        m = box("main", 3.2, 1.0, BLUE, size=24, sub="has the lock", subsize=17)
        fit(row(p, stack(h, m, buff=1.5), buff=0.7))
        a1 = arrow(h, m, RED, how="down").shift(LEFT * 0.8)
        a2 = arrow(m, h, BLUE, how="up").shift(RIGHT * 0.8)
        self.add(t)
        hide(p)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 7), FadeIn(m[0]), FadeIn(m[1][0]))
        self.L(2, show(p, 6), FadeIn(m[1][1]))
        self.L(3, show(p, 5))
        self.L(4, show(p, 3, 5), FadeIn(h[0]), FadeIn(h[1][0]))
        self.L(5, show(p, 1, 3), FadeIn(h[1][1]))
        self.L(6, GrowArrow(a1))
        self.L(7, GrowArrow(a2))
        self.L(8)


class Rule(Sec):
    SID = "rule"

    def body(self):
        t = title("A handler should do almost nothing")
        no = row(*[chip(s, RED, 24) for s in ("printf", "malloc", "fclose")], buff=0.5)
        c = code(["static volatile sig_atomic_t stop;", " ", "void on_term(int sig) { stop = 1; }", " ",
                  "while (!stop) { do_work(); }", "cleanup();"], 23, head="example (hand-written)", language="c")
        n = T("safe functions: man 7 signal-safety", 22, DIM)
        fit(stack(no, n, c, buff=0.45))
        xs = VGroup(*[Line(b.get_left(), b.get_right(), color=RED, stroke_width=5) for b in no])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(no), Create(xs))
        self.L(2)
        self.L(3, up(n))
        self.L(4, FadeIn(c), Create(h := hl(c.lines[2], GREEN)))
        self.L(5)
        self.L(6)
        self.L(7, Transform(h, hl(VGroup(*c.lines[4:6]), BLUE)))
        self.L(8, FadeOut(h))
        self.L(9)


class Block(Sec):
    SID = "block"

    def body(self):
        t = title("Do not disturb")
        door = box("your program", 3.4, 1.2, BLUE, size=24)
        sign = chip("blocked", RED, 22)
        s = row(*[chip("SIGUSR1", YELLOW, 21) for _ in range(3)], buff=0.3)
        r = row(s, sign, door, buff=0.6)
        p = tm(["$ ./mask", "sent 3 x SIGUSR1 ... while blocked", "pending: SIGUSR1=1 ...",
                "after unblocking: SIGUSR1 handled 1 time(s) ..."], 22, SHORT)
        fit(stack(r, p, buff=0.8))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(door))
        self.L(1, up(sign))
        self.L(2)
        self.L(3, FadeIn(p), [show(p, 1), FadeIn(s)])
        self.L(4, show(p, 2), VGroup(s[0], s[1]).animate.set_opacity(0.15))
        self.L(5, FadeOut(sign), show(p, 3))
        self.L(6, Create(hl(p.lines[3], GREEN)))
        self.L(7)
        self.L(8)


class Signalfd(Sec):
    SID = "signalfd"

    def body(self):
        t = title("A mailbox for signals")
        s = chip("SIGTERM", YELLOW, 24)
        mb = box("mailbox", 3.4, 1.4, GREEN, size=28, sub="signalfd", subsize=20)
        me = box("your loop", 3.4, 1.4, BLUE, size=26)
        r = row(s, mb, me, buff=1.6)
        c = code(["sigprocmask(SIG_BLOCK, &mask, NULL);", "int sfd = signalfd(-1, &mask, SFD_CLOEXEC);", "...",
                  "read(sfd, &si, sizeof si);"], 22, head="demo/graceful.c (shortened)", language="c")
        fit(stack(r, c, buff=0.7))
        a1, a2 = arrow(s, mb, how="right"), arrow(me, mb, how="right", color=BLUE)
        self.add(t)
        self.L(0, FadeIn(me))
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1], GREEN)), FadeIn(mb[0]), FadeIn(mb[1][0]))
        self.L(3, FadeIn(mb[1][1]))
        self.L(4, FadeIn(s), GrowArrow(a1))
        self.L(5, Transform(h, hl(c.lines[3], BLUE)), GrowArrow(a2))
        self.L(6)
        self.L(7)
        self.L(8, Indicate(me, color=BLUE))
        self.L(9, FadeOut(h))


class Graceful(Sec):
    SID = "graceful"

    def body(self):
        t = title("The same worker, with a mailbox")
        l = ["for (;;) {",
             '    fprintf(log, "record %d\\n", ++i);',
             "    if (poll(&p, 1, 100) == 1) {",
             "        read(sfd, &si, sizeof si);",
             "        break;",
             "    }",
             "}",
             "fclose(log);",
             "return 0;"]
        c = code(l, 24, head="demo/graceful.c (shortened)", language="c")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, Transform(h, hl(c.lines[2], BLUE)))
        self.L(3, Transform(h, hl(c.lines[1])))
        self.L(4, Transform(h, hl(VGroup(*c.lines[3:5]), GREEN)))
        self.L(5)
        self.L(6)
        self.L(7, Transform(h, hl(c.lines[7], PURPLE)))
        self.L(8, Transform(h, hl(c.lines[8], GREEN)))


class Works(Sec):
    SID = "works"

    def body(self):
        t = title("A clean goodbye")
        l = ["$ ./graceful & pid=$!", "$ sleep 1; kill -TERM $pid; wait $pid; echo \"exit status $?\"", "exit status 0",
             "$ wc -l graceful.log; tail -2 graceful.log", "11 graceful.log", "record 10",
             "got TERM from pid 1505 after 10 records: shutting down"]
        p = tm(l, 22, SHORT)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, show(p, 2))
        self.L(2, Create(h := hl(p.lines[2], GREEN)))
        self.L(3, FadeOut(h), show(p, 3))
        self.L(4, show(p, 4, 6))
        self.L(5, show(p, 6))
        self.L(6, Create(hl(p.lines[6], GREEN)))
        self.L(7)


class World(Sec):
    SID = "world"

    def body(self):
        t = title("How the world stops your program")
        a = box("SIGTERM", 3.0, 1.2, YELLOW, size=26, sub="please stop", subsize=17)
        w = box("a little time", 3.4, 1.2, BLUE, size=24, sub="to finish", subsize=17)
        k = box("SIGKILL", 3.0, 1.2, RED, size=26, sub="too late", subsize=17)
        r = row(a, w, k, buff=1.1)
        d = row(chip("docker: about 10 seconds", PURPLE, 21), chip("systemd: about 90 seconds", PURPLE, 21), buff=0.5)
        dn = T("defaults, from memory; both can be changed", 18, DIM)
        n = T("save your work first", 28, GREEN)
        fit(stack(r, d, dn, n, buff=0.5))
        a1, a2 = arrow(a, w, how="right"), arrow(w, k, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3, GrowArrow(a1), FadeIn(w), GrowArrow(a2), FadeIn(k))
        self.L(4)
        self.L(5, up(d))
        self.L(6, FadeIn(dn))
        self.L(7, Indicate(a, color=YELLOW), Indicate(w, color=BLUE))
        self.L(8, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("a signal is a tap; the default usually ends you", BLUE),
            ("a handler does almost nothing", RED),
            ("or block it, and read it from a signalfd", YELLOW),
            ("on SIGTERM: finish, close, exit with 0", GREEN))], buff=0.25)
        n = T("Next: linux 05, pipes", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
