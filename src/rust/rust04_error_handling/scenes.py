"""rust04 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS: Ubuntu 24.04,
rustc 1.75, demo/out.txt); wrapped or shortened panels say so in the head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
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


TYPO = ["# server config", "name = demo", "port = 80800", "workers = 4"]


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  04", 20, BLUE, weight="BOLD")
        big = T("When something goes wrong", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        c = code(TYPO, 25, head="bad_port.conf", language="ini")
        a = stack(chip("it crashes", RED, 24), chip("it does something strange", YELLOW, 24),
                  chip("line 3: the port is too big", GREEN, 24), buff=0.3, aligned_edge=LEFT)
        fit(stack(kick, big, bar, row(c, a, buff=1.3), buff=0.45), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2), GrowFromEdge(bar, LEFT)], FadeIn(c), self.m(c.lines[2], RED))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, up(a[0]))
        self.L(5, up(a[1]))
        self.L(6, up(a[2]))
        self.L(7)
        self.L(8, Indicate(a[2], color=GREEN))
        self.L(9)


class TwoKinds(S):
    SID = "two_kinds"

    def body(self):
        t = title("A bug, or just life?")
        a = box("a bug", 4.6, 1.4, RED, size=30, sub="something makes no sense", subsize=20)
        b = box("normal life", 4.6, 1.4, GREEN, size=30, sub="a missing file, a typo", subsize=20)
        a2, b2 = chip("Rust stops: a panic", RED, 24), chip("a normal answer", GREEN, 24)
        g = row(stack(a, a2, buff=1.1), stack(b, b2, buff=1.1), buff=1.6)
        fit(g)
        r1, r2 = arrow(a, a2, how="down"), arrow(b, b2, how="down")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a))
        self.L(3, GrowArrow(r1), up(a2))
        self.L(4)
        self.L(5, FadeIn(b))
        self.L(6)
        self.L(7)
        self.L(8, GrowArrow(r2), up(b2))
        self.L(9, VGroup(a, a2, r1).animate.set_opacity(0.3))
        self.L(10)


class Parcel(S):
    SID = "parcel"

    def body(self):
        t = title("Either the parcel, or a note")
        a, b = holder("the parcel", GREEN, 3.8, 1.9, 28), holder("a note", RED, 3.8, 1.9, 28)
        va, vb = inside(T("the value", 26, GREEN), a), inside(T("why not", 26, RED), b)
        la, lb = T("Ok(value)", 30, GREEN, mono=True), T("Err(reason)", 30, RED, mono=True)
        g = row(stack(a, la, buff=0.35), stack(b, lb, buff=0.35), buff=1.6)
        n = chip("Result: always one of the two", YELLOW, 26)
        fit(stack(g, n, buff=0.6))
        self.add(t)
        inside(va, a)
        inside(vb, b)
        self.L(0)
        self.L(1)
        self.L(2, [FadeIn(a), FadeIn(va)])
        self.L(3, [FadeIn(b), FadeIn(vb)])
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7, up(la))
        self.L(8, up(lb))
        self.L(9)
        self.L(10)


class Parse(S):
    SID = "parse"

    def body(self):
        t = title("Turning text into a port")
        a = rs(['"8080".parse::<u16>()'], 26, head="demo/basics.rs (excerpts)")
        ao = term(["Ok(8080)"], 26, head="output")
        b = rs(['"80800".parse::<u16>()'], 26)
        bo = term(["Err(ParseIntError { kind: PosOverflow })"], 26)
        c = rs(['"eighty".parse::<u16>()'], 26)
        co = term(["Err(ParseIntError { kind: InvalidDigit })"], 26)
        l = stack(a, b, c, buff=0.3, aligned_edge=LEFT)
        r = stack(ao, bo, co, buff=0.3, aligned_edge=LEFT)
        fit(row(l, r, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(ao))
        self.L(3, FadeIn(b))
        self.L(4, FadeIn(bo))
        self.L(5)
        self.L(6, FadeIn(c), FadeIn(co))
        self.L(7)
        self.L(8)
        self.L(9)


class Handle(S):
    SID = "handle"

    def body(self):
        t = title("Opening it")
        c = rs(['match "80800".parse::<u16>() {', '    Ok(port) => println!("port {port}"),',
                '    Err(e) => println!("error: {e}"),', "}"], 25, head="demo/basics.rs (excerpt)")
        o = term(["error: number too large to fit in target type"], 24, head="output")
        d = rs(['let port = "eighty".parse::<u16>().unwrap_or(80);'], 25, head="demo/basics.rs (excerpt)")
        fit(stack(c, o, d, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, self.m(c.lines[1], GREEN))
        self.L(3, self.m(c.lines[2], RED))
        self.L(4, FadeIn(o))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, self.off(), FadeIn(d))
        self.L(9, self.m(d.lines[0]))


class Unwrap(S):
    SID = "unwrap"

    def body(self):
        t = title("unwrap: I'm sure it's there")
        c = rs(['let p: u16 = "80800".parse().unwrap();'], 27, head="demo/basics.rs (excerpt)")
        o = term(["thread 'main' panicked at basics.rs:25:34:", "called `Result::unwrap()` on an `Err` value:",
                  "    ParseIntError { kind: PosOverflow }"], 25, head="output  # shortened, long line wrapped")
        n = row(chip("a quick test: fine", GREEN, 24), chip("something a person typed: no", RED, 24))
        fit(stack(c, o, n, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(o))
        self.L(5, self.m(o.lines[2]))
        self.L(6)
        self.L(7)
        self.L(8, self.off(), up(n[0]))
        self.L(9, up(n[1]))
        self.L(10)


class Ignored(S):
    SID = "ignored"

    def body(self):
        t = title("Leaving the parcel at the door")
        c = rs(["fn save() -> Result<(), String> {", '    Err("disk full".to_string())', "}"], 24, head="demo/mustuse.rs")
        m1 = rs(["save();"], 26)
        w = term(["warning: unused `Result` that must be used"], 24, head="rustc 1.75  # shortened")
        m2 = rs(["let _ = save();"], 26)
        n = chip("ignored on purpose", GREEN, 24)
        fit(stack(c, row(m1, w, buff=0.7), row(m2, n, buff=0.7), buff=0.45, aligned_edge=LEFT))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, self.m(c.lines[1], RED))
        self.L(3, self.off(), FadeIn(m1))
        self.L(4)
        self.L(5, FadeIn(w))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(m2))
        self.L(9, up(n))


class Question(S):
    SID = "question"

    def body(self):
        t = title("One little character")
        st = row(*[box(s, 3.2, 1.0, BLUE, size=24) for s in ("read the file", "find the line", "make a number")], buff=0.9)
        c = rs(["let text = fs::read_to_string(path)?;"], 30, head="demo/dynerr.rs (excerpt)")
        a, b = chip("worked: here's the value", GREEN, 24), chip("failed: stop, and pass the note on", RED, 24)
        fit(stack(st, c, row(a, b), buff=0.7))
        ars = [arrow(st[i], st[i + 1], how="right") for i in (0, 1)]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(st[0]))
        self.L(2, [GrowArrow(ars[0]), FadeIn(st[1])])
        self.L(3, [GrowArrow(ars[1]), FadeIn(st[2])])
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(c))
        self.L(7, self.m(VGroup(*c.lines[0][-2:])))
        self.L(8, up(a))
        self.L(9, up(b))
        self.L(10)
        self.L(11)
        self.L(12)


class Chain(S):
    SID = "chain"

    def body(self):
        t = title("The note travels up")
        bs = row(*[box(s, 2.8, 1.2, BLUE, size=28) for s in ("main", "load", "parse")], buff=1.8)
        p = chip("prints it for the person", GREEN, 24)
        fit(stack(bs, p, buff=1.7))
        p.set_x(bs[0].get_x()).shift(RIGHT * max(0, -6.3 - p.get_left()[0]))
        ars = [arrow(bs[i], bs[i + 1], how="right") for i in (0, 1)]
        note = chip("note", RED, 24)
        spots = [note.copy().next_to(b, DOWN, buff=0.3) for b in bs]
        note.move_to(spots[2])
        self.add(t)
        self.L(0, FadeIn(bs[0]))
        self.L(1, [GrowArrow(ars[0]), FadeIn(bs[1])])
        self.L(2, [GrowArrow(ars[1]), FadeIn(bs[2])])
        self.L(3, FadeIn(note))
        self.L(4, note.animate.move_to(spots[1]))
        self.L(5)
        self.L(6, note.animate.move_to(spots[0]))
        self.L(7)
        self.L(8, up(p))
        self.L(9)
        self.L(10)


class OurError(S):
    SID = "our_error"

    def body(self):
        t = title("What should be on the note?")
        c = rs(["enum ConfigError {", "    Io { path: String, source: io::Error },",
                "    BadNumber { line: usize, key: String, source: ParseIntError },", "    Missing(&'static str),", "    ...", "}"],
               24, head="demo/config.rs (shortened)")
        q = row(chip("which number?", YELLOW, 24), chip("which line?", YELLOW, 24), chip("which setting?", YELLOW, 24))
        o = T("number too large to fit in target type", 26, RED, mono=True)
        fit(stack(o, q, c, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(o))
        self.L(2, up(q[0]))
        self.L(3, up(q[1]))
        self.L(4, up(q[2]))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(c), self.m(c.lines[0], BLUE))
        self.L(8, self.m(c.lines[1]))
        self.L(9, self.m(c.lines[2], RED))
        self.L(10, self.m(c.lines[3], PURPLE))
        self.L(11, self.off())
        self.L(12)


class AddInfo(S):
    SID = "add_info"

    def body(self):
        t = title("Putting the address on it")
        c = rs(["let bad = |source|", "    ConfigError::BadNumber { line, key: key.to_string(), source };", "...",
                '"port" => port = Some(value.parse::<u16>().map_err(bad)?),'], 24, head="demo/config.rs (excerpt, wrapped)")
        r = row(chip("too large", RED, 24), chip("line 3, port: too large", GREEN, 24), buff=2.2)
        fit(stack(c, r, buff=0.9))
        a = arrow(r[0], r[1], how="right")
        lab = T("map_err", 22, YELLOW, mono=True).next_to(a, UP, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1)
        self.L(2, self.m(c.lines[3], BLUE))
        self.L(3, FadeIn(r[0]))
        self.L(4, self.m(VGroup(*c.lines[0:2])), GrowArrow(a), [FadeIn(lab), FadeIn(r[1])])
        self.L(5, self.m(c.lines[3], GREEN))
        self.L(6)
        self.L(7)
        self.L(8)


class GoodRun(S):
    SID = "good_run"

    def body(self):
        t = title("Trying it out")
        a = term(["$ ./config good.conf", "...", "demo listens on 8080 with 4 workers"], 26, head=SHORT)
        b = term(["$ ./config nosuch.conf", "error: cannot read nosuch.conf", "  caused by: No such file or directory (os error 2)"],
                 26, head=SHORT)
        fit(stack(a, b, buff=0.6, aligned_edge=LEFT))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2, show(a, 1, 3))
        self.L(3, self.m(a.lines[2], GREEN))
        self.L(4, self.off(), FadeIn(b))
        self.L(5, show(b, 1), self.m(b.lines[1], RED))
        self.L(6, show(b, 2), self.m(b.lines[2]))
        self.L(7, self.m(b.lines[1], RED))
        self.L(8, self.m(b.lines[2]))
        self.L(9)


class TypoRun(S):
    SID = "typo_run"

    def body(self):
        t = title("The message we wanted")
        f = code(TYPO, 25, head="demo/bad_port.conf", language="ini")
        o = term(["$ ./config bad_port.conf", "error: line 3: bad number for port",
                  "  caused by: number too large to fit in target type"], 26, head=SHORT)
        fit(stack(f, o, buff=0.6))
        hide(o)
        self.add(t)
        self.L(0, FadeIn(f), FadeIn(o))
        self.L(1, show(o, 1), self.m(o.lines[1], GREEN))
        self.L(2, show(o, 2), self.m(o.lines[2]))
        self.L(3)
        self.L(4)
        self.L(5, self.m(f.lines[2], RED))
        self.L(6)
        self.L(7, self.m(o.lines[1], GREEN))
        self.L(8, self.m(o.lines[2]))
        self.L(9)
        self.L(10)
        self.L(11)


class QuickWay(S):
    SID = "quick_way"

    def body(self):
        t = title("The quick way")
        c = rs(["fn read_port(path: &str) -> Result<u16, Box<dyn Error>> {", "    let text = fs::read_to_string(path)?;", "    ...",
                "    Ok(value.parse::<u16>()?)", "}"], 25, head="demo/dynerr.rs (shortened)")
        o = term(["$ ./dynerr bad_port.conf", "Error: ParseIntError { kind: PosOverflow }"], 25, head=SHORT)
        fit(stack(c, o, buff=0.5))
        hide(o)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, self.m(c.lines[0]))
        self.L(3)
        self.L(4, self.m(c.lines[1], GREEN))
        self.L(5, self.m(c.lines[3], GREEN))
        self.L(6)
        self.L(7, self.off(), FadeIn(o))
        self.L(8, show(o, 1), self.m(o.lines[1], RED))
        self.L(9)
        self.L(10)
        self.L(11)


class Context(S):
    SID = "context"

    def body(self):
        t = title("Add a sentence at every step")
        c = rs(["fs::read_to_string(path).context(format!(\"reading {path}\"))?;"], 23, head="demo/context.rs (excerpt)")
        o = term(["$ ./context bad_port.conf", "Error: loading the server config", "Caused by:",
                  '    0: parsing port value "80800"', "    1: number too large to fit in target type"], 25, head=SHORT)
        n = chip("our own helper, in the style of the anyhow crate", BLUE, 22)
        fit(stack(c, o, n, buff=0.4))
        hide(o)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c), self.m(c.lines[0]))
        self.L(4, self.off(), FadeIn(o))
        self.L(5, show(o, 1, 3), self.m(o.lines[1], BLUE))
        self.L(6, show(o, 3), self.m(o.lines[3]))
        self.L(7, show(o, 4), self.m(o.lines[4], RED))
        self.L(8, self.off())
        self.L(9, up(n))


class Which(S):
    SID = "which"

    def body(self):
        t = title("Who will read the error?")
        a = box("other code", 4.4, 1.5, BLUE, size=30, sub="a library", subsize=22)
        b = box("a person", 4.4, 1.5, GREEN, size=30, sub="a program", subsize=22)
        a2, b2 = chip("an enum it can look at", BLUE, 24), chip("a good story", GREEN, 24)
        a3, b3 = T("helper crate: thiserror", 22, DIM), T("helper crate: anyhow", 22, DIM)
        fit(row(stack(a, a2, a3, buff=0.6), stack(b, b2, b3, buff=0.6), buff=1.6))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(a), up(a2))
        self.L(3, Indicate(a[1][1]))
        self.L(4, FadeIn(b), up(b2, run_time=0.8))
        self.L(5, Indicate(b[1][1]))
        self.L(6, up(a3))
        self.L(7, up(b3))
        self.L(8)


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("Result", "a value, or a reason", BLUE),
                ("unwrap", "a promise that nothing goes wrong", RED),
                ("?", "pass the note up", YELLOW),
                ("a good error", "what you were doing, and where", GREEN)]
        g = VGroup(*[row(box(n, 3.2, 0.8, c, size=24), T(d, 26), buff=0.4) for n, d, c in rows])
        g.arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        nx = chip("Next  ·  rust05: traits, one piece of code for many types", BLUE, 24)
        fit(stack(g, nx, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3)
        self.L(4, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(5, FadeIn(g[3], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7)
        self.L(8, up(nx))
