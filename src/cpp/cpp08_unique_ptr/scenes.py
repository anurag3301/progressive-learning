"""cpp08 scenes. Terminal text is copied from real runs of demo/run.sh (Ubuntu 24.04
on a laptop, g++ 13.3, libstdc++ 13, gdb 15.1, strace 6.8). Shortened output says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, RoundedRectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells,
    chip, code, hl, term, title,
)

ENV = "bash  (Ubuntu 24.04 laptop, g++ 13.3, libstdc++ 13)"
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


def rows(tm, a, b):
    return VGroup(*tm.lines[a:b])


def label_row(name, desc, col, w=3.2, size=22, dsize=22):
    r = VGroup(box(name, w, 0.65, col, size=size), T(desc, dsize, FG))
    r[1].next_to(r[0], RIGHT, buff=0.4)
    return r


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  08", 20, BLUE, weight="BOLD")
        big = T("std::unique_ptr inside out", 58, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        prev = VGroup(chip("cpp07: perfect forwarding", DIM, 20), chip("make_unique", GREEN, 20)).arrange(RIGHT, buff=0.3)
        prev.next_to(bar, DOWN, buff=0.4)
        self.L(1, FadeIn(prev, shift=UP * 0.2))
        z = VGroup(chip("cpp05: rule of zero", DIM, 20), chip("unique_ptr", GREEN, 20)).arrange(RIGHT, buff=0.3)
        z.next_to(prev, DOWN, buff=0.25)
        self.L(2, FadeIn(z, shift=UP * 0.2))
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "ownership transfer", "libstdc++ source", "sizeof", "custom deleters")]).arrange(RIGHT, buff=0.25)
        if topics.width > 13.2:
            topics.scale_to_fit_width(13.2)
        topics.next_to(z, DOWN, buff=0.35)
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.8))
        env = T("Ubuntu 24.04 on a laptop  ·  g++ 13.3  ·  libstdc++  ·  x86-64  ·  all output is real", 20, GREEN)
        env.scale_to_fit_width(min(env.width, 13.2))
        env.next_to(topics, DOWN, buff=0.35)
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- problem
class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("A raw pointer: who deletes it?")
        r = box("r", 1.3, 0.8, BLUE, size=26, sub="Res*")
        heap = box("Res", 1.9, 0.8, YELLOW, size=26, sub="on the heap")
        VGroup(r, heap).arrange(RIGHT, buff=1.5).move_to([-3.9, 1.5, 0])
        ar = arrow(r, heap)
        q = T("who deletes it?", 26, YELLOW).next_to(VGroup(r, heap), DOWN, buff=0.4)
        note = chip("the rule is a comment", DIM, 20).next_to(q, DOWN, buff=0.35)
        paths = VGroup(*[chip(s, RED, 20) for s in ("return", "break", "throw")]).arrange(RIGHT, buff=0.25)
        paths.next_to(note, DOWN, buff=0.35).set_x(-3.9)
        c = code(["void work(bool fail) {",
                  "    Res* r = new Res;",
                  "    may_throw(fail);",
                  "    delete r;",
                  "}"], 22, head="example (hand-written)").move_to([3.5, 1.2, 0])
        self.add(t)
        self.L(0, FadeIn(r), FadeIn(heap), GrowArrow(ar), FadeIn(q))
        self.L(1, FadeIn(note, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in paths], lag_ratio=0.3, run_time=1.2))
        b = hl(VGroup(*c.lines[1:4]))
        self.L(3, FadeIn(c, shift=LEFT * 0.2), Create(b))
        leaked = T("leaked", 22, RED, weight="BOLD").next_to(heap, UP, buff=0.15)
        self.L(4, [Transform(b, hl(c.lines[3], RED)), FadeOut(r), FadeOut(ar), heap[0].animate.set_stroke(RED), FadeIn(leaked)])
        raii = chip("RAII: tie the delete to a scope  =  unique_ptr", GREEN, 22).move_to([0, -2.0, 0])
        self.L(5, FadeIn(raii, shift=UP * 0.2))


# ---------------------------------------------------------------- leak_run
LEAK_A = ["$ ./leak", "work(false):", "  Res built", "  Res destroyed", "work(true):", "  Res built", "  caught: boom"]
LEAK_B = ["$ ./leak_fixed", "work(false):", "  Res built", "  Res destroyed", "work(true):", "  Res built", "  Res destroyed",
          "  caught: boom"]


class LeakRun(Sec):
    SID = "leak_run"

    def body(self):
        t = title("Run both versions")
        a = term(LEAK_A, 22, head="raw pointer  (leak.cpp)")
        b = term(LEAK_B, 22, head="unique_ptr  (leak.cpp -DFIXED)")
        g = VGroup(a, b).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        fit(g)
        reveal(a, 0)
        reveal(b, 0)
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 4))
        self.L(1, show(a, 4, 7), Create(hl(a.lines[6], RED)))
        n1 = T("no 'Res destroyed'", 22, RED).next_to(a, DOWN, buff=0.3)
        self.add(n1.set_opacity(0))
        self.L(2, FadeIn(b), show(b, 0, 6), n1.animate.set_opacity(1))
        self.L(3, show(b, 6, 8), Create(hl(b.lines[6], GREEN)))


# ---------------------------------------------------------------- model
class Model(Sec):
    SID = "model"

    def body(self):
        t = title("Exclusive ownership")
        p = box("p", 1.4, 0.8, GREEN, size=26, sub="unique_ptr")
        q = box("q", 1.4, 0.8, BLUE, size=26, sub="unique_ptr")
        res = box("Res", 1.8, 0.9, YELLOW, size=26, sub="heap")
        p.move_to([-3.5, 1.9, 0])
        q.move_to([-3.5, 0.5, 0])
        res.move_to([1.0, 1.9, 0])
        ap = arrow(p, res)
        aq = arrow(q, res)
        self.add(t)
        self.L(0, FadeIn(p), FadeIn(res), GrowArrow(ap), FadeIn(T("exactly one owner", 22, GREEN).next_to(p, UP, buff=0.12)))
        cap = chip("p destroyed or reassigned  =>  delete Res", YELLOW, 20).move_to([2.2, 0.55, 0])
        self.L(1, FadeIn(cap, shift=UP * 0.2), Indicate(ap, color=YELLOW))
        cp = chip("copy constructor:  = delete", RED, 20).move_to([2.2, -0.35, 0])
        self.L(2, FadeIn(q), GrowArrow(aq), FadeIn(cp, shift=UP * 0.2))
        self.L(3, FadeOut(cap), FadeOut(aq), FadeOut(cp),
               Transform(ap, arrow(q, res, GREEN)), p.animate.set_opacity(0.4))
        nul = T("nullptr", 20, RED, mono=True).next_to(p, DOWN, buff=0.1)
        self.L(4, FadeIn(nul, shift=UP * 0.1), Indicate(p, color=RED))
        c = code(["static_assert(!std::is_copy_constructible_v<std::unique_ptr<Res>>);",
                  "static_assert(std::is_nothrow_move_constructible_v<std::unique_ptr<Res>>);"], 18,
                 head="demo/transfer.cpp").move_to([0, -1.6, 0])
        self.L(5, FadeIn(c, shift=UP * 0.2))


# ---------------------------------------------------------------- transfer_code
TC = ["struct Res {",
      "    int id;",
      "    explicit Res(int i);     // prints \"Res(i) built at <address>\"",
      "    ~Res();                  // prints \"Res(i) destroyed\"",
      "};",
      " ",
      "std::unique_ptr<Res> make(int id) {          // factory",
      "    return std::make_unique<Res>(id);",
      "}",
      "void sink(std::unique_ptr<Res> p) {          // takes ownership",
      "    std::printf(\"  sink owns Res(%d)\\n\", p->id);",
      "}                                            // destroyed here",
      "void peek(const Res& r) {                    // only borrows",
      "    std::printf(\"  peek sees Res(%d)\\n\", r.id);",
      "}"]


class TransferCode(Sec):
    SID = "transfer_code"

    def body(self):
        t = title("The running example")
        c = code(TC, 19, head="demo/transfer.cpp (constructor and destructor bodies shortened)")
        fit(c)
        c.to_edge(LEFT, buff=0.35)
        self.add(t)
        b = hl(VGroup(*c.lines[0:5]), BLUE)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hl(VGroup(*c.lines[6:9]), GREEN)))
        self.L(2, Transform(b, hl(VGroup(*c.lines[9:12]), YELLOW)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[12:15]), BLUE)))
        r1 = chip("by value: takes ownership", YELLOW, 20)
        r2 = chip("by reference: lends", BLUE, 20)
        rr = VGroup(r1, r2).arrange(DOWN, buff=0.3).to_edge(RIGHT, buff=0.4)
        self.L(4, FadeOut(b), FadeIn(r1, shift=LEFT * 0.2), FadeIn(r2, shift=LEFT * 0.2))


# ---------------------------------------------------------------- transfer_run
TR_CODE = ["auto a = make(1);",
           "std::unique_ptr<Res> b = std::move(a);",
           "peek(*b);",
           "sink(std::move(b));",
           "auto d = make(2);",
           "d = make(3);          // destroys Res(2)",
           "d.reset();            // destroys Res(3)",
           "auto e = make(4);",
           "Res* raw = e.release();",
           "delete raw;"]
TR_OUT = ["$ ./transfer",
          "  Res(1) built at 0x6474d92fc2b0",
          "a.get()=0x6474d92fc2b0",
          "after move: a.get()=(nil)  b.get()=0x6474d92fc2b0",
          "  peek sees Res(1)",
          "  sink owns Res(1)",
          "  Res(1) destroyed",
          "after sink: b is null",
          "  Res(2) built at 0x6474d92fc2b0",
          "  Res(3) built at 0x6474d92fd2e0",
          "  Res(2) destroyed",
          "reset:",
          "  Res(3) destroyed",
          "  Res(4) built at 0x6474d92fd2e0",
          "after release: e is null, raw->id=4",
          "  Res(4) destroyed",
          "end of main"]
TR_ERR = ["$ g++ -DTRY_COPY transfer.cpp    # shortened",
          "transfer.cpp:33:30: error: use of deleted function",
          "  'std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&) [...]'",
          "/usr/include/c++/13/bits/unique_ptr.h:522:7: note: declared here"]


class TransferRun(Sec):
    SID = "transfer_run"

    def body(self):
        t = title("Ownership moves, the object does not")
        c = code(TR_CODE, 18, head="demo/transfer.cpp, main (excerpt)")
        tm = term(TR_OUT, 18, head=ENV)
        g = VGroup(c, tm).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        fit(g)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(g), show(tm, 1, 3), Create(hl(c.lines[0], GREEN, buff=0.02)))
        b = hl(c.lines[1], GREEN, buff=0.02)
        self.L(1, Create(b), show(tm, 3, 4))
        self.L(2, Transform(b, hl(VGroup(*c.lines[2:4]), YELLOW)), show(tm, 4, 7))
        self.L(3, show(tm, 7, 8), Create(hl(tm.lines[7], RED)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[4:7]), PURPLE)), show(tm, 8, 13))
        self.L(5, Transform(b, hl(VGroup(*c.lines[7:10]), BLUE)), show(tm, 13, 16))
        er = term(TR_ERR, 18, head=ENV)
        er.move_to([0, 0.4, 0])
        fit(er)
        self.L(6, FadeOut(g), FadeIn(er), show(tm, 16, 17))
        self.wait(0.1)


# ---------------------------------------------------------------- api
class Api(Sec):
    SID = "api"

    def body(self):
        t = title("The whole interface")
        specs = [("p.get()", "returns the raw pointer, keeps ownership", BLUE),
                 ("p.release()", "returns the raw pointer, gives up ownership", YELLOW),
                 ("p.reset(q)", "deletes the old object, takes q (or nothing)", RED),
                 ("p.swap(o)  if (p)", "exchange two owners;  is it non-null?", GREEN),
                 ("*p    p->m", "unchecked: null is undefined behavior", PURPLE),
                 ("unique_ptr<T> p(raw)", "explicit: no  unique_ptr<int> p = new int", DIM)]
        rs = [label_row(n, d, c, w=4.4, size=22, dsize=22) for n, d, c in specs]
        g = VGroup(*rs).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, top=2.55, bottom=-2.45)
        self.add(t)
        for r in rs:
            r.set_opacity(0)
        self.L(0, rs[0].animate.set_opacity(1))
        k = chip("borrow only: never delete it", RED, 20)
        k.next_to(rs[0], DOWN, buff=0.12).align_to(rs[0], LEFT)
        self.L(1, FadeIn(k, shift=LEFT * 0.2))
        self.L(2, FadeOut(k), rs[1].animate.set_opacity(1))
        self.L(3, rs[2].animate.set_opacity(1))
        self.L(4, rs[3].animate.set_opacity(1))
        self.L(5, rs[4].animate.set_opacity(1))
        err = term(["mistakes.cpp:25:30: error: conversion from 'int*' to non-scalar type 'std::unique_ptr<int>' requested"],
                   16, head="g++ -DEXPLICIT mistakes.cpp   (shortened: only the error line)")
        if err.width > 13.2:
            err.scale_to_fit_width(13.2)
        rest = VGroup(*rs[:5])
        target = rs[5].copy().move_to([rs[5].get_center()[0], 1.4, 0])
        err.move_to([0, -0.6, 0])
        self.L(5 + 1, FadeOut(rest), rs[5].animate.set_opacity(1).move_to(target), FadeIn(err, shift=UP * 0.2))


# ---------------------------------------------------------------- layers
class Layers(Sec):
    SID = "layers"

    def body(self):
        t = title("Inside libstdc++: bits/unique_ptr.h")
        cy = 0.35
        spec = [("class unique_ptr  (line 277)", 11.4, 3.9, BLUE),
                ("__uniq_ptr_data  (member _M_t, line 283)", 10.6, 3.15, GREEN),
                ("__uniq_ptr_impl  (base class, line 148)", 9.8, 2.4, YELLOW),
                ("tuple<pointer, _Dp> _M_t  (line 232)", 9.0, 1.65, PURPLE)]
        shapes = []
        for lab, w, h, col in spec:
            r = RoundedRectangle(width=w, height=h, corner_radius=0.15, color=col, stroke_width=3)
            r.move_to([0, cy, 0])
            tx = T(lab, 17, col, mono=True).move_to(r.get_top() + DOWN * 0.27)
            shapes.append(VGroup(r, tx))
        ptr = box("pointer", 3.0, 0.65, BLUE, size=22)
        dele = box("deleter", 3.0, 0.65, RED, size=22, sub=None)
        inner = VGroup(ptr, dele).arrange(RIGHT, buff=0.3).move_to([0, cy - 0.3, 0])
        self.add(t)
        hdr = chip("GCC 13.3: /usr/include/c++/13/bits/unique_ptr.h", DIM, 18).move_to([0, -2.0, 0])
        self.L(0, FadeIn(hdr, shift=UP * 0.2))
        self.L(1, FadeIn(shapes[0]))
        self.L(2, FadeIn(shapes[1]), FadeIn(shapes[2]))
        note = chip("deleter not movable  =>  unique_ptr not movable", YELLOW, 18).move_to([0, -2.0, 0])
        self.L(3, FadeOut(hdr), FadeIn(note, shift=UP * 0.2))
        self.L(4, FadeIn(shapes[3]), FadeIn(inner))
        eq = chip("unique_ptr  =  pointer  +  deleter", GREEN, 22).move_to([0, -2.0, 0])
        self.L(5, FadeOut(note), FadeIn(eq, shift=UP * 0.2))


# ---------------------------------------------------------------- operations
OPS_A = ["~unique_ptr() noexcept {",
         "    auto& ptr = _M_t._M_ptr();",
         "    if (ptr != nullptr)",
         "        get_deleter()(std::move(ptr));",
         "    ptr = pointer();",
         "}",
         " ",
         "void reset(pointer p) noexcept {",
         "    const pointer old = _M_ptr();",
         "    _M_ptr() = p;",
         "    if (old)",
         "        _M_deleter()(old);",
         "}"]
OPS_B = ["// move assignment, line 189",
         "reset(__u.release());",
         "_M_deleter() = std::forward<_Dp>(__u._M_deleter());"]
OPS_C = ["// default_delete::operator(), line 93",
         "static_assert(sizeof(_Tp) > 0,",
         "              \"can't delete pointer to incomplete type\");",
         "delete __ptr;"]


class Operations(Sec):
    SID = "operations"

    def body(self):
        t = title("The operations")
        a = code(OPS_A, 21, head="libstdc++ 13, bits/unique_ptr.h: ~unique_ptr line 398, reset line 206 (simplified)")
        fit(a, top=2.55, bottom=-2.4)
        b = code(OPS_B, 22, head="libstdc++ 13 (simplified)")
        c = code(OPS_C, 22, head="libstdc++ 13 (simplified)")
        bc = VGroup(b, c).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        fit(bc, top=2.4, bottom=-2.4)
        bc.set_x(0)
        self.add(t)
        bb = hl(VGroup(*a.lines[0:6]), BLUE)
        self.L(0, FadeIn(a, shift=UP * 0.2), Create(bb))
        self.L(1, Transform(bb, hl(VGroup(*a.lines[2:4]), GREEN)))
        self.L(2, Transform(bb, hl(VGroup(*a.lines[7:13]), YELLOW)))
        self.L(3, Transform(bb, hl(VGroup(*a.lines[8:12]), PURPLE)))
        b.set_opacity(0)
        c.set_opacity(0)
        self.add(b, c)
        self.L(4, FadeOut(bb), FadeOut(a), b.animate.set_opacity(1))
        self.L(5, c.animate.set_opacity(1))


# ---------------------------------------------------------------- ebo
class Ebo(Sec):
    SID = "ebo"

    def body(self):
        t = title("Why a tuple? The empty base optimization")

        def strip(spec, y):
            """spec = [(n_bytes, label, color)] drawn as one cell per byte."""
            g = VGroup()
            for n, lab, col in spec:
                seg = VGroup(*[Rectangle(width=0.42, height=0.5, color=col, fill_color=PANEL, fill_opacity=1,
                                         stroke_width=2) for _ in range(n)]).arrange(RIGHT, buff=0)
                tx = T(lab, 16, col).next_to(seg, UP, buff=0.08)
                g.add(VGroup(seg, tx))
            g.arrange(RIGHT, buff=0.0, aligned_edge=DOWN)
            return g.move_to([0, y, 0])

        dd = code(["template<typename T>",
                   "struct default_delete {              // no data members",
                   "    void operator()(T* p) const { delete p; }",
                   "};"], 20, head="libstdc++: the default deleter").move_to([0, 1.5, 0])
        q0 = T("pointer + deleter: what should the layout be?", 26, YELLOW).move_to([0, 2.2, 0])
        self.add(t)
        self.L(0, FadeIn(q0, shift=UP * 0.2))
        self.L(1, FadeOut(q0), FadeIn(dd, shift=UP * 0.2))
        one = code(["struct Empty {};",
                    "static_assert(sizeof(Empty) == 1);   // distinct objects, distinct addresses"], 20,
                   head="demo/sizes.cpp prints: Empty  1").move_to([0, 1.5, 0])
        self.L(2, FadeOut(dd), FadeIn(one, shift=UP * 0.2))
        s1 = strip([(8, "pointer: 8", BLUE), (1, "Empty", RED), (7, "padding", DIM)], 0.45)
        l1 = T("struct { int* p; Empty e; }  ->  16 bytes", 22, RED).next_to(s1, DOWN, buff=0.3)
        self.L(3, FadeOut(one), FadeIn(s1), FadeIn(l1))
        s2 = strip([(8, "pointer + Empty at the same address", GREEN)], -1.35)
        l2 = T("[[no_unique_address]] Empty e;  ->  8 bytes", 22, GREEN).next_to(s2, DOWN, buff=0.3)
        self.L(4, FadeIn(s2), FadeIn(l2))
        tp = code(["template<size_t _Idx, typename _Head>",
                   "struct _Head_base<_Idx, _Head, true> {      // _Head is empty and not final",
                   "    [[__no_unique_address__]] _Head _M_head_impl;   // tuple, line 130",
                   "};"], 17, head="libstdc++ 13, <tuple> (simplified)")
        grp = VGroup(s1, l1, s2, l2)
        tp.move_to([0, 1.3, 0])
        self.L(5, FadeOut(grp), FadeIn(tp, shift=UP * 0.2))
        eq = chip("sizeof(unique_ptr<T>) == sizeof(T*)", GREEN, 24).move_to([0, -1.2, 0])
        self.L(6, FadeIn(eq, shift=UP * 0.2))


# ---------------------------------------------------------------- sizes_run
SZ_OUT = ["$ ./sizes",
          "int*                                            8",
          "Empty                                           1",
          "std::unique_ptr<int>                            8",
          "std::unique_ptr<int, Empty>                     8",
          "std::unique_ptr<int, decltype(stateless)>       8",
          "std::unique_ptr<int, WithState>                16",
          "std::unique_ptr<int, void (*)(int*)>           16",
          "std::unique_ptr<int, decltype(cap1)>           16",
          "std::unique_ptr<int, decltype(cap2)>           24",
          "std::unique_ptr<int, std::function<void(int*)>> 40",
          "std::unique_ptr<int, FinalEmpty>               16",
          "std::unique_ptr<int[]>                          8",
          "std::pair<int*, Empty>                         16",
          "std::tuple<int*, Empty>                         8",
          "PairEmpty                                      16",
          "NoUniq                                          8",
          "std::shared_ptr<int>                           16"]


class SizesRun(Sec):
    SID = "sizes_run"

    def body(self):
        t = title("What the deleter costs (sizeof, x86-64)")
        tm = term(SZ_OUT, 19, head=ENV)
        fit(tm)
        tm.to_edge(LEFT, buff=0.4)
        reveal(tm, 1)
        bars = []
        x0 = tm.get_right()[0] + 0.25
        for i in range(1, len(SZ_OUT)):
            n = int(SZ_OUT[i].split()[-1])
            w = 0.075 * n
            col = GREEN if n <= 8 else (YELLOW if n <= 16 else RED)
            r = Rectangle(width=w, height=0.17, color=col, fill_color=col, fill_opacity=0.85, stroke_width=0)
            r.move_to([x0 + w / 2, tm.lines[i].get_center()[1], 0])
            bars.append(r)
        key = chip("bar = bytes", DIM, 18).move_to([x0 + 1.2, tm.lines[0].get_center()[1], 0])
        self.add(t)
        self.L(0, FadeIn(tm), FadeIn(key))

        def go(a, b):
            return [show(tm, a, b)] + [FadeIn(r, shift=RIGHT * 0.1) for r in bars[a - 1:b - 1]]

        self.L(1, go(1, 6))
        self.L(2, go(6, 7), Create(hl(tm.lines[6], YELLOW, buff=0.03)))
        self.L(3, go(7, 8))
        self.L(4, go(8, 11))
        self.L(5, go(11, 12), Create(hl(tm.lines[11], RED, buff=0.03)))
        self.L(6, go(12, 17), Create(hl(VGroup(tm.lines[13], tm.lines[14]), BLUE, buff=0.03)))
        self.L(7, go(17, 18), Create(hl(tm.lines[17], PURPLE, buff=0.03)))


# ---------------------------------------------------------------- gdb
GDB_A = ["$ gdb ./inspect   (pretty-printer off, p up)    # reformatted, std:: dropped",
         "$1 = {_M_t = {<__uniq_ptr_impl<int, default_delete<int>>> = {",
         "  _M_t = {<_Tuple_impl<0, int*, default_delete<int>>> = {",
         "      <_Tuple_impl<1, default_delete<int>>> = {",
         "        <_Head_base<1, default_delete<int>, true>> = {_M_head_impl = {<No data fields>}}},",
         "      <_Head_base<0, int*, false>> = {_M_head_impl = 0x55555556b2b0}}}}}}"]
GDB_B = ["$ gdb ./inspect   (p uf: function pointer deleter)    # shortened",
         "$3 = ...",
         "      <_Head_base<1, void (*)(int*), false>> = {_M_head_impl = 0x5555555551d3 <_FUN(int*)>},",
         "      <_Head_base<0, int*, false>> = {_M_head_impl = 0x55555556b2f0} ..."]


class Gdb(Sec):
    SID = "gdb"

    def body(self):
        t = title("The real object, in gdb 15.1")
        a = term(GDB_A, 17, head="inspect.cpp: unique_ptr<int> up(new int(42))")
        b = term(GDB_B, 17, head=None)
        g = VGroup(a, b).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, bottom=-1.9)
        g.set_x(0)
        reveal(a, 0)
        b.set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 2))
        bb = hl(VGroup(*a.lines[2:4]), BLUE, buff=0.03)
        self.L(1, show(a, 2, 4), Create(bb))
        self.L(2, show(a, 5, 6), Transform(bb, hl(a.lines[5], GREEN, buff=0.03)))
        self.L(3, show(a, 4, 5), Transform(bb, hl(a.lines[4], RED, buff=0.03)))
        self.L(4, FadeOut(bb), b.animate.set_opacity(1))
        eq = chip("one word for the pointer, one more only if the deleter has data", GREEN, 20)
        eq.move_to([0, -2.2, 0])
        self.L(5, FadeIn(eq, shift=UP * 0.2))


# ---------------------------------------------------------------- deleters
DEL = [
    (["// 1. function pointer: the pointer is stored in the object",
      "unique_ptr<int, void (*)(int*)> p(new int(1), fn_deleter);"],
     ["$ ./deleters", "function pointer:", "  function deleter(1)"]),
    (["// 2. lambda: decltype names its type",
      "auto del = [](int* p) { ...; delete p; };",
      "unique_ptr<int, decltype(del)> p(new int(2), del);"],
     ["lambda:", "  lambda deleter(2)"]),
    (["// 3. functor with state",
      "unique_ptr<int, Functor> p(new int(3), Functor{\"from main\"});",
      "p.get_deleter().tag"],
     ["stateful functor:", "  get_deleter().tag = from main", "  functor deleter [from main](3)"]),
    (["// 4. empty: the deleter is never called",
      "unique_ptr<int, Functor> p(nullptr, Functor{\"never\"});"],
     ["empty unique_ptr, deleter not called:"]),
    (["// 5. reset: deletes the old object first",
      "unique_ptr<int, Functor> p(new int(4), Functor{\"A\"});",
      "p.reset(new int(5));"],
     ["reset(new) calls the deleter on the old pointer:", "  functor deleter [A](4)", "  reset returned",
      "  functor deleter [A](5)", "done"]),
]


class Deleters(Sec):
    SID = "deleters"

    def body(self):
        t = title("The second template parameter: the deleter")
        top = chip("unique_ptr<T, Deleter>", BLUE, 28)
        sub = T("part of the type: no virtual call, no allocation", 22, DIM)
        hd = VGroup(top, sub).arrange(DOWN, buff=0.25).move_to([0, 1.5, 0])
        self.add(t)
        self.L(0, FadeIn(hd, shift=UP * 0.2))
        cur = None
        for i, (cl, ol) in enumerate(DEL):
            c = code(cl, 20, head="demo/deleters.cpp (excerpt, std:: omitted)")
            o = term(ol, 20, head=ENV)
            g = VGroup(c, o).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            fit(g, top=2.6)
            g.set_x(0)
            outs = [FadeOut(hd)] if i == 0 else [FadeOut(cur)]
            self.L(i + 1, outs, FadeIn(g, shift=UP * 0.2))
            cur = g


# ---------------------------------------------------------------- file
FILE_SRC = ["struct FileCloser {",
            "    void operator()(std::FILE* f) const noexcept {",
            "        std::puts(\"  FileCloser: fclose\");",
            "        std::fclose(f);",
            "    }",
            "};",
            "using File = std::unique_ptr<std::FILE, FileCloser>;",
            " ",
            "File open_file(const char* path, const char* mode) {",
            "    return File(std::fopen(path, mode));   // null on failure",
            "}",
            "long count_bytes(std::FILE* f);   // borrows a raw handle",
            " ",
            "File f = open_file(\"/etc/hostname\", \"r\");",
            "count_bytes(f.get());",
            "File g = std::move(f);",
            "File missing = open_file(\"/no/such/file\", \"r\");"]
FILE_OUT = ["$ ./file",
            "bytes in /etc/hostname: 14",
            "f is empty, g is open",
            "missing is empty",
            "leaving main:",
            "  FileCloser: fclose"]
FILE_STR = ["$ strace -e trace=openat,close ./file    # shortened",
            "openat(AT_FDCWD, \"/etc/hostname\", O_RDONLY) = 3",
            "openat(AT_FDCWD, \"/no/such/file\", O_RDONLY) = -1 ENOENT (No such file or directory)",
            "close(3)                                = 0"]


class FileWrap(Sec):
    SID = "file"

    def body(self):
        t = title("Wrapping a C resource: FILE*")
        c = code(FILE_SRC, 17, head="demo/file.cpp (excerpt)")
        o = term(FILE_OUT, 17, head=ENV)
        g = VGroup(c, o).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        fit(g)
        reveal(o, 0)
        o.set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), Indicate(c.lines[11], color=YELLOW))
        bb = hl(VGroup(*c.lines[0:6]), BLUE)
        self.L(1, Create(bb))
        self.L(2, Transform(bb, hl(c.lines[6], GREEN)))
        self.L(3, Transform(bb, hl(VGroup(*c.lines[8:11]), YELLOW)))
        self.L(4, Transform(bb, hl(c.lines[11], PURPLE)))
        o.set_opacity(1)
        reveal(o, 1)
        self.L(5, Transform(bb, hl(VGroup(*c.lines[13:16]), GREEN)), FadeIn(o), show(o, 1, 3))
        self.L(6, Transform(bb, hl(c.lines[16], RED)), show(o, 3, 4))
        s = term(FILE_STR, 17, head=ENV)
        o2 = term(FILE_OUT, 17, head=ENV)
        g2 = VGroup(o2, s).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g2, top=2.5)
        g2.set_x(0)
        self.L(7, FadeOut(c), FadeOut(bb), FadeOut(o), FadeIn(g2))


# ---------------------------------------------------------------- pointer_type
FD_SRC = ["struct FdCloser {",
          "    struct pointer {                 // unique_ptr uses this instead of int*",
          "        int fd = -1;",
          "        pointer(std::nullptr_t = nullptr) {}",
          "        pointer(int f) : fd(f) {}",
          "        explicit operator bool() const { return fd >= 0; }",
          "        friend bool operator==(pointer, pointer) = default;",
          "    };",
          "    void operator()(pointer p) const noexcept { ::close(p.fd); }",
          "};",
          "using UniqueFd = std::unique_ptr<int, FdCloser>;"]


class PointerType(Sec):
    SID = "pointer_type"

    def body(self):
        t = title("A unique_ptr that owns an int file descriptor")
        q = T("a file descriptor is an int, not a pointer", 26, YELLOW).move_to([0, 2.0, 0])
        self.add(t)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        c = code(FD_SRC, 19, head="cpp05: demo/fd_zero.cpp (excerpt)")
        fit(c, top=2.6, bottom=-1.8)
        bb = hl(VGroup(*c.lines[1:8]), BLUE, buff=0.02)
        self.L(1, FadeOut(q), FadeIn(c, shift=UP * 0.2), Create(bb))
        self.L(2, Transform(bb, hl(VGroup(*c.lines[2:6]), GREEN, buff=0.02)))
        nx = chip("cpp10: we write our own UniqueFd and compare", PURPLE, 22).move_to([0, -2.2, 0])
        self.L(3, FadeOut(bb), FadeIn(nx, shift=UP * 0.2))


# ---------------------------------------------------------------- hierarchy
HI_SRC = ["struct Base {",
          "    ~Base() { std::puts(\"  ~Base\"); }       // try: virtual ~Base()",
          "};",
          "struct Derived : Base {",
          "    ~Derived() { std::puts(\"  ~Derived\"); }",
          "};",
          " ",
          "std::unique_ptr<Derived> d = std::make_unique<Derived>();",
          "std::unique_ptr<Base>    b = std::move(d);   // converting move"]
HI_A = ["$ ./hier   # shortened", "unique_ptr<Base> holding a Derived:", "  d is null, b is set", "  ~Base"]
HI_B = ["$ ./hier_virtual   # shortened", "unique_ptr<Base> holding a Derived:", "  d is null, b is set",
        "  ~Derived", "  ~Base"]


class Hierarchy(Sec):
    SID = "hierarchy"

    def body(self):
        t = title("unique_ptr<Base> holding a Derived")
        c = code(HI_SRC, 19, head="demo/hier.cpp (excerpt)")
        a = term(HI_A, 19, head=ENV + "  (no virtual)")
        b = term(HI_B, 19, head=ENV + "  (virtual ~Base)")
        g = VGroup(c, VGroup(a, b).arrange(RIGHT, buff=0.3, aligned_edge=UP)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, bottom=-1.8)
        g.set_x(0)
        a.set_opacity(0)
        b.set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        bb = hl(c.lines[8], GREEN)
        self.L(1, Create(bb))
        self.L(2, Transform(bb, hl(VGroup(*c.lines[7:9]), GREEN)), a.animate.set_opacity(1))
        self.L(3, Transform(bb, hl(c.lines[1], RED)), Create(hl(a.lines[3], RED)))
        w = chip("deleting a Derived through Base* without a virtual destructor: undefined", RED, 18)
        if w.width > 13.2:
            w.scale_to_fit_width(13.2)
        w.move_to([0, -2.2, 0])
        self.L(4, FadeIn(w, shift=UP * 0.2))
        self.L(5, FadeOut(w), Transform(bb, hl(c.lines[1], GREEN)), b.animate.set_opacity(1))


# ---------------------------------------------------------------- arrays
AR_SRC = ["std::unique_ptr<int[]> a(new int[4]);        // default_delete<int[]>: delete[]",
          "auto arr = std::make_unique<int[]>(4);        // value-initialised: all zero",
          "arr[2] = 7;                                    // operator[] only",
          " ",
          "std::unique_ptr<int> p(new int[3]);           // WRONG form: plain delete"]
AR_OUT = ["array form:", "  arr[0]=0 arr[2]=7"]
AR_ASAN = ["$ g++ -fsanitize=address -DMISMATCH mistakes.cpp && ./mistakes   # shortened",
           "ERROR: AddressSanitizer: alloc-dealloc-mismatch (operator new [] vs operator delete)"]


class Arrays(Sec):
    SID = "arrays"

    def body(self):
        t = title("The array form: unique_ptr<T[]>")
        two = VGroup(box("unique_ptr<T>", 3.6, 0.8, BLUE, size=22, sub="delete, * and ->"),
                     box("unique_ptr<T[]>", 3.6, 0.8, GREEN, size=22, sub="delete[], operator[]")
                     ).arrange(RIGHT, buff=0.6).scale(0.85).move_to([0, 2.1, 0])
        self.add(t)
        self.L(0, FadeIn(two, shift=UP * 0.2))
        c = code(AR_SRC, 18, head="demo/hier.cpp, mistakes.cpp (excerpts, std:: omitted)")
        o = term(AR_OUT, 18, head=ENV)
        e = term(AR_ASAN, 17, head=ENV)
        # code full width on top, the two outputs side by side under it (readable sizes)
        fit(c, top=1.35, bottom=-0.35)
        outs = VGroup(o, e).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(outs, top=-0.55, bottom=-1.75)
        for m in (o, e):
            m.set_opacity(0)
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(hl(c.lines[0], GREEN, buff=0.02)))
        b = hl(c.lines[1], GREEN, buff=0.02)
        self.L(2, Create(b), o.animate.set_opacity(1))
        self.L(3, Transform(b, hl(c.lines[4], RED, buff=0.02)), e.animate.set_opacity(1))
        adv = chip("prefer std::vector or std::array; use T[] for a raw buffer", YELLOW, 20)
        adv.move_to([0, -2.2, 0])
        self.L(4, FadeIn(adv, shift=UP * 0.2))


# ---------------------------------------------------------------- incomplete
IN_SRC = ["// widget.h",
          "struct Impl;",
          "struct Widget {",
          "    std::unique_ptr<Impl> impl;",
          "    ~Widget();                    // declared here ...",
          "};",
          " ",
          "// widget.cpp",
          "struct Impl { int x; };",
          "Widget::~Widget() = default;      // ... defined where Impl is complete"]
IN_ERR = ["mistakes.cpp:29:8:   required from here",
          "/usr/include/c++/13/bits/unique_ptr.h:97:23: error: invalid application of",
          "  'sizeof' to incomplete type 'Impl'"]


class Incomplete(Sec):
    SID = "incomplete"

    def body(self):
        t = title("unique_ptr and incomplete types (pimpl)")
        c = code(IN_SRC, 19, head="example (hand-written)")
        e = term(IN_ERR, 18, head=ENV + "  (g++ -DINCOMPLETE, shortened)")
        g = VGroup(c, e).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, bottom=-1.9)
        g.set_x(0)
        e.set_opacity(0)
        self.add(t)
        bb = hl(VGroup(*c.lines[1:6]), BLUE)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(bb))
        no = chip("no ~Widget declared: compiler writes it where Widget is used", RED, 18)
        no.move_to([0, -2.2, 0])
        self.add(no.set_opacity(0))
        self.L(2, Transform(bb, hl(c.lines[3], RED)), no.animate.set_opacity(1))
        self.L(3, e.animate.set_opacity(1), Create(hl(e.lines[1], RED, buff=0.03)))
        self.L(4, FadeOut(no), Transform(bb, hl(VGroup(c.lines[4], c.lines[9]), GREEN)))


# ---------------------------------------------------------------- params
class Params(Sec):
    SID = "params"

    def body(self):
        t = title("How should a function take a unique_ptr?")
        specs = [("take ownership", "void f(std::unique_ptr<T> p);      f(std::move(p));", YELLOW),
                 ("just use it", "void f(T& t);   or   void f(T* t);     f(*p);", BLUE),
                 ("reseat it", "void f(std::unique_ptr<T>& p);           may reset or replace", PURPLE),
                 ("give it back", "std::unique_ptr<T> f();               moved or elided", GREEN)]
        rs = []
        for n, d, col in specs:
            r = VGroup(box(n, 2.9, 0.7, col, size=22), T(d, 20, FG, mono=True))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            rs.append(r)
        g = VGroup(*rs).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        fit(g, top=2.3)
        self.add(t)
        self.L(0, 0.5)
        self.L(1, FadeIn(rs[0], shift=RIGHT * 0.2))
        bad = chip("not  const unique_ptr<T>&  : it adds nothing", RED, 18).move_to([0, -1.7, 0])
        self.L(2, FadeIn(rs[1], shift=RIGHT * 0.2), FadeIn(bad, shift=UP * 0.2))
        self.L(3, FadeOut(bad), FadeIn(rs[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(rs[3], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- abi
ABI_SRC = ["void take_raw(int* p);",
           "void take_up(std::unique_ptr<int> p);",
           "void call_raw(int* p) { take_raw(p); }",
           "void call_up(std::unique_ptr<int> p) { take_up(std::move(p)); }"]
ABI_RAW = ["_Z8call_rawPi:", "\tjmp\t_Z8take_rawPi@PLT"]
ABI_UP = ["_Z7call_upSt10unique_ptrI...EE:",
          "\tpushq\t%rbx",
          "\tsubq\t$16, %rsp",
          "\tmovq\t(%rdi), %rax",
          "\tmovq\t$0, (%rdi)",
          "\tleaq\t8(%rsp), %rdi",
          "\tmovq\t%rax, 8(%rsp)",
          "\tcall\t_Z7take_upSt10unique_ptrI...EE@PLT",
          "\tmovq\t8(%rsp), %rdi",
          "\ttestq\t%rdi, %rdi",
          "\tje\t.L3",
          "\tmovl\t$4, %esi",
          "\tcall\t_ZdlPvm@PLT",
          "\taddq\t$16, %rsp",
          "\tpopq\t%rbx",
          "\tret"]


def tabs(lines):
    return [l.replace("\t", "    ") for l in lines]


class Abi(Sec):
    SID = "abi"

    def body(self):
        t = title("Is it free? Passing a unique_ptr to a function")
        src = code(ABI_SRC, 16, head="demo/abi.cpp  (take_* live in another file)")
        raw = term(tabs(ABI_RAW), 16, head="g++ -O2 -S   (caller code, shortened)")
        up = term(tabs(ABI_UP), 17, head="g++ -O2 -S   (shortened: long names cut with ...)")
        left = VGroup(src, raw).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        g = VGroup(left, up).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g)
        g.set_x(0)
        raw.set_opacity(0)
        up.set_opacity(0)
        self.add(t)
        self.L(0, 0.5)
        a = T("same size, same dereference code", 24, GREEN).move_to([0, 1.8, 0])
        self.L(1, FadeIn(a, shift=UP * 0.2))
        self.L(2, FadeOut(a), FadeIn(src, shift=UP * 0.2))
        self.L(3, raw.animate.set_opacity(1), Create(hl(src.lines[2], GREEN, buff=0.01)))
        b = hl(src.lines[3], YELLOW, buff=0.01)
        self.L(4, up.animate.set_opacity(1), Create(b))
        n = chip("non-trivial destructor: passed by hidden reference (Itanium C++ ABI)", YELLOW, 18)
        n.next_to(g, DOWN, buff=0.2)
        n.set_x(0)
        if n.width > 13.2:
            n.scale_to_fit_width(13.2)
        self.L(5, FadeIn(n, shift=UP * 0.2), Create(hl(VGroup(up.lines[5], up.lines[6]), YELLOW, buff=0.03)))
        self.L(6, FadeOut(n), Create(hl(VGroup(*up.lines[9:13]), RED, buff=0.03)))


# ---------------------------------------------------------------- mistakes
MIS = [("two owners, one object",
        ["int* raw = new int(1);", "std::unique_ptr<int> a(raw);", "std::unique_ptr<int> b(raw);"],
        "ERROR: AddressSanitizer: attempting double-free"),
       ("delete through get()",
        ["auto p = std::make_unique<int>(5);", "delete p.get();    // p still owns it"],
        "ERROR: AddressSanitizer: attempting double-free"),
       ("the wrong form",
        ["std::unique_ptr<int> p(new int[3]);    // needs unique_ptr<int[]>"],
        "ERROR: AddressSanitizer: alloc-dealloc-mismatch (operator new [] vs operator delete)")]


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Three classic mistakes")
        blocks = []
        for name, src, err in MIS:
            c = code(src, 22, head=name)
            e = term(["$ g++ -fsanitize=address ... && ./mistakes    # shortened", err], 18, head=None)
            g = VGroup(c, e).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            fit(g, top=2.3, bottom=-1.7)
            blocks.append(g)
        self.add(t)
        self.L(0, 0.5)
        self.L(1, FadeIn(blocks[0], shift=UP * 0.2))
        self.L(2, FadeOut(blocks[0]), FadeIn(blocks[1], shift=UP * 0.2))
        self.L(3, FadeOut(blocks[1]), FadeIn(blocks[2], shift=UP * 0.2))
        root = chip("raw pointers: borrow only, never own", GREEN, 24).move_to([0, -2.15, 0])
        self.L(4, FadeIn(root, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows_ = [("ownership", "exclusive, move only, moved-from is null", GREEN),
                 ("layout", "pointer + deleter in a tuple; empty deleter = 0 bytes", BLUE),
                 ("bigger deleters", "function pointer, capture, std::function, final", YELLOW),
                 ("rules", "virtual ~Base, ~Widget out of line, by value = take it", PURPLE)]
        g = VGroup()
        for n, d, col in rows_:
            r = VGroup(box(n, 3.2, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(t, DOWN, buff=0.45)
        fit(g, top=2.5)
        self.add(t)
        self.L(0, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(1, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[3], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp09: shared_ptr, weak_ptr and the control block", BLUE, 22).next_to(g, DOWN, buff=0.5)
        self.L(4, FadeIn(nx, shift=UP * 0.2))
