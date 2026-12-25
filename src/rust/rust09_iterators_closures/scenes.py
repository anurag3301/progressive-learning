"""rust09 scenes. Code excerpts are read from demo/*.rs; terminal panels are taken from
demo/out.txt (real run on a small VPS: Ubuntu 24.04, rustc 1.75, x86-64)."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75, x86-64)"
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


def lines(c, a, b=None):
    return VGroup(*c.lines[a:(a + 1 if b is None else b)])


def rise(m):
    return FadeIn(m, shift=UP * 0.2)


def rs(name, first, last, size=20, note=""):
    """Lines of demo/<name> from the one containing `first` to the next containing `last`
    (or, if `last` is a number, that many lines)."""
    src = Path("demo", name).read_text(encoding="utf-8").splitlines()
    a = next(i for i, l in enumerate(src) if first in l)
    b = a + last - 1 if isinstance(last, int) else next(i for i in range(a, len(src)) if last in src[i])
    ls = [re.sub(r"(\S)\s{3,}//", r"\1  //", l) for l in src[a:b + 1]]
    ind = min(len(l) - len(l.lstrip()) for l in ls if l.strip())
    return code([l[ind:] for l in ls], size, head=f"demo/{name}, lines {a + 1}-{b + 1}{note}", language="rust")


OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def out(cmd, a=0, b=None):
    """The command line plus output lines [a:b) after it (up to the next command)."""
    i = OUT.index("$ " + cmd)
    j = next((k for k in range(i + 1, len(OUT)) if OUT[k].startswith("$ ")), len(OUT))
    body = OUT[i + 1:j]
    while body and not body[-1].strip():
        body.pop()
    return ["$ " + cmd] + body[a:b]


def tpanel(ls, size=20, head=ENV):
    return term(ls, size, head=head)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  09", 20, BLUE, weight="BOLD")
        big = T("Iterators and closures", 60, weight="BOLD")
        sub = T("high-level code, and what it costs", 28, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        ch = T("v.iter().filter(..).map(..).sum()", 30, YELLOW, mono=True).next_to(bar, DOWN, buff=0.4)
        cl = VGroup(chip("claim: zero cost at run time", GREEN, 21), chip("check: assembly + benchmark", PURPLE, 21)).arrange(RIGHT, buff=0.3).next_to(ch, DOWN, buff=0.4)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  all output is real", 20, GREEN).next_to(cl, DOWN, buff=0.4)
        fit(VGroup(card, bar, ch, cl, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), GrowFromEdge(bar, LEFT)])
        self.L(1, Write(big, run_time=1.0), FadeIn(sub))
        self.L(2, rise(ch))
        self.L(3, LaggedStart(rise(cl[0]), rise(cl[1]), lag_ratio=0.8, run_time=2))
        self.L(4, rise(env))


class Trait(Sec):
    SID = "trait"

    def body(self):
        t = title("One method: next")
        sig = code(["trait Iterator {", "    type Item;", "    fn next(&mut self) -> Option<Self::Item>;", "    // filter, map, zip, sum, ...: provided", "}"],
                   20, head="std::iter::Iterator (shortened)", language="rust")
        c = rs("by_hand.rs", "struct Countdown", "Some(self.left + 1)", 19, " (excerpt)")
        tm = tpanel(out("./by_hand", 6, 8), 19, head=ENV + "  # shortened")
        left = VGroup(sig, tm).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        fit(VGroup(left, c).arrange(RIGHT, buff=0.4))
        self.add(t)
        self.L(0, rise(sig), Create(b := hl(sig.lines[2], YELLOW)))
        self.L(1, Indicate(sig.lines[2]))
        self.L(2, rise(c), swap(b, hl(lines(c, 6, 12), GREEN)))
        self.L(3, swap(b, hl(sig.lines[3], BLUE)))
        self.L(4, rise(tm), swap(b, hl(lines(tm, 1, 3), GREEN)))


class ForLoop(Sec):
    SID = "for_loop"

    def body(self):
        t = title("What a for loop really is")
        a = rs("by_hand.rs", "for n in (", 3, 21)
        c = rs("by_hand.rs", "let mut it = IntoIterator", 4, 21, " (simplified desugaring)")
        tm = tpanel(out("./by_hand", 0, 6), 20, head=ENV + "  # shortened")
        left = VGroup(a, c).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        cx = VGroup(box("C++", 4.4, 0.9, PURPLE, size=22, sub="two objects: begin and end"),
                    box("Rust", 4.4, 0.9, GREEN, size=22, sub="one object, knows when it is done")).arrange(RIGHT, buff=0.4)
        bor = chip("the loop borrows the vector: nobody can change it meanwhile", YELLOW, 20)
        fit(VGroup(VGroup(left, tm).arrange(RIGHT, buff=0.4), cx, bor).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, rise(a))
        self.L(1, rise(c))
        self.L(2, rise(tm))
        self.L(3, rise(cx[0]), rise(cx[1]))
        self.L(4, rise(bor))


class ThreeWays(Sec):
    SID = "three_ways"

    def body(self):
        t = title("iter, iter_mut, into_iter")
        c = rs("collect.rs", "let lens", "into_iter: {joined}", 19)
        row = VGroup(box("iter()", 3.7, 1.0, BLUE, size=24, sub="&T: look, keep the vector"),
                     box("iter_mut()", 3.7, 1.0, YELLOW, size=24, sub="&mut T: change in place"),
                     box("into_iter()", 3.7, 1.0, RED, size=24, sub="T: consume the vector")).arrange(RIGHT, buff=0.35)
        tm = tpanel(out("./collect", 0, 3), 19, head=ENV + "  # shortened")
        n = chip("for x in v  uses into_iter;  for x in &v  borrows", GREEN, 20)
        fit(VGroup(row, c, tm, n).arrange(DOWN, buff=0.25))
        reveal(tm, 1)
        self.add(t)
        self.L(0, rise(c), FadeIn(tm))
        self.L(1, rise(row[0]), show(tm, 1, 2), Create(b := hl(lines(c, 0, 2), BLUE)))
        self.L(2, rise(row[1]), show(tm, 2, 3), swap(b, hl(lines(c, 2, 4), YELLOW)))
        self.L(3, rise(row[2]), show(tm, 3, 4), swap(b, hl(lines(c, 4, 6), RED)))
        self.L(4, FadeOut(b), rise(n))


class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("Adapters are lazy")
        c = rs("lazy.rs", 'println!("build the chain")', "collected {out:?}", 20)
        tm = tpanel(out("./lazy", 0, 2), 20, head=ENV + "  # shortened")
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(c), Create(b := hl(lines(c, 1, 6), YELLOW)))
        self.L(2, rise(tm), swap(b, hl(lines(tm, 1, 3), GREEN)))
        self.L(3, swap(b, hl(c.lines[8], RED)))


class LazyOrder(Sec):
    SID = "lazy_order"

    def body(self):
        t = title("One item at a time")
        tm = tpanel(out("./lazy"), 20)
        reveal(tm, 1)
        vs = cells([1, 2, 3, 4, 5, 6], w=0.75, h=0.65, color=BLUE, size=22)
        stages = VGroup(*[box(s, 2.0, 0.75, c, size=22) for s, c in (("filter", YELLOW), ("map", PURPLE), ("take(2)", RED), ("collect", GREEN))]).arrange(DOWN, buff=0.45)
        right = VGroup(vs, stages).arrange(DOWN, buff=0.45)
        fit(VGroup(tm, right).arrange(RIGHT, buff=0.9))
        ars = [arrow(stages[i], stages[i + 1], how="down") for i in range(3)]
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 3), FadeIn(vs), LaggedStart(*[FadeIn(s) for s in stages], lag_ratio=0.2, run_time=1))

        def go(i, ok):
            d = VGroup(T(str(i), 26, GREEN if ok else RED, weight="BOLD")).move_to(vs[i - 1])
            steps = [d.animate(run_time=0.45).next_to(stages[0], RIGHT, buff=0.25)]
            if ok:
                steps += [d.animate(run_time=0.45).next_to(stages[k], RIGHT, buff=0.25) for k in (1, 3)]
            else:
                steps += [FadeOut(d, run_time=0.3)]
            return steps, d
        s1, _ = go(1, False)
        s2, d2 = go(2, True)
        s3, _ = go(3, False)
        s4, d4 = go(4, True)
        self.L(1, show(tm, 3, 4), *s1, show(tm, 4, 6), *s2, FadeOut(d2, run_time=0.2), show(tm, 6, 9), *s3, *s4[:2], FadeOut(d4, run_time=0.2))
        self.L(2, show(tm, 9, 10), Create(b := hl(VGroup(vs[4], vs[5]), DIM)))
        self.L(3, [GrowArrow(a) for a in ars])
        self.L(4, FadeOut(b), show(tm, 10, 11), Create(hl(tm.lines[10], GREEN)))


class LazyTrap(Sec):
    SID = "lazy_trap"

    def body(self):
        t = title("The trap: a map that never runs")
        c = rs("lazy.rs", "never printed", "never printed", 21)
        full = out("rustc -O --edition 2021 lazy.rs")
        tm = tpanel(full[:8] + ["   ..."] + full[-6:-2], 17, head=ENV + "  # shortened")
        fx = chip("map: produce values.  side effects only: for_each, or a for loop", GREEN, 21)
        fit(VGroup(c, tm, fx).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, rise(c))
        self.L(1, Indicate(c.lines[0], color=RED))
        self.L(2, rise(tm), Create(b := hl(tm.lines[7], YELLOW)))
        self.L(3, swap(b, hl(lines(tm, 9, 13), GREEN)))
        self.L(4, FadeOut(b), rise(fx))


class Adapter(Sec):
    SID = "adapter"

    def body(self):
        t = title("An adapter, by hand")
        c = rs("by_hand.rs", "struct MyMap", "None => None,", 19, " (excerpt)")
        o = box("", 4.6, 2.6, PURPLE)
        ol = T("MyMap", 22, PURPLE).next_to(o.get_top(), DOWN, buff=0.12)
        i1 = box("inner: Countdown", 3.9, 0.7, BLUE, size=19)
        i2 = box("f: closure", 3.9, 0.7, YELLOW, size=19)
        VGroup(i1, i2).arrange(DOWN, buff=0.15).move_to(o).shift(DOWN * 0.2)
        nest = VGroup(o, ol, i1, i2)
        tm = tpanel(out("./by_hand", 8, 10), 18, head="# shortened")
        inl = chip("all types known: every call can be inlined", GREEN, 19)
        fit(VGroup(c, VGroup(nest, tm, inl).arrange(DOWN, buff=0.3)).arrange(RIGHT, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(c), Create(b := hl(lines(c, 0, 4), YELLOW)), FadeIn(nest))
        self.L(2, swap(b, hl(lines(c, 7, 11), GREEN)))
        self.L(3, swap(b, hl(c.lines[5], BLUE)))
        self.L(4, FadeOut(b), rise(tm))
        self.L(5, rise(inl))


class Closure(Sec):
    SID = "closure"

    def body(self):
        t = title("A closure is a struct")
        a = code(["let n = 10;", "let add = |x| x + n;"], 22, head="demo/closures.rs (excerpt, comment left out)", language="rust")
        c = rs("closures.rs", "struct AddN", "fn call(&self", 20, " (excerpt)")
        tm = tpanel(out("./closures", 0, 1), 20, head=ENV + "  # shortened")
        cmp_ = VGroup(chip("C++: [&n](int x) { return x + n; }", PURPLE, 20), chip("Rust: borrow if possible, move if needed", GREEN, 20)).arrange(RIGHT, buff=0.35)
        eq = chip("captures + one function", YELLOW, 21)
        fit(VGroup(VGroup(a, eq).arrange(RIGHT, buff=0.6), c, tm, cmp_).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, rise(a))
        self.L(1, rise(eq))
        self.L(2, rise(c), Create(b := hl(c.lines[0], YELLOW)))
        self.L(3, rise(tm), swap(b, hl(tm.lines[1], GREEN)))
        self.L(4, FadeOut(b), rise(cmp_[0]), rise(cmp_[1]))


class Sizes(Sec):
    SID = "sizes"

    def body(self):
        t = title("How big is a closure?")
        tm = tpanel(out("./closures", 4, 9), 21, head=ENV + "  # shortened")
        words = cells(["ptr", "len", "cap"], w=1.3, h=0.65, color=GREEN, size=20)
        wl = T("a moved String: 3 x 8 bytes, inside the closure", 19, DIM)
        w = VGroup(words, wl).arrange(DOWN, buff=0.15)
        n1 = chip("creating a closure allocates nothing", GREEN, 21)
        n2 = chip("Vec<Box<dyn Fn(i32) -> i32>>: different closures, different types", YELLOW, 20)
        fit(VGroup(tm, w, n1, n2).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 2))
        self.L(2, show(tm, 2, 4))
        self.L(3, show(tm, 4, 6), FadeIn(w), Create(hl(tm.lines[5], GREEN)))
        self.L(4, rise(n1))
        self.L(5, rise(n2))


class ThreeTraits(Sec):
    SID = "three_traits"

    def body(self):
        t = title("Fn, FnMut, FnOnce")
        c = rs("closures.rs", "let add = |x|", "call_fn_once(give)", 19)
        tm = tpanel(out("./closures", 1, 4), 19, head="# shortened")
        once = box("", 5.0, 3.1, RED)
        mut = box("", 4.2, 2.1, YELLOW)
        fn = box("Fn: reads", 3.4, 0.9, GREEN, size=20)
        mut.move_to(once).shift(DOWN * 0.3)
        fn.move_to(mut).shift(DOWN * 0.3)
        lo = T("FnOnce: gives away", 19, RED).next_to(once.get_top(), DOWN, buff=0.15)
        lm = T("FnMut: changes", 19, YELLOW).next_to(mut.get_top(), DOWN, buff=0.15)
        nest = VGroup(once, mut, fn, lo, lm)
        ask = chip("ask for the least you need", BLUE, 20)
        fit(VGroup(VGroup(c, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT), VGroup(nest, ask).arrange(DOWN, buff=0.3)).arrange(RIGHT, buff=0.4))
        reveal(tm, 1)
        self.add(t)
        self.L(0, rise(c), FadeIn(tm))
        self.L(1, Create(b := hl(lines(c, 0, 3), GREEN)), show(tm, 1, 2))
        self.L(2, swap(b, hl(lines(c, 4, 7), YELLOW)), show(tm, 2, 3))
        self.L(3, swap(b, hl(lines(c, 8, 11), RED)), show(tm, 3, 4))
        self.L(4, FadeOut(b), FadeIn(VGroup(once, lo)), FadeIn(VGroup(mut, lm)), FadeIn(fn))
        self.L(5, rise(ask))


class BadOnce(Sec):
    SID = "bad_once"

    def body(self):
        t = title("Giving the same thing away twice")
        c = rs("bad_once.rs", "fn twice", "twice(|| name)", 20)
        tm = tpanel(out("rustc --edition 2021 bad_once.rs", 0, 9), 17, head=ENV + "  # shortened")
        fx = VGroup(chip("|| name.clone()", GREEN, 20), chip("or: impl FnOnce, called once", GREEN, 20)).arrange(RIGHT, buff=0.35)
        fit(VGroup(c, tm, fx).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, rise(c), Create(b := hl(lines(c, 0, 2), YELLOW)))
        self.L(1, swap(b, hl(c.lines[6], RED)))
        self.L(2, rise(tm), swap(b, hl(tm.lines[1], RED)))
        self.L(3, swap(b, hl(lines(tm, 4, 9), YELLOW)))
        self.L(4, FadeOut(b), rise(fx))


class BadThread(Sec):
    SID = "bad_thread"

    def body(self):
        t = title("A closure that outlives its data")
        c = rs("bad_thread.rs", "let data", "h.join", 20)
        full = out("rustc --edition 2021 bad_thread.rs")
        k = next(i for i, l in enumerate(full) if l.startswith("help: to force"))
        tm = tpanel(full[:2] + ["   ..."] + full[k:k + 4], 16, head=ENV + "  # shortened")
        two = VGroup(box("move", 5.2, 1.0, BLUE, size=22, sub="how a capture gets in: by value"),
                     box("the body", 5.2, 1.0, PURPLE, size=22, sub="decides Fn, FnMut or FnOnce")).arrange(RIGHT, buff=0.4)
        fit(VGroup(c, tm, two).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, rise(c))
        self.L(1, Create(b := hl(c.lines[1], YELLOW)))
        self.L(2, rise(tm), swap(b, hl(tm.lines[1], RED)))
        self.L(3, swap(b, hl(lines(tm, 5, 7), GREEN)))
        self.L(4, FadeOut(b), rise(two[0]))
        self.L(5, rise(two[1]))


class Collect(Sec):
    SID = "collect"

    def body(self):
        t = title("collect: the type decides")
        a = rs("collect.rs", "let lens", "let lens", 19)
        b_ = rs("collect.rs", "let joined", "let joined", 19)
        c = rs("collect.rs", "fn parse_all", 3, 19)
        tm = tpanel(out("./collect", 4, 6), 20, head=ENV + "  # shortened")
        flip = VGroup(chip("many Result<i32, E>", YELLOW, 20), chip("one Result<Vec<i32>, E>", GREEN, 20)).arrange(RIGHT, buff=1.4)
        fit(VGroup(a, b_, c, flip, tm).arrange(DOWN, buff=0.22))
        ar = arrow(flip[0], flip[1], how="right")
        reveal(tm, 1)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(a), rise(b_))
        self.L(2, rise(c), FadeIn(flip[0]))
        self.L(3, GrowArrow(ar), FadeIn(flip[1]))
        self.L(4, FadeIn(tm), show(tm, 1, 3))
        self.L(5, Create(hl(c.lines[1], GREEN)))


class AsmSetup(Sec):
    SID = "asm_setup"

    def body(self):
        t = title("The same work, twice")
        a = rs("sums.rs", "pub fn sum_chain", "fold(0", 19, " (excerpt)")
        c = rs("sums.rs", "pub fn sum_loop", 9, 19)
        n = chip("on paper: 3 closures, 3 nested iterators, next() for every item", YELLOW, 20)
        cmd = chip("rustc -O --emit=asm, then count", BLUE, 20)
        fit(VGroup(a, c, VGroup(n, cmd).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(a))
        self.L(2, rise(c))
        self.L(3, rise(n))
        self.L(4, rise(cmd))


class AsmResult(Sec):
    SID = "asm_result"

    def body(self):
        t = title("The same instructions")
        o = out("python3 asm.py sums.s stats")
        tm = tpanel([o[0], o[1], o[2], o[5]], 19, head=ENV + "  # shortened: two of the four functions")
        bn = tpanel(out("./bench", 0, 2), 20, head=ENV + "  # shortened")
        gone = VGroup(*[chip(s, DIM, 20) for s in ("closures", "adapters", "Option")]).arrange(RIGHT, buff=0.3)
        gl = T("all gone:", 21, GREEN)
        g = VGroup(gl, gone).arrange(RIGHT, buff=0.3)
        fit(VGroup(tm, g, bn).arrange(DOWN, buff=0.5))
        self.add(t)
        self.L(0, rise(tm), Create(b := hl(lines(tm, 1, 3), YELLOW)))
        self.L(1, swap(b, hl(tm.lines[3], GREEN)))
        self.L(2, swap(b, hl(lines(tm, 1, 3), PURPLE)))
        self.L(3, FadeOut(b), FadeIn(g))
        self.L(4, rise(bn), Create(hl(lines(bn, 1, 3), GREEN)))


class Bounds(Sec):
    SID = "bounds"

    def body(self):
        t = title("A dot product: index vs zip")
        a = code(["for i in 0..a.len() {", "    total = total.wrapping_add(a[i].wrapping_mul(b[i]));", "}"], 18,
                 head="demo/sums.rs, dot_index (excerpt)", language="rust")
        z = code(["a.iter().zip(b)", "    .fold(0, |t, (x, y)| t.wrapping_add(x.wrapping_mul(*y)))"], 18,
                 head="demo/sums.rs, dot_zip (line broken to fit)", language="rust")
        o = out("python3 asm.py sums.s stats")
        tm = tpanel([o[0], o[3], o[4]], 18, head="# shortened: the other two functions")
        b1 = tpanel(out("./bench", 3, 5), 17, head="x86-64 baseline  # shortened")
        b2 = tpanel(out("./bench_v3", 3, 5), 17, head="with AVX2 (x86-64-v3)  # shortened")
        fit(VGroup(VGroup(a, z).arrange(RIGHT, buff=0.3), tm, VGroup(b1, b2).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, rise(a), rise(z))
        self.L(1, Create(b := hl(a.lines[1], RED)))
        self.L(2, rise(tm), swap(b, hl(tm.lines[1], RED)))
        self.L(3, FadeOut(b), rise(b1), rise(b2))


class BoundsWhy(Sec):
    SID = "bounds_why"

    def body(self):
        t = title("Look at the binary that ran")
        A = "objdump -d --disassemble=dot_index bench_v3 | grep -c ymm"
        B = "objdump -d --disassemble=dot_zip bench_v3 | grep -c ymm"
        C = "objdump -d --no-show-raw-insn --disassemble=dot_index bench_v3 | grep -E -m6 'test|cmp|ja|je|vpmulld'"
        tm = tpanel(out(A) + out(B), 18)
        c2 = tpanel(["$ objdump -d ... dot_index bench_v3 | grep ...   # shortened"] + out(C)[1:], 18)
        l1 = chip("inspect the binary you measured", BLUE, 21)
        l2 = chip("zip: no check to remove in the first place", GREEN, 21)
        fit(VGroup(tm, c2, VGroup(l1, l2).arrange(RIGHT, buff=0.35)).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(tm), Create(b := VGroup(hl(tm.lines[1], GREEN), hl(tm.lines[3], GREEN))))
        self.L(2, rise(c2), swap(b, VGroup(hl(c2.lines[3], YELLOW), hl(c2.lines[4], YELLOW))))
        self.L(3, rise(l1))
        self.L(4, rise(l2))


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("When iterators do cost something")
        a = tpanel(out("./bench", 0, 3), 19, head="rustc -O  (small VPS)  # shortened")
        b_ = tpanel(out("./bench_debug", 0, 3), 19, head="no optimization  (small VPS)  # shortened")
        n1 = chip("Box<dyn Iterator>: an indirect call per item, no vectorizing", RED, 20)
        n2 = chip("debug build: nothing is inlined", YELLOW, 20)
        n3 = chip("zero cost is about optimized builds", GREEN, 20)
        n4 = chip("a collect() in the middle allocates a whole Vec", RED, 20)
        fit(VGroup(VGroup(a, b_).arrange(RIGHT, buff=0.4), n1, n2, n3, n4).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(n1))
        self.L(2, rise(a), Create(b := hl(lines(a, 2, 4), RED)))
        self.L(3, rise(b_), rise(n2), swap(b, hl(lines(b_, 1, 3), YELLOW)))
        self.L(4, FadeOut(b), rise(n3))
        self.L(5, rise(n4))


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Four common mistakes")
        a = VGroup(chip("1  collecting too early", RED, 21),
                   code(["fn evens(v: &[u32]) -> impl Iterator<Item = &u32> + '_ {", "    v.iter().filter(|x| *x % 2 == 0)", "}"],
                        18, head="example (hand-written): return the iterator", language="rust")).arrange(RIGHT, buff=0.4)
        b = VGroup(chip("2  surprise references", YELLOW, 21), T("v.iter()  gives &T,   filter's closure gets &&T", 21, FG, mono=True)).arrange(RIGHT, buff=0.4)
        c = VGroup(chip("3  side effects in a lazy chain", RED, 21), T("they run only as often as somebody pulls", 21, DIM)).arrange(RIGHT, buff=0.4)
        d = VGroup(chip("4  a chain nobody can read", YELLOW, 21), T("write the loop instead", 21, DIM)).arrange(RIGHT, buff=0.4)
        fit(VGroup(a, b, c, d).arrange(DOWN, buff=0.45, aligned_edge=LEFT))
        self.add(t)
        self.L(0, 0.3)
        for k, g in enumerate((a, b, c, d)):
            self.L(k + 1, rise(g))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        its = [("an iterator is one method: next", BLUE),
               ("adapters are lazy structs: one item at a time", BLUE),
               ("a closure is its captures: Fn reads, FnMut changes, FnOnce gives away", PURPLE),
               ("optimized: chain and loop became the same instructions", GREEN),
               ("next: rust10, async basics", YELLOW)]
        g = VGroup(*[chip(s, c, 24) for s, c in its]).arrange(DOWN, buff=0.35)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, rise(g[k]))
