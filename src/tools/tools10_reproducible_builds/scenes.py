"""tools10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, gcc 13.3, binutils 2.42); code panels are read from the demo files.
Shortened panels say so. The diagrams are drawn by hand to explain the idea."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, gcc 13.3)"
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


def cmd(prefix, nth=0):
    """The nth command of demo/out.txt that starts with prefix, plus its output."""
    ks = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)]
    res = [OUT[ks[nth]]]
    for l in OUT[ks[nth] + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def src(name, a=None, b=None, size=18, language="bash", note=""):
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()[a:b]
    return code(ls, size, head=f"demo/{name}{note}", language=language)


def tm(lines, size=18, head=ENV):
    return term(lines, size, head=head)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def short(h, n=16):
    return h[:n] + "..."


def sums(prefix):
    return [l.split()[0] for l in cmd(prefix)[1:]]


def pair(hashes, names=("alice", "bob"), color=RED, size=22):
    """Two builds with the first digits of their real checksums."""
    return row(*[box(n, 5.2, 1.0, color, size=size, sub="sha256 " + short(h, 20), subsize=17)
                 for n, h in zip(names, hashes)], buff=0.6)


PROG = sums("sha256sum alice/shrink/shrink bob")
GOOD = [l.split()[0] for l in cmd("sha256sum alice/shrink/shrink bob", 1)[1:]]
TGZ = sums("sha256sum alice/shrink/shrink.tar.gz")
assert PROG[0] != PROG[1] and GOOD[0] == GOOD[1] and TGZ[0] == TGZ[1]


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  10", 20, BLUE, weight="BOLD")
        big = T("Reproducible builds", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        s = box("the same source", 4.2, 0.8, BLUE, size=22)
        bad = pair(PROG)
        good = pair(GOOD, color=GREEN)
        d = chip("same source + same tools + same instructions = same bytes", YELLOW, 21)
        env = T("small VPS  ·  Ubuntu 24.04  ·  gcc 13.3  ·  all output is real", 20, GREEN)
        fit(stack(kick, big, bar, s, bad, d, env, buff=0.32), top=3.4)
        good.match_width(bad).move_to(bad)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT), FadeIn(s))
        self.L(1, FadeIn(bad))
        self.L(2, 2.5, [FadeOut(bad), FadeIn(good)])
        self.L(3, up(d))
        self.L(4, up(env))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why care?")
        a = box("source", 2.6, 1.0, GREEN, size=24, sub="you can read it")
        b = box("build machine", 3.2, 1.0, RED, size=24, sub="you cannot see it")
        c = box("binary", 2.6, 1.0, BLUE, size=24, sub="you run it")
        r = row(a, b, c, buff=1.3)
        q = T("does it really come from that source?", 20, YELLOW)
        d = box("anybody rebuilds", 3.6, 0.9, GREEN, size=22, sub="and compares the checksum")
        e = chip("build caches: equal inputs, equal outputs", PURPLE, 21)
        f = chip("a refactoring: identical binary = nothing changed", PURPLE, 21)
        fit(stack(r, q, d, e, f, buff=0.42))
        a1, a2 = arrow(a, b), arrow(b, c)
        self.add(t)
        self.L(0, FadeIn(a), 0.3)
        self.L(1, FadeIn(c), up(q))
        self.L(2, [FadeIn(b), GrowArrow(a1), GrowArrow(a2)], Indicate(b, color=RED))
        self.L(3, up(d))
        self.L(4, up(e))
        self.L(5, up(f))


# ---------------------------------------------------------------- the program
class App(Sec):
    SID = "app"

    def body(self):
        t = title("The victim: shrink")
        m = src("app/main.c", 1, 15, 17, "c", " (excerpt)")
        g = src("app/gen_features.py", 3, None, 15, "python", " (excerpt)")
        z = src("app/codec_zstd.c", size=17, language="c")
        h = src("app/registry.h", 5, 7, 14, "c", " (excerpt)")
        k = src("app/registry.c", 7, 11, 16, "c", " (excerpt)")
        right = stack(g, z, h, k, buff=0.16, aligned_edge=LEFT)
        fit(row(m, right, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(m), Create(b := hl(m.lines[5])))
        self.L(1, FadeOut(b), FadeIn(g))
        self.L(2, FadeIn(z), FadeIn(h))
        self.L(3, FadeIn(k), Create(b2 := hl(k.lines[1])))
        self.L(4, FadeOut(b2))


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("Build it twice")
        s = src("app/build_naive.sh", 2, None, 18)
        two = row(box("alice", 5.0, 0.8, BLUE, size=22, sub="/dev/shm/rb/alice/shrink"),
                  box("bob", 5.0, 0.8, PURPLE, size=22, sub="/dev/shm/rb/bob/work/shrink"), buff=0.6)
        fit(stack(s, two, buff=0.35))
        d = tm(cmd("diff -r alice"), 18)
        h = tm(["$ sha256sum alice/shrink/shrink bob/work/shrink/shrink"] +
               [f"{short(x, 32)}  {n}" for x, n in zip(PROG, ("alice/shrink/shrink", "bob/work/shrink/shrink"))], 18, SHORT)
        a = tm(cmd("alice/shrink/shrink"), 18)
        b = tm(cmd("bob/work/shrink/shrink"), 18)
        fit(stack(d, h, row(a, b, buff=0.4), buff=0.3))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(two))
        self.L(2, [FadeOut(s), FadeOut(two), FadeIn(d)], FadeIn(h))
        self.L(3, [FadeIn(a), FadeIn(b)], Create(r := VGroup(hl(a.lines[1]), hl(b.lines[1]))))
        self.L(4, Transform(r, VGroup(hl(a.lines[2], RED), hl(b.lines[2], RED))), 0.8,
               Transform(r, VGroup(hl(a.lines[3], RED), hl(b.lines[3], RED))))
        self.L(5, Indicate(VGroup(a.lines[3], b.lines[3]), color=RED))


# ---------------------------------------------------------------- finding causes
class Hunt(Sec):
    SID = "hunt"

    def body(self):
        t = title("Find the differences")
        a = tm(cmd("cmp -l alice"), 18)
        l = cmd("strings alice")
        keep = [x for x in l[1:] if re.search(r":\d\d:|registry\.c|shrink$", x)][:7]
        s = tm(["$ diff a.txt b.txt      # the strings of both programs"] + keep, 18, SHORT)
        n = chip("one extra byte early shifts everything after it", YELLOW, 20)
        d = box("diffoscope", 8.4, 0.9, GREEN, size=23, sub="unpacks archives, disassembles, compares at the right level")
        fit(stack(a, n, s, d, buff=0.28))
        ti = [i + 1 for i, x in enumerate(keep) if ":" in x]
        pa = [i + 1 for i, x in enumerate(keep) if "/" in x]
        self.add(t)
        self.L(0, FadeIn(a), Create(b := hl(a.lines[2])))
        self.L(1, FadeOut(b), up(n))
        self.L(2, FadeIn(s))
        self.L(3, Create(h := VGroup(*[hl(s.lines[i], buff=0.02) for i in ti])),
               FadeIn(p := VGroup(*[hl(s.lines[i], RED, buff=0.02) for i in pa])))
        self.L(4, [FadeOut(h), FadeOut(p)], up(d))


class BuildId(Sec):
    SID = "build_id"

    def body(self):
        t = title("The build ID: a symptom")
        a = tm(cmd("for d in alice bob/work; do readelf -n"), 18)
        x = box("everything in the file", 4.2, 0.85, BLUE, size=21)
        y = box("hash", 1.8, 0.85, YELLOW, size=21)
        z = box("build ID", 2.6, 0.85, PURPLE, size=21)
        r = row(x, y, z, buff=1.0)
        st = cmd("for d in alice bob/work; do strip")
        s = tm(["$ strip ...; sha256sum alice/stripped bob/work/stripped"] +
               [short(q, 40) + "  " + q.split()[1] for q in st[1:]], 18, SHORT)
        c = row(*[chip(q, RED, 20) for q in ("time", "paths", "order of files", "order in a set")], buff=0.3)
        fit(stack(a, r, s, c, buff=0.35))
        a1, a2 = arrow(x, y), arrow(y, z)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(x), [FadeIn(y), GrowArrow(a1)], [FadeIn(z), GrowArrow(a2)])
        self.L(2, Indicate(z, color=PURPLE))
        self.L(3, 0.3)
        self.L(4, FadeIn(s), Create(h := hl(VGroup(*s.lines[1:3]), RED)))
        self.L(5, FadeOut(h), LaggedStart(*[up(q) for q in c], lag_ratio=0.4, run_time=1.8))


# ---------------------------------------------------------------- time
class Time(Sec):
    SID = "time"

    def body(self):
        t = title("Cause 1: time")
        c = src("stamp.c", 2, None, 18, "c")
        a = tm(cmd("gcc stamp.c -o s1"), 17)
        n = chip("best fix: no build date at all, a version number", GREEN, 20)
        e = tm(cmd("export SOURCE_DATE_EPOCH"), 15)
        z = tm(cmd("SOURCE_DATE_EPOCH=yesterday")[:3], 13, SHORT)
        fit(stack(c, a, n, e, z, buff=0.2))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(a), Create(h := hl(a.lines[3], RED)))
        self.L(2, FadeOut(h), up(n))
        self.L(3, FadeIn(e))
        self.L(4, Create(g := hl(VGroup(*e.lines[1:3]), GREEN)))
        self.L(5, FadeOut(g), FadeIn(z))


class Epoch(Sec):
    SID = "epoch"

    def body(self):
        t = title("SOURCE_DATE_EPOCH")
        no = chip("not: $(date +%s)", RED, 22)
        sp = box("last modification of the source", 8.6, 0.95, BLUE, size=23, sub="deterministic, depends only on the source code (specification 1.1)")
        g = code(["export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)"], 20, head="example (hand-written)", language="bash")
        p = code(['t = int(os.environ.get("SOURCE_DATE_EPOCH", time.time()))'], 20, head="example (hand-written): your own script", language="python")
        w = tm(cmd("gcc -Wdate-time")[:3] + cmd("gcc -Wdate-time")[5:6], 16, SHORT)
        fit(stack(no, sp, g, p, w, buff=0.28))
        self.add(t)
        self.L(0, up(no))
        self.L(1, FadeIn(sp))
        self.L(2, FadeIn(g))
        self.L(3, FadeIn(p))
        self.L(4, FadeIn(w))


# ---------------------------------------------------------------- paths
class Paths(Sec):
    SID = "paths"

    def body(self):
        t = title("Cause 2: paths")
        f = row(box("__FILE__", 5.0, 0.85, RED, size=22, sub="assert(), logging macros"),
                box("debug information", 5.0, 0.85, RED, size=22, sub="DW_AT_comp_dir, line tables"), buff=0.5)
        l = cmd("gcc -g -c")
        a = tm(["$ gcc -g -c $PWD/registry.c -o r.o", "$ strings r.o | grep /dev/shm"] + l[1:3] +
               ["$ readelf --debug-dump=info r.o | grep -m1 comp_dir", l[-1].strip()], 16, SHORT)
        m = cmd("gcc -g -ffile-prefix-map")
        b = tm(["$ gcc -g -ffile-prefix-map=$PWD=. -c $PWD/registry.c -o r.o", "$ strings r.o | grep -c /dev/shm", m[1],
                "$ readelf --debug-dump=info r.o | grep -m1 comp_dir", m[2].strip()], 16, ENV + "  # one command per line")
        fit(stack(f, a, b, buff=0.25))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(f[0]))
        self.L(2, FadeIn(f[1]))
        self.L(3, FadeIn(a), Create(h := hl(VGroup(*a.lines[2:4]), RED)))
        self.L(4, FadeOut(h), FadeIn(b), Create(g := hl(b.lines[0], GREEN)))
        self.L(5, Transform(g, VGroup(hl(b.lines[2], GREEN), hl(b.lines[4], GREEN))))


class PathsGotcha(Sec):
    SID = "paths_gotcha"

    def body(self):
        t = title("Did the option put the path back?")
        l = cmd("readelf --debug-dump=info r.o | grep -m1 producer")
        w = l[1].strip()
        k, k2 = w.index("GNU"), w.index("-fasync")
        p = tm([l[0], w[:k].strip(), "  " + w[k:k2].strip(), "  " + w[k2:].strip()], 17, ENV + "  # line wrapped")
        q = chip("-ffile-prefix-map=/dev/shm/rb/alice/shrink=.   where is it?", YELLOW, 20)
        ok = chip("left out of the record, on purpose", GREEN, 20)
        v = chip("a program that prints its own CFLAGS brings the path back", RED, 20)
        g = code(["(gdb) set substitute-path . /home/me/src/shrink"], 20, head="example (hand-written)", language="text")
        fit(stack(p, q, ok, v, g, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, up(q))
        self.L(2, up(ok))
        self.L(3, up(v))
        self.L(4, FadeIn(g))


# ---------------------------------------------------------------- order
class FileOrder(Sec):
    SID = "file_order"

    def body(self):
        t = title("Cause 3: the order of files")
        a = tm(cmd("cd alice/shrink; find"), 17, "alice")
        b = tm(cmd("cd bob/work/shrink; find"), 17, "bob")
        top = row(a, b, buff=0.5)

        def layout(names, col):
            return row(*[box(n, 1.6, 0.6, col, size=19) for n in names], buff=0.05)

        la, lb = layout(("gzip", "lz4", "zstd"), BLUE), layout(("zstd", "lz4", "gzip"), PURPLE)
        mid = row(la, lb, buff=1.4)
        ml = T("in the program: other addresses, constructors in another order", 18, DIM)
        fx = code(["for f in $(find \"$PWD\" -name '*.c' | sort); do"], 19, head="demo/app/build_repro.sh (excerpt)", language="bash")
        lo = cmd("printf 'b")
        s = VGroup(*[row(T(n, 19, DIM, mono=True), T(v, 24, c, mono=True), buff=0.4) for n, v, c in
                     (("LC_ALL=C sort          ", "A B a b", GREEN), ("LC_ALL=en_US.UTF-8 sort", "a A b B", RED))])
        assert lo[1].split() == "A B a b a A b B".split()
        s.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        fit(stack(top, mid, ml, fx, s, buff=0.26))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(b))
        self.L(2, [FadeIn(la), FadeIn(lb)], FadeIn(ml))
        self.L(3, FadeIn(fx))
        self.L(4, 0.3)
        self.L(5, FadeIn(s[0]), 0.8, FadeIn(s[1]))


class HashOrder(Sec):
    SID = "hash_order"

    def body(self):
        t = title("Cause 4: order inside a program")
        c = src("app/gen_features.py", 3, 8, 18, "python", " (excerpt)")
        l = cmd("for i in 1 2 3")
        o = tm(["$ python3 gen_features.py      # three runs, only the names"] +
               [" ".join(re.findall(r'"(\w+)"', x)) for x in l[1:4]], 20, SHORT)
        n = chip("a set has no order; the string hash seed is random per process", YELLOW, 20)
        f = chip("generator + hash table: sorted()", GREEN, 21)
        r = chip("the same in Rust's HashMap and in Go's maps", PURPLE, 20)
        fit(stack(c, n, o, f, r, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0])))
        self.L(1, FadeOut(h), up(n))
        self.L(2, FadeIn(o))
        self.L(3, up(f), Create(h2 := hl(c.lines[1], GREEN)))
        self.L(4, FadeOut(h2), up(r))


# ---------------------------------------------------------------- one at a time
class Steps(Sec):
    SID = "steps"

    def body(self):
        t = title("One fix at a time", "bytes that differ between two builds of shrink")
        rows = [(l[:24].strip(), int(re.search(r"(\d+) bytes", l)[1])) for l in cmd("sh steps.sh")[1:]]
        assert [r[1] for r in rows] == [6783, 6782, 4498, 48, 0]
        g = VGroup()
        for i, (n, v) in enumerate(rows):
            col = GREEN if v == 0 else RED
            a = T(n, 22, FG)
            b = Rectangle(width=max(0.05, v / 6783 * 6), height=0.45, color=col, fill_color=col, fill_opacity=0.7, stroke_width=1)
            y = -0.72 * i
            a.move_to([0, y, 0]).align_to([-0.2, 0, 0], RIGHT)
            b.move_to([0, y, 0]).align_to([0, 0, 0], LEFT)
            c = T(str(v) if v else "0   identical", 22, col, mono=True).next_to(b, RIGHT, buff=0.2)
            g.add(VGroup(a, b, c))
        n = chip("the count is not a progress bar: you are done at 0", YELLOW, 21)
        fit(stack(g, n, buff=0.4), top=2.05)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(g[0]), 1.0, FadeIn(g[1]))
        self.L(2, Indicate(g[1][0], color=YELLOW))
        self.L(3, FadeIn(g[2]), 1.0, FadeIn(g[3]))
        self.L(4, FadeIn(g[4]))
        self.L(5, up(n))


# ---------------------------------------------------------------- archives
class Tar(Sec):
    SID = "tar"

    def body(self):
        t = title("The package: tar and gzip")
        a = tm(cmd("cp s2 prog"), 16)
        hd = row(*[box(n, 2.2, 0.6, RED, size=19) for n in ("mtime", "owner", "group", "mode")], buff=0.2)
        l = cmd("tar $FLAGS")
        f = cmd("FLAGS=")[0]
        k = f.index("--owner")
        b = tm([f[:k] + "\\", "         " + f[k:], "$ tar $FLAGS -cf 1.tar prog; chmod 700 prog; tar $FLAGS -cf 2.tar prog",
                "$ cmp 1.tar 2.tar && echo identical; TZ=UTC tar -tvf 2.tar"] + l[1:], 15, SHORT + ", lines wrapped")
        g1, g2 = tm(cmd("gzip -c"), 14), tm(cmd("gzip -nc"), 14)
        n = chip("designing a format?  leave the clock out", YELLOW, 20)
        fit(stack(a, hd, b, g1, g2, n, buff=0.17))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, LaggedStart(*[FadeIn(x) for x in hd], lag_ratio=0.4, run_time=2.0))
        self.L(2, FadeIn(b))
        self.L(3, Create(h := hl(VGroup(*b.lines[4:6]), GREEN)))
        self.L(4, FadeOut(h), FadeIn(g1), FadeIn(g2))
        self.L(5, up(n))


class Ar(Sec):
    SID = "ar"

    def body(self):
        t = title("Static libraries: ar")
        f = row(*[box(n, 2.4, 0.65, RED, size=20) for n in ("time", "owner", "mode")], buff=0.25)
        a = tm(cmd("gcc -c stamp.c -o s.o"), 17)
        b = tm(cmd("rm -f *.a"), 17)
        n = chip("Ubuntu: deterministic archives are the default", BLUE, 21)
        d = chip("ar rcD libx.a x.o    asks for it explicitly", GREEN, 21)
        fit(stack(f, a, b, n, d, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1, FadeIn(a), Create(h := hl(a.lines[1], RED)))
        self.L(2, FadeOut(h), FadeIn(b), Create(g := hl(VGroup(*b.lines[1:3]), GREEN)))
        self.L(3, FadeOut(g), up(n))
        self.L(4, up(d))


class Random(Sec):
    SID = "random"

    def body(self):
        t = title("Random names from the compiler")
        l = cmd("gcc -flto -c")
        a = tm(["$ gcc -flto -c registry.c -o 1.o; gcc -flto -c registry.c -o 2.o; cmp 1.o 2.o", l[1],
                "$ readelf -SW 1.o ...; readelf -SW 2.o ...", *l[2:]], 17, SHORT)
        b = tm(cmd("for i in 1 2; do gcc -flto"), 16)
        r = row(*[chip(q, RED, 19) for q in ("random numbers", "temp file names", "process IDs", "build counters")], buff=0.3)
        fit(stack(a, b, r, buff=0.45))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(a), Create(h := hl(VGroup(*a.lines[3:5]), RED)))
        self.L(2, FadeOut(h), FadeIn(b))
        self.L(3, Create(g := hl(b.lines[1], GREEN)))
        self.L(4, FadeOut(g), LaggedStart(*[up(q) for q in r], lag_ratio=0.5, run_time=2.4))


# ---------------------------------------------------------------- the good build
class Repro(Sec):
    SID = "repro"

    def body(self):
        t = title("The reproducible build")
        s = src("app/build_repro.sh", 2, None, 17)
        fit(s)
        ho = row(*[chip(q, RED, 18) for q in ("other directory", "later", "TZ=Asia/Kolkata", "en_US.UTF-8", "HOME=/", "umask 077")], buff=0.2)
        p = pair(GOOD, ("alice/shrink", "bob/work/shrink"), GREEN)
        z = pair(TGZ, ("alice/shrink.tar.gz", "bob/work/shrink.tar.gz"), GREEN)
        b = tm(cmd("bob/work/shrink/shrink", 1), 18)
        n = chip("test: change everything that should not matter  (reprotest)", YELLOW, 20)
        fit(stack(ho, p, z, b, n, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, LaggedStart(*[Indicate(s.lines[i], color=YELLOW) for i in (1, 2, 3, 4, 5, 8)], lag_ratio=0.6, run_time=5.5))
        self.L(2, FadeOut(s), LaggedStart(*[up(q) for q in ho], lag_ratio=0.7, run_time=5.0))
        self.L(3, FadeIn(p), FadeIn(z))
        self.L(4, FadeIn(b), Create(h := hl(b.lines[3], GREEN)))
        self.L(5, FadeOut(h), up(n))


class Toolchain(Sec):
    SID = "toolchain"

    def body(self):
        t = title("The tools are an input too")
        a = tm(cmd("readelf -p .comment"), 17)
        l = cmd("gcc -O2 -c registry.c -o a.o")
        b = tm(["$ gcc -O2 -c registry.c -o a.o; gcc -O1 -c registry.c -o b.o; cmp a.o b.o", l[1],
                "$ clang -O2 -c registry.c -o c.o; cmp a.o c.o", l[2]], 17, ENV + "  # one command split")
        c = box("record the environment", 8.5, 0.85, BLUE, size=22, sub="compiler, linker, libraries, generators: exact versions")
        d = row(*[chip(q, GREEN, 20) for q in ("Debian .buildinfo", "container digest", "Nix")], buff=0.4)
        e = chip("-march=native: the build CPU becomes an input", RED, 20)
        fit(stack(a, b, c, d, e, buff=0.27))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(b))
        self.L(2, up(c))
        self.L(3, LaggedStart(*[up(q) for q in d], lag_ratio=0.8, run_time=3.0))
        self.L(4, up(e))


class Limits(Sec):
    SID = "limits"

    def body(self):
        t = title("What it does not prove")
        a = box("source", 2.8, 0.9, YELLOW, size=24)
        b = box("binary", 2.8, 0.9, BLUE, size=24)
        r = row(a, b, buff=4.2)
        g = VGroup(box("a backdoor in the source: reproduced faithfully", 11, 0.7, RED, size=21),
                   box("a trojan in a compiler that everybody uses (Thompson, 1984)", 11, 0.7, RED, size=21),
                   box("somebody must really rebuild, and compare", 11, 0.7, YELLOW, size=21)).arrange(DOWN, buff=0.25)
        fit(stack(r, g, buff=0.9))
        ar = arrow(a, b, color=GREEN)
        lab = T("this step is checked", 20, GREEN).next_to(ar, UP, buff=0.12)
        self.add(t)
        self.L(0, [FadeIn(a), FadeIn(b), GrowArrow(ar)])
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3, FadeIn(lab), Indicate(ar, color=GREEN))
        self.L(4, up(g[2]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("a build is a function: find the hidden inputs", 11.5, 0.75, BLUE, size=22),
                   box("time, paths", 11.5, 0.85, GREEN, size=22, sub="no date or SOURCE_DATE_EPOCH;  -ffile-prefix-map"),
                   box("order", 11.5, 0.85, GREEN, size=22, sub="LC_ALL=C sort for files;  sorted() for hash tables"),
                   box("archives and tools", 11.5, 0.85, GREEN, size=22, sub="fixed mtime, owner, mode;  gzip -n;  recorded toolchain"),
                   box("build twice, differently, in CI", 11.5, 0.75, YELLOW, size=22))
        nx = chip("scripts and output: on the course page", BLUE, 21)
        fit(stack(*g, nx, buff=0.22))
        self.add(t)
        for k in range(5):
            self.L(k, up(g[k]))
        self.L(5, up(nx))
