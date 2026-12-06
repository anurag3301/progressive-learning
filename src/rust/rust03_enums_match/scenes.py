"""rust03 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, rustc 1.75). Shortened or re-wrapped output
says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, rustc 1.75)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def rs(lines, size=20, head=None):
    return code(lines, size, head=head, language="rust")


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  03", 20, BLUE, weight="BOLD")
        big = T("Enums and pattern matching", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("rust02: borrowing", DIM, 20), chip("+ enums, match", GREEN, 20)).arrange(RIGHT, buff=0.3)
        prev.next_to(bar, DOWN, buff=0.4)
        idea = T("each variant carries its own data", 26, YELLOW).next_to(prev, DOWN, buff=0.35)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("a protocol state machine", "Rust: enum + match",
                                                     "C++: std::variant + visit")])
        t1.arrange(RIGHT, buff=0.25).next_to(idea, DOWN, buff=0.35)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  g++ 13.3  ·  all output is real", 20, GREEN)
        env.next_to(t1, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, idea, t1, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, Indicate(prev[1], color=GREEN))
        self.L(2, FadeIn(idea, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- tagged struct
TAG_SRC = ["enum class Kind { Idle, Connecting, Connected, Closed };",
           " ",
           "struct Conn {",
           "    Kind kind;",
           "    int attempt;             // meaningful only when Connecting",
           "    std::uint32_t session;   // meaningful only when Connected",
           "};",
           " ",
           "Conn c{Kind::Idle, 0, 0};",
           "c.session = 7;           // a session id while idle: compiles fine"]
TAG_OUT = ["$ g++ -std=c++20 -O2 -Wall tagged.cpp -o tagged && ./tagged",
           "idle, session 7",
           "$ g++ -std=c++20 -O2 -Wall -DMISSING tagged.cpp -o tagged",
           "tagged.cpp:14:12: warning: enumeration value 'Closed'",
           "  not handled in switch [-Wswitch]"]


class Tagged(Sec):
    SID = "tagged"

    def body(self):
        t = title("The C-style way: a tag plus fields")
        self.add(t)
        c = code(TAG_SRC, 20, head="demo/tagged.cpp (excerpt)")
        tm = term(TAG_OUT, 19, head=ENV + "  (re-wrapped)")
        g = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g)
        reveal(tm)
        b = hl(VGroup(*c.lines[2:7]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hl(VGroup(*c.lines[4:6]), YELLOW)))
        self.L(2, Transform(b, hl(VGroup(*c.lines[8:10]), RED)))
        self.L(3, FadeIn(tm), show(tm, 0, 2))
        self.L(4, show(tm, 2, 5), Transform(b, hl(VGroup(*tm.lines[3:5]), GREEN)))
        n = chip("only a warning; fields still unchecked", YELLOW, 20)
        n.next_to(tm, RIGHT, buff=0.3).align_to(tm, UP)
        if n.get_right()[0] > 6.9:
            n.next_to(t, DOWN, buff=0.1).to_edge(RIGHT, buff=0.3)
            n.set_y(c.get_top()[1] - 0.4)
        self.L(5, FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- sum and product
class SumProduct(Sec):
    SID = "sum_product"

    def body(self):
        t = title("Product types and sum types")
        self.add(t)
        self.L(0, 0.3)
        p = VGroup(T("struct = product", 30, BLUE, weight="BOLD"), T("this AND that", 22, DIM))
        p.arrange(DOWN, buff=0.12)
        s = VGroup(T("enum = sum", 30, GREEN, weight="BOLD"), T("this OR that", 22, DIM))
        s.arrange(DOWN, buff=0.12)
        VGroup(p, s).arrange(RIGHT, buff=2.5)
        pc = code(["struct P { a: bool, b: bool }"], 20, head="2 x 2 = 4 values", language="rust")
        sc = code(["enum S { A(bool), B }"], 20, head="2 + 1 = 3 values", language="rust")
        pc.next_to(p, DOWN, buff=0.35)
        sc.next_to(s, DOWN, buff=0.35)
        pv = VGroup(*[chip(x, BLUE, 18) for x in ("(false, false)", "(false, true)", "(true, false)", "(true, true)")])
        pv.arrange(DOWN, buff=0.1).next_to(pc, DOWN, buff=0.25)
        sv = VGroup(*[chip(x, GREEN, 18) for x in ("A(false)", "A(true)", "B")])
        sv.arrange(DOWN, buff=0.1).next_to(sc, DOWN, buff=0.25)
        adt = T("sums + products = algebraic data types", 24, YELLOW)
        allg = VGroup(p, s, pc, sc, pv, sv)
        VGroup(allg, adt).arrange(DOWN, buff=0.3)
        fit(VGroup(allg, adt))
        self.L(1, FadeIn(p, shift=UP * 0.2))
        self.L(2, FadeIn(s, shift=UP * 0.2))
        self.L(3, FadeIn(pc), LaggedStart(*[FadeIn(x) for x in pv], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(sc), LaggedStart(*[FadeIn(x) for x in sv], lag_ratio=0.3, run_time=1.0))
        self.L(5, FadeIn(adt, shift=UP * 0.2))


# ---------------------------------------------------------------- Rust enum
ENUM_SRC = ["#[derive(Debug, Clone, Copy)]",
            "enum State {",
            "    Idle,",
            "    Connecting { attempt: u8 },",
            "    Connected { session: u32 },",
            "    Closed,",
            "}",
            " ",
            "#[derive(Debug, Clone, Copy)]",
            "enum Event {",
            "    Connect,",
            "    Timeout,",
            "    Ack(u32),",
            "    Data(usize),",
            "    Close,",
            "}"]


class RustEnum(Sec):
    SID = "rust_enum"

    def body(self):
        t = title("The protocol as Rust enums")
        self.add(t)
        c = rs(ENUM_SRC, 20, head="demo/state.rs (excerpt, cfg lines omitted)")
        states = VGroup(box("Idle", 2.6, 0.6, DIM, size=20),
                        box("Connecting", 2.6, 0.75, BLUE, size=20, sub="attempt: u8"),
                        box("Connected", 2.6, 0.75, GREEN, size=20, sub="session: u32"),
                        box("Closed", 2.6, 0.6, DIM, size=20)).arrange(DOWN, buff=0.15)
        nope = chip("Idle + session: no place to put it", RED, 20)
        right = VGroup(states, nope).arrange(DOWN, buff=0.4)
        g = VGroup(c, right).arrange(RIGHT, buff=0.6)
        fit(g)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(c.lines[2], c.lines[5]))
        self.L(1, Create(b), FadeIn(states[0]), FadeIn(states[3]))
        self.L(2, Transform(b, hl(VGroup(*c.lines[3:5]), GREEN)), FadeIn(states[1]), FadeIn(states[2]))
        self.L(3, Transform(b, hl(VGroup(*c.lines[12:14]), YELLOW)))
        self.L(4, Indicate(c.lines[12], color=YELLOW), Indicate(c.lines[3], color=GREEN))
        self.L(5, FadeOut(b), FadeIn(nope, shift=UP * 0.2))


# ---------------------------------------------------------------- describe
DESC_SRC = ["fn describe(s: &State) -> String {",
            "    match s {",
            "        State::Idle => \"idle\".to_string(),",
            "        State::Connecting { attempt } =>",
            "            format!(\"connecting (attempt {attempt})\"),",
            "        State::Connected { session } =>",
            "            format!(\"connected (session {session})\"),",
            "        State::Closed => \"closed\".to_string(),",
            "    }",
            "}"]


class Describe(Sec):
    SID = "describe"

    def body(self):
        t = title("match: one arm per variant")
        self.add(t)
        c = rs(DESC_SRC, 22, head="demo/state.rs (excerpt, re-wrapped)")
        n1 = chip("check the variant + bind the field", GREEN, 20)
        n2 = chip("match is an expression", BLUE, 20)
        n3 = chip("arms must cover every variant", RED, 20)
        notes = VGroup(n1, n2, n3).arrange(RIGHT, buff=0.25)
        g = VGroup(c, notes).arrange(DOWN, buff=0.35)
        fit(g)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:9]))
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(c.lines[3], GREEN)), FadeIn(n1))
        self.L(3, Transform(b, hl(VGroup(*c.lines[1:9]), BLUE)), FadeIn(n2))
        self.L(4, FadeIn(n3), Indicate(c.lines[7], color=RED))


# ---------------------------------------------------------------- step
STEP_SRC = ["fn step(s: State, e: Event) -> State {",
            "    match (s, e) {",
            "        (Idle, Connect) => Connecting { attempt: 1 },",
            "        (Connecting { attempt }, Timeout) if attempt < MAX_ATTEMPTS => {",
            "            Connecting { attempt: attempt + 1 }",
            "        }",
            "        (Connecting { .. }, Timeout) => Closed,",
            "        (Connecting { .. }, Ack(session)) => Connected { session },",
            "        (Connected { session }, Data(n)) => {",
            "            println!(\"    session {session}: {n} bytes\");",
            "            s",
            "        }",
            "        (_, Close) => Closed,",
            "        (s, e) => {",
            "            println!(\"    ignored {e:?} in {}\", describe(&s));",
            "            s",
            "        }",
            "    }",
            "}"]


class Step(Sec):
    SID = "step"

    def body(self):
        t = title("step: (state, event) -> next state")
        self.add(t)
        c = rs(STEP_SRC, 19, head="demo/state.rs (excerpt, 'use' lines omitted)")
        fit(c)
        b = hl(c.lines[0])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hl(c.lines[1])))
        self.L(2, Transform(b, hl(c.lines[2], GREEN)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[3:6]), YELLOW)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[3:7]), YELLOW)))
        self.L(5, Transform(b, hl(c.lines[7], GREEN)))
        self.L(6, Transform(b, hl(VGroup(*c.lines[12:17]), PURPLE)))


# ---------------------------------------------------------------- run
STATE_OUT = ["$ rustc --edition 2021 state.rs -o state && ./state",
             "start: idle",
             "Connect -> connecting (attempt 1)",
             "Timeout -> connecting (attempt 2)",
             "Ack(7) -> connected (session 7)",
             "    session 7: 512 bytes",
             "Data(512) -> connected (session 7)",
             "    ignored Connect in connected (session 7)",
             "Connect -> connected (session 7)",
             "Close -> closed",
             "    ignored Data(1) in closed",
             "Data(1) -> closed"]


class StateRun(Sec):
    SID = "state_run"

    def body(self):
        t = title("Running the state machine")
        self.add(t)
        ev = code(["let events = [Connect, Timeout, Ack(7), Data(512),",
                   "              Connect, Close, Data(1)];"], 20, head="demo/state.rs main()", language="rust")
        tm = term(STATE_OUT, 20, head=ENV)
        n = chip("names printed by #[derive(Debug)]", GREEN, 20)
        top = VGroup(ev, n).arrange(RIGHT, buff=0.5)
        g = VGroup(top, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g)
        reveal(tm, 1)
        self.L(0, FadeIn(ev, shift=UP * 0.2))
        self.L(1, FadeIn(tm), show(tm, 1, 4))
        self.L(2, show(tm, 4, 7))
        b = hl(VGroup(*tm.lines[7:9]), YELLOW)
        self.L(3, show(tm, 7, 9), Create(b))
        self.L(4, show(tm, 9, 12), Transform(b, hl(VGroup(*tm.lines[9:12]), YELLOW)))
        self.L(5, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- exhaustive
E4_OUT = ["$ rustc --edition 2021 --cfg missing state.rs -o state_bad",
          "error[E0004]: non-exhaustive patterns: `&State::Closed` not covered",
          "  --> state.rs:25:11",
          "   |",
          "25 |     match s {",
          "   |           ^ pattern `&State::Closed` not covered",
          "   |",
          "note: `State` defined here",
          "  --> state.rs:4:6",
          "...",
          "10 |     Closed,",
          "   |     ------ not covered",
          "help: ensure that all possible cases are being handled by adding",
          "      a match arm with a wildcard pattern or an explicit pattern as shown",
          "29 ~         &State::Closed => todo!(),"]


class Exhaustive(Sec):
    SID = "exhaustive"

    def body(self):
        t = title("Forget one arm")
        self.add(t)
        tm = term(E4_OUT, 19, head=ENV + "  (shortened, help re-wrapped)")
        fit(tm)
        reveal(tm, 1)
        self.L(0, FadeIn(tm))
        b = hl(tm.lines[1], RED)
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 12), Transform(b, VGroup(hl(tm.lines[5], RED), hl(tm.lines[11], RED))))
        self.L(3, show(tm, 12, 15), Transform(b, hl(tm.lines[14], GREEN)))
        n = chip("an error, not a warning", RED, 22).to_corner(RIGHT + UP).shift(DOWN * 1.2 + LEFT * 0.2)
        self.L(4, FadeIn(n, shift=LEFT * 0.2))
        n2 = chip("&State: matched through a reference", BLUE, 20).next_to(n, DOWN, buff=0.2).align_to(n, RIGHT)
        self.L(5, FadeIn(n2, shift=LEFT * 0.2), Transform(b, hl(tm.lines[1], BLUE)))


# ---------------------------------------------------------------- new state
NEW_SRC = ["enum State {",
           "    ...",
           "    #[cfg(newstate)]",
           "    Draining { pending: usize },",
           "    Closed,",
           "}"]
NEW_OUT = ["$ rustc --edition 2021 --cfg newstate state.rs -o state_bad",
           "error[E0004]: non-exhaustive patterns: `&State::Draining { .. }` not covered",
           "  --> state.rs:25:11",
           "25 |     match s {",
           "   |           ^ pattern `&State::Draining { .. }` not covered",
           "...",
           "error: aborting due to previous error"]


class NewState(Sec):
    SID = "new_state"

    def body(self):
        t = title("Add a variant later")
        self.add(t)
        c = rs(NEW_SRC, 20, head="demo/state.rs (excerpt)")
        tm = term(NEW_OUT, 18, head=ENV + "  (shortened)")
        g = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g)
        self.L(0, 0.3)
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(hl(VGroup(*c.lines[2:4]), YELLOW)))
        b = hl(tm.lines[1], RED)
        self.L(2, FadeIn(tm), Create(b))
        miss = chip("step: no error. its (s, e) => arm caught Draining", RED, 20)
        miss.next_to(c, RIGHT, buff=0.5)
        if miss.get_right()[0] > 6.9:
            miss.shift(LEFT * (miss.get_right()[0] - 6.9))
        self.L(3, Transform(b, hl(tm.lines[6], YELLOW)), FadeIn(miss, shift=LEFT * 0.2))
        silent = chip("ignored at run time, silently", RED, 20).next_to(miss, DOWN, buff=0.2).align_to(miss, LEFT)
        self.L(4, FadeIn(silent, shift=UP * 0.2))
        tip = chip("list variants explicitly on enums you own", GREEN, 20).move_to(silent).align_to(miss, LEFT)
        self.L(5, [FadeOut(silent), FadeIn(tip)])
        ne = chip("#[non_exhaustive]: library enums force a wildcard", BLUE, 20).move_to(miss).align_to(miss, LEFT)
        self.L(6, [FadeOut(miss), FadeIn(ne)])


# ---------------------------------------------------------------- patterns
PAT_SRC = ["fn classify(n: i32) -> &'static str {",
           "    match n {",
           "        0 => \"zero\",",
           "        1 | 2 | 3 => \"small\",",
           "        4..=99 => \"medium\",",
           "        x if x < 0 => \"negative\",",
           "        _ => \"large\",",
           "    }",
           "}",
           "fn port_kind(port: u16) -> String {",
           "    match port {",
           "        p @ 0..=1023 => format!(\"{p} is a well-known port\"),",
           "        p @ 1024..=49151 => format!(\"{p} is a registered port\"),",
           "        p => format!(\"{p} is a dynamic port\"),",
           "    }",
           "}",
           "fn first_two(v: &[u8]) -> String {",
           "    match v {",
           "        [] => \"empty\".to_string(),",
           "        [a] => format!(\"one: {a}\"),",
           "        [a, b, ..] => format!(\"starts with {a}, {b}\"),",
           "    }",
           "}"]


class Patterns(Sec):
    SID = "patterns"

    def body(self):
        t = title("More patterns")
        self.add(t)
        c = rs(PAT_SRC, 18, head="demo/patterns.rs (excerpt, cfg line omitted)")
        fit(c)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[3])
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(c.lines[4])))
        self.L(3, Transform(b, hl(c.lines[5])))
        self.L(4, Transform(b, hl(VGroup(*c.lines[11:13]))))
        self.L(5, Transform(b, hl(VGroup(*c.lines[18:21]))))


# ---------------------------------------------------------------- patterns run
PAT_OUT = ["$ rustc --edition 2021 patterns.rs -o patterns && ./patterns",
           "    0: zero",
           "    2: small",
           "   42: medium",
           "   -5: negative",
           " 1000: large",
           "22 is a well-known port",
           "8080 is a registered port",
           "50000 is a dynamic port",
           "empty",
           "one: 7",
           "starts with 1, 2",
           "...",
           ]
NOU_OUT = ["$ rustc --edition 2021 --cfg nounder patterns.rs -o patterns_bad",
           "error[E0004]: non-exhaustive patterns: `i32::MIN..=-1_i32`",
           "  and `100_i32..=i32::MAX` not covered",
           " --> patterns.rs:4:11"]


class PatternsRun(Sec):
    SID = "patterns_run"

    def body(self):
        t = title("Patterns, run")
        self.add(t)
        tm = term(PAT_OUT, 19, head=ENV + "  (shortened)")
        er = term(NOU_OUT, 19, head="without the _ arm  (re-wrapped)")
        n = chip("guards don't count for exhaustiveness", RED, 20)
        g = VGroup(tm, er, n).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g)
        reveal(tm, 1)
        reveal(er, 1)
        self.L(0, FadeIn(tm, run_time=0.6))
        self.L(1, show(tm, 1, 6))
        self.L(2, show(tm, 6, 9))
        self.L(3, show(tm, 9, 13))
        self.L(4, FadeIn(er), show(er, 1, 4))
        self.L(5, Create(hl(VGroup(*er.lines[1:3]), RED)))
        self.L(6, FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- Option
OPT_SRC = ["enum Option<T> {",
           "    None,",
           "    Some(T),",
           "}"]


class OptionScene(Sec):
    SID = "option"

    def body(self):
        t = title("Option: the enum you use most")
        self.add(t)
        c = rs(OPT_SRC, 24, head="std::option::Option (simplified)")
        no = chip("no null references", RED, 22)
        must = VGroup(chip("match", GREEN, 20), chip("if let", GREEN, 20), chip("unwrap_or(80)", GREEN, 20))
        must.arrange(RIGHT, buff=0.25)
        h = T("\"my billion-dollar mistake\"  (Tony Hoare on null, ALGOL W, 1965)", 22, YELLOW)
        rt = VGroup(chip("missing value: run-time crash", RED, 20), T("->", 24, DIM),
                    chip("missing value: compile-time check", GREEN, 20)).arrange(RIGHT, buff=0.3)
        g = VGroup(c, no, must, h, rt).arrange(DOWN, buff=0.3)
        fit(g)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Indicate(c.lines[1]), Indicate(c.lines[2]))
        self.L(2, FadeIn(no, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in must], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(h, shift=UP * 0.2))
        self.L(5, FadeIn(rt, shift=UP * 0.2))


# ---------------------------------------------------------------- if let / let else
IFLET_SRC = ["let pair = (Some(3), Some(\"x\"));",
             "if let (Some(n), Some(s)) = pair {",
             "    println!(\"both present: {n} {s}\");",
             "}",
             "for input in [\"8080\", \"http\"] {",
             "    let Some(port) = parse_port(input) else {",
             "        println!(\"{input:?} is not a port\");",
             "        continue;",
             "    };",
             "    println!(\"{input:?} parsed to port {port}\");",
             "}",
             "println!(\"is it 22? {}\", matches!(parse_port(\"22\"), Some(22)));"]
IFLET_OUT = ["both present: 3 x",
             "\"8080\" parsed to port 8080",
             "\"http\" is not a port",
             "port or default: 80",
             "is it 22? true"]


class IfLet(Sec):
    SID = "iflet"

    def body(self):
        t = title("if let, let else, matches!")
        self.add(t)
        c = rs(IFLET_SRC, 19, head="demo/patterns.rs main() (excerpt)")
        tm = term(IFLET_OUT, 19, head="./patterns  (last 5 lines)")
        g = VGroup(c, tm).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g)
        reveal(tm)
        b = hl(VGroup(*c.lines[1:4]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(tm), show(tm, 0, 1))
        self.L(2, Transform(b, hl(VGroup(*c.lines[5:9]), YELLOW)))
        self.L(3, show(tm, 1, 3), Create(hl(tm.lines[2], YELLOW)))
        self.L(4, Transform(b, hl(c.lines[9], GREEN)))
        self.L(5, Transform(b, hl(c.lines[11], PURPLE)), show(tm, 3, 5))


# ---------------------------------------------------------------- sizes
SIZE_OUT = ["$ rustc --edition 2021 -O sizes.rs -o sizes && ./sizes",
            "State             8 bytes",
            "Shape            24 bytes",
            "u32               4 bytes",
            "Option<u32>       8 bytes",
            "NonZeroU32        4 bytes",
            "Option<NonZeroU32>  4 bytes",
            "&u32              8 bytes",
            "Option<&u32>      8 bytes",
            "Option<Box<u32>>  8 bytes",
            "bool              1 bytes",
            "Option<bool>      1 bytes"]


class Sizes(Sec):
    SID = "sizes"

    def body(self):
        t = title("What an enum costs in memory")
        self.add(t)
        tm = term(SIZE_OUT, 20, head=ENV)
        lay = VGroup(box("tag", 1.0, 0.6, YELLOW, size=18), box("pad", 1.0, 0.6, DIM, size=18),
                     box("u32 session", 2.0, 0.6, GREEN, size=18)).arrange(RIGHT, buff=0)
        lab = T("State, Connected: 8 bytes (layout illustrative)", 16, DIM).next_to(lay, UP, buff=0.1)
        niche = VGroup(box("0 = None", 2.0, 0.6, RED, size=18), box("1..=MAX = Some", 2.4, 0.6, GREEN, size=18))
        niche.arrange(RIGHT, buff=0)
        nlab = T("Option<NonZeroU32>: 4 bytes, no tag", 16, DIM).next_to(niche, UP, buff=0.1)
        doc = chip("std guarantees: &T, Box<T>, NonZero*", BLUE, 18)
        right = VGroup(VGroup(lab, lay), VGroup(nlab, niche), doc).arrange(DOWN, buff=0.6)
        g = VGroup(tm, right).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        fit(g)
        reveal(tm, 1)
        self.L(0, FadeIn(tm))
        b = hl(tm.lines[1])
        self.L(1, show(tm, 1, 2), Create(b), FadeIn(VGroup(lab, lay)))
        self.L(2, show(tm, 2, 3), Transform(b, hl(tm.lines[2])))
        self.L(3, show(tm, 3, 5), Transform(b, hl(tm.lines[4], YELLOW)))
        self.L(4, show(tm, 5, 7), Transform(b, hl(tm.lines[6], GREEN)), FadeIn(VGroup(nlab, niche)))
        self.L(5, show(tm, 7, 10), Transform(b, hl(VGroup(*tm.lines[8:10]), GREEN)))
        self.L(6, show(tm, 10, 12), Transform(b, hl(tm.lines[11], GREEN)), FadeIn(doc))


# ---------------------------------------------------------------- C++ variant
CPP_SRC = ["struct Idle {};",
           "struct Connecting { int attempt; };",
           "struct Connected { std::uint32_t session; };",
           "struct Closed {};",
           "using State = std::variant<Idle, Connecting, Connected, Closed>;",
           " ",
           "template <class... Ts> struct overloaded : Ts... {",
           "    using Ts::operator()...;",
           "};",
           " ",
           "std::string describe(const State& s) {",
           "    return std::visit(overloaded{",
           "        [](const Idle&) { return std::string(\"idle\"); },",
           "        ...  // one lambda per state",
           "    }, s);",
           "}",
           " ",
           "State step(const State& s, const Event& e) {",
           "    return std::visit(overloaded{",
           "        [](const Idle&, const Connect&) -> State { return Connecting{1}; },",
           "        ...",
           "        [](const auto&, const Close&) -> State { return Closed{}; },",
           "        [&](const auto&, const auto&) -> State { /* ignored */ return s; },",
           "    }, s, e);",
           "}"]


class CppVariant(Sec):
    SID = "cpp_variant"

    def body(self):
        t = title("The same machine in C++: std::variant")
        self.add(t)
        c = code(CPP_SRC, 17, head="demo/state.cpp (shortened)")
        fit(c)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:5]))
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(c.lines[4], GREEN)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[6:9]), YELLOW)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[10:16]))))
        self.L(5, Transform(b, hl(VGroup(*c.lines[17:20]))))
        self.L(6, Transform(b, hl(VGroup(*c.lines[21:23]), PURPLE)))


# ---------------------------------------------------------------- C++ run
CPP_OUT = ["$ g++ -std=c++20 -O2 -Wall state.cpp -o state_cpp && ./state_cpp",
           "start: idle",
           "event 0 -> connecting (attempt 1)",
           "event 1 -> connecting (attempt 2)",
           "event 2 -> connected (session 7)",
           "    session 7: 512 bytes",
           "event 3 -> connected (session 7)",
           "    ignored event 0 in connected (session 7)",
           "event 0 -> connected (session 7)",
           "event 4 -> closed",
           "    ignored event 3 in closed",
           "event 3 -> closed",
           "sizeof(State) = 8, sizeof(Event) = 16"]


class CppRun(Sec):
    SID = "cpp_run"

    def body(self):
        t = title("Same transitions")
        self.add(t)
        tm = term(CPP_OUT, 20, head=ENV)
        fit(tm)
        reveal(tm, 1)
        self.L(0, FadeIn(tm, run_time=0.8))
        self.L(1, show(tm, 1, 12))
        b = hl(VGroup(*[tm.lines[i] for i in (2, 3, 4)]), YELLOW)
        self.L(2, Create(b))
        self.L(3, show(tm, 12, 13), Transform(b, hl(tm.lines[12], GREEN)))
        n = chip("the difference: when something is missing", RED, 22).next_to(tm, DOWN, buff=0.2)
        if n.get_bottom()[1] < BOT:
            n.move_to(tm.get_corner(DOWN + RIGHT) + UP * 1.4 + LEFT * (n.width / 2 + 0.3))
        self.L(4, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- C++ missing case
CPP_ERR = ["$ g++ -std=c++20 -O2 -DMISSING state.cpp -o state_cpp_bad 2>&1 | grep -m3 'error'",
           "/usr/include/c++/13/type_traits:3073:11: error: no type named 'type' in",
           "  'struct std::invoke_result<overloaded<",
           "    describe(const State&)::<lambda(const Idle&)>,",
           "    describe(const State&)::<lambda(const Connecting&)>,",
           "    describe(const State&)::<lambda(const Connected&)> >, const Closed&>'",
           "/usr/include/c++/13/variant:1867:26: error: 'constexpr' call flows off",
           "  the end of the function",
           "/usr/include/c++/13/variant:1872:29: error: non-constant condition for",
           "  static assertion",
           "$ g++ -std=c++20 -O2 -DMISSING state.cpp -o state_cpp_bad 2>&1 | wc -l",
           "46"]


class CppMissing(Sec):
    SID = "cpp_missing"

    def body(self):
        t = title("C++: forget one lambda")
        self.add(t)
        tm = term(CPP_ERR, 18, head=ENV + "  (re-wrapped)")
        fit(tm)
        reveal(tm, 0)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 10))
        b = hl(VGroup(*tm.lines[1:3]), RED)
        self.L(2, Create(b))
        self.L(3, show(tm, 10, 12), Transform(b, VGroup(hl(tm.lines[11], RED), hl(tm.lines[5], YELLOW))))
        n1 = chip("generic auto lambda: compiles silently", YELLOW, 20)
        n2 = chip("valueless_by_exception()", PURPLE, 20)
        ns = VGroup(n1, n2).arrange(DOWN, buff=0.15, aligned_edge=RIGHT)
        ns.move_to(tm.get_corner(DOWN + RIGHT) + UP * (ns.height / 2 + 0.25) + LEFT * (ns.width / 2 + 0.3))
        self.L(4, FadeOut(b), FadeIn(n1, shift=LEFT * 0.2))
        self.L(5, FadeIn(n2, shift=LEFT * 0.2))


# ---------------------------------------------------------------- compare
class Compare(Sec):
    SID = "compare"

    def body(self):
        t = title("Rust enum vs std::variant")
        self.add(t)
        rows = [("aspect", "Rust enum + match", "C++ std::variant + visit"),
                ("what", "language feature", "library type"),
                ("missing case", "E0004, names the pattern", "template errors"),
                ("patterns", "nest, bind, guards, ranges", "if inside each lambda"),
                ("storage", "tag + largest, niches", "index + largest"),
                ("future", "-", "pattern matching proposed")]
        tbl = VGroup()
        for i, (a, b, c) in enumerate(rows):
            col = FG if i else BLUE
            r = VGroup(T(a, 22, DIM if i else BLUE), T(b, 22, GREEN if i else col), T(c, 22, YELLOW if i else col))
            tbl.add(r)
        for r in tbl:
            r[0].set_x(-4.6)
            r[1].set_x(-0.6)
            r[2].set_x(4.0)
        tbl.arrange(DOWN, buff=0.38)
        for r in tbl:
            r[0].set_x(-4.9)
            r[1].set_x(-0.7)
            r[2].set_x(3.9)
        fit(tbl)
        self.L(0, FadeIn(tbl[0], run_time=0.6))
        for i in range(1, 6):
            self.L(i, FadeIn(tbl[i], shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = VGroup(
            box("_ => on your own enum", 8.5, 0.85, RED, size=24, sub="hides new variants (like step)"),
            box(".unwrap() everywhere", 8.5, 0.85, YELLOW, size=24, sub="panics on None; handle it, or use ? (next video)"),
            box("one huge variant", 8.5, 0.85, PURPLE, size=24, sub="size = largest variant; Box the big payload"),
            box("bools + optional fields", 8.5, 0.85, BLUE, size=24, sub="put the data inside the variant that owns it"),
        ).arrange(DOWN, buff=0.25)
        fit(items)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        pts = ["enum = sum type: one variant at a time, each with its own data",
               "match destructures, and must be exhaustive (E0004)",
               "Option replaces null; niches keep Option<&T> pointer-sized",
               "std::variant + visit: same storage, weaker checks, longer errors"]
        cols = [BLUE, GREEN, YELLOW, PURPLE]
        rows = VGroup(*[T("·  " + s, 24, c) for s, c in zip(pts, cols)]).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        nxt = chip("next: rust04  Result, ?, custom errors", BLUE, 22)
        g = VGroup(rows, nxt).arrange(DOWN, buff=0.5)
        fit(g)
        self.L(0, FadeIn(t, run_time=0.4))
        for i in range(4):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
