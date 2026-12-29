"""arch03 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh in WSL2:
Ubuntu 24.04, kernel 6.18, gcc 13.3, Ryzen 5 5600X); shortened panels say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (WSL2: Ubuntu 24.04, kernel 6.18, gcc 13.3)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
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


def sq(w=0.5, h=None, color=DIM, sw=2):
    return Rectangle(width=w, height=h or w, color=color, fill_color=PANEL, fill_opacity=1, stroke_width=sw)


def fillc(cell, color, op=0.45):
    return cell.animate.set_fill(color, op).set_stroke(color)


def grid(r, c, w=0.55, h=None, buff=0.06, color=DIM):
    return VGroup(*[sq(w, h, color) for _ in range(r * c)]).arrange_in_grid(r, c, buff=buff)


def bars(items, unit, scale, h=0.55, size=24):
    """Horizontal bars: items = (label, value, text, color). Each row is VGroup(label, bar, value)."""
    g = VGroup()
    for i, (lab, v, s, c) in enumerate(items):
        r = Rectangle(width=max(v * scale, 0.05), height=h, color=c, fill_color=c, fill_opacity=0.6, stroke_width=1)
        r.move_to([0, -i * (h + 0.35), 0], aligned_edge=LEFT)
        g.add(VGroup(T(lab, size).next_to(r, LEFT, buff=0.3), r, T(s + unit, size, c).next_to(r, RIGHT, buff=0.25)))
    return g


def grow(r):
    return [FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2])]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  03", 20, BLUE, weight="BOLD")
        big = T("Virtual memory: a promise", 54, weight="BOLD")
        b = bars([("we asked for", 256, "256 MB", BLUE), ("we really use", 1.6, "less than 2 MB", GREEN)], "", 0.024, h=0.65, size=26)
        fit(stack(kick, big, b, buff=0.75), top=3.0)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, grow(b[0]))
        self.L(2)
        self.L(3, FadeIn(b[1][0]))
        self.L(4, [GrowFromEdge(b[1][1], LEFT), FadeIn(b[1][2])])
        for k in range(5, 9):
            self.L(k)


class Same(Sec):
    SID = "same"

    def body(self):
        t = title("The same address, twice")
        a = box("program A", 4.2, 1.1, BLUE, size=26, sub="address 1000", subsize=22)
        b = box("program B", 4.2, 1.1, GREEN, size=26, sub="address 1000", subsize=22)
        da, db = box("cat pictures", 3.4, 0.8, BLUE, size=22), box("a shopping list", 3.4, 0.8, GREEN, size=22)
        g = row(stack(a, da, buff=0.8), stack(b, db, buff=0.8), buff=2.4).move_to([0, 0.9, 0])
        aa, ab = arrow(a, da, how="down"), arrow(b, db, how="down")
        h1 = box("hotel A, room 12", 4.2, 0.8, YELLOW, size=23).move_to([a.get_x(), -1.7, 0])
        h2 = box("hotel B, room 12", 4.2, 0.8, YELLOW, size=23).move_to([b.get_x(), -1.7, 0])
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(a[0]), FadeIn(a[1][0]), FadeIn(b[0]), FadeIn(b[1][0])])
        self.L(2, [FadeIn(a[1][1]), FadeIn(b[1][1])])
        self.L(3, [GrowArrow(aa), FadeIn(da)], [GrowArrow(ab), FadeIn(db)])
        self.L(4)
        self.L(5)
        self.L(6, [up(h1), up(h2)])
        for k in range(7, 10):
            self.L(k)


def mapping():
    """Left: 4 virtual pages. Middle: the map. Right: real memory (6 pieces). Page 3 has no entry."""
    g = {}
    cols = (BLUE, GREEN, PURPLE, DIM)
    ys = [1.35, 0.55, -0.25, -1.05]
    g["v"] = VGroup(*[box(f"page {i}", 2.6, 0.65, c, size=22).move_to([-4.7, y, 0]) for i, (c, y) in enumerate(zip(cols, ys))])
    to = {0: 4, 1: 1, 2: 5}
    yr = [1.75 - 0.62 * i for i in range(6)]
    g["r"] = VGroup(*[sq(2.6, 0.55).move_to([4.7, y, 0]) for y in yr])
    g["m"] = VGroup(*[box(f"piece {to[i]}" if i in to else "empty", 2.4, 0.65, YELLOW if i in to else RED, size=22).move_to([0, ys[i], 0])
                      for i in range(4)])
    g["a"] = VGroup(*[arrow(g["v"][i], g["m"][i], how="right") for i in range(4)])
    g["b"] = VGroup(*[arrow(g["m"][i], g["r"][to[i]], color=cols[i], how="right") for i in to])
    g["fill"] = [fillc(g["r"][to[i]], cols[i]) for i in to]
    g["lab"] = VGroup(*[T(s, 21, DIM).move_to([x, 2.35 if x > 1 else 2.0, 0]) for s, x in
                        (("your program", -4.7), ("the map", 0), ("real memory", 4.7))])
    return g


class Map(Sec):
    SID = "map"

    def body(self):
        t = title("Every program has its own map")
        p, m, r = box("program", 3.0, 1.1, BLUE, size=26, sub="a virtual address", subsize=18), \
            box("its map", 3.0, 1.1, YELLOW, size=26, sub="translates", subsize=18), \
            box("memory", 3.0, 1.1, GREEN, size=26, sub="the real place", subsize=18)
        g = row(p, m, r, buff=1.5).move_to([0, 1.2, 0])
        a1, a2 = arrow(p, m, how="right"), arrow(m, r, how="right")
        p2 = box("another program", 3.0, 1.1, PURPLE, size=22, sub="a virtual address", subsize=18).move_to([p.get_x(), -1.3, 0])
        m2 = box("its own map", 3.0, 1.1, YELLOW, size=24, sub="translates", subsize=18).move_to([m.get_x(), -1.3, 0])
        r2 = box("memory", 3.0, 1.1, GREEN, size=26, sub="a different place", subsize=18).move_to([r.get_x(), -1.3, 0])
        b1, b2 = arrow(p2, m2, how="right"), arrow(m2, r2, how="right")
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2)
        self.L(3, GrowArrow(a1), FadeIn(m))
        self.L(4, GrowArrow(a2), FadeIn(r))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, [FadeIn(p2), FadeIn(m2), FadeIn(r2)], [GrowArrow(b1), GrowArrow(b2)])
        self.L(9)


class Pages(Sec):
    SID = "pages"

    def body(self):
        t = title("Memory comes in pages")
        g = mapping()
        n = T("one page = 4 KB", 25, YELLOW).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(g["v"]), FadeIn(g["lab"][0])], [FadeIn(g["r"]), FadeIn(g["lab"][2])])
        self.L(2, up(n))
        self.L(3, [FadeIn(g["m"][:3]), FadeIn(g["lab"][1])], [GrowArrow(a) for a in g["a"][:3]])
        self.L(4, [GrowArrow(a) for a in g["b"]], g["fill"])
        self.L(5, Create(h := hl(g["v"][3], RED)))
        self.L(6, [GrowArrow(g["a"][3]), FadeIn(g["m"][3])])
        self.L(7, Transform(h, hl(g["m"][3], RED)))


class Split(Sec):
    SID = "split"

    def body(self):
        t = title("One address, two parts")
        a = T("56cfb8f9d", 64, BLUE, mono=True, weight="BOLD")
        b = T("2a0", 64, GREEN, mono=True, weight="BOLD")
        g = row(a, b, buff=0.12, aligned_edge=DOWN).move_to([0, 1.5, 0])
        la = T("which page", 26, BLUE).next_to(a, DOWN, buff=0.35)
        lb = T("where in it", 26, GREEN).next_to(b, DOWN, buff=0.35)
        lb.set_y(la.get_y())
        m = box("the map", 3.0, 0.9, YELLOW, size=26).move_to([a.get_x(), -0.75, 0])
        ar = arrow(la, m, how="down")
        r = row(T("real page", 32, YELLOW, weight="BOLD"), T("2a0", 40, GREEN, mono=True, weight="BOLD"), buff=0.4)
        r.move_to([(m.get_x() + b.get_x()) / 2, -2.05, 0])
        cap = T("a heap address from our demo", 19, DIM).next_to(g, UP, buff=0.2)
        self.add(t)
        self.L(0, FadeIn(g), FadeIn(cap))
        self.L(1)
        self.L(2, FadeIn(lb), Indicate(b, color=GREEN))
        self.L(3, FadeIn(la))
        self.L(4, GrowArrow(ar), FadeIn(m), FadeIn(r[0]))
        self.L(5, FadeIn(r[1]))
        self.L(6)
        self.L(7)


class Tree(Sec):
    SID = "tree"

    def body(self):
        t = title("Folders inside folders")
        fs = row(*[box(f"folder {i}", 2.0, 0.95, YELLOW, size=23) for i in range(1, 5)],
                 box("your page", 2.2, 0.95, GREEN, size=23), buff=0.55).move_to([0, 0.95, 0])
        ar = VGroup(*[arrow(fs[i], fs[i + 1], how="right") for i in range(4)])
        lst = VGroup(sq(11.5, 0.6, RED), T("one long list: billions of entries, mostly empty", 23, RED))
        lst[1].move_to(lst[0])
        lst.move_to([0, 0.95, 0])
        n = chip("four extra steps for one address", RED, 26).move_to([0, -1.6, 0])
        ns = VGroup(*[T(str(i + 1), 28, YELLOW, weight="BOLD").next_to(fs[i], DOWN, buff=0.25) for i in range(4)])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(lst))
        self.L(2, FadeOut(lst))
        self.L(3, FadeIn(fs[0]), [GrowArrow(ar[0]), FadeIn(fs[1])])
        self.L(4, [GrowArrow(ar[1]), FadeIn(fs[2])], [GrowArrow(ar[2]), FadeIn(fs[3])])
        self.L(5, [GrowArrow(ar[3]), FadeIn(fs[4])])
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(ns), up(n))
        self.L(9)


class Note(Sec):
    SID = "note"

    def body(self):
        t = title("Sticky notes")
        cpu = box("processor", 3.2, 1.2, BLUE, size=28).move_to([-4.6, 0.4, 0])
        m = box("the map", 3.2, 1.2, RED, size=28, sub="four steps", subsize=20).move_to([4.6, 0.4, 0])
        ns = VGroup(*[box(s, 2.6, 0.62, YELLOW, size=20) for s in ("page 0: piece 4", "page 1: piece 1", "page 2: piece 5")]).arrange(DOWN, buff=0.12)
        ns.move_to([0, 0.4, 0])
        lab = T("TLB", 30, YELLOW, weight="BOLD").next_to(ns, UP, buff=0.3)
        far = Line(cpu.get_right() + RIGHT * 0.1, m.get_left() + LEFT * 0.1, color=RED, stroke_width=5)
        near = arrow(cpu, ns, color=GREEN, how="right")
        c1, c2 = chip("about 64 at hand", GREEN, 24), chip("a bigger pile behind", DIM, 24)
        row(c1, c2, buff=0.7).move_to([0, -1.75, 0])
        self.add(t)
        self.L(0, [FadeIn(cpu), FadeIn(m)], Create(far))
        self.L(1)
        self.L(2, FadeOut(far), FadeIn(ns[0]))
        self.L(3)
        self.L(4, GrowArrow(near))
        self.L(5, FadeIn(lab), [FadeIn(ns[1]), FadeIn(ns[2])])
        self.L(6)
        self.L(7, up(c1))
        self.L(8, up(c2))
        self.L(9)


class Booking(Sec):
    SID = "booking"

    def body(self):
        t = title("Booking a hundred rooms")
        g = grid(5, 20, 0.5, 0.45, 0.07).move_to([0, 0.95, 0])
        cap = T("100 rooms, booked", 25, DIM).next_to(g, DOWN, buff=0.35)
        c = row(chip("asking = booking", BLUE, 26), chip("touching = walking in", GREEN, 26), buff=0.8).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g))
        self.L(2, FadeIn(cap))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, LaggedStart(*[fillc(g[k], GREEN) for k in (0, 1, 2)], lag_ratio=0.5, run_time=1.6))
        self.L(8)
        self.L(9, up(c[0]), up(c[1]))


class CodeScene(Sec):
    SID = "code"

    def body(self):
        t = title("Book it, then walk in")
        l = ["p = mmap(NULL, len, ...);           // 256 MiB", "report(\"mmap 256 MiB\");", " ",
             "for (size_t i = 0; i < len; i += 4096) p[i] = 1;", "report(\"write every page\");", " ",
             "for (size_t i = 0; i < len; i += 4096) p[i] = 2;", "report(\"write again\");"]
        c = code(l, 22, head="demo/touch.c  # shortened and simplified", language="c")
        q = row(chip("how much is booked?", BLUE, 24), chip("how much is in use?", GREEN, 24), buff=0.8)
        fit(stack(c, q, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], BLUE)))
        self.L(2, Transform(h, hl(c.lines[3], GREEN)))
        self.L(3, Transform(h, hl(c.lines[6], GREEN)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), Create(VGroup(*[hl(c.lines[i]) for i in (1, 4, 7)])))
        self.L(7, up(q[0]), up(q[1]))


TOUCH = ["$ ./touch",
         "start                  VSZ    2696 KiB  RSS   1352 KiB  minflt     +0",
         "mmap 256 MiB           VSZ  266888 KiB  RSS   1608 KiB  minflt     +0",
         "write every page       VSZ  266888 KiB  RSS 263816 KiB  minflt +65538",
         "write again            VSZ  266888 KiB  RSS 263816 KiB  minflt     +0",
         "first write pass 140.5 ms, second pass 0.70 ms"]
THEAD = SHORT + " (a read pass is left out)"


def two_bars():
    """Booked / in use, in MiB: full-length bars that the scene grows step by step."""
    return bars([("booked", 260.6, "261 MB", BLUE), ("in use", 257.6, "258 MB", GREEN)], "", 0.025, h=0.6, size=26)


class Booked(Sec):
    SID = "booked"

    def body(self):
        t = title("After the booking")
        p = term(TOUCH, 20, head=THEAD)
        b = two_bars()
        fit(stack(p, b, buff=0.6))
        hide(p, 1)
        small = b[1][1].copy().stretch_to_fit_width(0.05).align_to(b[1][1], LEFT)
        sl = T("less than 2 MB", 26, GREEN).next_to(small, RIGHT, buff=0.25)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, show(p, 2))
        self.L(2, grow(b[0]))
        self.L(3, [FadeIn(b[1][0]), FadeIn(small), FadeIn(sl)])
        for k in range(4, 9):
            self.L(k)


class Touched(Sec):
    SID = "touched"

    def body(self):
        t = title("Walking in")
        p = term(TOUCH, 20, head=THEAD)
        b = two_bars()
        fit(stack(p, b, buff=0.6))
        hide(p, 3)
        small = b[1][1].copy().stretch_to_fit_width(0.05).align_to(b[1][1], LEFT)
        self.add(t, p, b[0], b[1][0], small)
        self.L(0, show(p, 3))
        self.L(1, Transform(small, b[1][1].copy()), FadeIn(b[1][2]))
        self.L(2)
        ln = p.lines[3]
        self.L(3, Create(h := hl(ln)))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), show(p, 4))
        self.L(7, Create(h2 := hl(p.lines[4], GREEN)))
        self.L(8)
        self.L(9, FadeOut(h2), show(p, 5), Create(hl(p.lines[5])))


class Fault(Sec):
    SID = "fault"

    def body(self):
        t = title("What is a page fault?")
        st = row(box("write", 2.2, 1.0, BLUE, size=25, sub="your program", subsize=17), box("the map", 2.2, 1.0, RED, size=25, sub="empty spot", subsize=17),
                 box("Linux", 2.2, 1.0, YELLOW, size=25, sub="checks the book", subsize=17), box("a new page", 2.4, 1.0, GREEN, size=25, sub="filled with zeros", subsize=17), buff=0.95)
        st.move_to([0, 0.95, 0])
        ar = VGroup(*[arrow(st[i], st[i + 1], how="right") for i in range(3)])
        y = -0.55
        back = VGroup(Line([st[3].get_x(), st[3].get_bottom()[1] - 0.1, 0], [st[3].get_x(), y, 0], color=GREEN, stroke_width=4),
                      Line([st[3].get_x(), y, 0], [st[0].get_x(), y, 0], color=GREEN, stroke_width=4),
                      Line([st[0].get_x(), y, 0], [st[0].get_x(), st[0].get_bottom()[1] - 0.1, 0], color=GREEN, stroke_width=4).add_tip(tip_length=0.2, tip_width=0.2))
        tr = T("try again", 24, GREEN).next_to(back[1], DOWN, buff=0.2)
        n = chip("not an error, just a first visit", GREEN, 25).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(n))
        self.L(3, FadeIn(st[0]), GrowArrow(ar[0]))
        self.L(4, FadeIn(st[1]))
        self.L(5, GrowArrow(ar[1]), FadeIn(st[2]))
        self.L(6)
        self.L(7, GrowArrow(ar[2]), FadeIn(st[3]))
        self.L(8, Create(back), FadeIn(tr))
        self.L(9)


class Crash(Sec):
    SID = "crash"

    def body(self):
        t = title("And if it was never booked?")
        a = box("empty spot", 3.0, 1.0, RED, size=26).move_to([-4.8, 0.3, 0])
        b = box("Linux", 3.0, 1.0, YELLOW, size=26, sub="is it in the book?", subsize=18).move_to([-0.5, 0.3, 0])
        y_ = box("a new page", 3.4, 0.9, GREEN, size=25).move_to([4.5, 1.4, 0])
        n_ = box("segmentation fault", 3.8, 0.9, RED, size=24).move_to([4.5, -0.8, 0])
        a1 = arrow(a, b, how="right")
        a2, a3 = arrow(b, y_, color=GREEN, how="right"), arrow(b, n_, color=RED, how="right")
        ly = T("yes", 24, GREEN).move_to([1.65, 1.35, 0])
        ln = T("no", 24, RED).move_to([1.65, -0.75, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(a), GrowArrow(a1), FadeIn(b))
        self.L(4)
        self.L(5, FadeIn(ln))
        self.L(6, GrowArrow(a3))
        self.L(7, FadeIn(n_))
        self.L(8, [GrowArrow(a2), FadeIn(ly), FadeIn(y_)])
        self.L(9, Create(hl(b)))


class Numbers(Sec):
    SID = "numbers"

    def body(self):
        t = title("Two numbers in ps")
        v = box("VSZ", 4.6, 1.3, BLUE, size=34, sub="everything that was booked", subsize=21)
        r = box("RSS", 4.6, 1.3, GREEN, size=34, sub="really in memory now", subsize=21)
        g = grid(2, 16, 0.5, 0.45, 0.07)
        n = T("shared pages are counted in every program", 24, YELLOW)
        fit(stack(row(v, r, buff=1.4), g, n, buff=0.65))
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(v[0]), FadeIn(v[1][0]), FadeIn(r[0]), FadeIn(r[1][0])])
        self.L(2, FadeIn(v[1][1]), FadeIn(g))
        self.L(3, FadeIn(r[1][1]), [fillc(c, GREEN) for c in g[:3]])
        self.L(4)
        self.L(5)
        self.L(6, Indicate(r, color=GREEN))
        self.L(7)
        self.L(8, FadeIn(n))


class Hops(Sec):
    SID = "hops"

    def body(self):
        t = title("Running out of sticky notes")
        g = row(*[box("page", 1.25, 0.7, BLUE, size=19) for _ in range(8)], buff=0.25)
        b = bars([("64 pages", 0.89, "0.9", GREEN), ("128 pages", 2.45, "2.5", YELLOW), ("2048 pages", 11.31, "11.3", RED)], " ns per hop", 0.55, h=0.6, size=25)
        cap = T("measured in WSL2, normal 4 KB pages", 18, DIM)
        fit(stack(g, b, cap, buff=0.55))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g), LaggedStart(*[g[k][0].animate.set_stroke(YELLOW) for k in (0, 5, 2, 7)], lag_ratio=0.5, run_time=1.5))
        self.L(2)
        self.L(3, grow(b[0]), FadeIn(cap))
        self.L(4, grow(b[1]))
        self.L(5)
        self.L(6, grow(b[2]))
        self.L(7)
        self.L(8)


class Huge(Sec):
    SID = "huge"

    def body(self):
        t = title("Bigger pages, fewer notes")
        s = VGroup(sq(0.16, 0.6, BLUE), T("normal page: 4 KB", 24, BLUE))
        s[1].next_to(s[0], RIGHT, buff=0.35)
        h = VGroup(sq(6.5, 0.9, GREEN), T("huge page: 2 MB", 24, GREEN))
        h[1].move_to(h[0])
        b = bars([("normal pages", 11.31, "11.3", RED), ("huge pages", 4.55, "4.6", GREEN)], " ns per hop", 0.55, h=0.6, size=25)
        cap = T("2048 pages of memory, measured in WSL2 (sizes above not to scale)", 18, DIM)
        fit(stack(s, h, b, cap, buff=0.45))
        s.align_to(h, LEFT)
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(h))
        self.L(2)
        self.L(3, FadeIn(cap), grow(b[0]))
        self.L(4, grow(b[1]))
        for k in range(5, 9):
            self.L(k)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        items = [("virtual address", "a room number in your own hotel", BLUE), ("the map", "translates page by page", YELLOW),
                 ("sticky notes", "the TLB remembers recent answers", PURPLE), ("a promise", "memory appears when you touch it", GREEN)]
        g = VGroup()
        for n, d, c in items:
            r = VGroup(box(n, 3.8, 0.75, c, size=24), T(d, 24))
            r[1].next_to(r[0], RIGHT, buff=0.5)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next: how Linux shares out the processors", BLUE, 23)
        fit(stack(g, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7, up(nx))
        self.L(8)
