"""arch08 scenes. Terminal and disassembly panels are read from demo/out.txt (the real run of
demo/run.sh on a small VPS); panels marked "shortened" leave lines out. Source panels are read from
the demo files. The shelves and the stack pictures are drawn from the values in that output."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, x86-64, gcc 13.3)"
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


def out(prefix, nth=0):
    """The output lines of the nth command of demo/out.txt that starts with prefix."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ "):
            break
        res.append(l.replace("\t", "    "))
    while res and res[-1].strip() == "":
        res.pop()
    return res


def pick(lines, *subs):
    """The first line containing each of subs."""
    return [next(l for l in lines if s in l) for s in subs]


def src(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.6, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def stroke(b, c):
    return b[0].animate.set_stroke(c)


def intro_card(n, name, lower):
    kick = T(f"SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  {n}", 20, BLUE, weight="BOLD")
    big = T(name, 54, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, lower, buff=0.5), top=3.3)
    return kick, big, bar


GDB = "gdb, one instruction at a time  # shortened"


def fn(name, nth=0):
    """Instructions of one function in demo/out.txt, without the padding."""
    a = [i for i, l in enumerate(OUT) if l.endswith(f"<{name}>:")][nth]
    res = []
    for l in OUT[a + 1:]:
        if not l.strip():
            break
        if "nop" not in l:
            res.append(l.expandtabs(8))
    return res


def asm(lines, size=22, head="objdump"):
    return code(lines, size, head=head, language="nasm")


def shelf(name, val=" ", c=BLUE, w=1.25, h=0.95):
    """A register drawn as a labelled shelf; [2] is the value on it."""
    r = Rectangle(width=w, height=h, color=c, fill_color="#1f232b", fill_opacity=1, stroke_width=3)
    n = T(name, 19, DIM, mono=True).next_to(r, DOWN, buff=0.12)
    return VGroup(r, n, T(str(val), 28, FG, weight="BOLD").move_to(r))


def plate(s, c=DIM, w=4.2, size=20):
    return box(s, w, 0.62, c, size=size)


def pile(*items):
    """Stack slots, top of the pile first."""
    return VGroup(*items).arrange(DOWN, buff=0.08)


class Intro(Sec):
    SID = "intro"

    def body(self):
        a, b = box("main", 3.2, 1.2, BLUE), box("a function", 3.2, 1.2, GREEN)
        r = row(a, b, buff=3.0)
        n = row(chip("how does a value get there?", YELLOW, 23), chip("how does it find its way back?", YELLOW, 23), buff=0.5)
        kick, big, bar = intro_card("08", "What happens in a function call", stack(r, n, buff=0.6))
        s, e = a.get_right(), b.get_left()
        go = Arrow(s + UP * 0.25, e + UP * 0.25, buff=0.15, color=BLUE, stroke_width=4)
        bk = Arrow(e + DOWN * 0.25, s + DOWN * 0.25, buff=0.15, color=GREEN, stroke_width=4)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, [FadeIn(a), FadeIn(b)], [GrowArrow(go), GrowArrow(bk)])
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(n[0]))
        self.L(6, up(n[1]))
        self.L(7, GrowFromEdge(bar, LEFT))
        self.L(8)


class Kitchen(Sec):
    SID = "kitchen"

    def body(self):
        t = title("Two cooks, one kitchen")
        m = box("morning cook", 3.2, 1.4, BLUE)
        k = box("the kitchen", 3.4, 1.4, YELLOW, sub="where do things go?", subsize=18)
        e = box("evening cook", 3.2, 1.4, GREEN)
        r = row(m, k, e, buff=1.0)
        ru = stack(chip("vegetables: left shelf", BLUE, 25), chip("soup: on the stove", GREEN, 25), chip("borrowed? put it back", PURPLE, 25), buff=0.22)
        fit(stack(r, ru, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(k))
        self.L(1, FadeIn(m), FadeIn(e))
        self.L(2)
        self.L(3, Indicate(k[1][1], color=YELLOW))
        self.L(4)
        self.L(5)
        self.L(6, up(ru[0]), 0.6, up(ru[1]))
        self.L(7, up(ru[2]))
        self.L(8)


class Contract(Sec):
    SID = "contract"

    def body(self):
        t = title("Two sides that never met")
        a = box("your program", 4.0, 1.5, BLUE, sub="compiled today", subsize=20)
        b = box("printf", 4.0, 1.5, PURPLE, sub="compiled long ago", subsize=20)
        r = row(a, b, buff=2.4)
        n = chip("the calling convention", YELLOW, 30)
        n2 = chip("an agreement, not checked by the processor", DIM, 23)
        fit(stack(r, n, n2, buff=0.6))
        ar = arrow(a, b, how="right")
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b), GrowArrow(ar))
        self.L(1, Indicate(a[1][1], color=BLUE))
        self.L(2, Indicate(b[1][1], color=PURPLE))
        self.L(3)
        self.L(4)
        self.L(5, up(n))
        self.L(6, up(n2))
        self.L(7)
        self.L(8)


REGS = ["rdi", "rsi", "rdx", "rcx", "r8", "r9"]


class Shelves(Sec):
    SID = "shelves"

    def body(self):
        t = title("Every argument has its place")
        s = row(*[shelf(n, i + 1, w=1.4, h=1.1) for i, n in enumerate(REGS)], buff=0.25)
        l1 = T("arguments", 24, BLUE)
        rx = shelf("rax", "result", GREEN, w=2.2, h=1.1)
        fit(stack(l1, s, rx, buff=0.5))
        for x in list(s) + [rx]:
            x[2].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(VGroup(x[0], x[1])) for x in s])
        self.L(2, FadeIn(l1))
        self.L(3, s[0][2].animate.set_opacity(1), s[1][2].animate.set_opacity(1))
        self.L(4)
        self.L(5, [x[2].animate.set_opacity(1) for x in s[2:]])
        self.L(6, FadeIn(VGroup(rx[0], rx[1])), rx[2].animate.set_opacity(1))
        self.L(7)


class Eight(Sec):
    SID = "eight"

    def body(self):
        t = title("Eight numbers, six shelves")
        f = fn("caller")
        ls = [next(l for l in f if s in l) for s in ("0x8", "r9d", "r8d", "ecx", "0x7", "edx", "esi", "edi")] + [next(l for l in f if "call" in l)]
        c = asm(ls, 21, "objdump: the call  # shortened")
        s = VGroup(*[shelf(n, i + 1, w=1.0, h=0.8) for i, n in enumerate(REGS)]).arrange_in_grid(rows=2, buff=(0.25, 0.3))
        p = pile(plate("7", YELLOW, 3.5), plate("8", YELLOW, 3.5))
        pl = T("the stack", 20, YELLOW)
        right = stack(s, stack(p, pl, buff=0.15), buff=0.5)
        fit(row(c, right, buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, FadeIn(s[0]), Create(h := hl(VGroup(c.lines[7], c.lines[6]), BLUE)), FadeIn(s[1]))
        self.L(4, FadeOut(h), [FadeIn(x) for x in s[2:]])
        self.L(5, [Create(h1 := hl(c.lines[4])), Create(h2 := hl(c.lines[0]))])
        self.L(6, FadeIn(p[1]), FadeIn(p[0]))
        self.L(7, FadeIn(pl))
        self.L(8)
        self.L(9)


class Freeze(Sec):
    SID = "freeze"

    def body(self):
        t = title("Stop right before the call")
        c = code(src("step.c", "long add3", "}") + [" "] + src("step.c", "long r = add3", "add3"), 22, head="demo/step.c  (excerpt)", language="c")
        g = tm(["=> 0x555555555194 <main+27>:   call   0x555555555149 <add3>", "rdi=10 rsi=20 rdx=30"], 21, head=GDB)
        assert "rdi=10 rsi=20 rdx=30" in OUT
        s = row(shelf("rdi", 10), shelf("rsi", 20), shelf("rdx", 30), buff=0.3)
        fit(stack(row(c, s, buff=0.9), g, buff=0.5))
        hide(g)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[5], BLUE)))
        self.L(3, FadeOut(h), FadeIn(g))
        self.L(4, show(g, 1))
        self.L(5, *[FadeIn(x, run_time=0.7) for x in s])
        self.L(6)
        self.L(7)
        self.L(8)


class Call(Sec):
    SID = "call"

    def body(self):
        t = title("One step later: inside the function")
        g = tm(["=> 0x555555555149 <add3>:      endbr64", "0x7fffffffe3b8: 0x555555555199 <main+32>"], 21, head=GDB)
        hide(g)
        old = plate("main's part of the pile", DIM, 5.2)
        bm = plate("the way back: main+32", YELLOW, 5.2)
        p = pile(bm, old)
        s = row(chip("1  leave a bookmark", YELLOW, 26), chip("2  jump", BLUE, 26), buff=0.8)
        fit(stack(g, p, s, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(g), FadeIn(old))
        self.L(1, show(g, 1), FadeIn(bm, shift=DOWN * 0.3))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, up(s[0]), up(s[1]))
        self.L(7)
        self.L(8)


class Ret(Sec):
    SID = "ret"

    def body(self):
        t = title("And home again")
        g = tm(["=> 0x555555555178 <add3+47>:   ret", "rax=60", "0x7fffffffe3b8: 0x555555555199 <main+32>", " ",
                "=> 0x555555555199 <main+32>:   mov    QWORD PTR [rbp-0x8],rax"], 21, head=GDB)
        hide(g)
        old = plate("main's part of the pile", DIM, 5.2)
        bm = plate("the way back: main+32", YELLOW, 5.2)
        p = pile(bm, old)
        rx = shelf("rax", 60, GREEN, w=1.6)
        r = row(p, rx, buff=1.4)
        fit(stack(g, r, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(g), [FadeIn(p)])
        self.L(1, show(g, 1), FadeIn(rx))
        self.L(2, show(g, 2), Indicate(bm, color=YELLOW))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(bm, shift=UP * 0.3), show(g, 3, 5))
        self.L(7)
        self.L(8)


class Arm(Sec):
    SID = "arm"

    def body(self):
        t = title("The same idea on ARM")
        s = row(*[shelf(f"x{i}", i + 1, w=1.15) for i in range(8)], buff=0.2)
        lr = shelf("x30", "way back", YELLOW, w=2.4)
        n = chip("calling somebody else? save x30 first", PURPLE, 25)
        nt = T("(the ARM code was compiled and read, not run)", 18, DIM)
        fit(stack(s, lr, n, nt, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(nt))
        self.L(2, FadeIn(VGroup(*s)))
        self.L(3)
        self.L(4, FadeIn(lr))
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class Borrow(Sec):
    SID = "borrow"

    def body(self):
        t = title("Borrowed? Put it back.")
        a = box("free for all", 5.0, 1.4, DIM, size=28, sub="may change in every call", subsize=20)
        b = box("only borrowed", 5.0, 1.4, PURPLE, size=28, sub="must come back unchanged", subsize=20)
        r = row(a, b, buff=0.9)
        s = row(chip("save it", PURPLE, 26), chip("use it", BLUE, 26), chip("put it back", PURPLE, 26), buff=0.9)
        x = chip("one of them: rbx", YELLOW, 26)
        fit(stack(r, s, x, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(a))
        self.L(4, FadeIn(b))
        self.L(5, up(s[0]), up(s[1]))
        self.L(6, up(s[2]))
        self.L(7, up(x))
        self.L(8)


class TwoHelpers(Sec):
    SID = "two_helpers"

    def body(self):
        t = title("Two helpers that double a number")

        def f(name, head):
            ls = Path("demo/clobber.S").read_text(encoding="utf-8").splitlines()
            i = ls.index(next(l for l in ls if l.startswith(name + ":")))
            j = next(k for k in range(i, len(ls)) if "ret" in ls[k].split("#")[0].split())
            return asm([l.split("#")[0].rstrip() for l in ls[i:j + 1]], 23, head)

        g, b = f("good_twice", "clobber.S  (comments cut)"), f("bad_twice", "clobber.S  (comments cut)")
        gl, bl = chip("saves rbx, puts it back", GREEN, 23), chip("just takes rbx", RED, 23)
        n = chip("7 -> 14, both times", BLUE, 24)
        fit(stack(row(stack(g, gl), stack(b, bl), buff=1.2, aligned_edge=UP), n, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(g), FadeIn(b))
        self.L(1)
        self.L(2, [Create(h1 := hl(g.lines[2])), Create(h2 := hl(b.lines[1]))])
        self.L(3, [FadeOut(h1), FadeOut(h2)], [Create(hl(g.lines[1], GREEN)), Create(hl(g.lines[4], GREEN))], up(gl))
        self.L(4, up(bl))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(bl, color=RED))
        self.L(9)
        self.L(10)


class Innocent(Sec):
    SID = "innocent"

    def body(self):
        t = title("A normal function that trusts its helper")
        c = code([l.split("   /*")[0].rstrip() for l in src("clobber_main.c", "long total", "}")], 23, head="demo/clobber_main.c  (excerpt)", language="c")
        rb = shelf("rbx", 1000, PURPLE, w=1.9, h=1.1)
        o = tm(["$ ./clobber"] + out("./clobber")[:2], 24)
        hide(o)
        fit(stack(row(c, rb, buff=1.2), o, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])), Transform(h, hl(c.lines[2])))
        self.L(2, FadeOut(h))
        self.L(3, FadeIn(rb))
        self.L(4)
        self.L(5, FadeIn(o), show(o, 1))
        self.L(6, show(o, 2), Create(hl(o.lines[2], RED)))
        self.L(7)


class WhyWrong(Sec):
    SID = "why_wrong"

    def body(self):
        t = title("Where does 21 come from?")
        rb = shelf("rbx", 1000, PURPLE, w=2.6, h=1.4)
        rx = shelf("rax", 14, GREEN, w=2.6, h=1.4)
        r = row(rb, T("+", 44), rx, T("=", 44), T("21", 60, RED, weight="BOLD"), buff=0.7)
        n = chip("no crash, no warning, just a wrong number", RED, 26)
        fit(stack(r, n, buff=1.0))
        seven = T("7", 28 * 1.0, RED, weight="BOLD").move_to(rb[2])
        self.add(t)
        self.L(0, FadeIn(r[4]))
        self.L(1, FadeIn(rb))
        self.L(2, [FadeOut(rb[2]), FadeIn(seven)])
        self.L(3, FadeIn(rx))
        self.L(4, FadeIn(r[1]))
        self.L(5, FadeIn(r[3]), Indicate(r[4], color=RED))
        self.L(6, up(n))
        self.L(7)
        self.L(8)


def frame(name, c):
    return box(name + "'s frame", 5.0, 1.0, c, size=24, sub="bookmark, local variables", subsize=18)


class Frames(Sec):
    SID = "frames"

    def body(self):
        t = title("Everybody has a part of the pile")
        fr = stack(frame("inner", GREEN), frame("middle", BLUE), frame("main", PURPLE), buff=0.65)
        n = T("each arrow leads to the caller", 24, YELLOW)
        fit(row(fr, n, buff=1.2))
        a = [Arrow(fr[i].get_bottom(), fr[i + 1].get_top(), buff=0.05, color=YELLOW, stroke_width=5) for i in range(2)]
        self.add(t)
        self.L(0)
        self.L(1, *[FadeIn(f, run_time=0.8) for f in reversed(fr)])
        self.L(2)
        self.L(3)
        self.L(4, GrowArrow(a[0]))
        self.L(5, GrowArrow(a[1]))
        self.L(6, up(n))
        self.L(7)


class Walk(Sec):
    SID = "walk"

    def body(self):
        t = title("Following the chain ourselves")
        c = code(src("walk.c", "for (int i", "    }", 4), 21, head="demo/walk.c  (excerpt)", language="c")
        o = tm(["$ ./walk"] + out("./walk")[:3], 22, head=SHORT)
        hide(o)
        fit(stack(c, o, buff=0.5))
        nm = [chip(s, k, 20) for s, k in (("inner", GREEN), ("middle", BLUE), ("main", PURPLE))]
        for i, x in enumerate(nm):
            x.scale_to_fit_height(0.34).next_to(o, RIGHT, buff=0.3).set_y(o.lines[i + 1].get_y())
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(c.lines[2])))
        self.L(4, Transform(h, hl(c.lines[1])))
        self.L(5, [FadeOut(h), FadeIn(o)], show(o, 1, 4))
        self.L(6)
        self.L(7, *[FadeIn(x, run_time=0.8) for x in nm])
        self.L(8)
        self.L(9)
        self.L(10)


class Backtrace(Sec):
    SID = "backtrace"

    def body(self):
        t = title("You have seen this before")
        l = stack(*[box(s, 4.2, 0.75, k, size=24) for s, k in (("inner", GREEN), ("middle", BLUE), ("main", PURPLE))], buff=0.55)
        n = chip("a backtrace: who called me?", YELLOW, 27)
        w = chip("no arrows? then extra tables in the file help", DIM, 23)
        fit(row(l, stack(n, w, buff=0.6), buff=1.0))
        a = [Line(l[i].get_bottom(), l[i + 1].get_top(), color=DIM, stroke_width=4) for i in range(2)]
        lab = [T("called by", 17, DIM).next_to(x, RIGHT, buff=0.15) for x in a]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(l[0]))
        self.L(2, [FadeIn(a[0]), FadeIn(lab[0]), FadeIn(l[1])], [FadeIn(a[1]), FadeIn(lab[1]), FadeIn(l[2])])
        self.L(3, up(n))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(w))
        self.L(8, Indicate(n, color=YELLOW))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("To remember")
        items = [("a call is an agreement", YELLOW), ("fixed places for arguments and result", BLUE),
                 ("call leaves a bookmark, ret follows it", GREEN), ("borrowed registers go back unchanged", PURPLE),
                 ("the bookmarks tell you how you got here", GREEN)]
        cs = stack(*[chip(s, c, 25) for s, c in items], buff=0.22)
        nx = chip("next: one instruction, the work of eight", FG, 23)
        fit(stack(cs, nx, buff=0.5))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(cs[i]))
        self.L(6)
        self.L(7, up(nx))
        self.L(8)
