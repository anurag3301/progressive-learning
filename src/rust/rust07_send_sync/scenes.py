"""rust07 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3, rustc 1.75). Long compiler
messages are shortened to whole lines and say so in their head. Code panels are the demo
files; std lines are quoted from the rust-lang/rust sources at tag 1.75.0."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart,
    Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, cells, chip, code, hl, term, title,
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


def file(name):
    return Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def rs(lines, size=18, head=None):
    return code(lines, size, head=head, language="rust")


def cpp(lines, size=18, head=None):
    return code(lines, size, head=head, language="cpp")


def tm(lines, size=17, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def reveal(t, upto=0):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def chips(items, color=BLUE, size=21, buff=0.2):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  07", 20, BLUE, weight="BOLD")
        big = T("Fearless concurrency", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("a C++ data race: no warning, a different wrong answer every run", RED, 21)
        t2 = chip("the same program in Rust: rejected, for four reasons", YELLOW, 21)
        t3 = chip("Send and Sync: data races as compile errors", PURPLE, 21)
        t4 = chip("fixes, timed: Arc<Mutex>, atomics + scoped threads, channels", GREEN, 21)
        env = T("small VPS  ·  g++ 13.3  ·  rustc 1.75  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, t1, t2, t3, t4, env).arrange(DOWN, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, up(t1))
        self.L(2, up(t2))
        self.L(3, up(t3))
        self.L(4, up(t4))
        self.L(5, up(env))


# ---------------------------------------------------------------- C++ race
RACY = file("racy.cpp")
C_O0 = "./racy; ./racy; ./racy"


class CppRace(Sec):
    SID = "cpp_race"

    def body(self):
        t = title("A data race in C++")
        c = cpp(RACY, 17, head="demo/racy.cpp")
        a = tm(cmd("g++ -std=c++20 -O0 -Wall -Wextra -pthread racy.cpp -o racy") + cmd(C_O0), 17)
        fit(VGroup(c, a).arrange(DOWN, buff=0.25))
        reveal(a, 0)
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(RACY, "long counter")], YELLOW)))
        self.L(1, Transform(x, hl(VGroup(*c.lines[at(RACY, "auto work"):at(RACY, "counter += 1") + 1]), YELLOW)))
        self.L(2, Transform(x, hl(VGroup(*c.lines[at(RACY, "std::thread a"):at(RACY, "printf") + 1]), BLUE)))
        self.L(3, FadeIn(a), show(a, 0, 1), Transform(x, hl(a.lines[0], GREEN)))
        self.L(4, show(a, 1, 5), Transform(x, hl(VGroup(*a.lines[2:5]), RED)))
        self.L(5, Indicate(VGroup(*a.lines[2:5]), color=RED))


# ---------------------------------------------------------------- interleaving
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("counter += 1 is three steps")
        steps = VGroup(*[chip(s, BLUE, 22) for s in ("load", "add 1", "store")]).arrange(RIGHT, buff=0.5)
        mem = VGroup(T("counter in memory", 18, DIM), cells(["10"], w=1.2, h=0.7, size=26)).arrange(DOWN, buff=0.1)
        t1 = T("thread 1", 24, YELLOW)
        t2 = T("thread 2", 24, PURPLE)
        r1 = VGroup(t1, box("reg = 10", 2.6, 0.7, YELLOW, size=20)).arrange(DOWN, buff=0.15)
        r2 = VGroup(t2, box("reg = 10", 2.6, 0.7, PURPLE, size=20)).arrange(DOWN, buff=0.15)
        row = VGroup(r1, mem, r2).arrange(RIGHT, buff=1.5)
        s1 = box("reg = 11 -> store", 2.6, 0.7, YELLOW, size=20)
        s2 = box("reg = 11 -> store", 2.6, 0.7, PURPLE, size=20)
        ub = chip("same memory, one writer, no synchronisation = data race = UB in C++", RED, 20)
        g = fit(VGroup(steps, row, ub).arrange(DOWN, buff=0.6))
        s1.move_to(r1[1])
        s2.move_to(r2[1])
        m11 = T("11", 26, RED, mono=True).move_to(mem[1][0])
        self.add(t)
        self.L(0, LaggedStart(*[up(s) for s in steps], lag_ratio=0.3, run_time=1.2), FadeIn(mem))
        self.L(1, FadeIn(t1), FadeIn(r1[1]))
        self.L(2, FadeIn(t2), FadeIn(r2[1]))
        self.L(3, [Transform(r1[1], s1), Transform(r2[1], s2)], [FadeOut(mem[1][0][1]), FadeIn(m11)])
        self.L(4, up(ub))


# ---------------------------------------------------------------- -O2
C_O2 = "./racy2; ./racy2; ./racy2"
C_ASM = "g++ -std=c++20 -O2 -pthread -S -o - racy.cpp | grep -E 'addq.*1000000'"


class CppO2(Sec):
    SID = "cpp_o2"

    def body(self):
        t = title("With -O2 it looks fixed")
        a = tm(cmd("g++ -std=c++20 -O2 -Wall -Wextra -pthread racy.cpp -o racy2") + cmd(C_O2), 18)
        b = tm([l.replace("\t", "    ") for l in cmd(C_ASM)], 18)
        n1 = chip("the loop became one instruction: add 1000000 to the counter", BLUE, 20)
        n2 = chip("still a race, just hidden: passes tests, fails on a busier machine", RED, 20)
        fit(VGroup(a, b, n1, n2).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[2:5]), GREEN)))
        self.L(2, FadeIn(b), Transform(x, hl(b.lines[1], BLUE)), up(n1))
        self.L(3, Indicate(b.lines[1], color=YELLOW))
        self.L(4, up(n2))


# ---------------------------------------------------------------- TSan
C_TS1 = "./racy_tsan 2>&1 | head -3"
C_TS2 = "setarch -R ./racy_tsan 2>&1 | head -24"


class Tsan(Sec):
    SID = "tsan"

    def body(self):
        t = title("ThreadSanitizer finds it, at run time")
        b0 = tm(["$ g++ -std=c++20 -O1 -g -fsanitize=thread -pthread racy.cpp -o racy_tsan"], 17)
        a = tm(grab(C_TS2, "WARNING", "Read of size", "Previous write", "Location is stack"), 17,
               head=SHORT + " (stack frames left out: both #0 are racy.cpp:10)")
        n0 = chip("first run on this VPS: \"FATAL: ThreadSanitizer: unexpected memory mapping\"", YELLOW, 19)
        n1 = chip("workaround: setarch -R (no address randomisation)", YELLOW, 19)
        n2 = chip("only races that happen in this run;  large slowdown", RED, 20)
        n3 = chip("Rust's aim: make this program impossible to write", GREEN, 21)
        fit(VGroup(b0, a, n0, n1, n2, n3).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, FadeIn(b0))
        self.L(1, FadeIn(a), Create(x := hl(VGroup(*a.lines[1:3]), RED)), Create(y := hl(a.lines[3], RED)))
        self.L(2, up(n0), up(n1))
        self.L(3, FadeOut(x), FadeOut(y), up(n2))
        self.L(4, up(n3))


# ---------------------------------------------------------------- Rust: E0373
RRS = file("racy.rs")
C_RR = "rustc --edition 2021 racy.rs"


class RustRacy(Sec):
    SID = "rust_racy"

    def body(self):
        t = title("The same program in Rust")
        c = rs(RRS, 16, head="demo/racy.rs")
        e = tm(grab(C_RR, "error[E0373]", "--> racy.rs:6:27", "may outlive borrowed value", "is borrowed here",
                    "note: function requires", "help: to force", "move ||"), 16, head=SHORT)
        s = tm(grab(C_RR, "aborting due to 4", "Some errors have")[1:], 16, head="(end of the same output, shortened)")
        g = VGroup(c, VGroup(e, s).arrange(DOWN, buff=0.2, aligned_edge=LEFT)).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(e), FadeIn(s), Create(x := hl(e.lines[1], RED)))
        self.L(2, Transform(x, hl(e.lines[5], YELLOW)))
        self.L(3, Transform(x, hl(c.lines[at(RRS, "let a = thread::spawn")], YELLOW)))
        self.L(4, Transform(x, hl(VGroup(*e.lines[6:8]), BLUE)))
        self.L(5, Transform(x, hl(s.lines[1], PURPLE)))


class RustAlias(Sec):
    SID = "rust_alias"

    def body(self):
        t = title("E0499: two mutable borrows")
        e = tm(grab(C_RR, "error[E0499]", "first mutable borrow occurs here", "second mutable borrow occurs here"),
               18, head=SHORT)
        r = VGroup(box("closure a", 2.6, 0.8, YELLOW, size=22, sub="&mut counter"),
                   box("counter", 2.2, 0.8, BLUE, size=22),
                   box("closure b", 2.6, 0.8, PURPLE, size=22, sub="&mut counter")).arrange(RIGHT, buff=1.2)
        rule = chip("rust02's rule: aliasing XOR mutability", GREEN, 22)
        one = chip("one thread: no iterator invalidation   ·   two threads: no data race", BLUE, 20)
        same = chip("no special thread rule needed: the borrow checker already says no", PURPLE, 20)
        fit(VGroup(e, r, rule, one, same).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(e), Create(x := hl(e.lines[1], RED)))
        self.L(1, FadeIn(r), Transform(x, hl(VGroup(*e.lines[2:4]), RED)))
        self.L(2, up(rule))
        self.L(3, up(one))
        self.L(4, up(same))


# ---------------------------------------------------------------- scoped threads
SCO = file("scoped.rs")
C_SC = "rustc --edition 2021 scoped.rs"


class Scoped(Sec):
    SID = "scoped"

    def body(self):
        t = title("Scoped threads (Rust 1.63+)")
        c = rs(SCO[2:], 16, head="demo/scoped.rs (from line 3)")
        e = tm(grab(C_SC, "error[E0499]", "--> scoped.rs", "first mutable borrow", "second mutable borrow",
                    "aborting due to previous error"), 16, head=SHORT)
        n1 = chip("every thread spawned in the scope is joined before scope returns", GREEN, 19)
        n2 = chip("next: mutate through a shared reference = interior mutability", BLUE, 19)
        g = VGroup(c, VGroup(e, n1, n2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(SCO, "thread::scope") - 2], GREEN)))
        self.L(1, Transform(x, hl(VGroup(*c.lines[at(SCO, "thread::scope") - 2:at(SCO, "println") - 2]), GREEN)), up(n1))
        self.L(2, Indicate(n1, color=GREEN))
        self.L(3, FadeIn(e), Transform(x, hl(VGroup(*e.lines[1:5]), RED)))
        self.L(4, up(n2))
        self.L(5, Indicate(n2, color=BLUE))


# ---------------------------------------------------------------- Cell
CEL = file("cell.rs")
C_CE = "rustc --edition 2021 cell.rs"


class CellScene(Sec):
    SID = "cell"

    def body(self):
        t = title("Cell: not Sync")
        c = rs(CEL[2:], 16, head="demo/cell.rs (from line 3)")
        e = tm(grab(C_CE, "error[E0277]", "--> cell.rs:10:21", "help: the trait `Sync`",
                    "required for `&Cell<u64>`"), 16, head=SHORT)
        sug = chip("rustc's note suggests: std::sync::RwLock or std::sync::atomic::AtomicU64", GREEN, 19)
        fit(VGroup(c, e, sug).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(CEL, "counter.set") - 2], YELLOW)))
        self.L(1, FadeIn(e), Transform(x, hl(e.lines[1], RED)))
        self.L(2, Transform(x, hl(e.lines[3], RED)))
        self.L(3, Transform(x, hl(e.lines[4], PURPLE)))
        self.L(4, FadeOut(x), up(sug))


# ---------------------------------------------------------------- Send and Sync
class SendSync(Sec):
    SID = "send_sync"

    def body(self):
        t = title("Send and Sync")
        m = rs(["pub unsafe auto trait Send {",
                "pub unsafe auto trait Sync {",
                "unsafe impl<T: Sync + ?Sized> Send for &T {}"], 20,
               head="library/core/src/marker.rs, rust 1.75.0 (excerpt)")
        s1 = chip("Send: \"Types that can be transferred across thread boundaries.\"", YELLOW, 20)
        s2 = chip("Sync: \"Types for which it is safe to share references between threads.\"", PURPLE, 20)
        chain = VGroup(*[box(s, 3.0, 0.7, c, size=19) for s, c in (
            ("closure: Send?", BLUE), ("&Cell: Send?", BLUE), ("Cell: Sync?", RED))]).arrange(RIGHT, buff=0.9)
        why = chip("Cell::get / set are plain loads and stores: the C++ race again", RED, 20)
        fit(VGroup(m, s1, s2, chain, why).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(m))
        self.L(1, up(s1), Create(x := hl(m.lines[0], YELLOW)))
        self.L(2, up(s2), Transform(x, hl(m.lines[1], PURPLE)))
        self.L(3, Transform(x, hl(m.lines[2], GREEN)))
        self.L(4, LaggedStart(*[up(b) for b in chain], lag_ratio=0.4, run_time=1.5))
        self.L(5, up(why))


# ---------------------------------------------------------------- auto traits / table
TRA = file("traits.rs")


class Auto(Sec):
    SID = "auto"

    def body(self):
        t = title("Auto traits")
        n1 = chip("struct is Send if all fields are Send; Sync if all fields are Sync", BLUE, 20)
        n2 = chip("opt out: impl !Sync for Cell / RefCell;  impl !Send, !Sync for Rc", RED, 20)
        n3 = chip("opt in: unsafe impl Send / Sync (raw pointers are neither)", YELLOW, 20)
        top = VGroup(n1, n2, n3).arrange(DOWN, buff=0.2)
        c = rs(TRA[7:], 15, head="demo/traits.rs (from line 8)")
        a = tm(cmd("./traits"), 16)
        fit(top)
        g = fit(VGroup(c, a).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(n1))
        self.L(2, up(n2))
        self.L(3, up(n3))
        self.L(4, FadeOut(top), FadeIn(g))
        o = 7
        self.L(5, Create(VGroup(hl(c.lines[at(TRA, "Cell<u64>>();  ") - o], YELLOW),
                                hl(c.lines[at(TRA, "Mutex<Cell") - o], GREEN),
                                hl(c.lines[at(TRA, "MutexGuard<u64>>()") - o], PURPLE))))


# ---------------------------------------------------------------- Rc
RCS = file("rc.rs")
C_RC = "rustc --edition 2021 rc.rs"


class RcScene(Sec):
    SID = "rc"

    def body(self):
        t = title("Rc is not Send; Arc is")
        c = rs(RCS[2:], 16, head="demo/rc.rs (from line 3)")
        e = tm(grab(C_RC, "error[E0277]", "--> rc.rs:10:27"), 16, head=SHORT)
        sp = rs(["pub fn spawn<F, T>(f: F) -> JoinHandle<T>",
                 "where",
                 "    F: FnOnce() -> T,",
                 "    F: Send + 'static,",
                 "    T: Send + 'static,"], 16, head="library/std/src/thread/mod.rs, rust 1.75.0")
        ar = rs(["impl<T: ?Sized, A: Allocator> !Send for Rc<T, A> {}",
                 "unsafe impl<T: ?Sized + Sync + Send, A: Allocator + Send> Send for Arc<T, A> {}"], 16,
                head="library/alloc/src/{rc,sync}.rs, rust 1.75.0 (one line each)")
        g1 = fit(VGroup(c, e, sp).arrange(DOWN, buff=0.2))
        why = chip("Rc's count is a plain integer: clone/drop on two threads = race, double free", RED, 19)
        cond = chip("Arc<Cell<u64>> is still rejected: Arc shares, it does not make sharing safe", YELLOW, 19)
        g2 = fit(VGroup(ar, why, cond).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(e), Create(x := hl(e.lines[1], RED)))
        self.L(2, FadeIn(sp), Transform(x, hl(VGroup(*sp.lines[3:5]), YELLOW)))
        self.L(3, FadeOut(g1), FadeOut(x), FadeIn(ar), up(why), Create(y := hl(ar.lines[0], RED)))
        self.L(4, Transform(y, hl(ar.lines[1], GREEN)))
        self.L(5, up(cond))


# ---------------------------------------------------------------- Arc<Mutex>
FIX = file("fixed.rs")


def fsrc(first, last):
    a = at(FIX, first)
    return FIX[a:at(FIX, last, a) + 1]


class FixMutex(Sec):
    SID = "fix_mutex"

    def body(self):
        t = title("Fix 1: Arc<Mutex<u64>>")
        lines = fsrc("fn arc_mutex", "fn scoped_atomic")[:-1]
        c = rs(lines, 17, head="demo/fixed.rs (excerpt)")
        m = rs(["unsafe impl<T: ?Sized + Send> Send for Mutex<T> {}",
                "unsafe impl<T: ?Sized + Send> Sync for Mutex<T> {}"], 16,
               head="library/std/src/sync/mutex.rs, rust 1.75.0")
        a = tm(grab("./fixed", "Arc<Mutex<u64>>"), 17)
        right = VGroup(m, a).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(VGroup(c, right).arrange(RIGHT, buff=0.3, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(c.lines[at(lines, "Arc::new")], YELLOW)))
        self.L(1, Transform(x, hl(c.lines[at(lines, "Arc::clone")], YELLOW)))
        self.L(2, Transform(x, hl(c.lines[at(lines, "lock().unwrap() += 1")], GREEN)))
        self.L(3, Indicate(c.lines[at(lines, "lock().unwrap() += 1")], color=GREEN))
        self.L(4, FadeIn(m), Transform(x, hl(m.lines[1], PURPLE)))
        self.L(5, FadeIn(a), Transform(x, hl(a.lines[1], GREEN)))


GUA = file("guard.rs")
C_GU = "rustc --edition 2021 guard.rs"


class Guard(Sec):
    SID = "guard"

    def body(self):
        t = title("A MutexGuard cannot move to another thread")
        c = rs(GUA[2:], 17, head="demo/guard.rs (from line 3)")
        e = tm(grab(C_GU, "error[E0277]", "--> guard.rs:10:17"), 16, head=SHORT)
        m = rs(["impl<T: ?Sized> !Send for MutexGuard<'_, T> {}",
                "unsafe impl<T: ?Sized + Sync> Sync for MutexGuard<'_, T> {}"], 16,
               head="library/std/src/sync/mutex.rs, rust 1.75.0")
        why = chip("likely reason: some platforms require unlock on the locking thread", YELLOW, 19)
        cpp_ = chip("C++: unlocking on another thread compiles; here it is a type error", BLUE, 19)
        fit(VGroup(c, e, m, VGroup(why, cpp_).arrange(DOWN, buff=0.15)).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(VGroup(*c.lines[at(GUA, "let g") - 2:at(GUA, "let g")]), YELLOW)))
        self.L(1, FadeIn(e), Transform(x, hl(e.lines[1], RED)))
        self.L(2, FadeIn(m), Transform(x, hl(m.lines[0], RED)))
        self.L(3, up(why))
        self.L(4, up(cpp_))
        self.L(5, Transform(x, hl(m.lines[1], GREEN)))


class Atomic(Sec):
    SID = "atomic"

    def body(self):
        t = title("Fix 2: an atomic and scoped threads")
        lines = fsrc("fn scoped_atomic", "fn channel")[:-1]
        c = rs(lines, 18, head="demo/fixed.rs (excerpt)")
        a = tm(grab("./fixed", "AtomicU64 + scope"), 17)
        n = chip("memory orderings: their own video in the C++ track (cpp30)", BLUE, 19)
        fit(VGroup(c, a, n).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(x := hl(VGroup(*c.lines[at(lines, "AtomicU64::new"):at(lines, "s.spawn") + 1]), YELLOW)))
        self.L(2, Transform(x, hl(c.lines[at(lines, "fetch_add")], GREEN)))
        self.L(3, Transform(x, hl(VGroup(c.lines[at(lines, "}); // every")], c.lines[at(lines, "counter.load")]), BLUE)))
        self.L(4, FadeIn(a), Transform(x, hl(a.lines[1], GREEN)), up(n))


class Channel(Sec):
    SID = "channel"

    def body(self):
        t = title("Fix 3: share nothing, send results")
        lines = fsrc("fn channel", "fn local_sums")[:-1]
        c = rs(lines, 17, head="demo/fixed.rs (excerpt)")
        a = tm(grab("./fixed", "mpsc channel"), 17)
        go = chip("\"share memory by communicating\" (the Go proverb)", PURPLE, 20)
        fit(VGroup(c, a, go).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(VGroup(*c.lines[at(lines, "let mut local"):at(lines, "tx.send") + 1]), YELLOW)))
        self.L(1, Transform(x, hl(VGroup(c.lines[at(lines, "mpsc::channel")], c.lines[at(lines, "tx.clone()")]), BLUE)))
        self.L(2, Transform(x, hl(c.lines[at(lines, "tx.send")], GREEN)))
        self.L(3, Transform(x, hl(VGroup(c.lines[at(lines, "drop(tx)")], c.lines[at(lines, "rx.iter()")]), RED)), FadeIn(a))
        self.L(4, up(go))


# ---------------------------------------------------------------- timings
class Timings(Sec):
    SID = "timings"

    def body(self):
        t = title("Timed: 2 threads (measured on a small VPS)")
        a = tm(cmd("./fixed", 0), 17)
        b = tm(cmd("./fixed", 1), 17)
        c = tm(cmd("./fixed 10000000"), 17)
        les = chip("the fastest synchronisation is the one you do not need", GREEN, 21)
        g = fit(VGroup(VGroup(a, b).arrange(RIGHT, buff=0.3, aligned_edge=UP), c, les).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, Create(x := VGroup(hl(a.lines[1], RED), hl(b.lines[1], RED))))
        self.L(2, Transform(x, VGroup(hl(a.lines[2], YELLOW), hl(b.lines[2], YELLOW))))
        self.L(3, Transform(x, VGroup(hl(VGroup(*a.lines[3:5]), GREEN), hl(VGroup(*b.lines[3:5]), GREEN))))
        self.L(4, FadeIn(c), Transform(x, hl(VGroup(*c.lines[1:5]), BLUE)))
        self.L(5, up(les))


# ---------------------------------------------------------------- poison
POI = file("poison.rs")


class Poison(Sec):
    SID = "poison"

    def body(self):
        t = title("Poisoning")
        c = rs(POI[5:], 16, head="demo/poison.rs (from line 6)")
        a = tm(cmd("./poison"), 17)
        fit(VGroup(c, a).arrange(DOWN, buff=0.22))
        reveal(a, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*c.lines[at(POI, "d.lock()") - 5:at(POI, "panic!") - 4]), RED)), show(a, 1, 3))
        self.L(2, show(a, 3, 5), Transform(x, hl(a.lines[4], YELLOW)))
        self.L(3, show(a, 5, 6), Transform(x, hl(a.lines[5], RED)))
        self.L(4, show(a, 6, 7), Transform(x, hl(a.lines[6], GREEN)))


class Limits(Sec):
    SID = "limits"

    def body(self):
        t = title("What Rust does not prevent")
        items = chips(["data races: prevented at compile time",
                       "deadlocks: two locks taken in opposite order still hang",
                       "logic races: check, unlock, act on a stale check",
                       "unsafe impl Send / Sync: a promise the compiler cannot check",
                       "the most painful class of bug is now a compile error"], BLUE, 21)
        for ch, col in zip(items, (GREEN, RED, RED, YELLOW, GREEN)):
            ch[0].set_stroke(col)
        fit(items, top=2.3)
        self.add(t)
        for i in range(5):
            self.L(i, up(items[i]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("C++ race", "lost increments at -O0, hidden by one add at -O2; TSan at run time", RED),
                ("Rust", "rejected: borrow rules + spawn's 'static bound", YELLOW),
                ("Send / Sync", "move to a thread / share a reference;  &T: Send iff T: Sync", PURPLE),
                ("std", "Cell, Rc opt out;  Arc, Mutex, atomics, channels opt in, with conditions", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.6, 0.7, c, size=21), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next in Rust  ·  rust08: unsafe Rust and FFI", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, up(nx))
