"""cpp14 scenes. Terminal text is copied from real runs of demo/run.sh (small VPS,
Ubuntu 24.04, g++ 13.3, libstdc++ 13, x86-64). Shortened or re-wrapped output
says so in the panel head. libstdc++ code is from GCC 13.3 libsupc++/new_op.cc."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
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


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  14", 20, BLUE, weight="BOLD")
        big = T("new, delete and allocators", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = VGroup(chip("cpp13: undefined behaviour", DIM, 20), chip("+ where heap objects come from", GREEN, 20))
        prev.arrange(RIGHT, buff=0.3).next_to(bar, DOWN, buff=0.4)
        two = VGroup(chip("1. raw bytes", YELLOW, 22), chip("2. constructor", YELLOW, 22)).arrange(RIGHT, buff=0.4)
        two.next_to(prev, DOWN, buff=0.35)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("operator new in libstdc++", "count every allocation")])
        t1.arrange(RIGHT, buff=0.25).next_to(two, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, PURPLE, 20) for s in ("placement new", "alignas(64)", "allocators", "pmr")])
        t2.arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  libstdc++ 13  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.3)
        fit(VGroup(card, bar, prev, two, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in two], lag_ratio=0.4, run_time=1.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.4, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- two layers
class TwoLayers(Sec):
    SID = "two_layers"

    def body(self):
        t = title("A new expression does two jobs")
        self.add(t)
        expr = T("Widget* w = new Widget(1);", 30, FG, mono=True)
        s1 = box("operator new(sizeof(Widget))", 5.6, 0.9, YELLOW, size=22, sub="raw bytes, like malloc")
        s2 = box("Widget::Widget(1) in those bytes", 5.6, 0.9, GREEN, size=22, sub="now there is an object")
        newcol = VGroup(s1, s2).arrange(DOWN, buff=0.6)
        dexpr = T("delete w;", 30, FG, mono=True)
        d1 = box("w->~Widget()", 5.0, 0.9, GREEN, size=22, sub="destructor first")
        d2 = box("operator delete(w)", 5.0, 0.9, YELLOW, size=22, sub="then the bytes go back")
        delcol = VGroup(d1, d2).arrange(DOWN, buff=0.6)
        left = VGroup(expr, newcol).arrange(DOWN, buff=0.4)
        right = VGroup(dexpr, delcol).arrange(DOWN, buff=0.4)
        g = VGroup(left, right).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        note = chip("you can replace operator new, not the new expression", BLUE, 20)
        fit(VGroup(g, note).arrange(DOWN, buff=0.4))
        a1, a2 = arrow(s1, s2, how="down"), arrow(d1, d2, how="down")
        self.L(0, FadeIn(expr, shift=UP * 0.2))
        self.L(1, FadeIn(s1, shift=UP * 0.2))
        self.L(2, GrowArrow(a1), FadeIn(s2, shift=UP * 0.2))
        self.L(3, FadeIn(dexpr), FadeIn(d1), [GrowArrow(a2), FadeIn(d2)])
        self.L(4, Indicate(s1, color=YELLOW), Indicate(d2, color=YELLOW))
        self.L(5, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- Widget code
W_SRC = ["struct Widget {",
         "    int id;",
         "    explicit Widget(int i) : id(i) {",
         "        std::printf(\"  Widget(%d) at %p\\n\", i, static_cast<void*>(this));",
         "        if (i < 0) throw std::invalid_argument(\"negative id\");",
         "    }",
         "    ~Widget() { std::printf(\"  ~Widget(%d)\\n\", id); }",
         "    static void* operator new(std::size_t n) {",
         "        void* p = std::malloc(n);",
         "        std::printf(\"  Widget::operator new(%zu) -> %p\\n\", n, p);",
         "        if (!p) throw std::bad_alloc{};",
         "        return p;",
         "    }",
         "    static void operator delete(void* p) noexcept {",
         "        std::printf(\"  Widget::operator delete(%p)\\n\", p);",
         "        std::free(p);",
         "    }",
         "};",
         "int main() {",
         "    Widget* w = new Widget(1);   delete w;",
         "    try { Widget* bad = new Widget(-1); delete bad; } catch (...) {}",
         "}"]


class NewExprCode(Sec):
    SID = "new_expr_code"

    def body(self):
        t = title("Watching both steps")
        self.add(t)
        c = code(W_SRC, 17, head="demo/new_expr.cpp (shortened)")
        fit(c)
        b = hl(VGroup(*c.lines[7:17]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hl(VGroup(c.lines[8], c.lines[15]))))
        self.L(2, Transform(b, hl(VGroup(*c.lines[2:6]), GREEN)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[19:21]), PURPLE)))
        self.L(4, Transform(b, hl(VGroup(c.lines[7], c.lines[13]), YELLOW)))


# ---------------------------------------------------------------- Widget run
W_OUT = ["$ g++ -std=c++20 -O2 -Wall new_expr.cpp -o new_expr && ./new_expr",
         "new Widget(1):",
         "  Widget::operator new(4) -> 0x60fd084fc2c0",
         "  Widget(1) at 0x60fd084fc2c0",
         "delete w:",
         "  ~Widget(1)",
         "  Widget::operator delete(0x60fd084fc2c0)",
         "new Widget(-1):",
         "  Widget::operator new(4) -> 0x60fd084fc2c0",
         "  Widget(-1) at 0x60fd084fc2c0",
         "  Widget::operator delete(0x60fd084fc2c0)",
         "  caught: negative id"]


class NewExprRun(Sec):
    SID = "new_expr_run"

    def body(self):
        t = title("new and delete, step by step")
        self.add(t)
        tm = term(W_OUT, 21, head=ENV)
        n = chip("operator delete called by the compiler: no leak", GREEN, 20)
        g = VGroup(tm, n).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(tm, 1)
        b = hl(tm.lines[2], YELLOW)
        self.L(0, FadeIn(tm), show(tm, 1, 3), Create(b))
        self.L(1, show(tm, 3, 4), Transform(b, hl(tm.lines[3], GREEN)))
        self.L(2, show(tm, 4, 7), Transform(b, hl(VGroup(*tm.lines[5:7]), BLUE)))
        self.L(3, show(tm, 7, 10), Transform(b, hl(VGroup(*tm.lines[8:10]), YELLOW)))
        self.L(4, show(tm, 10, 12), Transform(b, hl(tm.lines[10], RED)))
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- libstdc++
NEWOP_SRC = ["_GLIBCXX_WEAK_DEFINITION void *",
             "operator new (std::size_t sz) _GLIBCXX_THROW (std::bad_alloc)",
             "{",
             "  void *p;",
             " ",
             "  /* malloc (0) is unpredictable; avoid it.  */",
             "  if (__builtin_expect (sz == 0, false))",
             "    sz = 1;",
             " ",
             "  while ((p = malloc (sz)) == 0)",
             "    {",
             "      new_handler handler = std::get_new_handler ();",
             "      if (! handler)",
             "        _GLIBCXX_THROW_OR_ABORT(bad_alloc());",
             "      handler ();",
             "    }",
             " ",
             "  return p;",
             "}"]


class Libstdcxx(Sec):
    SID = "libstdcxx"

    def body(self):
        t = title("The global operator new in libstdc++")
        self.add(t)
        c = code(NEWOP_SRC, 19, head="libstdc++-v3/libsupc++/new_op.cc  (GCC 13.3)")
        fit(c)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[5:8]))
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(c.lines[9], GREEN)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[11:14]), RED)))
        self.L(4, Transform(b, hl(c.lines[14], YELLOW)))
        self.L(5, Transform(b, hl(c.lines[0], PURPLE)))


# ---------------------------------------------------------------- replace
CNT_SRC = ["static std::size_t g_allocs = 0, g_bytes = 0;",
           " ",
           "void* operator new(std::size_t n) {",
           "    ++g_allocs;",
           "    g_bytes += n;",
           "    if (void* p = std::malloc(n ? n : 1))",
           "        return p;",
           "    throw std::bad_alloc{};",
           "}",
           "void operator delete(void* p) noexcept { std::free(p); }",
           "void operator delete(void* p, std::size_t) noexcept { std::free(p); }",
           " ",
           "struct Counter {   // prints the allocations made inside one scope",
           "    const char* what;",
           "    std::size_t a0 = g_allocs, b0 = g_bytes;",
           "    ~Counter() { std::printf(\"%-34s %4zu allocs %7zu bytes\\n\",",
           "                             what, g_allocs - a0, g_bytes - b0); }",
           "};"]


class Replace(Sec):
    SID = "replace"

    def body(self):
        t = title("Replacing the global operator new")
        self.add(t)
        c = code(CNT_SRC, 18, head="demo/count.cpp (excerpt, re-wrapped)")
        n = chip("run.sh: -Wno-mismatched-new-delete (G++ 13 false alarm here)", DIM, 18)
        g = VGroup(c, n).arrange(DOWN, buff=0.25)
        fit(g)
        b = hl(c.lines[2])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hl(VGroup(*c.lines[3:7]))))
        self.L(2, Transform(b, hl(VGroup(*c.lines[9:11]), GREEN)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[12:18]), PURPLE)))
        self.L(4, Indicate(c.lines[2], color=YELLOW))
        self.L(5, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- count results
CNT_OUT = ["$ ./count",
           "string, 15 chars                      0 allocs       0 bytes",
           "string, 16 chars                      1 allocs      17 bytes",
           "vector<int>: 1000 push_back          11 allocs    8188 bytes",
           "vector<int>: reserve + 1000 push      1 allocs    4000 bytes",
           "list<int>: 1000 push_back          1000 allocs   24000 bytes",
           "map<int,int>: 1000 inserts         1000 allocs   40000 bytes",
           "shared_ptr<int>(new int)              2 allocs      28 bytes",
           "make_shared<int>                      1 allocs      24 bytes",
           "function, captures 8 bytes            0 allocs       0 bytes",
           "function, captures 32 bytes           1 allocs      32 bytes",
           "pmr::vector<int>, 16 KiB on stack     0 allocs       0 bytes"]


class CountRun1(Sec):
    SID = "count_run1"

    def body(self):
        t = title("What the standard library allocates")
        self.add(t)
        tm = term(CNT_OUT, 20, head=ENV + "  (g++ -O2)")
        sso = VGroup(box("15 chars inside the object", 4.6, 0.7, GREEN, size=20),
                     box("16+ chars: heap buffer", 4.6, 0.7, YELLOW, size=20)).arrange(DOWN, buff=0.15)
        caps = VGroup(*[box(str(x), 0.75, 0.5, BLUE, size=16) for x in (1, 2, 4, 8, 16, "...", 1024)])
        caps.arrange(RIGHT, buff=0.08)
        g = VGroup(tm, VGroup(sso, caps).arrange(RIGHT, buff=0.6)).arrange(DOWN, buff=0.35)
        fit(g)
        reveal(tm, 1)
        b = hl(tm.lines[1], GREEN)
        self.L(0, FadeIn(tm), show(tm, 1, 2), Create(b))
        self.L(1, show(tm, 2, 3), Transform(b, hl(tm.lines[2], YELLOW)))
        self.L(2, FadeIn(sso, shift=UP * 0.2))
        self.L(3, show(tm, 3, 4), Transform(b, hl(tm.lines[3], BLUE)))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in caps], lag_ratio=0.2, run_time=1.5))
        self.L(5, show(tm, 4, 5), Transform(b, hl(tm.lines[4], GREEN)))


class CountRun2(Sec):
    SID = "count_run2"

    def body(self):
        t = title("Nodes, control blocks, small buffers")
        self.add(t)
        tm = term(CNT_OUT, 20, head=ENV + "  (g++ -O2)")
        fit(tm)
        reveal(tm, 5)
        self.add(tm)
        self.L(0, Indicate(VGroup(*tm.lines[1:5]), color=DIM, scale_factor=1.0))
        b = hl(tm.lines[5], YELLOW)
        self.L(1, show(tm, 5, 6), Create(b))
        self.L(2, show(tm, 6, 7), Transform(b, hl(tm.lines[6], YELLOW)))
        self.L(3, show(tm, 7, 8), Transform(b, hl(tm.lines[7], RED)))
        self.L(4, show(tm, 8, 9), Transform(b, hl(tm.lines[8], GREEN)))
        self.L(5, show(tm, 9, 11), Transform(b, hl(VGroup(*tm.lines[9:11]), PURPLE)))
        self.L(6, show(tm, 11, 12), Transform(b, hl(tm.lines[11], GREEN)))


# ---------------------------------------------------------------- why count
class CountWhy(Sec):
    SID = "count_why"

    def body(self):
        t = title("Why allocations matter")
        self.add(t)
        self.L(0, 0.3)
        items = VGroup(
            box("a call into malloc", 8.5, 0.85, YELLOW, size=24, sub="locks, free lists, sometimes the kernel"),
            box("scattered nodes", 8.5, 0.85, RED, size=24, sub="1000 list nodes, up to 1000 cache lines"),
            box("fragmentation", 8.5, 0.85, PURPLE, size=24, sub="many small blocks, scattered over the heap"),
            box("test: zero allocations on the hot path", 8.5, 0.85, GREEN, size=24, sub="with a counting operator new"),
        ).arrange(DOWN, buff=0.25)
        fit(items)
        for i in range(4):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))


# ---------------------------------------------------------------- placement new
PL_SRC = ["alignas(Point) std::byte buf[sizeof(Point)];   // raw storage, no object yet",
          " ",
          "Point* p = new (buf) Point(1.5, 2.5);          // construct in place",
          "std::printf(\"buf=%p p=%p same=%d\\n\", ...);",
          "p->~Point();                                   // destroy by hand, never delete",
          " ",
          "Point* q = std::construct_at(reinterpret_cast<Point*>(buf), 3.0, 4.0);",
          "std::destroy_at(q);"]
PL_OUT = ["$ g++ -std=c++20 -O2 -Wall placement.cpp -o placement && ./placement",
          "  Point(1.5, 2.5)",
          "buf=0x7ffed4aa6f30 p=0x7ffed4aa6f30 same=1",
          "  ~Point()",
          "  Point(3, 4)",
          "  ~Point()",
          "size=0 capacity=4"]


class Placement(Sec):
    SID = "placement"

    def body(self):
        t = title("Placement new: construction without allocation")
        self.add(t)
        c = code(PL_SRC, 19, head="demo/placement.cpp (excerpt)")
        tm = term(PL_OUT, 19, head=ENV)
        g = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g)
        reveal(tm, 1)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0])
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(c.lines[2], GREEN)))
        self.L(3, FadeIn(tm), show(tm, 1, 3), Transform(b, hl(tm.lines[2], GREEN)))
        self.L(4, show(tm, 3, 4), Transform(b, hl(c.lines[4], RED)))
        self.L(5, show(tm, 4, 6), Transform(b, hl(VGroup(*c.lines[6:8]), PURPLE)))
        self.tm = tm


class PlacementWhy(Sec):
    SID = "placement_why"

    def body(self):
        t = title("Where placement new lives")
        self.add(t)
        self.L(0, 0.3)
        cap = VGroup(*[box(s, 1.3, 0.7, c, size=18) for s, c in
                       (("built", GREEN), ("built", GREEN), ("raw", DIM), ("raw", DIM))]).arrange(RIGHT, buff=0)
        lab = T("std::vector: size 2, capacity 4", 20, BLUE).next_to(cap, UP, buff=0.15)
        out = T("size=0 capacity=4   (after reserve(4), from placement.cpp)", 18, DIM, mono=True)
        nxt = T("push_back: construct in the next raw slot", 20, YELLOW)
        others = VGroup(chip("std::optional", PURPLE, 20), chip("std::variant", PURPLE, 20),
                        chip("small buffers", PURPLE, 20)).arrange(RIGHT, buff=0.3)
        rules = VGroup(chip("big enough", RED, 20), chip("aligned", RED, 20),
                       chip("destroy before reuse or free", RED, 20)).arrange(RIGHT, buff=0.3)
        g = VGroup(VGroup(lab, cap), out, nxt, others, rules).arrange(DOWN, buff=0.4)
        fit(g)
        self.L(1, FadeIn(VGroup(lab, cap[0], cap[1], cap[2], cap[3])), FadeIn(out))
        self.L(2, FadeIn(nxt), Indicate(cap[2], color=YELLOW))
        self.L(3, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in others], lag_ratio=0.3, run_time=1.2))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in rules], lag_ratio=0.3, run_time=1.2))


# ---------------------------------------------------------------- arrays
MM_SRC = ["int* a = new int[10];",
          "delete a;                 // wrong: should be delete[] a"]
MM_OUT = ["$ g++ -std=c++20 -O2 -Wall mismatch.cpp -o mismatch",
          "mismatch.cpp:8:12: warning: 'void operator delete(void*, std::size_t)'",
          "  called on pointer returned from a mismatched allocation function",
          "  [-Wmismatched-new-delete]",
          "$ g++ -std=c++20 -O1 -g -fsanitize=address mismatch.cpp -o mismatch && ./mismatch",
          "==216723==ERROR: AddressSanitizer: alloc-dealloc-mismatch",
          "  (operator new [] vs operator delete) on 0x504000000010",
          "    #1 0x5cce58521304 in main .../demo/mismatch.cpp:8"]


class Arrays(Sec):
    SID = "arrays"

    def body(self):
        t = title("new[] pairs with delete[]")
        self.add(t)
        pairs = VGroup(chip("new  ->  delete", GREEN, 22), chip("new[]  ->  delete[]", GREEN, 22),
                       chip("malloc  ->  free", GREEN, 22)).arrange(RIGHT, buff=0.4)
        c = code(MM_SRC, 20, head="demo/mismatch.cpp (excerpt)")
        cookie = VGroup(box("count", 1.4, 0.6, YELLOW, size=18), *[box(f"T[{i}]", 1.0, 0.6, BLUE, size=18) for i in range(3)])
        cookie.arrange(RIGHT, buff=0)
        clab = T("Itanium ABI, types with destructors", 16, DIM).next_to(cookie, UP, buff=0.1)
        row = VGroup(c, VGroup(clab, cookie)).arrange(RIGHT, buff=0.6)
        tm = term(MM_OUT, 18, head=ENV + "  (re-wrapped, shortened)")
        g = VGroup(pairs, row, tm).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(tm, 0)
        self.L(0, FadeIn(pairs[0]), FadeIn(pairs[1]))
        self.L(1, FadeIn(c, shift=UP * 0.2), FadeIn(pairs[2]))
        self.L(2, Indicate(c.lines[1], color=RED))
        self.L(3, FadeIn(VGroup(clab, cookie), shift=UP * 0.2), Indicate(cookie[0], color=YELLOW))
        self.L(4, FadeIn(tm), show(tm, 0, 4))
        self.L(5, show(tm, 4, 8), Create(hl(VGroup(*tm.lines[5:7]), RED)))


# ---------------------------------------------------------------- failure
FAIL_SRC = ["const std::size_t n = 1ULL << 44;   // 2^44 ints = 64 TiB",
            "int* huge = new (std::nothrow) int[n];",
            "std::printf(\"nothrow new returned %p\\n\", static_cast<void*>(huge));",
            "try {",
            "    int* h2 = new int[n];",
            "    std::printf(\"got %p\\n\", static_cast<void*>(h2));",
            "    delete[] h2;",
            "} catch (const std::bad_alloc& e) {",
            "    std::printf(\"caught %s\\n\", e.what());",
            "}"]
FAIL_OUT = ["$ ./mismatch          # built with g++ -O2, no sanitizer",
            "nothrow new returned (nil)",
            "caught std::bad_alloc"]


class Failure(Sec):
    SID = "failure"

    def body(self):
        t = title("When allocation fails")
        self.add(t)
        c = code(FAIL_SRC, 19, head="demo/mismatch.cpp (excerpt)")
        tm = term(FAIL_OUT, 20, head=ENV)
        oc = chip("Linux overcommit: small requests rarely fail; the OOM killer acts instead", YELLOW, 18)
        g = VGroup(c, tm, oc).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(tm, 1)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[4:7]))
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(c.lines[1], YELLOW)))
        self.L(3, FadeIn(tm), show(tm, 1, 3), Transform(b, hl(c.lines[0], PURPLE)))
        self.L(4, FadeIn(oc, shift=UP * 0.2))
        lim = chip("bad_alloc: absurd sizes, or ulimit -v", RED, 20).next_to(tm, RIGHT, buff=0.4)
        if lim.get_right()[0] > 6.9:
            lim.shift(LEFT * (lim.get_right()[0] - 6.9))
        self.L(5, FadeIn(lim, shift=LEFT * 0.2))


# ---------------------------------------------------------------- alignment
AL_SRC = ["void* operator new(std::size_t n, std::align_val_t al) {",
          "    std::printf(\"  operator new(%zu, align_val_t{%zu})\\n\", n,",
          "                static_cast<std::size_t>(al));",
          "    if (void* p = std::aligned_alloc(static_cast<std::size_t>(al), n))",
          "        return p;",
          "    throw std::bad_alloc{};",
          "}",
          "struct Plain { double d[8]; };",
          "struct alignas(64) CacheLine { double d[8]; };"]
AL_OUT = ["$ g++ -std=c++20 -O2 -Wall -Wno-mismatched-new-delete align.cpp -o align && ./align",
          "__STDCPP_DEFAULT_NEW_ALIGNMENT__ = 16",
          "alignof(Plain) = 8, alignof(CacheLine) = 64",
          "new Plain:",
          "new CacheLine:",
          "  operator new(64, align_val_t{64})",
          "CacheLine address % 64 = 0"]


class Alignment(Sec):
    SID = "alignment"

    def body(self):
        t = title("Over-aligned types (C++17)")
        self.add(t)
        c = code(AL_SRC, 19, head="demo/align.cpp (excerpt, re-wrapped)")
        tm = term(AL_OUT, 19, head=ENV)
        g = VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g)
        reveal(tm, 1)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hl(tm.lines[1], YELLOW)
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 3), Transform(b, hl(c.lines[8], YELLOW)))
        self.L(3, Transform(b, hl(c.lines[0], GREEN)))
        self.L(4, show(tm, 3, 7), Transform(b, hl(VGroup(*tm.lines[5:7]), GREEN)))
        self.L(5, Transform(b, hl(c.lines[3], PURPLE)))


# ---------------------------------------------------------------- elision
EL_O2 = ["$ g++ -std=c++20 -O2 ... align.cpp -o align && ./align   # shortened",
         "new Plain:",
         "new CacheLine:",
         "  operator new(64, align_val_t{64})"]
EL_O0 = ["$ g++ -std=c++20 -O0 align.cpp -o align && ./align   # shortened",
         "new Plain:",
         "  operator new(64)",
         "new CacheLine:",
         "  operator new(64, align_val_t{64})"]
EL_SRC = ["Plain* a = new Plain;          // never used",
          "CacheLine* b = new CacheLine;",
          "std::printf(\"CacheLine address %% 64 = %zu\\n\",",
          "            reinterpret_cast<std::uintptr_t>(b) % 64);",
          "delete a;",
          "delete b;"]


class Elision(Sec):
    SID = "elision"

    def body(self):
        t = title("The allocation that disappeared")
        self.add(t)
        a = term(EL_O2, 19, head="-O2")
        b0 = term(EL_O0, 19, head="-O0")
        row = VGroup(a, b0).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        c = code(EL_SRC, 19, head="demo/align.cpp main() (excerpt)")
        q = chip("[expr.new], since C++14: calls to replaceable allocation functions may be omitted", BLUE, 17)
        g = VGroup(row, c, q).arrange(DOWN, buff=0.3)
        fit(g)
        h = hl(VGroup(a.lines[1], a.lines[2]), RED)
        self.L(0, FadeIn(a, shift=UP * 0.2), Create(h))
        self.L(1, FadeIn(b0, shift=UP * 0.2), Create(hl(b0.lines[2], GREEN)))
        self.L(2, FadeIn(c, shift=UP * 0.2), FadeIn(q))
        hc = hl(VGroup(c.lines[0], c.lines[4]), RED)
        self.L(3, Create(hc))
        self.L(4, Transform(hc, hl(VGroup(*c.lines[1:4]), GREEN)))
        n = chip("benchmarks: use the result", YELLOW, 20).move_to(q)
        self.L(5, [FadeOut(q), FadeIn(n)])


# ---------------------------------------------------------------- allocator
LA_SRC = ["template <class T>",
          "struct LogAlloc {",
          "    using value_type = T;",
          " ",
          "    LogAlloc() = default;",
          "    template <class U> LogAlloc(const LogAlloc<U>&) noexcept {}",
          " ",
          "    T* allocate(std::size_t n) {",
          "        std::printf(\"  allocate   %3zu x %2zu bytes\\n\", n, sizeof(T));",
          "        return static_cast<T*>(::operator new(n * sizeof(T)));",
          "    }",
          "    void deallocate(T* p, std::size_t n) noexcept {",
          "        std::printf(\"  deallocate %3zu x %2zu bytes\\n\", n, sizeof(T));",
          "        ::operator delete(p, n * sizeof(T));",
          "    }",
          "};",
          "template <class T, class U>",
          "bool operator==(const LogAlloc<T>&, const LogAlloc<U>&) { return true; }"]


class Allocator(Sec):
    SID = "allocator"

    def body(self):
        t = title("The allocator interface")
        self.add(t)
        c = code(LA_SRC, 18, head="demo/alloc.cpp (excerpt)")
        n = chip("std::allocator_traits: construct, destroy, ... defaults", BLUE, 18)
        g = VGroup(c, n).arrange(DOWN, buff=0.25)
        fit(g)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2])
        self.L(1, Create(b))
        self.L(2, Transform(b, hl(VGroup(*c.lines[7:11]), GREEN)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[11:15]), YELLOW)))
        self.L(4, Transform(b, hl(VGroup(c.lines[5], c.lines[17]), PURPLE)))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


AL_RUN = ["$ g++ -std=c++20 -O2 -Wall alloc.cpp -o alloc && ./alloc",
          "vector<int, LogAlloc<int>>, 9 push_back:",
          "  allocate     1 x  4 bytes",
          "  allocate     2 x  4 bytes",
          "  deallocate   1 x  4 bytes",
          "  allocate     4 x  4 bytes",
          "  deallocate   2 x  4 bytes",
          "  allocate     8 x  4 bytes",
          "  deallocate   4 x  4 bytes",
          "  allocate    16 x  4 bytes",
          "  deallocate   8 x  4 bytes",
          "  deallocate  16 x  4 bytes",
          "list<int, LogAlloc<int>>, 2 push_back:",
          "  allocate     1 x 24 bytes",
          "  allocate     1 x 24 bytes",
          "  deallocate   1 x 24 bytes",
          "  deallocate   1 x 24 bytes"]


class AllocatorRun(Sec):
    SID = "allocator_run"

    def body(self):
        t = title("Containers asking for memory")
        self.add(t)
        tm = term(AL_RUN, 18, head=ENV)
        node = VGroup(box("next", 1.3, 0.6, BLUE, size=18), box("prev", 1.3, 0.6, BLUE, size=18),
                      box("int", 0.9, 0.6, GREEN, size=18), box("pad", 0.7, 0.6, DIM, size=16)).arrange(RIGHT, buff=0)
        nlab = T("list node: 24 bytes", 18, YELLOW).next_to(node, UP, buff=0.1)
        rb = T("rebind: LogAlloc<int> -> LogAlloc<node>", 18, PURPLE)
        side = VGroup(VGroup(nlab, node), rb).arrange(DOWN, buff=0.4)
        g = VGroup(tm, side).arrange(RIGHT, buff=0.5)
        fit(g)
        reveal(tm, 1)
        self.L(0, FadeIn(tm), show(tm, 1, 2))
        self.L(1, show(tm, 2, 12))
        b = hl(VGroup(*tm.lines[3:5]), YELLOW)
        self.L(2, Create(b))
        self.L(3, show(tm, 12, 17), Transform(b, hl(VGroup(*tm.lines[13:15]), RED)), FadeIn(VGroup(nlab, node)))
        self.L(4, FadeIn(rb, shift=UP * 0.2))
        self.L(5, Indicate(rb, color=PURPLE))


# ---------------------------------------------------------------- pmr
PMR_SRC = ["std::byte buf[16384];",
           "std::pmr::monotonic_buffer_resource pool(buf, sizeof buf);",
           "std::pmr::vector<int> v(&pool);",
           "for (int i = 0; i < 1000; ++i) v.push_back(i);"]
PMR_OUT = ["pmr::vector<int>, 16 KiB on stack     0 allocs       0 bytes"]


class Pmr(Sec):
    SID = "pmr"

    def body(self):
        t = title("std::pmr: choose the memory at run time")
        self.add(t)
        c = code(PMR_SRC, 22, head="demo/count.cpp (excerpt)")
        tm = term(PMR_OUT, 20, head="./count  (last line)")
        stack = box("16 KiB buffer on the stack", 8.0, 0.8, GREEN, size=22)
        used = VGroup(*[Rectangle(width=w, height=0.5, color=YELLOW, fill_color=YELLOW, fill_opacity=0.3)
                        for w in (0.2, 0.4, 0.8, 1.6, 3.2)]).arrange(RIGHT, buff=0.05)
        lab = T("each growth takes the next chunk; nothing freed until the pool dies", 18, DIM)
        g = VGroup(c, tm, stack, used, lab).arrange(DOWN, buff=0.25)
        fit(g)
        used.align_to(stack, LEFT).shift(RIGHT * 0.1)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(hl(c.lines[2])))
        self.L(2, FadeIn(stack), LaggedStart(*[FadeIn(x) for x in used], lag_ratio=0.3, run_time=1.5))
        self.L(3, FadeIn(tm), Create(hl(tm.lines[0], GREEN)))
        self.L(4, FadeIn(lab, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = VGroup(
            box("mixing families", 8.8, 0.75, RED, size=22, sub="new/free, malloc/delete, new[]/delete"),
            box("delete after placement new", 8.8, 0.75, RED, size=22, sub="call the destructor; free storage its own way"),
            box("replacing new but not delete", 8.8, 0.75, YELLOW, size=22, sub="your memory reaches the default free"),
            box("benchmarking an elided allocation", 8.8, 0.75, YELLOW, size=22, sub="use the result"),
            box("raw new and delete at all", 8.8, 0.75, BLUE, size=22, sub="make_unique, make_shared, containers"),
        ).arrange(DOWN, buff=0.2)
        fit(items)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(items[i], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        self.add(t)
        pts = ["new = operator new (bytes) + constructor; delete = destructor + operator delete",
               "libstdc++: malloc in a loop, new_handler, bad_alloc; replaceable",
               "nodes allocate per element; vectors double; reserve, make_shared help",
               "placement new: construct in your storage; alignas types: align_val_t",
               "allocators: allocate/deallocate, rebind to nodes; pmr picks memory at run time"]
        cols = [BLUE, YELLOW, GREEN, PURPLE, RED]
        rows = VGroup(*[T("·  " + s, 22, c) for s, c in zip(pts, cols)]).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nxt = chip("next: cpp15  std::vector internals", BLUE, 22)
        g = VGroup(rows, nxt).arrange(DOWN, buff=0.5)
        fit(g)
        for i in range(5):
            self.L(i, FadeIn(rows[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
