"""tools08 scenes. Source excerpts are read from demo/buggy.c and demo/fixed.c; terminal
panels come from demo/out.txt (real run on a small VPS: Ubuntu 24.04, GCC 13.3, clang 18).
Warning lines are shortened to location + flag (marked "# shortened" in the panel head).
demo/.clang-tidy and demo/tidy.sh were not run (clang-tidy is not installed there)."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowFromEdge, Indicate,
    LaggedStart, Line, Square, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, GCC 13.3, clang 18.1)"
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


# ---------------------------------------------------------------- real files
BUGGY = Path("demo/buggy.c").read_text(encoding="utf-8").splitlines()
FIXED = Path("demo/fixed.c").read_text(encoding="utf-8").splitlines()
OUT = Path("demo/out.txt").read_text(encoding="utf-8").split("\n")


def src(lines, a, b):
    """Lines a..b (1-based, inclusive), comment padding condensed to two spaces."""
    return [re.sub(r"\s{3,}/\*", "  /*", l) for l in lines[a - 1:b]]


def c_code(lines, a, b, size=19, head=None):
    return code(src(lines, a, b), size, head=head or f"demo/buggy.c, lines {a}-{b} (comment spacing condensed)", language="c")


def block(cmd):
    """Output lines of `$ cmd` in demo/out.txt."""
    i = OUT.index("$ " + cmd) + 1
    body = []
    while i < len(OUT) and OUT[i] != "":
        body.append(OUT[i])
        i += 1
    return body


WARN = re.compile(r"^(\S+?:\d+:\d+): (warning|error): .*?(\[[^\]]*\](?: \[[^\]]*\])?)$")


def short(l):
    m = WARN.match(l)
    if not m:
        return l
    loc = m.group(1).replace("/usr/include/x86_64-linux-gnu/", "")
    return f"{loc}: {m.group(2)}: ... {m.group(3)}"


LINE_BUG = {17: 1, 22: 2, 29: 3, 31: 3, 32: 3, 36: 4, 41: 5, 43: 6, 51: 7, 54: 8, 63: 9,
            65: 10, 67: 11, 70: 12}


def bug_of(l):
    if "stdio2.h" in l:
        return 3
    m = re.match(r"^buggy\.c:(\d+):", l)
    return LINE_BUG.get(int(m.group(1))) if m else None


def findings(cmd, size=19, keep=("warning", "error")):
    """Terminal panel: the command, then its warning lines shortened to location + flag."""
    lines = [l for l in block(cmd) if any(f" {k}:" in l for k in keep)]
    tm = term(["$ " + cmd.split(" 2>&1")[0]] + [short(l) for l in lines], size,
              head=ENV + "   # shortened: location and flag only")
    tm.bugs = [bug_of(l) for l in lines]
    return tm


def bug_chips(ids, color=GREEN, size=20):
    return VGroup(*[chip(f"B{i}", color, size) for i in ids]).arrange(RIGHT, buff=0.15)


def found_row(ids, label="found:", color=GREEN):
    return VGroup(T(label, 20, DIM), bug_chips(ids, color)).arrange(RIGHT, buff=0.25)


def uniq(xs):
    out = []
    for x in xs:
        if x is not None and x not in out:
            out.append(x)
    return out


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  08", 20, BLUE, weight="BOLD")
        big = T("Warnings and static analysis", 56, weight="BOLD")
        sub = T("which tool finds which bug, and which bugs none of them find", 26, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("tools that read code before it runs", YELLOW, 21).next_to(bar, DOWN, buff=0.35)
        t2 = chip("buggy.c: 13 planted bugs", RED, 21).next_to(t1, DOWN, buff=0.25)
        t3 = VGroup(*[chip(s, BLUE, 19) for s in ("GCC + clang warnings", "gcc -fanalyzer", "clang --analyze", "ASan")]).arrange(RIGHT, buff=0.25).next_to(t2, DOWN, buff=0.25)
        t4 = chip("found by / missed by: one table", GREEN, 19).next_to(t3, DOWN, buff=0.25)
        env = T("small VPS  ·  Ubuntu 24.04  ·  GCC 13.3  ·  clang 18  ·  all output is real", 20, GREEN).next_to(t4, DOWN, buff=0.3)
        fit(VGroup(card, bar, t1, t2, t3, t4, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], FadeIn(sub), GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(t1, shift=UP * 0.2))
        self.L(2, FadeIn(t2, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t3], lag_ratio=0.3, run_time=1.4))
        self.L(4, FadeIn(t4, shift=UP * 0.2))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Why bother")
        cost = VGroup(chip("found by the compiler: seconds", GREEN, 21),
                      chip("found in production: crash, debugging, advisory", RED, 21)).arrange(RIGHT, buff=0.3)
        layers = VGroup(
            box("1. compiler warnings", 4.1, 1.3, YELLOW, size=22, sub="fast; one function at a time"),
            box("2. static analyzers", 4.1, 1.3, PURPLE, size=22, sub="follow paths across calls; slower"),
            box("3. sanitizers + tests", 4.1, 1.3, GREEN, size=22, sub="what really happens; only paths you run"),
        ).arrange(RIGHT, buff=0.3)
        fit(VGroup(cost, layers).arrange(DOWN, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(cost[0], shift=UP * 0.2))
        self.L(1, FadeIn(cost[1], shift=UP * 0.2))
        self.L(2, FadeIn(layers[0], shift=UP * 0.2))
        self.L(3, FadeIn(layers[1], shift=UP * 0.2))
        self.L(4, FadeIn(layers[2], shift=UP * 0.2))


# ---------------------------------------------------------------- the file
BUGS = {1: "missing return", 2: "switch falls through", 3: "uninitialised level", 4: "signed vs unsigned",
        5: "malloc unchecked", 6: "leak on error path", 7: "shadowed sum", 8: "double -> int",
        9: "writes scores[4]", 10: "%d for size_t", 11: "= instead of ==", 12: "use after free",
        13: "index from argv, unchecked"}
GROUPS = [("typos", YELLOW, (1, 2, 11, 7)), ("types", BLUE, (4, 8, 10)),
          ("memory", RED, (5, 6, 12, 9, 3)), ("input", PURPLE, (13,))]


class TheFile(Sec):
    SID = "the_file"

    def body(self):
        t = title("buggy.c: 13 planted bugs", "a tiny record parser, 75 lines, hand-written for this video")
        rows = VGroup()
        for name, col, ids in GROUPS:
            chips = VGroup(*[chip(f"B{i} {BUGS[i]}", col, 18) for i in ids]).arrange(RIGHT, buff=0.15)
            rows.add(VGroup(T(name, 22, col, weight="BOLD"), chips).arrange(RIGHT, buff=0.3))
        rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        note = chip("it compiles, and on the right input it runs: none of these stops the build", GREEN, 20)
        fit(VGroup(rows, note).arrange(DOWN, buff=0.5), top=2.3)
        self.add(t)
        self.L(0, FadeIn(rows[0][0]), FadeIn(rows[1][0]), FadeIn(rows[2][0]), FadeIn(rows[3][0]))
        for k in range(4):
            self.L(k + 1, LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in rows[k][1]], lag_ratio=0.25, run_time=1.2))
        self.L(5, FadeIn(note, shift=UP * 0.2))


# ---------------------------------------------------------------- default flags
CMD_NONE = "gcc -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
CMD_Q = "gcc -Q --help=warnings | grep -E -- '-Wformat( |=|-security )'"


class DefaultFlags(Sec):
    SID = "default_flags"

    def body(self):
        t = title("GCC with no flags")
        tm = findings(CMD_NONE, 20)
        c = c_code(BUGGY, 64, 65, 20)
        q = term(["$ " + CMD_Q] + block(CMD_Q), 20, head=ENV)
        rule = chip("rule 1: never compile without warning flags", GREEN, 22)
        fit(VGroup(tm, c, q, rule).arrange(DOWN, buff=0.3))
        reveal(q, 0)
        self.add(t)
        self.L(0, FadeIn(tm[0]), FadeIn(tm[1]), *[] )
        self.L(1, FadeIn(c, shift=UP * 0.2), Create(b := hl(tm.lines[1], YELLOW)))
        self.L(2, FadeIn(q), show(q, 0, 4), swap(b, hl(VGroup(*q.lines[1:3]), YELLOW)))
        self.L(3, FadeOut(b))
        self.L(4, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- -Wall
CMD_WALL = "gcc -Wall -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"
CMD_NALL = "gcc -Q --help=warnings -Wall | grep -c '\\[enabled\\]'"
CMD_NEXTRA = "gcc -Q --help=warnings -Wall -Wextra | grep -c '\\[enabled\\]'"


class Wall(Sec):
    SID = "wall"

    def body(self):
        t = title("-Wall")
        tm = findings(CMD_WALL, 20)
        fr = found_row(uniq(tm.bugs))
        quote = T("\"Note that some warning flags are not implied by -Wall.\"  (man gcc, GCC 13)", 20, YELLOW)
        cnt = term(["$ " + CMD_NALL] + block(CMD_NALL), 20, head=ENV)
        left = chip("left out: too noisy, or too often wrong on correct code", DIM, 19)
        fit(VGroup(tm, fr, quote, cnt, left).arrange(DOWN, buff=0.28))
        reveal(tm, 0)
        reveal(cnt, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 5))
        b = hl(VGroup(*tm.lines[2:4]), YELLOW)
        self.L(1, Create(b), FadeIn(fr[0]), FadeIn(fr[1][0:3]))
        self.L(2, swap(b, hl(tm.lines[4], RED)), FadeIn(fr[1][3]))
        self.L(3, FadeOut(b), FadeIn(quote, shift=UP * 0.2))
        self.L(4, FadeIn(cnt), show(cnt, 0, 2))
        self.L(5, FadeIn(left, shift=UP * 0.2))


# ---------------------------------------------------------------- -Wextra
CMD_WEXTRA = "gcc -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"


class Wextra(Sec):
    SID = "wextra"

    def body(self):
        t = title("-Wall -Wextra")
        cnt = term(["$ " + CMD_NEXTRA] + block(CMD_NEXTRA), 19, head=ENV)
        tm = findings(CMD_WEXTRA, 19)
        c1 = c_code(BUGGY, 35, 36, 19)
        c2 = c_code(BUGGY, 21, 23, 19)
        codes = VGroup(c1, c2).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        tip = chip("intended? [[fallthrough]] or a /* fall through */ comment", GREEN, 19)
        fit(VGroup(cnt, tm, codes, tip).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(cnt), FadeIn(tm), show(tm, 0, 7))
        b = hl(tm.lines[1], YELLOW)
        self.L(1, Create(b), FadeIn(c1, shift=UP * 0.2))
        self.L(2, Indicate(c1.lines[1], color=RED))
        self.L(3, swap(b, hl(tm.lines[5], YELLOW)), FadeIn(c2, shift=UP * 0.2))
        self.L(4, FadeOut(b), FadeIn(tip, shift=UP * 0.2))


# ---------------------------------------------------------------- -O2
CMD_O2 = "gcc -O2 -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"


class Optimizer(Sec):
    SID = "optimizer"

    def body(self):
        t = title("The same flags, with -O2")
        tm = findings(CMD_O2, 18)
        c = c_code(BUGGY, 61, 63, 19)
        why = chip("value ranges, loop trip counts, inlining: only run when optimising", BLUE, 19)
        rule = chip("compile your optimised configuration with warnings too", GREEN, 19)
        fit(VGroup(tm, c, why, rule).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 7))
        b = hl(VGroup(*tm.lines[7:9]), RED)
        self.L(1, show(tm, 7, 9), Create(b), FadeIn(c, shift=UP * 0.2))
        self.L(2, show(tm, 9, 10), swap(b, hl(tm.lines[9], YELLOW)))
        self.L(3, FadeIn(why, shift=UP * 0.2))
        self.L(4, Indicate(tm.lines[9], color=YELLOW))
        self.L(5, FadeOut(b), FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- -Wshadow -Wconversion
CMD_X = "gcc -O2 -Wall -Wextra -Wshadow -Wconversion -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"


class ExtraFlags(Sec):
    SID = "extra_flags"

    def body(self):
        t = title("-Wshadow and -Wconversion", "in neither -Wall nor -Wextra")
        tm = findings(CMD_X, 17)
        c = c_code(BUGGY, 48, 55, 18)
        noisy = chip("noisy in old code; turn them on for new code from day one", YELLOW, 19)
        tally = VGroup(found_row([1, 2, 3, 4, 7, 8, 9, 10, 11, 12], "GCC warnings: 10 of 13"),
                       found_row([5, 6, 13], "still hidden:", RED)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        fit(VGroup(VGroup(tm, c).arrange(RIGHT, buff=0.3, aligned_edge=UP), noisy, tally).arrange(DOWN, buff=0.3), top=2.2)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 12))
        b = hl(tm.lines[2], YELLOW)
        self.L(1, Create(b), FadeIn(c, shift=UP * 0.2), Create(b2 := hl(c.lines[3], YELLOW)))
        self.L(2, swap(b, hl(tm.lines[3], YELLOW)), swap(b2, hl(c.lines[6], YELLOW)))
        self.L(3, FadeOut(b), FadeOut(b2), FadeIn(noisy, shift=UP * 0.2))
        self.L(4, Indicate(noisy, color=GREEN))
        self.L(5, FadeIn(tally, shift=UP * 0.2))


# ---------------------------------------------------------------- clang
CMD_CLANG = "clang -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"


class Clang(Sec):
    SID = "clang"

    def body(self):
        t = title("clang 18: -Wall -Wextra")
        tm = findings(CMD_CLANG, 18)
        fr = found_row(uniq(tm.bugs))
        miss = found_row([9, 2, 12], "GCC found, clang missed:", RED)
        both = chip("two compilers, two opinions: build with both in CI", GREEN, 20)
        fit(VGroup(tm, fr, miss, both).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 6), FadeIn(fr))
        self.L(1, Create(b := hl(tm.lines[2], GREEN)))
        self.L(2, FadeOut(b), FadeIn(miss[0]), FadeIn(miss[1][0]))
        self.L(3, FadeIn(miss[1][1]))
        self.L(4, FadeIn(miss[1][2]))
        self.L(5, FadeIn(both, shift=UP * 0.2))


# ---------------------------------------------------------------- -Weverything
CMD_EV = "clang -Weverything -c buggy.c -o /dev/null 2>&1 | grep -o '\\[-W[a-z-]*\\]' | sort | uniq -c"


class Weverything(Sec):
    SID = "weverything"

    def body(self):
        t = title("clang -Weverything")
        out = block(CMD_EV)
        tm = term(["$ " + CMD_EV] + out, 19, head=ENV)
        idx = {name: k + 1 for k, l in enumerate(out) for name in re.findall(r"\[-W([a-z-]+)\]", l)}
        use = chip("use it to discover warnings, then enable those by name", GREEN, 20)
        fit(VGroup(tm, use).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(tm))
        new = VGroup(*[tm.lines[idx[n]] for n in ("implicit-fallthrough", "shadow", "float-conversion")])
        self.L(1, Create(b := hl(new, GREEN, buff=0.03)))
        noise = VGroup(*[tm.lines[idx[n]] for n in ("unsafe-buffer-usage", "declaration-after-statement", "switch-default")])
        self.L(2, swap(b, hl(noise, RED, buff=0.03)))
        self.L(3, Indicate(noise, color=RED))
        self.L(4, FadeOut(b), FadeIn(use, shift=UP * 0.2))


# ---------------------------------------------------------------- -Werror
CMD_WERR = "gcc -Wall -Werror -c buggy.c -o /dev/null 2>&1 | grep -E 'error'"


class Werror(Sec):
    SID = "werror"

    def body(self):
        t = title("-Werror: policy")
        tm = findings(CMD_WERR, 19, keep=("error",))
        tail = [l for l in block(CMD_WERR) if l.startswith("cc1:")]
        tm2 = term(tail, 19, head=ENV)
        ci = box("in CI: yes", 4.0, 1.1, GREEN, size=22, sub="ignored warnings pile up")
        ship = box("in shipped builds: no", 4.0, 1.1, RED, size=22, sub="the next compiler breaks your release")
        mid = box("-Werror=return-type", 4.0, 1.1, YELLOW, size=22, sub="only the warnings you never want")
        row = VGroup(ci, ship, mid).arrange(RIGHT, buff=0.3)
        local = chip("false positive? silence that one line, with a comment saying why", BLUE, 19)
        fit(VGroup(tm, tm2, row, local).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(tm), FadeIn(tm2))
        self.L(2, FadeIn(ci, shift=UP * 0.2))
        self.L(3, FadeIn(ship, shift=UP * 0.2))
        self.L(4, FadeIn(mid, shift=UP * 0.2))
        self.L(5, FadeIn(local, shift=UP * 0.2))


# ---------------------------------------------------------------- analyzers
class Analyzers(Sec):
    SID = "analyzers"

    def body(self):
        t = title("Static analyzers: following paths")
        warn = box("warnings", 5.2, 1.1, YELLOW, size=24, sub="one function, simple rules")
        ana = box("analyzers", 5.2, 1.1, PURPLE, size=24, sub="paths across calls, state per value")
        row = VGroup(warn, ana).arrange(RIGHT, buff=0.5)
        states = VGroup(*[chip(s, PURPLE, 19) for s in ("allocated / freed", "null / not null", "initialized / not")]).arrange(RIGHT, buff=0.25)
        quote = code(["It performs coverage-guided symbolic execution of the code being compiled.",
                      "It is neither sound nor complete: it can have false positives and false",
                      "negatives. It is a bug-finding tool, rather than a tool for proving program",
                      "correctness."], 19, head="man gcc (GCC 13), -fanalyzer (quoted)", language="text")
        plain = chip("can report bugs that cannot happen; can miss bugs that do", RED, 20)
        cost = chip("much more expensive: usually a separate CI job", BLUE, 20)
        fit(VGroup(row, states, quote, VGroup(plain, cost).arrange(DOWN, buff=0.15)).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(warn), FadeIn(ana))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in states], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(quote, shift=UP * 0.2))
        self.L(3, FadeIn(plain, shift=UP * 0.2))
        self.L(4, FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- -fanalyzer
CMD_FAN = "gcc -fanalyzer -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'"


class Fanalyzer(Sec):
    SID = "fanalyzer"

    def body(self):
        t = title("gcc -fanalyzer")
        tm = findings(CMD_FAN, 18)
        c = c_code(BUGGY, 39, 43, 19)
        miss = found_row([6], "missed:", RED)
        quote = chip("\"The analyzer is only suitable for use on C code in this release.\"  (GCC 13)", YELLOW, 19)
        fit(VGroup(tm, c, miss, quote).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, show(tm, 2, 3), Create(b := hl(tm.lines[2], GREEN)))
        self.L(2, show(tm, 3, 4), swap(b, hl(tm.lines[3], GREEN)), FadeIn(c, shift=UP * 0.2))
        self.L(3, show(tm, 4, 5), swap(b, hl(tm.lines[4], GREEN)))
        self.L(4, FadeOut(b), FadeIn(miss), Indicate(c.lines[4], color=RED))
        self.L(5, FadeIn(quote, shift=UP * 0.2))


# ---------------------------------------------------------------- clang --analyze
CMD_CA = "clang --analyze -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'"
CMD_CA6 = "clang --analyze -Xanalyzer -analyzer-max-loop -Xanalyzer 6 -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'"


class ClangAnalyze(Sec):
    SID = "clang_analyze"

    def body(self):
        t = title("clang --analyze")
        tm = findings(CMD_CA, 18)
        c1 = c_code(BUGGY, 20, 23, 18)
        c2 = c_code(BUGGY, 40, 43, 18)
        codes = VGroup(c1, c2).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        miss = found_row([12], "missed:", RED)
        fit(VGroup(tm, codes, miss).arrange(DOWN, buff=0.3))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 1))
        self.L(1, show(tm, 1, 2), Create(b := hl(tm.lines[1], GREEN)), FadeIn(c1, shift=UP * 0.2))
        self.L(2, show(tm, 2, 3), swap(b, hl(tm.lines[2], GREEN)))
        self.L(3, show(tm, 3, 4), swap(b, hl(tm.lines[3], GREEN)), FadeIn(c2, shift=UP * 0.2))
        self.L(4, FadeOut(b), FadeIn(miss))


class LoopLimit(Sec):
    SID = "loop_limit"

    def body(self):
        t = title("Why clang missed the use after free")
        c = c_code(BUGGY, 61, 63, 19)
        helptext = code(["-analyzer-max-loop <value>",
                         "    The maximum number of times the analyzer will go through a loop"], 18,
                        head="clang -cc1 -help (clang 18, quoted)", language="text")
        runs = chip("this loop runs 5 times: longer paths are dropped", RED, 19)
        tm = findings(CMD_CA6, 17)
        gone = chip("the leak warning is gone: make(\"ada\") analyzed inside main", YELLOW, 19)
        lesson = chip("an analyzer's silence proves nothing", GREEN, 21)
        fit(VGroup(VGroup(c, helptext).arrange(RIGHT, buff=0.3, aligned_edge=UP), runs, tm, gone, lesson).arrange(DOWN, buff=0.22))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(helptext, shift=UP * 0.2))
        self.L(2, FadeIn(runs, shift=UP * 0.2))
        self.L(3, FadeIn(tm), show(tm, 0, 4), Create(b := hl(tm.lines[3], GREEN)))
        self.L(4, FadeOut(b), FadeIn(gone, shift=UP * 0.2))
        self.L(5, FadeIn(lesson, shift=UP * 0.2))


# ---------------------------------------------------------------- clang-tidy
TIDY = Path("demo/.clang-tidy").read_text(encoding="utf-8").splitlines()
TIDY_SH = Path("demo/tidy.sh").read_text(encoding="utf-8").splitlines()


class ClangTidy(Sec):
    SID = "clang_tidy"

    def body(self):
        t = title("clang-tidy", "not installed on the VPS: written, not run")
        fam = VGroup(*[chip(s, c, 19) for s, c in (("bugprone-*", RED), ("cert-*", YELLOW), ("clang-analyzer-*", PURPLE),
                                                   ("performance-*", BLUE), ("modernize-*", BLUE), ("readability-*", BLUE))]).arrange(RIGHT, buff=0.15)
        cfg = code(TIDY[3:], 18, head="demo/.clang-tidy (excerpt, hand-written)", language="yaml")
        cmd = code([l for l in TIDY_SH if l and not l.startswith("#!")][-4:], 17, head="demo/tidy.sh (excerpt, not run)", language="bash")
        codes = VGroup(cfg, cmd).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        exp = chip("includes clang-analyzer-*: at least what clang --analyze found", GREEN, 19)
        fit(VGroup(fam, codes, exp).arrange(DOWN, buff=0.3), top=2.2)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in fam], lag_ratio=0.2, run_time=1.5))
        self.L(2, FadeIn(cfg, shift=UP * 0.2))
        self.L(3, FadeIn(cmd, shift=UP * 0.2), Create(b := hl(cmd.lines[0], YELLOW)))
        self.L(4, swap(b, hl(VGroup(*cmd.lines[2:4]), YELLOW)))
        self.L(5, FadeOut(b), FadeIn(exp, shift=UP * 0.2))


# ---------------------------------------------------------------- run time
CMD_ASAN = "./buggy_asan v 1 2>&1 | grep -E 'ERROR|WRITE|#0|SUMMARY'"


class Runtime(Sec):
    SID = "runtime"

    def body(self):
        t = title("Layer 3: sanitizers at run time")
        build = "gcc -g -ffile-prefix-map=$PWD=. -fsanitize=address,undefined buggy.c -o buggy_asan"
        tm = term(["$ " + build, "$ " + CMD_ASAN] + block(CMD_ASAN), 17, head=ENV)
        c = c_code(BUGGY, 73, 74, 18)
        only = chip("no false positives here, but only the code this run executes", YELLOW, 19)
        b13 = found_row([13], "no static tool found:", RED)
        need = chip("idx 1: fine; idx 7: out of bounds. Tests and fuzzing find it", GREEN, 19)
        fit(VGroup(tm, only, VGroup(b13, c).arrange(RIGHT, buff=0.4), need).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, show(tm, 2, 7), Create(b := hl(VGroup(*tm.lines[2:4]), RED)))
        self.L(2, FadeOut(b), FadeIn(only, shift=UP * 0.2))
        self.L(3, FadeIn(b13), FadeIn(c, shift=UP * 0.2))
        self.L(4, FadeIn(need, shift=UP * 0.2))
        self.L(5, Indicate(need, color=GREEN))


# ---------------------------------------------------------------- matrix
COLS = ["gcc -Wall\n-Wextra", "gcc + -O2\n-Wshadow\n-Wconversion", "clang -Wall\n-Wextra", "gcc\n-fanalyzer", "clang\n--analyze", "ASan\nrun"]
# 1 = found, 2 = found indirectly or only with a changed setting (see the scenes)
HIT = {1: {0: 1, 1: 1, 2: 1}, 2: {0: 1, 1: 1, 4: 2}, 3: {1: 1, 2: 1, 3: 1, 4: 1}, 4: {0: 1, 1: 1, 2: 1},
       5: {3: 1}, 6: {4: 1}, 7: {1: 1}, 8: {1: 1}, 9: {1: 1, 5: 1}, 10: {0: 1, 1: 1, 2: 1, 3: 1},
       11: {0: 1, 1: 1, 2: 1}, 12: {0: 1, 1: 1, 3: 1, 4: 2}, 13: {}}


class Matrix(Sec):
    SID = "matrix"

    def body(self):
        t = title("Who found what")
        cw, rh, x0 = 1.65, 0.33, -2.6
        hdr = VGroup(*[T(c, 15, DIM).move_to([x0 + k * cw, 0, 0]) for k, c in enumerate(COLS)])
        rows, cellmap = VGroup(), {}
        for i in range(1, 14):
            y = -0.62 - (i - 1) * rh
            lab = T(f"B{i} {BUGS[i]}", 16, RED if i == 13 else FG).move_to([x0 - 3.2, y, 0], aligned_edge=LEFT)
            lab.set_x(x0 - 4.9 + lab.width / 2)
            sq = VGroup()
            for k in range(6):
                v = HIT[i].get(k, 0)
                s = Square(0.22).move_to([x0 + k * cw, y, 0])
                if v == 1:
                    s.set_fill(GREEN, 1).set_stroke(GREEN, 1)
                elif v == 2:
                    s.set_fill(YELLOW, 1).set_stroke(YELLOW, 1)
                else:
                    s.set_fill(opacity=0).set_stroke(DIM, 1.2)
                sq.add(s)
                cellmap[(i, k)] = s
            rows.add(VGroup(lab, sq))
        hdr.set_y(-0.62 + 0.75)
        key = VGroup(Square(0.2).set_fill(GREEN, 1).set_stroke(GREEN, 1), T("found", 16, DIM),
                     Square(0.2).set_fill(YELLOW, 1).set_stroke(YELLOW, 1), T("indirectly, or only with -analyzer-max-loop 6", 16, DIM)).arrange(RIGHT, buff=0.15)
        table = VGroup(hdr, rows)
        key.next_to(table, DOWN, buff=0.2)
        last = chip("no single tool came close: layers are the point", GREEN, 19)
        last.next_to(key, DOWN, buff=0.2)
        fit(VGroup(table, key, last), top=2.6)
        self.add(t)
        self.L(0, FadeIn(hdr), LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.08, run_time=1.6), FadeIn(key))
        col = lambda k: VGroup(*[cellmap[(i, k)] for i in range(1, 14)])
        b = hl(VGroup(hdr[0], col(0)), BLUE, buff=0.08)
        self.L(1, Create(b), swap(b, hl(VGroup(hdr[1], col(1)), BLUE, buff=0.08)))
        self.L(2, swap(b, hl(VGroup(rows[4], rows[5]), PURPLE, buff=0.05)))
        self.L(3, Indicate(cellmap[(6, 4)], color=GREEN), Indicate(cellmap[(5, 3)], color=GREEN))
        self.L(4, swap(b, hl(rows[12], RED, buff=0.05)))
        self.L(5, FadeOut(b), FadeIn(last, shift=UP * 0.2))


# ---------------------------------------------------------------- fixed
FIX_CMDS = ["gcc -O2 -Wall -Wextra -Wshadow -Wconversion -Werror -fanalyzer -c fixed.c -o /dev/null && echo gcc: clean",
            "clang -Wall -Wextra -Wshadow -Wconversion -Werror -c fixed.c -o /dev/null && echo clang: clean",
            "clang --analyze -o /dev/null fixed.c && echo clang --analyze: clean",
            "gcc -g -fsanitize=address,undefined fixed.c -o fixed_asan && ./fixed_asan v 1 && ./fixed_asan v 7"]


class Fixed(Sec):
    SID = "fixed"

    def body(self):
        t = title("fixed.c: every tool is quiet")
        c = code(src(FIXED, 39, 48), 18, head="demo/fixed.c, lines 39-48 (comment spacing condensed)", language="c")
        lines = []
        for cmd in FIX_CMDS:
            lines += ["$ " + cmd] + block(cmd)
        tm = term(lines, 17, head=ENV)
        zero = chip("zero warnings takes minutes; keeping it at zero is the policy", GREEN, 19)
        fit(VGroup(c, tm, zero).arrange(DOWN, buff=0.25))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[0:6]), GREEN)))
        self.L(2, FadeOut(b), FadeIn(tm), show(tm, 0, 6))
        self.L(3, show(tm, 6, len(tm.lines)))
        self.L(4, FadeIn(zero, shift=UP * 0.2))


# ---------------------------------------------------------------- policy
class Policy(Sec):
    SID = "policy"

    def body(self):
        t = title("A reasonable setup")
        rows = VGroup(
            box("every build: -Wall -Wextra", 10.5, 0.85, YELLOW, size=21, sub="new code: + -Wshadow -Wconversion, and more as you learn them"),
            box("CI: GCC and clang, -Werror, optimised config too", 10.5, 0.85, GREEN, size=21, sub="two compilers, two opinions"),
            box("analyzers: -fanalyzer (C), clang-tidy / clang --analyze", 10.5, 0.85, PURPLE, size=21, sub="a separate job; nightly if slow"),
            box("tests under ASan + UBSan; fuzz the parsers", 10.5, 0.85, BLUE, size=21, sub="for bugs that depend on input"),
            box("never ship -Werror to your users", 10.5, 0.85, RED, size=21, sub="the next compiler adds warnings"),
        ).arrange(DOWN, buff=0.2)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [
            ("-Wall is not all; -Wextra adds more; -Wshadow, -Wconversion are in neither", YELLOW),
            ("some GCC warnings need -O2; GCC and clang find different bugs", BLUE),
            ("-Werror in CI, not in shipped builds; silence false positives locally", GREEN),
            ("analyzers follow paths: memory bugs; neither sound nor complete", PURPLE),
            ("input-dependent bugs need tests, sanitizers, fuzzing: no tool found all 13", RED),
        ]
        rows = VGroup(*[T("·  " + s, 21, c) for s, c in items]).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(rows)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(rows[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- next
class Next(Sec):
    SID = "next"

    def body(self):
        kick = T("NEXT IN THIS TRACK  ·  TOOLS 09", 20, BLUE, weight="BOLD")
        big = T("Reading compiler output", 52, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        ch = VGroup(*[chip(s, c, 22) for s, c in (("registers", YELLOW), ("calls", GREEN),
                                                   ("loads and stores", PURPLE), ("-O0 vs -O2", RED))]).arrange(RIGHT, buff=0.3)
        page = T("code, commands and real output: on the course page", 22, GREEN)
        fit(VGroup(card, ch, page).arrange(DOWN, buff=0.5), top=3.0)
        self.L(0, FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in ch], lag_ratio=0.3, run_time=1.2))
        self.L(2, FadeIn(page, shift=UP * 0.2))
        self.L(3, 0.3)
