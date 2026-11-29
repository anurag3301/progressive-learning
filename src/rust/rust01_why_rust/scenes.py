"""rust01 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, rustc 1.75). Long compiler lines are
wrapped or shortened, and the panel head says so."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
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


def rs(lines, size=18, head=None, **kw):
    return code(lines, size, head=head, language="rust", **kw)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  01", 20, BLUE, weight="BOLD")
        big = T("Rust ownership for C++ programmers", 54, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.0)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        cpp = chip("C++: RAII by discipline", PURPLE, 22)
        rust = chip("Rust: RAII enforced by the compiler", GREEN, 22)
        VGroup(cpp, rust).arrange(RIGHT, buff=0.5).next_to(bar, DOWN, buff=0.5)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(cpp))
        self.L(1, FadeIn(rust, shift=LEFT * 0.2))
        topics = VGroup(*[chip(s, YELLOW, 20) for s in ("move by default", "Drop as RAII", "the borrow rule")])
        topics.arrange(RIGHT, buff=0.3).next_to(VGroup(cpp, rust), DOWN, buff=0.45)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.2))
        same = T("one file handle, written twice: handle.cpp and handle.rs", 22, FG).next_to(topics, DOWN, buff=0.45)
        self.L(3, FadeIn(same, shift=UP * 0.2))
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  rustc 1.75  ·  all output is real", 20, GREEN)
        env.next_to(same, DOWN, buff=0.4)
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("The three ownership rules", "The Rust Programming Language, chapter 4.1")
        self.add(t)
        self.L(0, 0.3)
        rules = [("1", "Each value in Rust has an owner.", BLUE),
                 ("2", "There can only be one owner at a time.", YELLOW),
                 ("3", "When the owner goes out of scope, the value will be dropped.", GREEN)]
        g = VGroup()
        for n, s, c in rules:
            r = VGroup(box(n, 0.8, 0.7, c, size=26), T(s, 24, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        n3 = chip("rule 3 = RAII: a destructor at the end of the scope", GREEN, 20)
        n2 = chip("rule 2 is new: assignment moves, the compiler tracks the owner", YELLOW, 20)
        allg = VGroup(g, n3, n2).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.4)
        for i in range(3):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(4, FadeIn(n3, shift=UP * 0.2), Indicate(g[2][0], color=GREEN))
        self.L(5, FadeIn(n2, shift=UP * 0.2), Indicate(g[1][0], color=YELLOW))


# ---------------------------------------------------------------- C++ handle
CPP_CLASS = ["class FileHandle {",
             "    int fd_ = -1;",
             "    const char* name_;",
             "public:",
             "    FileHandle(const char* path, const char* name)",
             "        : fd_(::open(path, O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644)),",
             "          name_(name) {",
             '        std::printf("open  %s -> fd %d\\n", name_, fd_);',
             "    }",
             "    FileHandle(FileHandle&& o) noexcept",
             "        : fd_(std::exchange(o.fd_, -1)), name_(o.name_) {}",
             "    FileHandle(const FileHandle&) = delete;",
             "    FileHandle& operator=(const FileHandle&) = delete;",
             "    ~FileHandle() {",
             '        std::printf("close %s (fd %d)\\n", name_, fd_);',
             "        if (fd_ != -1) ::close(fd_);",
             "    }"]
CPP_MAIN = ['void consume(FileHandle h) { h.write("consumed\\n"); }',
            " ",
            "int main() {",
            '    FileHandle a("/tmp/rust01_a.txt", "a");',
            '    a.write("hello\\n");',
            "    FileHandle b = std::move(a);",
            '    a.write("oops\\n");              // use after move: compiles, fails at run time',
            "    consume(std::move(b));",
            '    std::puts("end of main");',
            "}"]


class CppHandle(Sec):
    SID = "cpp_handle"

    def body(self):
        t = title("The C++ handle")
        c = code(CPP_CLASS, 18, head="demo/handle.cpp (excerpt, long lines wrapped, write() omitted)")
        fit(c, t)
        m = code(CPP_MAIN, 18, head="demo/handle.cpp (excerpt)")
        fit(m, t)
        self.add(t)
        b = hl(VGroup(*c.lines[0:3]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[4:9]))))
        self.L(2, swap(b, hl(VGroup(*c.lines[9:11]), GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[11:13]), PURPLE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[13:17]), YELLOW)))
        b2 = hl(m.lines[6], RED)
        self.L(5, [FadeOut(c), FadeOut(b), FadeIn(m)], Create(b2))


# ---------------------------------------------------------------- C++ run
CPP_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra handle.cpp -o handle_cpp && ./handle_cpp",
           "open  a -> fd 3",
           "write a: 6",
           "write a: -1 (failed)",
           "write a: 9",
           "close a (fd 3)",
           "end of main",
           "close a (fd -1)",
           "close a (fd -1)"]
CPP_TRACE = ["$ strace -e trace=openat,write,close -o trace_cpp.txt ./handle_cpp >/dev/null",
             "$ sed -n '/rust01_a/,$p' trace_cpp.txt | grep -v 'write(1'",
             'openat(AT_FDCWD, "/tmp/rust01_a.txt", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0644) = 3',
             'write(3, "hello\\n", 6)                  = 6',
             'write(-1, "oops\\n", 5)                  = -1 EBADF (Bad file descriptor)',
             'write(3, "consumed\\n", 9)               = 9',
             "close(3)                                = 0",
             "+++ exited with 0 +++"]


class CppRun(Sec):
    SID = "cpp_run"

    def body(self):
        t = title("C++: compiles cleanly, fails at run time")
        r = term(CPP_RUN, 19, head=ENV)
        s = term(CPP_TRACE, 19, head=ENV)
        g = VGroup(r, s).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        reveal(r, 1)
        self.add(t)
        b = hl(r.lines[0], GREEN)
        self.L(0, FadeIn(r), Create(b))
        self.L(1, show(r, 1, 3), swap(b, hl(r.lines[2], GREEN)))
        self.L(2, show(r, 3, 4), swap(b, hl(r.lines[3], RED)))
        self.L(3, FadeIn(s, shift=UP * 0.2), swap(b, hl(s.lines[4], RED)))
        self.L(4, show(r, 4, 7), swap(b, VGroup(hl(r.lines[5], BLUE), hl(s.lines[6], BLUE))))
        self.L(5, show(r, 7, 9), swap(b, hl(VGroup(*r.lines[7:9]), YELLOW)))
        n = chip("correct only because of the -1 check; misuse still compiles", RED, 20)
        n.next_to(r, RIGHT, buff=0.3).align_to(r, DOWN)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(6, FadeOut(b), FadeIn(n, shift=UP * 0.2))


# ---------------------------------------------------------------- Rust handle
RS_A = ["struct FileHandle {",
        "    file: File,",
        "    name: &'static str,",
        "}",
        " ",
        "impl FileHandle {",
        "    fn create(path: &str, name: &'static str) -> FileHandle {",
        '        let file = File::create(path).expect("create failed");',
        '        println!("open  {} -> fd {}", name, file.as_raw_fd());',
        "        FileHandle { file, name }",
        "    }",
        "    fn write(&mut self, s: &str) {",
        '        let n = self.file.write(s.as_bytes()).expect("write failed");',
        '        println!("write {}: {}", self.name, n);',
        "    }",
        "}"]
RS_B = ["impl Drop for FileHandle {",
        "    fn drop(&mut self) {",
        "        // runs first; then the `file` field is dropped, which closes the fd",
        '        println!("close {} (fd {})", self.name, self.file.as_raw_fd());',
        "    }",
        "}",
        "fn consume(mut h: FileHandle) {",
        '    h.write("consumed\\n");',
        "} // h is dropped here",
        "fn main() {",
        '    let mut a = FileHandle::create("/tmp/rust01_a.txt", "a");',
        '    a.write("hello\\n");',
        "    let b = a; // move: `a` can no longer be used",
        "    #[cfg(oops)]",
        '    a.write("oops\\n");',
        "    consume(b); // move into the function",
        '    println!("end of main");',
        "}"]


class RustHandle(Sec):
    SID = "rust_handle"

    def body(self):
        t = title("The Rust handle")
        a = rs(RS_A, 18, head="demo/handle.rs (excerpt)")
        fit(a, t)
        bb = rs(RS_B, 18, head="demo/handle.rs (excerpt, blank lines removed)")
        fit(bb, t)
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        b = hl(VGroup(*a.lines[0:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*a.lines[6:11]))))
        self.L(3, swap(b, hl(a.lines[11], YELLOW)))
        n = chip("no move ctor, no copy ctor, no = delete: move-only by default", GREEN, 20)
        n.next_to(a, DOWN, buff=0.2)
        if n.get_bottom()[1] < BOTTOM:
            n.move_to(a).align_to(a, DOWN).shift(UP * 0.4 + RIGHT * 2.0)
        self.L(4, FadeOut(b), FadeIn(n, shift=UP * 0.2))
        b2 = hl(VGroup(*bb.lines[0:6]), GREEN)
        self.L(5, [FadeOut(a), FadeOut(n), FadeIn(bb)], Create(b2))
        self.L(6, swap(b2, hl(VGroup(*bb.lines[12:15]), RED)))


# ---------------------------------------------------------------- Rust run
RS_RUN = ["$ rustc -O --edition 2021 handle.rs -o handle_rs && ./handle_rs",
          "open  a -> fd 3",
          "write a: 6",
          "write a: 9",
          "close a (fd 3)",
          "end of main"]
RS_TRACE = ["$ strace -e trace=openat,write,close -o trace_rs.txt ./handle_rs >/dev/null",
            "$ sed -n '/rust01_a/,$p' trace_rs.txt",
            'openat(AT_FDCWD, "/tmp/rust01_a.txt", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0666) = 3',
            'write(1, "open  a -> fd 3\\n", 16)       = 16',
            'write(3, "hello\\n", 6)                  = 6',
            'write(1, "write a: 6\\n", 11)            = 11',
            'write(3, "consumed\\n", 9)               = 9',
            'write(1, "write a: 9\\n", 11)            = 11',
            'write(1, "close a (fd 3)\\n", 15)        = 15',
            "close(3)                                = 0",
            'write(1, "end of main\\n", 12)           = 12',
            "+++ exited with 0 +++"]


class RustRun(Sec):
    SID = "rust_run"

    def body(self):
        t = title("Rust: one close, nothing for moved-from values")
        r = term(RS_RUN, 19, head=ENV)
        s = term(RS_TRACE, 19, head=ENV)
        g = VGroup(r, s).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[1:6]))
        self.L(1, Create(b))
        n = chip("no close for moved-from a and b", GREEN, 20)
        n.next_to(r, RIGHT, buff=0.3).align_to(r, DOWN)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(2, swap(b, hl(r.lines[4], GREEN)), FadeIn(n, shift=LEFT * 0.2))
        n2 = chip("after a move the variable is gone: no moved-from state", GREEN, 20).move_to(n, aligned_edge=RIGHT)
        self.L(3, [FadeOut(n), FadeIn(n2)])
        self.L(4, FadeIn(s, shift=UP * 0.2), swap(b, hl(VGroup(*s.lines[8:10]), YELLOW)))
        self.L(5, swap(b, hl(s.lines[2], BLUE)))


# ---------------------------------------------------------------- Rust oops
RS_ERR = ["$ rustc -O --edition 2021 --cfg oops handle.rs -o handle_oops",
          "error[E0382]: borrow of moved value: `a`",
          "  --> handle.rs:40:5",
          "   |",
          '36 |     let mut a = FileHandle::create("/tmp/rust01_a.txt", "a");',
          "   |         ----- move occurs because `a` has type `FileHandle`,",
          "   |               which does not implement the `Copy` trait",
          '37 |     a.write("hello\\n");',
          "38 |     let b = a; // move: `a` can no longer be used",
          "   |             - value moved here",
          "39 |     #[cfg(oops)]",
          '40 |     a.write("oops\\n");',
          "   |     ^ value borrowed here after move",
          " ",
          "error: aborting due to previous error",
          " ",
          "For more information about this error, try `rustc --explain E0382`."]


class RustOops(Sec):
    SID = "rust_oops"

    def body(self):
        t = title("Use after move: a compile error")
        e = term(RS_ERR, 19, head=ENV + "  (long line wrapped)")
        fit(e, t)
        reveal(e, 1)
        self.add(t)
        self.L(0, FadeIn(e))
        b = hl(e.lines[1], RED)
        self.L(1, show(e, 1, 17), Create(b))
        self.L(2, swap(b, VGroup(hl(e.lines[4], BLUE), hl(VGroup(*e.lines[8:10]), YELLOW),
                                 hl(VGroup(*e.lines[11:13]), RED))))
        self.L(3, swap(b, hl(VGroup(*e.lines[5:7]), PURPLE)))
        self.L(4, swap(b, hl(e.lines[1], GREEN)))
        self.L(5, swap(b, hl(e.lines[16], BLUE)))


# ---------------------------------------------------------------- move differences
class MoveDiff(Sec):
    SID = "move_diff"

    def body(self):
        t = title("A Rust move is not a C++ move")
        self.add(t)
        self.L(0, 0.3)
        left = VGroup(T("C++ move", 28, PURPLE, weight="BOLD"),
                      T("a function you write\nruns your code\nsource must stay destructible", 22, FG))
        right = VGroup(T("Rust move", 28, GREEN, weight="BOLD"),
                       T("always a copy of the bytes (memcpy)\ncannot be customised\nsource is treated as uninitialised", 22, FG))
        for g in (left, right):
            g.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        cols = VGroup(left, right).arrange(RIGHT, buff=1.2, aligned_edge=UP)
        fh = VGroup(box("fd 3", 1.6, 0.7, BLUE, size=20), box("name ref", 2.0, 0.7, BLUE, size=20)).arrange(RIGHT, buff=0)
        fh2 = fh.copy()
        mem = VGroup(VGroup(T("a", 20, DIM), fh), VGroup(T("b", 20, DIM), fh2))
        for m in mem:
            m.arrange(RIGHT, buff=0.2)
        mem.arrange(RIGHT, buff=1.2)
        n1 = chip("no move ctor, no self-move check, no -1 sentinel", GREEN, 20)
        n2 = chip("moved on some paths only? a hidden drop flag decides at scope end", YELLOW, 20)
        n3 = chip("values may be moved in memory any time; self-referential types need Pin (later)", PURPLE, 20)
        allg = VGroup(cols, mem, n1, n2, n3).arrange(DOWN, buff=0.3)
        fit(allg, t, buff=0.35)
        self.L(1, FadeIn(left, shift=RIGHT * 0.2))
        self.L(2, FadeIn(right, shift=LEFT * 0.2))
        self.L(3, FadeIn(mem[0]), FadeIn(mem[1][0]), TransformFromCopy(fh, fh2),
               mem[0][1].animate.set_opacity(0.3))
        self.L(4, FadeIn(n1, shift=UP * 0.2))
        self.L(5, FadeIn(n2, shift=UP * 0.2))
        self.L(6, FadeIn(n3, shift=UP * 0.2))


# ---------------------------------------------------------------- Copy and Clone
COPY_SRC = ["#[derive(Clone, Copy, Debug)]",
            "struct Point { x: i32, y: i32 }",
            "...",
            "    let n: i32 = 5;",
            "    let m = n; // i32 is Copy: n is still usable",
            '    println!("n={n} m={m}");',
            "    let p = Point { x: 1, y: 2 };",
            "    let q = p; // Point derives Copy: a bitwise copy",
            '    println!("p={p:?} q={q:?}");',
            '    let s = String::from("heap text");',
            "    let t = s.clone(); // an explicit deep copy",
            "    let u = s; // a move: s is gone",
            '    println!("t={t} u={u}");']
COPY_OUT = ["$ rustc --edition 2021 copy.rs -o copy_rs && ./copy_rs",
            "n=5 m=5",
            "p=Point { x: 1, y: 2 } q=Point { x: 1, y: 2 }",
            "t=heap text u=heap text"]


class Copy(Sec):
    SID = "copy"

    def body(self):
        t = title("Copy, Clone and move")
        c = rs(COPY_SRC, 18, head="demo/copy.rs (excerpt, reformatted)")
        o = term(COPY_OUT, 18, head=ENV)
        g = VGroup(c, o).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        reveal(o, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(o))
        b = hl(VGroup(*c.lines[3:6]), GREEN)
        self.L(1, Create(b), show(o, 1, 2))
        self.L(2, swap(b, VGroup(hl(VGroup(*c.lines[0:2]), GREEN), hl(VGroup(*c.lines[6:9]), GREEN))), show(o, 2, 3))
        self.L(3, swap(b, hl(c.lines[11], YELLOW)), show(o, 3, 4))
        self.L(4, swap(b, hl(c.lines[10], BLUE)))
        n = chip("Copy and Drop are mutually exclusive", RED, 20)
        n.next_to(o, RIGHT, buff=0.3).align_to(o, UP)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(5, FadeOut(b), FadeIn(n, shift=LEFT * 0.2))


COPY_ERR = ["$ rustc --edition 2021 --cfg oops copy.rs -o copy_oops      # shortened, long lines wrapped",
            "error[E0382]: borrow of moved value: `s`",
            "  --> copy.rs:23:15",
            "   |",
            '19 |     let s = String::from("heap text");',
            "   |         - move occurs because `s` has type `String`,",
            "   |           which does not implement the `Copy` trait",
            "20 |     let t = s.clone(); // an explicit deep copy",
            "21 |     let u = s; // a move: s is gone",
            "   |             - value moved here",
            "22 |     #[cfg(oops)]",
            '23 |     println!("{s}");',
            "   |               ^^^ value borrowed here after move",
            "help: consider cloning the value if the performance cost is acceptable",
            "   |",
            "21 |     let u = s.clone(); // a move: s is gone",
            "   |              ++++++++"]


class CopyOops(Sec):
    SID = "copy_oops"

    def body(self):
        t = title("Using a moved String")
        e = term(COPY_ERR, 19, head=ENV)
        fit(e, t)
        self.add(t)
        b = hl(e.lines[1], RED)
        self.L(0, FadeIn(e, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*e.lines[5:7]), PURPLE)))
        self.L(2, swap(b, hl(VGroup(*e.lines[13:17]), GREEN)))
        n = chip("the expensive operation is the explicit one", YELLOW, 20)
        n.move_to(e).align_to(e, RIGHT).align_to(e.lines[8], DOWN).shift(LEFT * 0.3)
        self.L(3, FadeIn(n, shift=LEFT * 0.2))
        n2 = chip("C++: pass by value copies; std::move avoids it", PURPLE, 20).move_to(n, aligned_edge=RIGHT)
        self.L(4, [FadeOut(n), FadeIn(n2)])


# ---------------------------------------------------------------- defaults table
ROWS = [("assign / pass by value", "copies", "moves"),
        ("deep copy", "implicit", "explicit .clone()"),
        ("use after move", "allowed, unspecified value", "compile error"),
        ("dtor of moved-from object", "always runs", "never runs"),
        ("move-only type", "= delete the copies", "the default")]


class Defaults(Sec):
    SID = "defaults"

    def body(self):
        t = title("The defaults, side by side")
        self.add(t)
        widths = [4.4, 4.0, 3.8]
        def row(vals, cols, size=22):
            r = VGroup()
            x = -sum(widths) / 2
            for v, w, c in zip(vals, widths, cols):
                cell = T(v, size, c)
                cell.move_to([x + 0.1, 0, 0], aligned_edge=LEFT)
                r.add(cell)
                x += w
            return r
        head = row(["", "C++", "Rust"], [DIM, PURPLE, GREEN], 26)
        rows = VGroup(*[row(list(r), [FG, FG, FG]) for r in ROWS])
        tab = VGroup(head, *rows).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        fit(tab, t, buff=0.5)
        self.L(0, FadeIn(head))
        for i in range(5):
            self.L(i + 1, FadeIn(rows[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- drop
DROP_DOC = ["pub fn drop<T>(_x: T) {}"]
DROPCALL = ["$ rustc --edition 2021 dropcall.rs -o dropcall_rs      # shortened",
            "error[E0040]: explicit use of destructor method",
            "  --> dropcall.rs:12:7",
            "   |",
            "12 |     n.drop(); // C++ lets you call a destructor; Rust does not",
            "   |       ^^^^ explicit destructor calls not allowed",
            "   |",
            "help: consider using `drop` function"]


class Drop(Sec):
    SID = "drop"

    def body(self):
        t = title("Drop: Rust's side of RAII")
        self.add(t)
        self.L(0, 0.3)
        steps = VGroup(box("owner leaves scope", 3.4, 0.8, BLUE, size=20),
                       box("Drop::drop(&mut self)", 3.6, 0.8, YELLOW, size=20, sub="if the type has one"),
                       box("drop every field", 3.2, 0.8, GREEN, size=20)).arrange(RIGHT, buff=0.6)
        md = rs(DROP_DOC, 22, head="std::mem::drop, as its documentation gives it")
        e = term(DROPCALL, 18, head=ENV)
        allg = VGroup(steps, md, e).arrange(DOWN, buff=0.4)
        fit(allg, t)
        sa = VGroup(arrow(steps[0], steps[1]), arrow(steps[1], steps[2]))
        self.L(1, LaggedStart(FadeIn(steps[0]), GrowArrow(sa[0]), FadeIn(steps[1]), GrowArrow(sa[1]),
                              FadeIn(steps[2]), lag_ratio=0.3, run_time=1.6))
        self.L(2, FadeIn(md, shift=UP * 0.2))
        b = hl(md.lines[0], YELLOW)
        self.L(3, Create(b))
        self.L(4, swap(b, hl(md.lines[0], GREEN)))
        self.L(5, FadeOut(b), FadeIn(e, shift=UP * 0.2), Create(hl(e.lines[1], RED)))


# ---------------------------------------------------------------- drop order
DO_RS = ["let _x = Noisy(\"local x\");",
         "let _y = Noisy(\"local y\");",
         "let _p = Pair { first: Noisy(\"field first\"),",
         "                second: Noisy(\"field second\") };",
         "let z = Noisy(\"local z\");",
         "drop(z); // std::mem::drop: ends z's life early",
         "println!(\"end of main\");"]
DO_CPP = ["Noisy x{\"local x\"};",
          "Noisy y{\"local y\"};",
          "Pair p{{\"field first\"}, {\"field second\"}};",
          "std::puts(\"end of main\");"]
DO_RS_OUT = ["$ ./droporder_rs", "drop local z", "end of main", "drop field first", "drop field second",
             "drop local y", "drop local x"]
DO_CPP_OUT = ["$ ./droporder_cpp", "end of main", "destroy field second", "destroy field first",
              "destroy local y", "destroy local x"]


class DropOrder(Sec):
    SID = "drop_order"

    def body(self):
        t = title("Drop order: Rust vs C++")
        a = rs(DO_RS, 18, head="demo/droporder.rs main() (excerpt, wrapped)")
        b_ = code(DO_CPP, 18, head="demo/droporder.cpp main() (excerpt)")
        ao = term(DO_RS_OUT, 18, head="rustc 1.75")
        bo = term(DO_CPP_OUT, 18, head="g++ 13.3")
        left = VGroup(a, ao).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(b_, bo).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        g = VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(g, t)
        reveal(ao, 1)
        reveal(bo, 1)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b_), FadeIn(ao), FadeIn(bo))
        h = VGroup(hl(VGroup(*a.lines[0:5])), hl(VGroup(*b_.lines[0:3])))
        self.L(1, Create(h))
        self.L(2, show(ao, 1, 3), swap(h, hl(ao.lines[1], YELLOW)))
        self.L(3, show(ao, 3, 7), show(bo, 1, 6),
               swap(h, VGroup(hl(VGroup(*ao.lines[5:7]), BLUE), hl(VGroup(*bo.lines[4:6]), BLUE))))
        self.L(4, swap(h, hl(VGroup(*ao.lines[3:5]), GREEN)))
        self.L(5, swap(h, VGroup(hl(VGroup(*ao.lines[3:5]), GREEN), hl(VGroup(*bo.lines[2:4]), RED))))
        self.L(6, FadeOut(h))


# ---------------------------------------------------------------- borrow rule
class BorrowRule(Sec):
    SID = "borrow_rule"

    def body(self):
        t = title("Borrowing: the main rule")
        self.add(t)
        v1 = box("h", 1.4, 0.9, BLUE, size=28)
        sh = VGroup(*[chip("&h", GREEN, 20) for _ in range(3)]).arrange(DOWN, buff=0.2)
        left = VGroup(sh, v1).arrange(RIGHT, buff=1.2)
        v2 = box("h", 1.4, 0.9, BLUE, size=28)
        mu = chip("&mut h", YELLOW, 20)
        right = VGroup(mu, v2).arrange(RIGHT, buff=1.2)
        xor = T("OR", 30, RED, weight="BOLD")
        row = VGroup(left, xor, right).arrange(RIGHT, buff=1.0)
        cap_l = T("any number of shared refs: read only", 18, GREEN)
        cap_r = T("exactly one mutable ref: no one else", 18, YELLOW)
        quote = chip("\"either one mutable reference or any number of immutable references\"", BLUE, 20)
        valid = chip("\"references must always be valid\"", PURPLE, 20)
        cpp = T("C++ analogy:  &T ~ const T&      &mut T ~ T&      (but checked at compile time)", 20, DIM)
        allg = VGroup(row, VGroup(cap_l, cap_r), quote, valid, cpp).arrange(DOWN, buff=0.35)
        fit(allg, t, buff=0.4)
        cap_l.next_to(left, DOWN, buff=0.2)
        cap_r.next_to(right, DOWN, buff=0.2)
        sa = VGroup(*[arrow(s, v1, color=GREEN) for s in sh])
        ma = arrow(mu, v2, color=YELLOW)
        self.L(0, FadeIn(v1), FadeIn(v2))
        self.L(1, FadeIn(sh), Create(sa), FadeIn(cap_l))
        self.L(2, FadeIn(mu), GrowArrow(ma), FadeIn(cap_r), FadeIn(xor))
        self.L(3, FadeIn(quote, shift=UP * 0.2))
        self.L(4, FadeIn(valid, shift=UP * 0.2))
        self.L(5, FadeIn(cpp, shift=UP * 0.2))


# ---------------------------------------------------------------- borrow run
BR_SRC = ["fn describe(h: &FileHandle) -> &'static str { h.name }",
          "fn log(h: &mut FileHandle, s: &str) { h.file.write_all(s.as_bytes()).unwrap(); }",
          "...",
          "    let r1 = &h; // shared borrow",
          "    let r2 = &h; // another shared borrow: fine",
          '    println!("{} {}", describe(r1), describe(r2));',
          '    log(&mut h, "one\\n"); // r1 and r2 are no longer used: a mutable borrow is fine now',
          "    #[cfg(oops)]",
          "    {",
          "        let r3 = &h;",
          '        log(&mut h, "two\\n"); // mutable borrow while r3 is still alive',
          '        println!("{}", describe(r3));',
          "    }",
          '    println!("done");']
BR_OUT = ["$ rustc --edition 2021 borrow.rs -o borrow_rs && ./borrow_rs", "b b", "done"]


class BorrowRun(Sec):
    SID = "borrow_run"

    def body(self):
        t = title("The rule on our handle")
        c = rs(BR_SRC, 18, head="demo/borrow.rs (excerpt, functions joined onto one line)")
        o = term(BR_OUT, 18, head=ENV)
        g = VGroup(c, o).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[3:6]), GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[6], YELLOW)))
        n = chip("a borrow lasts until its last use", BLUE, 20)
        n.next_to(o, RIGHT, buff=0.4).align_to(o, UP)
        if n.get_right()[0] > 6.9:
            n.shift(LEFT * (n.get_right()[0] - 6.9))
        self.L(3, FadeIn(n, shift=LEFT * 0.2))
        n2 = chip("non-lexical lifetimes (2018 edition)", BLUE, 20).move_to(n, aligned_edge=LEFT)
        self.L(4, [FadeOut(n), FadeIn(n2)], swap(b, hl(c.lines[5], BLUE)))
        self.L(5, FadeIn(o, shift=UP * 0.2), swap(b, hl(VGroup(*o.lines[1:3]), GREEN)))


BR_ERR = ["$ rustc --edition 2021 --cfg oops borrow.rs -o borrow_oops",
          "error[E0502]: cannot borrow `h` as mutable because it is also borrowed as immutable",
          "  --> borrow.rs:29:13",
          "   |",
          "28 |         let r3 = &h;",
          "   |                  -- immutable borrow occurs here",
          '29 |         log(&mut h, "two\\n"); // mutable borrow while r3 is still alive',
          "   |             ^^^^^^ mutable borrow occurs here",
          '30 |         println!("{}", describe(r3));',
          "   |                                 -- immutable borrow later used here",
          " ",
          "error: aborting due to previous error"]


class BorrowOops(Sec):
    SID = "borrow_oops"

    def body(self):
        t = title("Breaking the rule: E0502")
        e = term(BR_ERR, 19, head=ENV)
        notes = VGroup(chip("a reader expects the value not to change under it", BLUE, 20),
                       chip("C++: iterator invalidation (push_back moves the buffer)", PURPLE, 20),
                       chip("that bug, in the next Rust video", DIM, 20)).arrange(DOWN, buff=0.2)
        g = VGroup(e, notes).arrange(DOWN, buff=0.3)
        fit(g, t)
        self.add(t)
        b = hl(VGroup(*e.lines[4:10]))
        self.L(0, FadeIn(e, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(e.lines[1], RED)))
        self.L(2, swap(b, VGroup(hl(e.lines[5], BLUE), hl(e.lines[7], YELLOW), hl(e.lines[9], BLUE))))
        self.L(3, FadeOut(b), FadeIn(notes[0], shift=UP * 0.2))
        self.L(4, FadeIn(notes[1], shift=UP * 0.2))
        self.L(5, FadeIn(notes[2], shift=UP * 0.2))


# ---------------------------------------------------------------- dangling (Rust)
DG_RS = ["fn first_line(path: &str) -> &str {",
         "    let text = std::fs::read_to_string(path).unwrap();",
         "    text.lines().next().unwrap_or(\"\")",
         "}"]
DG_ERR = ["$ rustc --edition 2021 dangle.rs -o dangle_rs",
          "error[E0515]: cannot return value referencing local variable `text`",
          " --> dangle.rs:5:5",
          "  |",
          "5 |     text.lines().next().unwrap_or(\"\")",
          "  |     ----^^^^^^^^^^^^^^^^^^^^^^^^^^^^^",
          "  |     |",
          "  |     returns a value referencing data owned by the current function",
          "  |     `text` is borrowed here"]


class Dangle(Sec):
    SID = "dangle"

    def body(self):
        t = title("No dangling references")
        c = rs(DG_RS, 20, head="demo/dangle.rs (excerpt)")
        e = term(DG_ERR, 19, head=ENV)
        fix = rs(["fn first_line(path: &str) -> String { ... .to_string() }"], 20,
                 head="the fix (hand-written): return an owned String")
        g = VGroup(c, e, fix).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, t)
        self.add(t)
        self.L(0, 0.3)
        b = hl(VGroup(*c.lines[1:3]))
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(2, swap(b, hl(c.lines[1], RED)))
        self.L(3, FadeIn(e, shift=UP * 0.2), swap(b, hl(e.lines[1], RED)))
        self.L(4, swap(b, hl(c.lines[0], YELLOW)))
        self.L(5, FadeOut(b), FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- dangling (C++)
DG_CPP = ["std::string_view first_line(const char* path) {",
          "    std::ifstream in(path);",
          "    std::stringstream ss;",
          "    ss << in.rdbuf();",
          "    std::string text = ss.str();",
          "    return std::string_view(text).substr(0, text.find('\\n'));",
          "}   // text is destroyed here; the view points into freed memory"]
DG_RUN = ["$ g++ -std=c++20 -O1 -g -Wall -Wextra dangle.cpp -o dangle_cpp && ./dangle_cpp | od -c | head -3",
          "0000000   , 362   T   ) 006  \\0  \\0  \\0 365   =   | 001 023 233 340   F",
          "0000020   n   t   u       2   4   .   0   4       L   T   S   \"  \\n",
          "0000037",
          "$ g++ -std=c++20 -O1 -g -fsanitize=address dangle.cpp -o dangle_asan && ./dangle_asan  # shortened",
          "==84719==ERROR: AddressSanitizer: heap-use-after-free on address 0x514000000040 ...",
          "READ of size 30 at 0x514000000040 thread T0",
          "    #3 0x5d1de64b23bc in main .../demo/dangle.cpp:17"]


class DangleCpp(Sec):
    SID = "dangle_cpp"

    def body(self):
        t = title("The same function in C++")
        c = code(DG_CPP, 18, head="demo/dangle.cpp (excerpt)")
        r = term(DG_RUN, 18, head=ENV + "  (garbage bytes differ per run)")
        g = VGroup(c, r).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(g, t)
        reveal(r, 0)
        self.add(t)
        b = hl(c.lines[5], RED)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(r), show(r, 0, 1), swap(b, hl(r.lines[0], GREEN)))
        self.L(2, show(r, 1, 4), swap(b, hl(VGroup(*r.lines[1:3]), RED)))
        self.L(3, show(r, 4, 7), swap(b, hl(VGroup(*r.lines[5:7]), RED)))
        self.L(4, show(r, 7, 8), swap(b, hl(r.lines[7], YELLOW)))
        self.L(5, FadeOut(b))


# ---------------------------------------------------------------- cost
class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What it costs at run time")
        rows = [("borrow checker", "compile time only: no refcount, no GC", GREEN),
                ("same syscalls", "openat, write, close: as in C++", BLUE),
                ("shared ownership", "Rc / Arc, like shared_ptr (later)", PURPLE),
                ("unsafe", "a few extra operations, not checks switched off", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.2, 0.7, col, size=20), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        big = T("Nothing.", 40, GREEN, weight="BOLD")
        allg = VGroup(big, g).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(big, shift=UP * 0.2))
        for i in range(4):
            self.L(i + 1, FadeIn(g[i], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("ownership", "one owner; dropped at end of scope (RAII)", BLUE),
                ("move", "copy the bytes; source gone, no destructor for it", GREEN),
                ("Copy / Clone", "plain values copy; deep copies are explicit", YELLOW),
                ("Drop", "drop() then the fields, in declaration order", PURPLE),
                ("borrowing", "many &T or one &mut T; never outlive the value", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.0, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  rust02: borrowing and lifetimes", BLUE, 22)
        allg = VGroup(g, nx).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.35)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
