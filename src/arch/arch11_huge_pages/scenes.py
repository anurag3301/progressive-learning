"""arch11 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
kernel 6.8, KVM guest on a Xeon E5-2680 v4). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, Dot, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Square, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
TOP, BOT = 2.5, -2.45


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def hide(p, start=1):
    for ln in p.lines[start:]:
        ln.set_opacity(0)


def show(p, a, b=None):
    return VGroup(*p.lines[a:b or a + 1]).animate.set_opacity(1)


SMALL = " 16 MB small  huge:   0 MB  faults:   4099  first touch:   28 ms  one hop:  59.1 ns"
BIG = " 16 MB huge   huge:  16 MB  faults:     11  first touch:   17 ms  one hop:  33.5 ns"
GREEDY = "128 MB huge   huge:  32 MB  faults:  24595  first touch:  108 ms  one hop: 136.4 ns"


def part(line, s, full):
    """The glyphs of s inside a code line (glyph indices leave out spaces)."""
    i = len(full[:full.index(s)].replace(" ", ""))
    return line[i:i + len(s.replace(" ", ""))]


class S(Sec):
    def play_all(self, n, steps):
        """n sentences; steps maps a sentence number to its animations (none = just listen)."""
        for k in range(n):
            self.L(k, *steps.get(k, ()))


def bar(name, v, c, y, scale, x0=-3.2, unit="ns"):
    lab = T(name, 26)
    lab.move_to([x0 - 0.35 - lab.width / 2, y, 0])
    b = Rectangle(width=v * scale, height=0.55, stroke_width=0).set_fill(c, 1)
    b.move_to([x0 + b.width / 2, y, 0])
    return VGroup(lab, b, T(f"{v} {unit}", 25).next_to(b, RIGHT, buff=0.2))


def grow(r):
    return [FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2])]


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  11", 20, BLUE, weight="BOLD")
        big = T("The TLB and huge pages", 52, weight="BOLD")
        line = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        VGroup(kick, big, line).arrange(DOWN, buff=0.45).move_to([0, 1.9, 0])
        a, b = bar("one run", 59, RED, -0.5, 0.11), bar("another run", 33, GREEN, -1.6, 0.11)
        self.play_all(8, {
            0: [[FadeIn(kick), Write(big, run_time=1.2)]],
            2: [grow(a)],
            3: [grow(b)],
            7: [GrowFromEdge(line, LEFT)],
        })


class Map(S):
    SID = "map"

    def body(self):
        t = title("Finding the room")
        a = box("room number", 3.4, 1.3, BLUE, size=26, sub="address in the program", subsize=17)
        m = box("the map", 3.0, 1.3, YELLOW, size=26, sub="page by page", subsize=17)
        r = box("real place", 3.4, 1.3, GREEN, size=26, sub="in the memory chip", subsize=17)
        n = chip("one page = 4 KB", FG, 26)
        w = row(a, m, r, buff=1.2)
        fit(stack(w, n, buff=1.0))
        a1, a2 = arrow(a, m, how="right"), arrow(m, r, how="right")
        self.add(t)
        self.play_all(8, {
            2: [FadeIn(a)],
            3: [[GrowArrow(a1), FadeIn(m)], [GrowArrow(a2), FadeIn(r)]],
            5: [up(n)],
            6: [Indicate(m, color=YELLOW, scale_factor=1.08)],
        })


class Four(S):
    SID = "four"

    def body(self):
        t = title("Folders inside of folders")
        fs = row(*[box(f"folder {i}", 2.1, 1.1, YELLOW, size=22) for i in (1, 2, 3, 4)],
                 box("your page", 2.2, 1.1, GREEN, size=22), buff=0.55)
        n = chip("4 reads, before the real one", RED, 26)
        fit(stack(fs, n, buff=1.1))
        ars = [arrow(fs[i], fs[i + 1], how="right") for i in range(4)]
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(fs[0])],
            2: [[GrowArrow(ars[0]), FadeIn(fs[1])], [GrowArrow(ars[1]), FadeIn(fs[2])], [GrowArrow(ars[2]), FadeIn(fs[3])]],
            3: [[GrowArrow(ars[3]), FadeIn(fs[4])]],
            5: [up(n)],
        })


def note(s, c=YELLOW):
    q = Square(1.25, color=c, stroke_width=3).set_fill(PANEL, 1)
    return VGroup(q, T(s, 18).move_to(q))


class Notes(S):
    SID = "notes"

    def body(self):
        t = title("Sticky notes")
        ns = VGroup(*[note(f"page {p}\nis here") for p in (12, 80, 7, 41, 203, 9)]).arrange(RIGHT, buff=0.3)
        lab = T("the TLB", 34, YELLOW, weight="BOLD")
        n = chip("room for about 1,500 notes", BLUE, 26)
        fit(stack(ns, lab, n, buff=0.6))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(ns[0])],
            2: [Indicate(ns[0], color=YELLOW)],
            3: [up(lab)],
            4: [LaggedStart(*[FadeIn(x) for x in ns[1:]], lag_ratio=0.2, run_time=1.6)],
            6: [up(n)],
            7: [FadeOut(ns[0])],
        })


class Reach(S):
    SID = "reach"

    def body(self):
        t = title("How far do the notes go?")
        r = row(chip("1,500 notes", YELLOW, 28), T("x", 30), chip("4 KB", BLUE, 28), T("=", 30),
                chip("about 6 MB", GREEN, 28), buff=0.35)
        a = box("stays in one area", 5.0, 1.2, GREEN, size=26, sub="the notes are enough", subsize=20)
        b = box("jumps all over", 5.0, 1.2, RED, size=26, sub="database, big hash table", subsize=20)
        fit(stack(r, row(a, b, buff=1.0), buff=1.1))
        self.add(t)
        self.play_all(10, {
            1: [[FadeIn(r[0]), FadeIn(r[1]), FadeIn(r[2])]],
            2: [[FadeIn(r[3]), FadeIn(r[4])]],
            6: [FadeIn(a)],
            7: [FadeIn(b)],
        })


class Hunt(S):
    SID = "hunt"

    def body(self):
        t = title("A treasure hunt")
        g = VGroup(*[Square(0.95, color=BLUE, stroke_width=2).set_fill(PANEL, 1) for _ in range(24)])
        g.arrange_in_grid(3, 8, buff=0.18)
        n = chip("16 MB: 4,096 pages, about 1,500 notes", RED, 25)
        fit(stack(g, n, buff=0.5))
        off = [(-.2, .2), (.2, .1), (0, -.2), (.2, -.2), (-.2, -.1), (.1, .2)]
        dots = VGroup(*[Dot(q.get_center() + RIGHT * off[i % 6][0] + UP * off[i % 6][1], radius=0.08, color=YELLOW)
                        for i, q in enumerate(g)])
        me = Dot(dots[2].get_center(), radius=0.16, color=GREEN)
        way = [21, 9, 15, 0, 18, 7, 12]
        self.add(t)
        self.play_all(9, {
            2: [FadeIn(g)],
            3: [FadeIn(dots)],
            4: [FadeIn(me), me.animate(run_time=0.6).move_to(dots[way[0]])],
            5: [me.animate(run_time=0.7).move_to(dots[w]) for w in way[1:4]],
            6: [me.animate(run_time=0.6).move_to(dots[w]) for w in way[4:6]],
            7: [up(n)],
        })


class Slow(S):
    SID = "slow"

    def body(self):
        t = title("In slow motion", "a tiny TLB with room for four notes (drawn, not measured)")
        fs = row(*[box(f"folder {i}", 2.1, 0.8, DIM, size=21) for i in (1, 2, 3, 4)], buff=0.5)
        slots = row(*[Square(1.35, color=DIM, stroke_width=2) for _ in range(4)], buff=0.5)
        now = T("page 7", 32, GREEN, weight="BOLD")
        fit(stack(now, fs, slots, buff=0.55), top=2.1)
        pages = [T(f"page {p}", 32, GREEN, weight="BOLD").move_to(now) for p in (7, 90, 55, 7)]
        ns = [note(f"page {p}").move_to(slots[i % 4]) for i, p in enumerate((7, 90, 31, 64, 55))]

        def walk(rt):
            return LaggedStart(*[Indicate(f, color=YELLOW) for f in fs], lag_ratio=0.5, run_time=rt)

        self.add(t, fs, slots)
        self.play_all(10, {
            1: [FadeIn(pages[0])],
            2: [walk(2.0), FadeIn(ns[0], run_time=0.6)],
            3: [[FadeOut(pages[0]), FadeIn(pages[1])]],
            4: [walk(1.2), FadeIn(ns[1], run_time=0.6)],
            5: [FadeOut(pages[1], run_time=0.5), FadeIn(ns[2], run_time=0.6), FadeIn(ns[3], run_time=0.6)],
            6: [FadeIn(pages[2], run_time=0.5), [FadeOut(ns[0]), FadeIn(ns[4])]],
            7: [[FadeOut(pages[2]), FadeIn(pages[3])]],
            9: [walk(1.8)],
        })


class CodeScene(S):
    SID = "code"

    def body(self):
        t = title("Read, and go there")
        c = code(["for (size_t i = 0; i < hops; i++)",
                  "    at = *(size_t *)(mem + at);"], 30, head="demo/walk.c (excerpt)", language="c")
        r = row(chip("here", BLUE, 26), chip("read the card", YELLOW, 26), chip("go there", GREEN, 26), buff=1.1)
        fit(stack(c, r, buff=1.0))
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.add(t)
        self.play_all(7, {
            0: [FadeIn(c)],
            1: [Create(h := hl(c.lines[1])), FadeIn(r[0]), [GrowArrow(a1), FadeIn(r[1])]],
            2: [[GrowArrow(a2), FadeIn(r[2])]],
            3: [Transform(h, hl(c.lines[0], BLUE))],
            4: [FadeOut(h)],
        })


class Small(S):
    SID = "small"

    def body(self):
        t = title("Normal pages")
        p = term(["$ ./walk 16 small",
                  SMALL], 24, head=ENV)
        n = row(chip("opening folders", RED, 25), chip("4,000 knocks on the door", YELLOW, 25), buff=0.8)
        fit(stack(p, n, buff=0.8))
        hide(p)
        self.add(t, p)
        self.play_all(8, {
            0: [show(p, 1)],
            1: [Create(h := hl(part(p.lines[1], "one hop:  59.1 ns", SMALL), RED))],
            4: [up(n[0])],
            5: [Transform(h, hl(part(p.lines[1], "faults:   4099", SMALL)))],
            7: [up(n[1])],
        })


class Grow(S):
    SID = "grow"

    def body(self):
        t = title("Same hunt, different sizes", "one hop, normal pages (small VPS)")
        ys = (1.6, 0.75, -0.75, -1.6)
        vals = [("1 MB", 4.9, GREEN), ("4 MB", 7.5, GREEN), ("8 MB", 22.3, RED), ("16 MB", 49.4, RED)]
        rows = [bar(n, v, c, y, 0.14) for (n, v, c), y in zip(vals, ys)]
        cut = Line([-5.6, 0, 0], [-0.4, 0, 0], color=YELLOW, stroke_width=3)
        lab = T("the notes reach to about 6 MB", 24, YELLOW).next_to(cut, RIGHT, buff=0.25)
        self.add(t)
        self.play_all(11, {
            2: [grow(rows[0])],
            3: [grow(rows[1])],
            4: [Create(cut), FadeIn(lab)],
            6: [grow(rows[2])],
            7: [grow(rows[3])],
            10: [Indicate(lab, color=YELLOW)],
        })


class Idea(S):
    SID = "idea"

    def body(self):
        t = title("One line for the whole street")
        left = VGroup(*[box(f"flat {i}", 3.2, 0.5, RED, size=20) for i in range(1, 6)], T("...", 26)).arrange(DOWN, buff=0.12)
        right = box("the whole street", 4.6, 1.3, GREEN, size=28)
        fit(row(left, right, buff=2.4))
        a = arrow(left, right, how="right")
        self.add(t)
        self.play_all(8, {
            4: [LaggedStart(*[FadeIn(x) for x in left], lag_ratio=0.2, run_time=1.8)],
            5: [[GrowArrow(a), FadeIn(right)]],
            7: [Indicate(right, color=GREEN, scale_factor=1.08)],
        })


class Huge(S):
    SID = "huge"

    def body(self):
        t = title("Huge pages")
        big = Rectangle(width=8.4, height=1.0, color=GREEN, stroke_width=4).set_fill(PANEL, 1)
        cuts = VGroup(*[Line(UP * 0.5, DOWN * 0.5, color=BLUE, stroke_width=1.5).shift(RIGHT * (-4.2 + 8.4 * i / 64)) for i in range(1, 64)])
        strip = VGroup(big, cuts)
        cap = T("one huge page = 2 MB = 512 normal pages", 27)
        r = row(box("4,096 notes", 4.2, 1.2, RED, size=28, sub="normal pages", subsize=20),
                box("8 notes", 4.2, 1.2, GREEN, size=28, sub="huge pages", subsize=20), buff=1.4)
        fit(stack(strip, cap, r, buff=0.55))
        self.add(t)
        self.play_all(9, {
            0: [FadeIn(strip)],
            1: [up(cap)],
            2: [cuts.animate.set_opacity(0.15)],
            4: [FadeIn(r[0])],
            5: [FadeIn(r[1])],
            6: [Indicate(r[1], color=GREEN, scale_factor=1.08)],
        })


class Ask(S):
    SID = "ask"

    def body(self):
        t = title("One line of advice")
        c = code(["char *mem = mmap(...);                 // book the memory",
                  "madvise(mem, len, MADV_HUGEPAGE);      // huge pages, please",
                  "memset(mem, 1, len);                   // the first touch"], 25,
                 head="demo/walk.c (simplified)", language="c")
        n = chip("it's a wish, not an order", YELLOW, 26)
        fit(stack(c, n, buff=0.9))
        for i in (1, 2):
            c.lines[i].set_opacity(0)
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(c)],
            2: [show(c, 1), Create(h := hl(c.lines[1], GREEN))],
            3: [up(n)],
            7: [show(c, 2), Transform(h, hl(VGroup(*c.lines[1:3]), GREEN))],
        })


class HugeRun(S):
    SID = "huge_run"

    def body(self):
        t = title("Same hunt, huge pages")
        p = term(["$ ./walk 16 huge", BIG], 24, head=ENV)
        p.move_to([0, 1.35, 0])
        hide(p)
        a, b = bar("small pages", 59, RED, -0.75, 0.11), bar("huge pages", 33, GREEN, -1.75, 0.11)
        self.add(t, p)
        self.play_all(9, {
            0: [show(p, 1)],
            1: [Create(h := hl(part(p.lines[1], "one hop:  33.5 ns", BIG), GREEN))],
            2: [grow(a), grow(b)],
            4: [Transform(h, hl(part(p.lines[1], "faults:     11", BIG)))],
        })


class Again(S):
    SID = "again"

    def body(self):
        t = title("Three more times", "one hop, measured on a small VPS")
        vals = [("small", 62, RED), ("huge", 31, GREEN), ("small", 55, RED), ("huge", 31, GREEN),
                ("small", 49, RED), ("huge", 29, GREEN)]
        ys = (1.75, 1.1, 0.25, -0.4, -1.25, -1.9)
        rows = [bar(n, v, c, y, 0.11) for (n, v, c), y in zip(vals, ys)]
        self.add(t)
        self.play_all(9, {
            2: [[*grow(rows[0]), *grow(rows[1])]],
            3: [[*grow(rows[2]), *grow(rows[3])], [*grow(rows[4]), *grow(rows[5])]],
            4: [Indicate(VGroup(*[rows[i][2] for i in (0, 2, 4)]), color=RED)],
            5: [Indicate(VGroup(*[rows[i][2] for i in (1, 3, 5)]), color=GREEN)],
        })


class NotGetting(S):
    SID = "not_getting"

    def body(self):
        t = title("Asking is not getting")
        p = term(["$ ./walk 128 huge all", GREEDY], 24, head=ENV)
        w = 10.0
        full = Rectangle(width=w, height=0.8, color=DIM, stroke_width=3)
        got = Rectangle(width=w / 4, height=0.8, stroke_width=0).set_fill(GREEN, 0.9)
        rest = T("small pages", 24, DIM)
        fit(stack(p, full, buff=1.0))
        got.align_to(full, LEFT).set_y(full.get_y())
        lab = T("32 MB", 24, "#14161b", weight="BOLD").move_to(got)
        rest.move_to([full.get_left()[0] + w * 5 / 8, full.get_y(), 0])
        hide(p)
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(p), Create(full)],
            2: [show(p, 1)],
            3: [Create(hl(part(p.lines[1], "huge:  32 MB", GREEDY), GREEN), run_time=0.6), [GrowFromEdge(got, LEFT, run_time=0.8), FadeIn(lab, run_time=0.8)]],
            4: [FadeIn(rest)],
        })


class Pieces(S):
    SID = "pieces"

    def body(self):
        t = title("A bus needs ten in a row")
        used = {0, 1, 3, 4, 5, 8, 10, 11, 12, 15, 16, 18, 19, 21, 24, 25, 27}
        lot = VGroup(*[Rectangle(width=0.8, height=1.0, color=DIM, stroke_width=2).set_fill(BLUE if i in used else PANEL, 0.8)
                       for i in range(28)]).arrange_in_grid(2, 14, buff=0.08)
        car = Rectangle(width=0.7, height=0.55, stroke_width=0).set_fill(YELLOW, 1)
        bus = VGroup(Rectangle(width=6.4, height=0.8, stroke_width=0).set_fill(GREEN, 1),
                     T("huge page: 2 MB in one piece", 24, "#14161b", weight="BOLD"))
        bus[1].move_to(bus[0])
        fit(stack(lot, bus, buff=1.1))
        car.move_to([lot[2].get_x(), bus.get_y(), 0])
        lab = T("free spots, but scattered", 24, DIM).next_to(lot, DOWN, buff=0.2)
        self.add(t)
        self.play_all(9, {
            0: [FadeIn(lot)],
            1: [up(lab)],
            2: [FadeIn(car, run_time=0.4), car.animate(run_time=0.7).move_to(lot[2])],
            3: [FadeIn(bus[0])],
            5: [FadeIn(bus[1])],
        })


class When(S):
    SID = "when"

    def body(self):
        t = title("When is it worth it?")
        a = box("not much help", 5.2, 1.6, DIM, size=28, sub="little memory, or read in order", subsize=19)
        b = box("worth a try", 5.2, 1.6, GREEN, size=28, sub="jumping around in a lot of memory", subsize=19)
        r = row(chip("try", BLUE, 26), chip("check", YELLOW, 26), chip("measure", GREEN, 26), buff=0.9)
        fit(stack(row(a, b, buff=1.2), r, buff=1.0))
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.add(t)
        self.play_all(8, {
            2: [FadeIn(a)],
            4: [FadeIn(b)],
            6: [FadeIn(r[0]), [GrowArrow(a1), FadeIn(r[1])], [GrowArrow(a2), FadeIn(r[2])]],
        })


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("the TLB", "sticky notes with found pages", YELLOW),
                 ("too many pages", "the notes run out, and you wait", RED),
                 ("huge page", "one note covers 512 times more", GREEN),
                 ("madvise", "a wish: check it, and measure", BLUE)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.2, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next: out-of-order execution", PURPLE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            3: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            4: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            6: [up(nx)],
        })
