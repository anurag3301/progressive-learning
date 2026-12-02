"""cpp10 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, libstdc++ 13, strace 6.8). Source excerpts
are from demo/ and from the installed libstdc++ 13 headers and man pages.
Shortened output says so in the panel head."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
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


def rows(items, size=24, buff=0.28):
    """Bullet rows: list of (marker colour, text)."""
    g = VGroup()
    for c, s in items:
        dot = T("■", size - 6, c)
        g.add(VGroup(dot, T(s, size)).arrange(RIGHT, buff=0.25))
    return g.arrange(DOWN, buff=buff, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  10", 20, BLUE, weight="BOLD")
        big = T("Writing your own owning type", 54, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        prev = chip("cpp08 / cpp09: unique_ptr and shared_ptr, written by someone else", DIM, 20)
        ours = chip("today: UniqueFd, a move-only owner of one file descriptor", GREEN, 22)
        topics = VGroup(*[chip(s, YELLOW, 20) for s in ("copy = double close", "release / reset", "self-move")])
        topics.arrange(RIGHT, buff=0.3)
        strong = chip("exception guarantees: basic vs strong", BLUE, 20)
        pipe = chip("pipe2 + fork + exec: the write end that blocks EOF", PURPLE, 20)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  strace 6.8  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, prev, ours, topics, strong, pipe, env).arrange(DOWN, buff=0.26)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(prev))
        self.L(1, FadeIn(ours, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.4))
        self.L(3, FadeIn(strong, shift=UP * 0.2))
        self.L(4, FadeIn(pipe, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- why not unique_ptr
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why not unique_ptr with a deleter?")
        self.add(t)
        up = code(["std::unique_ptr<FILE, decltype(&std::fclose)> f{std::fopen(\"a\", \"r\"), &std::fclose};"],
                  20, head="cpp08: fine for FILE*, a real pointer")
        labels = ["stdin", "stdout", "stderr", "a.txt"]
        tbl = cells([0, 1, 2, 3], w=1.5, h=0.7, size=24)
        names = VGroup(*[T(s, 18, DIM).next_to(c, DOWN, buff=0.1) for s, c in zip(labels, tbl)])
        cap = T("an fd is an int: an index into the process's fd table", 22, FG)
        table = VGroup(cap, VGroup(tbl, names)).arrange(DOWN, buff=0.25)
        req = chip("unique_ptr<T, D>::pointer must be NullablePointer (== nullptr, empty by default)", BLUE, 20)
        no = chip("a plain int is not: you would write a pointer-like wrapper anyway", RED, 20)
        zero = chip("fd 0 is valid (stdin): the empty value is -1", YELLOW, 20)
        own = chip("so: a small class of our own, about 40 lines", GREEN, 22)
        allg = VGroup(up, table, req, no, zero, own).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.L(0, FadeIn(up, shift=UP * 0.2))
        self.L(1, FadeIn(table, shift=UP * 0.2))
        self.L(2, FadeIn(req, shift=UP * 0.2))
        self.L(3, FadeIn(no, shift=UP * 0.2))
        self.L(4, Indicate(tbl[0], color=YELLOW), FadeIn(zero, shift=UP * 0.2))
        self.L(5, FadeIn(own, shift=UP * 0.2))


# ---------------------------------------------------------------- naive wrapper
BAD = ["struct NaiveFd {                 // destructor closes, copy is implicit",
       "    int fd;",
       "    ~NaiveFd() { printf(\"  ~NaiveFd closes fd %d\\n\", fd); ::close(fd); }",
       "};",
       "int main() {",
       "    int log = -1;",
       "    {",
       "        NaiveFd a{::open(\"a.txt\", O_WRONLY | O_CREAT | O_TRUNC, 0644)};",
       "        {",
       "            NaiveFd b = a;       // compiles: copies the int",
       "            printf(\"a.fd = %d, b.fd = %d\\n\", a.fd, b.fd);",
       "        }                        // b closes fd 3",
       "        log = ::open(\"log.txt\", O_WRONLY | O_CREAT | O_TRUNC, 0644);",
       "        printf(\"log.txt opened as fd %d\\n\", log);",
       "    }                            // a closes fd 3 too: that is log.txt now",
       "    if (::write(log, \"hello\\n\", 6) < 0) printf(/* strerror(errno) */);",
       "}"]


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("The wrapper everyone writes first")
        c = code(BAD, 19, head="demo/bad_copy.cpp (std:: and the last printf shortened)")
        fit(c, t)
        self.add(t)
        b = hl(VGroup(*c.lines[0:4]), BLUE)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(c.lines[2], GREEN)))
        self.L(2, swap(b, hl(c.lines[9], RED)))
        self.L(3, swap(b, hl(VGroup(*c.lines[7:10]), YELLOW)))
        self.L(4, swap(b, hl(c.lines[11], RED)))
        self.L(5, swap(b, hl(VGroup(*c.lines[12:15]), PURPLE)))


# ---------------------------------------------------------------- naive run
NAIVE_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra bad_copy.cpp -o bad_copy && ./bad_copy",
             "a.fd = 3, b.fd = 3",
             "  ~NaiveFd closes fd 3",
             "log.txt opened as fd 3",
             "  ~NaiveFd closes fd 3",
             "write(log) failed: Bad file descriptor"]


class NaiveRun(Sec):
    SID = "naive_run"

    def body(self):
        t = title("Two owners, two closes")
        r = term(NAIVE_RUN, 22, head=ENV)
        tbl = cells([0, 1, 2, 3], w=1.6, h=0.7, size=24)
        names = ["stdin", "stdout", "stderr"]
        lab = VGroup(*[T(s, 18, DIM).next_to(c, DOWN, buff=0.12) for s, c in zip(names, tbl[:3])])

        def slot(s, col):
            return T(s, 18, col).next_to(tbl[3], DOWN, buff=0.12)

        s3 = slot("a.txt (a, b)", BLUE)
        cap = T("fd table, slot 3", 20, DIM)
        diag = VGroup(cap, VGroup(tbl, lab, s3)).arrange(DOWN, buff=0.2)
        dist = chip("a bug at a distance: a's destructor broke a file it never opened", RED, 20)
        allg = VGroup(r, diag, dist).arrange(DOWN, buff=0.4)
        fit(allg, t)
        reveal(r, 2)
        self.add(t)
        s3_free = slot("(free)", DIM)
        s3_log = slot("log.txt", GREEN)
        s3_dead = slot("closed by a!", RED)
        b = hl(r.lines[1], YELLOW)
        self.L(0, FadeIn(r, shift=UP * 0.2), FadeIn(diag), Create(b))
        self.L(1, [show(r, 2, 3), swap(b, hl(r.lines[2], RED))], Transform(s3, s3_free))
        self.L(2, [show(r, 3, 4), swap(b, hl(r.lines[3], GREEN))], Transform(s3, s3_log))
        self.L(3, [show(r, 4, 5), swap(b, hl(r.lines[4], RED))], Transform(s3, s3_dead))
        self.L(4, [show(r, 5, 6), swap(b, hl(r.lines[5], RED))])
        self.L(5, FadeIn(dist, shift=UP * 0.2))


# ---------------------------------------------------------------- the contract
class Contract(Sec):
    SID = "contract"

    def body(self):
        t = title("The contract, before the code")
        self.add(t)
        items = rows([
            (BLUE, "exactly one UniqueFd owns a descriptor: copying is deleted"),
            (GREEN, "ownership can move; the moved-from owner is empty (-1)"),
            (YELLOW, "the destructor closes what it owns, and never throws"),
            (PURPLE, "get(): borrow   ·   release(): give up   ·   reset(fd): close old, take new"),
        ], 24, 0.4)
        same = chip("same names and meanings as unique_ptr: readers already know them", DIM, 20)
        allg = VGroup(items, same).arrange(DOWN, buff=0.6)
        fit(allg, t, buff=0.6)
        self.L(0, Indicate(t, color=BLUE))
        for k in range(4):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(same, shift=UP * 0.2))


# ---------------------------------------------------------------- class, part 1
CLASS_A = ["class UniqueFd {",
           "public:",
           "    UniqueFd() noexcept = default;                       // empty: owns nothing",
           "    explicit UniqueFd(int fd) noexcept : fd_(fd) {}      // adopt an fd we own",
           " ",
           "    UniqueFd(const UniqueFd&) = delete;                  // one owner only",
           "    UniqueFd& operator=(const UniqueFd&) = delete;",
           " ",
           "    int get() const noexcept { return fd_; }",
           "    explicit operator bool() const noexcept { return fd_ >= 0; }",
           "    // ... move, release, reset, close (next scene)",
           "private:",
           "    int fd_ = -1;                                        // 0 is a valid fd!",
           "};"]


class CodeA(Sec):
    SID = "code_a"

    def body(self):
        t = title("UniqueFd, part 1: who owns what")
        c = code(CLASS_A, 20, head="demo/unique_fd.h (excerpt)")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[12], YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:4]), GREEN)))
        self.L(3, swap(b, hl(c.lines[3], BLUE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[5:7]), RED)))
        self.L(5, swap(b, hl(VGroup(*c.lines[8:10]), PURPLE)))


# ---------------------------------------------------------------- class, part 2
CLASS_B = ["[[nodiscard]] int release() noexcept {        // give up ownership",
           "    return std::exchange(fd_, -1);",
           "}",
           "void reset(int fd = -1) noexcept {            // close the old one",
           "    int old = std::exchange(fd_, fd);",
           "    if (old >= 0) ::close(old);                // errors ignored here",
           "}",
           "UniqueFd(UniqueFd&& o) noexcept : fd_(o.release()) {}",
           "UniqueFd& operator=(UniqueFd&& o) noexcept {",
           "    reset(o.release());                        // safe for self-move too",
           "    return *this;",
           "}",
           "~UniqueFd() { reset(); }"]


class CodeB(Sec):
    SID = "code_b"

    def body(self):
        t = title("UniqueFd, part 2: moving ownership")
        c = code(CLASS_B, 21, head="demo/unique_fd.h (excerpt, members of UniqueFd)")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:3]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[0], YELLOW)))
        self.L(3, swap(b, hl(VGroup(*c.lines[3:7]), PURPLE)))
        self.L(4, swap(b, hl(c.lines[7], GREEN)))
        self.L(5, swap(b, hl(VGroup(*c.lines[8:13]), GREEN)))
        self.L(6, swap(b, hl(c, BLUE, buff=0.1)))


# ---------------------------------------------------------------- self-move
LIBSTD = ["__uniq_ptr_impl& operator=(__uniq_ptr_impl&& __u) noexcept",
          "{",
          "  reset(__u.release());",
          "  _M_deleter() = std::forward<_Dp>(__u._M_deleter());",
          "  return *this;",
          "}",
          "void reset(pointer __p) noexcept",
          "{",
          "  const pointer __old_p = _M_ptr();",
          "  _M_ptr() = __p;",
          "  if (__old_p)",
          "    _M_deleter()(__old_p);",
          "}"]


class SelfMove(Sec):
    SID = "self_move"

    def body(self):
        t = title("Self-move without a special case")
        self.add(t)
        expr = chip("b = std::move(b);      // operator=:  reset(o.release())  with o == b", BLUE, 20)
        s0 = box("b.fd_ = 3", 3.4, 1.1, BLUE, 24, sub="before")
        s1 = box("b.fd_ = -1", 3.4, 1.1, YELLOW, 24, sub="release() returned 3")
        s2 = box("b.fd_ = 3", 3.4, 1.1, GREEN, 24, sub="reset(3): old was -1, no close")
        states = VGroup(s0, s1, s2).arrange(RIGHT, buff=0.9)
        src = code(LIBSTD, 18, head="/usr/include/c++/13/bits/unique_ptr.h:189-194, 206-212")
        allg = VGroup(expr, states, src).arrange(DOWN, buff=0.4)
        fit(allg, t)
        a1 = arrow(s0, s1, DIM, how="right")
        a2 = arrow(s1, s2, DIM, how="right")
        self.L(0, FadeIn(expr, shift=UP * 0.2))
        self.L(1, FadeIn(s0, shift=UP * 0.2))
        self.L(2, GrowArrow(a1), FadeIn(s1))
        self.L(3, GrowArrow(a2), FadeIn(s2))
        b = hl(src.lines[2], YELLOW)
        self.L(4, FadeIn(src, shift=UP * 0.2), Create(b))
        self.L(5, swap(b, hl(VGroup(*src.lines[8:12]), GREEN)))


# ---------------------------------------------------------------- basic run
BASIC_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra basic.cpp -o basic && ./basic   # shortened",
             "basic.cpp:18:7: warning: moving ‘b’ of type ‘UniqueFd’ to itself [-Wself-move]",
             "   18 |     b = std::move(b);                           // self-move: must not close",
             "a=3",
             "after move: a=-1 b=3",
             "after self-move: b=3",
             "after reset: b=4",
             "after release: b=-1 raw=4",
             "vector holds fds 3 4 5",
             "sizeof(UniqueFd) = 4",
             "end of main"]


class BasicRun(Sec):
    SID = "basic_run"

    def body(self):
        t = title("UniqueFd in action")
        r = term(BASIC_RUN, 21, head=ENV + "  (g++ note lines dropped)")
        fit(r, t)
        reveal(r, 3)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[3:5]), GREEN)
        self.L(1, show(r, 3, 5), Create(b))
        self.L(2, [show(r, 5, 6), swap(b, hl(VGroup(r.lines[5], r.lines[1]), YELLOW))])
        self.L(3, [show(r, 6, 7), swap(b, hl(r.lines[6], BLUE))])
        self.L(4, [show(r, 7, 8), swap(b, hl(r.lines[7], PURPLE))])
        self.L(5, [show(r, 8, 11), swap(b, hl(VGroup(*r.lines[8:10]), GREEN))])


# ---------------------------------------------------------------- strace
STRACE = ["$ strace -o basic.strace -e trace=openat,close ./basic > /dev/null",
          "$ sed -n '/\"a.txt\"/,$p' basic.strace         # skips the loader's lines",
          "openat(AT_FDCWD, \"a.txt\", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0644) = 3",
          "openat(AT_FDCWD, \"b.txt\", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0644) = 4",
          "close(3)                                = 0",
          "close(4)                                = 0",
          "openat(AT_FDCWD, \"a.txt\", O_RDONLY|O_CLOEXEC) = 3",
          "openat(AT_FDCWD, \"a.txt\", O_RDONLY|O_CLOEXEC) = 4",
          "openat(AT_FDCWD, \"a.txt\", O_RDONLY|O_CLOEXEC) = 5",
          "close(3)                                = 0",
          "close(4)                                = 0",
          "close(5)                                = 0",
          "+++ exited with 0 +++"]


class Strace(Sec):
    SID = "strace"

    def body(self):
        t = title("The system calls behind it")
        r = term(STRACE, 20, head="strace 6.8  (small VPS)")
        fit(r, t)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(VGroup(*r.lines[3:5]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(r.lines[4], RED)))
        self.L(3, swap(b, hl(r.lines[5], PURPLE)))
        self.L(4, swap(b, hl(VGroup(*r.lines[6:9]), BLUE)))
        self.L(5, swap(b, hl(VGroup(*r.lines[9:12]), GREEN)))


# ---------------------------------------------------------------- compile-time checks
COPY_ERR = ["$ printf '#include \"unique_fd.h\"\\nint main(){ UniqueFd a; UniqueFd b = a; }\\n' > copy_err.cpp",
            "$ g++ -std=c++20 -O2 -Wall -Wextra -c copy_err.cpp -o /dev/null      # shortened",
            "copy_err.cpp:2:38: error: use of deleted function ‘UniqueFd::UniqueFd(const UniqueFd&)’"]
ASSERTS = ["static_assert(!std::is_copy_constructible_v<UniqueFd>);",
           "static_assert(std::is_nothrow_move_constructible_v<UniqueFd>);",
           "static_assert(std::is_nothrow_move_assignable_v<UniqueFd>);",
           "static_assert(sizeof(UniqueFd) == sizeof(int));"]


class CompileChecks(Sec):
    SID = "compile_checks"

    def body(self):
        t = title("Let the compiler enforce it")
        r = term(COPY_ERR, 19, head=ENV)
        now = chip("NaiveFd's bug cannot be written any more: it is a compile error", GREEN, 20)
        a = code(ASSERTS, 22, head="demo/basic.cpp (top)")
        allg = VGroup(r, now, a).arrange(DOWN, buff=0.4)
        fit(allg, t)
        reveal(r, 2)
        self.add(t)
        self.L(0, FadeIn(r, shift=UP * 0.2))
        b = hl(r.lines[2], RED)
        self.L(1, show(r, 2, 3), Create(b))
        self.L(2, FadeIn(now, shift=UP * 0.2))
        self.L(3, FadeIn(a, shift=UP * 0.2), swap(b, hl(a[1], BLUE)))
        self.L(4, swap(b, hl(VGroup(*a.lines[0:4]), YELLOW)))
        self.L(5, swap(b, hl(VGroup(*a.lines[1:3]), GREEN)))


# ---------------------------------------------------------------- close errors
MAN = ["A careful programmer will check the return value of close(), since it",
       "is quite possible that errors on a previous write(2) operation are",
       "reported only on the final close() that releases the open file description.",
       "Retrying the close() after a failure return is the wrong thing to do,",
       "since this may cause a reused file descriptor from another thread to be",
       "closed. ... the Linux kernel always releases the file descriptor early ...",
       "[EINTR, on Linux:] ... the file descriptor is guaranteed to be closed.",
       "A careful programmer who wants to know about I/O errors may precede",
       "close() with a call to fsync(2)."]
CLOSE = ["~UniqueFd() { reset(); }        // result of ::close ignored",
         "int close() noexcept {          // close and report",
         "    int r = ::close(release());",
         "    return r == 0 ? 0 : errno;",
         "}"]


class CloseErrors(Sec):
    SID = "close_errors"

    def body(self):
        t = title("What about errors from close()?")
        m = code(MAN, 19, head="man 2 close, \"Dealing with error returns from close()\" (excerpts)", language="text")
        c = code(CLOSE, 20, head="demo/unique_fd.h (excerpt)")
        allg = VGroup(m, c).arrange(DOWN, buff=0.35)
        fit(allg, t)
        self.add(t)
        b = hl(c.lines[0], YELLOW)
        self.L(0, FadeIn(c[0]), FadeIn(c[1]), Create(b))
        self.L(1, FadeIn(m, shift=UP * 0.2), swap(b, hl(VGroup(*m.lines[0:3]), BLUE)))
        self.L(2, swap(b, hl(VGroup(*m.lines[3:5]), RED)))
        self.L(3, swap(b, hl(m.lines[5], RED)))
        self.L(4, swap(b, hl(m.lines[6], PURPLE)))
        self.L(5, swap(b, hl(VGroup(*c.lines[1:5]), GREEN)))
        self.L(6, swap(b, hl(VGroup(*m.lines[7:9]), GREEN)))


# ---------------------------------------------------------------- factories
FACT = ["inline UniqueFd open_fd(const char* path, int flags, mode_t mode = 0644) {",
        "    int fd = ::open(path, flags | O_CLOEXEC, mode);",
        "    if (fd < 0) throw std::system_error(errno, std::generic_category(), path);",
        "    return UniqueFd(fd);",
        "}",
        "struct Pipe { UniqueFd read, write; };",
        "inline Pipe make_pipe() {",
        "    int p[2];",
        "    if (::pipe2(p, O_CLOEXEC) < 0)",
        "        throw std::system_error(errno, std::generic_category(), \"pipe2\");",
        "    return {UniqueFd(p[0]), UniqueFd(p[1])};",
        "}"]


class Factories(Sec):
    SID = "factories"

    def body(self):
        t = title("Factories: the only raw syscalls")
        c = code(FACT, 20, head="demo/unique_fd.h (excerpt)")
        rule = chip("application code borrows with get(), and never holds a bare fd", GREEN, 20)
        allg = VGroup(c, rule).arrange(DOWN, buff=0.4)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:3]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[3], GREEN)))
        self.L(3, swap(b, hl(VGroup(*c.lines[5:12]), PURPLE)))
        self.L(4, swap(b, hl(VGroup(c.lines[5], c.lines[10]), YELLOW)))
        self.L(5, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- leak code
LEAK = ["static void parse(int fd) {                 // pretend the content is bad",
        "    char c;",
        "    if (::read(fd, &c, 1) >= 0) throw std::runtime_error(\"bad header\");",
        "}",
        "static void load_raw(const char* path) {",
        "    int fd = ::open(path, O_RDONLY | O_CLOEXEC);",
        "    if (fd < 0) throw std::system_error(errno, std::generic_category(), path);",
        "    parse(fd);                              // throws: close() never runs",
        "    ::close(fd);",
        "}",
        "static void load_owned(const char* path) {",
        "    UniqueFd fd = open_fd(path, O_RDONLY);",
        "    parse(fd.get());                        // throws: ~UniqueFd closes",
        "}",
        "static int open_fds() {                     // count valid fds, opening none",
        "    int n = 0;",
        "    for (int fd = 0; fd < 4096; ++fd) n += ::fcntl(fd, F_GETFD) != -1;",
        "    return n;",
        "}",
        "// main: 1000 x { try { load_raw(\"a.txt\"); } catch (...) {} }, then load_owned"]


class Leak(Sec):
    SID = "leak"

    def body(self):
        t = title("An exception between open and close")
        c = code(LEAK, 19, head="demo/leak.cpp (excerpt; main summarised in the last line)")
        fit(c, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[4:10]), BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[7:9]), RED)))
        self.L(3, swap(b, hl(VGroup(*c.lines[10:14]), GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[14:19]), YELLOW)))
        self.L(5, swap(b, hl(c.lines[19], PURPLE)))


# ---------------------------------------------------------------- leak run
LEAK_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra leak.cpp -o leak && ./leak",
            "open fds at start: 3",
            "after 1000 failed load_raw:   1003  (last error: bad header)",
            "after 1000 failed load_owned: 1003",
            "open_fd threw: missing.txt: No such file or directory (errno 2)",
            "$ sh -c 'ulimit -n 64; ./leak'",
            "open fds at start: 3",
            "after 1000 failed load_raw:   64  (last error: a.txt: Too many open files)",
            "after 1000 failed load_owned: 64",
            "open_fd threw: missing.txt: Too many open files (errno 24)"]


class LeakRun(Sec):
    SID = "leak_run"

    def body(self):
        t = title("One leaky function breaks everyone")
        r = term(LEAK_RUN, 21, head=ENV)
        fit(r, t)
        reveal(r, 2)
        self.add(t)
        b = hl(r.lines[1], BLUE)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(b))
        self.L(1, [show(r, 2, 3), swap(b, hl(r.lines[2], RED))])
        self.L(2, [show(r, 3, 4), swap(b, hl(r.lines[3], GREEN))])
        self.L(3, [show(r, 4, 5), swap(b, hl(r.lines[4], BLUE))])
        self.L(4, [show(r, 5, 7), swap(b, hl(r.lines[5], YELLOW))])
        self.L(5, [show(r, 7, 8), swap(b, hl(r.lines[7], RED))])
        self.L(6, [show(r, 8, 10), swap(b, hl(VGroup(*r.lines[8:10]), RED))])


# ---------------------------------------------------------------- guarantees
class Guarantees(Sec):
    SID = "guarantees"

    def body(self):
        t = title("Exception guarantees", "cppreference, \"Exceptions\": four levels")
        self.add(t)
        spec = [("nothrow", GREEN, "never throws", "our destructor, moves, release, reset"),
                ("strong", BLUE, "throws -> state rolled back to before the call", "vector::push_back"),
                ("basic", YELLOW, "throws -> still valid: no leaks, invariants hold", "values may have changed"),
                ("none", RED, "throws -> anything goes", "a bug in most code")]
        rws = VGroup()
        for name, col, what, ex in spec:
            k = box(name, 2.4, 0.85, col, 26)
            d = VGroup(T(what, 23), T(ex, 19, DIM)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            rws.add(VGroup(k, d).arrange(RIGHT, buff=0.4))
        rws.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        free = chip("UniqueFd gives the basic guarantee for free: every fd has exactly one owner", GREEN, 20)
        allg = VGroup(rws, free).arrange(DOWN, buff=0.45)
        fit(allg, t)
        self.L(0, Indicate(t[0], color=BLUE))
        for k in range(4):
            self.L(k + 1, FadeIn(rws[k], shift=RIGHT * 0.2))
        self.L(5, Indicate(rws[2][0], color=YELLOW), FadeIn(free, shift=UP * 0.2))


# ---------------------------------------------------------------- strong code
STRONG = ["class Log { UniqueFd fd_; std::string path_; /* ... */",
          "void reopen_basic(const std::string& p) {    // basic guarantee only",
          "    fd_.reset();                             // old file closed first",
          "    path_ = p;",
          "    fd_ = open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND);   // may throw",
          "}",
          "void reopen_strong(const std::string& p) {   // strong guarantee",
          "    UniqueFd nf = open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND);  // may throw",
          "    std::string np = p;                                               // may throw",
          "    fd_ = std::move(nf);                     // commit: noexcept from here on",
          "    path_ = std::move(np);",
          "}"]


class StrongCode(Sec):
    SID = "strong_code"

    def body(self):
        t = title("Reopen a log file: basic vs strong")
        c = code(STRONG, 20, head="demo/strong.cpp (excerpt, members of class Log)")
        fit(c, t)
        self.add(t)
        b = hl(c.lines[0], BLUE)
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[1:6]), YELLOW)))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:5]), RED)))
        self.L(3, swap(b, hl(VGroup(*c.lines[6:12]), BLUE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[7:9]), YELLOW)))
        self.L(5, swap(b, hl(VGroup(*c.lines[9:11]), GREEN)))
        self.L(6, swap(b, hl(VGroup(*c.lines[7:9]), PURPLE)))


# ---------------------------------------------------------------- strong run
STRONG_RUN = ["$ g++ -std=c++20 -O2 -Wall -Wextra strong.cpp -o strong && ./strong",
              "start:                 fd=3 path=app.log",
              "  threw: /no/such/dir/app.log: No such file or directory",
              "after reopen_basic:    fd=-1 path=/no/such/dir/app.log",
              "start:                 fd=3 path=app.log",
              "  threw: /no/such/dir/app.log: No such file or directory",
              "after reopen_strong:   fd=3 path=app.log",
              "reopen_strong ok:      fd=4 path=app2.log"]


class StrongRun(Sec):
    SID = "strong_run"

    def body(self):
        t = title("As if the call never happened")
        r = term(STRONG_RUN, 22, head=ENV)
        pat = chip("pattern: do the risky work on the side, then commit with noexcept moves or swap", GREEN, 20)
        allg = VGroup(r, pat).arrange(DOWN, buff=0.45)
        fit(allg, t)
        reveal(r, 2)
        self.add(t)
        b = hl(r.lines[1], BLUE)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(b))
        self.L(1, [show(r, 2, 3), swap(b, hl(r.lines[2], YELLOW))])
        self.L(2, [show(r, 3, 4), swap(b, hl(r.lines[3], RED))])
        self.L(3, [show(r, 4, 6), swap(b, hl(r.lines[5], YELLOW))])
        self.L(4, [show(r, 6, 7), swap(b, hl(r.lines[6], GREEN))])
        self.L(5, [show(r, 7, 8), swap(b, hl(r.lines[7], GREEN))])
        self.L(6, FadeIn(pat, shift=UP * 0.2))


# ---------------------------------------------------------------- pipe code
PIPE = ["Pipe p = make_pipe();                       // both ends O_CLOEXEC",
        "pid_t pid = ::fork();",
        "if (pid == 0) {                             // child",
        "    ::dup2(p.write.get(), 1);               // stdout -> pipe",
        "    ::execlp(\"ls\", \"ls\", \"/proc/self/fd\", (char*)nullptr);",
        "    ::_exit(127);",
        "}",
        "if (!keep) p.write.reset();                 // parent: drop our write end",
        "// read until EOF (poll gives up after 1 s), then waitpid(pid)"]


class PipeCode(Sec):
    SID = "pipe_code"

    def body(self):
        t = title("Owners across fork and exec")
        c = code(PIPE, 21, head="demo/pipe.cpp (excerpt)")
        var = VGroup(chip("./pipe nocloexec : the pipe comes from plain pipe()", YELLOW, 20),
                     chip("./pipe keep : the parent skips p.write.reset()", RED, 20)).arrange(DOWN, buff=0.2)
        allg = VGroup(c, var).arrange(DOWN, buff=0.45)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(c.lines[0], BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[2:6]), YELLOW)))
        self.L(3, swap(b, hl(c.lines[3], GREEN)))
        self.L(4, swap(b, hl(VGroup(*c.lines[7:9]), PURPLE)))
        self.L(5, FadeIn(var, shift=UP * 0.2))


# ---------------------------------------------------------------- pipe run
PIPE_RUN = ["$ ./pipe",
            "pipe: read=3 write=4",
            "ls /proc/self/fd in the child: 0 1 2 3",
            "EOF",
            "child exited 0",
            "$ ./pipe nocloexec",
            "pipe: read=3 write=4",
            "ls /proc/self/fd in the child: 0 1 2 3 4 5",
            "EOF",
            "child exited 0",
            "$ ./pipe keep",
            "pipe: read=3 write=4",
            "ls /proc/self/fd in the child: 0 1 2 3",
            "no EOF after 1 s: a write end is still open",
            "child exited 0"]


class PipeRun(Sec):
    SID = "pipe_run"

    def body(self):
        t = title("close-on-exec, and the missing EOF")
        r = term(PIPE_RUN, 20, head=ENV)
        fix = chip("the fix is one line: p.write.reset() in the parent", GREEN, 20)
        allg = VGroup(r, fix).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(r, 5)
        self.add(t)
        b = hl(r.lines[2], GREEN)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(r.lines[3], GREEN)))
        self.L(2, [show(r, 5, 10), swap(b, hl(r.lines[7], YELLOW))])
        self.L(3, swap(b, hl(r.lines[7], RED)))
        self.L(4, [show(r, 10, 15), swap(b, hl(r.lines[10], BLUE))])
        self.L(5, swap(b, hl(r.lines[13], RED)))
        self.L(6, FadeIn(fix, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = rows([
            (RED, "0 as the empty value: fd 0 is stdin"),
            (RED, "no O_CLOEXEC: every child that execs inherits your fds"),
            (RED, "ignoring release()'s result: a leak ([[nodiscard]] warns)"),
            (RED, "::close(x.get()): the owner closes the number again later"),
            (RED, "an implicit int constructor: passing an int silently hands over ownership"),
        ], 24, 0.4)
        fit(items, t, buff=0.6)
        self.L(0, Indicate(t, color=RED))
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = rows([
            (BLUE, "one owner per resource: delete copy, and double close is a compile error"),
            (GREEN, "release() gives up, reset() closes and replaces; move= is reset(o.release())"),
            (YELLOW, "destructor: noexcept and silent; an explicit close() reports errors"),
            (PURPLE, "strong guarantee: throwing work on the side, then noexcept commit"),
        ], 23, 0.4)
        nxt = chip("next: object layout (sizeof, alignof, padding, member order)", DIM, 22)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(allg, t, buff=0.6)
        self.L(0, FadeIn(t, run_time=0.5))
        for k in range(4):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
