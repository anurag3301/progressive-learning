"""tools06 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, git 2.43.0). The object ids on the diagrams are the real ones, cut to six digits."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, hl, term, title

ENV = "bash  (small VPS: Ubuntu 24.04, git 2.43.0)"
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
    """The nth command of demo/out.txt that starts with prefix, plus its output (blank lines dropped)."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ "):
            break
        if l.strip():
            res.append(l.replace("\t", "  "))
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


def ticket(s, color=YELLOW, size=26):
    return chip(s, color, size)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  06", 20, BLUE, weight="BOLD")
        big = T("What git commit really does", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = box("git commit", 3.6, 1.2, BLUE, size=28)
        q = box("?", 2.2, 1.2, YELLOW, size=40)
        r = row(c, q, buff=2.0)
        p = row(*[chip(s, col, 24) for s, col in (("content", BLUE), ("names", GREEN), ("snapshot", PURPLE), ("label", YELLOW))], buff=0.4)
        fit(stack(kick, big, bar, r, p, buff=0.5), top=3.3)
        a = arrow(c, q, how="right")
        self.L(0, FadeIn(c))
        self.L(1, GrowArrow(a, run_time=0.8), FadeIn(q, run_time=0.6))
        self.L(2)
        self.L(3, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)])
        self.L(4)
        self.L(5, FadeIn(p))
        self.L(6)
        self.L(7)


class Cloakroom(Sec):
    SID = "cloakroom"

    def body(self):
        t = title("A cloakroom for bytes")
        a = box("your coat", 3.0, 1.3, BLUE, size=26)
        b = box("cloakroom", 3.6, 1.3, PURPLE, size=26)
        c = box("ticket", 3.0, 1.3, YELLOW, size=26)
        r = row(a, b, c, buff=1.4)
        r2 = row(box("bytes", 3.0, 1.0, BLUE, size=26), box("git", 3.6, 1.0, PURPLE, size=26), box("hash", 3.0, 1.0, YELLOW, size=26), buff=1.4)
        n = chip("same content, same ticket, on every computer", GREEN, 25)
        fit(stack(r, r2, n, buff=0.6))
        ar = [arrow(x, y, how="right") for x, y in ((a, b), (b, c), (r2[0], r2[1]), (r2[1], r2[2]))]
        self.add(t)
        self.L(0, FadeIn(b))
        self.L(1, FadeIn(a), GrowArrow(ar[0]))
        self.L(2, GrowArrow(ar[1]), FadeIn(c))
        self.L(3)
        self.L(4, FadeIn(r2[1]))
        self.L(5, [FadeIn(r2[0]), GrowArrow(ar[2])], [GrowArrow(ar[3]), FadeIn(r2[2])])
        self.L(6)
        self.L(7, Create(h := hl(r2[2])))
        self.L(8, Transform(h, hl(r2[0], BLUE)))
        self.L(9, FadeOut(h))
        self.L(10, up(n))
        self.L(11)


class Blob(Sec):
    SID = "blob"

    def body(self):
        t = title("The first coat: hello")
        p = tm(cmd("echo 'hello' | git hash-object"), 23)
        b = box("blob", 4.4, 1.5, BLUE, size=30, sub="hello", subsize=26)
        k = ticket("ce0136", size=30)
        r = row(k, b, buff=1.2)
        fit(stack(p, r, buff=1.0))
        a = arrow(k, b, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(p))
        self.L(4, show(p, 1))
        self.L(5, Create(h := hl(p.lines[1][:6])))
        self.L(6, FadeOut(h), FadeIn(k))
        self.L(7)
        self.L(8, GrowArrow(a, run_time=0.8), FadeIn(b))
        self.L(9)
        self.L(10)


class Hash(Sec):
    SID = "hash"

    def body(self):
        t = title("Checking the fingerprint")
        lab, con = box("blob 6", 3.0, 1.1, YELLOW, size=30), box("hello", 3.0, 1.1, BLUE, size=30)
        r = VGroup(lab, con).arrange(RIGHT, buff=0.08)
        a = tm(cmd("echo 'hello' | git hash-object"), 22)
        b = tm(cmd("printf 'blob 6"), 22)
        fit(stack(r, b, a, buff=0.65))
        l1 = T("label", 20, YELLOW).next_to(lab, DOWN, buff=0.12)
        l2 = T("content", 20, BLUE).next_to(con, DOWN, buff=0.12)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(con), FadeIn(l2)])
        self.L(2, [FadeIn(lab), FadeIn(l1)])
        self.L(3, Indicate(lab, color=YELLOW))
        self.L(4, Create(h := hl(r, GREEN, 0.12)))
        self.L(5, FadeOut(h), FadeIn(b))
        self.L(6, show(b, 1), FadeIn(a))
        self.L(7, [Create(hl(a.lines[1], GREEN)), Create(hl(VGroup(*b.lines[1][:40]), GREEN))])
        self.L(8)
        self.L(9)


class Disk(Sec):
    SID = "disk"

    def body(self):
        t = title("Where it lives on disk")
        p = tm(cmd("find .git/objects"), 23)
        f = row(box("ce", 1.8, 1.0, YELLOW, size=28, sub="folder", subsize=17), box("013625...", 4.2, 1.0, BLUE, size=28, sub="file", subsize=17), buff=0.4)
        q = tm(cmd("git cat-file -p ce0136"), 23)
        fit(stack(p, f, q, buff=0.55))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 1))
        self.L(3, Create(h := hl(p.lines[1])))
        self.L(4, FadeOut(h), FadeIn(f[0]), FadeIn(f[1]))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(q))
        self.L(8, show(q, 1), Create(hl(q.lines[1], GREEN)))
        self.L(9)
        self.L(10)


class Tree(Sec):
    SID = "tree"

    def body(self):
        t = title("A tree gives it a name")
        p = tm(cmd("git update-index"), 20)
        w = tm(cmd("git write-tree"), 20)
        c = tm(cmd("git cat-file -p aaa96c"), 20)
        tr = box("tree", 3.6, 1.0, GREEN, size=26, sub="hello.txt", subsize=19)
        bl = box("blob", 3.6, 1.0, BLUE, size=26, sub="hello", subsize=19)
        r = row(tr, bl, buff=2.0)
        fit(stack(r, stack(p, w, c, buff=0.22, aligned_edge=LEFT), buff=0.35))
        a = arrow(tr, bl, how="right")
        hide(w)
        hide(c)
        self.add(t)
        self.L(0, FadeIn(bl))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(tr))
        self.L(4, GrowArrow(a))
        self.L(5, FadeIn(p))
        self.L(6, FadeIn(w))
        self.L(7, show(w, 1))
        self.L(8, FadeIn(c, run_time=0.8))
        self.L(9, show(c, 1))
        self.L(10, Create(h := hl(VGroup(*c.lines[1][10:50])), run_time=0.8))
        self.L(11, Transform(h, hl(VGroup(*c.lines[1][-9:]), GREEN), run_time=0.8))
        self.L(12, FadeOut(h))
        self.L(13)


class Commit(Sec):
    SID = "commit"

    def body(self):
        t = title("The commit: a small note")
        p = tm(cmd("echo 'first commit"), 21)
        c = tm(cmd("git cat-file -p 0e705a"), 21, SHORT.replace("shortened", "blank line dropped"))
        n = chip("not a list of changes, but a complete picture", GREEN, 24)
        fit(stack(p, c, n, buff=0.4))
        hide(p)
        hide(c)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(p))
        self.L(5, show(p, 1))
        self.L(6, FadeIn(c, run_time=0.8))
        self.L(7, show(c, 1, 5))
        self.L(8, Create(h := hl(c.lines[1])))
        self.L(9, Transform(h, hl(c.lines[2])))
        self.L(10, Transform(h, hl(c.lines[4])))
        self.L(11, FadeOut(h))
        self.L(12)
        self.L(13, up(n))
        self.L(14)


class Lost(Sec):
    SID = "lost"

    def body(self):
        t = title("Where is my commit?")
        p = tm(cmd("git log --oneline main")[:2], 19, SHORT)
        room = box("cloakroom", 7.0, 1.7, PURPLE, size=22, sub=" ", subsize=34)
        lab = box("main ?", 2.6, 1.0, YELLOW, size=28)
        r = row(lab, room, buff=1.6)
        fit(stack(p, r, buff=1.0))
        room[1][0].move_to([room.get_x(), room.get_top()[1] - 0.35, 0])
        room[1].remove(room[1][1])
        cm = chip("commit 0e705a", BLUE, 26).move_to([room.get_x(), room.get_y() - 0.25, 0])
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2)
        self.L(3, FadeIn(room), FadeIn(cm))
        self.L(4)
        self.L(5, Indicate(cm, color=YELLOW))
        self.L(6)
        self.L(7)
        self.L(8, up(lab))
        self.L(9)


class Branch(Sec):
    SID = "branch"

    def body(self):
        t = title("A branch is a tiny file")
        u = tm(cmd("git update-ref refs/heads/main 0e705a") + cmd("git log --oneline", 1), 21)
        c = tm(cmd("cat .git/HEAD"), 21)
        m, k = box("main", 2.8, 0.9, YELLOW, size=26), box("commit 0e705a", 4.0, 0.9, BLUE, size=26)
        r = row(m, k, buff=2.0)
        fit(stack(r, u, c, buff=0.4))
        a = arrow(m, k, YELLOW, how="right")
        hide(u)
        hide(c)
        self.add(t)
        self.L(0, FadeIn(m), FadeIn(k))
        self.L(1, FadeIn(u), GrowArrow(a))
        self.L(2, show(u, 1, 3))
        self.L(3, FadeIn(c))
        self.L(4)
        self.L(5, show(c, 2))
        self.L(6)
        self.L(7, Create(h := hl(c.lines[2])))
        self.L(8, FadeOut(h))
        self.L(9)
        self.L(10)
        self.L(11, show(c, 1))
        self.L(12, Create(hl(c.lines[1], GREEN)))


class Second(Sec):
    SID = "second"

    def body(self):
        t = title("A second commit")
        w = tm(cmd("git cat-file -p main^{tree}"), 20)
        c = tm(cmd("git cat-file -p e0f762"), 20, SHORT.replace("shortened", "blank line dropped"))
        b = chip("new file: bye", BLUE, 24)
        fit(stack(b, w, c, buff=0.35))
        hide(w)
        hide(c)
        self.add(t)
        self.L(0)
        self.L(1, up(b))
        self.L(2)
        self.L(3, FadeIn(w), show(w, 1, 3))
        self.L(4, Create(h := hl(w.lines[2])))
        self.L(5)
        self.L(6, FadeOut(h), FadeIn(c), show(c, 1))
        self.L(7, show(c, 2), Create(h2 := hl(c.lines[2], GREEN)))
        self.L(8)
        self.L(9, show(c, 3, 6))
        self.L(10)


def graph():
    """main -> commit 2 -> commit 1, their trees, and the shared blobs."""
    g = {
        "main": box("main", 2.0, 0.8, YELLOW, size=24).move_to([-5.4, 1.7, 0]),
        "c2": box("commit 2", 2.8, 0.8, PURPLE, size=23).move_to([-1.6, 1.7, 0]),
        "c1": box("commit 1", 2.8, 0.8, PURPLE, size=23).move_to([3.2, 1.7, 0]),
        "t2": box("tree 2", 2.8, 0.8, GREEN, size=23).move_to([-1.6, 0.0, 0]),
        "t1": box("tree 1", 2.8, 0.8, GREEN, size=23).move_to([3.2, 0.0, 0]),
        "bye": box("bye", 2.4, 0.8, BLUE, size=23).move_to([-3.4, -1.8, 0]),
        "hello": box("hello", 2.4, 0.8, BLUE, size=23).move_to([0.8, -1.8, 0]),
    }
    a = {
        "m": arrow(g["main"], g["c2"], YELLOW, how="right"),
        "p": arrow(g["c2"], g["c1"], how="right"),
        "ct2": arrow(g["c2"], g["t2"], how="down"), "ct1": arrow(g["c1"], g["t1"], how="down"),
        "tb": arrow(g["t2"], g["bye"], how="down"),
        "th2": arrow(g["t2"], g["hello"], how="down"), "th1": arrow(g["t1"], g["hello"], how="down"),
    }
    return g, a


class Picture(Sec):
    SID = "picture"

    def body(self):
        t = title("What we have built")
        g, a = graph()
        pl = T("parent", 18, DIM).next_to(a["p"], UP, buff=0.08)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g["main"]), [GrowArrow(a["m"]), FadeIn(g["c2"])])
        self.L(2, [GrowArrow(a["p"]), FadeIn(pl), FadeIn(g["c1"])])
        self.L(3, [FadeIn(g["t2"]), FadeIn(g["t1"]), GrowArrow(a["ct2"]), GrowArrow(a["ct1"])])
        self.L(4, [FadeIn(g["hello"]), GrowArrow(a["th2"]), GrowArrow(a["th1"])], [FadeIn(g["bye"]), GrowArrow(a["tb"])])
        self.L(5)
        self.L(6, Indicate(g["hello"], color=BLUE))
        self.L(7)
        self.L(8, Indicate(g["main"], color=YELLOW), Indicate(g["c2"], color=PURPLE), Indicate(g["c1"], color=PURPLE))
        self.L(9)


class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("Falling dominoes")
        g, a = graph()
        self.add(t, *g.values(), *a.values())

        def red(*k):
            return [g[x][0].animate.set_stroke(RED) for x in k]
        n = chip("one hash vouches for everything below", GREEN, 21).move_to([4.2, -1.8, 0])
        self.L(0)
        self.L(1, Indicate(g["hello"], color=RED))
        self.L(2, red("hello"))
        self.L(3, red("t1", "t2"))
        self.L(4)
        self.L(5, red("c1"), red("c2"))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)
        self.L(10)


class Everyday(Sec):
    SID = "everyday"

    def body(self):
        t = title("The commands you know")
        l = cmd("echo 'hello' > hello.txt")
        p = tm(l, 22)
        by = T("by hand:  " + next(x for x in OUT if x.startswith("tree 02671c"))[5:], 21, DIM, mono=True)
        a = box("git add", 5.6, 1.3, BLUE, size=26, sub="store the content, note the name", subsize=18)
        c = box("git commit", 5.6, 1.3, GREEN, size=26, sub="write tree, write commit, move branch", subsize=18)
        fit(stack(p, by, row(a, c, buff=0.8), buff=0.55))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1))
        self.L(4, FadeIn(by))
        self.L(5, Create(hl(p.lines[1], GREEN)))
        self.L(6, up(a))
        self.L(7)
        self.L(8, up(c))
        self.L(9)
        self.L(10)
        self.L(11)


class Pack(Sec):
    SID = "pack"

    def body(self):
        t = title("Doesn't that get huge?")
        old, new = box("old version", 4.6, 1.2, BLUE, size=24, sub="2,000 lines", subsize=18), box("new version", 4.6, 1.2, GREEN, size=24, sub="one line changed", subsize=18)
        r = row(old, new, buff=1.4)
        g = T("git gc", 30, YELLOW, mono=True)
        nb = Rectangle(width=9.0, height=0.55, color=GREEN, fill_color=GREEN, fill_opacity=0.4)
        ob = Rectangle(width=0.07, height=0.55, color=BLUE, fill_color=BLUE, fill_opacity=0.9)
        nl, ol = T("new", 22, GREEN), T("old", 22, BLUE)
        bars = stack(nb, ob, buff=0.3, aligned_edge=LEFT)
        fit(stack(r, g, bars, buff=0.55))
        nl.next_to(nb, LEFT, buff=0.25)
        ol.next_to(ob, LEFT, buff=0.25)
        nt = T("4,235 bytes in the pack", 20, FG).move_to(nb)
        ot = T("29 bytes", 22, FG).next_to(ob, RIGHT, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(old))
        self.L(3, FadeIn(new))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(g))
        self.L(9, [GrowFromEdge(nb, LEFT), FadeIn(nl)], FadeIn(nt))
        self.L(10, [FadeIn(ob, run_time=0.6), FadeIn(ol, run_time=0.6)])
        self.L(11, FadeIn(ot))
        self.L(12)


class Safe(Sec):
    SID = "safe"

    def body(self):
        t = title("Rarely lost for good")
        m = box("main", 2.4, 1.0, YELLOW, size=26)
        c1, c2 = box("older commit", 3.6, 1.0, PURPLE, size=23), box("your work", 3.6, 1.0, BLUE, size=23)
        r = row(c1, c2, buff=1.6)
        d = chip("git reflog: where your labels have been", GREEN, 26)
        g = stack(m, r, d, buff=0.85)
        fit(g)
        m.set_x(c2.get_x())
        a2 = arrow(m, c2, YELLOW, how="down")
        ap = arrow(c2, c1, how="right")
        self.add(t, c1, c2, ap, m, a2)
        self.L(0)
        self.L(1, FadeOut(a2))
        m2 = m.copy().set_x(c1.get_x())
        a1 = arrow(m2, c1, YELLOW, how="down")
        self.L(2, m.animate.set_x(c1.get_x()), GrowArrow(a1, run_time=0.6))
        self.L(3, Indicate(c2, color=BLUE))
        self.L(4)
        self.L(5)
        self.L(6, up(d))
        self.L(7)
        self.L(8, Create(h := hl(c2, GREEN)))
        self.L(9)
        self.L(10, FadeOut(h))
        self.L(11)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("the ticket is made from the content", YELLOW),
            ("blob = content, tree = names", BLUE),
            ("commit = snapshot + message + parent", PURPLE),
            ("branch = a label that points at a commit", GREEN))], buff=0.25)
        n = T("Next: tools 07, CMake kept simple", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6)
        self.L(7, up(n))
