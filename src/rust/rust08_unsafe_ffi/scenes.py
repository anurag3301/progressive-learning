"""rust08 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, rustc 1.75); code panels are excerpts of the demo files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    RoundedRectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def cmd(prefix, nth=0):
    """The nth command of demo/out.txt that starts with prefix, plus its output."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def part(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def rs(lines, name, size=22, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}", language="rust")


def tm(lines, size=22, head=ENV):
    return term(lines, size, head=head)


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


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def cover(w=2.2, h=2.8, label=None):
    """A light switch: the plate and its rocker."""
    p = RoundedRectangle(width=w, height=h, corner_radius=0.15, color=GREEN, fill_color=PANEL, fill_opacity=1, stroke_width=4)
    r = RoundedRectangle(width=w * 0.4, height=h * 0.45, corner_radius=0.08, color=FG, fill_color=DIM, fill_opacity=0.5, stroke_width=2)
    g = VGroup(p, r.move_to(p))
    if label:
        g.add(T(label, 20, GREEN).next_to(p, UP, buff=0.15))
    return g


def wires(w=2.0, h=2.4):
    """Three loose wires."""
    return VGroup(*[Line([(i - 1) * w / 3, -h / 2, 0], [(i - 1) * w / 3 + (i - 1) * 0.12, h / 2, 0], color=c, stroke_width=8)
                    for i, c in enumerate((RED, YELLOW, BLUE))])


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  08", 20, BLUE, weight="BOLD")
        big = T("The word unsafe", 58, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        b = box("unsafe { }", 4.2, 1.2, RED, size=32)
        r = row(box("Rust", 2.8, 1.0, YELLOW, size=26), box("a C++ library", 3.6, 1.0, PURPLE, size=26), buff=1.6)
        fit(stack(kick, big, bar, b, r, buff=0.5), top=3.3)
        a = arrow(r[0], r[1], how="right")
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)])
        self.L(1, up(b))
        self.L(2, Indicate(b, color=RED))
        self.L(3)
        self.L(4)
        self.L(5, GrowFromEdge(bar, LEFT))
        self.L(6)
        self.L(7, FadeIn(r), GrowArrow(a))


class Switch(Sec):
    SID = "switch"

    def body(self):
        t = title("A light switch")
        c, w = cover(), wires()
        c.move_to([-3.2, 0.6, 0])
        w.move_to([3.2, 0.6, 0])
        l1 = T("the switch: easy, and safe", 24, GREEN).move_to([-3.2, -1.3, 0])
        l2 = T("the wires: only with care", 24, RED).move_to([3.2, -1.3, 0])
        n1 = chip("most of your code", GREEN, 23).move_to([-3.2, -2.1, 0])
        n2 = chip("unsafe", RED, 23).move_to([3.2, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(l1), Indicate(c[1], color=YELLOW))
        self.L(2, FadeIn(w))
        self.L(3, FadeIn(l2))
        self.L(4)
        self.L(5, Indicate(c, color=GREEN))
        self.L(6)
        self.L(7, up(n1))
        self.L(8, up(n2))
        self.L(9)


class Raw(Sec):
    SID = "raw"

    def body(self):
        t = title("A pointer without a proof")
        l = part("raw.rs", "let x", "let v", 4)
        c = rs(l, "raw.rs", 23)
        o = cmd("rustc --edition 2021 raw.rs")
        p = tm([o[0], o[at(o, "error[E0133]")]], 18, SHORT)
        r = row(chip("a reference: comes with a proof", GREEN, 22), chip("a raw pointer: no proof", RED, 22), buff=0.6)
        fit(stack(c, p, r, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[1])))
        self.L(1)
        self.L(2, Transform(h, hl(VGroup(*c.lines[1:3]), GREEN)))
        self.L(3, Transform(h, hl(c.lines[3], RED)))
        self.L(4, FadeIn(p), show(p, 1))
        self.L(5)
        self.L(6, up(r[0]))
        self.L(7, up(r[1]))
        self.L(8)
        self.L(9)


class Promise(Sec):
    SID = "promise"

    def body(self):
        t = title("What unsafe means")
        b = box("unsafe { ... }", 5.4, 1.1, YELLOW, size=30, sub="I've checked this myself", subsize=20)
        r = row(chip("read a raw pointer", RED, 22), chip("call an unsafe function", RED, 22), chip("three more", DIM, 22), buff=0.4)
        n = chip("the borrow checker is still on", GREEN, 28)
        fit(stack(b, r, n, buff=0.8))
        self.add(t)
        self.L(0, FadeIn(b[0]), FadeIn(b[1][0]))
        self.L(1)
        self.L(2, up(b[1][1]))
        self.L(3)
        self.L(4)
        self.L(5, up(r[0]), up(r[1]))
        self.L(6, up(r[2], run_time=0.8))
        self.L(7)
        self.L(8, up(n))
        self.L(9)
        self.L(10)


class Dangling(Sec):
    SID = "dangling"

    def body(self):
        t = title("Keeping the key too long")
        l = [x.split("  //")[0].rstrip() for x in part("dangling.rs", "let p", "println", 4)]
        c = rs(l, "dangling.rs", 23)
        k, a = box("p", 2.2, 1.0, YELLOW, size=26, sub="the old key", subsize=16), box("0xC0FFEE", 3.4, 1.0, BLUE, size=26, sub="the box", subsize=16)
        r = row(k, a, buff=2.4)
        fit(stack(c, r, buff=0.7))
        ar = arrow(k, a, YELLOW, how="right")
        gone = T("given back", 22, RED).next_to(a, RIGHT, buff=0.3)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[at(l, "Box::new")], BLUE)))
        self.L(2, FadeIn(a))
        self.L(3, [Transform(h, hl(c.lines[at(l, "&*b")])), FadeIn(k)], GrowArrow(ar))
        self.L(4, [Transform(h, hl(c.lines[at(l, "};")], RED)), a.animate.set_opacity(0.3), FadeIn(gone)])
        self.L(5, Transform(h, hl(c.lines[at(l, "let v")], RED)))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, Indicate(c.lines[at(l, "let v")], color=YELLOW))


class Garbage(Sec):
    SID = "garbage"

    def body(self):
        t = title("No crash, just nonsense")
        p = tm(cmd("./dangling"), 26)
        r = row(box("we wanted", 4.0, 1.2, GREEN, size=22, sub="0xc0ffee", subsize=26),
                box("we got", 4.0, 1.2, RED, size=22, sub="0x5817d8186", subsize=26), buff=1.0)
        assert "0x5817d8186" in cmd("./dangling")[1]
        n = chip("undefined behaviour", RED, 28)
        fit(stack(p, r, n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, Create(hl(p.lines[1], RED)))
        self.L(3, FadeIn(r))
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class Valgrind(Sec):
    SID = "valgrind"

    def body(self):
        t = title("A tool that notices")
        o = [l.split("== ", 1)[-1].strip() if l.startswith("==") else l for l in cmd("valgrind")]
        i, f = at(o, "Invalid read"), at(o, "dangling.rs:6")
        p = tm(["$ valgrind ./dangling", o[i], "   " + o[i + 1], o[i + 2], "   " + o[f], o[at(o, "after free")]], 21, SHORT)
        r = row(box("on its own", 4.0, 1.1, RED, size=22, sub="0x5817d8186", subsize=24),
                box("under valgrind", 4.0, 1.1, GREEN, size=22, sub="0xc0ffee", subsize=24), buff=1.0)
        fit(stack(p, r, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1)
        self.L(2, show(p, 1, 3), Create(h := hl(p.lines[2], RED)))
        self.L(3, show(p, 3, 5))
        self.L(4, Transform(h, hl(p.lines[4], YELLOW, buff=0.05), run_time=0.8))
        self.L(5)
        self.L(6, show(p, 5), Transform(h, hl(p.lines[5], GREEN)))
        self.L(7)
        self.L(8, FadeIn(r))
        self.L(9)
        self.L(10)


class Cover(Sec):
    SID = "cover"

    def body(self):
        t = title("Put a cover on it")
        o = stack(chip("push", GREEN, 26), chip("loop", GREEN, 26), buff=0.5)
        i = box("inside a Vec", 4.8, 2.4, RED, size=26, sub="a raw pointer, and unsafe code", subsize=19)
        r = row(o, i, buff=2.2)
        n = chip("a safe wrapper", GREEN, 28)
        fit(stack(r, n, buff=0.8))
        a = [arrow(x, i, how="right") for x in o]
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(i[0]), FadeIn(i[1][0], run_time=0.5))
        self.L(4, FadeIn(i[1][1]))
        self.L(5, FadeIn(o), [GrowArrow(x) for x in a])
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class TwoWorlds(Sec):
    SID = "two_worlds"

    def body(self):
        t = title("Two languages, one library")
        a = box("Rust", 3.0, 1.6, YELLOW, size=28, sub="our program", subsize=18)
        m = box("C", 2.0, 1.6, GREEN, size=40)
        b = box("C++", 3.0, 1.6, PURPLE, size=28, sub="our file library", subsize=18)
        r = row(a, m, b, buff=1.5)
        n = row(*[chip(s, RED, 22) for s in ("classes", "exceptions", "strange long names")], buff=0.5)
        fit(stack(r, n, buff=0.9))
        x, y = arrow(a, m, GREEN, how="right"), arrow(m, b, GREEN, how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b))
        self.L(2, FadeIn(a))
        self.L(3)
        self.L(4)
        self.L(5, [up(k) for k in n])
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, FadeIn(m, run_time=0.8))
        self.L(10, [GrowArrow(x), GrowArrow(y)])


class Layer(Sec):
    SID = "layer"

    def body(self):
        t = title("A thin layer of C")
        l = part("fdlib.cpp", 'extern "C" fdlib_file* fdlib_open', "return nullptr;") + ["    }", "}"]
        l[1] = l[1].split("  //")[0].rstrip()
        c = code(l, 22, head="demo/fdlib.cpp (shortened)")
        n = row(chip("an exception stops here", RED, 23), chip("empty pointer: it didn't work", YELLOW, 23), buff=0.6)
        fit(stack(c, n, buff=0.6))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0], GREEN)))
        self.L(3, Transform(h, hl(c.lines[at(l, "return new")], BLUE)))
        self.L(4)
        self.L(5, up(n[0]))
        self.L(6)
        self.L(7, Transform(h, hl(c.lines[at(l, "catch")], RED)))
        self.L(8, Transform(h, hl(c.lines[at(l, "nullptr")])))
        self.L(9, up(n[1]))


class Declare(Sec):
    SID = "declare"

    def body(self):
        t = title("What Rust needs to know")
        l = ['extern "C" {', "    fn fdlib_open(path: *const c_char) -> *mut FdlibFile;", "    fn fdlib_close(f: *mut FdlibFile);", "}"]
        c = rs(l, "use_fdlib.rs", 23, " (shortened)")
        k = box("FdlibFile", 4.2, 1.1, BLUE, size=26, sub="a ticket: we can't look inside", subsize=17)
        n = chip("nobody checks these lines", RED, 26)
        fit(stack(c, k, n, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(*c.lines[1:3]))))
        self.L(2)
        self.L(3, FadeOut(h))
        self.L(4, FadeIn(k[0]), FadeIn(k[1][0]))
        self.L(5, up(k[1][1]))
        self.L(6, up(n))
        self.L(7)
        self.L(8)
        self.L(9)


class Wrapper(Sec):
    SID = "wrapper"

    def body(self):
        t = title("Our own light switch: File")
        l = part("use_fdlib.rs", "pub fn open", "Ok(File { raw })", 4) + ["}"]
        l = [x.split("  //")[0].split(" // errno")[0].rstrip() if "SAFETY" not in x else x for x in l]
        s = rs(["pub struct File {", "    raw: *mut FdlibFile,", "}"], "use_fdlib.rs", 21)
        c = rs(l, "use_fdlib.rs", 21)
        fit(stack(s, c, buff=0.3))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(s))
        self.L(3, Create(h := hl(s.lines[1], BLUE)))
        self.L(4, FadeIn(c), Transform(h, hl(c.lines[at(l, "unsafe")], RED)))
        self.L(5, Transform(h, hl(c.lines[at(l, "SAFETY")], GREEN), run_time=0.8))
        self.L(6)
        self.L(7)
        self.L(8, Transform(h, hl(VGroup(*c.lines[at(l, "is_null"):at(l, "last_os_error") + 1]))))


class DropScene(Sec):
    SID = "drop"

    def body(self):
        t = title("Giving the ticket back")
        l = part("use_fdlib.rs", "impl Drop", "unsafe { fdlib_close") + ["    }", "}"]
        c = rs(l, "use_fdlib.rs", 22)
        a = box("Rust: File", 3.2, 1.0, YELLOW, size=24)
        b = box("C++: the object", 3.6, 1.0, PURPLE, size=24)
        r = row(a, b, buff=3.6)
        fit(stack(c, r, buff=0.9))
        ar = arrow(a, b, GREEN, how="right")
        tk = T("the ticket", 20, GREEN).next_to(ar, UP, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c))
        self.L(2, Create(h := hl(c.lines[0]), run_time=0.8))
        self.L(3, FadeIn(a))
        self.L(4, [Transform(h, hl(c.lines[at(l, "unsafe")], GREEN)), FadeIn(b)], [GrowArrow(ar), FadeIn(tk)])
        self.L(5, Indicate(b, color=PURPLE))
        self.L(6)
        self.L(7)
        self.L(8)


class Run(Sec):
    SID = "run"

    def body(self):
        t = title("Does it work?")
        o = cmd("./use_fdlib")
        p = tm(o[:3], 22, SHORT)
        s = row(box("kernel", 2.2, 0.9, DIM, size=20, sub="error", subsize=15), box("C++", 2.4, 0.9, PURPLE, size=20, sub="exception", subsize=15),
                box("C", 2.6, 0.9, GREEN, size=20, sub="empty pointer", subsize=15), box("Rust", 2.4, 0.9, YELLOW, size=20, sub="Err", subsize=15), buff=0.8)
        n = chip("no unsafe in main", GREEN, 26)
        fit(stack(p, s, n, buff=0.7))
        a = [arrow(s[i], s[i + 1], how="right") for i in range(3)]
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p, run_time=0.8))
        self.L(1, show(p, 1))
        self.L(2)
        self.L(3)
        self.L(4, show(p, 2))
        self.L(5)
        self.L(6)
        self.L(7, FadeIn(s[0]), [GrowArrow(a[0]), FadeIn(s[1])])
        self.L(8, [GrowArrow(a[1]), FadeIn(s[2])], [GrowArrow(a[2]), FadeIn(s[3])])
        self.L(9)
        self.L(10, up(n))
        self.L(11)


class Panic(Sec):
    SID = "panic"

    def body(self):
        t = title("The same border, from the other side")
        l = [x for x in part("rslib.rs", "pub extern \"C\" fn rs_parse_port", "r.unwrap_or(-1)") if "SAFETY" not in x] + ["}"]
        l = [x.split("  //")[0].rstrip() for x in l]
        c = rs(l, "rslib.rs", 21, " (shortened)")
        o = cmd("./main")
        p = tm([o[0]] + o[at(o, 'parse_port("8080")'):], 21, "bash  (small VPS: Ubuntu 24.04, g++ 13.3, rustc 1.75)  # shortened")
        fit(stack(c, p, buff=0.35))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(c))
        self.L(5, Create(h := hl(c.lines[at(l, "let port")], RED)))
        self.L(6, Transform(h, hl(c.lines[at(l, "catch_unwind")], GREEN)), Transform(h, hl(c.lines[at(l, "unwrap_or")], GREEN)))
        self.L(7, FadeOut(h), FadeIn(p), show(p, 1))
        self.L(8, [show(p, 2)])
        self.L(9, show(p, 3))
        self.L(10)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.75, c, size=23) for s, c in (
            ("unsafe: I checked this myself", YELLOW),
            ("a mistake may print nonsense, without any error", RED),
            ("keep it small, with a safe cover on top", GREEN),
            ("between languages: speak C, stop panics and exceptions", PURPLE),
            ("whoever made the memory frees it", BLUE))], buff=0.2)
        n = T("Next: rust 09, iterators and closures", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7, up(n))
