"""rust08 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3, rustc 1.75, valgrind 3.22).
Long compiler lines are left out of terminal panels (marked "# shortened") and quoted
word for word in a wrapped box instead. Code panels are the demo files or excerpts of them."""
import textwrap
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart,
    Line, RoundedRectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, rustc 1.75)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(c, nth=0):
    ks = [i for i, l in enumerate(OUT) if l == "$ " + c]
    res = []
    for l in OUT[ks[nth] + 1:]:
        if l.startswith("$ "):
            break
        res.append(l)
    while res and res[-1] == "":
        res.pop()
    return res


def cmd(c, nth=0):
    return ["$ " + c] + run(c, nth)


def grab(c, *needles):
    """`$ c` plus, for each needle, the first output line (after the previous pick) containing it."""
    lines, res, k = run(c), ["$ " + c], 0
    for n in needles:
        k = next(i for i in range(k, len(lines)) if n in lines[i])
        res.append(lines[k])
        k += 1
    return res


def line_of(c, needle):
    return next(l for l in run(c) if needle in l)


def file(name):
    return Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def part(lines, first, last):
    a = at(lines, first)
    return lines[a:at(lines, last, a) + 1]


def rs(lines, size=17, head=None):
    return code(lines, size, head=head, language="rust")


def cpp(lines, size=17, head=None):
    return code(lines, size, head=head, language="cpp")


def tm(lines, size=16, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def quote(text, head, width=70, size=17, color=YELLOW):
    """A long output line, word for word, wrapped into a box (with a small head)."""
    body = T("\n".join(textwrap.wrap(text, width)), size, FG, mono=True, line_spacing=0.9)
    h = T(head, 14, DIM, mono=True)
    inner = VGroup(h, body).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    r = RoundedRectangle(width=inner.width + 0.4, height=inner.height + 0.3, corner_radius=0.1,
                         color=color, fill_color=PANEL, fill_opacity=1, stroke_width=2)
    r.move_to(inner)
    return VGroup(r, inner)


def chips(items, color=BLUE, size=21, buff=0.2):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  08", 20, BLUE, weight="BOLD")
        big = T("unsafe Rust and FFI", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("what unsafe permits: five operations, the borrow checker stays on", YELLOW, 21)
        t2 = chip("a use after free that compiles and runs; valgrind finds it", RED, 21)
        t3 = chip("our C++ UniqueFd library, called from Rust", PURPLE, 21)
        t4 = chip("Rust called from C++, and a panic at the boundary", GREEN, 21)
        env = T("small VPS  ·  rustc 1.75  ·  g++ 13.3  ·  no crates  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, t1, t2, t3, t4, env).arrange(DOWN, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, up(t1))
        self.L(2, up(t2))
        self.L(3, up(t3))
        self.L(4, up(t4))
        self.L(5, up(env))


# ---------------------------------------------------------------- the contract
class Contract(Sec):
    SID = "contract"

    def body(self):
        t = title("What unsafe means")
        safe = box("safe Rust: it compiles + no unsafe  =  no undefined behaviour", 11.5, 0.9, GREEN, size=24)
        cant = chip("some correct programs need facts the compiler cannot prove", BLUE, 21)
        ex = VGroup(box("a C function", 3.6, 1.0, PURPLE, size=21, sub="how long is the pointer valid?"),
                    box("a hardware register", 3.6, 1.0, PURPLE, size=21, sub="no borrow rules there"),
                    box("Vec's insides", 3.6, 1.0, PURPLE, size=21, sub="raw memory + a length")).arrange(RIGHT, buff=0.35)
        me = chip("unsafe { ... }  =  \"I have checked this myself\"", YELLOW, 23)
        goal = chip("keep the unsafe part small; wrap it in a safe API", GREEN, 23)
        fit(VGroup(safe, cant, ex, me, goal).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, up(safe))
        self.L(1, up(cant))
        self.L(2, LaggedStart(*[up(b) for b in ex], lag_ratio=0.4, run_time=1.5))
        self.L(3, up(me))
        self.L(4, up(goal))


# ---------------------------------------------------------------- E0133
RAW = file("raw.rs")
C_RAW = "rustc --edition 2021 raw.rs"


class RawError(Sec):
    SID = "raw_error"

    def body(self):
        t = title("Raw pointers: *const T and *mut T")
        c = rs(RAW, 18, head="demo/raw.rs")
        e = tm(grab(C_RAW, "error[E0133]", "--> raw.rs:7:13", "let v = *p;", "^^ dereference", "aborting"),
               16, head=SHORT)
        q = quote(line_of(C_RAW, "= note: raw pointers").strip(), "the note line of the same error, wrapped")
        n = chip("a reference carries proof;  a raw pointer carries none: you supply it", GREEN, 20)
        fit(VGroup(c, e, q, n).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(RAW, "let p:")], GREEN)))
        self.L(1, Transform(x, hl(VGroup(c.lines[at(RAW, "let p:")], c.lines[at(RAW, "println!(\"p")]), GREEN)))
        self.L(2, FadeIn(e), Transform(x, hl(VGroup(e.lines[1], c.lines[at(RAW, "let v")]), RED)))
        self.L(3, FadeOut(x), up(q))
        self.L(4, up(n))


# ---------------------------------------------------------------- five powers
POW = file("powers.rs")
MAIN0 = at(POW, "fn main")


class Powers(Sec):
    SID = "powers"

    def body(self):
        t = title("The five unsafe superpowers")
        d = rs(POW[:MAIN0 - 1], 17, head="demo/powers.rs (top)")
        m = rs(POW[MAIN0:], 17, head="demo/powers.rs (main)")
        a = tm(cmd("./powers"), 17)
        left = VGroup(d, a).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(VGroup(m, left).arrange(RIGHT, buff=0.35, aligned_edge=UP))
        ml = lambda s: m.lines[at(POW, s, MAIN0) - MAIN0]
        self.add(t)
        self.L(0, FadeIn(d), FadeIn(m))
        self.L(1, Create(x := hl(VGroup(ml("*p += 1"), ml("x = {}")), YELLOW)), FadeIn(a),
               Create(y := hl(a.lines[1], YELLOW)))
        self.L(2, Transform(x, hl(VGroup(d.lines[at(POW, "unsafe fn bump")], ml("bump() = {}")), BLUE)),
               Transform(y, hl(VGroup(*a.lines[2:4]), BLUE)))
        self.L(3, Transform(x, hl(VGroup(d.lines[at(POW, "static mut")], d.lines[at(POW, "CALLS += 1")]), PURPLE)),
               FadeOut(y))
        self.L(4, Transform(x, hl(VGroup(*d.lines[at(POW, "unsafe trait"):at(POW, "unsafe impl") + 1]), GREEN)))
        self.L(5, Transform(x, hl(VGroup(d.lines[at(POW, "union Bits")], ml("as bits")), RED)),
               Create(y := hl(a.lines[4], RED)))
        self.L(6, Transform(x, hl(VGroup(ml("caller promises"), ml("get_unchecked(1) }")), YELLOW)),
               Transform(y, hl(a.lines[5], YELLOW)))


# ---------------------------------------------------------------- not off
class NotOff(Sec):
    SID = "not_off"

    def body(self):
        t = title("unsafe does not turn off the borrow checker")
        a = chip("inside unsafe { }: references follow every normal rule", GREEN, 22)
        b = chip("two &mut to one variable: still rejected", GREEN, 22)
        ub = VGroup(T("but these five operations can now cause undefined behaviour:", 22, YELLOW),
                    VGroup(*[box(s, 2.9, 1.0, RED, size=19, sub=u) for s, u in (
                        ("dangling pointer", "or unaligned"), ("two live &mut", "same memory"),
                        ("bool holding 2", "an invalid value"), ("a data race", "two threads"))]
                           ).arrange(RIGHT, buff=0.25)).arrange(DOWN, buff=0.3)
        bad = chip("UB in Rust is as bad as in C++: the optimiser assumes it never happens", RED, 21)
        fit(VGroup(a, b, ub, bad).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, up(a))
        self.L(1, up(b))
        self.L(2, up(ub[0]))
        self.L(3, LaggedStart(*[up(x) for x in ub[1]], lag_ratio=0.4, run_time=2.0))
        self.L(4, up(bad))


# ---------------------------------------------------------------- dangling
DAN = file("dangling.rs")


class Dangling(Sec):
    SID = "dangling"

    def body(self):
        t = title("A use after free that compiles")
        c = rs(DAN, 19, head="demo/dangling.rs")
        a = tm(cmd("rustc --edition 2021 -g dangling.rs") + cmd("./dangling"), 18)
        n = chip("glibc's allocator reused those 8 bytes for its own bookkeeping", YELLOW, 20)
        fit(VGroup(c, a, n).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(DAN, "Box::new")], BLUE)))
        self.L(1, Transform(x, hl(VGroup(c.lines[at(DAN, "&*b")], c.lines[at(DAN, "freed here")]), PURPLE)))
        self.L(2, Transform(x, hl(c.lines[at(DAN, "let v")], RED)))
        self.L(3, FadeIn(a), Transform(x, hl(a.lines[-1], RED)))
        self.L(4, up(n))


# ---------------------------------------------------------------- valgrind
C_VG = [l for l in OUT if l.startswith("$ valgrind")][0][2:]


class Valgrind(Sec):
    SID = "valgrind"

    def body(self):
        t = title("valgrind memcheck on a Rust binary")
        lines = cmd(C_VG)
        keep = [lines[0]] + [l for l in lines[1:] if "vgpreload" not in l]
        a = tm(keep, 16, head=SHORT + " (the 'at free' frame is left out)")
        n0 = chip("Rust uses the system malloc by default: valgrind sees every allocation", BLUE, 20)
        nat = line_of("./dangling", "after free")
        cmp = VGroup(box("native run", 3.2, 0.9, RED, size=20, sub=nat),
                     box("under valgrind", 3.2, 0.9, GREEN, size=20, sub=line_of(C_VG, "after free"))
                     ).arrange(RIGHT, buff=0.5)
        n1 = chip("test unsafe code under valgrind or sanitizers (Miri: not installed here)", YELLOW, 20)
        fit(VGroup(n0, a, cmp, n1).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, up(n0), FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[1:3]), RED)))
        self.L(2, Transform(x, hl(VGroup(*a.lines[3:6]), PURPLE)))
        self.L(3, Transform(x, hl(a.lines[6], GREEN)))
        self.L(4, up(cmp))
        self.L(5, up(n1))


# ---------------------------------------------------------------- safe abstraction
class Abstraction(Sec):
    SID = "abstraction"

    def body(self):
        t = title("Safe abstractions")
        inner = box("Vec<T> inside", 4.6, 2.2, RED, size=24, sub="raw pointer + capacity + length\nunsafe blocks")
        outer = VGroup(*[chip(s, GREEN, 21) for s in ("push(x)", "v[i]", "for x in &v")]).arrange(DOWN, buff=0.2)
        row = VGroup(outer, inner).arrange(RIGHT, buff=1.4)
        lab = T("public API: all safe", 20, GREEN).next_to(outer, UP, buff=0.2)
        sc = code(["// SAFETY: buf is valid for len bytes; &mut = no alias.",
                   "let n = unsafe { fdlib_read(self.raw, p, len) };"], 18,
                  head="the convention (from demo/use_fdlib.rs)", language="rust")
        rule = chip("a safe fn that can cause UB with some input is a bug in that fn", YELLOW, 21)
        g = VGroup(VGroup(row, lab), sc, rule).arrange(DOWN, buff=0.35)
        fit(g)
        ar = VGroup(*[arrow(o, inner, how="right") for o in outer])
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(inner))
        self.L(2, FadeIn(outer), FadeIn(lab), Create(ar))
        self.L(3, FadeIn(sc))
        self.L(4, up(rule))


# ---------------------------------------------------------------- layout
LAY = file("layout.rs")


class Layout(Sec):
    SID = "layout"

    def body(self):
        t = title("Memory layout: repr(Rust) vs repr(C)")
        c = rs(LAY[at(LAY, "struct Plain"):at(LAY, "struct AsC") + 1], 18, head="demo/layout.rs (excerpt)")
        a = tm(cmd("./layout"), 17)
        top = VGroup(c, a).arrange(RIGHT, buff=0.35, aligned_edge=UP)

        def row(name, vals, col):
            cs = cells(vals, w=0.62, h=0.55, color=col, size=20)
            idx = VGroup(*[T(str(i), 13, DIM, mono=True).next_to(cs[i], DOWN, buff=0.06) for i in range(len(vals))])
            return VGroup(T(name, 20, col).next_to(cs, LEFT, buff=0.3), cs, idx)

        r1 = row("Plain  (8 bytes)", ["b", "b", "b", "b", "a", "c", "·", "·"], BLUE)
        r2 = row("AsC  (12 bytes)", ["a", "·", "·", "·", "b", "b", "b", "b", "c", "·", "·", "·"], PURPLE)
        rows = VGroup(r1, r2).arrange(DOWN, buff=0.3, aligned_edge=RIGHT)
        n = chip("default layout: no promises, may change;  structs crossing into C: #[repr(C)]", YELLOW, 19)
        fit(VGroup(top, rows, n).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(x := hl(c.lines[0], BLUE)), Create(y := hl(VGroup(*c.lines[2:4]), PURPLE)))
        self.L(2, FadeIn(a), FadeOut(y), Transform(x, hl(VGroup(a.lines[1], a.lines[3]), BLUE)), FadeIn(r1))
        self.L(3, Transform(x, hl(a.lines[2], PURPLE)), FadeIn(r2))
        self.L(4, up(n))
        self.L(5, Transform(x, hl(a.lines[4], GREEN)))


# ---------------------------------------------------------------- libc
LIBC = file("libc_call.rs")


class Libc(Sec):
    SID = "libc"

    def body(self):
        t = title("Calling C: an extern \"C\" block")
        c = rs(LIBC, 18, head="demo/libc_call.rs")
        a = tm(cmd("./libc_call"), 17)
        n = chip("CStr: borrowed, NUL-terminated   ·   CString: owned, adds the NUL", BLUE, 20)
        fit(VGroup(c, a, n).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(LIBC, "extern \"C\"")], YELLOW)))
        self.L(1, Transform(x, hl(VGroup(*c.lines[at(LIBC, "fn strlen"):at(LIBC, "fn getpid") + 1]), YELLOW)))
        self.L(2, FadeIn(a), Transform(x, hl(a.lines[1], GREEN)))
        self.L(3, Transform(x, hl(VGroup(c.lines[at(LIBC, "let n =")], c.lines[at(LIBC, "let pid")]), RED)))
        self.L(4, Transform(x, hl(c.lines[at(LIBC, "from_bytes_with_nul")], BLUE)), up(n))


# ---------------------------------------------------------------- the C++ library
HPP = file("fdlib.hpp")
C_NM = "nm libfdlib.a | grep ' T '"


class CppLib(Sec):
    SID = "cpp_lib"

    def body(self):
        t = title("Our C++ library: fdlib")
        cls = cpp(part(HPP, "namespace fdlib {", "open_read"), 16, head="demo/fdlib.hpp (the C++ part)")
        fit(cls)
        capi = cpp(part(HPP, "// The C API", "fdlib_close"), 17, head="demo/fdlib.hpp (the C API)")
        nm = tm(cmd(C_NM), 17)
        why = chip("classes, templates, exceptions, mangled names: no ABI Rust understands", RED, 20)
        g2 = fit(VGroup(why, nm, capi).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(cls), Create(x := hl(cls.lines[1], BLUE)))
        self.L(1, Transform(x, hl(cls.lines[-1], RED)))
        self.L(2, FadeOut(cls), FadeOut(x), up(why))
        self.L(3, FadeIn(nm), Create(y := hl(VGroup(*nm.lines[5:7]), RED)))
        self.L(4, Transform(y, hl(VGroup(*nm.lines[1:5]), GREEN)), FadeIn(capi))


# ---------------------------------------------------------------- the C layer
CPPF = file("fdlib.cpp")


class Shim(Sec):
    SID = "shim"

    def body(self):
        t = title("The extern \"C\" layer")
        a = cpp(CPPF[at(CPPF, "struct fdlib_file"):at(CPPF, "extern \"C\" ssize_t")], 16,
                head="demo/fdlib.cpp (excerpt)")
        b = cpp(CPPF[at(CPPF, "extern \"C\" void fdlib_close"):], 18, head="demo/fdlib.cpp (end)")
        n = chip("memory from C++ new goes back to C++ delete: Rust never frees it", YELLOW, 20)
        fit(a)
        g2 = fit(VGroup(b, n).arrange(DOWN, buff=0.35))
        L = lambda s: a.lines[at(CPPF, s, at(CPPF, "struct fdlib_file")) - at(CPPF, "struct fdlib_file")]
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(L("struct fdlib_file"), L("fdlib::UniqueFd fd;")), BLUE)))
        self.L(2, Transform(x, hl(VGroup(L("try {"), L("return new fdlib_file")), YELLOW)))
        self.L(3, Transform(x, hl(VGroup(L("catch (const std::system_error"), L("errno = e.code()")), RED)))
        self.L(4, FadeOut(a), FadeOut(x), FadeIn(b))
        self.L(5, up(n))


# ---------------------------------------------------------------- Rust declarations
USE = file("use_fdlib.rs")
C_BUILD = "rustc --edition 2021 -O use_fdlib.rs -L . -l stdc++"


class RustDecl(Sec):
    SID = "rust_decl"

    def body(self):
        t = title("The Rust side: declarations")
        lines = part(USE, "#[repr(C)]", "fn fdlib_close")
        c = rs(lines + ["}"], 17, head="demo/use_fdlib.rs (excerpt)")
        n = chip("these declarations are promises: nothing checks them against the header", RED, 20)
        b = tm(cmd(C_BUILD), 17)
        fit(VGroup(c, n, b).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(VGroup(*c.lines[0:4]), BLUE)))
        self.L(1, Indicate(c.lines[2], color=BLUE))
        self.L(2, Transform(x, hl(VGroup(*c.lines[at(lines, "#[link"):len(lines) + 1]), YELLOW)))
        self.L(3, up(n))
        self.L(4, FadeIn(b), Transform(x, hl(b.lines[0], GREEN)))


# ---------------------------------------------------------------- the safe wrapper
class Wrapper(Sec):
    SID = "wrapper"

    def body(self):
        t = title("A safe wrapper: File")
        l1 = part(USE, "/// Safe wrapper", "Ok(File { raw })") + ["    }"]
        c1 = rs(l1, 17, head="demo/use_fdlib.rs (excerpt)")
        fit(c1)
        l2 = part(USE, "pub fn read", "Ok(n as usize)") + ["    }", ""] + part(USE, "impl Drop", "unsafe { fdlib_close") + ["    }", "}"]
        c2 = rs(l2, 17, head="demo/use_fdlib.rs (excerpt)")
        n = chip("every unsafe block has a SAFETY comment; none of them leak out", GREEN, 20)
        fit(VGroup(c2, n).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c1), Create(x := hl(VGroup(*c1.lines[1:4]), BLUE)))
        self.L(1, Transform(x, hl(c1.lines[at(l1, "CString::new")], YELLOW)))
        self.L(2, Transform(x, hl(VGroup(*c1.lines[at(l1, "let raw"):at(l1, "last_os_error") + 1]), RED)))
        self.L(3, FadeOut(c1), FadeOut(x), FadeIn(c2),
               Create(y := hl(VGroup(*c2.lines[at(l2, "let (p, len)"):at(l2, "let n =") + 1]), YELLOW)))
        self.L(4, Transform(y, hl(VGroup(*c2.lines[at(l2, "impl Drop"):at(l2, "unsafe { fdlib_close") + 1]), GREEN)))
        self.L(5, FadeOut(y), up(n))


# ---------------------------------------------------------------- run it
C_ST = [l for l in OUT if l.startswith("$ strace")][0][2:]


class RunFdlib(Sec):
    SID = "run_fdlib"

    def body(self):
        t = title("Running it: three languages, one fd")
        a = tm(cmd("./use_fdlib"), 17)
        s = tm(cmd(C_ST), 16)
        fit(VGroup(a, s).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(a), Create(x := hl(a.lines[1], GREEN)))
        self.L(1, Transform(x, hl(a.lines[2], YELLOW)))
        self.L(2, Transform(x, hl(a.lines[3], PURPLE)))
        self.L(3, FadeIn(s), Transform(x, hl(VGroup(*s.lines[1:3]), BLUE)))
        self.L(4, Transform(x, hl(s.lines[4], GREEN)))
        self.L(5, Transform(x, hl(s.lines[5], RED)))


# ---------------------------------------------------------------- Rust from C++
RSL = file("rslib.rs")
C_SL = "rustc --edition 2021 -O --crate-type staticlib --print native-static-libs rslib.rs"


class RustFromCpp(Sec):
    SID = "rust_from_cpp"

    def body(self):
        t = title("The other way: C++ calls Rust")
        l1 = part(RSL, "/// Adler-32", "(b << 16) | a") + ["}"]
        c = rs(l1, 17, head="demo/rslib.rs (excerpt)")
        fit(c)
        a = tm(grab(C_SL, "native-static-libs:") + cmd("nm librslib.a 2>/dev/null | grep ' T rs_'")
               + cmd("g++ -std=c++20 -O2 main.cpp -L . -lrslib -o main") + grab("./main", "adler32("), 16,
               head=SHORT)
        fit(a)
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(VGroup(*c.lines[1:3]), YELLOW)))
        self.L(1, Indicate(c.lines[1], color=YELLOW))
        self.L(2, Transform(x, hl(c.lines[at(l1, "from_raw_parts")], RED)))
        self.L(3, FadeOut(c), FadeOut(x), FadeIn(a), Create(y := hl(VGroup(*a.lines[2:5]), GREEN)))
        self.L(4, Transform(y, hl(a.lines[1], BLUE)))
        self.L(5, Transform(y, hl(a.lines[-1], GREEN)))


# ---------------------------------------------------------------- panics
class Panics(Sec):
    SID = "panics"

    def body(self):
        t = title("A panic must not cross into C++")
        l1 = part(RSL, "/// Parse a port", "r.unwrap_or(-1)") + ["}"]
        c = rs(l1, 17, head="demo/rslib.rs (excerpt)")
        n1 = chip("unwinding out of extern \"C\" into C++ frames: not allowed", RED, 20)
        n2 = chip("Rust 1.75 (ours): undefined behaviour;  since 1.81 (recalled): abort", YELLOW, 20)
        fit(VGroup(c, n1, n2).arrange(DOWN, buff=0.22))
        a = tm(cmd("./main"), 16)
        ls = tm(cmd("ls -l librslib.a libfdlib.a main"), 16)
        g2 = fit(VGroup(a, ls).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(l1, "let port")], RED)))
        self.L(1, up(n1))
        self.L(2, up(n2))
        self.L(3, Transform(x, hl(VGroup(c.lines[at(l1, "catch_unwind")], c.lines[at(l1, "unwrap_or")]), GREEN)))
        self.L(4, FadeOut(VGroup(c, n1, n2, x)), FadeIn(a), Create(y := hl(VGroup(*a.lines[5:8]), GREEN)))
        self.L(5, Transform(y, hl(VGroup(*a.lines[1:4]), RED)))
        self.L(6, FadeIn(ls), Transform(y, hl(VGroup(*ls.lines[2:4]), YELLOW)))


# ---------------------------------------------------------------- tools
class Tools(Sec):
    SID = "tools"

    def body(self):
        t = title("Generating the bindings")
        hand = chip("this video: every declaration written by hand", DIM, 21)
        rows = VGroup(
            VGroup(box("bindgen", 2.8, 0.8, BLUE, size=22), T("C header  ->  Rust extern block", 21)),
            VGroup(box("cbindgen", 2.8, 0.8, PURPLE, size=22), T("Rust no_mangle fns  ->  C header", 21)),
            VGroup(box("cxx", 2.8, 0.8, GREEN, size=22), T("one bridge description  ->  Rust and C++ sides", 21)),
        )
        for r in rows:
            r[1].next_to(r[0], RIGHT, buff=0.4)
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        note = chip("not used here: no crates on this VPS (tool details recalled, not run)", YELLOW, 19)
        fit(VGroup(hand, rows, note).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, up(hand))
        self.L(1, up(rows[0]))
        self.L(2, up(rows[1]))
        self.L(3, up(rows[2]))
        self.L(4, up(note))


# ---------------------------------------------------------------- mistakes
CST = file("cstr_temp.rs")
C_CST = "rustc --edition 2021 cstr_temp.rs"


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common FFI mistakes")
        c = rs(CST[at(CST, "fn main"):], 18, head="demo/cstr_temp.rs (from line 9)")
        w = tm(grab(C_CST, "warning: getting the inner", "--> cstr_temp.rs", "let p = CString", "this pointer will be invalid"),
               16, head=SHORT)
        top = fit(VGroup(c, w).arrange(DOWN, buff=0.25))
        more = chips(["C++ new -> C++ delete;  Box -> back to Rust", "catch exceptions and panics on your side of the line",
                      "no repr(C), or a wrong declaration: still links"], RED, 21)
        fit(more, top=1.8)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(c), Create(x := hl(c.lines[1], RED)))
        self.L(2, FadeIn(w), Transform(x, hl(VGroup(w.lines[1], w.lines[4]), YELLOW)))
        self.L(3, FadeOut(top), FadeOut(x), up(more[0]))
        self.L(4, up(more[1]))
        self.L(5, up(more[2]))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("unsafe", "5 operations unlocked; the borrow checker stays on", YELLOW),
                ("UB", "as bad as in C++; our use after free: garbage, valgrind found it", RED),
                ("C++ side", "a C layer, opaque handle, catch exceptions, repr(C) types", PURPLE),
                ("Rust side", "a safe type, SAFETY comments, Drop releases the handle", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.4, 0.7, c, size=21), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next in Rust  ·  rust09: iterators and closures", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, up(nx))
