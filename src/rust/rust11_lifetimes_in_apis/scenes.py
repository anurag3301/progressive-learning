"""rust11 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
rustc 1.75). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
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


def rust(lines, size=24, head=None):
    return code(lines, size, head=head, language="rust")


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
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  11", 20, BLUE, weight="BOLD")
        big = T("Lifetimes in real APIs", 52, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = T("'a", 80, YELLOW, mono=True, weight="BOLD")
        n = row(chip("borrow it", BLUE, 26), chip("or own it", GREEN, 26), buff=0.9)
        fit(stack(kick, big, bar, a, n, buff=0.5), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], FadeIn(a))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6, up(n[0]))
        self.L(7, up(n[1]))


class Bookmark(Sec):
    SID = "bookmark"

    def body(self):
        t = title("A book and a bookmark")
        k = box("the book", 4.0, 1.1, BLUE, size=28)
        a = box("a bookmark", 4.6, 1.3, YELLOW, size=28, sub="quick, but needs the book", subsize=20)
        b = box("your notebook", 4.6, 1.3, GREEN, size=28, sub="a copy, it's yours", subsize=20)
        fit(stack(k, row(b, a, buff=1.8), buff=1.6))
        a1, a2 = arrow(b, k, how="up", color=DIM), arrow(a, k, how="up", color=YELLOW)
        self.add(t)
        self.L(0, FadeIn(k))
        self.L(1)
        self.L(2, FadeIn(b), GrowArrow(a1))
        self.L(3, FadeIn(a), GrowArrow(a2))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, k[0].animate.set_stroke(RED), a[0].animate.set_stroke(RED))
        self.L(8, [k[0].animate.set_stroke(BLUE), a[0].animate.set_stroke(YELLOW)])


class Job(Sec):
    SID = "job"

    def body(self):
        t = title("Our job: read some settings")
        s0, s1 = "host = example.com", "port = 8080"
        c = code([s0, s1], 34, head="the text", language="text")
        n = chip("the words are already there", YELLOW, 27)
        fit(stack(c, n, buff=1.0))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0])), Transform(h, hl(c.lines[1])))
        ks = VGroup(hl(part(c, 0, s0, "host"), BLUE), hl(part(c, 1, s1, "port"), BLUE))
        vs = VGroup(hl(part(c, 0, s0, "example.com"), GREEN), hl(part(c, 1, s1, "8080"), GREEN))
        self.L(3, FadeOut(h), Create(ks), Create(vs))
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)


STRUCT = ["struct Setting<'a> {", "    key: &'a str,", "    value: &'a str,", "}"]


class Struct(Sec):
    SID = "struct"

    def body(self):
        t = title("A struct full of bookmarks")
        c = rust(STRUCT, 31, head="demo/borrowed.rs (excerpt)")
        n = chip("careful: bookmarks inside", YELLOW, 27)
        fit(stack(c, n, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(VGroup(*c.lines[1:3]), BLUE)))
        self.L(3)
        self.L(4, Transform(h, hl(part(c, 0, STRUCT[0], "<'a>"))))
        self.L(5)
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)
        self.L(11)


PARSE = ["fn parse(text: &str) -> Vec<Setting<'_>> {",
         "    let mut out = Vec::new();",
         "    for line in text.lines() {",
         "        if let Some((key, value)) = line.split_once('=') {",
         "            out.push(Setting { key: key.trim(), value: value.trim() });",
         "        }",
         "    }",
         "    out",
         "}"]


class Parse(Sec):
    SID = "parse"

    def body(self):
        t = title("A parser that copies nothing")
        c = rust(PARSE, 24, head="demo/borrowed.rs (excerpt)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[2])))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[3])))
        self.L(4, Transform(h, hl(c.lines[4])))
        self.L(5, Transform(h, hl(c.lines[0])))
        self.L(6)
        self.L(7, Transform(h, hl(part(c, 0, PARSE[0], "<'_>"))))
        self.L(8, Transform(h, hl(part(c, 0, PARSE[0], "text: &str"), GREEN)))
        self.L(9)


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Where are the values?")
        p = term(["the text starts at 0x64f156f7eae0",
                  "host = example.com",
                  "    the value is at 0x64f156f7eae7, that's byte 7 of the text",
                  "port = 8080",
                  "    the value is at 0x64f156f7eafa, that's byte 26 of the text"], 24, head="$ ./borrowed   " + ENV)
        n = chip("not copies: places in the text", GREEN, 27)
        fit(stack(p, n, buff=0.8))
        hide(p, 0)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, [show(p, 0), show(p, 1), show(p, 3)])
        self.L(2)
        self.L(3, [show(p, 2), show(p, 4)])
        self.L(4, Create(h := hl(p.lines[2])))
        self.L(5, Transform(h, hl(p.lines[4])))
        self.L(6, FadeOut(h), up(n))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


class Dropped(Sec):
    SID = "dropped"

    def body(self):
        t = title("Give the book away")
        c = rust(["let setting;",
                  "{",
                  "    let text = String::from(\"port = 8080\");",
                  "    setting = parse_line(&text).unwrap();",
                  "}",
                  "println!(\"{} = {}\", setting.key, setting.value);"], 24, head="demo/dropped_bad.rs (excerpt)")
        p = term(["error[E0597]: `text` does not live long enough"], 25, head="rustc  # shortened")
        fit(stack(c, p, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[2], BLUE)))
        self.L(2, Transform(h, hl(c.lines[3])), 0.6, Transform(h, hl(c.lines[4], RED)))
        self.L(3, Transform(h, hl(c.lines[5])))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8, FadeIn(p))
        self.L(9)
        self.L(10)


class Myth(Sec):
    SID = "myth"

    def body(self):
        t = title("A label doesn't keep the milk fresh")
        a = box("'a", 4.6, 1.5, YELLOW, size=40, sub="only a label", subsize=22)
        m = box("the date on the milk", 4.6, 1.5, BLUE, size=27, sub="only a label", subsize=22)
        q = chip("who owns it?  does it live long enough?", GREEN, 28)
        fit(stack(row(a, m, buff=1.4), q, buff=1.2))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[0]), FadeIn(a[1][0]))
        self.L(2)
        self.L(3, FadeIn(m[0]), FadeIn(m[1][0]))
        self.L(4)
        self.L(5)
        self.L(6, [FadeIn(a[1][1]), FadeIn(m[1][1])])
        self.L(7)
        self.L(8, up(q))


FIND = "fn find(text: &str, key: &str) -> &str"
FIND2 = "fn find<'a>(text: &'a str, key: &str) -> &'a str"


class Which(Sec):
    SID = "which"

    def body(self):
        t = title("Two books, one bookmark")
        c = rust([FIND], 32, head="demo/which_bad.rs (excerpt)")
        a, b, q = box("text", 3.0, 1.0, BLUE, size=27), box("key", 3.0, 1.0, PURPLE, size=27), box("the result?", 3.6, 1.0, YELLOW, size=27)
        r = row(a, q, b, buff=1.3)
        p = term(["error[E0106]: missing lifetime specifier"], 25, head="rustc  # shortened")
        fit(stack(c, r, p, buff=0.6))
        a1, a2 = arrow(q, a, how="right", color=YELLOW), arrow(q, b, how="right", color=YELLOW)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(part(c, 0, FIND, "text: &str"), BLUE)), Transform(h, hl(part(c, 0, FIND, "key: &str"), PURPLE)))
        self.L(4, Transform(h, hl(part(c, 0, FIND, "&str", last=True))))
        self.L(5, [FadeIn(a), FadeIn(b)], FadeIn(q))
        self.L(6)
        self.L(7, [GrowArrow(a1), GrowArrow(a2)])
        self.L(8, FadeOut(h), FadeIn(p))
        self.L(9)


class Answer(Sec):
    SID = "answer"

    def body(self):
        t = title("Same label, same book")
        c = rust([FIND2], 30, head="demo/which.rs (excerpt)")
        d = rust(["{",
                  "    let key = String::from(\"port\");",
                  "    answer = find(&text, &key);",
                  "} // the key is gone here, and that's fine"], 25, head="demo/which.rs (excerpt)")
        p = term(["port is 8080"], 25, head="$ ./which")
        fit(stack(c, d, p, buff=0.4))
        hs = [hl(part(c, 0, FIND2, "&'a str"), BLUE), hl(part(c, 0, FIND2, "&'a str", last=True), BLUE)]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(c), Create(hs[0]), Create(hs[1]))
        self.L(3)
        self.L(4, Create(h := hl(part(c, 0, FIND2, "key: &str"), PURPLE)))
        self.L(5)
        self.L(6, FadeIn(d))
        self.L(7, Transform(h, hl(d.lines[3])))
        self.L(8, FadeIn(p))
        self.L(9)
        self.L(10)


NEXT = "fn next_line(&mut self) -> &str"
NEXT2 = "fn next_line(&mut self) -> &'a str"


class Reader(Sec):
    SID = "reader"

    def body(self):
        t = title("A reader, one line at a time")
        a = rust(["struct Reader<'a> {", "    rest: &'a str,", "}"], 26, head="demo/reader_bad.rs (excerpt)")
        c = rust([NEXT], 30, head="demo/reader_bad.rs (excerpt)")
        n = chip("filled in: borrowed from self, the reader", YELLOW, 26)
        fit(stack(a, c, n, buff=0.5))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a))
        self.L(2)
        self.L(3, Create(h := hl(a.lines[1])))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(c))
        self.L(6, Create(h2 := hl(part(c, 0, NEXT, "&str"))))
        self.L(7)
        self.L(8)
        self.L(9, Create(hl(part(c, 0, NEXT, "&mut self"), GREEN)), up(n))
        self.L(10)


class Stuck(Sec):
    SID = "stuck"

    def body(self):
        t = title("The reader is locked")
        c = rust(["let first = reader.next_line();", "let second = reader.next_line();",
                  "println!(\"{first}\");"], 26, head="demo/reader_bad.rs (excerpt)")
        p = term(["error[E0499]: cannot borrow `reader` as mutable more than once at a time"], 23, head="rustc  # shortened")
        r = row(box("first", 2.8, 1.0, YELLOW, size=27), box("the reader", 2.8, 1.0, RED, size=27),
                box("the text", 2.8, 1.0, BLUE, size=27), buff=1.4)
        fit(stack(c, p, r, buff=0.45))
        a1, a2 = arrow(r[0], r[1], how="right", color=RED), arrow(r[1], r[2], how="right")
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[1], RED)))
        self.L(2)
        self.L(3, FadeIn(p))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(r[0]))
        self.L(6, FadeIn(r[1]), GrowArrow(a1))
        self.L(7)
        self.L(8)
        self.L(9, FadeIn(r[2]), GrowArrow(a2))
        self.L(10)


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("Put the label on the right owner")
        a = rust([NEXT], 27, head="before: borrowed from the reader")
        b = rust([NEXT2], 27, head="after: borrowed from the text")
        p = term(["host = example.com", "port = 8080"], 25, head="$ ./reader")
        n = chip("you don't have to hold on to the librarian", YELLOW, 25)
        fit(stack(a, b, p, n, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(b), Create(hl(part(b, 0, NEXT2, "'a"), GREEN)))
        self.L(2)
        self.L(3)
        self.L(4, up(n))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(p))
        self.L(9)
        self.L(10)


class Own(Sec):
    SID = "own"

    def body(self):
        t = title("When a bookmark isn't enough")
        c = rust(["fn load() -> Vec<Setting> {",
                  "    let text = String::from(...); // imagine a file here",
                  "    ...",
                  "} // the text is gone here"], 24, head="demo/owned.rs (shortened)")
        d = rust(["struct Setting {", "    key: String,", "    value: String,", "}"], 26, head="demo/owned.rs (excerpt)")
        fit(stack(c, d, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[1])), 0.5, Transform(h, hl(c.lines[3], RED)))
        self.L(3)
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6)
        self.L(7, FadeIn(d), Create(h2 := hl(VGroup(*d.lines[1:3]), GREEN)))
        self.L(8, Transform(h2, hl(d.lines[0], GREEN)))
        self.L(9, FadeOut(h2))


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Reading here, or sending it away?")
        a = box("you, reading", 4.4, 1.1, BLUE, size=27)
        b = box("a friend, far away", 4.4, 1.1, PURPLE, size=27)
        x, y = chip("a bookmark", YELLOW, 28), chip("a copy", GREEN, 28)
        c, d = T("inside the parser: &'a str", 25, FG), T("leaving the function: String", 25, FG)
        fit(row(stack(a, x, c, buff=0.8), stack(b, y, d, buff=0.8), buff=1.6))
        a1, a2 = arrow(a, x, how="down"), arrow(b, y, how="down")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), [GrowArrow(a1), FadeIn(x)])
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(b))
        self.L(5)
        self.L(6, [GrowArrow(a2), FadeIn(y)])
        self.L(7)
        self.L(8, FadeIn(c))
        self.L(9)
        self.L(10, FadeIn(d))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What do the copies cost?", "200,000 settings, measured on a small VPS (demo/cost.rs)")
        W = 6.0
        rows = []
        data = [("allocations", None, None, None), ("borrowed", "17", 17 / 400017, BLUE), ("owned", "400017", 1.0, GREEN),
                ("time", None, None, None), ("borrowed", "45.9 ms", 45.9 / 119.0, BLUE), ("owned", "119.0 ms", 1.0, GREEN)]
        ys = [1.6, 0.95, 0.3, -0.7, -1.35, -2.0]
        for (n, v, f, c), y in zip(data, ys):
            lab = T(n, 24, YELLOW if v is None else FG, weight="BOLD" if v is None else "NORMAL")
            lab.move_to([-5.6 + lab.width / 2, y, 0])
            if v is None:
                rows.append(VGroup(lab))
                continue
            ln = Line([-3.2, y, 0], [-3.2 + max(0.03, W * f), y, 0], color=c, stroke_width=28)
            rows.append(VGroup(lab, ln, T(v, 23, FG).next_to(ln, RIGHT, buff=0.2)))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(rows[0]))
        self.L(3, FadeIn(rows[1]))
        self.L(4, FadeIn(rows[2][0]), GrowFromEdge(rows[2][1], LEFT), FadeIn(rows[2][2]))
        self.L(5)
        self.L(6, FadeIn(rows[3]), [FadeIn(rows[4]), FadeIn(rows[5])])
        self.L(7, Indicate(rows[5][2], color=GREEN))
        self.L(8)
        self.L(9)
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("borrow", "look at it, and be done with it soon", BLUE),
                 ("own", "keep it, or send it somewhere", GREEN),
                 ("not sure?", "start with owning", PURPLE),
                 ("'a", "only a label: which book is this from?", YELLOW),
                 ("stuck?", "check the label on the result", RED)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 2.8, 0.7, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("next in Rust: modules and Cargo", BLUE, 24)
        fit(stack(rows, nx, buff=0.45))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(6)
        self.L(7, up(nx))
