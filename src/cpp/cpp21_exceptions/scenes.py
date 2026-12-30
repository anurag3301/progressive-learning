"""cpp21 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
g++ 13.3, x86-64). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3)"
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


def rooms(w=4.2, h=1.0, buff=0.65, names=("main", "load_song", "read_file")):
    """The calls as rooms, main on top."""
    return stack(*[box(n, w, h, BLUE, size=26) for n in names], buff=buff)


def stroke(b, c):
    return b[0].animate.set_stroke(c)


def part(panel, i, src, sub, last=False):
    """The glyphs of `sub` in line i (src = that line's text). Manim may leave the spaces
    out of the line's glyphs, so count characters accordingly."""
    ln = panel.lines[i]
    k = src.rindex(sub) if last else src.index(sub)
    a, b = k, k + len(sub)
    if len(ln) != len(src):
        a, b = len(src[:a].replace(" ", "")), len(src[:b].replace(" ", ""))
    return VGroup(*ln[a:b])


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  21", 20, BLUE, weight="BOLD")
        big = T("How exceptions work", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("main", 2.8, 1.0, BLUE, size=26), box("a function", 2.8, 1.0, BLUE, size=26),
                box("you", 2.8, 1.0, BLUE, size=26), buff=1.2)
        n = chip("the disk is gone", RED, 25)
        fit(stack(kick, big, bar, r, n, buff=0.5), top=3.3)
        n.set_x(r[2].get_x())
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, FadeIn(r[0]), [GrowArrow(a1), FadeIn(r[1])], [GrowArrow(a2), FadeIn(r[2])])
        self.L(2, [up(n), stroke(r[2], RED)])
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, Indicate(r[1], color=YELLOW))
        self.L(7)
        self.L(8, GrowFromEdge(bar, LEFT))


class Rooms(Sec):
    SID = "rooms"

    def body(self):
        t = title("Every function is a room")
        r = row(box("a function", 3.4, 1.2, BLUE, size=26), box("the next one", 3.4, 1.2, BLUE, size=26), buff=2.2)
        c = code(["struct Room {",
                  "    const char* name;",
                  "    Room(const char* n) : name(n) { std::cout << \"enter \" << name << '\\n'; }",
                  "    ~Room() { std::cout << \"clean \" << name << '\\n'; }",
                  "};"], 22, head="demo/unwind.cpp (excerpt)")
        tidy = chip("tidy up before you leave", YELLOW, 24)
        fit(stack(r, tidy, c, buff=0.4))
        go = arrow(r[0], r[1], how="right").shift(UP * 0.25)
        back = arrow(r[1], r[0], how="right", color=GREEN).shift(DOWN * 0.25)
        self.add(t)
        self.L(0, FadeIn(r[0]))
        self.L(1, GrowArrow(go), FadeIn(r[1]))
        self.L(2, GrowArrow(back))
        self.L(3, up(tidy))
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(c))
        self.L(7, Create(h := hl(c.lines[2])), 0.5, Transform(h, hl(c.lines[3], GREEN)))
        self.L(8)


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("Somebody throws, somebody catches")
        a = code(["void read_file() {",
                  "    Room r(\"read_file\");",
                  "    throw std::runtime_error(\"disk is gone\");",
                  "    std::cout << \"never printed\\n\";",
                  "}"], 22, head="demo/unwind.cpp (excerpt)")
        b = code(["void load_song() {",
                  "    Room r(\"load_song\");",
                  "    read_file();",
                  "    std::cout << \"never printed\\n\";",
                  "}"], 22, head="demo/unwind.cpp (excerpt)")
        m = code(["try { load_song(); }",
                  "catch (const std::exception& e) { ... }"], 22, head="main (shortened)")
        fit(stack(row(b, a, buff=0.5), m, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b), Create(h := hl(b.lines[2])))
        self.L(2, FadeIn(a), Transform(h, hl(a.lines[2], RED)))
        self.L(3, Transform(h, hl(a.lines[3])))
        self.L(4, FadeIn(m), Transform(h, hl(m.lines[1], GREEN)))
        self.L(5, Transform(h, hl(VGroup(*b.lines[1:4]), BLUE)))
        self.L(6)
        self.L(7, FadeOut(h))


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("The way back up")
        p = term(["$ ./unwind", "enter load_song", "enter read_file", "clean read_file", "clean load_song",
                  "caught: disk is gone", "still running"], 24, head=ENV)
        r = rooms()
        fit(row(p, r, buff=0.9))
        hide(p)
        d1, d2 = arrow(r[0], r[1], how="down"), arrow(r[1], r[2], how="down")
        u1, u2 = arrow(r[1], r[0], how="up", color=GREEN), arrow(r[2], r[1], how="up", color=GREEN)
        n = T("stack unwinding", 26, YELLOW, weight="BOLD").next_to(r, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, [FadeIn(r), show(p, 1)], [GrowArrow(d1), show(p, 2)], GrowArrow(d2))
        self.L(2, stroke(r[2], RED))
        self.L(3, [show(p, 3), FadeOut(d2)], [GrowArrow(u2), stroke(r[2], GREEN)])
        self.L(4, [show(p, 4), FadeOut(d1), GrowArrow(u1), stroke(r[1], GREEN)])
        self.L(5, [show(p, 5), stroke(r[0], YELLOW)])
        self.L(6)
        self.L(7, Indicate(VGroup(*p.lines[3:5]), color=GREEN))
        self.L(8, show(p, 6))
        self.L(9, FadeIn(n))


class Search(Sec):
    SID = "search"

    def body(self):
        t = title("First look, then clean")
        r = rooms(4.0, 1.0)
        fit(r)
        asks = [chip(s, c, 23) for s, c in (("yes!", GREEN), ("no", DIM), ("no", DIM))]
        cl = [chip("clean", GREEN, 23) for _ in range(2)]
        for x, b in zip(asks, r):
            x.next_to(b, LEFT, buff=0.7)
        for x, b in zip(cl, r[1:]):
            x.next_to(b, RIGHT, buff=0.7)
        h1 = T("1. look", 26, YELLOW, weight="BOLD").move_to([asks[0].get_x() - 2.4, r[1].get_y(), 0])
        h2 = T("2. clean", 26, GREEN, weight="BOLD").move_to([cl[0].get_x() + 2.4, r[1].get_y(), 0])
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1)
        self.L(2, FadeIn(h1))
        self.L(3)
        self.L(4, FadeIn(asks[2]), FadeIn(asks[1]), FadeIn(asks[0]))
        self.L(5, stroke(r[0], GREEN))
        self.L(6, FadeIn(h2), FadeIn(cl[1]), FadeIn(cl[0]))
        self.L(7)
        self.L(8)
        self.L(9)


class Uncaught(Sec):
    SID = "uncaught"

    def body(self):
        t = title("What if nobody catches?")
        c = code(["int main() {", "    load_song();", "}"], 24, head="demo/uncaught.cpp (excerpt)")
        p = term(["$ ./uncaught", "enter load_song",
                  "terminate called after throwing an instance of 'std::runtime_error'",
                  "  what():  disk is gone", "Aborted (core dumped)"], 22, head=ENV)
        n = chip("no \"clean load_song\"", RED, 25)
        fit(stack(c, p, n, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, FadeIn(p), show(p, 1))
        self.L(4, show(p, 2, 5), Create(h := hl(p.lines[4], RED)))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9)


class Question(Sec):
    SID = "question"

    def body(self):
        t = title("How does it know the way out?")
        a = box("who called us?", 4.6, 1.1, BLUE, size=26)
        b = box("what to clean?", 4.6, 1.1, GREEN, size=26)
        q = row(a, b, buff=1.0)
        i = box("one idea: take notes in every room", 7.6, 1.0, YELLOW, size=26)
        n = chip("work on every call, for nothing", RED, 25)
        fit(stack(q, i, n, buff=0.75))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a), FadeIn(b))
        self.L(3)
        self.L(4, FadeIn(i))
        self.L(5)
        self.L(6)
        self.L(7, up(n))


class Map(Sec):
    SID = "map"

    def body(self):
        t = title("A map on the back of the door")
        a = box("a hotel", 4.6, 1.0, BLUE, size=28)
        b = box("your program", 4.6, 1.0, GREEN, size=28)
        rows = [("map behind the door", "table in the program file"),
                ("drawn when it was built", "written by the compiler"),
                ("read when there's a fire", "read when you throw")]
        l = stack(a, *[T(x, 25, FG) for x, _ in rows], buff=0.5)
        r = stack(b, *[T(y, 25, FG) for _, y in rows], buff=0.5)
        fit(row(l, r, buff=1.8))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(l[0]), FadeIn(l[1]))
        self.L(2)
        self.L(3, FadeIn(l[2]))
        self.L(4)
        self.L(5, FadeIn(l[3]))
        self.L(6, FadeIn(r[0]))
        self.L(7, FadeIn(r[1]), FadeIn(r[2]), FadeIn(r[3]))


class Proof(Sec):
    SID = "proof"

    def body(self):
        t = title("The normal path, twice")
        c = code(["void visit() {", "    Door d;", "    work();", "}"], 23, head="demo/tables.cpp (excerpt)")
        a = code(["call open_door", "call work", "call close_door"], 25, head="with exceptions", language="text")
        b = code(["call open_door", "call work", "call close_door"], 25, head="-fno-exceptions", language="text")
        cap = T("only the calls, simplified from objdump (the full listing is in the slides)", 17, DIM)
        fit(stack(c, row(a, b, buff=1.2), cap, buff=0.35))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[2], RED)))
        self.L(3, FadeOut(h))
        self.L(4, FadeIn(cap))
        self.L(5, FadeIn(a))
        self.L(6, FadeIn(b))
        self.L(7)
        self.L(8, [Create(hl(a[1], GREEN)), Create(hl(b[1], GREEN))])


class Cold(Sec):
    SID = "cold"

    def body(self):
        t = title("The cleaning code lives somewhere else")
        a = box("visit", 4.6, 1.5, BLUE, size=30, sub="runs every time", subsize=20)
        b = box("visit.cold", 4.6, 1.5, PURPLE, size=30, sub="runs after a throw", subsize=20)
        c = code(["call close_door", "call _Unwind_Resume"], 25, head="visit.cold: only the calls, from objdump", language="text")
        fit(stack(row(a, b, buff=2.4), c, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1)
        self.L(2, FadeIn(b))
        self.L(3, FadeIn(c), Create(h := hl(c.lines[0], GREEN)), 0.4, Transform(h, hl(c.lines[1])))
        self.L(4, FadeOut(h))
        self.L(5)
        self.L(6)
        self.L(7)


class Table(Sec):
    SID = "table"

    def body(self):
        t = title("The map: eh_frame")
        src = ["   LOC           CFA      rbx   ra    ",
               "0000000000000000 rsp+8    u     c-8   ",
               "0000000000000005 rsp+16   c-16  c-8   ",
               "0000000000000015 rsp+8    c-16  c-8   ",
               "0000000000000016 rsp+16   c-16  c-8   "]
        p = term(src, 25,
                 head="$ readelf --debug-dump=frames-interp with.o  # shortened: visit only")
        a, b = chip("where are we?", BLUE, 25), chip("how do we leave?", GREEN, 25)
        fit(stack(p, row(a, b, buff=1.4), buff=0.8))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, up(a), Create(h := hl(VGroup(*[part(p, i, src[i], src[i][:16]) for i in range(1, 5)]), BLUE)))
        self.L(3, up(b), Transform(h, hl(VGroup(*[part(p, i, src[i], src[i][17:].rstrip()) for i in range(1, 5)]), GREEN)))
        self.L(4, Transform(h, hl(p.lines[2])))
        self.L(5)
        self.L(6)
        self.L(7)


class Again(Sec):
    SID = "again"

    def body(self):
        t = title("One throw, with the map")
        r = rooms(4.0, 1.0)
        m = stack(T("the map", 26, YELLOW, weight="BOLD"),
                  chip("read_file: go to load_song", YELLOW, 22),
                  chip("load_song: go to main", YELLOW, 22),
                  chip("main: has a catch", GREEN, 22), buff=0.35)
        fit(row(r, m, buff=1.8))
        u2 = arrow(r[2], r[1], how="up", color=GREEN)
        u1 = arrow(r[1], r[0], how="up", color=GREEN)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, stroke(r[2], RED))
        self.L(2, FadeIn(m[0]))
        self.L(3, up(m[1]))
        self.L(4, up(m[2]))
        self.L(5, up(m[3]))
        self.L(6)
        self.L(7)
        self.L(8, [stroke(r[2], GREEN), GrowArrow(u2)], [stroke(r[1], GREEN), GrowArrow(u1)])
        self.L(9, stroke(r[0], YELLOW))
        self.L(10)


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What does it cost?", "10 calls deep, measured on a small VPS (demo/cost.cpp)")
        W = 8.0
        hd = [T("all fine", 26, GREEN, weight="BOLD"), T("it fails", 26, RED, weight="BOLD")]
        vals = [("return code", 19.9, BLUE), ("exception", 18.8, PURPLE), ("return code", 21.1, BLUE), ("exception", 5534.5, PURPLE)]
        ys = [1.05, 0.45, -1.0, -1.6]
        rows = []
        for (n, v, c), y in zip(vals, ys):
            lab = T(n, 23, FG)
            lab.move_to([-6.2 + lab.width / 2, y, 0])
            w = max(0.03, W * v / 5534.5)
            ln = Line([-3.9, y, 0], [-3.9 + w, y, 0], color=c, stroke_width=26)
            num = T(f"{v} ns", 22, FG)
            num.next_to(ln, RIGHT, buff=0.2)
            rows.append(VGroup(lab, ln, num))
        for h, y in zip(hd, (1.65, -0.4)):
            h.move_to([-6.2 + h.width / 2, y, 0])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, [FadeIn(rows[0][0]), FadeIn(rows[1][0])])
        self.L(3, FadeIn(hd[0]))
        self.L(4, FadeIn(rows[0][1:]), FadeIn(rows[1][1:]))
        self.L(5, FadeIn(hd[1]))
        self.L(6, FadeIn(rows[2]))
        self.L(7, FadeIn(rows[3][0], run_time=0.5), GrowFromEdge(rows[3][1], LEFT), FadeIn(rows[3][2], run_time=0.6))
        self.L(8)
        self.L(9)
        self.L(10)


class Rare(Sec):
    SID = "rare"

    def body(self):
        t = title("Exceptions are for the exceptional")
        a = box("a missing file", 5.2, 1.3, GREEN, size=28, sub="once in a while", subsize=20)
        b = box("half the input is wrong", 5.2, 1.3, RED, size=28, sub="all day long", subsize=20)
        x, y = chip("throw", GREEN, 28), chip("return value", BLUE, 28)
        fit(row(stack(a, x, buff=1.0), stack(b, y, buff=1.0), buff=1.4))
        a1, a2 = arrow(a, x, how="down"), arrow(b, y, how="down")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b))
        self.L(3)
        self.L(4)
        self.L(5, GrowArrow(a2), FadeIn(y))
        self.L(6, GrowArrow(a1), FadeIn(x))
        self.L(7)


class Middle(Sec):
    SID = "middle"

    def body(self):
        t = title("An error in the middle")
        c = code(["songs.clear();", "for (const auto& n : names) songs.push_back(load(n));"], 24,
                 head="demo/playlist.cpp (excerpt)")
        p = term(["before: [old one] [old two]", "can't read broken", "risky : [new one]"], 25,
                 head="$ ./playlist  # shortened")
        n = chip("not the old list, not the new list", RED, 25)
        fit(stack(c, p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, FadeIn(c), Create(h := hl(c.lines[0])), Transform(h, hl(c.lines[1])))
        self.L(4, show(p, 1))
        self.L(5, FadeOut(h))
        self.L(6, show(p, 2), Create(hl(p.lines[2], RED)))
        self.L(7, up(n))
        self.L(8)


class Safe(Sec):
    SID = "safe"

    def body(self):
        t = title("Build it on the side, then swap")
        c = code(["Songs fresh;", "for (const auto& n : names) fresh.push_back(load(n));", "songs.swap(fresh);"], 24,
                 head="demo/playlist.cpp (excerpt)")
        p = term(["can't read broken", "safe  : [old one] [old two]"], 25, head="$ ./playlist  # shortened")
        n = chip("risky work first, then swap", GREEN, 26)
        fit(stack(c, p, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])))
        self.L(3, Transform(h, hl(c.lines[1])))
        self.L(4, Transform(h, hl(c.lines[2], GREEN)))
        self.L(5)
        self.L(6, FadeIn(p))
        self.L(7, show(p, 1), Create(hl(p.lines[1], GREEN)))
        self.L(8, up(n))
        self.L(9)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("a throw", "walks back up, and cleans every room", BLUE),
                 ("the table", "knows the way out, so the normal path is free", GREEN),
                 ("the cost", "a throw is slow: keep it for rare things", RED),
                 ("then swap", "do the risky work on the side first", YELLOW)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in C++: errors without exceptions", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5)
        self.L(6, up(nx))
