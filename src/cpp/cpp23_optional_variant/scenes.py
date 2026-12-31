"""cpp23 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
g++ 13.3, x86-64). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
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


class S(Sec):
    def play_all(self, n, steps):
        """n sentences; steps maps a sentence number to its animations (none = just listen)."""
        for k in range(n):
            self.L(k, *steps.get(k, ()))


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  23", 20, BLUE, weight="BOLD")
        big = T("optional, variant and visit", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("two", 2.8, 1.1, GREEN, size=30), box("zero", 2.8, 1.1, GREEN, size=30),
                box("no answer", 3.4, 1.1, YELLOW, size=30), buff=0.9)
        fit(stack(kick, big, bar, r, buff=0.6), top=3.3)
        self.play_all(8, {
            0: [[FadeIn(kick), Write(big, run_time=1.2)]],
            1: [FadeIn(r[0]), FadeIn(r[1])],
            2: [FadeIn(r[2])],
            6: [GrowFromEdge(bar, LEFT)],
        })


class Magic(S):
    SID = "magic"

    def body(self):
        t = title("The magic number")
        c = code(["int find_volume(const Settings& s);    // -1 means: not found"], 25,
                 head="example (hand-written)")
        r = row(box("0", 3.4, 1.3, GREEN, size=34, sub="please be quiet", subsize=20),
                box("-1", 3.4, 1.3, RED, size=34, sub="not found?", subsize=20), buff=1.4)
        n = chip("set_volume(-1)", RED, 26)
        fit(stack(c, r, n, buff=0.65))
        c.lines[0][-18:].set_opacity(0)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(c)],
            4: [FadeIn(r[0])],
            5: [FadeIn(r[1])],
            6: [c.lines[0].animate.set_opacity(1)],
            9: [up(n)],
        })


class Optional(S):
    SID = "optional"

    def body(self):
        t = title("std::optional")
        ln = T("std::optional<int>", 38, mono=True)
        full = Rectangle(width=4.2, height=1.7, color=GREEN, stroke_width=4)
        empty = Rectangle(width=4.2, height=1.7, color=YELLOW, stroke_width=4)
        two = row(full, empty, buff=1.6)
        caps = row(T("a value", 26, GREEN), T("nothing", 26, YELLOW))
        n = chip("the type says: this might be empty", BLUE, 25)
        fit(stack(ln, two, caps, n, buff=0.5))
        caps[0].set_x(full.get_x())
        caps[1].set_x(empty.get_x())
        v = T("7", 52, FG, mono=True).move_to(full)
        self.add(t)
        self.play_all(10, {
            2: [FadeIn(ln)],
            4: [[Create(full), FadeIn(v), FadeIn(caps[0])], [Create(empty), FadeIn(caps[1])]],
            7: [up(n)],
        })


class OptCode(S):
    SID = "opt_code"

    def body(self):
        t = title("A value, or nothing")
        a = code(["std::optional<int> find_volume(const Settings& s) {",
                  "    auto it = s.find(\"volume\");",
                  "    if (it == s.end())",
                  "        return std::nullopt;            // nothing",
                  "    return it->second;                  // a value",
                  "}"], 22, head="demo/maybe.cpp (excerpt)")
        b = code(["auto v = find_volume(s);",
                  "if (v)",
                  "    std::cout << \"the volume is \" << *v << '\\n';",
                  "else",
                  "    std::cout << \"nobody set a volume\\n\";"], 22)
        fit(stack(a, b, buff=0.3))
        self.add(t)
        h = hl(a.lines[0], BLUE)
        self.play_all(9, {
            0: [FadeIn(a), Create(h)],
            1: [Transform(h, hl(a.lines[3]))],
            3: [Transform(h, hl(a.lines[4], GREEN))],
            4: [FadeOut(h), FadeIn(b)],
            5: [Create(g := hl(b.lines[2], GREEN))],
            6: [Transform(g, hl(b.lines[4]))],
            7: [FadeOut(g)],
        })


class OptRun(S):
    SID = "opt_run"

    def body(self):
        t = title("Zero isn't nothing")
        p = term(["$ ./maybe", "the volume is 0", "nobody set a volume", "with a default: 5"], 28, head=ENV)
        c = code(["find_volume({}).value_or(5)"], 27, head="demo/maybe.cpp (excerpt)")
        fit(stack(p, c, buff=0.65))
        hide(p)
        self.add(t, p)
        self.play_all(9, {
            1: [show(p, 1)],
            2: [show(p, 2)],
            6: [FadeIn(c)],
            7: [show(p, 3)],
        })


def states(sub=True):
    data = [("Idle", "", BLUE), ("Connecting", "attempt", YELLOW), ("Connected", "session", GREEN), ("Closed", "", DIM)]
    return row(*[box(n, 2.8, 1.3, c, size=26, sub=(s or "-") if sub else None, subsize=22) for n, s, c in data], buff=0.4)


class Phone(S):
    SID = "phone"

    def body(self):
        t = title("Always exactly one of these")
        ph = row(*[chip(s, FG, 25) for s in ("quiet", "ringing", "talking", "over")], buff=0.9)
        st = states()
        fit(stack(ph, st, buff=1.1))
        for a, b in zip(ph, st):
            a.set_x(b.get_x())
        ars = [arrow(a, b, how="down") for a, b in zip(ph, st)]
        self.add(t)
        subs = [st[1][1][1], st[2][1][1]]
        for s in (*subs, st[0][1][1], st[3][1][1]):
            s.set_opacity(0)
        self.play_all(10, {
            3: [[FadeIn(ph[0]), FadeIn(ph[1]), FadeIn(ph[2]), FadeIn(ph[3])]],
            6: [[*[GrowArrow(x) for x in ars], *[FadeIn(x[0]) for x in st], *[FadeIn(x[1][0]) for x in st]]],
            7: [subs[0].animate.set_opacity(1)],
            8: [subs[1].animate.set_opacity(1)],
        })


class StructWay(S):
    SID = "struct_way"

    def body(self):
        t = title("Everything in one struct")
        c = code(["struct Connection {",
                  "    Kind kind;",
                  "    int  attempt;      // only while connecting",
                  "    int  session;      // only while connected",
                  "};"], 25, head="example (hand-written)")
        r = row(box("kind", 3.0, 1.2, BLUE, size=24, sub="idle", subsize=22),
                box("attempt", 3.0, 1.2, DIM, size=24, sub="0", subsize=22),
                box("session", 3.0, 1.2, RED, size=24, sub="7 ?", subsize=22), buff=0.12)
        fit(stack(c, r, buff=0.7))
        self.add(t)
        self.play_all(8, {
            0: [FadeIn(c)],
            2: [[FadeIn(r[0]), FadeIn(r[1]), FadeIn(r[2])]],
            3: [Create(hl(c.lines[3], RED))],
            4: [Indicate(r[2], color=RED, scale_factor=1.08)],
        })


class Variant(S):
    SID = "variant"

    def body(self):
        t = title("std::variant")
        c = code(["struct Idle {};",
                  "struct Connecting { int attempt; };",
                  "struct Connected { int session; };",
                  "struct Closed {};",
                  " ",
                  "using State = std::variant<Idle, Connecting, Connected, Closed>;"], 25,
                 head="demo/states.hpp (excerpt)")
        n = chip("one of four, never two at once", GREEN, 26)
        fit(stack(c, n, buff=0.7))
        c.lines[5].set_opacity(0)
        self.add(t)
        h = hl(c.lines[0], BLUE)
        self.play_all(9, {
            0: [FadeIn(c)],
            1: [Create(h)],
            2: [Transform(h, hl(VGroup(*c.lines[1:3])))],
            3: [Transform(h, hl(c.lines[3], BLUE))],
            4: [FadeOut(h), c.lines[5].animate.set_opacity(1)],
            5: [Create(hl(c.lines[5], GREEN))],
            6: [up(n)],
        })


class Label(S):
    SID = "label"

    def body(self):
        t = title("A box with a label")
        frame = Rectangle(width=6.6, height=2.3, color=BLUE, stroke_width=4)
        lab = box("kitchen", 2.6, 0.75, YELLOW, size=25)
        lab2 = box("books", 2.6, 0.75, GREEN, size=25)
        c = code(["s = Connected{7};      // new thing in, new label on"], 26, head="demo/look.cpp (excerpt)")
        fit(stack(frame, c, buff=0.9))
        lab.move_to(frame.get_top())
        lab2.move_to(frame.get_top())
        a = T("plates and cups", 32).move_to(frame)
        b = T("a lot of books", 32).move_to(frame)
        self.add(t)
        self.play_all(8, {
            1: [Create(frame)],
            2: [FadeIn(a), FadeIn(lab)],
            3: [[FadeOut(a), FadeIn(b)], [FadeOut(lab), FadeIn(lab2)]],
            5: [FadeIn(c)],
        })


class Look(S):
    SID = "look"

    def body(self):
        t = title("What's in there?")
        c = code(["if (auto* c = std::get_if<Connected>(&s))       // a pointer, or null",
                  "    std::cout << \"the session is \" << c->session << '\\n';",
                  " ",
                  "std::cout << std::get<Connecting>(s).attempt;   // a wrong guess"], 22,
                 head="demo/look.cpp (shortened)")
        p = term(["$ ./look  # shortened", "the session is 7", "stopped: std::get: wrong index for variant"], 25, head=ENV)
        fit(stack(c, p, buff=0.6))
        hide(p)
        c.lines[3].set_opacity(0)
        self.add(t)
        h = hl(c.lines[0], BLUE)
        self.play_all(10, {
            1: [FadeIn(c), Create(h)],
            3: [FadeIn(p), show(p, 1)],
            5: [c.lines[3].animate.set_opacity(1), Transform(h, hl(c.lines[3], RED))],
            8: [show(p, 2)],
        })


class Visit(S):
    SID = "visit"

    def body(self):
        t = title("std::visit: the mail room")
        par = box("parcel", 3.0, 1.0, GREEN, size=26, sub="label: Connected", subsize=18)
        v = box("visit", 3.0, 0.9, BLUE, size=28)
        desks = row(*[box(n, 2.7, 1.0, c, size=22, sub="desk", subsize=18) for n, c in
                      (("Idle", DIM), ("Connecting", DIM), ("Connected", GREEN), ("Closed", DIM))], buff=0.4)
        fit(stack(par, v, desks, buff=0.75))
        a0 = arrow(par, v, how="down")
        a1 = arrow(v, desks[2], how="down")
        self.add(t)
        self.play_all(9, {
            2: [[FadeIn(d) for d in desks]],
            3: [FadeIn(par)],
            4: [[GrowArrow(a0), FadeIn(v)]],
            6: [GrowArrow(a1)],
            7: [Indicate(desks[2], color=GREEN, scale_factor=1.08)],
        })


DESC = ["return std::visit(overloaded{",
        "    [](const Idle&)         { return std::string(\"idle\"); },",
        "    [](const Connecting& c) { return \"connecting, attempt \" + std::to_string(c.attempt); },",
        "    [](const Connected& c)  { return \"connected, session \" + std::to_string(c.session); },",
        "    [](const Closed&)       { return std::string(\"closed\"); },",
        "}, s);"]


class Overloaded(S):
    SID = "overloaded"

    def body(self):
        t = title("Four small functions")
        c = code(DESC, 22, head="demo/states.hpp, describe (excerpt)")
        d = code(["template <class... Fs>",
                  "struct overloaded : Fs... { using Fs::operator()...; };"], 22, head="the little helper")
        fit(stack(c, d, buff=0.6))
        self.add(t)
        h = hl(VGroup(*c.lines[1:5]), BLUE)
        self.play_all(9, {
            0: [FadeIn(c)],
            1: [Create(h)],
            2: [Transform(h, hl(c.lines[2]))],
            3: [Transform(h, hl(c.lines[3], GREEN))],
            5: [Transform(h, hl(c.lines[0]))],
            6: [FadeIn(d)],
            8: [FadeOut(h)],
        })


class Machine(S):
    SID = "machine"

    def body(self):
        t = title("Two boxes go in, one comes out")
        c = code(["return std::visit(overloaded{",
                  "    [](const Idle&, const Connect&) -> State { return Connecting{1}; },",
                  "    [](const Connecting&, const Ack& a) -> State { return Connected{a.session}; },",
                  "    [](const auto&, const Close&) -> State { return Closed{}; },",
                  "    // ...",
                  "}, s, e);"], 22, head="demo/machine.cpp, step (shortened)")
        r = row(chip("state", BLUE, 24), T("+", 30), chip("event", PURPLE, 24), T("=", 30), chip("new state", GREEN, 24), buff=0.4)
        fit(stack(r, c, buff=0.65))
        self.add(t)
        h = hl(c.lines[5], BLUE)
        self.play_all(8, {
            0: [FadeIn(c), Create(h)],
            1: [FadeIn(r)],
            3: [Transform(h, hl(c.lines[1]))],
            4: [Transform(h, hl(c.lines[2]))],
            5: [Transform(h, hl(c.lines[3]))],
            7: [FadeOut(h)],
        })


class Run(S):
    SID = "run"

    def body(self):
        t = title("Step by step")
        p = term(["$ ./machine", "idle", "connecting, attempt 1", "connecting, attempt 2",
                  "connected, session 7", "closed"], 28, head=ENV)
        n = chip("one thing in the box, at every step", GREEN, 25)
        fit(stack(p, n, buff=0.6))
        hide(p)
        self.add(t, p)
        self.play_all(9, {
            1: [show(p, 1)],
            2: [show(p, 2)],
            3: [show(p, 3)],
            4: [show(p, 4)],
            5: [show(p, 5)],
            6: [up(n)],
        })


class NewState(S):
    SID = "new_state"

    def body(self):
        t = title("One more state")
        c = code(["struct Draining { int pending; };",
                  "using State = std::variant<Idle, Connecting, Connected, Draining, Closed>;"], 23,
                 head="demo/states.hpp (excerpt)")
        n = chip("no desk for Draining: it doesn't compile", RED, 25)
        p = term(["$ g++ -std=c++20 -DDRAINING look.cpp -o look2 2>&1 | wc -l", "47",
                  "$ g++ -std=c++20 -DDRAINING look.cpp -o look2 2>&1 | grep -o \"const Draining&\" | uniq -c",
                  "      5 const Draining&"], 20, head=ENV)
        fit(stack(c, n, p, buff=0.5))
        hide(p)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(c)],
            2: [Create(hl(c.lines[1]))],
            4: [up(n)],
            6: [FadeIn(p)],
            7: [show(p, 1)],
            8: [show(p, 2, 4), Create(hl(p.lines[3], GREEN))],
        })


class Cost(S):
    SID = "cost"

    def body(self):
        t = title("What the boxes weigh", "g++ 13.3, x86-64 (demo/sizes.cpp)")
        u = 0.95

        def bar(name, parts, y):
            lab = T(name, 26, mono=True)
            lab.move_to([-6.2 + lab.width / 2, y, 0])
            g = VGroup()
            for txt, n, col in parts:
                g.add(box(txt, u * n, 0.85, col, size=19))
            g.arrange(RIGHT, buff=0.05).move_to([0, y, 0]).align_to([-1.6, 0, 0], LEFT)
            return VGroup(lab, g)

        a = bar("int", [("the int", 4, BLUE)], 1.4)
        b = bar("optional<int>", [("the int", 4, BLUE), ("yes", 1, YELLOW), ("filling", 3, DIM)], 0.2)
        d = bar("State", [("attempt or session", 4, BLUE), ("label", 1, YELLOW), ("filling", 3, DIM)], -1.0)
        n = T("4 bytes, 8 bytes, 8 bytes", 24, DIM).move_to([0, -2.05, 0])
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(a)],
            2: [FadeIn(b)],
            3: [Indicate(b[1][1], color=YELLOW), Indicate(b[1][2], color=DIM)],
            4: [FadeIn(d)],
            5: [FadeIn(n)],
        })


class Choose(S):
    SID = "choose"

    def body(self):
        t = title("Which box?")
        items = [("it may be missing", "optional", GREEN), ("it may fail, and people ask why", "expected", YELLOW),
                 ("one of a few known things", "variant", BLUE), ("others add new kinds later", "virtual functions", PURPLE)]
        rows = VGroup()
        for q, a, c in items:
            left = box(q, 6.4, 0.85, DIM, size=25)
            rows.add(VGroup(left, box(a, 4.0, 0.85, c, size=25).next_to(left, RIGHT, buff=1.0)))
        rows.arrange(DOWN, buff=0.35)
        fit(rows)
        ars = [arrow(x[0], x[1], how="right") for x in rows]
        steps = {k: [FadeIn(rows[i][0]), [GrowArrow(ars[i]), FadeIn(rows[i][1])]] for i, k in enumerate((1, 2, 3))}
        steps[4] = [FadeIn(rows[3][0])]
        steps[5] = [[GrowArrow(ars[3]), FadeIn(rows[3][1])]]
        self.add(t)
        self.play_all(7, steps)


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("optional", "a value, or nothing", GREEN),
                 ("variant", "one of several, each with its own data", BLUE),
                 ("visit", "to the right desk, and none may be missing", YELLOW),
                 ("the price", "the biggest thing, plus a label", PURPLE)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in C++: string_view and span", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            3: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            4: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            6: [up(nx)],
        })
