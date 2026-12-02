"""cpp12 scenes. Terminal text is copied from real runs of demo/run.sh (WSL Ubuntu 24.04,
g++ 13.3, clang 18.1.3, gdb 15.1, pahole, x86-64). Tabs became spaces; shortened or
re-wrapped output says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, CurvedArrow, Create, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
)

ENV = "bash  (WSL Ubuntu 24.04, g++ 13.3)"
TOP, BOT = 2.7, -2.5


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


def stack(rows, w=3.0, h=0.5, size=18, offs=True, side=LEFT, osize=16):
    """Memory as a column of cells: rows = [(text, color, offset_label)].
    Returns VGroup(cells..., offsets) with .cells = list of cell groups."""
    cells_ = VGroup()
    for txt, col, _ in rows:
        r = Rectangle(width=w, height=h, color=col, fill_color=PANEL, fill_opacity=1, stroke_width=2.5)
        t = T(txt, size, col if col != DIM else FG, mono=True)
        if t.width > w - 0.15:
            t.scale_to_fit_width(w - 0.15)
        cells_.add(VGroup(r, t.move_to(r)))
    cells_.arrange(DOWN, buff=0)
    g = VGroup(cells_)
    if offs:
        ol = VGroup(*[T(o, osize, DIM, mono=True).next_to(c, side, buff=0.12) for c, (_, _, o) in zip(cells_, rows)])
        g.add(ol)
    g.cells = list(cells_)
    return g


def harrow(a, b, color=YELLOW, **kw):
    """Arrow from the right edge of a to the left edge of b."""
    return Arrow(a.get_right(), b.get_left(), buff=0.08, color=color, stroke_width=4,
                 max_tip_length_to_length_ratio=0.12, **kw)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  12", 20, BLUE, weight="BOLD")
        big = T("Virtual functions under the hood", 54, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        prev = VGroup(chip("cpp11: object layout", DIM, 20), chip("+ virtual", GREEN, 20)).arrange(RIGHT, buff=0.3)
        prev.next_to(bar, DOWN, buff=0.4)
        self.L(1, FadeIn(prev, shift=UP * 0.2))
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("vptr", "vtable", "a virtual call, instruction by instruction")])
        t1.arrange(RIGHT, buff=0.25).next_to(prev, DOWN, buff=0.3)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.5))
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("the cost", "devirtualization", "final")])
        t2.arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.25)
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.2))
        env = T("WSL Ubuntu 24.04  ·  g++ 13.3  ·  gdb 15.1  ·  x86-64  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
DESCRIBE = ["void describe(const Shape& s) {",
            "    std::printf(\"%-6s id=%d area=%.2f\\n\",",
            "                s.name(), s.id, s.area());",
            "}"]


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("One call site, many functions")
        c = code(DESCRIBE, 22, head="demo/shapes.cpp").move_to([0, 1.6, 0])
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2], YELLOW, buff=0.03)
        self.L(1, Create(b))
        q = VGroup(chip("Circle?", GREEN, 22), chip("Square?", BLUE, 22),
                   chip("a class not written yet?", DIM, 22)).arrange(RIGHT, buff=0.35).move_to([0, -0.1, 0])
        self.L(2, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in q], lag_ratio=0.3, run_time=1.2))
        rt = chip("decided at run time, from the object itself", YELLOW, 22).move_to([0, -1.0, 0])
        self.L(3, FadeIn(rt, shift=UP * 0.2))
        std = T("the standard: call the final overrider.  how: up to the implementation", 20, DIM).move_to([0, -1.75, 0])
        self.L(4, FadeIn(std, shift=UP * 0.2))
        abi = VGroup(chip("Itanium C++ ABI (g++, clang on Linux)", PURPLE, 20),
                     chip("a pointer in each object", GREEN, 20),
                     chip("a table per class", GREEN, 20)).arrange(RIGHT, buff=0.25)
        if abi.width > 13.2:
            abi.scale_to_fit_width(13.2)
        abi.move_to([0, -1.75, 0])
        self.L(5, FadeOut(std), FadeIn(abi, shift=UP * 0.2))


# ---------------------------------------------------------------- hierarchy
SH_A = ["struct Shape {",
        "    int id;",
        "    virtual ~Shape() = default;",
        "    virtual double area() const = 0;",
        "    virtual const char* name() const",
        "        { return \"shape\"; }",
        "};",
        "struct Circle : Shape {",
        "    double r;",
        "    double area() const override",
        "        { return 3.14159 * r * r; }",
        "    const char* name() const override",
        "        { return \"circle\"; }",
        "};"]
SH_B = ["struct Square : Shape {",
        "    double s;",
        "    double area() const override",
        "        { return s * s; }",
        "};      // name() not overridden",
        "struct Disk final : Shape {",
        "    double r;",
        "    double area() const override",
        "        { return 3.14159 * r * r; }",
        "};      // final: no subclasses"]


class Hierarchy(Sec):
    SID = "hierarchy"

    def body(self):
        t = title("The running example")
        a = code(SH_A, 20, head="demo/shapes.h (constructors omitted)")
        fit(a, top=2.6)
        a.to_edge(LEFT, buff=0.35)
        bb = code(SH_B, 20, head="demo/shapes.h (constructors omitted)")
        bb.move_to(a, aligned_edge=UP).to_edge(LEFT, buff=0.35)
        dc = code(DESCRIBE, 18, head="demo/shapes.cpp")
        dc.move_to(a, aligned_edge=UP).to_edge(LEFT, buff=0.35)
        # class tree on the right
        sh = box("Shape", 2.0, 0.7, PURPLE, size=22, sub="abstract")
        kids = VGroup(box("Circle", 1.5, 0.7, GREEN, size=20), box("Square", 1.5, 0.7, BLUE, size=20),
                      box("Disk", 1.5, 0.7, RED, size=20, sub="final", subsize=14)).arrange(RIGHT, buff=0.15)
        sh.move_to([4.55, 1.7, 0])
        kids.move_to([4.55, -0.1, 0])
        arrs = [Arrow(k.get_top(), sh.get_bottom(), buff=0.08, color=DIM, stroke_width=3,
                      max_tip_length_to_length_ratio=0.12) for k in kids]
        self.add(t)
        b = hl(VGroup(*a.lines[0:7]), PURPLE, buff=0.03)
        self.L(0, FadeIn(a, shift=UP * 0.2), FadeIn(sh))
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(*a.lines[7:14]), GREEN, buff=0.03)), FadeIn(kids[0]), GrowArrow(arrs[0]))
        b2 = hl(VGroup(*bb.lines[0:5]), BLUE, buff=0.03)
        self.L(3, FadeOut(b), FadeOut(a), FadeIn(bb), Create(b2), FadeIn(kids[1]), GrowArrow(arrs[1]))
        self.L(4, Transform(b2, hl(VGroup(*bb.lines[5:10]), RED, buff=0.03)), FadeIn(kids[2]), GrowArrow(arrs[2]))
        b3 = hl(dc.lines[2], YELLOW, buff=0.03)
        note = chip("2 virtual calls", YELLOW, 20).move_to([4.55, -1.6, 0])
        self.L(5, FadeOut(b2), FadeOut(bb), FadeIn(dc), Create(b3), FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- run_shapes
RUN_SRC = ["Circle c(1, 2.0);",
           "Square q(2, 3.0);",
           "const Shape* shapes[] = {&c, &q};",
           "for (const Shape* s : shapes) describe(*s);"]
RUN_OUT = ["$ ./shapes        # first two lines",
           "circle id=1 area=12.57",
           "shape  id=2 area=9.00"]


class RunShapes(Sec):
    SID = "run_shapes"

    def body(self):
        t = title("Run it")
        c = code(RUN_SRC, 26, head="demo/shapes.cpp, main (excerpt)")
        tm = term(RUN_OUT, 26, head=ENV)
        g = VGroup(c, tm).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        fit(g, bottom=-1.4)
        g.set_x(0)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2))
        b = hl(tm.lines[1], GREEN, buff=0.03)
        n1 = T("Circle::name, Circle::area", 22, GREEN).next_to(tm, RIGHT, buff=0.4).shift(UP * 0.15)
        self.L(1, show(tm, 1, 2), Create(b), FadeIn(n1))
        b2 = hl(tm.lines[2], YELLOW, buff=0.03)
        n2 = T("Shape::name, Square::area", 22, YELLOW).next_to(n1, DOWN, buff=0.25, aligned_edge=LEFT)
        self.L(2, show(tm, 2, 3), Create(b2), FadeIn(n2))
        q = chip("one call site, two functions: how?", PURPLE, 24).move_to([0, -1.95, 0])
        self.L(3, FadeIn(q, shift=UP * 0.2))


# ---------------------------------------------------------------- sizes
SZ_SRC = ["struct Plain { int id; double area() const; };",
          "struct Virt1 { int id; virtual double area() const; };",
          "struct Virt5 { int id; virtual void a(); /* ... */ virtual void e(); };"]
SZ_OUT = ["$ ./sizes",
          "Plain     4",
          "Virt1    16",
          "Virt5    16",
          "Shape    16",
          "Circle   24",
          "Square   24",
          "offset of id in Circle: 8",
          "offset of r  in Circle: 16"]


class Sizes(Sec):
    SID = "sizes"

    def body(self):
        t = title("What does virtual cost in size?")
        c = code(SZ_SRC, 20, head="demo/sizes.cpp (bodies omitted)")
        fit(c, top=2.65)
        tm = term(SZ_OUT, 22, head=ENV)
        tm.scale_to_fit_height(c.get_bottom()[1] - 0.3 - BOT)
        tm.next_to(c, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        reveal(tm, 1)
        notes = [T("member functions: 0 bytes", 24, GREEN), T("virtual: 4 -> 16 bytes", 24, YELLOW),
                 T("5 virtual functions: still 16", 24, YELLOW), T("who takes bytes 0..7?", 26, RED, weight="BOLD")]
        ng = VGroup(*notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ng.move_to([tm.get_right()[0] + 0.8, tm.get_y(), 0], aligned_edge=LEFT)
        if ng.get_right()[0] > 6.9:
            ng.scale_to_fit_width(6.9 - tm.get_right()[0] - 0.8)
            ng.move_to([tm.get_right()[0] + 0.8, tm.get_y(), 0], aligned_edge=LEFT)
        self.add(t)
        b = hl(c.lines[0], GREEN, buff=0.02)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        self.L(1, Create(b), show(tm, 1, 2), FadeIn(notes[0]))
        self.L(2, Transform(b, hl(c.lines[1], YELLOW, buff=0.02)), show(tm, 2, 3), FadeIn(notes[1]))
        self.L(3, Transform(b, hl(c.lines[2], YELLOW, buff=0.02)), show(tm, 3, 4), FadeIn(notes[2]))
        self.L(4, FadeOut(b), show(tm, 4, 7))
        bb = hl(VGroup(*tm.lines[7:9]), RED, buff=0.02)
        self.L(5, show(tm, 7, 9), Create(bb), FadeIn(notes[3]))


# ---------------------------------------------------------------- layout
OBJ_ROWS = [("vptr", PURPLE, "0"), ("id = 1", BLUE, "8"), ("padding", DIM, "12"), ("r = 2.0", GREEN, "16")]
PAHOLE = ["struct Shape {",
          "    int ()(void) * *  _vptr.Shape;  /*  0  8 */",
          "    int               id;           /*  8  4 */",
          "    /* size: 16, cachelines: 1, members: 2 */",
          "    /* padding: 4 */",
          "};"]


class Layout(Sec):
    SID = "layout"

    def body(self):
        t = title("The hidden pointer: vptr")
        obj = stack(OBJ_ROWS, w=2.6, h=0.62, size=22, osize=18)
        obj[1].shift(LEFT * 0.08)
        obj.move_to([-5.0, 0.85, 0])
        cap = T("Circle c  (24 bytes)", 20, DIM).next_to(obj, UP, buff=0.15)
        for cl in obj.cells[1:]:
            cl.set_opacity(0)
        for o in obj[1][1:]:
            o.set_opacity(0)
        pa = term(PAHOLE, 22, head="pahole -C Shape ./shapes_g   (shortened, spaces reduced)")
        if pa.width > 9.2:
            pa.scale_to_fit_width(9.2)
        pa.move_to([2.15, 1.0, 0])
        self.add(t)
        self.L(0, FadeIn(cap), FadeIn(VGroup(obj.cells[0], obj[1][0])), Indicate(obj.cells[0], color=PURPLE))
        sz = T("8 bytes at offset 0", 20, PURPLE).next_to(obj, DOWN, buff=0.25)
        self.L(1, Indicate(obj[1][0], color=PURPLE, scale_factor=1.6), FadeIn(sz))
        self.L(2, [FadeOut(sz), *[c_.animate.set_opacity(1) for c_ in obj.cells[1:]],
                   *[o.animate.set_opacity(1) for o in obj[1][1:]]])
        self.L(3, FadeIn(pa, shift=LEFT * 0.2), Create(hl(pa.lines[1], PURPLE, buff=0.02)))
        br = hl(VGroup(*obj.cells[0:3]), YELLOW, buff=0.05)
        bl = T("Shape part: shares the vptr", 18, YELLOW).next_to(obj, DOWN, buff=0.2)
        self.L(4, Create(br), FadeIn(bl))
        cost = chip("cost per object: one pointer (+ padding)   ·   Plain 4 -> Virt1 16", RED, 20)
        cost.move_to([0, -2.1, 0])
        self.L(5, FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- vtable
VT_ROWS = [("offset to top = 0", DIM, "+0"), ("typeinfo for Circle", DIM, "+8"),
           ("Circle::~Circle  (D1)", YELLOW, "+16"), ("Circle::~Circle  (D0)", YELLOW, "+24"),
           ("Circle::area", GREEN, "+32"), ("Circle::name", GREEN, "+40")]
SMALL_OBJ = [("vptr", PURPLE, "0"), ("id", BLUE, "8"), ("r", GREEN, "16")]


class Vtable(Sec):
    SID = "vtable"

    def body(self):
        t = title("The virtual table")
        o1 = stack(SMALL_OBJ, w=2.2, h=0.48, size=18, osize=15)
        o1.move_to([-4.8, 1.55, 0])
        c1 = T("Circle c", 18, DIM).next_to(o1, UP, buff=0.1)
        vt = stack(VT_ROWS, w=4.4, h=0.55, size=18, side=RIGHT, osize=16)
        vt.move_to([1.9, 0.55, 0])
        vh = T("vtable for Circle  (one per class)", 18, DIM).next_to(vt, UP, buff=0.12)
        a1 = harrow(o1.cells[0], vt.cells[2], PURPLE)
        self.add(t)
        self.L(0, [FadeIn(c1), FadeIn(o1), FadeIn(vh), FadeIn(vt)], GrowArrow(a1))
        n1 = chip("one per class, not per object", BLUE, 18).move_to([1.9, -2.15, 0])
        self.L(1, FadeIn(n1, shift=UP * 0.2))
        b = hl(VGroup(*vt.cells[0:2]), BLUE, buff=0.04)
        n2 = T("for dynamic_cast\nand typeid", 16, BLUE).next_to(vt[1][1], RIGHT, buff=0.2).shift(UP * 0.25)
        self.L(2, Create(b), FadeIn(n2))
        self.L(3, Transform(b, hl(VGroup(*vt.cells[2:6]), GREEN, buff=0.04)), FadeOut(n2))
        ap = T("address point\n= vtable + 16", 18, PURPLE).next_to(o1, DOWN, buff=0.2).align_to(o1, LEFT)
        self.L(4, FadeOut(b), Indicate(vt.cells[2], color=PURPLE), FadeIn(ap))
        o2 = stack(SMALL_OBJ, w=2.2, h=0.48, size=18, osize=15)
        o2.move_to([-4.8, -1.45, 0])
        c2 = T("Circle c2", 18, DIM).next_to(o2, UP, buff=0.1)
        a2 = Arrow(o2.cells[0].get_right(), vt.cells[2].get_left() + DOWN * 0.12, buff=0.08, color=PURPLE,
                   stroke_width=4, max_tip_length_to_length_ratio=0.12)
        self.L(5, [FadeIn(c2), FadeIn(o2)], GrowArrow(a2))


# ---------------------------------------------------------------- dump
D_SHAPE = ["Vtable for Shape",
           "Shape::_ZTV5Shape: 6 entries",
           "0     0",
           "8     (& _ZTI5Shape)",
           "16    0",
           "24    0",
           "32    __cxa_pure_virtual",
           "40    Shape::name"]
D_CIRCLE = ["Vtable for Circle",
            "Circle::_ZTV6Circle: 6 entries",
            "0     0",
            "8     (& _ZTI6Circle)",
            "16    Circle::~Circle",
            "24    Circle::~Circle",
            "32    Circle::area",
            "40    Circle::name"]
D_SQUARE = ["Vtable for Square",
            "Square::_ZTV6Square: 6 entries",
            "0     0",
            "8     (& _ZTI6Square)",
            "16    Square::~Square",
            "24    Square::~Square",
            "32    Square::area",
            "40    Shape::name"]
D_CLASS = ["$ sed -n '/^Class Circle/,/^$/p' shapes.cpp.001l.class",
           "Class Circle",
           "   size=24 align=8",
           "   base size=24 base align=8",
           "Circle (0x0x797c6da6e208) 0",
           "    vptr=((& Circle::_ZTV6Circle) + 16)",
           "Shape (0x0x797c6da743c0) 0",
           "      primary-for Circle (0x0x797c6da6e208)"]


class Dump(Sec):
    SID = "dump"

    def body(self):
        t = title("GCC prints it: -fdump-lang-class")
        cmd = term(["$ g++ -std=c++20 -O2 -fdump-lang-class -c shapes.cpp -o /dev/null",
                    "$ sed -n '/^Vtable for Shape/,/^$/p; ...' shapes.cpp.001l.class"], 18, head=ENV)
        fit(cmd, top=2.65)
        ps = [term(d, 18, head=h) for d, h in ((D_SHAPE, "(int (*)(...)) casts removed"),
                                                (D_CIRCLE, "same"), (D_SQUARE, "same"))]
        g = VGroup(*ps).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        g.scale_to_fit_width(13.2)
        g.next_to(cmd, DOWN, buff=0.3).set_x(0)
        if g.get_bottom()[1] < BOT:
            g.scale((g.get_top()[1] - BOT) / g.height).next_to(cmd, DOWN, buff=0.3).set_x(0)
        self.add(t)
        self.L(0, FadeIn(cmd, shift=UP * 0.2))
        self.L(1, FadeIn(ps[0], shift=UP * 0.2))
        b = hl(VGroup(*ps[0].lines[4:7]), RED, buff=0.02)
        self.L(2, Create(b))
        self.L(3, FadeOut(b), FadeIn(ps[1], shift=UP * 0.2))
        b2 = hl(ps[2].lines[7], YELLOW, buff=0.02)
        self.L(4, FadeIn(ps[2], shift=UP * 0.2), Create(b2))
        hs = [hl(p.lines[7], PURPLE, buff=0.02) for p in ps]
        self.L(5, FadeOut(b2), *[Create(h) for h in hs])
        cl = term(D_CLASS, 20, head="the class layout from the same dump")
        fit(cl, top=2.4)
        bc = hl(cl.lines[5], PURPLE, buff=0.02)
        self.L(6, [FadeOut(cmd), FadeOut(g), *[FadeOut(h) for h in hs]], FadeIn(cl), Create(bc))


# ---------------------------------------------------------------- dtors
NM = ["$ nm shapes_g | grep -E '_ZN6CircleD[01]Ev|_ZTV6Circle|_ZTI6Circle'",
      "000000000000161a W _ZN6CircleD0Ev",
      "00000000000015ec W _ZN6CircleD1Ev",
      "0000000000003d68 V _ZTI6Circle",
      "0000000000003cf0 V _ZTV6Circle"]


class Dtors(Sec):
    SID = "dtors"

    def body(self):
        t = title("Two destructor slots")
        slots = stack([("Circle::~Circle", YELLOW, "+16"), ("Circle::~Circle", YELLOW, "+24")],
                      w=3.4, h=0.55, size=18, side=LEFT)
        slots.move_to([-4.3, 1.6, 0])
        self.add(t)
        self.L(0, FadeIn(slots), Indicate(slots.cells[0], color=YELLOW), Indicate(slots.cells[1], color=YELLOW))
        d1 = VGroup(chip("D1", BLUE, 22), T("complete object destructor:\nbody + bases, frees nothing", 20))
        d1[1].next_to(d1[0], RIGHT, buff=0.3)
        d1.move_to([2.3, 1.95, 0])
        a1 = harrow(slots.cells[0], d1[0], BLUE)
        self.L(1, FadeIn(d1, shift=LEFT * 0.2), GrowArrow(a1))
        d0 = VGroup(chip("D0", RED, 22), T("deleting destructor:\nthe same, then operator delete", 20))
        d0[1].next_to(d0[0], RIGHT, buff=0.3)
        d0.move_to([2.3, 0.85, 0]).align_to(d1, LEFT)
        a0 = harrow(slots.cells[1], d0[0], RED)
        ex = T("delete p;   // p is a Shape*", 18, DIM, mono=True).next_to(d0, DOWN, buff=0.15).align_to(d0, LEFT)
        self.L(2, FadeIn(d0, shift=LEFT * 0.2), GrowArrow(a0), FadeIn(ex))
        nm = term(NM, 18, head=ENV)
        fit(nm, top=-0.1, bottom=-1.75)
        b = hl(VGroup(*nm.lines[1:3]), YELLOW, buff=0.02)
        self.L(3, FadeIn(nm, shift=UP * 0.2), Create(b))
        d2 = chip("D2 = base object destructor: same address as D1 here (no virtual bases)", PURPLE, 18)
        d2.move_to([0, -2.2, 0])
        self.L(4, FadeIn(d2, shift=UP * 0.2))


# ---------------------------------------------------------------- gdb
GDB_A = ["(gdb) break describe",
         "(gdb) run",
         "Breakpoint 1, describe (s=...) at shapes.cpp:12",
         "(gdb) p s",
         "$1 = (const Shape &) @0x7fffffffd4c0:",
         "  {_vptr.Shape = 0x555555557d00 <vtable for Circle+16>, id = 1}",
         "(gdb) info vtbl s",
         "vtable for 'Shape' @ 0x555555557d00 (subobject @ 0x7fffffffd4c0):",
         "[0]: 0x5555555555ec <Circle::~Circle()>",
         "[1]: 0x55555555561a <Circle::~Circle()>",
         "[2]: 0x55555555553a <Circle::area() const>",
         "[3]: 0x55555555556a <Circle::name() const>"]
GDB_B = ["(gdb) x/6ag *(void***)&s - 2",
         "0x555555557cf0 <_ZTV6Circle>:     0x0",
         "                                  0x555555557d68 <_ZTI6Circle>",
         "0x555555557d00 <_ZTV6Circle+16>:  0x5555555555ec <_ZN6CircleD2Ev>",
         "                                  0x55555555561a <_ZN6CircleD0Ev>",
         "0x555555557d10 <_ZTV6Circle+32>:  0x55555555553a <_ZNK6Circle4areaEv>",
         "                                  0x55555555556a <_ZNK6Circle4nameEv>"]
GDB_C = ["(gdb) continue",
         "Breakpoint 1, describe (s=...) at shapes.cpp:12",
         "(gdb) p s",
         "$3 = (const Shape &) @0x7fffffffd4e0:",
         "  {_vptr.Shape = 0x555555557cd0 <vtable for Square+16>, id = 2}",
         "(gdb) info vtbl s",
         "vtable for 'Shape' @ 0x555555557cd0 (subobject @ 0x7fffffffd4e0):",
         "[0]: 0x55555555564a <Square::~Square()>",
         "[1]: 0x555555555678 <Square::~Square()>",
         "[2]: 0x5555555555c8 <Square::area() const>",
         "[3]: 0x55555555548e <Shape::name() const>"]
GHEAD = "gdb 15.1 -batch, shapes_g (-O0 -g); long lines wrapped"


class Gdb(Sec):
    SID = "gdb"

    def body(self):
        t = title("The real object, in gdb")
        a = term(GDB_A, 19, head=GHEAD)
        fit(a)
        reveal(a, 0)
        b = term(GDB_B, 20, head="gdb: the raw table, from 16 bytes before the address point (2 words per line, wrapped)")
        fit(b, top=2.5)
        reveal(b, 0)
        c = term(GDB_C, 19, head=GHEAD)
        fit(c)
        reveal(c, 0)
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 3))
        h = hl(a.lines[5], PURPLE, buff=0.02)
        self.L(1, show(a, 3, 6), Create(h))
        self.L(2, show(a, 6, 12), Transform(h, hl(VGroup(*a.lines[8:12]), GREEN, buff=0.02)))
        h2 = hl(VGroup(*b.lines[1:3]), BLUE, buff=0.02)
        self.L(3, FadeOut(h), FadeOut(a), FadeIn(b), show(b, 0, 3), Create(h2))
        n = T("slot 0 is named D2: D1 and D2 share 0x...5ec", 20, YELLOW).next_to(b, DOWN, buff=0.3)
        self.L(4, show(b, 3, 7), Transform(h2, hl(b.lines[3], YELLOW, buff=0.02)), FadeIn(n))
        h3 = hl(c.lines[4], PURPLE, buff=0.02)
        self.L(5, FadeOut(h2), FadeOut(b), FadeOut(n), FadeIn(c), show(c, 0, 5), Create(h3))
        self.L(6, show(c, 5, 11), Transform(h3, hl(c.lines[10], YELLOW, buff=0.02)))


# ---------------------------------------------------------------- peek
PEEK = ["// not portable C++: a look at what this ABI does",
        "extern void* vtable_Circle[] asm(\"_ZTV6Circle\");",
        "void** vp_c = *(void***)&c;      // first 8 bytes of c",
        "std::printf(\"vptr(c) = %p = vtable for Circle + %td\\n\",",
        "            (void*)vp_c, (char*)vp_c - (char*)vtable_Circle);"]
PEEK_OUT = ["$ ./shapes        # last three lines",
            "vptr(c) = 0x5ec0edc64d18 = vtable for Circle + 16",
            "vptr(q) = 0x5ec0edc64d48 = vtable for Square + 16",
            "vptr(c2) == vptr(c): yes"]


class Peek(Sec):
    SID = "peek"

    def body(self):
        t = title("Peeking from inside the program")
        c = code(PEEK, 20, head="demo/shapes.cpp (excerpt)")
        tm = term(PEEK_OUT, 20, head=ENV)
        g = VGroup(c, tm).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(g)
        g.set_x(0)
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[2:5]), BLUE, buff=0.02)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hl(c.lines[0], RED, buff=0.02)))
        self.L(2, Transform(b, hl(c.lines[1], YELLOW, buff=0.02)))
        self.L(3, FadeOut(b), FadeIn(tm), show(tm, 1, 3))
        self.L(4, show(tm, 3, 4), Create(hl(tm.lines[3], GREEN, buff=0.02)))


# ---------------------------------------------------------------- dispatch
ASM_SHAPE = ["$ objdump -d -C --no-show-raw-insn dispatch.o   # g++ -O2",
             "0000000000000000 <call_shape(Shape const&)>:",
             "   0:  mov    (%rdi),%rax",
             "   3:  jmp    *0x10(%rax)"]
SRC_SHAPE = ["double call_shape(const Shape& s) {",
             "    return s.area();",
             "}"]


class Dispatch(Sec):
    SID = "dispatch"

    def body(self):
        t = title("A virtual call, instruction by instruction")
        src = code(SRC_SHAPE, 20, head="demo/dispatch.cpp")
        asm = term(ASM_SHAPE, 20, head=ENV)
        top = VGroup(src, asm).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(top, top=2.65, bottom=0.75)
        reveal(asm, 2)
        rdi = box("rdi", 1.2, 0.6, BLUE, size=20, sub="&s", subsize=14)
        obj = stack([("vptr", PURPLE, ""), ("id", BLUE, ""), ("r", GREEN, "")], w=1.8, h=0.45, size=18,
                    offs=False)
        vt = stack([("offset to top", DIM, ""), ("typeinfo", DIM, ""), ("~Circle D1", YELLOW, "+0x0"),
                    ("~Circle D0", YELLOW, "+0x8"), ("Circle::area", GREEN, "+0x10"), ("Circle::name", GREEN, "+0x18")],
                   w=2.7, h=0.4, size=16, osize=14, side=RIGHT)
        fn = box("Circle::area", 2.4, 0.7, GREEN, size=20, sub="the code", subsize=14)
        rdi.move_to([-6.2, -0.2, 0])
        obj.move_to([-4.0, -0.2, 0])
        vt.move_to([0.4, -0.55, 0])
        fn.move_to([5.4, -1.0, 0])
        ar1 = Arrow(rdi.get_right(), obj.cells[0].get_left(), buff=0.08, color=BLUE, stroke_width=4,
                    max_tip_length_to_length_ratio=0.15)
        ar2 = harrow(obj.cells[0], vt.cells[2], PURPLE)
        ar3 = CurvedArrow(vt.cells[2].get_left() + LEFT * 0.05, vt.cells[4].get_left() + LEFT * 0.05,
                          angle=1.6, color=YELLOW, stroke_width=4)
        ar4 = Arrow(vt[1][4].get_right(), fn.get_left(), buff=0.1, color=GREEN, stroke_width=4,
                    max_tip_length_to_length_ratio=0.12)
        rax = T("rax = vptr", 18, PURPLE, mono=True).next_to(ar2, DOWN, buff=0.08).shift(LEFT * 0.1)
        self.add(t)
        self.L(0, [FadeIn(src, shift=UP * 0.2), FadeIn(asm, shift=UP * 0.2)])
        self.L(1, [show(asm, 2, 4), FadeIn(obj), FadeIn(vt), FadeIn(fn)])
        h = hl(asm.lines[2], PURPLE, buff=0.02)
        self.L(2, [Create(h), FadeIn(rdi)], GrowArrow(ar1), [GrowArrow(ar2), FadeIn(rax)])
        self.L(3, Transform(h, hl(asm.lines[3], YELLOW, buff=0.02)), Create(ar3),
               vt.cells[4][0].animate.set_fill(YELLOW, opacity=0.25))
        tc = chip("jmp, not call: a tail call", DIM, 18)
        tc.move_to([6.9 - tc.width / 2, 0.35, 0])
        self.L(4, FadeIn(tc, shift=UP * 0.2))
        steps = chip("load vptr  ->  load slot  ->  indirect branch", GREEN, 20).move_to([0, -2.25, 0])
        self.L(5, GrowArrow(ar4), Indicate(fn, color=GREEN), FadeIn(steps, shift=UP * 0.2))
        cl = T("clang 18.1.3 -O2:\nthe same two instructions", 17, BLUE)
        cl.next_to(fn, DOWN, buff=0.2)
        self.L(6, FadeIn(cl, shift=UP * 0.2))


# ---------------------------------------------------------------- cost
class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("Where the cost really is")
        rows_ = [("2 extra loads", "vptr, then the slot: usually cheap", GREEN),
                 ("no inlining", "unknown target: no constant folding across the call", RED),
                 ("indirect branch", "the CPU must predict the target address", YELLOW)]
        g = VGroup()
        for n, d, col in rows_:
            r = VGroup(box(n, 3.2, 0.62, col, size=21), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        fit(g, top=2.55)
        g.set_x(0)
        self.add(t)
        self.L(0, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(1, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[2], shift=RIGHT * 0.2))

        def seq(s, y, label):
            cs = VGroup()
            prev = None
            for ch in s:
                col = GREEN if ch == "C" else BLUE
                r = Rectangle(width=0.55, height=0.5, color=col, fill_color=PANEL, fill_opacity=1, stroke_width=2)
                cs.add(VGroup(r, T(ch, 20, col, mono=True).move_to(r)))
            cs.arrange(RIGHT, buff=0.08)
            marks = VGroup()
            for i, ch in enumerate(s):
                miss = prev is not None and ch != prev
                marks.add(T("miss" if miss else "ok", 13, RED if miss else DIM).next_to(cs[i], DOWN, buff=0.06))
                prev = ch
            lab = T(label, 18, FG)
            row = VGroup(lab, VGroup(cs, marks)).arrange(RIGHT, buff=0.4)
            return row.move_to([0, y, 0])

        r1 = seq("CCCCCCSSSSSS", -0.55, "sorted:")
        r2 = seq("CSSCSCCSCSSC", -1.65, "mixed: ")
        r2[1].align_to(r1[1], LEFT)
        r2[0].align_to(r1[0], LEFT)
        note = T("illustration: a predictor that guesses 'same target as last time'", 15, DIM)
        note.next_to(r2, DOWN, buff=0.12)
        self.L(3, FadeIn(r1, shift=UP * 0.2))
        self.L(4, FadeIn(r2, shift=UP * 0.2), FadeIn(note))


# ---------------------------------------------------------------- bench
BENCH_SRC = ["for (auto* p : sorted) s += p->area();      // circles, then squares",
             "for (auto* p : mixed)  s += p->area();      // random order",
             "for (auto& t : tags)   s += tagged_area(t); // switch (t.kind)"]
BENCH_OUT = ["$ g++ -std=c++20 -O2 bench.cpp -o bench && ./bench",
             "virtual, types sorted           3.00 ns/call  (sum 108558696)",
             "virtual, types mixed            4.75 ns/call  (sum 108558696)",
             "switch,  types sorted           1.59 ns/call  (sum 108558696)",
             "switch,  types mixed            3.74 ns/call  (sum 108558696)"]
BENCH_VALS = [("virtual, sorted", 3.00, PURPLE), ("virtual, mixed", 4.75, RED),
              ("switch, sorted", 1.59, BLUE), ("switch, mixed", 3.74, YELLOW)]


class Bench(Sec):
    SID = "bench"

    def body(self):
        t = title("Measure it: 1M shapes x 50 passes")
        c = code(BENCH_SRC, 22, head="demo/bench.cpp (excerpt)")
        fit(c, top=2.65, bottom=0.45)
        tm = term(BENCH_OUT, 22, head=ENV)
        fit(tm, top=2.65, bottom=0.45)
        reveal(tm, 1)
        bars = VGroup()
        for lab, v, col in BENCH_VALS:
            l_ = T(lab, 20, col)
            r = Rectangle(width=v * 1.0, height=0.32, color=col, fill_color=col, fill_opacity=0.85, stroke_width=0)
            n = T(f"{v:.2f} ns", 18, FG, mono=True)
            bars.add(VGroup(l_, r, n))
        for i, b in enumerate(bars):
            y = 0.0 - 0.48 * i
            b[0].move_to([-6.8, y, 0], aligned_edge=LEFT)
            b[1].move_to([-4.4, y, 0], aligned_edge=LEFT)
            b[2].next_to(b[1], RIGHT, buff=0.12)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        h = hl(VGroup(*c.lines[0:2]), PURPLE, buff=0.02)
        self.L(1, Create(h))
        self.L(2, [FadeOut(h), FadeOut(c), FadeIn(tm)], [show(tm, 1, 3), FadeIn(bars[0]), FadeIn(bars[1])])
        sw = chip("tag + switch in a function that is not inlined", BLUE, 20).move_to([0, -2.15, 0])
        self.L(3, FadeIn(sw, shift=UP * 0.2))
        self.L(4, show(tm, 3, 5), FadeIn(bars[2], shift=RIGHT * 0.2), FadeIn(bars[3], shift=RIGHT * 0.2))
        fair = VGroup(T("virtual: follows a pointer", 20, YELLOW), T("to each heap object", 20, YELLOW),
                      T("switch: one flat array", 20, YELLOW)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        fair.move_to([3.4, -0.7, 0], aligned_edge=LEFT)
        self.L(5, FadeOut(sw), FadeIn(fair, shift=LEFT * 0.2))
        d = VGroup(T("mixed - sorted:", 20, RED), T("+1.75 ns virtual", 20, RED), T("+2.15 ns switch", 20, RED),
                   T("one run, this PC, WSL", 16, DIM)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        d.move_to(fair, aligned_edge=LEFT)
        self.L(6, FadeOut(fair), FadeIn(d, shift=LEFT * 0.2))


# ---------------------------------------------------------------- devirt
DV_SRC = ["double call_disk(const Disk& d)   { return d.area(); }  // final",
          "double call_local() { Circle c(9, 1.0); return c.area(); }",
          "double call_qualified(const Circle& c) { return c.Circle::area(); }"]
DV_ASM = [
    ["0000000000000050 <call_disk(Disk const&)>:",
     "  50:  movsd  0x10(%rdi),%xmm1",
     "  55:  movsd  0x0(%rip),%xmm0     # 3.14159",
     "  5d:  mulsd  %xmm1,%xmm0",
     "  61:  mulsd  %xmm1,%xmm0",
     "  65:  ret"],
    ["0000000000000070 <call_local()>:",
     "  70:  movsd  0x0(%rip),%xmm0     # the constant",
     "  78:  ret"],
    ["0000000000000080 <call_qualified(Circle const&)>:",
     "  80:  movsd  0x10(%rdi),%xmm1",
     "  85:  movsd  0x0(%rip),%xmm0",
     "  8d:  mulsd  %xmm1,%xmm0",
     "  91:  mulsd  %xmm1,%xmm0",
     "  95:  ret"],
]
DV_HEAD = "objdump -d -C dispatch.o, g++ -O2 (# comments mine)"


class Devirt(Sec):
    SID = "devirt"

    def body(self):
        t = title("Devirtualization: the best virtual call")
        src = code(DV_SRC, 18, head="demo/dispatch.cpp (excerpt)")
        fit(src, top=2.65)
        what = chip("virtual call  ->  direct call, or inlined", GREEN, 24).move_to([0, 0.4, 0])
        self.add(t)
        self.L(0, FadeIn(src, shift=UP * 0.2), FadeIn(what, shift=UP * 0.2))
        need = chip("needs: proof of the dynamic type", YELLOW, 24).move_to([0, -0.6, 0])
        self.L(1, FadeIn(need, shift=UP * 0.2))
        asms = []
        for lines in DV_ASM:
            a = term(lines, 24, head=DV_HEAD)
            if a.width > 8.4:
                a.scale_to_fit_width(8.4)
            avail = src.get_bottom()[1] - 0.35 - BOT
            if a.height > avail:
                a.scale_to_fit_height(avail)
            a.next_to(src, DOWN, buff=0.35).to_edge(LEFT, buff=0.4)
            asms.append(a)
        notes = [VGroup(T("Disk is final:", 24, GREEN), T("no vptr load,", 24, GREEN), T("no jump", 24, GREEN)),
                 VGroup(T("type known:", 24, GREEN), T("folds to a", 24, GREEN), T("constant (pi)", 24, GREEN)),
                 VGroup(T("c.Circle::area():", 24, GREEN), T("qualified =", 24, GREEN), T("never dispatched", 24, GREEN))]
        x0 = max(a.get_right()[0] for a in asms) + 0.35
        for n, a in zip(notes, asms):
            n.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            if n.width > 6.95 - x0:
                n.scale_to_fit_width(6.95 - x0)
            n.move_to([x0, a.get_y(), 0], aligned_edge=LEFT)
        h = hl(src.lines[0], GREEN, buff=0.02)
        self.L(2, [FadeOut(what), FadeOut(need)], [FadeIn(asms[0]), Create(h), FadeIn(notes[0])])
        self.L(3, [FadeOut(asms[0]), FadeOut(notes[0]), FadeIn(asms[1]), FadeIn(notes[1]),
                   Transform(h, hl(src.lines[1], GREEN, buff=0.02))])
        self.L(4, [FadeOut(asms[1]), FadeOut(notes[1]), FadeIn(asms[2]), FadeIn(notes[2]),
                   Transform(h, hl(src.lines[2], GREEN, buff=0.02))])
        fn = code(["struct Circle : Shape {",
                   "    double area() const final;   // this function only",
                   "};"], 22, head="example (hand-written)")
        fn.next_to(src, DOWN, buff=0.4).set_x(0)
        self.L(5, [FadeOut(asms[2]), FadeOut(notes[2]), FadeOut(h)], FadeIn(fn, shift=UP * 0.2))
        tip = chip("mark leaf classes final", PURPLE, 26).next_to(fn, DOWN, buff=0.3)
        if tip.get_bottom()[1] < BOT:
            tip.set_y(BOT + tip.height / 2)
        self.L(6, FadeIn(tip, shift=UP * 0.2))


# ---------------------------------------------------------------- speculative
SPEC = ["$ objdump -dr -C --no-show-raw-insn dispatch.o",
        "0000000000000010 <call_circle(Circle const&)>:",
        "  10:  mov    (%rdi),%rax",
        "  13:  lea    0x0(%rip),%rdx",
        "          16: R_X86_64_PC32  Circle::area() const-0x4",
        "  1a:  mov    0x10(%rax),%rax",
        "  1e:  cmp    %rdx,%rax",
        "  21:  jne    40 <call_circle(Circle const&)+0x30>",
        "  23:  movsd  0x10(%rdi),%xmm1",
        "  ...  (rest of the inlined Circle::area body)",
        "  38:  ret",
        "  40:  jmp    *%rax"]
SPEC_DUMP = ["$ g++ -O2 -fdump-ipa-devirt -c dispatch.cpp; grep ... *.devirt",
             "2 polymorphic calls, 0 devirtualized, 1 speculatively devirtualized, 0 cold",
             "$ g++ -O2 -Q --help=optimizers | grep devirt",
             "  -fdevirtualize                       [enabled]",
             "  -fdevirtualize-speculatively         [enabled]"]
SPEC_CL = ["# clang 18.1.3 -O2, call_circle:",
           "  10:  mov    (%rdi),%rax",
           "  13:  jmp    *0x10(%rax)",
           "# g++ -fdump-ipa-devirt on bench.cpp:",
           "5 polymorphic calls, 0 devirtualized, 0 speculatively devirtualized, 0 cold"]


class Speculative(Sec):
    SID = "speculative"

    def body(self):
        t = title("Speculative devirtualization")
        src = code(["double call_circle(const Circle& c) { return c.area(); }  // not final"], 18,
                   head="demo/dispatch.cpp")
        fit(src, top=2.65)
        asm = term(SPEC, 20, head=ENV + "   objdump -dr, shortened")
        asm.scale_to_fit_height(src.get_bottom()[1] - 0.2 - BOT)
        if asm.width > 7.6:
            asm.scale_to_fit_width(7.6)
        asm.next_to(src, DOWN, buff=0.2).to_edge(LEFT, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(src, shift=UP * 0.2), FadeIn(asm, shift=UP * 0.2))
        x = asm.get_right()[0] + 0.35
        n = chip("someone may derive from Circle", RED, 18)
        n.move_to([x, 0.9, 0], aligned_edge=LEFT)
        self.L(1, FadeIn(n, shift=LEFT * 0.2))
        f1 = VGroup(chip("load vptr, load slot 2", PURPLE, 18), chip("slot == &Circle::area ?", YELLOW, 18))
        f1.arrange(DOWN, buff=0.4).move_to([x, 0.35, 0], aligned_edge=LEFT)
        fa = arrow(f1[0], f1[1], how="down")
        h = hl(VGroup(*asm.lines[2:8]), YELLOW, buff=0.02)
        self.L(2, [FadeOut(n), Create(h)], [FadeIn(f1[0]), GrowArrow(fa), FadeIn(f1[1])])
        yes = chip("yes: inlined body", GREEN, 18)
        no = chip("no: jmp *%rax", RED, 18)
        yn = VGroup(yes, no).arrange(DOWN, buff=0.25).next_to(f1[1], DOWN, buff=0.45).align_to(f1, LEFT).shift(RIGHT * 0.6)
        ay = Arrow(f1[1].get_bottom() + LEFT * 0.9, yes.get_left() + LEFT * 0.02, buff=0.05, color=GREEN,
                   stroke_width=3, max_tip_length_to_length_ratio=0.2)
        an = Arrow(f1[1].get_bottom() + LEFT * 1.1, no.get_left() + LEFT * 0.02, buff=0.05, color=RED,
                   stroke_width=3, max_tip_length_to_length_ratio=0.15)
        h2 = hl(VGroup(*asm.lines[8:11]), GREEN, buff=0.02)
        h3 = hl(asm.lines[11], RED, buff=0.02)
        self.L(3, [FadeOut(h), Create(h2), Create(h3)], [FadeIn(yes), FadeIn(no), GrowArrow(ay), GrowArrow(an)])
        dmp = term(SPEC_DUMP, 18, head=ENV)
        fit(dmp, top=src.get_bottom()[1] - 0.4)
        self.L(4, FadeOut(VGroup(asm, h2, h3, f1, fa, yes, no, ay, an)), FadeIn(dmp, shift=UP * 0.2),
               Create(hl(dmp.lines[1], YELLOW, buff=0.02)))
        cl = term(SPEC_CL, 18, head="clang 18 and the benchmark (from demo/out.txt)")
        fit(cl, top=src.get_bottom()[1] - 0.4)
        self.L(5, FadeOut(dmp), FadeIn(cl, shift=UP * 0.2))


# ---------------------------------------------------------------- ctor
CT_SRC = ["struct Base {",
          "    Base()          { show(\"Base():\", who()); }",
          "    virtual ~Base() { show(\"~Base():\", who()); }",
          "    virtual const char* who() const { return \"Base\"; }",
          "};",
          "struct Derived : Base {",
          "    Derived()  { show(\"Derived():\", who()); }",
          "    ~Derived() { show(\"~Derived():\", who()); }",
          "    const char* who() const override { return \"Derived\"; }",
          "};"]
CT_OUT = ["$ ./ctor",
          "Base():     who() = Base",
          "Derived():  who() = Derived",
          "main:       who() = Derived",
          "~Derived(): who() = Derived",
          "~Base():    who() = Base"]
CT_PURE = ["$ g++ -std=c++20 -O2 -DPURE ctor.cpp -o ctor_pure && ./ctor_pure",
           "pure virtual method called",
           "terminate called without an active exception",
           "Aborted (core dumped)",
           "exit status 134"]


class Ctor(Sec):
    SID = "ctor"

    def body(self):
        t = title("Virtual calls in constructors")
        c = code(CT_SRC, 22, head="demo/ctor.cpp (simplified: show() stands for the printf)")
        fit(c, top=2.65)
        tm = term(CT_OUT, 24, head=ENV)
        fit(tm, top=2.5)
        tm.to_edge(LEFT, buff=0.5)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        h = VGroup(hl(c.lines[3], YELLOW, buff=0.02), hl(c.lines[8], YELLOW, buff=0.02))
        self.L(1, Create(h))
        self.L(2, [FadeOut(h), FadeOut(c)], [FadeIn(tm), show(tm, 1, 3)])
        self.L(3, show(tm, 3, 6))
        x = tm.get_right()[0] + 0.6
        cell = box("vptr", 1.4, 0.6, PURPLE, size=22)
        tgt = T("-> vtable for Base", 22, YELLOW, mono=True)
        g = VGroup(cell, tgt).arrange(RIGHT, buff=0.2).move_to([x, 1.5, 0], aligned_edge=LEFT)
        w0 = g.width
        if g.get_right()[0] > 7.0:
            g.scale_to_fit_width(7.0 - x).move_to([x, 1.5, 0], aligned_edge=LEFT)
        tgt2 = T("-> vtable for Derived", 22, GREEN, mono=True).scale(g.width / w0)
        tgt2.move_to(tgt, aligned_edge=LEFT)
        lab = T("during Base()", 20, DIM).next_to(g, DOWN, buff=0.15).align_to(g, LEFT)
        lab2 = T("during Derived() and after", 20, DIM).move_to(lab, aligned_edge=LEFT)
        self.L(4, [FadeIn(g), FadeIn(lab)], 0.8, [Transform(tgt, tgt2), Transform(lab, lab2)])
        std = VGroup(T("[class.cdtor]:", 20, BLUE), T("the class being constructed", 20, BLUE))
        std.arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(lab, DOWN, buff=0.4).align_to(g, LEFT)
        self.L(5, FadeIn(std, shift=UP * 0.2))
        pu = term(CT_PURE, 20, head=ENV + "   (stdout lost on abort)")
        fit(pu, top=1.6)
        self.L(6, FadeOut(VGroup(tm, g, lab, std)), FadeIn(pu, shift=UP * 0.2),
               Create(hl(pu.lines[1], RED, buff=0.02)))


# ---------------------------------------------------------------- multi
MI_OUT = ["$ ./multi        # first four lines",
          "sizeof(Icon) = 40",
          "&ic = 0x7ffc848db2a0",
          "(Drawable*)&ic = 0x7ffc848db2a0",
          "(Named*)&ic = 0x7ffc848db2b0"]
MI_VT = [("0", DIM, "0"), ("& _ZTI4Icon", DIM, "8"), ("Icon::draw", GREEN, "16"), ("Icon::label", GREEN, "24"),
         ("-16", YELLOW, "32"), ("& _ZTI4Icon", DIM, "40"), ("Icon::_ZThn16_NK4Icon5labelEv", RED, "48")]


class Multi(Sec):
    SID = "multi"

    def body(self):
        t = title("Multiple inheritance: two vptrs and a thunk")
        cls = code(["struct Drawable { virtual void draw() const; long d; };",
                    "struct Named    { virtual const char* label() const; long n; };",
                    "struct Icon : Drawable, Named { /* overrides both */ long i; };"], 22,
                   head="demo/multi.cpp (simplified)")
        fit(cls, top=2.4)
        obj = stack([("vptr (Drawable)", PURPLE, "0"), ("d", BLUE, "8"), ("vptr (Named)", PURPLE, "16"),
                     ("n", BLUE, "24"), ("i", GREEN, "32")], w=2.6, h=0.46, size=17, osize=14)
        obj.move_to([-4.2, 1.2, 0])
        vt = stack(MI_VT, w=4.1, h=0.38, size=16, side=RIGHT, osize=14)
        vt.move_to([2.5, 1.0, 0])
        vh = T("vtable for Icon (-fdump-lang-class)", 15, DIM).next_to(vt, UP, buff=0.08)
        tm = term(MI_OUT, 20, head=ENV)
        tm.scale_to_fit_height(1.85)
        tm.move_to([-4.0, -1.45, 0])
        if tm.get_left()[0] < -6.9:
            tm.shift(RIGHT * (-6.9 - tm.get_left()[0]))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(cls, shift=UP * 0.2))
        self.L(1, FadeOut(cls), [FadeIn(obj), FadeIn(tm), show(tm, 1, 2)])
        pd = T("pd", 18, BLUE, mono=True).next_to(obj.cells[0], LEFT, buff=0.6)
        pn = T("pn", 18, BLUE, mono=True).next_to(obj.cells[2], LEFT, buff=0.6)
        apd = Arrow(pd.get_right(), obj[1][0].get_left(), buff=0.05, color=BLUE, stroke_width=3,
                    max_tip_length_to_length_ratio=0.3)
        apn = Arrow(pn.get_right(), obj[1][2].get_left(), buff=0.05, color=BLUE, stroke_width=3,
                    max_tip_length_to_length_ratio=0.3)
        self.L(2, [show(tm, 2, 5), FadeIn(pd), FadeIn(pn), GrowArrow(apd), GrowArrow(apn)],
               Create(hl(tm.lines[4], BLUE, buff=0.02)))
        a1 = harrow(obj.cells[0], vt.cells[2], PURPLE)
        a2 = harrow(obj.cells[2], vt.cells[6], PURPLE)
        h = hl(vt.cells[4], YELLOW, buff=0.03)
        self.L(3, [FadeIn(vh), FadeIn(vt)], [GrowArrow(a1), GrowArrow(a2)], Create(h))
        self.L(4, Transform(h, hl(vt.cells[6], RED, buff=0.03)))
        th = chip("thunk:  this -= 16;  jmp Icon::label", RED, 18)
        th.move_to([2.5, -0.72, 0])
        self.L(5, FadeIn(th, shift=UP * 0.2))
        nm = term(["$ nm -C multi | grep -i thunk",
                   "0000000000001280 T non-virtual thunk to Icon::label() const"], 18, head=ENV)
        if nm.width > 7.6:
            nm.scale_to_fit_width(7.6)
        if nm.height > 1.3:
            nm.scale_to_fit_height(1.3)
        nm.move_to([3.2, 0, 0])
        nm.shift(UP * (-1.15 - nm.get_top()[1]))
        self.L(6, FadeIn(nm, shift=UP * 0.2))
# ---------------------------------------------------------------- rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("In everyday code")
        rows_ = [("virtual ~Base()", "if you delete through a base pointer", RED),
                 ("override", "a typo becomes a compile error", GREEN),
                 ("final", "on leaf classes; helps the optimizer", PURPLE),
                 ("no virtual calls", "in constructors and destructors", YELLOW),
                 ("measure first", "a few ns; matters in hot loops over mixed types", BLUE)]
        g = VGroup()
        for n, d, col in rows_:
            r = VGroup(box(n, 3.4, 0.62, col, size=21), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        fit(g, top=2.55)
        g.set_x(0)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[2], shift=RIGHT * 0.2), FadeIn(g[3], shift=RIGHT * 0.2))
        self.L(4, FadeIn(g[4], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows_ = [("vptr", "hidden, offset 0, one pointer per object", PURPLE),
                 ("vtable", "per class: offset to top, typeinfo, one slot per function", GREEN),
                 ("virtual call", "load vptr, load slot, indirect branch", YELLOW),
                 ("devirtualize", "final, known type, qualified call; g++ also guesses", BLUE)]
        g = VGroup()
        for n, d, col in rows_:
            r = VGroup(box(n, 3.0, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, top=2.5, bottom=-1.2)
        g.set_x(0)
        self.add(t)
        self.L(0, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(1, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[3], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp13: undefined behaviour and the optimizer", BLUE, 22).next_to(g, DOWN, buff=0.5)
        self.L(4, FadeIn(nx, shift=UP * 0.2))
