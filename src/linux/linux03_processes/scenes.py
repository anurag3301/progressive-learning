"""linux03 scenes. Terminal text comes from demo/out/ (the real run of demo/run.sh in WSL2 Ubuntu
24.04, kernel 6.18 WSL2, gcc 13.3). Shortened output and simplified code say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, gcc 13.3)"
SHORT = ENV + "  # shortened"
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


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def c_(lines, size=22, head=""):
    return code(lines, size, head=head, language="c")


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  03", 20, BLUE, weight="BOLD")
        big = T("Processes", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        p = tm(["minish$ echo hello world", "hello world"], 26, "minish  (the typed line is added)")
        q = T("where does it come from?", 28, YELLOW)
        r = row(chip("copy", GREEN, 24), chip("replace", YELLOW, 24), chip("wait", BLUE, 24), buff=0.6)
        fit(stack(kick, big, bar, p, q, r, buff=0.4), top=3.3)
        hide(p)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, GrowFromEdge(bar, LEFT))
        self.L(3, FadeIn(q))
        self.L(4)
        self.L(5)
        self.L(6, up(r))
        self.L(7)


class Recipe(Sec):
    SID = "recipe"

    def body(self):
        t = title("A recipe, and somebody cooking")
        a = box("recipe", 3.8, 1.5, YELLOW, size=30, sub="a program: a file on disk", subsize=18)
        b = box("cooking", 3.8, 1.5, GREEN, size=30, sub="a process: it's running", subsize=18)
        r = row(a, b, buff=2.0)
        own = row(*[chip(s, BLUE, 22) for s in ("its own memory", "its own open files", "its own place")], buff=0.4)
        ten = row(*[box("", 0.7, 0.7, GREEN) for _ in range(10)], buff=0.25)
        fit(stack(r, own, ten, buff=0.65))
        e = arrow(a, b, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[0]), FadeIn(a[1][0]))
        self.L(2)
        self.L(3, FadeIn(a[1][1]))
        self.L(4, GrowArrow(e), [FadeIn(b[0]), FadeIn(b[1][0])])
        self.L(5, FadeIn(b[1][1]))
        self.L(6, up(own))
        self.L(7, FadeIn(ten))
        self.L(8)


class Family(Sec):
    SID = "family"

    def body(self):
        t = title("One big family tree")
        a = box("1", 2.4, 0.85, YELLOW, size=28)
        d = T("...", 28, DIM)
        s = box("your shell", 3.4, 0.95, BLUE, size=24, sub="the parent", subsize=17)
        c = box("your command", 3.4, 0.95, GREEN, size=24, sub="the child", subsize=17)
        g = fit(stack(a, d, s, c, buff=0.5))
        e = arrow(s, c, how="down")
        n = T("PID: the process ID", 24, FG).next_to(c, RIGHT, buff=0.7)
        f = T("the very first process", 24, YELLOW).next_to(a, RIGHT, buff=0.7)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(n))
        self.L(2)
        self.L(3, FadeIn(s), GrowArrow(e))
        self.L(4, FadeIn(d))
        self.L(5, FadeIn(a))
        self.L(6, FadeIn(f))
        self.L(7)
        self.L(8, Indicate(c, color=GREEN))


class ForkIdea(Sec):
    SID = "fork_idea"

    def body(self):
        t = title("fork: suddenly there are two")
        a = box("cook", 3.4, 1.6, BLUE, size=30, sub="at step 5", subsize=22)
        b = box("cook", 3.4, 1.6, GREEN, size=30, sub="at step 5", subsize=22)
        r = row(a, b, buff=2.6)
        n = row(chip("same recipe", FG, 23), chip("same step", FG, 23), chip("same memories", FG, 23), buff=0.4)
        q = T("who is who?", 32, YELLOW)
        fit(stack(r, n, q, buff=0.65))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3, TransformFromCopy(a, b))
        self.L(4, FadeIn(n[0]), FadeIn(n[1]))
        self.L(5, FadeIn(n[2]))
        self.L(6)
        self.L(7, up(q))


FORK = ["pid_t pid = fork();", "if (pid == 0) {", "    x += 1;              // child", "    ...", "    exit(0);", "}",
        "waitpid(pid, NULL, 0);   // parent"]


class ForkCode(Sec):
    SID = "fork_code"

    def body(self):
        t = title("One call, two returns")
        c = c_(FORK, 24, "demo/forkbasic.c (shortened)")
        r = row(chip("child gets 0", GREEN, 24), chip("parent gets the child's number", BLUE, 24), buff=0.6)
        fit(stack(c, r, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2)
        self.L(3, up(r[0]))
        self.L(4, up(r[1]))
        self.L(5, Transform(h, hl(c.lines[1])))
        self.L(6, Transform(h, hl(VGroup(*c.lines[2:5]), GREEN)))
        self.L(7, Transform(h, hl(c.lines[6], BLUE)))
        self.L(8, FadeOut(h))


RUN = ["$ ./forkbasic", "before fork: pid=1408",
       "child : fork returned 0, pid=1410 ppid=1408, x=11 at 0x5dfc57b4a010",
       "parent: fork returned 1410, pid=1408, x=10 at 0x5dfc57b4a010"]


class ForkRun(Sec):
    SID = "fork_run"

    def body(self):
        t = title("Who printed what?")
        p = tm(RUN, 22)
        a = box("parent", 3.2, 1.2, BLUE, size=26, sub="1408", subsize=24)
        b = box("child", 3.2, 1.2, GREEN, size=26, sub="1410", subsize=24)
        r = row(a, b, buff=2.4)
        fit(stack(p, r, buff=0.7))
        e = arrow(a, b, how="right")
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1), FadeIn(a))
        self.L(2, [GrowArrow(e), FadeIn(b)])
        self.L(3, show(p, 2))
        self.L(4, Indicate(b, color=GREEN))
        self.L(5, show(p, 3), Indicate(a, color=BLUE))
        self.L(6)
        self.L(7)


class TwoX(Sec):
    SID = "two_x"

    def body(self):
        t = title("Same address, different values")
        p = tm(RUN[2:], 22)
        a = box("parent", 3.6, 1.6, BLUE, size=24, sub="x = 10", subsize=34)
        b = box("child", 3.6, 1.6, GREEN, size=24, sub="x = 11", subsize=34)
        n = T("0x5dfc57b4a010 in both", 24, YELLOW, mono=True)
        fit(stack(p, row(a, b, buff=1.6), n, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(b))
        self.L(4, FadeIn(a))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(a, color=BLUE), Indicate(b, color=GREEN))


def pages(c=DIM):
    return row(*[Rectangle(width=0.9, height=0.75, color=c, fill_color=c, fill_opacity=0.25, stroke_width=3)
                 for _ in range(6)], buff=0.12)


class CowIdea(Sec):
    SID = "cow_idea"

    def body(self):
        t = title("Copy only when you must")
        a = box("parent", 3.0, 0.9, BLUE, size=24).move_to([-3.4, 1.8, 0])
        b = box("child", 3.0, 0.9, GREEN, size=24).move_to([3.4, 1.8, 0])
        ps = pages().move_to([0, 0.1, 0])
        lab = T("memory pages", 20, DIM).next_to(ps, LEFT, buff=0.35)
        e1 = arrow(a, ps, BLUE, how="down")
        e2 = arrow(b, ps, GREEN, how="down")
        new = ps[4].copy().set_stroke(GREEN).set_fill(GREEN, 0.35).move_to([ps[4].get_x(), -1.0, 0])
        nl = T("the child's own copy", 20, GREEN).next_to(new, RIGHT, buff=0.3)
        n = chip("copy-on-write", YELLOW, 26).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(ps), FadeIn(lab))
        self.L(2)
        self.L(3, FadeIn(b))
        self.L(4, [GrowArrow(e1), GrowArrow(e2)])
        self.L(5)
        self.L(6, ps[4].animate.set_stroke(YELLOW))
        self.L(7, TransformFromCopy(ps[4], new), FadeIn(nl))
        self.L(8, up(n))


class CowDemo(Sec):
    SID = "cow_demo"

    def body(self):
        t = title("When is the memory copied?")
        full = 7.0
        rows = []
        for i, (n, v, c) in enumerate((("fork", 5.24, GREEN), ("first write", 226.9, RED), ("second write", 1.1, GREEN))):
            y = 1.9 - i * 0.85
            lab = T(n, 26, FG)
            lab.move_to([-3.3 - lab.width / 2, y, 0])
            b = Rectangle(width=max(full * v / 226.9, 0.05), height=0.5, color=c, fill_color=c, fill_opacity=0.8, stroke_width=0)
            b.move_to([-2.9 + b.width / 2, y, 0])
            rows.append((lab, b, T(f"{v} ms", 24, c).next_to(b, RIGHT, buff=0.2)))
        p = tm(["child : fork took 5.24 ms", "child : 1st write pass -> 65536 page faults, 226.9 ms",
                "child : 2nd write pass -> 0 page faults, 1.1 ms"], 21, SHORT)
        p.shift(UP * (BOT - p.get_bottom()[1]))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 0), [FadeIn(m) for m in rows[0]])
        self.L(3, FadeIn(rows[1][0]))
        self.L(4, [show(p, 1), GrowFromEdge(rows[1][1], LEFT)], FadeIn(rows[1][2]))
        self.L(5, Indicate(rows[1][1], color=RED))
        self.L(6, FadeIn(rows[2][0]))
        self.L(7, [show(p, 2), FadeIn(rows[2][1]), FadeIn(rows[2][2])])
        self.L(8)


class ExecIdea(Sec):
    SID = "exec_idea"

    def body(self):
        t = title("exec: a new recipe")
        out = Rectangle(width=6.4, height=2.6, color=GREEN, stroke_width=4)
        lab = T("process 1410", 24, GREEN)
        keep = row(*[chip(s, BLUE, 22) for s in ("same number", "same parent", "same open files")], buff=0.4)
        fit(stack(lab, out, keep, buff=0.35))
        old = box("the old program", 4.6, 1.3, DIM, size=26).move_to(out)
        new = box("the new program", 4.6, 1.3, YELLOW, size=26).move_to(out)
        self.add(t)
        self.L(0, [FadeIn(lab), Create(out)], FadeIn(old))
        self.L(1)
        self.L(2, Indicate(t, color=YELLOW))
        self.L(3)
        self.L(4, FadeOut(old), FadeIn(new))
        self.L(5, Indicate(out, color=GREEN))
        self.L(6)
        self.L(7, up(keep))
        self.L(8)


class Between(Sec):
    SID = "between"

    def body(self):
        t = title("The moment in between")
        a = box("fork", 2.6, 1.1, GREEN, size=28)
        m = box("get ready", 4.0, 1.1, YELLOW, size=26, sub="still our code, in the child", subsize=17)
        b = box("exec", 2.6, 1.1, BLUE, size=28)
        r = row(a, m, b, buff=1.1)
        p = tm(["$ echo hi > out.txt"], 26, "from the last video")
        n = chip("hook 1 now holds out.txt", YELLOW, 24)
        fit(stack(r, p, n, buff=0.65))
        e = [arrow(a, m, how="right"), arrow(m, b, how="right")]
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1)
        self.L(2, FadeIn(m))
        self.L(3, GrowArrow(e[0]))
        self.L(4, Indicate(m, color=YELLOW))
        self.L(5, FadeIn(p))
        self.L(6)
        self.L(7, up(n), GrowArrow(e[1]))
        self.L(8)


class Wait(Sec):
    SID = "wait"

    def body(self):
        t = title("wait: how did it go?")
        a = box("child", 2.8, 1.2, GREEN, size=26, sub="done", subsize=20)
        s = box("the note", 2.8, 1.2, YELLOW, size=26, sub="how it ended", subsize=18)
        b = box("parent", 2.8, 1.2, BLUE, size=26, sub="waiting", subsize=20)
        r = row(a, s, b, buff=1.2)
        p = tm(["exit(3)    status 0x0300: exited, code 3", "SIGKILL    status 0x0009: signal 9 (Killed)"], 23,
               "./status  (WSL2 Ubuntu 24.04)  # shortened")
        fit(stack(r, p, buff=0.8))
        e = [arrow(a, s, how="right"), arrow(s, b, how="right")]
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(b[0]), FadeIn(b[1][0]))
        self.L(1, FadeIn(a[0]), FadeIn(a[1][0]))
        self.L(2, FadeIn(b[1][1], run_time=0.8))
        self.L(3)
        self.L(4, FadeIn(a[1][1]), FadeIn(s))
        self.L(5, FadeIn(p), show(p, 0))
        self.L(6)
        self.L(7, show(p, 1))
        self.L(8, GrowArrow(e[0]), GrowArrow(e[1]))


class Zombie(Sec):
    SID = "zombie"

    def body(self):
        t = title("Nobody picked up the note")
        p = tm(["child 1423 has exited, the parent has not waited:", "    PID    PPID STAT COMMAND",
                "   1421    1368 S+   zombie", "   1423    1421 Z+   zombie",
                "waitpid -> exit code 7. After the wait:", "    PID    PPID STAT COMMAND",
                "   1421    1368 S+   zombie"], 22, SHORT)
        z = chip("Z is for zombie", RED, 26)
        fit(stack(p, z, buff=0.4))
        hide(p, 0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, up(z))
        self.L(4, FadeIn(p), show(p, 0, 4))
        self.L(5, Create(h := hl(p.lines[3], RED)))
        self.L(6, FadeOut(h), show(p, 4))
        self.L(7, show(p, 5, 7), FadeOut(z))
        self.L(8)


class Orphan(Sec):
    SID = "orphan"

    def body(self):
        t = title("The parent is gone")
        a = box("new parent", 3.4, 1.0, YELLOW, size=24, sub="further up the tree", subsize=17).move_to([0, 1.8, 0])
        b = box("parent", 3.0, 0.9, BLUE, size=24).move_to([-2.6, 0.0, 0])
        c = box("child", 3.0, 0.9, GREEN, size=24, sub="still running", subsize=17).move_to([0, -1.8, 0])
        e1 = Line(a.get_bottom() + LEFT * 0.6, b.get_top(), color=DIM, stroke_width=4)
        e2 = Line(b.get_bottom(), c.get_top() + LEFT * 0.6, color=DIM, stroke_width=4)
        e3 = arrow(a, c, YELLOW, how="down")
        n = T("an orphan", 26, RED).next_to(c, RIGHT, buff=0.5)
        self.add(t, b, c, e2)
        self.L(0)
        self.L(1, [b.animate.set_opacity(0.15), FadeOut(e2)])
        self.L(2, FadeIn(n))
        self.L(3)
        self.L(4, FadeIn(a), GrowArrow(e3))
        self.L(5)
        self.L(6, Indicate(a, color=YELLOW))
        self.L(7, FadeOut(n))


class ShellCode(Sec):
    SID = "shell_code"

    def body(self):
        t = title("The heart of a shell")
        c = c_(["pid_t pid = fork();", "if (pid == 0) {", "    execvp(argv[0], argv);", "    _exit(127);     // exec failed", "}",
                "int st;", "waitpid(pid, &st, 0);"], 24, "demo/minish.c (simplified)")
        r = row(chip("fork", GREEN, 26), chip("exec", YELLOW, 26), chip("wait", BLUE, 26), buff=0.7)
        fit(stack(c, r, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, Create(h := hl(c.lines[0], GREEN), run_time=0.8))
        self.L(4, Transform(h, hl(c.lines[2])))
        self.L(5, Transform(h, hl(c.lines[3], RED)))
        self.L(6, Transform(h, hl(c.lines[6], BLUE)))
        self.L(7, FadeOut(h))
        self.L(8, up(r))


class ShellRun(Sec):
    SID = "shell_run"

    def body(self):
        t = title("minish at work")
        p = tm(["minish$ hello world", "[pid 1478 exited with 0]", "...",
                "minish$ minish: nosuchcmd: No such file or directory", "[pid 1480 exited with 127]",
                "minish$ [pid 1481 killed by signal 15]"], 23, "./minish < input.txt  (the typed lines are not shown)  # shortened")
        n = chip("about forty lines of C", GREEN, 24)
        fit(stack(p, n, buff=0.5))
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0), show(p, 1, 3))
        self.L(2)
        self.L(3, show(p, 3, 5))
        self.L(4, Create(h := hl(p.lines[4])))
        self.L(5, FadeOut(h))
        self.L(6, show(p, 5))
        self.L(7)
        self.L(8, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("fork makes a copy", GREEN),
            ("memory is copied only when written", BLUE),
            ("exec puts a new program inside", YELLOW),
            ("wait picks up the result", PURPLE))], buff=0.25)
        n = T("Next: linux 04, signals", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
