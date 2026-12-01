"""rust02 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, rustc 1.75). Long compiler and sanitizer
lines are shortened, and the panel head says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, rustc 1.75)"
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


def rs(lines, size=20, head=None, **kw):
    return code(lines, size, head=head, language="rust", **kw)


def stack(*mobs, buff=0.25):
    return VGroup(*mobs).arrange(DOWN, buff=buff, aligned_edge=LEFT)


def bullets(items, size=24, color=FG, buff=0.28):
    g = VGroup(*[T(s, size, color) for s in items])
    return g.arrange(DOWN, buff=buff, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  02", 20, BLUE, weight="BOLD")
        big = T("Borrowing and lifetimes", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        prev = chip("rust01: one owner, assignment moves", DIM, 22)
        brw = chip("borrowing: look at it, or change it for a moment", GREEN, 22)
        topics = VGroup(*[chip(s, YELLOW, 20) for s in ("&T and &mut T", "the borrow rule", "lifetimes")])
        topics.arrange(RIGHT, buff=0.3)
        ex = T("running example: iterator invalidation  (C++ compiles it, Rust refuses)", 22, FG)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  rustc 1.75  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, prev, brw, topics, ex, env).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(prev))
        self.L(1, FadeIn(brw, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.2))
        self.L(3, FadeIn(ex, shift=UP * 0.2))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- two kinds
class TwoKinds(Sec):
    SID = "two_kinds"

    def body(self):
        t = title("Two kinds of reference")
        self.add(t)
        sh = box("&T   shared", 6.3, 1.6, BLUE, 30, sub="as many as you like; the value cannot change", subsize=18)
        mu = box("&mut T   exclusive", 6.3, 1.6, YELLOW, 30, sub="exactly one; the only way to reach the value", subsize=18)
        row = VGroup(sh, mu).arrange(RIGHT, buff=0.6)
        q = T('"At any given time, you can have either one mutable reference\n'
              'or any number of immutable references."', 24, FG)
        src = T("The Rust Programming Language, chapter 4.2", 16, DIM)
        quote = VGroup(q, src).arrange(DOWN, buff=0.12)
        x = chip("aliasing  XOR  mutability", PURPLE, 26)
        r2 = chip("rule 2: references must always be valid (never outlive the value)", GREEN, 20)
        g = VGroup(row, quote, x, r2).arrange(DOWN, buff=0.4)
        fit(g, t, buff=0.4)
        self.L(0, FadeIn(row[0], shift=UP * 0.2), FadeIn(row[1], shift=UP * 0.2))
        self.L(1, Indicate(sh, color=BLUE))
        self.L(2, Indicate(mu, color=YELLOW))
        self.L(3, FadeIn(quote, shift=UP * 0.2))
        self.L(4, FadeIn(x, shift=UP * 0.2))
        self.L(5, FadeIn(r2, shift=UP * 0.2))


# ---------------------------------------------------------------- C++ bug
CPP_BUG = ["#include <cstdio>",
           "#include <vector>",
           " ",
           "int main() {",
           "    std::vector<int> v{1, 2, 3, 4};",
           '    std::printf("size %zu, capacity %zu, data %p\\n", ...);',
           "    for (int x : v) {",
           "        if (x % 2 == 0)",
           "            v.push_back(x * 10);  // may reallocate",
           "    }",
           '    std::printf("size %zu, capacity %zu, data %p\\n", ...);',
           "}"]


class CppBug(Sec):
    SID = "cpp_bug"

    def body(self):
        t = title("The bug, in C++", "iterator invalidation")
        c = code(CPP_BUG, 20, head="demo/invalidate.cpp (printf arguments shortened)")
        ok = chip("g++ -Wall -Wextra: no warning", GREEN, 20)
        g = VGroup(c, ok).arrange(DOWN, buff=0.3)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(c.lines[4], c.lines[5]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[6:10]), YELLOW)))
        self.L(3, swap(b, hl(c.lines[8], RED)))
        self.L(4, FadeOut(b), FadeIn(ok, shift=UP * 0.2))


# ---------------------------------------------------------------- C++ run
RUN_PLAIN = ["$ g++ -std=c++20 -O1 -g -Wall -Wextra invalidate.cpp -o inval_cpp && ./inval_cpp",
             "size 4, capacity 4, data 0x5f2c794542b0",
             "size 7, capacity 8, data 0x5f2c794552e0"]
RUN_ASAN = ["$ g++ -std=c++20 -O1 -g -fsanitize=address invalidate.cpp -o inval_asan",
            "$ ./inval_asan 2>&1 | head -24          # shortened",
            "ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000018",
            "READ of size 4 at 0x502000000018 thread T0",
            "    #0 0x5f71a3d7aa2d in main .../invalidate.cpp:10",
            "0x502000000018 is located 8 bytes inside of 16-byte region",
            "freed by thread T0 here:",
            "    #0 0x769cdeeff5e8 in operator delete(void*, unsigned long)",
            "    #5 0x5f71a3d7b315 in ... std::vector<int>::_M_realloc_insert<int>(...)"]


class CppRun(Sec):
    SID = "cpp_run"

    def body(self):
        t = title("C++: it runs, and it is wrong")
        a = term(RUN_PLAIN, 19, head=ENV)
        s = term(RUN_ASAN, 19, head=ENV + "  # shortened")
        g = stack(a, s)
        fit(g, t)
        self.add(t)
        b = hl(VGroup(*a.lines[1:3]), GREEN)
        self.L(0, FadeIn(a, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(a.lines[2], YELLOW)))
        self.L(2, swap(b, hl(a.lines[2], RED)))
        self.L(3, FadeIn(s, shift=UP * 0.2), swap(b, hl(VGroup(*s.lines[2:5]), RED)))
        self.L(4, swap(b, hl(VGroup(*s.lines[6:9]), YELLOW)))
        self.L(5, swap(b, hl(s.lines[5], PURPLE)))


# ---------------------------------------------------------------- realloc picture
class Realloc(Sec):
    SID = "realloc"

    def body(self):
        t = title("What push_back did to the loop")
        self.add(t)
        old = cells([1, 2, 3, 4], w=1.0, h=0.8, size=26)
        old_l = T("old buffer: capacity 4", 20, DIM)
        new = cells([" "] * 8, w=1.0, h=0.8, color=GREEN, size=26)
        new_l = T("new buffer: capacity 8", 20, GREEN)
        oldg = VGroup(old_l, old).arrange(DOWN, buff=0.15)
        newg = VGroup(new_l, new).arrange(DOWN, buff=0.15)
        it = T("loop iterator", 20, YELLOW)
        g = VGroup(oldg, newg).arrange(DOWN, buff=1.5)
        quote = T('[vector.modifiers]: reallocation happens if the new size is greater than the old capacity,\n'
                  'and then all iterators and references to the elements are invalidated.', 20, FG)
        doc = chip("nothing in the type system stops it: the rule lives in the documentation", RED, 20)
        allg = VGroup(g, quote, doc).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.4)
        it.next_to(old[1], DOWN, buff=0.45)
        ia = arrow(it, old[1], YELLOW, how="up")
        self.L(0, FadeIn(oldg, shift=UP * 0.2))
        self.L(1, FadeIn(it), GrowArrow(ia))
        self.L(2, Indicate(old[1], color=YELLOW), FadeIn(newg, shift=DOWN * 0.2))
        tgt = [T(str(i + 1), 26, mono=True).move_to(new[i]) for i in range(4)]
        copies = [TransformFromCopy(old[i][1], tgt[i]) for i in range(4)]
        n20 = T("20", 26, GREEN, mono=True).move_to(new[4])
        self.L(3, LaggedStart(*copies, lag_ratio=0.2, run_time=1.4), FadeIn(n20),
               [old.animate.set_opacity(0.3), old_l.animate.set_color(RED)])
        it2 = it.copy().next_to(old[2], DOWN, buff=0.45)
        ia2 = arrow(it2, old[2], RED, how="up")
        uaf = T("use after free", 22, RED, weight="BOLD").next_to(it2, RIGHT, buff=0.3)
        # TEXT-OVERLAP note: uaf sits to the right of the moved iterator label
        self.L(4, [Transform(it, it2), Transform(ia, ia2)], FadeIn(uaf))
        self.L(5, FadeIn(quote, shift=UP * 0.2))
        self.L(6, FadeIn(doc, shift=UP * 0.2))


# ---------------------------------------------------------------- Rust bug
RS_BUG = ["fn main() {",
          "    let mut v = vec![1, 2, 3, 4];",
          "    for x in &v {",
          "        if x % 2 == 0 {",
          "            v.push(x * 10);",
          "        }",
          "    }",
          '    println!("{:?}", v);',
          "}"]
RS_BUG_ERR = ["$ rustc --edition 2021 invalidate.rs -o inval_rs",
              "error[E0502]: cannot borrow `v` as mutable",
              "              because it is also borrowed as immutable",
              " --> invalidate.rs:6:13",
              "4 |     for x in &v {",
              "  |              --",
              "  |              |",
              "  |              immutable borrow occurs here",
              "  |              immutable borrow later used here",
              "5 |         if x % 2 == 0 {",
              "6 |             v.push(x * 10); // mutable borrow while ...",
              "  |             ^^^^^^^^^^^^^^ mutable borrow occurs here"]


class RustBug(Sec):
    SID = "rust_bug"

    def body(self):
        t = title("The same loop in Rust")
        c = rs(RS_BUG, 20, head="demo/invalidate.rs (comments removed)")
        e = term(RS_BUG_ERR, 18, head=ENV + "  # wrapped, comment shortened")
        g = VGroup(c, e).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[2], BLUE)
        b2 = hl(c.lines[4], YELLOW)
        self.L(1, Create(b), Create(b2))
        self.L(2, FadeIn(e, shift=LEFT * 0.2), FadeOut(b), FadeOut(b2))
        h = hl(VGroup(*e.lines[4:9]), BLUE)
        self.L(3, Create(h))
        self.L(4, swap(h, hl(VGroup(*e.lines[10:12]), YELLOW)))
        n = chip("shared AND mutable at once: rejected", RED, 22).next_to(g, DOWN, buff=0.25)
        if n.get_bottom()[1] < BOTTOM:
            n.shift(UP * (BOTTOM - n.get_bottom()[1]))
        self.L(5, FadeOut(h), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- fixes
FIX = ["// 1. index loop: no borrow is held across the push",
       "let n = a.len();",
       "for i in 0..n {",
       "    if a[i] % 2 == 0 { a.push(a[i] * 10); }",
       "}",
       "// 2. collect first (shared borrow ends), then extend",
       "let extra: Vec<i32> = b.iter().filter(|x| *x % 2 == 0)",
       "                       .map(|x| x * 10).collect();",
       "b.extend(extra);",
       "// 3. build a new vector instead of mutating the one being read",
       "let d: Vec<i32> = c.iter().copied()",
       "    .chain(c.iter().filter(|x| *x % 2 == 0).map(|x| x * 10))",
       "    .collect();"]
FIX_RUN = ["$ rustc --edition 2021 fixes.rs -o fixes && ./fixes",
           "index loop : [1, 2, 3, 4, 20, 40]",
           "collect    : [1, 2, 3, 4, 20, 40]",
           "new vector : [1, 2, 3, 4, 20, 40]"]


class Fixes(Sec):
    SID = "fixes"

    def body(self):
        t = title("Three loops that compile")
        c = rs(FIX, 19, head="demo/fixes.rs (excerpt, reformatted)")
        r = term(FIX_RUN, 19, head=ENV)
        g = stack(c, r)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:5]), GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[1], YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:9]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[9:13]), GREEN)))
        self.L(5, FadeOut(b), FadeIn(r, shift=UP * 0.2))


# ---------------------------------------------------------------- alias
ARS = ["#[no_mangle]",
       "pub fn store_two(a: &mut i32, b: &mut i32) -> i32 {",
       "    *a = 1;",
       "    *b = 2;",
       "    *a",
       "}"]
ACPP = ["int store_two(int& a, int& b) {",
        "    a = 1;",
        "    b = 2;",
        "    return a;",
        "}"]
ARS_ASM = ["$ rustc -O --crate-type=lib --emit asm ... alias.rs   # shortened",
           "store_two:",
           "        mov     dword ptr [rdi], 1",
           "        mov     dword ptr [rsi], 2",
           "        mov     eax, 1"]
ACPP_ASM = ["$ g++ -O2 -S -masm=intel ... alias.cpp            # shortened",
            "_Z9store_twoRiS_:",
            "        mov     DWORD PTR [rdi], 1",
            "        mov     DWORD PTR [rsi], 2",
            "        mov     eax, DWORD PTR [rdi]"]
ARES_ASM = ["$ grep -A6 '^_Z18store_two_restrictRiS_:' alias_cpp.s",
            "_Z18store_two_restrictRiS_:    # int& __restrict a, b",
            "        mov     DWORD PTR [rdi], 1",
            "        mov     eax, 1",
            "        mov     DWORD PTR [rsi], 2"]


class Alias(Sec):
    SID = "alias"

    def body(self):
        t = title("What exclusivity buys the optimizer")
        cr = rs(ARS, 20, head="demo/alias.rs")
        cc = code(ACPP, 20, head="demo/alias.cpp (excerpt)")
        top = VGroup(cr, cc).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        ar = term(ARS_ASM, 18, head=ENV + "  # cfi lines removed")
        ac = term(ACPP_ASM, 18, head=ENV + "  # cfi, endbr64 removed")
        bot = VGroup(ar, ac).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        g = VGroup(top, bot).arrange(DOWN, buff=0.3)
        re = term(ARES_ASM, 18, head=ENV + "  # cfi, endbr64 removed")
        ar_w0 = ar.width
        fit(g, t)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(cr, shift=UP * 0.2))
        b = hl(cr.lines[1], YELLOW)
        self.L(2, Create(b))
        self.L(3, FadeIn(ar, shift=UP * 0.2), swap(b, hl(ar.lines[4], GREEN)))
        self.L(4, FadeIn(cc, shift=UP * 0.2), FadeIn(ac, shift=UP * 0.2),
               swap(b, hl(ac.lines[4], RED)))
        self.L(5, Indicate(cc.lines[2], color=RED))
        re.scale(ar.width / ar_w0).move_to(ar, aligned_edge=UP + LEFT)
        hre = hl(re.lines[3], GREEN)
        self.L(6, [FadeOut(ar), FadeOut(b), FadeIn(re)], Create(hre))


# ---------------------------------------------------------------- two &mut
MM = ["let mut s = String::from(\"hi\");",
      "let m1 = &mut s;",
      "let m2 = &mut s;",
      "m1.push('?');",
      "m2.push('?');"]
MM_ERR = ["$ rustc --edition 2021 --cfg mutmut borrows.rs -o borrows_bad",
          "error[E0499]: cannot borrow `s` as mutable more than once at a time",
          "  --> borrows.rs:20:18",
          "   |",
          "19 |         let m1 = &mut s;",
          "   |                  ------ first mutable borrow occurs here",
          "20 |         let m2 = &mut s;",
          "   |                  ^^^^^^ second mutable borrow occurs here",
          "21 |         m1.push('?');",
          "   |         -- first borrow later used here"]


class MutMut(Sec):
    SID = "mutmut"

    def body(self):
        t = title("Rule 1a: one &mut at a time")
        c = rs(MM, 22, head="demo/borrows.rs (excerpt, --cfg mutmut)")
        e = term(MM_ERR, 19, head=ENV)
        g = stack(c, e)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:5]), YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeOut(b), FadeIn(e, shift=UP * 0.2))
        h = hl(VGroup(*e.lines[4:10]), YELLOW)
        self.L(3, Create(h))
        self.L(4, swap(h, hl(VGroup(*e.lines[8:10]), GREEN)))


# ---------------------------------------------------------------- NLL
NLL = ["let mut s = String::from(\"hi\");",
       "let r = &s;",
       "println!(\"shared     : {}\", r);   // last use of r",
       "s.push('!');                       // r still in scope: fine",
       "println!(\"after push : {}\", s);"]
NLL_RUN = ["$ rustc --edition 2021 borrows.rs -o borrows && ./borrows",
           "two-phase  : [10, 20, 2]",
           "shared     : hi",
           "after push : hi!"]


class Nll(Sec):
    SID = "nll"

    def body(self):
        t = title("How long does a borrow last?", "non-lexical lifetimes (2018 edition)")
        c = rs(NLL, 22, head="demo/borrows.rs (excerpt)")
        r = term(NLL_RUN, 20, head=ENV)
        n = chip("a borrow ends at the last use of the reference, not at the closing brace", GREEN, 20)
        g = VGroup(c, r, n).arrange(DOWN, buff=0.3)
        fit(g, t)
        reveal(r, 1)
        r.lines[1].set_opacity(0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:4]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[3], GREEN)), FadeIn(r), show(r, 2, 4))
        self.L(3, swap(b, hl(c.lines[2], YELLOW)), FadeIn(n, shift=UP * 0.2))
        self.L(4, Indicate(n, color=GREEN))
        self.L(5, FadeOut(b), Indicate(c.lines[2], color=YELLOW))


# ---------------------------------------------------------------- two-phase
TP = ["let mut v = vec![10, 20];",
      "v.push(v.len());   // &mut v for push, &v for len",
      " ",
      "// written out by hand, it is the normal error:",
      "// let r = &mut v;",
      "// r.push(v.len());   // E0502"]


class TwoPhase(Sec):
    SID = "two_phase"

    def body(self):
        t = title("v.push(v.len())", "two-phase borrows")
        c = rs(TP, 22, head="demo/borrows.rs (excerpt; the last lines are hand-written, not run)")
        out = term(["$ ./borrows", "two-phase  : [10, 20, 2]"], 20, head=ENV + "  # shortened")
        s1 = box("1. reserve &mut v", 3.8, 1.0, DIM, 22, sub="acts like a shared borrow")
        s2 = box("2. evaluate v.len()", 3.8, 1.0, BLUE, 22, sub="&v: allowed")
        s3 = box("3. activate &mut v", 3.8, 1.0, YELLOW, 22, sub="now exclusive: push")
        steps = VGroup(s1, s2, s3).arrange(RIGHT, buff=0.6)
        g = VGroup(c, out, steps).arrange(DOWN, buff=0.35)
        fit(g, t)
        a1 = arrow(s1, s2)
        a2 = arrow(s2, s3)
        self.add(t)
        for ln in c.lines[2:6]:
            ln.set_opacity(0)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[1], YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeIn(out, shift=UP * 0.2))
        self.L(3, FadeIn(s1), GrowArrow(a1), FadeIn(s2), GrowArrow(a2), FadeIn(s3))
        self.L(4, Indicate(s1, color=BLUE), Indicate(s2, color=BLUE))
        self.L(5, swap(b, hl(VGroup(*c.lines[3:6]), RED)), show(c, 2, 6))


# ---------------------------------------------------------------- lifetimes
SC = ["let r;",
      "{",
      "    let x = 5;",
      "    r = &x;",
      "}",
      "println!(\"r = {}\", r);"]
SC_ERR = ["$ rustc --edition 2021 --cfg scope borrows.rs -o borrows_bad",
          "error[E0597]: `x` does not live long enough",
          "  --> borrows.rs:31:17",
          "30 |             let x = 5;",
          "   |                 - binding `x` declared here",
          "31 |             r = &x;",
          "   |                 ^^ borrowed value does not live long enough",
          "32 |         }",
          "   |         - `x` dropped here while still borrowed",
          "33 |         println!(\"r = {}\", r);",
          "   |                            - borrow later used here"]


class Lifetimes(Sec):
    SID = "lifetimes"

    def body(self):
        t = title("Rule 2: no reference outlives its value")
        c = rs(SC, 24, head="demo/borrows.rs (excerpt, --cfg scope)")
        e = term(SC_ERR, 18, head=ENV)
        g = VGroup(c, e).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g, t, w=12.0)
        g.shift(RIGHT * 0.55)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(e, shift=LEFT * 0.2))
        h = hl(VGroup(*e.lines[3:11]), RED)
        self.L(2, Create(h))
        # lifetime bars to the left of the code lines
        xl = c.get_left()[0] - 0.25
        xb = Line(c.lines[2].get_top(), c.lines[4].get_bottom(), color=GREEN, stroke_width=8).set_x(xl)
        rb = Line(c.lines[3].get_top(), c.lines[5].get_bottom(), color=RED, stroke_width=8).set_x(xl - 0.25)
        xlab = T("x", 18, GREEN, mono=True).next_to(xb, LEFT, buff=0.32).align_to(xb, UP)
        rlab = T("&x", 18, RED, mono=True).next_to(rb, LEFT, buff=0.1).align_to(rb, DOWN)
        self.L(3, FadeOut(h), Create(xb), Create(rb), FadeIn(xlab), FadeIn(rlab))
        n = chip("a lifetime = the region of code where a reference must stay valid", BLUE, 20)
        n.next_to(g, DOWN, buff=0.3)
        if n.get_bottom()[1] < BOTTOM:
            n.shift(UP * (BOTTOM - n.get_bottom()[1]))
        self.L(4, FadeIn(n, shift=UP * 0.2))
        n2 = chip("checked at compile time, then forgotten: nothing at run time", GREEN, 20).move_to(n)
        self.L(5, [FadeOut(n), FadeIn(n2)])


# ---------------------------------------------------------------- annotations
LNO = ["fn longest(x: &str, y: &str) -> &str {",
       "    if x.len() > y.len() { x } else { y }",
       "}"]
LNO_ERR = ["$ rustc --edition 2021 --cfg nolife longest.rs -o longest_bad",
           "error[E0106]: missing lifetime specifier",
           " --> longest.rs:9:33",
           "9 | fn longest(x: &str, y: &str) -> &str {",
           "  |               ----     ----     ^ expected named lifetime parameter",
           "  = help: this function's return type contains a borrowed value,",
           "    but the signature does not say whether it is borrowed from `x` or `y`",
           "help: consider introducing a named lifetime parameter",
           "9 | fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {",
           "  |           ++++     ++          ++          ++"]


class Annot(Sec):
    SID = "annot"

    def body(self):
        t = title("At a function boundary, say it", "The Rust Programming Language, chapter 10.3")
        c = rs(LNO, 22, head="demo/longest.rs (--cfg nolife)")
        e = term(LNO_ERR, 18, head=ENV + "  # help line wrapped")
        g = stack(c, e)
        fit(g, t)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(c, shift=UP * 0.2))
        self.L(2, FadeIn(e, shift=UP * 0.2))
        h = hl(VGroup(*e.lines[5:7]), YELLOW)
        self.L(3, Create(h))
        self.L(4, Indicate(c.lines[0], color=BLUE))
        self.L(5, swap(h, hl(VGroup(*e.lines[7:10]), GREEN)))


# ---------------------------------------------------------------- what 'a means
LA = ["fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {",
      "    if x.len() > y.len() { x } else { y }",
      "}"]


class AnnotMeaning(Sec):
    SID = "annot_meaning"

    def body(self):
        t = title("What 'a means")
        c = rs(LA, 22, head="demo/longest.rs")
        xb = VGroup(T("x valid", 20, BLUE), Line(LEFT * 4, RIGHT * 4, color=BLUE, stroke_width=10))
        yb = VGroup(T("y valid", 20, PURPLE), Line(LEFT * 1.5, RIGHT * 2, color=PURPLE, stroke_width=10))
        ab = VGroup(T("'a  (the overlap)", 20, YELLOW), Line(LEFT * 1.5, RIGHT * 2, color=YELLOW, stroke_width=10))
        for row in (xb, yb, ab):
            row[0].next_to(row[1], LEFT, buff=0.3)
        bars = VGroup(xb, yb, ab)
        xb.shift(UP * 0.6)
        ab.shift(DOWN * 0.6)
        note = bullets(["a constraint, not an extension: it makes nothing live longer",
                        "C++: the same contract for a string_view return, but only in a comment",
                        "lifetimes are generic parameters: <'a> next to <T>"], 22)
        g = VGroup(c, bars, note).arrange(DOWN, buff=0.45)
        fit(g, t, buff=0.4)
        self.add(t, c)
        self.L(0, FadeIn(note[0], shift=UP * 0.2))
        self.L(1, FadeIn(xb), FadeIn(yb))
        self.L(2, FadeIn(ab, shift=UP * 0.2))
        self.L(3, FadeIn(note[1], shift=UP * 0.2))
        self.L(4, FadeIn(note[2], shift=UP * 0.2), Indicate(c.lines[0], color=YELLOW))


# ---------------------------------------------------------------- calling longest
LM = ["let s1 = String::from(\"long string is long\");",
      "{",
      "    let s2 = String::from(\"xyz\");",
      "    let result = longest(s1.as_str(), s2.as_str());",
      "    println!(\"inside : {}\", result);",
      "}",
      "// --cfg short: the print moves out of the block",
      "let result;",
      "{",
      "    let s2 = String::from(\"xyz\");",
      "    result = longest(s1.as_str(), s2.as_str());",
      "}",
      "println!(\"outside: {}\", result);"]
LM_RUN = ["$ rustc --edition 2021 longest.rs -o longest && ./longest",
          "inside : long string is long",
          "$ rustc --edition 2021 --cfg short longest.rs -o longest_bad",
          "error[E0597]: `s2` does not live long enough",
          "26 |             result = longest(s1.as_str(), s2.as_str());",
          "   |                                           ^^ borrowed value does not live long enough",
          "27 |         }",
          "   |         - `s2` dropped here while still borrowed",
          "28 |         println!(\"outside: {}\", result);",
          "   |                                 ------ borrow later used here"]


class LongestRun(Sec):
    SID = "longest_run"

    def body(self):
        t = title("Calling longest")
        c = rs(LM, 18, head="demo/longest.rs (main, excerpt)")
        r = term(LM_RUN, 17, head=ENV + "  # shortened")
        g = VGroup(c, r).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(g, t)
        for ln in c.lines[6:]:
            ln.set_opacity(0)
        reveal(r, 2)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:6]), BLUE)
        self.L(1, Create(b))
        self.L(2, FadeIn(r))
        self.L(3, show(c, 6, 13), swap(b, hl(VGroup(*c.lines[7:13]), YELLOW)))
        self.L(4, show(r, 2, 10), swap(b, hl(VGroup(*r.lines[3:10]), RED)))
        n = chip("rustc reads only the signature: the result could be s2", YELLOW, 20)
        n.next_to(g, DOWN, buff=0.25)
        if n.get_bottom()[1] < BOTTOM:
            n.shift(UP * (BOTTOM - n.get_bottom()[1]))
        self.L(5, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- elision
class Elision(Sec):
    SID = "elision"

    def body(self):
        t = title("Lifetime elision", "The Rust Reference: lifetime elision in functions")
        self.add(t)
        rules = [("1", "each elided input lifetime becomes its own parameter", BLUE,
                  "fn f(x: &str, y: &str)   ==   fn f<'a, 'b>(x: &'a str, y: &'b str)"),
                 ("2", "exactly one input lifetime: it goes to every elided output", GREEN,
                  "fn first_word(s: &str) -> &str   ==   fn first_word<'a>(s: &'a str) -> &'a str"),
                 ("3", "&self or &mut self: its lifetime goes to the elided outputs", YELLOW,
                  "fn name(&self) -> &str   ==   fn name<'a>(&'a self) -> &'a str")]
        g = VGroup()
        for n, s, c, ex in rules:
            head = VGroup(box(n, 0.7, 0.6, c, size=24), T(s, 22, FG)).arrange(RIGHT, buff=0.3)
            e = T(ex, 18, DIM, mono=True)
            row = VGroup(head, e).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            e.shift(RIGHT * 1.0)
            g.add(row)
        g.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        other = chip("otherwise: an elided output lifetime is an error (E0106, like longest)", RED, 20)
        allg = VGroup(g, other).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.4)
        self.L(0, 0.3)
        for i in range(3):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(4, FadeIn(other, shift=UP * 0.2))
        self.L(5, Indicate(g[1], color=GREEN))


# ---------------------------------------------------------------- struct with a reference
PS = ["struct Parser<'a> {",
      "    input: &'a str,",
      "    pos: usize,",
      "}",
      "impl<'a> Parser<'a> {",
      "    // borrows from the input ('a), not from the parser",
      "    fn next_word(&mut self) -> Option<&'a str> { ... }",
      "}",
      "let text = String::from(\"move borrow drop\");",
      "let words: Vec<&str>;",
      "{",
      "    let mut p = Parser::new(&text);",
      "    ...  // push every p.next_word() into v",
      "    words = v; // the parser is gone; the words still borrow `text`",
      "}"]
PS_RUN = ["$ rustc --edition 2021 parser.rs -o parser && ./parser",
          "words: [\"move\", \"borrow\", \"drop\"]",
          "first: move"]


class StructRef(Sec):
    SID = "struct_ref"

    def body(self):
        t = title("A struct that holds a reference")
        c = rs(PS, 18, head="demo/parser.rs (excerpt, bodies elided)")
        r = term(PS_RUN, 18, head=ENV)
        g = stack(c, r, buff=0.2)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[6], YELLOW)))
        self.L(3, Indicate(c.lines[5], color=YELLOW))
        self.L(4, swap(b, hl(VGroup(*c.lines[10:15]), GREEN)))
        self.L(5, FadeOut(b), FadeIn(r, shift=UP * 0.2))


# ---------------------------------------------------------------- struct error
PE = ["let w;",
      "{",
      "    let owned = String::from(\"short lived\");",
      "    let mut p = Parser::new(&owned);",
      "    w = p.next_word();",
      "}",
      "println!(\"{:?}\", w);"]
PE_ERR = ["$ rustc --edition 2021 --cfg early parser.rs -o parser_bad",
          "error[E0597]: `owned` does not live long enough",
          "  --> parser.rs:51:37",
          "50 |             let owned = String::from(\"short lived\");",
          "   |                 ----- binding `owned` declared here",
          "51 |             let mut p = Parser::new(&owned);",
          "   |                                     ^^^^^^ borrowed value does not live long enough",
          "52 |             w = p.next_word();",
          "53 |         }",
          "   |         - `owned` dropped here while still borrowed",
          "54 |         println!(\"{:?}\", w);",
          "   |                          - borrow later used here"]


class StructErr(Sec):
    SID = "struct_err"

    def body(self):
        t = title("The check follows the borrow through the struct")
        c = rs(PE, 22, head="demo/parser.rs (excerpt, --cfg early)")
        e = term(PE_ERR, 18, head=ENV)
        g = stack(c, e)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[2:5]), YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeOut(b), FadeIn(e, shift=UP * 0.2))
        path = VGroup(*[chip(s, c_, 18) for s, c_ in
                        (("w", RED), ("next_word -> &'a str", YELLOW), ("Parser<'a>", BLUE), ("owned", GREEN))])
        path.arrange(DOWN, buff=0.35)
        # the chain goes to the right of the code panel, vertically
        room = 6.9 - c.get_right()[0] - 0.4
        if path.width > room:
            path.scale_to_fit_width(room)
        if path.height > c.height:
            path.scale_to_fit_height(c.height)
        path.next_to(c, RIGHT, buff=0.4).align_to(c, UP)
        arrows = VGroup(*[arrow(path[i], path[i + 1], how="down") for i in range(3)])
        self.L(3, LaggedStart(FadeIn(path[0]), GrowArrow(arrows[0]), FadeIn(path[1]), GrowArrow(arrows[1]),
                              FadeIn(path[2]), GrowArrow(arrows[2]), FadeIn(path[3]), lag_ratio=0.3, run_time=2.0))
        n = T("C++: a class holding a\nstring_view has the same\ncontract, unchecked", 22, PURPLE)
        if n.width > room:
            n.scale_to_fit_width(room)
        n.move_to(VGroup(path, arrows))
        self.L(4, [FadeOut(path), FadeOut(arrows), FadeIn(n)])


# ---------------------------------------------------------------- disjoint borrows
DJ = ["let mut st = Stats { hits: 0, misses: 0 };",
      "let h = &mut st.hits;",
      "let m = &mut st.misses;      // a different field: allowed",
      "*h += 3;  *m += 1;",
      " ",
      "let mut a = [1, 2, 3, 4, 5, 6];",
      "let x = &mut a[0];           // --cfg oops",
      "let y = &mut a[5];           // E0499",
      " ",
      "let (left, right) = a.split_at_mut(3);",
      "std::mem::swap(&mut left[0], &mut right[2]);"]
DJ_RUN = ["$ rustc --edition 2021 split.rs -o split && ./split",
          "hits 3 misses 1",
          "[6, 2, 3, 4, 5, 1]",
          "$ rustc --edition 2021 --cfg oops split.rs -o split_bad",
          "error[E0499]: cannot borrow `a[_]` as mutable more than once at a time",
          "   = help: consider using `.split_at_mut(position)` or similar method",
          "           to obtain two mutable non-overlapping sub-slices",
          "   = help: consider using `.swap(index_1, index_2)` to swap elements",
          "           at the specified indices"]


class Disjoint(Sec):
    SID = "disjoint"

    def body(self):
        t = title("Disjoint borrows: fields yes, indices no")
        c = rs(DJ, 19, head="demo/split.rs (excerpt)")
        r = term(DJ_RUN, 18, head=ENV + "  # shortened, help lines wrapped")
        g = stack(c, r, buff=0.2)
        fit(g, t)
        reveal(r, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]), GREEN)
        self.L(1, [Create(b), FadeIn(r)], show(r, 0, 2))
        self.L(2, swap(b, hl(VGroup(*c.lines[5:8]), RED)), show(r, 3, 5))
        self.L(3, Indicate(c.lines[6], color=RED), Indicate(c.lines[7], color=RED))
        self.L(4, swap(b, hl(VGroup(*r.lines[5:9]), YELLOW)), show(r, 5, 9))
        self.L(5, swap(b, hl(VGroup(*c.lines[9:11]), GREEN)), show(r, 2, 3))
        n = chip("split_at_mut: a small unsafe core in std, behind a safe interface", PURPLE, 20)
        n.next_to(c, RIGHT, buff=0.3).align_to(c, UP)
        if n.get_right()[0] > 6.9:
            n.scale_to_fit_width(6.9 - c.get_right()[0] - 0.3).next_to(c, RIGHT, buff=0.3).align_to(c, UP)
        self.L(6, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


# ---------------------------------------------------------------- RefCell
RC = ["let v = RefCell::new(vec![1, 2, 3]);",
      "{",
      "    let r = v.borrow();             // shared, counted",
      "    println!(\"borrowed: {:?}\", *r);",
      "}                                   // released here",
      "v.borrow_mut().push(4);             // exclusive, counted",
      "println!(\"after push: {:?}\", v.borrow());",
      " ",
      "let r = v.borrow();",
      "println!(\"len while borrowed: {}\", r.len());",
      "v.borrow_mut().push(5);             // r is still alive: panics"]
RC_RUN = ["$ rustc --edition 2021 refcell.rs -o refcell && ./refcell",
          "borrowed: [1, 2, 3]",
          "after push: [1, 2, 3, 4]",
          "len while borrowed: 4",
          "thread 'main' panicked at refcell.rs:15:7:",
          "already borrowed: BorrowMutError",
          "note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace"]


class RefCellScene(Sec):
    SID = "refcell"

    def body(self):
        t = title("RefCell: the same rule, checked at run time")
        c = rs(RC, 19, head="demo/refcell.rs (excerpt)")
        r = term(RC_RUN, 18, head=ENV)
        g = stack(c, r, buff=0.2)
        fit(g, t)
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(c.lines[2], c.lines[5]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[0:7]), GREEN)), FadeIn(r), show(r, 1, 3))
        self.L(3, swap(b, hl(VGroup(*c.lines[8:11]), YELLOW)), show(r, 3, 4))
        self.L(4, swap(b, hl(VGroup(*r.lines[4:6]), RED)), show(r, 4, 7))
        self.L(5, FadeOut(b))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = [("mutating a collection while iterating it", "collect first, loop over indices, or build a new one"),
                 ("returning a reference to a local", "return an owned value: String, not &str"),
                 ("references in long-lived structs too early", "the lifetime spreads to every holder; own the data"),
                 ("adding annotations to silence an error", "they describe relationships; they extend nothing"),
                 ("clone() everywhere", "read the error first: often a borrow can just end earlier")]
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
        items = [("&T: many    &mut T: exactly one    never both", BLUE),
                 ("rejects iterator invalidation; lets the optimizer assume no aliasing", GREEN),
                 ("a borrow lasts until its last use; two-phase borrows for v.push(v.len())", YELLOW),
                 ("lifetimes: regions where a reference must stay valid; elision fills them in", PURPLE)]
        g = VGroup(*[chip(s, c, 22) for s, c in items]).arrange(DOWN, buff=0.3)
        nxt = T("Next in the Rust track: enums and pattern matching  (rust03)", 24, FG)
        allg = VGroup(g, nxt).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.4)
        self.L(0, 0.2)
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
