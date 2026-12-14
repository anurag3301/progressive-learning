"""rust05 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, rustc 1.75, g++ 13.3, x86-64). Panels that show part of the output say so.
Code excerpts are condensed from the demo files (marked "condensed")."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def rs(lines, size=19, head="example (hand-written)"):
    return code(lines, size, head=head, language="rust")


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  05", 20, BLUE, weight="BOLD")
        big = T("Traits and generics", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("rust04: Result and the ? operator", DIM, 20).next_to(bar, DOWN, buff=0.4)
        tr = T("trait Shape { fn area(&self) -> f64; }", 28, GREEN, mono=True).next_to(prev, DOWN, buff=0.35)
        t1 = VGroup(chip("static: fn f<T: Shape>", PURPLE, 20), chip("dynamic: &dyn Shape", YELLOW, 20)).arrange(RIGHT, buff=0.3)
        t1.next_to(tr, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, BLUE, 20) for s in ("machine code", "a benchmark", "C++ concepts + virtual")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  g++ 13.3  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, tr, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, Indicate(big, color=BLUE, run_time=1.2))
        self.L(2, FadeIn(tr, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.4, run_time=1.4))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("One function, many types")
        shapes = VGroup(chip("Circle", BLUE, 22), chip("Rect", BLUE, 22)).arrange(RIGHT, buff=0.4)
        fn = chip("print_area(any shape)", GREEN, 22)
        top = VGroup(shapes, fn).arrange(RIGHT, buff=1.2)
        a0 = None
        cpp_t = box("C++ template", 4.2, 1.3, PURPLE, size=24, sub="accepts anything; fails only if\nthe body does not compile for T", subsize=16)
        cpp_v = box("C++ virtual base", 4.2, 1.3, YELLOW, size=24, sub="every shape inherits it;\ncalls go through a vtable", subsize=16)
        cpp = VGroup(T("C++", 24, DIM, weight="BOLD"), cpp_t, cpp_v).arrange(DOWN, buff=0.25)
        rtr = box("trait Shape", 3.6, 1.0, GREEN, size=26)
        st = box("T: Shape", 3.0, 0.9, PURPLE, size=22, sub="bound, compile time")
        dy = box("dyn Shape", 3.0, 0.9, YELLOW, size=22, sub="type, run time")
        sd = VGroup(st, dy).arrange(RIGHT, buff=0.4)
        rust = VGroup(T("Rust", 24, DIM, weight="BOLD"), rtr, sd).arrange(DOWN, buff=0.45)
        body = VGroup(cpp, rust).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        fit(VGroup(top, body).arrange(DOWN, buff=0.5))
        a0 = arrow(shapes, fn)
        a1, a2 = arrow(rtr, st, how="down"), arrow(rtr, dy, how="down")
        self.add(t)
        self.L(0, FadeIn(shapes), GrowArrow(a0), FadeIn(fn))
        self.L(1, FadeIn(cpp[0]), FadeIn(cpp_t, shift=UP * 0.2))
        self.L(2, FadeIn(cpp_v, shift=UP * 0.2))
        self.L(3, FadeIn(rust[0]), FadeIn(rtr, shift=UP * 0.2))
        self.L(4, [GrowArrow(a1), GrowArrow(a2)], [FadeIn(st), FadeIn(dy)])


# ---------------------------------------------------------------- trait def
TRAIT_SRC = ["trait Shape {",
             "    fn area(&self) -> f64; // required",
             "    fn name(&self) -> String {",
             "        // provided (default)",
             "        String::from(\"shape\")",
             "    }",
             "}"]


class TraitDef(Sec):
    SID = "trait_def"

    def body(self):
        t = title("A trait: methods a type promises")
        c = rs(TRAIT_SRC, 26, head="demo/shapes.rs (excerpt)")
        req = chip("required: no body", RED, 22)
        prov = chip("provided: a default", GREEN, 22)
        nodata = chip("no fields, no data: only behaviour", BLUE, 22)
        side = VGroup(req, prov, nodata).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(VGroup(c, side).arrange(RIGHT, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1])
        self.L(1, Create(b))
        self.L(2, FadeIn(req, shift=LEFT * 0.2))
        self.L(3, swap(b, hl(VGroup(*c.lines[2:6]), GREEN)), FadeIn(prov, shift=LEFT * 0.2))
        self.L(4, FadeOut(b), FadeIn(nodata, shift=LEFT * 0.2))


# ---------------------------------------------------------------- impls
IMPL_SRC = ["struct Circle { r: f64 }",
            "struct Rect { w: f64, h: f64 }",
            " ",
            "impl Shape for Circle {",
            "    fn area(&self) -> f64 { PI * self.r * self.r }",
            "    fn name(&self) -> String { format!(\"circle r={}\", self.r) }",
            "}",
            " ",
            "impl Shape for Rect {",
            "    fn area(&self) -> f64 { self.w * self.h }",
            "}   // keeps the default name()"]


class Impls(Sec):
    SID = "impls"

    def body(self):
        t = title("impl Shape for ...")
        c = rs(IMPL_SRC, 21, head="demo/shapes.rs (excerpt, condensed)")
        cmp_ = VGroup(
            code(["struct Circle : ShapeBase { ... };   // C++: in the class"], 18, head="C++"),
            code(["impl Shape for Circle { ... }        // Rust: a separate block"], 18, head="Rust", language="rust"),
        ).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        fit(VGroup(c, cmp_).arrange(DOWN, buff=0.3))
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[3:7]), GREEN)))
        self.L(2, swap(b, hl(VGroup(*c.lines[8:11]), PURPLE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[0:2]), YELLOW)))
        self.L(4, FadeOut(b), FadeIn(cmp_, shift=UP * 0.2))


# ---------------------------------------------------------------- generic fn
GEN_SRC = ["// static dispatch: one copy of this function per T",
           "fn describe<T: Shape>(s: &T) -> String {",
           "    format!(\"{} has area {:.2}\", s.name(), s.area())",
           "}",
           " ",
           "println!(\"{}\", describe(&c));   // c: Circle",
           "println!(\"{}\", describe(&r));   // r: Rect"]
GEN_OUT = ["$ ./shapes        # first 2 lines",
           "circle r=1 has area 3.14",
           "shape has area 6.00"]


class GenericFn(Sec):
    SID = "generic_fn"

    def body(self):
        t = title("A generic function with a trait bound")
        c = rs(GEN_SRC, 21, head="demo/shapes.rs (excerpt)")
        tm = term(GEN_OUT, 21, head=ENV)
        note = chip("resolved at compile time", PURPLE, 22)
        fit(VGroup(c, VGroup(tm, note).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        b = hl(c.lines[1])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Indicate(c.lines[1], color=PURPLE))
        self.L(2, swap(b, hl(c.lines[2], GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:7]), YELLOW)))
        self.L(4, FadeIn(tm), show(tm, 1, 3), FadeOut(b))
        self.L(5, FadeIn(note, shift=LEFT * 0.2))


# ---------------------------------------------------------------- bound error
BERR_SRC = ["struct Triangle { b: f64, h: f64 }   // no impl Shape",
            "fn describe<T: Shape>(s: &T) -> f64 { s.area() }",
            "...",
            "println!(\"{} {}\", describe(&t), t.b * t.h);"]
BERR_OUT = ["$ rustc --edition 2021 bound_err.rs        # shortened",
            "error[E0277]: the trait bound `Triangle: Shape` is not satisfied",
            "  --> bound_err.rs:26:32",
            "   |",
            "26 |     println!(\"{} {}\", describe(&t), t.b * t.h);",
            "   |                       -------- ^^ the trait `Shape` is not implemented for `Triangle`",
            "   |                       |",
            "   |                       required by a bound introduced by this call",
            "   |",
            "   = help: the trait `Shape` is implemented for `Circle`",
            "note: required by a bound in `describe`",
            "  --> bound_err.rs:18:16",
            "   |",
            "18 | fn describe<T: Shape>(s: &T) -> f64 {",
            "   |                ^^^^^ required by this bound in `describe`"]


class BoundErr(Sec):
    SID = "bound_err"

    def body(self):
        t = title("The bound is checked at the call")
        c = rs(BERR_SRC, 20, head="demo/bound_err.rs (excerpt, condensed)")
        tm = term(BERR_OUT, 17, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0])
        self.L(1, Create(b), Indicate(c.lines[3], color=YELLOW))
        self.L(2, FadeIn(tm), show(tm, 0, 8), swap(b, hl(tm.lines[1], RED)))
        self.L(3, show(tm, 10, 15), swap(b, hl(tm.lines[14], RED)))
        self.L(4, show(tm, 8, 10), swap(b, hl(tm.lines[9], GREEN)))
        callee = chip("signature vs caller's type: the body is never consulted", BLUE, 20)
        callee.move_to(c).align_to(c, RIGHT).shift(UP * 0.0)
        self.L(5, FadeOut(b), FadeOut(c), FadeIn(callee.move_to(c.get_center())))


# ---------------------------------------------------------------- body error
BODY_SRC = ["trait Shape {",
            "    fn area(&self) -> f64;",
            "}",
            " ",
            "fn bigger<T: Shape>(a: &T, b: &T) -> f64 {",
            "    if a.area() > b.area() {",
            "        a.perimeter()",
            "    } else {",
            "        b.area()",
            "    }",
            "}",
            " ",
            "fn main() {}"]
BODY_OUT = ["$ rustc --edition 2021 body_err.rs        # shortened",
            "error[E0599]: no method named `perimeter` found for reference `&T` in the current scope",
            " --> body_err.rs:8:11",
            "  |",
            "8 |         a.perimeter()",
            "  |           ^^^^^^^^^ method not found in `&T`"]


class BodyErr(Sec):
    SID = "body_err"

    def body(self):
        t = title("... and the body is checked against the bound")
        c = rs(BODY_SRC, 18, head="demo/body_err.rs (comment line left out)")
        tm = term(BODY_OUT, 17, head=ENV)
        cmpc = VGroup(chip("C++ concept: checks callers; body checked per instantiation", PURPLE, 19),
                      chip("Rust bound: checks callers and the body, once", GREEN, 19)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        right = VGroup(tm, cmpc).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(VGroup(c, right).arrange(RIGHT, buff=0.35, aligned_edge=UP))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[6], RED)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 6))
        nomain = hl(c.lines[12], YELLOW)
        self.L(3, Create(nomain))
        self.L(4, FadeIn(cmpc[0], shift=UP * 0.2))
        self.L(5, FadeIn(cmpc[1], shift=UP * 0.2), FadeOut(nomain))


# ---------------------------------------------------------------- extend
EXT_SRC = ["// a std trait for our type",
           "impl fmt::Display for Circle {",
           "    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {",
           "        write!(f, \"Circle(r={})\", self.r)",
           "    }",
           "}",
           "// our trait for a type we did not write",
           "impl Shape for (f64, f64) {",
           "    fn area(&self) -> f64 { self.0 * self.1 }",
           "}",
           "fn report(s: &(impl Shape + fmt::Display)) { ... }",
           "fn sum_areas<T>(xs: &[T]) -> f64 where T: Shape { ... }"]
EXT_OUT = ["$ ./extend",
           "Circle(r=2): area 12.57",
           "tuple area: 9",
           "sum: 14"]


class Extend(Sec):
    SID = "extend"

    def body(self):
        t = title("Implementing traits across types")
        c = rs(EXT_SRC, 18, head="demo/extend.rs (excerpt, condensed)")
        tm = term(EXT_OUT, 20, head=ENV)
        fit(VGroup(c, tm).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        reveal(tm, 0)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[2:6]))))
        self.L(2, swap(b, hl(VGroup(*c.lines[6:10]), GREEN)))
        self.L(3, swap(b, hl(c.lines[10], PURPLE)))
        self.L(4, swap(b, hl(c.lines[11], PURPLE)))
        self.L(5, FadeOut(b), FadeIn(tm), show(tm, 0, 4))


# ---------------------------------------------------------------- orphan rule
ORPH_OUT = ["$ rustc --edition 2021 orphan.rs        # shortened",
            "error[E0117]: only traits defined in the current crate can be",
            "implemented for types defined outside of the crate",
            " --> orphan.rs:4:1",
            "  |",
            "4 | impl fmt::Display for Vec<f64> {",
            "  | ^^^^^^^^^^^^^^^^^^^^^^--------",
            "  | |                     |",
            "  | |                     `Vec` is not defined in the current crate",
            "  | impl doesn't use only types from inside the current crate"]


class Orphan(Sec):
    SID = "orphan"

    def body(self):
        t = title("The orphan rule")
        grid = VGroup(
            box("your trait, your type", 3.9, 0.9, GREEN, size=20, sub="allowed"),
            box("std trait, your type", 3.9, 0.9, GREEN, size=20, sub="allowed: Display for Circle"),
            box("your trait, std type", 3.9, 0.9, GREEN, size=20, sub="allowed: Shape for (f64, f64)"),
            box("std trait, std type", 3.9, 0.9, RED, size=20, sub="refused: Display for Vec<f64>"),
        ).arrange_in_grid(2, 2, buff=0.2)
        tm = term(ORPH_OUT, 18, head=ENV + "  (line 2 of the error wrapped)")
        fit(VGroup(grid, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(g, shift=UP * 0.2) for g in grid[:3]], lag_ratio=0.3, run_time=1.4))
        self.L(1, FadeIn(grid[3], shift=UP * 0.2))
        self.L(2, FadeIn(tm), show(tm, 0, 10))
        why = chip("two crates could write two different impls: who wins?", YELLOW, 20)
        why.move_to(tm)
        self.L(3, FadeOut(tm), FadeIn(why))
        nt = T("struct Numbers(Vec<f64>);   // a newtype: now it is your type", 22, GREEN, mono=True)
        nt.next_to(why, DOWN, buff=0.35)
        if nt.width > 12.8:
            nt.scale_to_fit_width(12.8)
        self.L(4, FadeIn(nt, shift=UP * 0.2))


# ---------------------------------------------------------------- monomorphization
MONO_SRC = ["#[inline(never)]",
            "fn total<T: Shape>(xs: &[T]) -> f64 {",
            "    xs.iter().map(|s| s.area()).sum()",
            "}",
            "#[inline(never)]",
            "fn total_dyn(xs: &[&dyn Shape]) -> f64 { ... }",
            "",
            "total(&cs)  total(&rs)  total_dyn(&mixed)"]
MONO_OUT = ["$ rustc -O --edition 2021 -C symbol-mangling-version=v0 mono.rs -o mono",
            "$ nm -C mono | grep total",
            "0000000000008ad0 t mono::total::<mono::Rect>",
            "0000000000008af0 t mono::total::<mono::Circle>",
            "0000000000008b30 t mono::total_dyn"]


class Mono(Sec):
    SID = "mono"

    def body(self):
        t = title("Monomorphization: one copy per type")
        gen = box("total<T: Shape>", 3.8, 0.9, PURPLE, size=24, sub="source: written once")
        cpies = VGroup(box("total::<Circle>", 3.4, 0.8, BLUE, size=21),
                       box("total::<Rect>", 3.4, 0.8, BLUE, size=21)).arrange(RIGHT, buff=0.6)
        diag = VGroup(gen, cpies).arrange(DOWN, buff=0.7)
        c = rs(MONO_SRC, 18, head="demo/mono.rs (excerpt, condensed)")
        top = VGroup(c, diag).arrange(RIGHT, buff=0.5)
        tm = term(MONO_OUT, 18, head=ENV)
        fit(VGroup(top, tm).arrange(DOWN, buff=0.3))
        arrs = VGroup(*[arrow(gen, x, how="down", color=PURPLE) for x in cpies])
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(gen, shift=UP * 0.2))
        self.L(1, LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.3, run_time=1.0),
               LaggedStart(*[FadeIn(x) for x in cpies], lag_ratio=0.3, run_time=1.0))
        self.L(2, FadeIn(c, shift=UP * 0.2))
        self.L(3, FadeIn(tm), show(tm, 0, 1))
        b = hl(VGroup(*tm.lines[2:4]), GREEN)
        self.L(4, show(tm, 1, 5), Create(b))
        size = chip("faster calls, bigger binary", YELLOW, 20).next_to(cpies, DOWN, buff=0.15)
        self.L(5, swap(b, hl(tm.lines[4], YELLOW)), FadeIn(size))
        self.L(6, FadeOut(b), Indicate(cpies, color=BLUE))


# ---------------------------------------------------------------- dyn intro
DYN_SRC = ["let all: Vec<Box<dyn Shape>> =",
           "    vec![Box::new(c), Box::new(r), Box::new(Circle { r: 0.5 })];",
           "let total: f64 = all.iter().map(|s| s.area()).sum();",
           " ",
           "// dynamic dispatch: one copy; the call goes through a vtable",
           "fn describe_dyn(s: &dyn Shape) -> String { ... }"]
DYN_OUT = ["$ ./shapes        # line 4",
           "3 shapes, total area 9.93"]


class DynIntro(Sec):
    SID = "dyn_intro"

    def body(self):
        t = title("dyn Shape: decided at run time")
        vec = VGroup(*[Rectangle(width=1.9, height=0.7, color=BLUE, fill_color=PANEL, fill_opacity=1)
                       for _ in range(3)]).arrange(RIGHT, buff=0)
        vlab = T("Vec<Box<dyn Shape>>", 20, DIM, mono=True).next_to(vec, UP, buff=0.12)
        objs = VGroup(box("Circle r=1", 2.1, 0.7, GREEN, size=18), box("Rect 2x3", 2.1, 0.7, PURPLE, size=18),
                      box("Circle r=0.5", 2.1, 0.7, GREEN, size=18)).arrange(RIGHT, buff=0.25)
        diag = VGroup(VGroup(vlab, vec), objs).arrange(DOWN, buff=0.8)
        heap = T("heap", 16, DIM).next_to(objs, RIGHT, buff=0.2)
        c = rs(DYN_SRC, 18, head="demo/shapes.rs (excerpt, condensed)")
        tm = term(DYN_OUT, 20, head=ENV)
        fit(VGroup(VGroup(VGroup(diag, heap), tm).arrange(RIGHT, buff=0.6), c).arrange(DOWN, buff=0.35))
        ptrs = VGroup(*[arrow(vec[k], objs[k], how="down", color=BLUE) for k in range(3)])
        reveal(c, 0)
        reveal(tm, 0)
        self.add(t)
        one = T("one element type only", 22, RED).move_to(tm)
        self.L(0, FadeIn(vlab), FadeIn(vec), FadeIn(one))
        self.L(1, FadeOut(one), LaggedStart(*[GrowArrow(a) for a in ptrs], lag_ratio=0.3, run_time=1.0),
               [FadeIn(objs), FadeIn(heap)])
        self.L(2, Indicate(vlab, color=YELLOW))
        self.L(3, FadeIn(c), show(c, 0, 3))
        self.L(4, FadeIn(tm), show(tm, 0, 2))
        self.L(5, show(c, 4, 6), Create(hl(c.lines[5], YELLOW)))


# ---------------------------------------------------------------- fat pointer
SIZE_OUT = ["$ ./shapes        # last 3 lines",
            "size_of &Circle        = 8",
            "size_of &dyn Shape     = 16",
            "size_of Box<dyn Shape> = 16"]


class FatPtr(Sec):
    SID = "fat_ptr"

    def body(self):
        t = title("A fat pointer: data + vtable")
        tm = term(SIZE_OUT, 22, head=ENV)
        thin = VGroup(T("&Circle", 20, DIM, mono=True),
                      box("data ptr", 2.2, 0.7, BLUE, size=20)).arrange(DOWN, buff=0.1)
        fat_cells = VGroup(box("data ptr", 2.2, 0.7, BLUE, size=20), box("vtable ptr", 2.2, 0.7, YELLOW, size=20)).arrange(RIGHT, buff=0)
        fat = VGroup(T("&dyn Shape", 20, DIM, mono=True), fat_cells).arrange(DOWN, buff=0.1)
        ptrs = VGroup(thin, fat).arrange(RIGHT, buff=1.0, aligned_edge=DOWN)
        circ = box("Circle { r: 1.0 }", 2.8, 0.8, GREEN, size=20, sub="8 bytes, no hidden field")
        vt = box("vtable for (Circle, Shape)", 3.6, 0.8, YELLOW, size=19, sub="built by the compiler")
        targets = VGroup(circ, vt).arrange(RIGHT, buff=0.8)
        diag = VGroup(ptrs, targets).arrange(DOWN, buff=0.9)
        fit(VGroup(tm, diag).arrange(RIGHT, buff=0.6))
        a1 = arrow(fat_cells[0], circ, how="down", color=BLUE)
        a2 = arrow(fat_cells[1], vt, how="down", color=YELLOW)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 2), FadeIn(thin))
        self.L(2, show(tm, 2, 4), FadeIn(fat))
        self.L(3, GrowArrow(a1), FadeIn(circ))
        self.L(4, GrowArrow(a2), FadeIn(vt))
        self.L(5, Indicate(circ, color=GREEN))


# ---------------------------------------------------------------- the vtable
VT_OUT = ["as_dyn:",
          "\tmov\trax, rdi",
          "\tlea\trdx, [rip + .L__unnamed_1]",
          "\tret",
          " ",
          ".L__unnamed_1:",
          "\t.quad\t_ZN4core3ptr37drop_in_place$LT$dispatch..Circle$GT$17h6f742bd010cddb24E",
          "\t.asciz\t\"\\b\\000\\000\\000\\000\\000\\000\\000\\b\\000\\000\\000\\000\\000\\000\"",
          "\t.quad\tarea_static"]


class Vtable(Sec):
    SID = "vtable"

    def body(self):
        t = title("The vtable, in the assembly")
        tm = term([ln.replace("\t", "    ") for ln in VT_OUT], 18,
                  head="dispatch.s  (rustc 1.75 -O --emit asm, Intel syntax; # shortened)")
        rows = VGroup()
        for off, name, col in (("+0", "drop_in_place::<Circle>", RED), ("+8", "size = 8", BLUE),
                               ("+16", "align = 8", BLUE), ("+24", "area", GREEN)):
            bx = box(name, 4.2, 0.6, col, size=19)
            rows.add(VGroup(bx, T(off, 20, DIM, mono=True)))
        rows.arrange(DOWN, buff=0.08)
        for r in rows:
            r[1].next_to(r[0], LEFT, buff=0.2)
        vlab = T("vtable for (Circle, Shape)", 20, YELLOW).next_to(rows, UP, buff=0.15)
        diag = VGroup(vlab, rows)
        fit(VGroup(tm, diag).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 4))
        b = hl(tm.lines[0])
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*tm.lines[1:3]), YELLOW)))
        self.L(3, show(tm, 5, 7), swap(b, hl(tm.lines[6], RED)), FadeIn(vlab), FadeIn(rows[0]))
        self.L(4, show(tm, 7, 8), swap(b, hl(tm.lines[7], BLUE)), FadeIn(rows[1]), FadeIn(rows[2]))
        self.L(5, show(tm, 8, 9), swap(b, hl(tm.lines[8], GREEN)), FadeIn(rows[3]))
        warn = chip("implementation detail of rustc 1.75, not a language promise", DIM, 18)
        warn.next_to(rows, LEFT, buff=0.4)
        if warn.get_left()[0] < -6.9:
            warn.scale_to_fit_width(rows.get_left()[0] + 6.9 - 0.4).next_to(rows, LEFT, buff=0.4)
        self.L(6, FadeOut(b), FadeIn(warn))


# ---------------------------------------------------------------- asm compare
ST_SRC = ["#[no_mangle]",
          "pub fn area_static(c: &Circle) -> f64 {",
          "    c.area()",
          "}"]
DY_SRC = ["#[no_mangle]",
          "pub fn area_dyn(s: &dyn Shape) -> f64 {",
          "    s.area()",
          "}"]
ST_ASM = ["area_static:",
          "    movsd   xmm1, qword ptr [rdi]",
          "    movsd   xmm0, qword ptr [rip + .LCPI1_0]",
          "    mulsd   xmm0, xmm1",
          "    mulsd   xmm0, xmm1",
          "    ret"]
DY_ASM = ["area_dyn:",
          "    jmp     qword ptr [rsi + 24]"]


class Asm(Sec):
    SID = "asm"

    def body(self):
        t = title("Static call vs vtable call (-O)")
        ls = rs(ST_SRC, 19, head="demo/dispatch.rs")
        la = code(ST_ASM, 19, head="dispatch.s (tabs as spaces)", language="nasm")
        rsrc = rs(DY_SRC, 19, head="demo/dispatch.rs")
        ra = code(DY_ASM, 19, head="dispatch.s (tabs as spaces)", language="nasm")
        left = VGroup(ls, la).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        regs = chip("rdi = data ptr   rsi = vtable ptr", YELLOW, 19)
        noinl = chip("unknown target: no inlining", RED, 19)
        merged = chip("vtable's area entry = area_static (merged)", GREEN, 19)
        right = VGroup(rsrc, ra, regs, noinl, merged).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.5, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(ls), FadeIn(rsrc))
        b = hl(VGroup(*la.lines[1:5]), GREEN)
        self.L(1, FadeIn(la, shift=UP * 0.2), Create(b))
        self.L(2, FadeIn(ra, shift=UP * 0.2), FadeIn(regs))
        b2 = hl(ra.lines[1], YELLOW)
        self.L(3, Create(b2))
        self.L(4, FadeIn(noinl, shift=UP * 0.2))
        self.L(5, FadeIn(merged, shift=UP * 0.2), Indicate(la.lines[0], color=GREEN))


# ---------------------------------------------------------------- object safety
OS_SRC = ["trait Shape {",
          "    fn area(&self) -> f64;",
          "    fn scaled(&self, k: f64) -> Self;",
          "}",
          "let s: &dyn Shape = &c;"]
OS_OUT = ["$ rustc --edition 2021 objsafe.rs 2>&1 | head -18        # shortened",
          "error[E0038]: the trait `Shape` cannot be made into an object",
          "  --> objsafe.rs:20:12",
          "   |",
          "20 |     let s: &dyn Shape = &c;",
          "   |            ^^^^^^^^^^ `Shape` cannot be made into an object",
          "...",
          "4  |     fn scaled(&self, k: f64) -> Self;",
          "   |                                 ^^^^ ...because method `scaled` references the `Self` type in its return type"]
FIX_SRC = ["fn scaled(&self, k: f64) -> Self",
           "where",
           "    Self: Sized;"]
FIX_OUT = ["$ ./fixsafe",
           "area 12.566"]


class ObjSafe(Sec):
    SID = "objsafe"

    def body(self):
        t = title("Not every trait can be dyn")
        c = rs(OS_SRC, 19, head="demo/objsafe.rs (excerpt, condensed)")
        tm = term(OS_OUT, 16, head=ENV)
        fix = rs(FIX_SRC, 19, head="demo/fixsafe.rs (excerpt)")
        fo = term(FIX_OUT, 19, head=ENV)
        why = box("size of the returned Self?", 4.2, 0.9, RED, size=20, sub="unknown behind a dyn pointer")
        gen = chip("generic methods: one entry per type? no", PURPLE, 18)
        top = VGroup(c, VGroup(why, gen).arrange(DOWN, buff=0.2)).arrange(RIGHT, buff=0.4)
        bottom = VGroup(fix, fo).arrange(RIGHT, buff=0.4)
        g = fit(VGroup(top, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        name = chip("newer docs: \"dyn compatibility\"  ·  rustc 1.75: \"object safety\"", DIM, 18)
        low = VGroup(bottom, name).arrange(DOWN, buff=0.2)
        low.scale(min(1.0, 13 / low.width, tm.height / low.height))
        low.align_to(tm, UP).set_x(0)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2], RED)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 6))
        self.L(3, show(tm, 6, 9))
        self.L(4, FadeIn(why, shift=LEFT * 0.2))
        self.L(5, FadeIn(gen, shift=LEFT * 0.2))
        self.L(6, FadeOut(tm), FadeIn(bottom, shift=UP * 0.2), swap(b, hl(VGroup(*fix.lines[1:3]), GREEN)))
        self.L(7, FadeIn(name, shift=UP * 0.2))
        del g


# ---------------------------------------------------------------- benchmark
BENCH_OUT = ["$ ./bench",
             "round 0: static  7.969 ms  &dyn 15.409 ms  Box<dyn> 19.614 ms  same sum: true",
             "round 1: static  4.945 ms  &dyn 15.222 ms  Box<dyn> 28.999 ms  same sum: true",
             "round 2: static  7.297 ms  &dyn 18.294 ms  Box<dyn> 20.064 ms  same sum: true",
             "round 3: static  4.883 ms  &dyn 14.497 ms  Box<dyn> 19.858 ms  same sum: true",
             "round 4: static  4.744 ms  &dyn 16.302 ms  Box<dyn> 31.568 ms  same sum: true"]
BENCH_SRC = ["fn total<T: Shape>(xs: &[T]) -> f64          // plain circles",
             "fn total_dyn(xs: &[&dyn Shape]) -> f64       // same circles",
             "fn total_box(xs: &[Box<dyn Shape>]) -> f64   // 1M boxes"]


class Bench(Sec):
    SID = "bench"

    def body(self):
        t = title("What a vtable call costs")
        c = rs(BENCH_SRC, 19, head="demo/bench.rs (signatures), N = 1,000,000 circles")
        tm = term(BENCH_OUT, 17, head="bash  (measured on a small VPS, rustc 1.75 -O)")
        vals = (("generic", 4.883, GREEN), ("&dyn", 14.497, YELLOW), ("Box<dyn>", 19.858, RED))
        bars = VGroup()
        for name, v, col in vals:
            r = Rectangle(width=v * 0.33, height=0.45, color=col, fill_color=col, fill_opacity=0.5)
            lab = T(name, 18, FG, mono=True)
            val = T(f"{v} ms", 18, col, mono=True)
            row = VGroup(lab, r, val).arrange(RIGHT, buff=0.2)
            bars.add(row)
        bars.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        for row in bars:
            row[1].align_to(bars[0][1], LEFT)
            row[2].next_to(row[1], RIGHT, buff=0.2)
        blab = T("round 3", 16, DIM).next_to(bars, UP, buff=0.1).align_to(bars, LEFT)
        why = chip("the loss: no inlining across the call", YELLOW, 19)
        small = chip("real work per call: the gap shrinks", BLUE, 19)
        chart = VGroup(VGroup(blab, bars), VGroup(why, small).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(RIGHT, buff=0.5)
        fit(VGroup(c, tm, chart).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], GREEN)
        self.L(1, Create(b), swap(b, hl(VGroup(*c.lines[0:3]), YELLOW)))
        self.L(2, FadeOut(b), FadeIn(tm), show(tm, 0, 6), FadeIn(blab), FadeIn(bars[0]))
        self.L(3, FadeIn(bars[1]))
        self.L(4, FadeIn(bars[2]))
        self.L(5, FadeIn(why, shift=LEFT * 0.2))
        self.L(6, FadeIn(small, shift=UP * 0.2))


# ---------------------------------------------------------------- C++ compare
CPP_SRC = ["template <typename T>",
           "concept Shape = requires(const T& s) {",
           "    { s.area() } -> std::convertible_to<double>;",
           "};",
           "template <Shape T>",
           "double describe(const T& s) { return s.area(); }",
           " ",
           "struct ShapeBase {",
           "    virtual ~ShapeBase() = default;",
           "    virtual double area() const = 0;",
           "};",
           "struct VCircle : ShapeBase { ... };"]
CPP_OUT = ["$ ./compare        # last line",
           "sizeof(Circle)=8 sizeof(VCircle)=16"]


class CppCompare(Sec):
    SID = "cpp_compare"

    def body(self):
        t = title("The same two styles in C++")
        c = code(CPP_SRC, 18, head="demo/compare.cpp (excerpt, condensed)")
        tm = term(CPP_OUT, 19, head="bash  (small VPS: Ubuntu 24.04, g++ 13.3)")
        two = VGroup(chip("C++: concept + base class", PURPLE, 19), chip("Rust: one trait", GREEN, 19)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        cobj = VGroup(T("C++ VCircle", 16, DIM), VGroup(box("vptr", 1.3, 0.55, YELLOW, size=17), box("r", 1.3, 0.55, BLUE, size=17)).arrange(RIGHT, buff=0)).arrange(DOWN, buff=0.08)
        robj = VGroup(T("Rust Circle", 16, DIM), box("r", 1.3, 0.55, BLUE, size=17)).arrange(DOWN, buff=0.08)
        rref = VGroup(T("&dyn Shape", 16, DIM), VGroup(box("data", 1.3, 0.55, BLUE, size=17), box("vtable", 1.3, 0.55, YELLOW, size=17)).arrange(RIGHT, buff=0)).arrange(DOWN, buff=0.08)
        objs = VGroup(cobj, VGroup(robj, rref).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(tm, two, objs).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(VGroup(c, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:6]), PURPLE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[7:12]), YELLOW)))
        self.L(3, FadeOut(b), FadeIn(two, shift=UP * 0.2))
        self.L(4, FadeIn(tm), show(tm, 0, 2), FadeIn(cobj))
        self.L(5, FadeIn(robj), FadeIn(rref))


# ---------------------------------------------------------------- choosing
class Choosing(Sec):
    SID = "choosing"

    def body(self):
        t = title("Which one to use")
        g = VGroup(T("generics  <T: Trait>", 28, PURPLE, weight="BOLD"),
                   T("+ checked at compile time\n+ calls inlined\n+ no run-time cost", 22, GREEN),
                   T("- bigger binary\n- longer compile\n- one type per instance", 22, RED)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        d = VGroup(T("dyn Trait", 28, YELLOW, weight="BOLD"),
                   T("mixed collections\nplugin interfaces\nsmaller binaries", 22, FG)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        cols = VGroup(g, d).arrange(RIGHT, buff=1.8, aligned_edge=UP)
        std = VGroup(chip("std: iterator adaptors = generic", PURPLE, 19),
                     chip("std: Box<dyn Error> = dynamic", YELLOW, 19)).arrange(RIGHT, buff=0.3)
        tip = T("start generic; switching to dyn later keeps the same trait", 22, BLUE)
        fit(VGroup(cols, std, tip).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.5)
        self.L(1, FadeIn(g[0]), FadeIn(g[1], shift=UP * 0.2))
        self.L(2, FadeIn(g[2], shift=UP * 0.2))
        self.L(3, FadeIn(d, shift=UP * 0.2))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in std], lag_ratio=0.4, run_time=1.2))
        self.L(5, FadeIn(tip, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [
            ("trait = required + provided methods; impl is a separate block", GREEN),
            ("orphan rule: the trait or the type must be yours", BLUE),
            ("bounds checked at the call and in the body; one copy per type", PURPLE),
            ("dyn = fat pointer: data + vtable (drop, size, align, methods)", YELLOW),
            ("dyn call = one indirect jump; 2-3x slower here for a tiny method", RED),
            ("returns Self or generic method: add where Self: Sized", BLUE),
        ]
        rows = VGroup(*[T("·  " + s, 22, c) for s, c in items]).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(rows)
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(rows[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(rows[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(rows[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(rows[3], shift=RIGHT * 0.2))
        self.L(5, FadeIn(rows[4], shift=RIGHT * 0.2))
        self.L(6, FadeIn(rows[5], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- next
class Next(Sec):
    SID = "next"

    def body(self):
        kick = T("NEXT IN THE RUST TRACK  ·  RUST 06", 20, BLUE, weight="BOLD")
        big = T("Smart pointers", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        ch = VGroup(*[chip(s, c, 22) for s, c in (("Box", DIM), ("Rc / Arc", GREEN), ("RefCell", PURPLE))]).arrange(RIGHT, buff=0.3)
        tree = T("a tree with parent links through Weak", 24, YELLOW)
        page = T("code, commands and real output: on the course page", 22, GREEN)
        fit(VGroup(card, ch, tree, page).arrange(DOWN, buff=0.5), top=3.2)
        self.L(0, FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ch], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(tree, shift=UP * 0.2))
        self.L(3, FadeIn(page, shift=UP * 0.2))
        self.L(4, 0.3)
