"""rust03 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS: Ubuntu 24.04,
g++ 13.3, rustc 1.75); wrapped or shortened panels say so in the head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, rustc 1.75)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    return g.move_to([0, (top + bottom) / 2, 0])


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.6, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def rs(lines, size=24, head=None):
    return code(lines, size, head=head, language="rust")


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def holder(label, color, w=2.8, h=1.7, size=26):
    """A box with its label on top and room for something it holds."""
    b = box(label, w, h, color, size=size)
    b[1].move_to([b.get_x(), b.get_top()[1] - 0.38, 0])
    return b


def inside(m, b):
    return m.move_to([b.get_x(), b.get_y() - 0.25, 0])


class S(Sec):
    """One moving highlight per scene: self.m(target, color) creates it, then moves it."""
    h = None

    def m(self, mob, color=YELLOW):
        new = hl(mob, color)
        if self.h is None:
            self.h = new
            return Create(new)
        return Transform(self.h, new)

    def off(self):
        h, self.h = self.h, None
        return FadeOut(h)


def states(w=2.7, h=1.35, buff=0.7):
    """The four states of the connection, each with its own data."""
    g = VGroup(box("idle", w, h, DIM, size=26, sub="nothing inside", subsize=18),
               box("connecting", w, h, YELLOW, size=26, sub="attempt", subsize=20),
               box("connected", w, h, GREEN, size=26, sub="session", subsize=20),
               box("closed", w, h, RED, size=26, sub="nothing inside", subsize=18))
    return g.arrange(RIGHT, buff=buff)


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  03", 20, BLUE, weight="BOLD")
        big = T("States that can't go wrong", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(*[box(s, 2.6, 1.0, c, size=26) for s, c in
                  (("quiet", DIM), ("ringing", YELLOW), ("talking", GREEN), ("over", RED))], buff=0.6)
        n = chip("always exactly one of these", BLUE, 26)
        fit(stack(kick, big, bar, r, n, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)])
        self.L(1, up(r[0], run_time=0.8), up(r[1], run_time=0.8), up(r[2], run_time=0.8))
        self.L(2, up(r[3]))
        self.L(3, up(n))
        self.L(4, Indicate(r[0]))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)


class Call(S):
    SID = "call"

    def body(self):
        t = title("A small network connection")
        g = states()
        n = chip("each number belongs to one state only", BLUE, 26)
        fit(stack(g, n, buff=1.0))
        ars = [arrow(g[i], g[i + 1], how="right") for i in range(3)]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(g[0]))
        self.L(3, GrowArrow(ars[0]), FadeIn(g[1]))
        self.L(4, GrowArrow(ars[1]), FadeIn(g[2]))
        self.L(5, GrowArrow(ars[2]), FadeIn(g[3]))
        self.L(6)
        self.L(7)
        self.L(8, Indicate(g[1][1][1]))
        self.L(9, Indicate(g[2][1][1], color=GREEN))
        self.L(10, up(n))


CONN = ["struct Conn {", "    Kind kind;", "    int attempt;             // meaningful only when Connecting",
        "    std::uint32_t session;   // meaningful only when Connected", "};"]


class Tagged(S):
    SID = "tagged"

    def body(self):
        t = title("The old way: a label, and all the fields")
        c = code(CONN, 25, head="demo/tagged.cpp")
        f = row(box("kind", 2.6, 1.0, BLUE), box("attempt", 2.6, 1.0, YELLOW), box("session", 2.6, 1.0, GREEN), buff=0)
        fit(stack(c, f, buff=0.7))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[1], BLUE))
        self.L(2, self.m(VGroup(*c.lines[2:4]), GREEN))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, self.off(), FadeIn(f))
        self.L(7)


class Impossible(S):
    SID = "impossible"

    def body(self):
        t = title("A state that should never exist")
        c = code(["Conn c{Kind::Idle, 0, 0};", "c.session = 7;"], 28, head="demo/tagged.cpp (excerpt)")
        r = term(["$ g++ -std=c++20 -O2 -Wall tagged.cpp -o tagged", "$ ./tagged", "idle, session 7"], 25, head=ENV)
        fit(stack(c, r, buff=0.7))
        hide(r)
        c.lines[1].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), self.m(c.lines[0], BLUE))
        self.L(2, show(c, 1), self.m(c.lines[1], RED))
        self.L(3)
        self.L(4, FadeIn(r))
        self.L(5, show(r, 1, 3), self.m(r.lines[2], RED))
        self.L(6)
        self.L(7)
        self.L(8)


ENUM = ["enum State {", "    Idle,", "    Connecting { attempt: u8 },", "    Connected { session: u32 },", "    Closed,", "}"]


class RustEnum(S):
    SID = "rust_enum"

    def body(self):
        t = title("Rust: one of these, with its own data")
        c = rs(ENUM, 28, head="demo/state.rs (shortened)")
        g = states(2.5, 1.2, 0.4)
        fit(stack(c, g, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, self.m(c.lines[0], BLUE))
        for i in range(4):
            self.L(i + 2, self.m(c.lines[i + 1], (DIM, YELLOW, GREEN, RED)[i]), FadeIn(g[i]))
        self.L(6, self.off())
        self.L(7, Indicate(g[0]))
        self.L(8)
        self.L(9)


class MatchIt(S):
    SID = "match_it"

    def body(self):
        t = title("match: open the right box")
        c = rs(["match s {", '    State::Idle => "idle".to_string(),', "    State::Connecting { attempt } =>",
                '        format!("connecting (attempt {attempt})"),', "    State::Connected { session } =>",
                '        format!("connected (session {session})"),', '    State::Closed => "closed".to_string(),', "}"],
               25, head="demo/state.rs, describe()  (wrapped)")
        n = chip("attempt exists only in this arm", YELLOW, 24)
        fit(stack(c, n, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), self.m(c.lines[0], BLUE))
        self.L(3, self.m(c.lines[1], BLUE))
        self.L(4, self.m(VGroup(*c.lines[2:4])))
        self.L(5)
        self.L(6, up(n))
        self.L(7, self.m(VGroup(*c.lines[4:6]), GREEN))
        self.L(8)


class Step(S):
    SID = "step"

    def body(self):
        t = title("What happens next?")
        c = rs(["match (s, e) {", "    (Idle, Connect) => Connecting { attempt: 1 },",
                "    (Connecting { .. }, Ack(session)) => Connected { session },", "    (_, Close) => Closed,", "    ...", "}"],
               25, head="demo/state.rs, step()  (shortened)")
        r = row(chip("state", BLUE, 26), T("+", 34, DIM), chip("event", YELLOW, 26), T("=", 34, DIM),
                chip("next state", GREEN, 26), buff=0.4)
        fit(stack(r, c, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r))
        self.L(2, FadeIn(c), self.m(c.lines[0], BLUE))
        self.L(3, self.m(c.lines[1]))
        self.L(4, self.m(c.lines[2], GREEN))
        self.L(5, self.m(c.lines[3], RED))
        self.L(6)
        self.L(7, self.off())


class GiveUp(S):
    SID = "give_up"

    def body(self):
        t = title("Try again, but not forever")
        c = rs(["(Connecting { attempt }, Timeout) if attempt < MAX_ATTEMPTS => {", "    Connecting { attempt: attempt + 1 }", "}",
                "(Connecting { .. }, Timeout) => Closed,"], 24, head="demo/state.rs, step()  (excerpt, MAX_ATTEMPTS is 3)")
        bs = row(*[box(f"attempt {i}", 2.4, 1.0, YELLOW) for i in (1, 2, 3)], box("closed", 2.4, 1.0, RED), buff=0.8)
        fit(stack(c, bs, buff=0.9))
        ars = [arrow(bs[i], bs[i + 1], how="right") for i in range(3)]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, self.m(c.lines[0]), FadeIn(bs[0]))
        self.L(4, [GrowArrow(ars[0]), FadeIn(bs[1])])
        self.L(5, self.m(c.lines[1], GREEN), [GrowArrow(ars[1]), FadeIn(bs[2])])
        self.L(6, self.m(c.lines[3], RED))
        self.L(7, [GrowArrow(ars[2]), FadeIn(bs[3])])
        self.L(8, self.off())
        self.L(9)


RUN = ["$ ./state", "start: idle", "Connect -> connecting (attempt 1)", "Timeout -> connecting (attempt 2)",
       "Ack(7) -> connected (session 7)", "    session 7: 512 bytes", "Data(512) -> connected (session 7)", "Close -> closed"]


class Run(S):
    SID = "run"

    def body(self):
        t = title("Watching it run")
        r = term(RUN, 27, head="bash  (small VPS, rustc 1.75)  # shortened")
        fit(r)
        hide(r)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, [show(r, 1), self.m(r.lines[1], DIM)])
        self.L(2, show(r, 2), self.m(r.lines[2]))
        self.L(3, show(r, 3), self.m(r.lines[3]))
        self.L(4, show(r, 4), self.m(r.lines[4], GREEN))
        self.L(5, show(r, 5, 7), self.m(VGroup(*r.lines[5:7]), GREEN))
        self.L(6, show(r, 7), self.m(r.lines[7], RED))
        self.L(7, self.off())
        self.L(8)


class Missing(S):
    SID = "missing"

    def body(self):
        t = title("Forgetting a case")
        e = term(["error[E0004]: non-exhaustive patterns: `&State::Closed` not covered", "25 |     match s {",
                  "   |           ^ pattern `&State::Closed` not covered", "help: ... adding a match arm ...",
                  "29 ~         &State::Closed => todo!(),"], 24, head="rustc 1.75, describe() without Closed  # shortened")
        n = chip("an error, not a warning", RED, 26)
        fit(stack(e, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(e), self.m(e.lines[0], RED))
        self.L(5, up(n))
        self.L(6, self.m(VGroup(*e.lines[1:3])))
        self.L(7, self.m(e.lines[4], GREEN))
        self.L(8)


class NewState(S):
    SID = "new_state"

    def body(self):
        t = title("Half a year later: a new state")
        c = rs(["enum State {", "    Idle,", "    Connecting { attempt: u8 },", "    Connected { session: u32 },",
                "    Draining { pending: usize },", "    Closed,", "}"], 24, head="demo/state.rs (shortened)")
        e = term(["error[E0004]: non-exhaustive patterns:", "    `&State::Draining { .. }` not covered", "25 |     match s {"],
                 24, head="rustc 1.75  # shortened, first line wrapped")
        fit(stack(c, e, buff=0.4))
        c.lines[4].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, show(c, 4), self.m(c.lines[4], GREEN))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(e), self.m(e.lines[1], RED))
        self.L(8)


class CatchAll(S):
    SID = "catch_all"

    def body(self):
        t = title("The line that takes everything")
        c = rs(["(_, Close) => Closed,", "(s, e) => {", '    println!("    ignored {e:?} in {}", describe(&s));',
                "    s", "}"], 25, head="demo/state.rs, the end of step()")
        d = box("draining", 2.8, 1.0, GREEN, size=26)
        i = box("ignored", 2.8, 1.0, DIM, size=26)
        r = row(d, i, buff=2.0)
        n = chip("your own enum? write out the cases", YELLOW, 26)
        fit(stack(c, r, n, buff=0.5))
        a = arrow(d, i, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), self.m(c.lines[1]))
        self.L(2)
        self.L(3, FadeIn(d))
        self.L(4)
        self.L(5)
        self.L(6, self.m(VGroup(*c.lines[1:5])))
        self.L(7, GrowArrow(a), FadeIn(i))
        self.L(8)
        self.L(9)
        self.L(10, self.off(), up(n))


class OptionScene(S):
    SID = "option"

    def body(self):
        t = title("Option: something, or nothing")
        s, n = holder("Some", GREEN, 3.4, 1.9, 30), holder("None", DIM, 3.4, 1.9, 30)
        r = row(s, n, buff=1.5)
        nt = chip("open the box before you use it", YELLOW, 26)
        c = chip("C++: a null pointer, if you remember to check", RED, 24)
        fit(stack(r, c, nt, buff=0.55))
        v = inside(T("8080", 34, GREEN, mono=True), s)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, [FadeIn(s), FadeIn(v)], FadeIn(n))
        self.L(3)
        self.L(4, up(c))
        self.L(5)
        self.L(6, Indicate(r))
        self.L(7)
        self.L(8, up(nt))


class LetElse(S):
    SID = "let_else"

    def body(self):
        t = title("Give it to me, or else")
        c = rs(["let Some(port) = parse_port(input) else {", '    println!("{input:?} is not a port");', "    continue;", "};",
                'println!("{input:?} parsed to port {port}");'], 25, head="demo/patterns.rs (excerpt)")
        o = term(['"8080" parsed to port 8080', '"http" is not a port'], 25, head="output  # shortened")
        fit(stack(c, o, buff=0.6))
        hide(o, 0)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, self.m(c.lines[0], GREEN))
        self.L(4, self.m(VGroup(*c.lines[1:3])))
        self.L(5, FadeIn(o), show(o, 0))
        self.L(6, show(o, 1))
        self.L(7, self.m(c.lines[4], GREEN))
        self.L(8)
        self.L(9)


class Cost(S):
    SID = "cost"

    def body(self):
        t = title("What does the label cost?")
        st = row(box("label", 2.2, 0.9, YELLOW), box("session, 4 bytes", 3.4, 0.9, GREEN), buff=0)
        l1 = T("State, 8 bytes", 24, DIM)
        o = term(["State             8 bytes", "&u32              8 bytes", "Option<&u32>      8 bytes"], 26,
                 head="demo/sizes.rs, output  # shortened")
        n = chip("null means None", GREEN, 26)
        fit(stack(stack(l1, st, buff=0.15), o, n, buff=0.5))
        hide(o)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(o), FadeIn(l1))
        self.L(3, FadeIn(st))
        self.L(4)
        self.L(5, show(o, 1), show(o, 2), self.m(VGroup(*o.lines[1:3])))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)
        self.L(10)


class Cpp(S):
    SID = "cpp"

    def body(self):
        t = title("The same idea in C++")
        c = code(["using State = std::variant<Idle, Connecting, Connected, Closed>;"], 24, head="demo/state.cpp")
        o = term(["sizeof(State) = 8, sizeof(Event) = 16"], 24, head="output  # shortened")
        a = box("Rust", 4.2, 1.3, GREEN, size=28, sub="names the missing case", subsize=20)
        b = box("C++", 4.2, 1.3, YELLOW, size=28, sub="46 lines of message", subsize=20)
        r = row(a, b, buff=1.2)
        fit(stack(c, o, r, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2)
        self.L(3, FadeIn(o))
        self.L(4, FadeIn(a))
        self.L(5)
        self.L(6, FadeIn(b))
        self.L(7)
        self.L(8)


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("enum", "one of several things, with its own data", BLUE),
                ("wrong states", "can't even be written down", GREEN),
                ("match", "think of every case, today and next year", YELLOW),
                ("catch-all", "the compiler stops helping there", RED),
                ("Option", "maybe a value, maybe nothing", PURPLE)]
        g = VGroup(*[row(box(n, 3.2, 0.75, c, size=24), T(d, 25), buff=0.4) for n, d, c in rows])
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  rust04: when something goes wrong", BLUE, 24)
        fit(stack(g, nx, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7, up(nx))
