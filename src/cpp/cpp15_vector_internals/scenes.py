"""cpp15 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS,
Ubuntu 24.04, g++ 13.3, libstdc++ 13, x86-64). Shortened output says so in the
panel head. libstdc++ code is from /usr/include/c++/13/bits (GCC 13.3)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, libstdc++ 13)"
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


def swap(b, new):
    return Transform(b, new)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  15", 20, BLUE, weight="BOLD")
        big = T("std::vector internals", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("cpp14: new, delete, allocators", DIM, 20), chip("+ the container that uses them most", GREEN, 20))
        prev.arrange(RIGHT, buff=0.3).next_to(bar, DOWN, buff=0.4)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("three pointers", "growth", "invalidation")])
        t1.arrange(RIGHT, buff=0.25).next_to(prev, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("reserve / resize", "clear / shrink_to_fit", "a quadratic trap", "vector<bool>")])
        t2.arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  libstdc++ 13  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, Indicate(big, color=BLUE))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.4))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.6))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- contract
class Contract(Sec):
    SID = "contract"

    def body(self):
        t = title("What a vector promises")
        self.add(t)
        self.L(0, 0.3)
        arr = cells(["v[0]", "v[1]", "v[2]", "v[3]", "v[4]"], w=1.3, h=0.8, color=BLUE, size=20)
        lab = T("one contiguous block: data() is a plain T*", 22, BLUE).next_to(arr, UP, buff=0.2)
        rows = VGroup(*[VGroup(box(n, 3.2, 0.7, c, size=22), T(d, 22, FG)) for n, d, c in (
            ("v[i]", "constant time: start + i", GREEN),
            ("push_back", "amortized constant time", YELLOW),
            ("insert / erase", "linear: the tail shifts", RED))])
        for r in rows:
            r[1].next_to(r[0], RIGHT, buff=0.4)
        rows.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        note = T("the standard says what; each library decides how", 22, DIM)
        fit(VGroup(VGroup(lab, arr), rows, note).arrange(DOWN, buff=0.45))
        self.L(1, FadeIn(arr), FadeIn(lab, shift=DOWN * 0.2))
        self.L(2, FadeIn(rows[0], shift=RIGHT * 0.2))
        self.L(3, FadeIn(rows[1], shift=RIGHT * 0.2))
        self.L(4, FadeIn(rows[2], shift=RIGHT * 0.2))
        self.L(5, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- layout
IMPL_SRC = ["struct _Vector_impl_data",
            "{",
            "  pointer _M_start;",
            "  pointer _M_finish;",
            "  pointer _M_end_of_storage;",
            "  ...",
            "};"]


class Layout(Sec):
    SID = "layout"

    def body(self):
        t = title("A vector object is three pointers")
        c = code(IMPL_SRC, 20, head="/usr/include/c++/13/bits/stl_vector.h:92 (excerpt)")
        buf = cells(["10", "20", "30", " ", " ", " ", " ", " "], w=0.95, h=0.8, color=BLUE, size=22)
        for i in range(3, 8):
            buf[i][0].set_stroke(DIM).set_fill(opacity=0.3)
        heap = T("heap buffer, capacity 8", 18, DIM).next_to(buf, DOWN, buff=0.15)
        ps = VGroup(chip("start", GREEN, 20), chip("finish", YELLOW, 20), chip("end_of_storage", PURPLE, 20))
        ps[0].next_to(buf[0], UP, buff=0.9)
        ps[1].next_to(buf[3], UP, buff=0.9).shift(LEFT * 0.45)
        ps[2].next_to(buf[7], UP, buff=0.9).shift(RIGHT * 0.6)
        grp = VGroup(c, VGroup(ps, buf, heap)).arrange(DOWN, buff=0.5)
        fit(grp)
        a0 = Line(ps[0].get_bottom(), buf[0].get_corner(UP + LEFT), color=GREEN, stroke_width=4)
        a1 = Line(ps[1].get_bottom(), buf[3].get_corner(UP + LEFT), color=YELLOW, stroke_width=4)
        a2 = Line(ps[2].get_bottom(), buf[7].get_corner(UP + RIGHT), color=PURPLE, stroke_width=4)
        self.add(t)
        b = hl(VGroup(*c.lines[2:5]))
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(buf), FadeIn(heap), Create(b))
        self.L(1, swap(b, hl(c.lines[2], GREEN)), [FadeIn(ps[0]), Create(a0)])
        self.L(2, swap(b, hl(c.lines[3], YELLOW)), [FadeIn(ps[1]), Create(a1)])
        self.L(3, swap(b, hl(c.lines[4], PURPLE)), [FadeIn(ps[2]), Create(a2)])
        eq = VGroup(T("size()     = finish - start", 22, YELLOW, mono=True),
                    T("capacity() = end_of_storage - start", 22, PURPLE, mono=True)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        eq.next_to(c, RIGHT, buff=0.5)
        if eq.get_right()[0] > 6.9:
            eq.shift(LEFT * (eq.get_right()[0] - 6.9))
        c_shift = max(0, c.get_right()[0] - eq.get_left()[0] + 0.4)
        self.L(4, FadeOut(b), c.animate.shift(LEFT * c_shift), FadeIn(eq, shift=LEFT * 0.2))
        raw = T("raw memory: no objects yet", 18, RED).move_to(heap)
        self.L(5, FadeOut(heap), FadeIn(raw), Indicate(VGroup(*buf[3:8]), color=RED))


# ---------------------------------------------------------------- layout run
LAY_OUT = ["$ g++ -std=c++20 -O2 -Wall layout.cpp -o layout && ./layout",
           "sizeof(std::vector<int>)    = 24",
           "sizeof(std::vector<double>) = 24",
           "empty: size=0 capacity=0 data=(nil)",
           "size=3 capacity=8 data()=0x648cce2712e0",
           "_M_start          = 0x648cce2712e0",
           "_M_finish         = 0x648cce2712ec  (start + 3 ints)",
           "_M_end_of_storage = 0x648cce271300  (start + 8 ints)"]
LAY_SRC = ["v = {10, 20, 30};",
           "v.reserve(8);",
           "void* p[3];",
           "std::memcpy(p, (void*)&v, sizeof p);   // the object's bytes"]


class LayoutRun(Sec):
    SID = "layout_run"

    def body(self):
        t = title("Checking the layout")
        c = code(LAY_SRC, 19, head="demo/layout.cpp (excerpt)")
        tm = term(LAY_OUT, 19, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(tm), show(tm, 1, 3))
        b = hl(tm.lines[3])
        self.L(1, show(tm, 3, 4), Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[0:2]))))
        self.L(3, show(tm, 4, 6), swap(b, VGroup(hl(c.lines[3]), hl(VGroup(*tm.lines[4:6]), GREEN))))
        self.L(4, show(tm, 6, 7), swap(b, hl(tm.lines[6], YELLOW)))
        self.L(5, show(tm, 7, 8), swap(b, hl(tm.lines[7], PURPLE)))
        w = chip("learning only: library-specific, never in real code", RED, 20)
        w.next_to(c, RIGHT, buff=0.4)
        if w.get_right()[0] > 6.9:
            w.shift(LEFT * (w.get_right()[0] - 6.9))
        self.L(6, FadeOut(b), FadeIn(w, shift=LEFT * 0.2))


# ---------------------------------------------------------------- push_back
PB_SRC = ["void push_back(const value_type& __x)",
          "{",
          "  if (_M_impl._M_finish != _M_impl._M_end_of_storage)",
          "    {",
          "      _GLIBCXX_ASAN_ANNOTATE_GROW(1);",
          "      _Alloc_traits::construct(_M_impl, _M_impl._M_finish, __x);",
          "      ++_M_impl._M_finish;",
          "      _GLIBCXX_ASAN_ANNOTATE_GREW(1);",
          "    }",
          "  else",
          "    _M_realloc_insert(end(), __x);",
          "}",
          "void push_back(value_type&& __x)",
          "{ emplace_back(std::move(__x)); }"]


class PushFast(Sec):
    SID = "push_fast"

    def body(self):
        t = title("push_back: a fast path and a slow path")
        c = code(PB_SRC, 19, head="/usr/include/c++/13/bits/stl_vector.h:1281 (excerpt, this-> removed)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2], GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[5:7]), GREEN)))
        self.L(3, swap(b, VGroup(hl(c.lines[4], DIM), hl(c.lines[7], DIM))))
        self.L(4, swap(b, hl(VGroup(*c.lines[9:11]), RED)))
        self.L(5, swap(b, hl(VGroup(*c.lines[12:14]), BLUE)))


# ---------------------------------------------------------------- growth rule
CL_SRC = ["size_type _M_check_len(size_type __n, const char* __s) const",
          "{",
          "  if (max_size() - size() < __n)",
          "    __throw_length_error(__N(__s));",
          " ",
          "  const size_type __len = size() + (std::max)(size(), __n);",
          "  return (__len < size() || __len > max_size()) ? max_size() : __len;",
          "}"]


class GrowthRule(Sec):
    SID = "growth_rule"

    def body(self):
        t = title("How much bigger? _M_check_len")
        c = code(CL_SRC, 19, head="/usr/include/c++/13/bits/stl_vector.h:1896")
        seq = VGroup(*[chip(str(x), YELLOW, 22) for x in (0, 1, 2, 4, 8, 16, 32)]).arrange(RIGHT, buff=0.25)
        f1 = T("new capacity = size + max(size, 1)", 24, YELLOW, mono=True)
        lo = VGroup(f1, seq).arrange(DOWN, buff=0.3)
        fit(VGroup(c, lo).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[5], YELLOW)
        self.L(1, Create(b), FadeIn(f1))
        self.L(2, LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in seq], lag_ratio=0.2, run_time=1.6))
        self.L(3, swap(b, VGroup(hl(c.lines[6], RED), hl(VGroup(*c.lines[2:4]), RED))))
        n1 = chip("factor 2: libstdc++'s choice. Standard: amortized O(1)", BLUE, 20)
        n2 = chip("other libraries differ (MSVC: reportedly 1.5x)", DIM, 20)
        VGroup(n1, n2).arrange(DOWN, buff=0.15).move_to(lo)
        self.L(4, FadeOut(b), [FadeOut(seq), FadeOut(f1)], FadeIn(n1, shift=UP * 0.2))
        self.L(5, FadeIn(n2, shift=UP * 0.2))


# ---------------------------------------------------------------- grow run
GR_OUT = ["$ g++ -std=c++20 -O2 -Wall grow.cpp -o grow && ./grow",
          "push   1: capacity   0 ->   1, data          (nil) -> 0x59b755bd72b0",
          "push   2: capacity   1 ->   2, data 0x59b755bd72b0 -> 0x59b755bd82e0",
          "push   3: capacity   2 ->   4, data 0x59b755bd82e0 -> 0x59b755bd72b0",
          "push   5: capacity   4 ->   8, data 0x59b755bd72b0 -> 0x59b755bd8300",
          "push   9: capacity   8 ->  16, data 0x59b755bd8300 -> 0x59b755bd8330",
          "push  17: capacity  16 ->  32, data 0x59b755bd8330 -> 0x59b755bd8380",
          "push  33: capacity  32 ->  64, data 0x59b755bd8380 -> 0x59b755bd8410",
          "push  65: capacity  64 -> 128, data 0x59b755bd8410 -> 0x59b755bd8520",
          "100 push_backs: 8 reallocations, 127 elements relocated (1.27 per push)"]


class GrowRun(Sec):
    SID = "grow_run"

    def body(self):
        t = title("Watching it grow: 100 push_backs")
        tm = term(GR_OUT, 19, head=ENV)
        fit(tm)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, LaggedStart(*[tm.lines[i].animate.set_opacity(1) for i in range(1, 9)], lag_ratio=0.2, run_time=1.8))
        b = hl(VGroup(*tm.lines[2:9]), BLUE)
        self.L(2, Create(b))
        self.L(3, swap(b, VGroup(hl(tm.lines[1], YELLOW), hl(tm.lines[3], YELLOW))))
        n = chip("freed at push 2, handed back by malloc at push 3", YELLOW, 20)
        n.next_to(tm, DOWN, buff=0.3)
        self.L(4, FadeIn(n, shift=UP * 0.2))
        n2 = chip("a stale pointer may even see live data again", RED, 20).move_to(n)
        self.L(5, [FadeOut(n), FadeIn(n2)])
        self.L(6, show(tm, 9, 10), swap(b, hl(tm.lines[9], GREEN)))


# ---------------------------------------------------------------- amortized
class Amortized(Sec):
    SID = "amortized"

    def body(self):
        t = title("Why doubling is cheap on average")
        self.add(t)
        self.L(0, 0.3)
        tm = term(["$ ./grow             # 100 pushes, last line",
                   "100 push_backs: 8 reallocations, 127 elements relocated (1.27 per push)",
                   "$ ./grow 1000000",
                   "1000000 push_backs: 21 reallocations, 1048575 elements relocated (1.05 per push)"], 18, head=ENV)
        sumt = T("1 + 2 + 4 + ... + n/2  <  n", 30, YELLOW, mono=True)
        bars = VGroup(*[box("", 0.32 * 2 ** (i / 1.25) + 0.2, 0.42, GREEN) for i in range(6)]).arrange(RIGHT, buff=0.1, aligned_edge=DOWN)
        ar = VGroup(*[box("", 0.55 + 0.42 * i, 0.42, RED) for i in range(6)]).arrange(RIGHT, buff=0.1)
        gl = T("doubling: total work ~ n", 20, GREEN)
        al = T("+10 each time: total work ~ n²/20", 20, RED)
        lg = VGroup(VGroup(gl, bars).arrange(DOWN, buff=0.12), VGroup(al, ar).arrange(DOWN, buff=0.12)).arrange(DOWN, buff=0.3)
        fit(VGroup(tm, sumt, lg).arrange(DOWN, buff=0.35))
        reveal(tm, 2)
        b = hl(tm.lines[1])
        self.L(1, FadeIn(tm), Create(b))
        self.L(2, show(tm, 2, 4), swap(b, hl(tm.lines[3], GREEN)))
        self.L(3, FadeOut(b), FadeIn(sumt, shift=UP * 0.2), FadeIn(VGroup(gl, bars)))
        self.L(4, FadeIn(VGroup(al, ar), shift=UP * 0.2))
        n = chip("any factor > 1 works: bigger wastes memory, smaller copies more", BLUE, 20).move_to(sumt)
        self.L(5, [FadeOut(sumt), FadeIn(n)])


# ---------------------------------------------------------------- realloc steps
RI_SRC = ["const size_type __len = _M_check_len(size_type(1), ...);",
          "pointer __new_start(this->_M_allocate(__len));",
          "// The order of the three operations is dictated by the C++11",
          "// case, where the moves could alter a new element belonging",
          "// to the existing vector.",
          "_Alloc_traits::construct(this->_M_impl,",
          "    __new_start + __elems_before, std::forward<_Args>(__args)...);",
          "if (_S_use_relocate())     // trivially relocatable: memmove",
          "    __new_finish = _S_relocate(__old_start, ...);",
          "else                       // move if noexcept, else copy (cpp06)",
          "    __new_finish = std::__uninitialized_move_if_noexcept_a(...);",
          "... destroy old elements, _M_deallocate(old), set the 3 pointers"]


class ReallocSteps(Sec):
    SID = "realloc_steps"

    def body(self):
        t = title("_M_realloc_insert in four steps")
        c = code(RI_SRC, 18, head="/usr/include/c++/13/bits/vector.tcc:446 (simplified excerpt)")
        steps = VGroup(*[chip(s, col, 20) for s, col in (
            ("1 allocate", BLUE), ("2 build new element", GREEN), ("3 move old ones", YELLOW), ("4 free old buffer", RED))])
        steps.arrange(RIGHT, buff=0.25)
        fit(VGroup(steps, c).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.25, run_time=1.4))
        b = hl(VGroup(*c.lines[0:2]), BLUE)
        self.L(1, Create(b), Indicate(steps[0], color=BLUE))
        self.L(2, swap(b, hl(VGroup(*c.lines[5:7]), GREEN)), Indicate(steps[1], color=GREEN))
        self.L(3, swap(b, hl(VGroup(*c.lines[2:5]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[9:11]), YELLOW)), Indicate(steps[2], color=YELLOW))
        self.L(5, swap(b, hl(VGroup(*c.lines[7:9]), YELLOW)))
        self.L(6, swap(b, hl(c.lines[11], RED)), Indicate(steps[3], color=RED))


# ---------------------------------------------------------------- rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("Iterator invalidation rules")
        hd = T("[vector.modifiers], summarized on cppreference", 18, DIM)
        rows = [("push_back / emplace_back", "capacity changed: ALL", "else: only end()"),
                ("insert / emplace", "capacity changed: ALL", "else: at or after the position"),
                ("erase / pop_back", "the erased ones", "and everything after, incl. end()"),
                ("reserve / shrink_to_fit", "if it reallocates: ALL", ""),
                ("clear / operator= / assign", "always: ALL", "")]
        g = VGroup()
        for op, a, bb in rows:
            r = VGroup(box(op, 4.4, 0.62, BLUE, size=19), T(a, 20, RED), T(bb, 20, YELLOW))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            r[2].next_to(r[1], RIGHT, buff=0.3)
            g.add(r)
        g.arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        tip = chip("you rarely know if it reallocated: assume ALL", RED, 20)
        fit(VGroup(hd, g, tip).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(hd))
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(g[3], shift=RIGHT * 0.2), FadeIn(g[4], shift=RIGHT * 0.2))
        self.L(5, FadeIn(tip, shift=UP * 0.2))


# ---------------------------------------------------------------- dangling run
DG_SRC = ["std::vector<int> v{1, 2, 3, 4};     // size 4, capacity 4: full",
          "int& first = v[0];",
          "v.push_back(5);                     // reallocates: first now dangles",
          'std::printf("first = %d\\n", first);  // undefined behaviour'
          ]
DG_OUT = ["$ g++ -std=c++20 -O2 -Wall invalid.cpp -o invalid && ./invalid",
          "before: first=1  &v[0]=0x654b5b2622b0",
          "after:  &v[0]=0x654b5b2632e0",
          "first = 1421193826   <- reads the freed old buffer"]
AS_OUT = ["$ g++ -std=c++20 -O1 -g -fsanitize=address invalid.cpp -o invalid_asan",
          "$ ./invalid_asan            # shortened, paths trimmed",
          "==237617==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010",
          "READ of size 4 at 0x502000000010 thread T0",
          "    #0 0x5ccbf7fd5e64 in main .../demo/invalid.cpp:14",
          "0x502000000010 is located 0 bytes inside of 16-byte region",
          "freed by thread T0 here:",
          "    #0 ... in operator delete(void*, unsigned long)",
          "    #1 ... in std::__new_allocator<int>::deallocate(int*, unsigned long)"]


class DanglingRun(Sec):
    SID = "dangling_run"

    def body(self):
        t = title("A reference that outlives its buffer")
        c = code(DG_SRC, 19, head="demo/invalid.cpp (excerpt, part 1)")
        tm = term(DG_OUT, 19, head=ENV)
        n = chip("no crash, no warning: just a wrong value", RED, 20)
        fit(VGroup(c, tm, n).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[0:2]))
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(1, swap(b, hl(c.lines[2], RED)))
        self.L(2, show(tm, 1, 3), swap(b, VGroup(hl(tm.lines[1]), hl(tm.lines[2]))))
        self.L(3, show(tm, 3, 4), swap(b, hl(tm.lines[3], RED)))
        self.L(4, FadeOut(b), FadeIn(n, shift=UP * 0.2))
        asn = term(AS_OUT, 18, head=ENV)
        fit(asn)
        reveal(asn, 7)
        b2 = hl(VGroup(*asn.lines[2:5]), RED)
        self.L(5, [FadeOut(c), FadeOut(tm), FadeOut(n)], FadeIn(asn), Create(b2))
        self.L(6, show(asn, 7, 9), swap(b2, hl(VGroup(*asn.lines[6:9]), YELLOW)))


# ---------------------------------------------------------------- shift run
SH_SRC = ["std::vector<int> w{10, 20, 30};",
          "w.reserve(8);",
          "int* p = &w[1];",
          "w.insert(w.begin(), 5);     // fits: no reallocation",
          " ",
          "std::vector<int> s{7, 8, 9};",
          "s.shrink_to_fit();          // capacity 3: full",
          "s.push_back(s[0]);          // its own element: safe"]
SH_OUT = ["$ ./invalid x                # parts 2 and 3",
          "p=0x56a42381c2d4 *p=20",
          "p=0x56a42381c2d4 *p=10  (same address, different element)",
          "s: size=3 capacity=3",
          "s.push_back(s[0]) -> back()=7, capacity=6"]


class ShiftRun(Sec):
    SID = "shift_run"

    def body(self):
        t = title("Valid pointer, wrong element")
        c = code(SH_SRC, 19, head="demo/invalid.cpp (excerpt, parts 2 and 3)")
        tm = term(SH_OUT, 19, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(VGroup(*c.lines[0:4]))
        self.L(1, Create(b))
        self.L(2, show(tm, 1, 3), swap(b, VGroup(hl(tm.lines[1]), hl(tm.lines[2], YELLOW))))
        n = chip("still \"invalidated\" by the standard", YELLOW, 20)
        n.next_to(c, RIGHT, buff=0.3).align_to(c, UP).shift(DOWN * 0.6)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(3, FadeIn(n, shift=LEFT * 0.2))
        self.L(4, FadeOut(n), swap(b, hl(VGroup(*c.lines[5:8]), GREEN)))
        self.L(5, show(tm, 3, 5), swap(b, hl(VGroup(*tm.lines[3:5]), GREEN)))


# ---------------------------------------------------------------- erase loop
ER_SRC = ["// wrong: erase invalidates it, then ++it uses it",
          "for (auto it = e.begin(); it != e.end(); ++it)",
          "    if (*it % 2 == 0) e.erase(it);",
          " ",
          "// right: continue from what erase returns",
          "for (auto it = e.begin(); it != e.end();)",
          "    it = (*it % 2 == 0) ? e.erase(it) : it + 1;",
          " ",
          "// C++20: one call, returns the number removed",
          "auto n = std::erase_if(f, [](int x) { return x % 2 == 0; });"]


class EraseLoop(Sec):
    SID = "erase_loop"

    def body(self):
        t = title("Erasing while iterating")
        c = code(ER_SRC, 19, head="demo/invalid.cpp part 4 (the wrong loop is hand-written, not run)")
        tm = term(["$ ./invalid x                # last line",
                   "erase loop: 1 3 5   erase_if removed 3: 1 3 5"], 19, head=ENV)
        n = chip("erase_if: each survivor shifts once", BLUE, 20)
        fit(VGroup(c, tm, n).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:3]), RED)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:7]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[8:10]), GREEN)))
        self.L(4, FadeIn(tm, shift=UP * 0.2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(5, FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- reserve vs resize
RR_OUT = ["$ ./reserve                  # first lines",
          "reserve(5): size=0 capacity=5",
          "resize(5):  size=5 capacity=5  b[4]=0"]
OOB_SRC = ["std::vector<int> v;",
           "v.reserve(5);",
           "v[0] = 42;                   // bug: size() is 0"]
OOB_OUT = ["$ g++ -std=c++20 -O2 -Wall oob.cpp -o oob && ./oob",
           "v[0] = 42, size = 0",
           "$ g++ -std=c++20 -O2 -Wall -D_GLIBCXX_ASSERTIONS oob.cpp -o oob && ./oob",
           "/usr/include/c++/13/bits/stl_vector.h:1128: ... operator[](size_type) ...:",
           "  Assertion '__n < this->size()' failed.",
           "Aborted (core dumped)"]


class ReserveResize(Sec):
    SID = "reserve_resize"

    def body(self):
        t = title("reserve is room, resize is elements")
        r1 = term(RR_OUT, 19, head=ENV)
        c = code(OOB_SRC, 19, head="demo/oob.cpp (excerpt)")
        r2 = term(OOB_OUT, 18, head=ENV + "  (assertion line shortened)")
        fit(VGroup(r1, c, r2).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(r1, 1)
        reveal(r2, 0)
        self.add(t)
        self.L(0, FadeIn(r1))
        b = hl(r1.lines[1], YELLOW)
        self.L(1, show(r1, 1, 2), Create(b))
        self.L(2, show(r1, 2, 3), swap(b, hl(r1.lines[2], GREEN)))
        self.L(3, FadeIn(c, shift=UP * 0.2), swap(b, hl(c.lines[2], RED)))
        self.L(4, FadeIn(r2), show(r2, 0, 2), swap(b, hl(r2.lines[1], RED)))
        self.L(5, show(r2, 2, 6), swap(b, hl(VGroup(*r2.lines[3:6]), GREEN)))


# ---------------------------------------------------------------- reserve trap
TR_SRC = ["for (std::size_t i = 0; i < n; ++i) {",
          "    if (mode == 1) v.reserve(v.size() + 1);   // exact: defeats growth",
          "    v.push_back(int(i));",
          "}"]
TR_OUT = ["$ ./reserve                  # last lines",
          "plain push_back:           30000 pushes:    16 reallocations,    0.264 ms",
          "reserve(size()+1) each:    30000 pushes: 30000 reallocations,  106.092 ms"]
RS_SRC = ["if (this->capacity() < __n) {",
          "    ... allocate __n, relocate, free old ...",
          "    this->_M_impl._M_end_of_storage = this->_M_impl._M_start + __n;",
          "}"]


class ReserveTrap(Sec):
    SID = "reserve_trap"

    def body(self):
        t = title("The reserve-in-a-loop trap")
        rs = code(RS_SRC, 18, head="/usr/include/c++/13/bits/vector.tcc:72 reserve() (simplified)")
        c = code(TR_SRC, 19, head="demo/reserve.cpp (excerpt)")
        tm = term(TR_OUT, 18, head=ENV + "  (measured on a small VPS)")
        fit(VGroup(rs, c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        b = hl(rs.lines[2], YELLOW)
        self.L(0, FadeIn(rs, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(c, shift=UP * 0.2), swap(b, hl(c.lines[1], RED)))
        self.L(2, Indicate(c.lines[1], color=RED))
        self.L(3, FadeIn(tm), show(tm, 1, 2), swap(b, hl(tm.lines[1], GREEN)))
        self.L(4, show(tm, 2, 3), swap(b, hl(tm.lines[2], RED)))
        n = chip("reserve once, with the final size", GREEN, 20)
        n.next_to(c, RIGHT, buff=0.3)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
            n.align_to(c, DOWN)
        self.L(5, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- timing
TM_OUT = ["$ ./timing && ./timing && ./timing",
          "push_back, no reserve     112.24 ms",
          "reserve(n) + push_back     56.17 ms",
          "resize(n) + v[i] = i       38.77 ms",
          "push_back, no reserve     138.90 ms",
          "reserve(n) + push_back     52.57 ms",
          "resize(n) + v[i] = i       41.98 ms",
          "push_back, no reserve     127.79 ms",
          "reserve(n) + push_back     53.55 ms",
          "resize(n) + v[i] = i       42.70 ms"]


class Timing(Sec):
    SID = "timing"

    def body(self):
        t = title("Ten million ints, three ways")
        tm = term(TM_OUT, 20, head=ENV + "  (measured on a small VPS)")
        fit(tm)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 10))
        b = VGroup(*[hl(tm.lines[i], RED) for i in (1, 4, 7)])
        self.L(2, Create(b))
        self.L(3, swap(b, VGroup(*[hl(tm.lines[i], YELLOW) for i in (2, 5, 8)])))
        self.L(4, swap(b, VGroup(*[hl(tm.lines[i], GREEN) for i in (3, 6, 9)])))
        n = chip("one machine; the order is what matters", DIM, 20).next_to(tm, DOWN, buff=0.25)
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- clear / shrink
CS_OUT = ["$ ./reserve                  # middle lines",
          "after clear():         size=0 capacity=1000000",
          "after shrink_to_fit(): size=0 capacity=0"]
SW_SRC = ["c.clear();                          // capacity unchanged",
          "c.shrink_to_fit();                  // non-binding request (C++11)",
          "std::vector<int>().swap(c);         // the pre-C++11 idiom"]


class ClearShrink(Sec):
    SID = "clear_shrink"

    def body(self):
        t = title("Giving memory back")
        c = code(SW_SRC, 20, head="example (hand-written)")
        tm = term(CS_OUT, 20, head=ENV)
        n = chip("clear + refill in a loop: no allocator calls", GREEN, 20)
        fit(VGroup(c, tm, n).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = VGroup(hl(c.lines[0]), hl(tm.lines[1]))
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, FadeIn(n, shift=UP * 0.2))
        self.L(3, FadeOut(n), swap(b, hl(c.lines[1], YELLOW)))
        self.L(4, show(tm, 2, 3), swap(b, VGroup(hl(c.lines[1], GREEN), hl(tm.lines[2], GREEN))))
        self.L(5, swap(b, hl(c.lines[2], DIM)))


# ---------------------------------------------------------------- vector<bool>
VB_SRC = ["std::vector<bool> vb(1000);",
          "std::vector<char> vc(1000);",
          "auto r = vb[3];                 // not a bool&: a proxy object",
          "r = true;                       // sets the bit inside vb",
          "// bool* p = &vb[3];            // error: no bool to point at"]
VB_OUT = ["$ g++ -std=c++20 -O2 -Wall vbool.cpp -o vbool && ./vbool",
          "vector<bool>(1000): capacity=1024, packed into 16 words of 8 bytes",
          "vector<char>(1000): capacity=1000 bytes",
          "decltype(vb[3]) is bool&? 0   sizeof proxy = 16",
          "after r = true: vb[3] = 1"]


class VectorBool(Sec):
    SID = "vector_bool"

    def body(self):
        t = title("vector<bool> is not a vector of bools")
        c = code(VB_SRC, 19, head="demo/vbool.cpp (excerpt)")
        tm = term(VB_OUT, 19, head=ENV)
        n = chip("need real bools: vector<char>, or std::bitset<N>", GREEN, 20)
        fit(VGroup(c, tm, n).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        b = hl(c.lines[0])
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm), Create(b))
        self.L(1, Indicate(c.lines[0], color=BLUE))
        self.L(2, show(tm, 1, 3), swap(b, VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[2]))))
        self.L(3, show(tm, 3, 4), swap(b, VGroup(hl(c.lines[2], RED), hl(tm.lines[3], RED))))
        self.L(4, show(tm, 4, 5), swap(b, VGroup(hl(VGroup(*c.lines[3:5]), YELLOW), hl(tm.lines[4], YELLOW))))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- checklist
class Checklist(Sec):
    SID = "checklist"

    def body(self):
        t = title("Practical rules")
        items = [("no pointers or iterators across growth: keep an index", RED),
                 ("know the size? reserve once. Never reserve(size()+1)", YELLOW),
                 ("resize for elements, reserve for room", BLUE),
                 ("element types: noexcept move constructor", GREEN),
                 ("erase via the returned iterator or std::erase_if;\ndebug with -D_GLIBCXX_ASSERTIONS and ASan", PURPLE)]
        g = VGroup(*[VGroup(T("•", 28, col), T(s, 23, FG)).arrange(RIGHT, buff=0.25, aligned_edge=UP) for s, col in items])
        fit(g.arrange(DOWN, buff=0.32, aligned_edge=LEFT))
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("layout", "three pointers: start, finish, end_of_storage", BLUE),
                ("push_back", "compare + construct; full: capacity doubles", YELLOW),
                ("amortized", "geometric growth: ~1 relocation per push", GREEN),
                ("invalidation", "reallocation: all; insert/erase: from there on", RED),
                ("capacity", "reserve exact, once; clear keeps; shrink may free", PURPLE)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.8, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  cpp16: templates, instantiation and nm -C", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
