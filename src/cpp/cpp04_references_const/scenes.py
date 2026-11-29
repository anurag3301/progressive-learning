"""cpp04 scenes. Terminal text is copied from real runs of demo/run.sh
(WSL2 Ubuntu 24.04, g++ 13.3). Long lines are shortened or wrapped and say so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, g++ 13.3)"


def hz(*a, **k):
    """hl() drawn above later-added panels (terminal backgrounds are opaque)."""
    return hl(*a, **k).set_z_index(5)


def reveal(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def below(mob, ref, buff=0.3):
    return mob.next_to(ref, DOWN, buff=buff)


def place(g, top=2.75, bottom=-2.5, maxw=13.4, x=0.0):
    """Fit a group into the content area under a one-line title and centre it."""
    if g.width > maxw:
        g.scale_to_fit_width(maxw)
    if g.height > top - bottom:
        g.scale_to_fit_height(top - bottom)
    g.move_to([x, top - g.height / 2, 0])
    return g


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  04", 20, BLUE, weight="BOLD")
        big = T("References and const correctness", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 1.6)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        c1 = VGroup(*[chip(s, YELLOW, 20) for s in ("alias", "binding rules", "dangling")]).arrange(RIGHT, buff=0.3)
        c2 = chip("AddressSanitizer", RED, 20)
        c3 = VGroup(*[chip(s, PURPLE, 20) for s in ("const pointers", "const members", "mutable", "const_cast")]).arrange(RIGHT, buff=0.3)
        row1 = VGroup(c1, c2).arrange(RIGHT, buff=0.3)
        rows = VGroup(row1, c3).arrange(DOWN, buff=0.35).next_to(bar, DOWN, buff=0.6)
        self.L(1, FadeIn(c1[0], shift=UP * 0.2))
        self.L(2, LaggedStart(FadeIn(c1[1], shift=UP * 0.2), FadeIn(c1[2], shift=UP * 0.2), lag_ratio=0.4))
        self.L(3, FadeIn(c2, shift=UP * 0.2))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in c3], lag_ratio=0.25, run_time=1.6))
        env = T("g++ 13.3  ·  Ubuntu 24.04 (WSL 2)  ·  x86-64  ·  all output is real", 20, GREEN)
        env.next_to(rows, DOWN, buff=0.5)
        self.L(5, FadeIn(env, shift=UP * 0.2))


class Alias(Sec):
    SID = "alias"

    def body(self):
        t = title("A reference is another name")
        c = code(["int a = 1, b = 2;",
                  "int& r = a;     // r is another name for a",
                  "r = 10;         // writes a: a == 10",
                  "int& e;         // error: must be initialised",
                  "r = b;          // copies 2 into a, r still names a"],
                 22, head="example (hand-written)")
        c.next_to(t, DOWN, buff=0.4).to_edge(LEFT, buff=0.5)
        obj = box("1", 1.6, 1.0, BLUE, size=36)
        nm = VGroup(T("a", 28, BLUE, mono=True), T("r", 28, YELLOW, mono=True)).arrange(RIGHT, buff=0.8)
        nm.next_to(obj, UP, buff=0.75)
        pic = VGroup(nm, obj)
        pic.next_to(c, DOWN, buff=0.2).set_x(0)
        a1 = arrow(nm[0], obj, how="down")
        a2 = arrow(nm[1], obj, how="down", color=YELLOW)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hz(c.lines[1])
        self.L(1, [Create(b), FadeIn(obj), FadeIn(nm[0]), GrowArrow(a1), FadeIn(nm[1]), GrowArrow(a2)])
        v10 = T("10", 36, FG).move_to(obj[1])
        self.L(2, Transform(b, hz(c.lines[2])), Transform(obj[1], v10))
        self.L(3, Transform(b, hz(c.lines[3], RED)))
        v2 = T("2", 36, FG).move_to(obj[1])
        self.L(4, Transform(b, hz(c.lines[4])), Transform(obj[1], v2), Indicate(a2, color=YELLOW))
        rule = T("always bound\nnever re-bound\nnever null", 26, YELLOW).next_to(pic, RIGHT, buff=1.2)
        self.L(5, FadeOut(b), FadeIn(rule, shift=LEFT * 0.2))


ASM = ["$ g++ -O2 -S refptr.cpp -o -     # directives removed",
       "_Z7inc_refRi:",
       "        endbr64",
       "        addl    $1, (%rdi)",
       "        ret",
       "_Z7inc_ptrPi:",
       "        endbr64",
       "        addl    $1, (%rdi)",
       "        ret"]


class Asm(Sec):
    SID = "asm"

    def body(self):
        t = title("What the machine sees")
        c = code(["void inc_ref(int& x) { ++x; }",
                  "void inc_ptr(int* x) { ++*x; }"], 20, head="demo/refptr.cpp (excerpt)")
        note = T("x arrives as an address\nin register rdi", 22, YELLOW)
        mang = T("Ri = reference to int\nPi = pointer to int", 20, FG, mono=True)
        std = T("not required by the standard,\nbut how compilers do it", 20, DIM)
        right = VGroup(c, note, mang, std).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        tm = term(ASM, 19, head=ENV)
        place(VGroup(tm, right).arrange(RIGHT, buff=0.5, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(tm, shift=UP * 0.2))
        b = VGroup(hz(VGroup(*tm.lines[2:5]), GREEN), hz(VGroup(*tm.lines[6:9]), GREEN))
        self.L(2, Create(b))
        self.L(3, FadeIn(note, shift=LEFT * 0.2))
        b2 = VGroup(hz(tm.lines[1]), hz(tm.lines[5]))
        self.L(4, Transform(b, b2), FadeIn(mang))
        self.L(5, FadeIn(std, shift=UP * 0.2))


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Reference or pointer?")
        ref = box("reference", 5.6, 2.6, YELLOW, size=28)
        ptr = box("pointer", 5.6, 2.6, BLUE, size=28)
        VGroup(ref, ptr).arrange(RIGHT, buff=0.6).next_to(t, DOWN, buff=0.4)
        for bx in (ref, ptr):
            bx[1].move_to(bx[0].get_top() + DOWN * 0.4)
        self.add(t)
        self.L(0, FadeIn(ref), FadeIn(ptr))
        rt = T("must exist\nbinding never changes\ne.g. function parameters", 22, FG).move_to(ref[0]).shift(DOWN * 0.3)
        self.L(1, FadeIn(rt, shift=UP * 0.2))
        pt = T("may be null (\"nothing\")\ncan be re-pointed\ne.g. optional links, arrays", 22, FG).move_to(ptr[0]).shift(DOWN * 0.3)
        self.L(2, FadeIn(pt, shift=UP * 0.2))
        w = chip("a reference member makes the class non-assignable", RED, 22)
        w.next_to(VGroup(ref, ptr), DOWN, buff=0.45)
        self.L(3, FadeIn(w, shift=UP * 0.2))
        o = chip("neither one says who owns the object  ->  cpp05", PURPLE, 22).next_to(w, DOWN, buff=0.3)
        self.L(4, FadeIn(o, shift=UP * 0.2))


class Binding(Sec):
    SID = "binding"

    def body(self):
        t = title("What can each reference bind to?")
        cols = ["lvalue\n(a)", "prvalue\n(42, a + 1)", "xvalue\n(std::move(a))"]
        rows = [("T&", ["yes", "no", "no"], YELLOW),
                ("const T&", ["yes", "yes", "yes"], GREEN),
                ("T&&", ["no", "yes", "yes"], BLUE)]
        cw, rh, lw = 2.9, 0.8, 2.6
        head = VGroup(*[T(c, 22, DIM) for c in cols])
        x0 = -3.6
        top = 1.5
        for i, h in enumerate(head):
            h.move_to([x0 + lw / 2 + cw * (i + 0.5), top, 0])
        grid = []
        for r, (name, vals, col) in enumerate(rows):
            y = top - 1.0 - rh * 1.15 * r
            lab = T(name, 26, col, mono=True).move_to([x0, y, 0])
            cs = VGroup()
            for i, v in enumerate(vals):
                cell = box(v, cw - 0.2, rh, GREEN if v == "yes" else RED, size=24)
                cell.move_to([x0 + lw / 2 + cw * (i + 0.5), y, 0])
                cs.add(cell)
            grid.append(VGroup(lab, cs))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(h, shift=DOWN * 0.2) for h in head], lag_ratio=0.3))
        self.L(1, FadeIn(grid[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(grid[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(grid[2], shift=RIGHT * 0.2))
        b = hz(VGroup(grid[0][1][1], grid[0][1][2]), RED)
        why = T("changing a temporary that is about to vanish is almost always a bug", 20, DIM)
        why.next_to(grid[2], DOWN, buff=0.5).set_x(0)
        self.L(4, Create(b), FadeIn(why))
        b2 = hz(grid[1], GREEN)
        self.L(5, Transform(b, b2))


BIND = ["int& r2 = 42;             // error: 42 is not an lvalue",
        "int& r3 = a + 1;          // error: a + 1 is a temporary",
        "const int& r4 = a + 1;    // ok: const& binds a temporary",
        "std::string& s1 = make(); // error"]
BERR = ["$ g++ -std=c++20 -c bind.cpp      # shortened and wrapped",
        "bind.cpp:7:15: error: cannot bind non-const lvalue reference",
        "    of type 'int&' to an rvalue of type 'int'",
        "bind.cpp:8:17: error: cannot bind non-const lvalue reference",
        "    of type 'int&' to an rvalue of type 'int'",
        "bind.cpp:10:27: error: cannot bind non-const lvalue reference",
        "    of type 'std::string&' {aka ...} to an rvalue of type 'std::string'"]


def cq(lines):
    """g++ prints curly quotes around names; restore them in the copied text."""
    import re
    return [lines[0]] + [re.sub(r"'([^']*)'", r"‘\1’", l) for l in lines[1:]]  # noqa


BERR = cq(BERR)


class BindErr(Sec):
    SID = "bind_err"

    def body(self):
        t = title("The compiler enforces it")
        c = code(BIND, 20, head="demo/bind.cpp, lines 7-10")
        tm = term(BERR, 18, head=ENV)
        place(VGroup(c, tm).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(tm))
        b = hz(c.lines[0], RED)
        self.L(1, Create(b), show(tm, 1, 3))
        b2 = hz(VGroup(*tm.lines[1:3]), YELLOW)
        self.L(2, Create(b2))
        self.L(3, [Transform(b, hz(c.lines[1], RED)), Transform(b2, hz(VGroup(*tm.lines[3:5]), YELLOW)), show(tm, 3, 5)])
        self.L(4, [Transform(b, hz(c.lines[3], RED)), Transform(b2, hz(VGroup(*tm.lines[5:7]), YELLOW)), show(tm, 5, 7)])
        self.L(5, FadeOut(b2), Transform(b, hz(c.lines[2], GREEN)))


class Extend(Sec):
    SID = "extend"

    def body(self):
        t = title("Lifetime extension")
        c = code(["std::string make() { return \"temporary\"; }",
                  "",
                  "const std::string& s = make();   // lives as long as s",
                  "std::string&& t = make();        // rvalue refs extend too",
                  "t += \"!\";",
                  "std::cout << s << \" \" << t << \"\\n\";"], 20, head="demo/extend.cpp (excerpt)")
        tm = term(["$ ./extend", "temporary temporary!"], 20, head=ENV)
        rule = T("bound directly to a reference -> lives as long as the reference", 24, GREEN)
        place(VGroup(rule, c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        q = T("why doesn't the temporary die at the ;  ?", 28, YELLOW).move_to([0, 1.0, 0])
        self.add(t)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        self.L(1, FadeOut(q), FadeIn(rule))
        b = hz(VGroup(c.lines[2], c.lines[3]))
        self.L(2, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(3, FadeIn(tm, shift=UP * 0.2), Transform(b, hz(tm.lines[1], GREEN)))
        c2 = code(["const std::string& first(const std::string& s) { return s; }",
                   "",
                   "const std::string& r = first(make());   // temporary dies at the ;",
                   "std::cout << r << \"\\n\";"], 20, head="demo/extend2.cpp (excerpt)")
        warn = T("only a direct binding extends", 26, YELLOW, weight="BOLD")
        a2 = term(["$ g++ -Wall -g -fsanitize=address extend2.cpp -o extend2 && ./extend2   # shortened",
                   "==7070==ERROR: AddressSanitizer: stack-use-after-scope on address 0x7d4d66200030 ...",
                   "READ of size 9 at 0x7d4d66200030 thread T0",
                   "    #2 0x55c1f70ec6da in main .../demo/extend2.cpp:9"], 18, head=ENV)
        place(VGroup(warn, c2, a2).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        self.L(4, [FadeOut(c), FadeOut(tm), FadeOut(b), FadeOut(rule)], FadeIn(warn))
        b3 = hz(c2.lines[2], RED)
        self.L(5, FadeIn(c2, shift=UP * 0.2), Create(b3))
        self.L(6, FadeIn(a2, shift=UP * 0.2), Transform(b3, hz(a2.lines[1], RED)))


LOCAL = ["int& bad() {",
         "    int x = 42;",
         "    return x;          // returns a reference to a dead local",
         "}",
         "",
         "int main() {",
         "    int& r = bad();",
         "    std::cout << r << \"\\n\";",
         "}"]
WARN = ["$ g++ -std=c++20 -Wall -O0 dangle_local.cpp -o dangle_local",
        "dangle_local.cpp: In function 'int& bad()':",
        "dangle_local.cpp:5:12: warning: reference to local variable 'x'",
        "    returned [-Wreturn-local-addr]          # wrapped",
        "    5 |     return x;          // returns a reference to a dead local",
        "      |            ^",
        "dangle_local.cpp:4:9: note: declared here"]


WARN = cq(WARN)


class Local(Sec):
    SID = "local"

    def body(self):
        t = title("Dangling: returning a local")
        c = code(LOCAL, 19, head="demo/dangle_local.cpp (excerpt)")
        c.next_to(t, DOWN, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hz(VGroup(*c.lines[1:3]))
        self.L(1, Create(b))
        b2 = hz(c.lines[6], RED)
        self.L(2, Transform(b, b2))
        tm = term(WARN, 18, head=ENV).next_to(t, DOWN, buff=0.3)
        self.L(3, [FadeOut(c), FadeOut(b)], FadeIn(tm, shift=UP * 0.2), Create(hz(VGroup(*tm.lines[2:4]), YELLOW)))
        n = T("-Wreturn-local-addr is on by default, even without -Wall", 22, FG).next_to(tm, DOWN, buff=0.4)
        self.L(4, FadeIn(n, shift=UP * 0.2))
        e = chip("treat it as an error", RED, 24).next_to(n, DOWN, buff=0.3)
        self.L(5, FadeIn(e, shift=UP * 0.2))


class LocalRun(Sec):
    SID = "local_run"

    def body(self):
        t = title("What actually happens")
        run = term(["$ ./dangle_local          # built with -O0",
                    "Segmentation fault (core dumped)",
                    "$ ./dangle_local2         # built with -O2",
                    "Segmentation fault (core dumped)"], 20, head=ENV)
        asm = term(["$ g++ -O2 -S dangle_local.cpp -o -   # bad() only, cfi removed",
                    "_Z3badv:",
                    ".LFB2057:",
                    "        endbr64",
                    "        xorl    %eax, %eax",
                    "        ret"], 20, head=ENV)
        left = VGroup(run, asm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        lab = T("returns 0:\na null reference", 24, YELLOW)
        lab2 = T("GCC's choice:\ncrash early", 24, GREEN)
        n = T("not a language guarantee:\nanother compiler may return\na real stack address", 20, DIM)
        ub = T("undefined behaviour:\nany outcome, even \"it works\"", 22, RED)
        right = VGroup(lab, lab2, n, ub).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        place(VGroup(left, right).arrange(RIGHT, buff=0.6, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(run, shift=UP * 0.2))
        self.L(1, FadeIn(asm, shift=UP * 0.2))
        b = hz(VGroup(*asm.lines[4:6]), YELLOW)
        self.L(2, Create(b), FadeIn(lab))
        self.L(3, FadeIn(lab2))
        self.L(4, FadeIn(n, shift=UP * 0.2))
        self.L(5, FadeIn(ub, shift=UP * 0.2))


VEC = ["std::vector<int> v{1, 2, 3};",
       "int& first = v[0];            // reference into the vector's buffer",
       "std::cout << \"capacity \" << v.capacity() << \"\\n\";",
       "v.push_back(4);               // full: reallocates, frees old buffer",
       "std::cout << \"capacity \" << v.capacity() << \"\\n\";",
       "std::cout << first << \"\\n\";   // reads freed memory"]


class Vec(Sec):
    SID = "vec"

    def body(self):
        t = title("Dangling: a vector that moves")
        c = code(VEC, 19, head="demo/vec_dangle.cpp (excerpt)")
        old = VGroup(*[box(str(v), 0.7, 0.6, BLUE, size=20) for v in (1, 2, 3)]).arrange(RIGHT, buff=0)
        new = VGroup(*[box(str(v), 0.7, 0.6, GREEN, size=20) for v in (1, 2, 3, 4, "", "")]).arrange(RIGHT, buff=0)
        VGroup(old, new).arrange(RIGHT, buff=1.0)
        ol = T("old buffer", 18, DIM).next_to(old, UP, buff=0.1)
        nl = T("new buffer (capacity 6)", 18, DIM).next_to(new, UP, buff=0.1)
        ref = T("first", 22, YELLOW, mono=True).next_to(old[0], DOWN, buff=0.6)
        bufs = VGroup(ol, old, nl, new, ref)
        tm = term(["$ ./vec_plain     # -O2", "capacity 3", "capacity 6", "386177036"], 19, head=ENV)
        row = VGroup(bufs, tm).arrange(RIGHT, buff=0.8)
        place(VGroup(c, row).arrange(DOWN, buff=0.35), bottom=-1.85)
        ra = arrow(ref, old[0], color=YELLOW, how="up")
        freed = T("freed", 22, RED, weight="BOLD").move_to(old)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hz(VGroup(*c.lines[0:2]))
        self.L(1, [Create(b), FadeIn(old), FadeIn(ol), FadeIn(ref), GrowArrow(ra)])
        self.L(2, [Transform(b, hz(c.lines[3])), FadeIn(new), FadeIn(nl)],
               [old.animate.set_opacity(0.3), FadeIn(freed)])
        reveal(tm, 3)
        self.L(3, FadeIn(tm, shift=LEFT * 0.2))
        self.L(4, show(tm, 3, 4), Transform(b, hz(tm.lines[3], RED)))
        n = chip("no warning, no crash: just a wrong value", RED, 22).next_to(row, DOWN, buff=0.25)
        self.L(5, FadeIn(n, shift=UP * 0.2))


ASAN = ["$ g++ -g -fsanitize=address vec_dangle.cpp -o vec_asan && ./vec_asan   # shortened",
        "==6181==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 ...",
        "READ of size 4 at 0x502000000010 thread T0",
        "    #0 0x5a0440bbe75c in main .../demo/vec_dangle.cpp:10",
        "freed by thread T0 here:",
        "    #0 0x7f40eeeff5e8 in operator delete(void*, unsigned long) ...",
        "    #5 0x5a0440bc060f in ... std::vector<int, ...>::_M_realloc_insert<int>(...) ...",
        "    #7 0x5a0440bbf86b in std::vector<int, ...>::push_back(int&&) ...",
        "    #8 0x5a0440bbe6c6 in main .../demo/vec_dangle.cpp:8",
        "previously allocated by thread T0 here:",
        "    #6 0x5a0440bbea0e in std::vector<int, ...>::vector(std::initializer_list<int>, ...) ...",
        "    #7 0x5a0440bbe5d8 in main .../demo/vec_dangle.cpp:5",
        "SUMMARY: AddressSanitizer: heap-use-after-free .../demo/vec_dangle.cpp:10 in main",
        "$ echo $?",
        "1"]


class Asan(Sec):
    SID = "asan"

    def body(self):
        t = title("AddressSanitizer catches it")
        tm = term(ASAN, 18, head=ENV + "   (paths and templates shortened)", max_h=5.6)
        tm.next_to(t, DOWN, buff=0.25).set_x(0)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 2), Create(b := hz(tm.lines[1], RED)))
        self.L(2, show(tm, 2, 4), Transform(b, hz(VGroup(*tm.lines[2:4]), YELLOW)))
        self.L(3, show(tm, 4, 9), Transform(b, hz(VGroup(*tm.lines[6:9]), YELLOW)))
        self.L(4, show(tm, 9, 12), Transform(b, hz(VGroup(*tm.lines[10:12]), YELLOW)))
        self.L(5, show(tm, 12, 15), Transform(b, hz(VGroup(*tm.lines[12:15]), GREEN)))


class AsanHow(Sec):
    SID = "asan_how"

    def body(self):
        t = title("How ASan knows")
        sh = term(["Shadow bytes around the buggy address:     # shortened",
                   "=>0x502000000000: fa fa[fd]fd fa fa fa fa fa fa fa fa fa fa fa fa",
                   "  Heap left redzone:       fa",
                   "  Freed heap region:       fd"], 19, head="ASan report, same run")
        prog = VGroup(*[box("", 0.45, 0.45, BLUE) for _ in range(8)]).arrange(RIGHT, buff=0)
        shad = box("1 shadow byte", 2.6, 0.5, PURPLE, size=18)
        lab = T("8 bytes of program memory", 18, DIM).next_to(prog, UP, buff=0.1)
        top = VGroup(VGroup(lab, prog), shad).arrange(RIGHT, buff=1.2)
        q = T("freed blocks wait in a quarantine before reuse", 21, FG)
        cost = T("cost: roughly 2x slower, more memory  ->  tests and debug builds", 21, YELLOW)
        fix = T("fix: keep an index, or take the reference after the last push_back", 21, GREEN)
        also = T("same trap: std::string, string_view, iterators, unordered_map rehash", 21, RED)
        place(VGroup(top, sh, q, cost, fix, also).arrange(DOWN, buff=0.25))
        sa = arrow(prog, shad, color=PURPLE)
        self.add(t)
        self.L(0, [FadeIn(lab), FadeIn(prog)], [GrowArrow(sa), FadeIn(shad)])
        b = hz(sh.lines[1], RED)
        self.L(1, FadeIn(sh, shift=UP * 0.2), Create(b))
        self.L(2, FadeIn(q, shift=UP * 0.2))
        self.L(3, FadeIn(cost, shift=UP * 0.2))
        self.L(4, FadeOut(b), FadeIn(fix, shift=UP * 0.2))
        self.L(5, FadeIn(also, shift=UP * 0.2))


PCONST = ["const int* p = &a;       // pointer to const int (same as int const*)",
          "int* const q = &a;       // const pointer to int",
          "p = &b;                  // ok: the pointer itself may change",
          "*p = 3;                  // error: the pointee is const through p",
          "*q = 3;                  // ok: the pointee is not const",
          "q = &b;                  // error: q itself is const"]
PERR = ["$ g++ -std=c++20 -c ptrconst.cpp     # shortened",
        "ptrconst.cpp:6:8: error: assignment of read-only location '* p'",
        "ptrconst.cpp:8:7: error: assignment of read-only variable 'q'"]


PERR = cq(PERR)


class PtrConst(Sec):
    SID = "ptrconst"

    def body(self):
        t = title("Pointer to const, const pointer")
        c = code(PCONST, 19, head="demo/ptrconst.cpp (excerpt)")
        tm = term(PERR, 19, head=ENV)
        rl = T("read right to left:  p is a pointer to a const int", 22, YELLOW)
        rl2 = T("q is a const pointer to an int", 22, YELLOW)
        rls = VGroup(rl, rl2).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        place(VGroup(c, rls, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        ew = T("const int  ==  int const      (west const / east const)", 22, PURPLE).move_to(rls).align_to(rls, LEFT)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hz(c.lines[0])
        self.L(1, Create(b), FadeIn(rl))
        self.L(2, Transform(b, hz(c.lines[1])), FadeIn(rl2))
        self.L(3, [FadeOut(b), FadeOut(rl), FadeOut(rl2)], FadeIn(ew))
        b = hz(c.lines[3], RED)
        self.L(4, FadeIn(tm), show(tm, 1, 2), Create(b))
        self.L(5, show(tm, 2, 3), Transform(b, VGroup(hz(c.lines[5], RED), hz(c.lines[4], GREEN))))


MEM = ["struct Counter {",
       "    int n = 0;",
       "    void bump() { ++n; }",
       "    int get() const {",
       "        static_assert(std::is_same_v<decltype(this), const Counter*>);",
       "        return n;",
       "    }",
       "    void oops() const { ++n; }          // error",
       "};",
       "const Counter c;",
       "c.get();                               // ok",
       "c.bump();                              // error"]
MERR = ["$ g++ -std=c++20 -c constmem.cpp     # shortened",
        "constmem.cpp:10:27: error: increment of member 'Counter::n' in read-only object",
        "constmem.cpp:16:11: error: passing 'const Counter' as 'this' argument",
        "    discards qualifiers [-fpermissive]          # wrapped"]


MERR = cq(MERR)


class Member(Sec):
    SID = "member"

    def body(self):
        t = title("const member functions")
        c = code(MEM, 18, head="demo/constmem.cpp (excerpt)")
        tm = term(MERR, 18, head=ENV)
        place(VGroup(c, tm).arrange(DOWN, buff=0.2, aligned_edge=LEFT))
        reveal(tm, 1)
        self.add(t)
        b = hz(c.lines[3])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, Transform(b, hz(c.lines[4], GREEN)))
        self.L(2, FadeIn(tm), show(tm, 1, 2), Transform(b, hz(c.lines[7], RED)))
        self.L(3, Transform(b, hz(VGroup(*c.lines[9:11]), GREEN)))
        self.L(4, show(tm, 2, 4), Transform(b, hz(c.lines[11], RED)))
        r = chip("doesn't modify the object?  mark it const", YELLOW, 24).move_to(tm)
        self.L(5, [FadeOut(tm), FadeOut(b)], FadeIn(r, shift=UP * 0.2))


OVL = ["int& operator[](int i) {",
       "    std::puts(\"non-const operator[]\");",
       "    return data[i];",
       "}",
       "const int& operator[](int i) const {",
       "    std::puts(\"const operator[]\");",
       "    return data[i];",
       "}",
       "void print(const Buffer& b) { std::printf(\"b[1] = %d\\n\", b[1]); }",
       "Buffer b;",
       "b[1] = 99;          // picks the non-const overload",
       "print(b);           // inside print, b is const"]


class Overload(Sec):
    SID = "overload"

    def body(self):
        t = title("Overloading on const")
        c = code(OVL, 18, head="demo/overload.cpp (excerpt)")
        tm = term(["$ ./overload", "non-const operator[]", "const operator[]", "b[1] = 99"], 20, head=ENV)
        n = T("std::vector does the same:\nconst vector -> const T&", 22, YELLOW)
        right = VGroup(tm, n).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        place(VGroup(c, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = VGroup(hz(c.lines[0]), hz(c.lines[4]))
        self.L(1, Create(b))
        self.L(2, Transform(b, VGroup(hz(c.lines[10], GREEN), hz(c.lines[0], GREEN))))
        self.L(3, Transform(b, VGroup(hz(c.lines[8], BLUE), hz(c.lines[4], BLUE))))
        self.L(4, FadeIn(tm), show(tm, 1, 4), FadeOut(b))
        self.L(5, FadeIn(n, shift=UP * 0.2))


CACHE = ["class Doc {",
         "    std::string text_;",
         "    mutable std::mutex m_;",
         "    mutable bool cached_ = false;",
         "    mutable std::size_t words_ = 0;",
         "public:",
         "    std::size_t words() const {",
         "        std::lock_guard<std::mutex> lock(m_);",
         "        if (!cached_) {",
         "            std::puts(\"counting...\");",
         "            /* count spaces into words_ */ cached_ = true;",
         "        }",
         "        return words_;",
         "    }",
         "};"]


class Mutable(Sec):
    SID = "mutable"

    def body(self):
        t = title("mutable: logical constness")
        c = code(CACHE, 18, head="demo/cache.cpp (excerpt, comments and counting loop elided)")
        tm = term(["$ ./cache", "counting...", "7 words", "7 words"], 20, head=ENV)
        n = T("bitwise const:\n  no bit changes\nlogical const:\n  the visible value\n  does not change", 20, FG)
        right = VGroup(tm, n).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        place(VGroup(c, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        self.add(t)
        q = T("a const function that must write a member?", 26, YELLOW).move_to([0, 1.0, 0])
        self.L(0, FadeIn(q))
        b = hz(VGroup(*c.lines[6:13]))
        self.L(1, FadeOut(q), FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(2, Transform(b, hz(VGroup(*c.lines[3:5]), GREEN)))
        self.L(3, FadeIn(tm, shift=LEFT * 0.2), Transform(b, hz(VGroup(*tm.lines[1:4]), GREEN)))
        self.L(4, Transform(b, VGroup(hz(c.lines[2], PURPLE), hz(c.lines[7], PURPLE))))
        self.L(5, FadeIn(n, shift=UP * 0.2))


class Threads(Sec):
    SID = "threads"

    def body(self):
        t = title("const and threads")
        doc = box("const Doc d", 3.4, 1.0, BLUE, size=24, sub="cache: empty")
        t1 = box("thread 1", 2.6, 0.8, YELLOW, size=22, sub="d.words()")
        t2 = box("thread 2", 2.6, 0.8, YELLOW, size=22, sub="d.words()")
        VGroup(t1, t2).arrange(DOWN, buff=0.6)
        g = VGroup(VGroup(t1, t2), doc).arrange(RIGHT, buff=2.5).next_to(t, DOWN, buff=0.5)
        a1, a2 = arrow(t1, doc), arrow(t2, doc)
        self.add(t)
        self.L(0, FadeIn(doc))
        rule = T("std library convention: concurrent calls to const members are safe", 22, GREEN)
        rule.next_to(g, DOWN, buff=0.45)
        self.L(1, [FadeIn(t1), FadeIn(t2), GrowArrow(a1), GrowArrow(a2)], FadeIn(rule))
        race = T("without the mutex: both see an empty cache,\nboth write words_  ->  data race", 22, RED)
        race.next_to(rule, DOWN, buff=0.3)
        self.L(2, Indicate(doc, color=RED), FadeIn(race))
        fix = chip("mutable member written in a const function  ->  mutex or atomic", YELLOW, 20)
        fix.next_to(race, DOWN, buff=0.3)
        self.L(3, FadeIn(fix, shift=UP * 0.2))
        use = T("good uses: caches, mutexes, statistics counters", 22, FG).next_to(fix, DOWN, buff=0.3)
        self.L(4, FadeIn(use))


CC1 = ["void legal(const int* p) {",
       "    int* q = const_cast<int*>(p);    // fine: the object is not const",
       "    *q = 5;",
       "}",
       "int plain = 1;",
       "legal(&plain);",
       "std::printf(\"plain = %d\\n\", plain);"]


class ConstCast(Sec):
    SID = "constcast"

    def body(self):
        t = title("const_cast")
        what = T("const_cast<T*>(p): removes const from a pointer or reference", 24, FG)
        c = code(CC1, 20, head="demo/constcast.cpp (excerpt)")
        tm = term(["$ ./cc2", "plain = 5"], 20, head=ENV + "   (first line)")
        use = T("use: old C APIs that forgot const", 22, YELLOW)
        warn = T("object defined const  ->\nwriting is undefined behaviour", 22, RED)
        notes = VGroup(use, warn).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        bottom = VGroup(tm, notes).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        place(VGroup(what, c, bottom).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(what))
        b = hz(VGroup(*c.lines[4:6]), GREEN)
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(2, Transform(b, hz(c.lines[1], GREEN)), FadeIn(tm, shift=UP * 0.2))
        self.L(3, FadeIn(use))
        self.L(4, FadeIn(warn, shift=UP * 0.2))


CC2 = ["const int global = 1;            // may live in read-only memory",
       "const int local = 1;",
       "int* p = const_cast<int*>(&local);",
       "*p = 2;                          // undefined behaviour",
       "std::printf(\"local = %d, *p = %d\\n\", local, *p);",
       "int* g = const_cast<int*>(&global);",
       "*g = 2;                          // undefined behaviour",
       "std::printf(\"global = %d\\n\", global);"]


class Ub(Sec):
    SID = "ub"

    def body(self):
        t = title("Writing to a const object")
        c = code(CC2, 18, head="demo/constcast.cpp (excerpt)")
        o0 = term(["$ ./cc0          # -O0", "plain = 5", "local = 1, *p = 2",
                   "Segmentation fault (core dumped)"], 19, head=ENV)
        o2 = term(["$ ./cc2          # -O2", "plain = 5", "local = 1, *p = 2", "global = 1"], 19, head=ENV)
        outs = VGroup(o0, o2).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        n = T("printed the constant 1 without reading memory", 20, YELLOW)
        place(VGroup(c, outs, n).arrange(DOWN, buff=0.25))
        self.add(t)
        b = hz(VGroup(*c.lines[1:5]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(o0), Transform(b, hz(o0.lines[2], RED)))
        self.L(2, FadeIn(n))
        self.L(3, Transform(b, VGroup(hz(VGroup(*c.lines[5:7]), RED), hz(o0.lines[3], RED))))
        self.L(4, FadeIn(o2, shift=LEFT * 0.2), Transform(b, hz(o2.lines[3], YELLOW)))
        self.L(5, FadeOut(n), Indicate(o0.lines[3], color=RED), Indicate(o2.lines[3], color=YELLOW))


class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("Habits")
        items = [("read-only, expensive to copy", "take const T&", GREEN),
                 ("returning a reference", "only to things that outlive the call", YELLOW),
                 ("references into containers", "not across reallocation", RED),
                 ("tests", "build with -fsanitize=address", BLUE),
                 ("members", "const by default; mutable for logical constness;\nconst_cast is a red flag", PURPLE)]
        g = VGroup()
        for a, d, col in items:
            r = VGroup(box(a, 4.8, 0.7, col, size=20), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT).next_to(t, DOWN, buff=0.3).to_edge(LEFT, buff=0.5)
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("reference", "an alias: bound once, never re-bound, a pointer underneath", YELLOW),
                ("binding", "T& binds lvalues; const T& binds temporaries (+ lifetime extension)", GREEN),
                ("dangling", "-Wreturn-local-addr for locals, ASan for the rest", RED),
                ("const members", "this is const T*; overload on it; mutable = logical const", BLUE),
                ("const_cast", "writing an object defined const is UB", PURPLE)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.9, 0.7, col, size=21), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT).next_to(t, DOWN, buff=0.3)
        if g.width > 13.4:
            g.scale_to_fit_width(13.4)
        g.set_x(0)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        nx = chip("Next  ·  cpp05: RAII and the rule of 0 / 3 / 5", BLUE, 22).next_to(g, DOWN, buff=0.35)
        self.L(5, FadeIn(nx, shift=UP * 0.2))
