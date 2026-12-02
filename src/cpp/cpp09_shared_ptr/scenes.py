"""cpp09 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, libstdc++ 13, gdb 15.1, valgrind 3.22).
Source excerpts are from the installed libstdc++ 13 headers. Shortened output
says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, libstdc++ 13)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, then place it
    under the title, centred."""
    if g.width > w:
        g.scale_to_fit_width(w)
    top = (t.get_bottom()[1] - buff) if t is not None else 3.3
    if g.height > top - bottom:
        g.scale_to_fit_height(top - bottom)
    g.move_to([0, top - g.height / 2, 0])
    return g


def reveal(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def stack(*mobs, buff=0.25):
    return VGroup(*mobs).arrange(DOWN, buff=buff, aligned_edge=LEFT)


def below(n, g, buff=0.25):
    """Put n under g, but never into the subtitle zone."""
    n.next_to(g, DOWN, buff=buff)
    if n.get_bottom()[1] < BOTTOM:
        n.shift(UP * (BOTTOM - n.get_bottom()[1]))
    return n


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  09", 20, BLUE, weight="BOLD")
        big = T("shared_ptr and weak_ptr", 58, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        prev = chip("cpp08: unique_ptr, one owner, zero cost", DIM, 22)
        many = chip("cache entries · graph nodes · shared connections", GREEN, 22)
        topics = VGroup(*[chip(s, YELLOW, 20) for s in ("control block", "atomic counts", "make_shared", "cycles")])
        topics.arrange(RIGHT, buff=0.3)
        how = T("libstdc++ source  ·  gdb  ·  counting allocations  ·  a leak on purpose", 22, FG)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  libstdc++ 13  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, prev, many, topics, how, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(prev))
        self.L(1, FadeIn(many, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.4))
        self.L(3, FadeIn(how, shift=UP * 0.2))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- model
class Model(Sec):
    SID = "model"

    def body(self):
        t = title("Shared ownership")
        self.add(t)
        obj = box("Widget", 2.8, 1.1, GREEN, 28)
        owners = VGroup(*[box(n, 2.2, 0.8, BLUE, 24) for n in ("shared_ptr a", "shared_ptr b", "shared_ptr c")])
        owners.arrange(RIGHT, buff=0.6)
        wk = box("weak_ptr w", 2.2, 0.8, PURPLE, 24)
        top = VGroup(owners, wk).arrange(RIGHT, buff=1.0)
        g = VGroup(top, obj).arrange(DOWN, buff=1.4)
        rule = chip("one owner you can name? use unique_ptr: cheaper and clearer", YELLOW, 20)
        allg = VGroup(g, rule).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.5)
        arrs = VGroup(*[arrow(o, obj, BLUE, how="down") for o in owners])
        warr = arrow(wk, obj, PURPLE, how="down")
        warr.set_opacity(0.6)
        self.L(0, FadeIn(obj), LaggedStart(*[FadeIn(o) for o in owners], lag_ratio=0.2, run_time=1.0),
               LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.2, run_time=1.0))
        self.L(1, Indicate(owners[2], color=RED), FadeOut(arrs[2]), FadeOut(owners[2]))
        self.L(2, [FadeOut(owners[0]), FadeOut(owners[1]), FadeOut(arrs[0]), FadeOut(arrs[1])],
               obj[0].animate.set_stroke(RED))
        self.L(3, FadeIn(wk), GrowArrow(warr))
        self.L(4, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- counts: code
COUNTS = ["struct Widget {",
          "    int id;",
          '    explicit Widget(int i) : id(i) { std::printf("  Widget(%d) constructed\\n", id); }',
          '    ~Widget() { std::printf("  Widget(%d) destroyed\\n", id); }',
          "};",
          "int main() {",
          "    // prints sizeof unique_ptr, shared_ptr, weak_ptr",
          "    auto a = std::make_shared<Widget>(1);         // use_count 1",
          "    {",
          "        auto b = a;                // copy: one more owner",
          "        auto c = std::move(b);     // move: same owners, b is now empty",
          "    }                              // c destroyed here",
          "    std::weak_ptr<Widget> w = a;   // an observer: not an owner",
          "    a.reset();                     // last owner gone",
          "    // prints w.expired() and whether w.lock() is null",
          "}"]


class CountsCode(Sec):
    SID = "counts_code"

    def body(self):
        t = title("The running example")
        c = code(COUNTS, 19, head="demo/counts.cpp (excerpt, printf lines replaced by comments)")
        fit(c, t)
        self.add(t)
        b = hl(VGroup(*c.lines[0:5]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(c.lines[7], GREEN)))
        self.L(2, swap(b, hl(VGroup(*c.lines[8:12]), YELLOW)))
        self.L(3, swap(b, hl(c.lines[12], PURPLE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[13:15]), RED)))
        self.L(5, swap(b, hl(c.lines[6], BLUE)))


# ---------------------------------------------------------------- counts: run
COUNTS_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra counts.cpp -o counts && ./counts",
              "sizeof unique_ptr 8, shared_ptr 16, weak_ptr 16",
              "  Widget(1) constructed",
              "a            : use_count 1",
              "b = a        : use_count 2",
              "c = move(b)  : use_count 2, b is null",
              "after scope  : use_count 1",
              "weak w = a   : use_count 1, expired 0",
              "  Widget(1) destroyed",
              "a.reset()    : expired 1, lock() is null"]


class CountsRun(Sec):
    SID = "counts_run"

    def body(self):
        t = title("Copies add owners, moves do not")
        r = term(COUNTS_RUN, 22, head=ENV)
        fit(r, t)
        reveal(r, 2)
        self.add(t)
        b = hl(r.lines[1], YELLOW)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(b))
        self.L(1, show(r, 2, 4), swap(b, hl(r.lines[3], GREEN)))
        self.L(2, [show(r, 4, 5), swap(b, hl(r.lines[4], GREEN))])
        self.L(3, show(r, 5, 6), swap(b, hl(r.lines[5], BLUE)))
        self.L(4, show(r, 6, 7), swap(b, hl(r.lines[6], GREEN)))
        self.L(5, show(r, 7, 10), swap(b, hl(VGroup(*r.lines[7:10]), PURPLE)))


# ---------------------------------------------------------------- layout picture
class Layout(Sec):
    SID = "layout"

    def body(self):
        t = title("Inside the 16 bytes")
        self.add(t)

        def sp(name):
            cl = VGroup(box("object ptr", 2.3, 0.7, BLUE, 20), box("control ptr", 2.3, 0.7, YELLOW, 20)).arrange(RIGHT, buff=0)
            return VGroup(T(name, 20, DIM), cl).arrange(DOWN, buff=0.1)

        a = sp("shared_ptr a  (16 bytes)")
        b = sp("shared_ptr b")
        sps = VGroup(a, b).arrange(DOWN, buff=0.5)
        obj = box("Widget", 2.6, 1.0, GREEN, 26, sub="what get() returns")
        rows = ["vtable ptr", "use count", "weak count", "deleter, allocator", "(object or ptr to it)"]
        cb_rows = VGroup(*[box(s, 3.6, 0.55, YELLOW if i in (1, 2) else DIM, 19) for i, s in enumerate(rows)])
        cb_rows.arrange(DOWN, buff=0)
        cb = VGroup(T("control block (heap)", 20, YELLOW), cb_rows).arrange(DOWN, buff=0.1)
        right = VGroup(obj, cb).arrange(DOWN, buff=0.5)
        g = VGroup(sps, right).arrange(RIGHT, buff=2.2)
        note = chip("the deleter lives in the control block: not part of the shared_ptr type", PURPLE, 20)
        allg = VGroup(g, note).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.35)
        oa = arrow(a[1][0], obj, BLUE)
        ca = arrow(a[1][1], cb_rows, YELLOW)
        ob = arrow(b[1][0], obj, BLUE)
        cbb = arrow(b[1][1], cb_rows, YELLOW)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        self.L(1, FadeIn(obj), GrowArrow(oa))
        self.L(2, FadeIn(cb), GrowArrow(ca))
        self.L(3, Indicate(cb_rows, color=YELLOW))
        self.L(4, Indicate(cb_rows[1], color=GREEN), Indicate(cb_rows[2], color=PURPLE))
        self.L(5, FadeIn(b, shift=UP * 0.2), GrowArrow(ob), GrowArrow(cbb))
        self.L(6, FadeIn(note, shift=UP * 0.2), Indicate(cb_rows[3], color=PURPLE))


# ---------------------------------------------------------------- libstdc++ source
SRC = ["template<_Lock_policy _Lp = __default_lock_policy>",
       "  class _Sp_counted_base",
       "  : public _Mutex_base<_Lp>",
       "  {",
       "  public:",
       "    _Sp_counted_base() noexcept",
       "    : _M_use_count(1), _M_weak_count(1) { }",
       "    ...",
       "  private:",
       "    ...",
       "    _Atomic_word  _M_use_count;     // #shared",
       "    _Atomic_word  _M_weak_count;    // #weak + (#shared != 0)",
       "  };"]


class Source(Sec):
    SID = "source"

    def body(self):
        t = title("The control block in libstdc++")
        c = code(SRC, 22, head="/usr/include/c++/13/bits/shared_ptr_base.h:124-239 (excerpt)")
        trick = chip("the owners together hold one weak reference: the block outlives the object", GREEN, 20)
        g = VGroup(c, trick).arrange(DOWN, buff=0.35)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:3]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[5:7]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[10:12]), YELLOW)))
        self.L(4, swap(b, hl(c.lines[11], PURPLE)))
        self.L(5, FadeIn(trick, shift=UP * 0.2))


# ---------------------------------------------------------------- gdb
INSPECT = ["auto a = std::make_shared<Widget>();",
           "auto b = a;",
           "std::weak_ptr<Widget> w = a;",
           "return b->id + (w.expired() ? 1 : 0);   // break here (line 12)"]
GDB = ["$ gdb -q -batch -ex 'break 12' -ex run -ex 'p a' -ex 'disable pretty-printer' \\",
       "      -ex 'p a' -ex 'p *a._M_refcount._M_pi' ./inspect      # shortened",
       "$1 = std::shared_ptr<Widget> (use count 2, weak count 1) = {get() = 0x55555556c2c0}",
       "$2 = {<std::__shared_ptr<Widget, ...>> = {...,",
       "      _M_ptr = 0x55555556c2c0, _M_refcount = {_M_pi = 0x55555556c2b0}}, ...}",
       "$3 = {..., _vptr._Sp_counted_base = 0x555555558cd8",
       "      <vtable for std::_Sp_counted_ptr_inplace<Widget, std::allocator<void>, ...>+16>,",
       "      _M_use_count = 2, _M_weak_count = 2}"]


class Gdb(Sec):
    SID = "gdb"

    def body(self):
        t = title("Looking inside with gdb")
        c = code(INSPECT, 20, head="demo/inspect.cpp (main, excerpt)")
        r = term(GDB, 18, head="gdb 15.1  (output shortened: base classes elided)")
        g = stack(c, r)
        fit(g, t)
        reveal(r, 2)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]), BLUE)
        self.L(1, Create(b))
        self.L(2, FadeIn(r), show(r, 2, 3), swap(b, hl(r.lines[2], GREEN)))
        self.L(3, show(r, 3, 5), swap(b, hl(r.lines[4], YELLOW)))
        self.L(4, show(r, 5, 8), swap(b, hl(r.lines[7], PURPLE)))
        diff = chip("0x...c2c0 - 0x...c2b0 = 16 bytes: one allocation", GREEN, 20)
        below(diff, g)
        self.L(5, swap(b, hl(r.lines[6], GREEN)), FadeIn(diff, shift=UP * 0.2))


# ---------------------------------------------------------------- release
REL = ["void _M_release_last_use() noexcept",
       "{",
       "  _M_dispose();                    // destroy the object (deleter)",
       "  ...                              // memory barrier if needed",
       "  if (__gnu_cxx::__exchange_and_add_dispatch(&_M_weak_count,",
       "                                             -1) == 1)",
       "    _M_destroy();                  // free the control block",
       "}",
       " ",
       "// _M_release(), libstdc++ 13 fast path:",
       "if (__atomic_load_n(__both_counts, __ATOMIC_ACQUIRE) == __unique_ref)",
       "  {  // both counts are 1: no weak refs, last strong ref",
       "    _M_weak_count = _M_use_count = 0;",
       "    _M_dispose();",
       "    _M_destroy();",
       "    return;",
       "  }",
       "if (__gnu_cxx::__exchange_and_add_dispatch(&_M_use_count, -1) == 1)",
       "  _M_release_last_use_cold();"]


class Release(Sec):
    SID = "release"

    def body(self):
        t = title("When an owner lets go")
        c = code(REL, 18, head="bits/shared_ptr_base.h:172-193 and 317-355 (excerpt, simplified)")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[17:19]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[2], RED)))
        self.L(3, swap(b, hl(VGroup(*c.lines[4:7]), PURPLE)))
        self.L(4, swap(b, hl(VGroup(c.lines[2], c.lines[6]), GREEN)))
        self.L(5, swap(b, hl(VGroup(*c.lines[9:17]), BLUE)))


# ---------------------------------------------------------------- allocations
ALLOC_SRC = ["void* operator new(std::size_t n) {",
             "    void* p = std::malloc(n);",
             '    if (tracing) std::printf("    operator new(%zu) -> %p\\n", n, p);',
             "    return p;          // (+ bad_alloc check, and operator delete likewise)",
             "}",
             "struct Big { char data[1000]; /* ctor and dtor print */ };"]
ALLOC_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra alloc.cpp -o alloc && ./alloc",
             "shared_ptr<Big>(new Big):",
             "    operator new(1000) -> 0x578728c702c0",
             "    Big()",
             "    operator new(24) -> 0x578728c706b0",
             "    ~Big()",
             "    operator delete(0x578728c702c0, 1000)",
             "    operator delete(0x578728c706b0, 24)",
             "make_shared<Big>():",
             "    operator new(1016) -> 0x578728c706d0",
             "    Big()",
             "    ~Big()",
             "    operator delete(0x578728c706d0, 1016)"]


class Alloc(Sec):
    SID = "alloc"

    def body(self):
        t = title("Counting allocations")
        c = code(ALLOC_SRC, 19, head="demo/alloc.cpp (excerpt, simplified)")
        r = term(ALLOC_RUN, 19, head=ENV + "  # first two parts")
        g = stack(c, r, buff=0.2)
        fit(g, t)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(r), show(r, 1, 2), Indicate(c.lines[5], color=YELLOW))
        b = hl(VGroup(r.lines[2], r.lines[4]), YELLOW)
        self.L(2, show(r, 2, 5), Create(b))
        self.L(3, show(r, 5, 8), swap(b, hl(VGroup(*r.lines[5:8]), GREEN)))
        self.L(4, show(r, 8, 13), swap(b, hl(r.lines[9], GREEN)))
        n = chip("one allocation; the counts sit next to the object", GREEN, 20)
        n.next_to(r.lines[9], RIGHT, buff=0.6)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(5, FadeIn(n, shift=LEFT * 0.2))
        n2 = chip("recommended by the standard, not required; all known implementations do it", DIM, 18)
        n2.move_to(n).align_to(n, RIGHT)
        self.L(6, [FadeOut(n), FadeIn(n2)])


# ---------------------------------------------------------------- weak keeps the block
WEAK_SRC = ["std::weak_ptr<Big> w;",
            "{",
            "    auto p = std::make_shared<Big>();",
            "    w = p;",
            '    std::printf("    -- last shared_ptr goes away\\n");',
            "}",
            'std::printf("    -- weak_ptr goes away\\n");']
WEAK_RUN = ["$ ./alloc            # third part",
            "make_shared<Big>() with a weak_ptr that outlives it:",
            "    operator new(1016) -> 0x578728c706d0",
            "    Big()",
            "    -- last shared_ptr goes away",
            "    ~Big()",
            "    -- weak_ptr goes away",
            "    operator delete(0x578728c706d0, 1016)"]


class WeakBlock(Sec):
    SID = "weak_block"

    def body(self):
        t = title("make_shared: a weak_ptr keeps the memory")
        c = code(WEAK_SRC, 20, head="demo/alloc.cpp (excerpt)")
        r = term(WEAK_RUN, 20, head=ENV)
        g = VGroup(c, r).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g, t)
        reveal(r, 2)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[2:4]), BLUE)
        self.L(1, Create(b), FadeIn(r), show(r, 2, 4))
        self.L(2, show(r, 4, 6), swap(b, hl(r.lines[5], GREEN)))
        self.L(3, show(r, 6, 8), swap(b, hl(r.lines[7], RED)))
        n = chip("large T + long-lived weak_ptrs: prefer shared_ptr<T>(new T)", YELLOW, 20)
        below(n, g, 0.4)
        self.L(4, FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- threads
class Threads(Sec):
    SID = "threads"

    def body(self):
        t = title("What is thread-safe?")
        self.add(t)
        rows = [("control block: copies and destroys of different shared_ptrs", "safe", GREEN),
                ("the Widget itself", "your job: a mutex", RED),
                ("one shared_ptr variable assigned from two threads", "data race", RED),
                ("C++20: std::atomic<std::shared_ptr<T>>", "for that case", BLUE),
                ("use_count() in a multithreaded program", "only a snapshot", YELLOW)]
        g = VGroup()
        for s, v, c in rows:
            g.add(VGroup(T(s, 22, FG), chip(v, c, 20)))
        for r in g:
            r[1].next_to(r[0], RIGHT, buff=0.4)
        g.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        src = T("guarantees as stated on cppreference, std::shared_ptr", 16, DIM)
        allg = VGroup(g, src).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.5)
        self.L(0, 0.3)
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2), FadeIn(src))
        for i in range(1, 5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- single-threaded shortcut
ATOM = ["__attribute__((__always_inline__))",
        "inline bool",
        "__is_single_threaded() _GLIBCXX_NOTHROW",
        "{",
        "  ...",
        "  return ::__libc_single_threaded;",
        "  ...",
        "}",
        "inline void",
        "__atomic_add_dispatch(_Atomic_word* __mem, int __val)",
        "{",
        "  if (__is_single_threaded())",
        "    __atomic_add_single(__mem, __val);   // *__mem += __val",
        "  else",
        "    __atomic_add(__mem, __val);          // __atomic_fetch_add",
        "}"]
ASM = ["$ g++ -std=c++20 -O2 -S -masm=intel ... copy.cpp -o -   # directives removed",
       "_Z4copyRKSt10shared_ptrIiE:",
       "        movdqu  xmm0, XMMWORD PTR [rsi]",
       "        mov     rax, rdi",
       "        movups  XMMWORD PTR [rdi], xmm0",
       "        mov     rdx, QWORD PTR 8[rdi]",
       "        test    rdx, rdx",
       "        je      .L1",
       "        cmp     BYTE PTR __libc_single_threaded[rip], 0",
       "        je      .L3",
       "        add     DWORD PTR 8[rdx], 1",
       "        ret",
       ".L3:",
       "        lock add        DWORD PTR 8[rdx], 1",
       ".L1:",
       "        ret"]


class Single(Sec):
    SID = "single"

    def body(self):
        t = title("Atomic only when it has to be")
        a = code(ATOM, 18, head="/usr/include/c++/13/ext/atomicity.h:45-112 (excerpt)")
        src = code(["std::shared_ptr<int> copy(const std::shared_ptr<int>& p) {",
                    "    return p;", "}"], 18, head="demo/copy.cpp")
        r = term(ASM, 18, head=ENV)
        right = stack(src, r, buff=0.2)
        g = VGroup(a, right).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        b = hl(VGroup(*a.lines[2:8]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*a.lines[11:15]), YELLOW)))
        self.L(3, FadeIn(right, shift=LEFT * 0.2), swap(b, hl(VGroup(*r.lines[2:9]), BLUE)))
        self.L(4, swap(b, hl(r.lines[10], GREEN)))
        self.L(5, swap(b, hl(r.lines[13], RED)))


# ---------------------------------------------------------------- cost
COST_SRC = ["__attribute__((noipa)) int use(std::shared_ptr<int> p) { return *p; }",
            "__attribute__((noipa)) int use_ref(const std::shared_ptr<int>& p) { return *p; }",
            "// main: time 20,000,000 calls of each, then",
            "std::thread([] {}).join();   // the process is now multi-threaded",
            "// ... and time both again"]
COST_RUN = ["$ ./refcost && ./refcost",
            "__libc_single_threaded = 1",
            "  by value     :  9.62 ns/call",
            "  by const ref :  1.60 ns/call",
            "__libc_single_threaded = 0",
            "  by value     : 26.95 ns/call",
            "  by const ref :  2.75 ns/call",
            "__libc_single_threaded = 1",
            "  by value     : 10.92 ns/call",
            "  by const ref :  1.48 ns/call",
            "__libc_single_threaded = 0",
            "  by value     : 19.54 ns/call",
            "  by const ref :  1.41 ns/call"]


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What a copy costs", "measured on a small VPS (2 vCPU Xeon E5-2680 v4), noisy")
        c = code(COST_SRC, 18, head="demo/refcost.cpp (excerpt)")
        r = term(COST_RUN, 18, head=ENV + "  # two runs")
        g = stack(c, r, buff=0.2)
        fit(g, t)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:2]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[3], YELLOW)), FadeIn(r))
        self.L(3, show(r, 1, 13), swap(b, VGroup(hl(r.lines[2], GREEN), hl(r.lines[5], RED), hl(r.lines[11], RED))))
        self.L(4, swap(b, VGroup(hl(r.lines[3], BLUE), hl(r.lines[6], BLUE), hl(r.lines[9], BLUE), hl(r.lines[12], BLUE))))
        n = chip("each copy = two read-modify-writes on a shared cache line", YELLOW, 20)
        n.next_to(r, RIGHT, buff=0.3).align_to(r, DOWN)
        if n.get_right()[0] > 6.9:
            n.scale_to_fit_width(6.9 - r.get_right()[0] - 0.3).next_to(r, RIGHT, buff=0.3).align_to(r, DOWN)
        self.L(5, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- cycle
CYC = ["struct Parent {",
       "    std::string name;",
       "    std::shared_ptr<Child> child;",
       "    ~Parent() { std::printf(\"~Parent %s\\n\", name.c_str()); }",
       "};",
       "struct Child {",
       "    std::string name;",
       "    std::shared_ptr<Parent> parent;    // owns its parent: a cycle",
       "    ~Child() { std::printf(\"~Child %s\\n\", name.c_str()); }",
       "};",
       "int main() {",
       "    {",
       "        auto p = std::make_shared<Parent>(\"p\");",
       "        auto c = std::make_shared<Child>(\"c\");",
       "        p->child = c;",
       "        c->parent = p;",
       "        // print both use_counts",
       "    }",
       "    std::printf(\"end of scope\\n\");",
       "}"]
CYC_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra cycle.cpp -o cycle && ./cycle",
           "p.use_count 2, c.use_count 2",
           "end of scope"]


class Cycle(Sec):
    SID = "cycle"

    def body(self):
        t = title("A cycle")
        c = code(CYC, 17, head="demo/cycle.cpp (excerpt, constructors omitted)")
        r = term(CYC_RUN, 18, head=ENV)
        pb = box("Parent p", 2.4, 0.8, BLUE, 22)
        cb = box("Child c", 2.4, 0.8, GREEN, 22)
        pic = VGroup(pb, cb).arrange(DOWN, buff=1.4)
        right = VGroup(pic, r).arrange(DOWN, buff=0.5)
        g = VGroup(c, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g, t)
        reveal(r, 1)
        # arrows between the boxes, both ways, side by side
        down = arrow(pb, cb, BLUE, how="down").shift(LEFT * 0.4)
        up = arrow(cb, pb, GREEN, how="up").shift(RIGHT * 0.4)
        lp = T("local p", 18, DIM).next_to(pb, LEFT, buff=0.3)
        lc = T("local c", 18, DIM).next_to(cb, LEFT, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:10]), BLUE)
        self.L(1, Create(b), FadeIn(pb), FadeIn(cb))
        self.L(2, [swap(b, hl(VGroup(*c.lines[12:16]), YELLOW)), FadeIn(lp), FadeIn(lc)],
               [GrowArrow(down), GrowArrow(up)])
        self.L(3, FadeIn(r), show(r, 1, 2))
        self.L(4, swap(b, hl(c.lines[17], RED)), [FadeOut(lp), FadeOut(lc)])
        self.L(5, show(r, 2, 3), Indicate(pb, color=RED), Indicate(cb, color=RED))


# ---------------------------------------------------------------- valgrind
VG = ["$ valgrind --leak-check=full ./cycle 2>&1 | grep -E 'definitely lost|indirectly lost'",
      "128 (64 direct, 64 indirect) bytes in 1 blocks are definitely lost in loss record 2 of 2",
      "   definitely lost: 64 bytes in 1 blocks",
      "   indirectly lost: 64 bytes in 1 blocks"]


class CycleLeak(Sec):
    SID = "cycle_leak"

    def body(self):
        t = title("valgrind sees the leak", "valgrind 3.22")
        r = term(VG, 20, head=ENV + "  # pid prefix removed")
        lay = VGroup(*[box(s, w, 0.8, c, 20) for s, w, c in
                       (("header 16", 2.0, YELLOW), ("std::string 32", 3.6, BLUE), ("shared_ptr 16", 2.0, PURPLE))])
        lay.arrange(RIGHT, buff=0)
        layl = T("one make_shared block = 64 bytes", 20, DIM)
        layg = VGroup(layl, lay).arrange(DOWN, buff=0.15)
        note = chip("reference counting cannot collect cycles", RED, 22)
        g = VGroup(r, layg, note).arrange(DOWN, buff=0.45)
        fit(g, t, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(r.lines[1], RED)
        self.L(1, Create(b))
        self.L(2, FadeIn(layg, shift=UP * 0.2))
        self.L(3, swap(b, hl(VGroup(*r.lines[2:4]), YELLOW)))
        self.L(4, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- weak fix
WF = ["struct Child {",
      "    std::string name;",
      "    std::weak_ptr<Parent> parent;      // observes, does not own",
      "    ...",
      "};",
      "// in main, after linking:",
      "if (auto pp = c->parent.lock())",
      "    std::printf(\"child sees parent %s\\n\", pp->name.c_str());"]
WF_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra -DWEAK cycle.cpp -o cycle_weak && ./cycle_weak",
          "p.use_count 1, c.use_count 2",
          "child sees parent p",
          "~Parent p",
          "~Child c",
          "end of scope",
          "$ valgrind --leak-check=full ./cycle_weak 2>&1 | grep -E 'All heap blocks|definitely lost'",
          "All heap blocks were freed -- no leaks are possible"]


class WeakFix(Sec):
    SID = "weak_fix"

    def body(self):
        t = title("Break the cycle with weak_ptr")
        c = code(WF, 20, head="demo/cycle.cpp (-DWEAK, excerpt)")
        r = term(WF_RUN, 18, head=ENV)
        g = stack(c, r, buff=0.2)
        fit(g, t)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2], PURPLE)
        self.L(1, Create(b))
        self.L(2, FadeIn(r), show(r, 1, 2), swap(b, hl(r.lines[1], GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[6:8]), BLUE)), show(r, 2, 3))
        self.L(4, show(r, 3, 6), swap(b, hl(VGroup(*r.lines[3:6]), GREEN)))
        self.L(5, show(r, 6, 8), swap(b, hl(r.lines[7], GREEN)))


# ---------------------------------------------------------------- weak api
WA_BAD = ["if (!w.expired()) {",
          "    auto p = w.lock();   // may be null by now",
          "    p->use();            // another thread dropped the last owner",
          "}"]
WA_GOOD = ["if (auto p = w.lock()) {   // one atomic step",
           "    p->use();              // p keeps it alive here",
           "}"]


class WeakApi(Sec):
    SID = "weak_api"

    def body(self):
        t = title("Using a weak_ptr")
        self.add(t)
        bad = code(WA_BAD, 20, head="wrong (hand-written)")
        good = code(WA_GOOD, 20, head="right (hand-written)")
        row = VGroup(bad, good).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        r1 = chip("no operator* or ->: lock(), then test", BLUE, 20)
        r2 = chip("lock(): increment use count only if not zero (_M_add_ref_lock_nothrow)", YELLOW, 20)
        r3 = chip("uses: back pointers, observers, caches that must not keep entries alive", GREEN, 20)
        g = VGroup(r1, row, r2, r3).arrange(DOWN, buff=0.35)
        fit(g, t, buff=0.4)
        self.L(0, 0.3)
        self.L(1, FadeIn(r1, shift=UP * 0.2))
        self.L(2, FadeIn(bad, shift=UP * 0.2), FadeIn(good, shift=UP * 0.2))
        self.L(3, FadeIn(r2, shift=UP * 0.2))
        self.L(4, FadeIn(r3, shift=UP * 0.2))


# ---------------------------------------------------------------- shared_from_this
SELF = ["#ifdef FIXED",
        "struct Session : std::enable_shared_from_this<Session> {",
        "    std::shared_ptr<Session> self() { return shared_from_this(); }",
        "#else",
        "struct Session {",
        "    std::shared_ptr<Session> self() { return std::shared_ptr<Session>(this); }",
        "#endif",
        "    ~Session() { std::printf(\"~Session\\n\"); }",
        "};",
        "// main:",
        "std::vector<std::shared_ptr<Session>> pending;",
        "auto s = std::make_shared<Session>();",
        "pending.push_back(s->self());"]
SELF_RUN = ["$ g++ -std=c++20 -O1 -g -fsanitize=address self.cpp -o self && ./self   # grep'd",
            "s.use_count 1, pending[0].use_count 1",
            "~Session",
            "~Session",
            "ERROR: AddressSanitizer: attempting free on address which was not malloc()-ed",
            "SUMMARY: AddressSanitizer: bad-free ... in operator delete(void*, unsigned long)",
            "$ g++ -std=c++20 -O1 -g -fsanitize=address -DFIXED self.cpp -o self_fixed && ./self_fixed",
            "s.use_count 2, pending[0].use_count 2",
            "~Session"]


class Self(Sec):
    SID = "self"

    def body(self):
        t = title("A shared_ptr to this")
        c = code(SELF, 18, head="demo/self.cpp (excerpt)")
        r = term(SELF_RUN, 18, head=ENV + "  # shortened")
        g = stack(c, r, buff=0.2)
        fit(g, t)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[4:6]), RED)
        self.L(1, Create(b))
        self.L(2, FadeIn(r), show(r, 1, 2), swap(b, hl(r.lines[1], RED)))
        self.L(3, show(r, 2, 6), swap(b, hl(VGroup(*r.lines[2:6]), RED)))
        self.L(4, swap(b, hl(VGroup(*c.lines[1:3]), GREEN)))
        self.L(5, Indicate(c.lines[1], color=GREEN))
        self.L(6, show(r, 6, 9), swap(b, hl(VGroup(*r.lines[7:9]), GREEN)))


# ---------------------------------------------------------------- parameters
class Params(Sec):
    SID = "params"

    def body(self):
        t = title("Passing shared_ptr to functions")
        self.add(t)
        rows = [("void use(const Widget& w);", "only uses the object: does not care about ownership", GREEN),
                ("void keep(std::shared_ptr<Widget> w);", "may keep a copy: by value, then std::move it in", BLUE),
                ("void maybe(const std::shared_ptr<Widget>& w);", "might copy, usually does not", YELLOW),
                ("for (...) use_sp(sp);   // copies every time", "never in a hot loop: we measured the cost", RED)]
        g = VGroup()
        for sig, why, col in rows:
            s = code([sig], 20)
            g.add(VGroup(s, T(why, 20, col)).arrange(DOWN, buff=0.1, aligned_edge=LEFT))
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, t, buff=0.4)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = [("two control blocks for one object", "make_shared and shared_from_this"),
                 ("cycles of shared_ptr", "pick an owner; make the back edge a weak_ptr"),
                 ("\"shared_ptr makes the object thread-safe\"", "only the counts are"),
                 ("if (!w.expired()) w.lock()...", "lock once, then test the result"),
                 ("shared_ptr by default", "start with unique_ptr; it converts when needed")]
        g = VGroup()
        for i, (a, fix) in enumerate(items):
            row = VGroup(box(str(i + 1), 0.6, 0.6, RED, size=22), T(a, 22, FG), T("->  " + fix, 20, GREEN))
            row[1].next_to(row[0], RIGHT, buff=0.3)
            row[2].next_to(row[1], DOWN, buff=0.08, aligned_edge=LEFT)
            g.add(row)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t, buff=0.4)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        self.add(t)
        items = [("shared_ptr = object pointer + control block pointer (16 bytes)", BLUE),
                 ("use count 0: object dies  ·  weak count 0: block dies", GREEN),
                 ("make_shared: one allocation, but weak_ptrs keep the memory", YELLOW),
                 ("atomic counts (plain while single-threaded)  ·  cycles leak: use weak_ptr", PURPLE)]
        g = VGroup(*[chip(s, c, 22) for s, c in items]).arrange(DOWN, buff=0.3)
        nxt = T("Next in the C++ track: writing our own owning type, UniqueFd  (cpp10)", 24, FG)
        allg = VGroup(g, nxt).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.4)
        self.L(0, 0.2)
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
