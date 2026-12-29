"""cpp08 scenes. Terminal text is copied from demo/out.txt (laptop, Ubuntu 24.04, g++ 13.3,
libstdc++ 13, x86-64); code panels are excerpts of the demo files."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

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


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def lines(panel, a, b, color=YELLOW):
    return hl(VGroup(*panel.lines[a:b]), color)


def obj(name, val, color=BLUE, w=2.4, h=1.3, size=36):
    """An object with its value: VGroup(frame, name, value)."""
    b = box(" ", w, h, color)
    n = T(name, 20, DIM).move_to([0, h / 2 - 0.27, 0])
    v = T("0" if val == " " else str(val), size, FG, weight="BOLD").move_to([0, -0.18, 0])
    if val == " ":                      # empty: an invisible placeholder
        v.set_opacity(0)
    return VGroup(b[0], n, v)


def val(o, s, color=FG, size=36):
    """A value text at the value position of an obj() (works for an empty one too)."""
    return T(str(s), size, color, weight="BOLD").move_to(o[0].get_center() + DOWN * 0.14 * o[0].height)


def chg(o, s, color=FG, size=36):
    """Fade the value of an obj() over to a new one (use inside one parallel step)."""
    v = val(o, s, color, size)
    old = o[2]
    o.remove(old)
    o.add(v)
    return [FadeOut(old), FadeIn(v)]


def dim(o):
    return o.animate.set_opacity(0.25)


def intro_card(num, name, size=54):
    kick = T(f"SYSTEMS PROGRAMMING  ·  C++  ·  {num}", 20, BLUE, weight="BOLD")
    return kick, T(name, size, weight="BOLD"), Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)


def recap_rows(items, nxt):
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.25)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.4))
    return g, n


ENV = "bash  (laptop, Ubuntu 24.04, g++ 13.3)"
SHORT = ENV + "  # shortened"
ADDR = "0x6474d92fc2b0"


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick, big, bar = intro_card("08", "A pointer that cleans up")
        a, b = chip("new", GREEN, 30), chip("delete ?", RED, 30)
        r = row(a, b, buff=3.0)
        u = box("unique_ptr", 5.0, 1.1, BLUE, size=32)
        fit(stack(kick, big, bar, r, u, buff=0.5), top=3.3)
        ar = arrow(a, b, how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)], [FadeIn(a), GrowArrow(ar), FadeIn(b)])
        self.L(1, Indicate(b, color=RED))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(u[0]))
        self.L(5, FadeIn(u[1]))
        self.L(6)
        self.L(7)


class LeakCode(Sec):
    SID = "leak_code"

    def body(self):
        t = title("Can you spot the problem?")
        c = code(["void work(bool fail) {", "    Res* r = new Res;", "    may_throw(fail);", "    delete r;", "}"], 30, head="demo/leak.cpp (shortened)")
        n = chip("an error jumps out here: delete never runs", RED, 25)
        fit(stack(c, n, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[1], GREEN)))
        self.L(1, Transform(h, hl(c.lines[2])), Transform(h, hl(c.lines[3], GREEN)))
        self.L(2, FadeOut(h))
        self.L(3)
        self.L(4, [Create(h1 := hl(c.lines[1], GREEN)), Create(h2 := hl(c.lines[3], GREEN))])
        self.L(5, [FadeOut(h1), FadeOut(h2)], Create(k := hl(c.lines[2], RED)))
        self.L(6)
        self.L(7, up(n))
        self.L(8, Transform(k, hl(c.lines[3], RED)))
        self.L(9)


class LeakRun(Sec):
    SID = "leak_run"

    def body(self):
        t = title("With a raw pointer")
        p = term(["$ ./leak", "work(false):", "  Res built", "  Res destroyed", "work(true):", "  Res built", "  caught: boom"], 25, head=ENV)
        o = box("Res", 3.4, 1.3, RED, size=28, sub="still in memory", subsize=20)
        fit(row(p, o, buff=1.4))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 3), show(p, 3))
        self.L(2, show(p, 4))
        self.L(3)
        self.L(4, show(p, 5), show(p, 6))
        self.L(5, Create(h := lines(p, 5, 7, RED)))
        self.L(6, FadeIn(o))
        self.L(7)
        self.L(8)
        self.L(9)


class Fixed(Sec):
    SID = "fixed"

    def body(self):
        t = title("With a unique_ptr")
        c = code(["void work(bool fail) {", "    auto r = std::make_unique<Res>();", "    may_throw(fail);", "}"], 25, head="demo/leak.cpp (shortened)")
        p = term(["$ ./leak_fixed", "work(true):", "  Res built", "  Res destroyed", "  caught: boom"], 24, head=SHORT)
        fit(stack(c, p, buff=0.4))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[1], GREEN)))
        self.L(1, FadeOut(h))
        self.L(2, FadeIn(p), show(p, 1, 3))
        self.L(3, show(p, 3), Create(hl(p.lines[3], GREEN)))
        self.L(4)
        self.L(5, show(p, 4))
        self.L(6)
        self.L(7)
        self.L(8)


class Key(Sec):
    SID = "key"

    def body(self):
        t = title("One car, one key")
        a = box("you", 2.8, 1.2, BLUE, size=28)
        car = box("the car", 3.2, 1.4, PURPLE, size=28, sub="the object", subsize=20)
        b = box("a friend", 2.8, 1.2, GREEN, size=28)
        r = row(a, car, b, buff=1.6)
        n1 = chip("hand it over: yes", GREEN, 25)
        n2 = chip("copy it: no", RED, 25)
        fit(stack(r, row(n1, n2, buff=0.8), buff=1.8))
        k = chip("key", YELLOW, 24).next_to(a, DOWN, buff=0.25)
        kb = k.copy().next_to(b, DOWN, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(car), [FadeIn(a), FadeIn(k)])
        self.L(2)
        self.L(3, Indicate(a, color=BLUE))
        self.L(4, FadeIn(b), k.animate.move_to(kb), up(n1))
        self.L(5)
        self.L(6, up(n2))
        self.L(7)
        self.L(8)
        self.L(9, Indicate(k, color=YELLOW))
        self.L(10)


class Transfer(Sec):
    SID = "transfer"

    def body(self):
        t = title("Handing over the key")
        c = code(["auto a = make(1);", "std::unique_ptr<Res> b = std::move(a);"], 24, head="demo/transfer.cpp (excerpt)")
        a, b = obj("a", "...c2b0", BLUE, 2.8, 1.2, 28), obj("b", " ", GREEN, 2.8, 1.2, 28)
        o = box("Res(1)", 3.0, 1.2, PURPLE, size=26, sub="at ...c2b0", subsize=18)
        g = row(a, o, b, buff=1.5)
        p = term(["$ ./transfer", f"  Res(1) built at {ADDR}", f"after move: a.get()=(nil)  b.get()={ADDR}"], 21, head=SHORT)
        fit(stack(c, g, p, buff=0.4))
        hide(p)
        a1, a2 = arrow(a, o, how="right"), arrow(b, o, how="right")
        nul = val(a, "null", DIM, 28)
        vb = val(b, "...c2b0", FG, 28)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, [FadeIn(a), FadeIn(o), GrowArrow(a1)], [FadeIn(p), show(p, 1)])
        self.L(3, FadeIn(b))
        self.L(4, show(p, 2), Create(h := hl(p.lines[2])))
        self.L(5, Indicate(o, color=PURPLE))
        self.L(6, FadeOut(h))
        self.L(7, [GrowArrow(a2), FadeIn(vb)], [FadeOut(a1), FadeOut(a[2]), FadeIn(nul)])
        self.L(8, Indicate(nul, color=YELLOW))
        self.L(9)


class NoCopy(Sec):
    SID = "no_copy"

    def body(self):
        t = title("Two keys? Not allowed")
        c = code(["std::unique_ptr<Res> c = b;"], 28, head="demo/transfer.cpp (excerpt)")
        p = term(["transfer.cpp:33:30: error: use of deleted function",
                  "    ‘std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&)"], 20, head="g++ -DTRY_COPY  # shortened, wrapped")
        n = row(chip("give it away?", GREEN, 26), chip("or just lend it?", BLUE, 26), buff=0.8)
        fit(stack(c, p, n, buff=0.65))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0], RED)))
        self.L(2)
        self.L(3, FadeOut(h), FadeIn(p))
        self.L(4)
        self.L(5, Create(hl(p.lines[0], RED)))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, 1.5, up(n[0]), up(n[1]))


class Functions(Sec):
    SID = "functions"

    def body(self):
        t = title("Give it away, or lend it?")
        a = code(["void sink(std::unique_ptr<Res> p)"], 25)
        b = code(["void peek(const Res& r)"], 25)
        ra = row(a, chip("takes the key", RED, 24), buff=0.7)
        rb = row(b, chip("only looks", GREEN, 24), buff=0.7)
        p = term(["$ ./transfer", "  peek sees Res(1)", "  sink owns Res(1)", "  Res(1) destroyed", "after sink: b is null"], 23, head=SHORT)
        fit(stack(ra, rb, p, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, up(ra[1]))
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5)
        self.L(6, up(rb[1]))
        self.L(7, FadeIn(p), show(p, 1))
        self.L(8, show(p, 2, 4))
        self.L(9, show(p, 4))
        self.L(10)
        self.L(11)
        self.L(12)


class Lend(Sec):
    SID = "lend"

    def body(self):
        t = title("Lending is the normal case")
        o = box("unique_ptr", 3.8, 1.3, YELLOW, size=28, sub="keeps the key", subsize=20)
        f = box("your function", 3.8, 1.3, BLUE, size=28, sub="borrows for a moment", subsize=20)
        r = row(o, f, buff=3.0)
        k = row(chip("a reference: *p", GREEN, 25), chip("a raw pointer: p.get()", GREEN, 25), buff=0.8)
        n = chip("never delete what get() returned", RED, 25)
        fit(stack(r, k, n, buff=0.75))
        ar = arrow(o, f, how="right")
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1)
        self.L(2)
        self.L(3, [FadeIn(o), GrowArrow(ar)], up(k[0]))
        self.L(4, up(k[1]))
        self.L(5)
        self.L(6, Indicate(k[1], color=GREEN))
        self.L(7, Indicate(o, color=YELLOW))
        self.L(8, up(n))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What does it cost?")
        p = term(["$ ./sizes", "int*                                            8",
                  "std::unique_ptr<int>                            8"], 23, head=SHORT + ", sizes in bytes")
        a = box("raw pointer", 4.6, 1.0, BLUE, size=25, sub="one address", subsize=18)
        b = box("unique_ptr", 4.6, 1.0, GREEN, size=25, sub="one address", subsize=18)
        n = T("passed by value: through memory, not in a register", 24, YELLOW)
        fit(stack(p, row(a, b, buff=0.8), n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, show(p, 1), FadeIn(a))
        self.L(4, show(p, 2), FadeIn(b))
        self.L(5, Create(h := lines(p, 1, 3, GREEN)))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9, up(n))
        self.L(10)
        self.L(11)


class Inside(Sec):
    SID = "inside"

    def body(self):
        t = title("Inside a unique_ptr")
        a = box("the address", 5.0, 1.5, BLUE, size=30, sub="8 bytes", subsize=22)
        d = box("the deleter", 5.0, 1.5, YELLOW, size=30, sub="calls delete", subsize=22)
        r = row(a, d, buff=0.3)
        fr = box(" ", r.width + 0.7, 2.3, DIM)[0]
        r.move_to(fr)
        n = chip("no data, so it takes no space", GREEN, 26)
        fit(stack(VGroup(fr, r), n, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(fr))
        self.L(2, FadeIn(a[0]), FadeIn(a[1][0]), [FadeIn(d[0]), FadeIn(d[1][0])])
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(d[1][1]))
        self.L(6)
        self.L(7, d[0].animate.set_stroke(opacity=0.3))
        self.L(8, up(n))
        self.L(9, FadeIn(a[1][1]))


class Deleter(Sec):
    SID = "deleter"

    def body(self):
        t = title("Your own deleter")
        r = row(chip("fopen", GREEN, 28), chip("fclose", RED, 28), buff=2.4)
        c = code(["struct FileCloser {", "    void operator()(std::FILE* f) const noexcept {", "        std::fclose(f);", "    }", "};",
                  "using File = std::unique_ptr<std::FILE, FileCloser>;"], 23, head="demo/file.cpp (shortened)")
        fit(stack(r, c, buff=0.6))
        ar = arrow(r[0], r[1], how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(r[0]))
        self.L(3, GrowArrow(ar), FadeIn(r[1]))
        self.L(4)
        self.L(5)
        self.L(6)
        for l in c.lines[5:]:
            l.set_opacity(0)
        self.L(7, FadeIn(c), Create(h := hl(c.lines[2], RED)))
        self.L(8, show(c, 5), Transform(h, hl(c.lines[5], GREEN)))
        self.L(9)
        self.L(10)
        self.L(11, FadeOut(h))


class FileRun(Sec):
    SID = "file_run"

    def body(self):
        t = title("A file that closes itself")
        p = term(["$ ./file", "bytes in /etc/hostname: 14", "f is empty, g is open", "missing is empty", "leaving main:", "  FileCloser: fclose"], 23, head=ENV)
        q = term(['openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 3', "close(3)                                = 0"], 21, head="strace ./file  # shortened")
        fit(stack(p, q, buff=0.4, aligned_edge=LEFT))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 1))
        self.L(1, show(p, 2), Create(h := hl(p.lines[2])))
        self.L(2, FadeOut(h))
        self.L(3)
        self.L(4, show(p, 3))
        self.L(5, show(p, 4))
        self.L(6)
        self.L(7, show(p, 5), Create(hl(p.lines[5], GREEN)))
        self.L(8)
        self.L(9, FadeIn(q))
        self.L(10)
        self.L(11)


class Sizes(Sec):
    SID = "sizes"

    def body(self):
        t = title("Size with a deleter")
        p = term(["$ ./sizes", "std::unique_ptr<int, Empty>                     8",
                  "std::unique_ptr<int, decltype(stateless)>       8",
                  "std::unique_ptr<int, void (*)(int*)>           16"], 23, head=SHORT + ", sizes in bytes")
        a = box("address", 3.4, 1.0, BLUE, size=25, sub="8 bytes", subsize=18)
        f = box("which function", 3.4, 1.0, RED, size=25, sub="8 bytes", subsize=18)
        n = T("bigger only when there's something to remember", 25, YELLOW)
        fit(stack(p, row(a, f, buff=0), n, buff=0.55))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 1), FadeIn(a))
        self.L(3, show(p, 2))
        self.L(4)
        self.L(5, FadeIn(f))
        self.L(6, show(p, 3))
        self.L(7, Create(hl(p.lines[3], RED)))
        self.L(8)
        self.L(9, up(n))


class TwoOwners(Sec):
    SID = "two_owners"

    def body(self):
        t = title("How to make a second key")
        c = code(["int* raw = new int(1);", "std::unique_ptr<int> a(raw);", "std::unique_ptr<int> b(raw);"], 25, head="demo/mistakes.cpp (excerpt)")
        p = term(["ERROR: AddressSanitizer: attempting double-free"], 24, head="./mistakes  # shortened")
        n = chip("auto p = std::make_unique<int>(1);", GREEN, 25)
        fit(stack(c, p, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(h := lines(c, 0, 2)))
        self.L(3, Transform(h, hl(c.lines[2], RED)))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(p), Create(hl(p.lines[0], RED)))
        self.L(8)
        self.L(9, FadeOut(h))
        self.L(10, up(n))
        self.L(11)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g, n = recap_rows((("a unique_ptr is the only key to its object", YELLOW),
                           ("you can move it, but not copy it", BLUE),
                           ("to look at the object, take a reference", GREEN),
                           ("as small as a raw pointer, and it can close files", PURPLE)),
                          "Next: C++ 09, shared_ptr")
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))
        self.L(5, up(g[3]))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
