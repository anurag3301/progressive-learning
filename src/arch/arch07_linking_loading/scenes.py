"""arch07 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a small
VPS); a command line is shortened where the panel head says so. Code panels are read from the demo
files. The recipe, phone book and table pictures are hand-drawn."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3, glibc 2.39)"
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


class Intro(Sec):
    SID = "intro"

    def body(self):
        p = box("a tiny program", 4.0, 1.2, BLUE, sub="prints one line")
        q = box("?", 4.0, 1.2, YELLOW, size=34, sub="the code that prints")
        r = row(p, q, buff=2.0)
        n = chip("where does the missing piece come from?", YELLOW, 26)
        kick, big, bar = intro_card("07", "Linking and loading", stack(r, n, buff=0.5))
        a = arrow(p, q, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(p))
        self.L(1, FadeIn(q))
        self.L(2)
        self.L(3)
        self.L(4, GrowArrow(a), up(n))
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6)
        self.L(7)


class Cook(Sec):
    SID = "cook"

    def body(self):
        t = title("Copy the recipe, or name the cookbook?")

        def letter(h, last, c):
            r = Rectangle(width=4.0, height=h, color=c, fill_color="#1f232b", fill_opacity=1, stroke_width=3)
            tx = stack(T("chop, boil, stir", 20, DIM), last, buff=0.3).move_to(r)
            return VGroup(r, tx)

        l1 = letter(3.4, stack(T("the whole sauce recipe:", 20, YELLOW), *[T(s, 18, DIM) for s in
                    ("tomatoes ...", "garlic ...", "salt ...", "one hour ...")], buff=0.15), YELLOW)
        l2 = letter(1.7, T("sauce: see blue cookbook", 20, BLUE), GREEN)
        bk = box("blue cookbook", 3.0, 1.7, BLUE, size=22, sub="on the shelf", subsize=18)
        k = chip("a library", BLUE, 24)
        r = row(l1, l2, bk, buff=0.8)
        fit(r)
        k.next_to(bk, DOWN, buff=0.35)
        a = arrow(l2, bk, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(l1))
        self.L(4)
        self.L(5, FadeIn(l2))
        self.L(6)
        self.L(7, FadeIn(bk), GrowArrow(a))
        self.L(8)
        self.L(9, up(k))


class TwoBuilds(Sec):
    SID = "two_builds"

    def body(self):
        t = title("The same program, built twice")
        sz = out("gcc -O2 hello.c -o hello_dyn")
        p = tm(["$ gcc -O2 hello.c -o hello_dyn", sz[0], "$ gcc -O2 -static hello.c -o hello_static", sz[1]], 23,
               head=ENV + "  # shortened: size, name")
        b1 = Rectangle(width=0.2, height=0.5, color=GREEN, fill_color=GREEN, fill_opacity=0.7, stroke_width=0)
        b2 = Rectangle(width=0.2 * 785336 / 15960, height=0.5, color=YELLOW, fill_color=YELLOW, fill_opacity=0.7, stroke_width=0)
        n1, n2 = T("dynamic", 22, GREEN), T("static", 22, YELLOW)
        bars = VGroup(row(n1, b1, buff=0.3), row(n2, b2, buff=0.3)).arrange(DOWN, buff=0.35)
        b1.align_to(b2, LEFT)
        n1.next_to(b1, LEFT, buff=0.3)
        fit(stack(p, bars, buff=0.7))
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(p[0]), FadeIn(p[1][0]))
        self.L(1, show(p, 0))
        self.L(2, show(p, 1), GrowFromEdge(b1, LEFT))
        self.L(3, show(p, 2))
        self.L(4)
        self.L(5, show(p, 3), GrowFromEdge(b2, LEFT))
        self.L(6)
        self.L(7, up(n2))
        self.L(8, up(n1))


class Which(Sec):
    SID = "which"

    def body(self):
        t = title("Which one is better?")
        s = box("static", 5.2, 1.0, YELLOW, size=28)
        d = box("dynamic", 5.2, 1.0, GREEN, size=28)
        s1, s2 = chip("one file, needs nobody", GREEN, 23), chip("a fix means: build it again", RED, 23)
        d1, d2 = chip("fix the library once", GREEN, 23), chip("programs share one copy", GREEN, 23)
        fit(row(stack(s, s1, s2), stack(d, d1, d2), buff=1.2))
        self.add(t)
        self.L(0, [FadeIn(s), FadeIn(d)])
        self.L(1, up(s1))
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, up(s2))
        self.L(6, up(d1))
        self.L(7, up(d2))
        self.L(8, Indicate(d, color=GREEN))
        self.L(9)


class Loader(Sec):
    SID = "loader"

    def body(self):
        t = title("The helper that runs first")
        p = box("your program", 3.4, 1.5, BLUE, sub="note: I need libc", subsize=20)
        l = box("the loader", 3.0, 1.5, PURPLE, sub="ld.so", subsize=20)
        b = box("the library", 3.0, 1.5, GREEN, sub="libc", subsize=20)
        r = row(p, l, b, buff=1.4)
        st = row(chip("1  find", PURPLE, 24), chip("2  connect", PURPLE, 24), chip("3  run main", BLUE, 24), buff=0.7)
        fit(stack(r, st, buff=1.1))
        a1, a2 = arrow(p, l, how="right"), arrow(l, b, how="right")
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Indicate(p[1][1], color=YELLOW))
        self.L(2)
        self.L(3, FadeIn(l), GrowArrow(a1))
        self.L(4)
        self.L(5, [FadeIn(b), GrowArrow(a2)], up(st[0]))
        self.L(6, up(st[1]))
        self.L(7, up(st[2]))
        self.L(8)
        self.L(9)


class OurLib(Sec):
    SID = "our_lib"

    def body(self):
        t = title("Our own little library")
        g = code([l.split("     //")[0] for l in src("greet.c", "void greet", "}")], 21, head="demo/greet.c  (excerpt)", language="c", max_w=7.0)
        a = code(src("app.c", "int main", "}"), 21, head="demo/app.c  (excerpt)", language="c", max_w=5.2)
        f1, f2 = chip("libgreet.so.1", GREEN, 24), chip("app", BLUE, 24)
        top = row(g, a, buff=0.6)
        files = row(f1, f2, buff=0.5)
        fit(stack(top, files, buff=0.6))
        folder = hl(files, DIM, buff=0.2)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g))
        self.L(2, Create(h := hl(VGroup(*g.lines[1:5]))))
        self.L(3, FadeOut(h), up(f1))
        self.L(4, FadeIn(a))
        self.L(5)
        self.L(6, Create(hl(a.lines[1], BLUE)))
        self.L(7, up(f2), Create(folder))
        self.L(8)


class NotFound(Sec):
    SID = "not_found"

    def body(self):
        t = title("It builds. It doesn't start.")
        e = out("gcc -O2 app.c -L. -lgreet -o app")[0]
        i = e.index("libgreet.so.1")
        p = tm(["$ gcc -O2 app.c -L. -lgreet -o app", "$ ./app", e[:i].rstrip(), "    " + e[i:]], 22,
               head=ENV + "  # long line wrapped")
        ld = box("the linker", 4.6, 1.2, BLUE, sub="was told: look in this folder", subsize=18)
        so = box("the loader", 4.6, 1.2, PURPLE, sub="has its own list", subsize=18)
        r = row(ld, so, buff=1.2)
        fit(stack(p, r, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2, 4), Create(h := hl(VGroup(*p.lines[2:4]), RED)))
        self.L(3)
        self.L(4)
        self.L(5, FadeOut(h), Create(h2 := hl(p.lines[0], BLUE)), FadeIn(ld))
        self.L(6, FadeOut(h2), FadeIn(so))
        self.L(7)
        self.L(8, Indicate(so, color=PURPLE))
        self.L(9)
        self.L(10)


class Hint(Sec):
    SID = "hint"

    def body(self):
        t = title("Tell the loader where to look")
        a = tm(["$ LD_LIBRARY_PATH=. ./app"] + out("LD_LIBRARY_PATH=. ./app"), 23)
        o = out("gcc -O2 app.c -L. -lgreet -Wl,-rpath")
        b = tm(["$ gcc -O2 app.c -L. -lgreet -Wl,-rpath,'$ORIGIN' -o app", "$ readelf -d app"] + pick(o, "RUNPATH") + ["$ ./app", o[-1]], 22, head=SHORT)
        n = chip("$ORIGIN = the folder where the program lives", GREEN, 24)
        fit(stack(a, b, n, buff=0.35))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, show(a, 1))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(b))
        self.L(7, show(b, 1, 3), Create(hl(b.lines[2])))
        self.L(8, up(n))
        self.L(9, show(b, 3, 5))


class Search(Sec):
    SID = "search"

    def body(self):
        t = title("Let the loader think out loud")
        p = tm(["$ LD_DEBUG=libs ./app"] + out("LD_DEBUG=libs ./app")[:7], 23, head=SHORT)
        fit(p)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1))
        self.L(4, show(p, 2, 4))
        self.L(5, show(p, 4), Create(h := hl(p.lines[4], GREEN)))
        self.L(6, FadeOut(h), show(p, 5))
        self.L(7, show(p, 6, 8), Create(hl(p.lines[7], GREEN)))
        self.L(8)
        self.L(9)


class Where(Sec):
    SID = "where"

    def body(self):
        t = title("What's the address today?")
        p = box("our program", 3.4, 1.3, BLUE, sub="calls puts", subsize=20)
        mem = Rectangle(width=3.0, height=4.4, color=DIM, stroke_width=2)
        ml = T("memory", 20, DIM)
        q = chip("where is puts?", YELLOW, 26)
        bk = box("a phone book", 3.4, 1.0, YELLOW, size=24)
        left = stack(p, q, bk, buff=0.5)
        g = fit(row(left, stack(ml, mem, buff=0.15), buff=2.6))
        ys = [1.2, -1.3, 0.1]
        lib = [box("libc", 2.4, 0.9, GREEN, size=24, sub=s, subsize=16).move_to([mem.get_x(), mem.get_y() + y, 0])
               for y, s in zip(ys, ("one run", "the next run", "and the next"))]
        self.add(t)
        self.L(0, [FadeIn(mem), FadeIn(ml), FadeIn(lib[0])])
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, up(q))
        self.L(4, [FadeOut(lib[0]), FadeIn(lib[1])], 0.4, [FadeOut(lib[1]), FadeIn(lib[2])])
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, up(bk))


class Table(Sec):
    SID = "table"

    def body(self):
        t = title("A small table of addresses")
        c = box("our code", 3.0, 1.6, BLUE, sub="call puts", subsize=22)
        g = box("the table (GOT)", 3.6, 1.6, YELLOW, sub="puts: its address", subsize=22)
        l = box("libc", 3.0, 1.6, GREEN, sub="puts lives here", subsize=22)
        r = row(c, g, l, buff=1.5)
        ld = box("the loader", 3.0, 0.8, PURPLE)
        n = chip("never changes, so it can be shared", BLUE, 23)
        fit(stack(ld, r, n, buff=0.7))
        a1, a2, a3 = arrow(c, g, how="right"), arrow(g, l, how="right"), arrow(ld, g, PURPLE, how="down")
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(g))
        self.L(2)
        self.L(3, FadeIn(l))
        self.L(4, GrowArrow(a1), GrowArrow(a2))
        self.L(5, FadeIn(ld), GrowArrow(a3))
        self.L(6, up(n))
        self.L(7)
        self.L(8)


GDB = "gdb -q -batch -ex 'break main' -ex run -ex \"x/a &'puts@got.plt'\""


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("Lazy: look it up when it's needed")
        o = out(GDB + " -ex 'break after'")
        l1 = T("before the first call", 22, DIM)
        l2 = T("after the first call", 22, DIM)
        p1, p2 = tm([o[0]], 23, head="gdb: the table's entry for puts"), tm([o[1]], 23, head="gdb: the same entry")
        n1, n2 = chip("back into our program: ask the loader", YELLOW, 23), chip("the real puts, in libc", GREEN, 23)
        fit(stack(stack(l1, p1, n1, buff=0.2), stack(l2, p2, n2, buff=0.2), buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(l1))
        self.L(3, FadeIn(p1))
        self.L(4, up(n1))
        self.L(5, FadeIn(l2), FadeIn(p2))
        self.L(6, up(n2))
        self.L(7)
        self.L(8)


class Eager(Sec):
    SID = "eager"

    def body(self):
        t = title("Eager: fill it all in at the start")
        o = [l for l in out(GDB + " ./now")]
        p = tm(o, 23, head="gdb: the normal build, at the start of main")
        n1 = chip("already the real puts", GREEN, 24)
        s = row(box("fill the table", 3.2, 1.0, PURPLE), box("lock it", 3.2, 1.0, RED), box("run main", 3.2, 1.0, BLUE), buff=1.0)
        fit(stack(p, n1, s, buff=0.6))
        a = [arrow(s[0], s[1], how="right"), arrow(s[1], s[2], how="right")]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, up(n1))
        self.L(4, FadeIn(s[0]))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, GrowArrow(a[0]), FadeIn(s[1]))
        self.L(9, GrowArrow(a[1]), FadeIn(s[2]))


class FirstWins(Sec):
    SID = "first_wins"

    def body(self):
        t = title("The first match wins")
        spy = box("our library", 3.2, 1.3, PURPLE, sub="has a malloc", subsize=20)
        rest = [box("the program", 3.0, 1.3, BLUE, sub=" ", subsize=20), box("libgreet", 2.6, 1.3, DIM, sub=" ", subsize=20),
                box("libc", 2.6, 1.3, GREEN, sub="has a malloc", subsize=20)]
        r = row(spy, *rest, buff=0.35)
        q = chip("who has malloc?", YELLOW, 26)
        n = chip("LD_PRELOAD puts us at the front", PURPLE, 26)
        fit(stack(q, r, n, buff=0.8))
        q.set_x(rest[0].get_x())
        q2 = q.copy().set_x(spy.get_x())
        h = hl(rest[0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(VGroup(*rest)), up(q), Create(h))
        self.L(2, Transform(h, hl(rest[1])), Transform(h, hl(rest[2], GREEN)))
        self.L(3)
        self.L(4, FadeOut(h))
        self.L(5, FadeIn(spy, shift=RIGHT * 0.3), up(n))
        self.L(6, Indicate(spy[1][1], color=PURPLE))
        self.L(7)
        self.L(8, Transform(q, q2), Create(hl(spy, GREEN)))
        self.L(9)


class Spy(Sec):
    SID = "spy"

    def body(self):
        t = title("A malloc that counts")
        ls = Path("demo/mallocspy.c").read_text(encoding="utf-8").splitlines()
        i = next(k for k, l in enumerate(ls) if l.startswith("void *malloc"))
        m = ls[i:]
        body = [m[0]] + [l.split(";")[0] + ";" for l in pick(m, "dlsym(RTLD_NEXT, \"malloc\")")]
        body[1] = "    " + body[1].strip()
        body += pick(m, "= real_malloc(size)", "n_malloc++") + ["    return p;", "}"]
        c = code(body, 23, head="demo/mallocspy.c  (shortened)", language="c")
        s = row(chip("find the real one", YELLOW, 24), chip("call it", BLUE, 24), chip("count", GREEN, 24), buff=0.6)
        fit(stack(c, s, buff=0.8))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, Create(h := hl(c.lines[1])), up(s[0]))
        self.L(3, Transform(h, hl(c.lines[2], BLUE)), up(s[1]))
        self.L(4, Transform(h, hl(VGroup(*c.lines[3:5]), GREEN)), up(s[2]))
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7)


class SpyRun(Sec):
    SID = "spy_run"

    def body(self):
        t = title("Spying on real programs")
        a = tm(["$ SPY_VERBOSE=1 LD_PRELOAD=./mallocspy.so ./app"] + out("SPY_VERBOSE=1")[:3], 21, head=SHORT)
        b = tm(["$ LD_PRELOAD=./mallocspy.so ls / > /dev/null"] + out("LD_PRELOAD=./mallocspy.so ls"), 21)
        c = tm(["$ LD_PRELOAD=./mallocspy.so ./hello_static"] + out("LD_PRELOAD=./mallocspy.so ./hello_static")[:1], 21)
        fit(stack(a, b, c, buff=0.25, aligned_edge=LEFT))
        for p in (a, b, c):
            hide(p)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, show(a, 1, 4), Create(h := hl(a.lines[1])))
        self.L(2, Transform(h, hl(a.lines[2])))
        self.L(3)
        self.L(4, FadeOut(h), FadeIn(b))
        self.L(5, show(b, 1), Create(h2 := hl(b.lines[1], GREEN)))
        self.L(6)
        self.L(7, FadeOut(h2))
        self.L(8, FadeIn(c))
        self.L(9, show(c, 1))
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("To remember")
        items = [("static: the library is copied in", YELLOW), ("dynamic: a note, and the loader does the rest", GREEN),
                 ("cannot find a library? LD_DEBUG=libs", PURPLE), ("library calls go through a table of addresses", BLUE),
                 ("the first match wins: LD_PRELOAD", PURPLE)]
        cs = stack(*[chip(s, c, 25) for s, c in items], buff=0.22)
        nx = chip("next: one function call, very closely", FG, 23)
        fit(stack(cs, nx, buff=0.5))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(cs[i]))
        self.L(6)
        self.L(7, up(nx))
        self.L(8)
