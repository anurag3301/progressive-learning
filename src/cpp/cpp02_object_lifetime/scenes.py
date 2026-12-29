"""cpp02 scenes. Terminal text is copied from demo/out.txt (real run of demo/run.sh, WSL Ubuntu 24.04,
GCC 13.3, valgrind 3.22); code panels are excerpts of the demo files."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

SH = "bash  (WSL Ubuntu 24.04, GCC 13.3)  # shortened"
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


def intro_card(kicker, name, extra, size=56):
    """Title card: kicker, title, blue bar, then one picture below."""
    kick, big = T(kicker, 20, BLUE, weight="BOLD"), T(name, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, extra, buff=0.55), top=3.3)
    return kick, big, bar


def recap(sec, rows, nxt):
    """Recap: sentence 0 is a lead-in, one row per sentence, the last sentence is the pointer."""
    t = title("What to remember")
    g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in rows], buff=0.22)
    n = T("Next: " + nxt, 22, DIM)
    fit(stack(g, n, buff=0.35))
    sec.add(t)
    sec.L(0)
    for i, r in enumerate(g):
        sec.L(i + 1, up(r))
    sec.L(len(rows) + 1, up(n))


def life(name, color, w, size=20):
    """A lifetime bar with its name on it."""
    r = Rectangle(width=w, height=0.55, color=color, fill_color=color, fill_opacity=0.3, stroke_width=2)
    return VGroup(r, T(name, size, FG).move_to(r))


def ex(lines, name, size=22):
    return code(lines, size, head=f"{name} (excerpt)")


class Intro(Sec):
    SID = "intro"

    def body(self):
        r = row(chip("born", GREEN, 26), life("the life of an object", BLUE, 6.0, 22), chip("gone", RED, 26), buff=0.4)
        kick, big, bar = intro_card("SYSTEMS PROGRAMMING  ·  C++  ·  02", "When objects are born, and when they die", r, 48)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(r[0]))
        self.L(1, GrowFromEdge(r[1], LEFT), FadeIn(r[2]))
        self.L(2)
        self.L(3, Indicate(r[2], color=RED))
        self.L(4, GrowFromEdge(bar, LEFT))
        self.L(5)
        self.L(6)


class TracerScene(Sec):
    SID = "tracer"

    def body(self):
        t = title("An object that talks")
        c = code(["struct Tracer {", "    const char* name;",
                  "    explicit Tracer(const char* n) : name(n) {",
                  '        std::printf("  ctor %s\\n", name);', "    }",
                  '    ~Tracer() { std::printf("  dtor %s\\n", name); }', "};"], 22, head="tracer.h (excerpt)")
        n = row(chip("ctor = born", GREEN, 26), chip("dtor = died", RED, 26), buff=0.9)
        fit(stack(c, n, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1])))
        self.L(2, Transform(h, hl(c.lines[3], GREEN)), up(n[0]))
        self.L(3, Transform(h, hl(c.lines[5], RED)), up(n[1]))
        self.L(4, FadeOut(h))
        self.L(5)
        self.L(6)
        self.L(7)


class Hotel(Sec):
    SID = "hotel"

    def body(self):
        t = title("A room, and a guest")
        room, guest = life("the room: storage", YELLOW, 11.0, 24), life("the guest: lifetime", GREEN, 6.6, 24)
        note = T("room there, guest gone", 22, RED)
        fit(stack(room, guest, note, buff=0.8))
        note.move_to([guest.get_right()[0] + 1.2, note.get_y(), 0])
        gone = Rectangle(width=room.get_right()[0] - guest.get_right()[0], height=0.55, color=RED, stroke_width=3)
        gone.next_to(guest, RIGHT, buff=0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, GrowFromEdge(room, LEFT))
        self.L(3, GrowFromEdge(guest, LEFT))
        self.L(4)
        self.L(5)
        self.L(6, Indicate(room, color=YELLOW))
        self.L(7, [Create(gone), FadeIn(note)])


class Scope(Sec):
    SID = "scope"

    def body(self):
        t = title("Local objects: the closing brace")
        c = ex(["{", '    Tracer a("a");', '    Tracer b("b");', '    std::printf("  leaving scope\\n");', "}"], "storage.cpp", 22)
        p = term(["$ ./storage", "  ctor a", "  ctor b", "  leaving scope", "  dtor b", "  dtor a"], 24, head="output (excerpt)")
        n = chip("automatic storage", BLUE, 24)
        fit(stack(row(c, p, buff=0.7), n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, FadeIn(p))
        self.L(4, show(p, 1), show(p, 2))
        self.L(5, show(p, 3), Create(h := hl(c.lines[4])))
        self.L(6, show(p, 4, 6))
        self.L(7)
        self.L(8, Indicate(c.lines[4], color=YELLOW))
        self.L(9, FadeOut(h), up(n))


class Reverse(Sec):
    SID = "reverse"

    def body(self):
        t = title("Last in, first out")
        a, b = life("a", BLUE, 9.0, 26), life("b", GREEN, 5.4, 26)
        s = row(chip("socks on", BLUE, 23), chip("shoes on", GREEN, 23), chip("shoes off", GREEN, 23), chip("socks off", BLUE, 23), buff=0.5)
        n = chip("b may use a, so b goes first", YELLOW, 25)
        fit(stack(stack(a, b, buff=0.3), s, n, buff=0.75))
        self.add(t)
        self.L(0)
        self.L(1, GrowFromEdge(a, LEFT))
        self.L(2, GrowFromEdge(b, LEFT))
        self.L(3)
        self.L(4, FadeIn(s[0]), FadeIn(s[1]))
        self.L(5, FadeIn(s[2]), FadeIn(s[3]))
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(b, color=GREEN))
        self.L(9)
        self.L(10)


class Globals(Sec):
    SID = "globals"

    def body(self):
        t = title("A global: longer than main")
        c = ex(['Tracer global("global");', "", "int main() {", '    std::printf("main starts\\n");', "    // ...",
                '    std::printf("main returns\\n");', "}"], "storage.cpp", 21)
        p = term(["$ ./storage", "  ctor global", "main starts", "  ...", "main returns", "  ...", "  dtor global"], 24, head="output (shortened)")
        n = chip("static storage", PURPLE, 24)
        fit(stack(row(c, p, buff=0.7), n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0], PURPLE)))
        self.L(1)
        self.L(2, FadeIn(p), show(p, 1))
        self.L(3, show(p, 2), Create(g := hl(p.lines[1], GREEN)))
        self.L(4)
        self.L(5)
        self.L(6, show(p, 3, 7))
        self.L(7, Transform(g, hl(p.lines[6], RED)))
        self.L(8, FadeOut(h), FadeOut(g))
        self.L(9, up(n))


class Fiasco(Sec):
    SID = "fiasco"

    def body(self):
        t = title("Which file goes first?")
        a, b = box("file one", 4.0, 1.5, BLUE, size=26, sub="a global", subsize=20), box("file two", 4.0, 1.5, GREEN, size=26, sub="needs that global", subsize=20)
        r = row(b, a, buff=2.6)
        n = chip("order between files: not promised", RED, 25)
        fit(stack(r, n, buff=1.0))
        ar = arrow(b, a, YELLOW, how="right")
        q = T("ready?", 24, YELLOW).next_to(ar, UP, buff=0.15)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b))
        self.L(3, GrowArrow(ar))
        self.L(4, FadeIn(q))
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)


class StaticLocal(Sec):
    SID = "staticlocal"

    def body(self):
        t = title("Built on the first visit")
        c = ex(["void f() {", '    static Tracer local("static local");', '    std::printf("  f() runs\\n");', "}", "// in main:", "f();", "f();"], "storage.cpp", 21)
        p = term(["$ ./storage", "  ctor static local", "  f() runs", "  f() runs"], 24, head="output (excerpt)")
        n = chip("when needed, and only once", GREEN, 25)
        fit(stack(row(c, p, buff=0.6), n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(1)
        self.L(2, [FadeIn(p), Transform(h, hl(c.lines[5]))], show(p, 1, 3))
        self.L(3, Transform(h, hl(c.lines[6])), show(p, 3))
        self.L(4, FadeOut(h))
        self.L(5, up(n))
        self.L(6)
        self.L(7)


class Ending(Sec):
    SID = "ending"

    def body(self):
        t = title("Who goes last?")
        g, m, s = life("global", PURPLE, 11.0, 24), life("main", DIM, 6.4, 24), life("static local", GREEN, 5.4, 24)
        bars = VGroup(g, m, s)
        p = term(["main returns", "  dtor static local", "  dtor global"], 24, head="output (the last lines)")
        n = chip("std::exit: locals are skipped", RED, 24)
        fit(stack(stack(g, m, s, buff=0.25), row(p, n, buff=0.9), buff=0.6))
        x0 = g.get_left()[0]
        m.move_to([x0 + 1.2 + m.width / 2, m.get_y(), 0])
        s.move_to([x0 + 4.0 + s.width / 2, s.get_y(), 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, Create(h := hl(p.lines[1], GREEN)), Transform(h, hl(p.lines[2], PURPLE)))
        self.L(4)
        self.L(5, FadeOut(h), [GrowFromEdge(b, LEFT) for b in bars])
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)


class ThreadScene(Sec):
    SID = "thread"

    def body(self):
        t = title("One for each thread")
        c = ex(['thread_local Tracer tl("thread_local");'], "storage.cpp", 23)
        p = term(["$ ./storage", "  ctor thread_local", "  thread uses thread_local", "  dtor thread_local"], 24, head="output (excerpt)")
        a = life("the new thread", BLUE, 8.0, 22)
        fit(stack(c, a, p, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, GrowFromEdge(a, LEFT), FadeIn(p))
        self.L(4, show(p, 1, 3), show(p, 3))
        self.L(5, Indicate(a, color=BLUE))
        self.L(6)


class Heap(Sec):
    SID = "heap"

    def body(self):
        t = title("new and delete: you decide")
        c = ex(['Tracer* p = new Tracer("heap");', "delete p;"], "storage.cpp", 25)
        p = term(["$ ./storage", "  ctor heap", "  dtor heap"], 25, head="output (excerpt)")
        n = chip("dynamic storage", YELLOW, 25)
        fit(stack(c, p, n, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := hl(c.lines[0], GREEN)))
        self.L(3, Transform(h, hl(c.lines[1], RED)))
        self.L(4)
        self.L(5, [FadeOut(h), FadeIn(p)], show(p, 1), show(p, 2))
        self.L(6, up(n))
        self.L(7)


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("The one we forgot")
        c = ex(['Tracer* p = new Tracer("leaked");', 'Tracer* q = new Tracer("freed");', "delete q;"], "leak.cpp", 22)
        p = term(["$ ./leak", "  ctor leaked", "  ctor freed", "  dtor freed"], 24)
        n = chip("dtor leaked: never happened", RED, 25)
        fit(stack(row(c, p, buff=0.6), n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(2, FadeOut(h), FadeIn(p))
        self.L(3, show(p, 1))
        self.L(4, show(p, 2), show(p, 3))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, Create(hl(p.lines[1], RED)), up(n))
        self.L(9)
        self.L(10)


class Valgrind(Sec):
    SID = "valgrind"

    def body(self):
        t = title("Somebody who keeps count")
        p = term(["$ valgrind --leak-check=full ./leak", "8 bytes in 1 blocks are definitely lost",
                  "   at 0x4846FA3: operator new(unsigned long)", "   by 0x1091C3: main (leak.cpp:4)"], 23,
                 head="valgrind 3.22  # shortened")
        n = row(chip("delete by hand", RED, 25), chip("let an object own it", GREEN, 25), buff=0.9)
        fit(stack(p, n, buff=0.9))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3)
        self.L(4, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(5, show(p, 2, 4), Transform(h, hl(p.lines[3])))
        self.L(6, FadeOut(h), up(n[0]))
        self.L(7, up(n[1]))
        self.L(8)


class Temps(Sec):
    SID = "temps"

    def body(self):
        t = title("Gone at the semicolon")
        c = ex(['std::printf("1: plain temporary\\n");', 'make("temp");', 'std::printf("1: next statement\\n");'], "temps.cpp", 22)
        p = term(["$ ./temps", "1: plain temporary", "  ctor temp", "  dtor temp", "1: next statement"], 23, head="output (excerpt)")
        fit(stack(c, p, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(3, FadeIn(p), show(p, 1, 5))
        self.L(4)
        self.L(5, Transform(h, hl(c.lines[1][-1], RED)))
        self.L(6)
        self.L(7)


class Extend(Sec):
    SID = "extend"

    def body(self):
        t = title("A reference keeps it alive")
        c = ex(['const Tracer& r = make("extended");', 'std::printf("2: still alive: %s\\n", r.name);'], "temps.cpp", 22)
        p = term(["$ ./temps", "  ctor extended", "2: still alive: extended", "3: end of main", "  dtor extended"], 22, head="output (excerpt)")
        n = code(['const Tracer& r = pass(make("temp"));   // too late'], 20, head="dangle.cpp (comment added)")
        fit(stack(c, p, n, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, FadeOut(h), FadeIn(p))
        self.L(3, show(p, 1))
        self.L(4, show(p, 2))
        self.L(5, show(p, 3, 5))
        self.L(6)
        self.L(7, Create(hl(p.lines[2], GREEN)))
        self.L(8)
        self.L(9, up(n))


class Dangle(Sec):
    SID = "dangle"

    def body(self):
        t = title("The key to an empty room")
        c = ex(["const Tracer& bad() {", '    Tracer t("local");', "    return t;", "}"], "dangle.cpp", 23)
        p = term(["$ g++ -std=c++20 -Wall -O0 dangle.cpp -o dangle", "warning: reference to local variable ‘t’ returned [-Wreturn-local-addr]"], 20, head=SH)
        n = chip("will the object live longer than my reference?", YELLOW, 24)
        fit(stack(c, p, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[2])))
        self.L(2, Transform(h, hl(c.lines[3], RED)))
        self.L(3, Indicate(c.lines[1], color=RED))
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(h), FadeIn(p))
        self.L(7)
        self.L(8, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        recap(self, [("local: dies at the closing brace, last in, first out", BLUE), ("global and static: until main is over", PURPLE),
                     ("new: until you delete it", YELLOW), ("temporary: until the semicolon", GREEN),
                     ("never keep a reference to a dead object", RED)],
              "C++ 03, values with a name, and values without one")
