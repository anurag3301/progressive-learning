"""tools05 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, clang 18.1.3, Xeon E5-2680 v4). Long libFuzzer
lines are cut at the right edge and the panel head says so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write, CurvedArrow,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, clang 18.1.3)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(cmd):
    """Lines printed by `$ cmd` in demo/out.txt (up to the next blank line)."""
    k = OUT.index("$ " + cmd)
    res = []
    for l in OUT[k + 1:]:
        if l == "" or l.startswith("$ "):
            break
        res.append(l)
    return res


def cut(l, n=84):
    l = l.replace("\t", "  ")
    return l if len(l) <= n else l[:n - 3] + "..."


def c_(lines, size=18, head=None, **kw):
    return code(lines, size, head=head, language="c", **kw)


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def bullet_list(items, color=BLUE, size=22):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=0.2, aligned_edge=LEFT)


C_RUN1 = "./fuzz_tlv -seed=1 -exact_artifact_path=crash1.bin corpus 2>&1 | grep -v -E '^ +#([2-9]|1[0-9]) '"
C_REPRO = "./fuzz_tlv crash1.bin 2>&1 | grep -E 'ERROR|#0|#1|SUMMARY'"
C_MIN1 = "./fuzz_tlv -minimize_crash=1 -runs=10000 -exact_artifact_path=min1.bin crash1.bin 2>&1 | grep CRASH_MIN"
C_NOCMP = "./fuzz_tlv -seed=1 -use_cmp=0 -runs=2000000 nocmp 2>&1 | tail -2"
C_RUN2 = "./fuzz_tlv2 -seed=1 -exact_artifact_path=crash2.bin corpus2 2>&1 | grep -E 'ERROR|READ of|in tlv_parse|in LLVMFuzzer|is located|SUMMARY|^0x|Test unit'"
C_RUN3 = "./fuzz_tlv3 -seed=1 -max_total_time=10 corpus3 2>&1 | grep -E 'DONE|^Done'"
BUILD = "clang -g -O1 -fdebug-prefix-map=$(pwd)=. -fsanitize=fuzzer,address fuzz_tlv.c tlv.c -o fuzz_tlv"

R1 = run(C_RUN1)


def r1_line(prefix):
    return next(l for l in R1 if l.startswith(prefix))


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  05", 20, BLUE, weight="BOLD")
        big = T("Fuzzing", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("tools04: tracing with strace, ltrace and bpftrace", DIM, 20).next_to(bar, DOWN, buff=0.4)
        t1 = chip("let the computer write the test inputs", BLUE, 22).next_to(prev, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("a parser that passes its tests", "libFuzzer", "two real bugs")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        t3 = VGroup(*[chip(s, PURPLE, 20) for s in ("minimize the crash", "compare tracing", "corpus and CI")]).arrange(RIGHT, buff=0.25)
        t3.next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  clang 18.1  ·  all output is real", 20, GREEN).next_to(t3, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(t1, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t3], lag_ratio=0.3, run_time=1.2))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- what is fuzzing
class What(Sec):
    SID = "what"

    def body(self):
        t = title("What fuzzing is")
        gen = box("generated inputs", 3.2, 0.9, YELLOW, size=22)
        prog = box("your program", 3.0, 0.9, BLUE, size=22)
        res = box("crash?", 2.2, 0.9, RED, size=22)
        row = VGroup(gen, prog, res).arrange(RIGHT, buff=1.0)
        hist = chip("~1990, U. of Wisconsin: random bytes crashed a large share of Unix tools", DIM, 20)
        rnd = chip("pure random: rejected by the first check, never gets deep", RED, 21)
        cov = chip("coverage guided: watch which code each input reaches", GREEN, 21)
        keep = chip("new code reached -> keep it and mutate it further", GREEN, 21)
        evo = chip("over millions of runs, inputs evolve deeper into the program", PURPLE, 21)
        low = VGroup(hist, rnd, cov, keep, evo).arrange(DOWN, buff=0.18)
        fit(VGroup(row, low).arrange(DOWN, buff=0.5))
        a1, a2 = arrow(gen, prog), arrow(prog, res)
        self.add(t)
        self.L(0, FadeIn(gen), GrowArrow(a1), FadeIn(prog), GrowArrow(a2), FadeIn(res))
        for k, c in enumerate(low):
            self.L(k + 1, FadeIn(c, shift=UP * 0.2))


class Loop(Sec):
    SID = "loop"

    def body(self):
        t = title("The libFuzzer loop")
        q = T("\"an in-process, coverage-guided, evolutionary fuzzing engine\" (llvm.org/docs/LibFuzzer.html)", 18, DIM)
        corpus = box("corpus", 2.4, 0.9, BLUE, size=22, sub="interesting inputs")
        mut = box("mutate", 2.4, 0.9, YELLOW, size=22, sub="flip, insert, erase, splice")
        call = box("call your code", 2.8, 0.9, PURPLE, size=22, sub="same process")
        newc = box("new coverage?", 2.6, 0.9, GREEN, size=22, sub="keep the input")
        crash = box("crash?", 2.4, 0.9, RED, size=22, sub="save it, stop")
        top = VGroup(corpus, mut, call).arrange(RIGHT, buff=1.0)
        bot = VGroup(crash, newc).arrange(RIGHT, buff=1.6)
        g = VGroup(top, bot).arrange(DOWN, buff=1.0)
        ins = chip("-fsanitize=fuzzer: clang adds a counter to every control-flow edge", BLUE, 20)
        fit(VGroup(q, g, ins).arrange(DOWN, buff=0.4))
        a1, a2 = arrow(corpus, mut, how="right"), arrow(mut, call, how="right")
        a3 = arrow(call, newc, how="down")
        a4 = arrow(newc, corpus, how="up")
        a5 = arrow(call, crash, how="down", color=RED)
        self.add(t)
        self.L(0, FadeIn(q))
        self.L(1, FadeIn(corpus, shift=UP * 0.2))
        self.L(2, GrowArrow(a1), FadeIn(mut))
        self.L(3, GrowArrow(a2), FadeIn(call))
        self.L(4, [GrowArrow(a3), GrowArrow(a5)], [FadeIn(newc), FadeIn(crash)], GrowArrow(a4))
        self.L(5, FadeIn(ins, shift=UP * 0.2))


# ---------------------------------------------------------------- the target
class Format(Sec):
    SID = "format"

    def body(self):
        t = title("The target: a made-up record format")
        magic = VGroup(*[box(ch, 0.7, 0.7, PURPLE, size=24) for ch in "TLV1"]).arrange(RIGHT, buff=0.04)
        rec = VGroup(box("type", 1.3, 0.7, YELLOW, size=20), box("len", 1.2, 0.7, YELLOW, size=20),
                     box("value: len bytes", 3.2, 0.7, BLUE, size=20)).arrange(RIGHT, buff=0.04)
        more = T("...", 30, DIM)
        row = VGroup(magic, rec, more).arrange(RIGHT, buff=0.3)
        ml = T("magic", 18, PURPLE).next_to(magic, DOWN, buff=0.15)
        rl = T("record (repeats)", 18, YELLOW).next_to(rec, DOWN, buff=0.15)
        types = bullet_list(["type 1: name, at most 31 characters",
                             "type 2: 16-bit numbers; the parser keeps their average",
                             "type 3: checksum, always 4 bytes; other types are skipped"], BLUE, 21)
        real = chip("like real code reading untrusted bytes: files, packets, firmware", GREEN, 21)
        fit(VGroup(VGroup(row, ml, rl), types, real).arrange(DOWN, buff=0.5))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(magic), FadeIn(ml))
        self.L(2, FadeIn(rec), FadeIn(rl), FadeIn(more))
        self.L(3, LaggedStart(FadeIn(types[0], shift=UP * 0.2), FadeIn(types[1], shift=UP * 0.2), lag_ratio=0.5, run_time=1.4))
        self.L(4, FadeIn(types[2], shift=UP * 0.2))
        self.L(5, FadeIn(real, shift=UP * 0.2))


PARSE = Path("demo/tlv.c").read_text(encoding="utf-8").splitlines()


def parser_panels():
    a = PARSE[17:35]          # tlv_parse: magic, loop, header, name
    b = PARSE[35:41] + [PARSE[44]] + PARSE[46:49] + PARSE[53:55] + [PARSE[56]]   # numbers, crc (bug versions)
    return a, [l.split(" // BUG")[0] for l in b]


class Parser(Sec):
    SID = "parser"

    def body(self):
        t = title("The parser (C)")
        a, b = parser_panels()
        pa = c_(a, 16, head="demo/tlv.c (excerpt)")
        pb = c_(b, 16, head="demo/tlv.c (excerpt: #ifdef FIX lines and BUG comments omitted)")
        g = VGroup(pa, pb).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        fit(g)
        spot = chip("two bugs are in this code: pause and look", RED, 22).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(g, shift=UP * 0.2))
        self.L(1, Create(x := hl(VGroup(*pa.lines[1:7]), PURPLE)))
        self.L(2, Transform(x, hl(VGroup(*pa.lines[7:9]), YELLOW)))
        self.L(3, Transform(x, hl(VGroup(*pb.lines[0:7]), BLUE)))
        self.L(4, Transform(x, hl(VGroup(*pb.lines[9:13]), BLUE)))
        self.L(5, FadeOut(x), FadeIn(spot, shift=UP * 0.2))


TESTS = Path("demo/test_tlv.c").read_text(encoding="utf-8").splitlines()


class Tests(Sec):
    SID = "tests"

    def body(self):
        t = title("Unit tests: all green")
        checks = [l.strip() for l in TESTS if l.strip().startswith("check(\"")]
        c = c_(checks, 15, head="demo/test_tlv.c (excerpt: the six checks)")
        tm = term(["$ ./test_tlv"] + run("./test_tlv"), 18, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        msg = chip("tests check what we thought of; the bugs are in what we did not", YELLOW, 20)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(x := hl(VGroup(*c.lines), BLUE)))
        self.L(2, FadeOut(x), FadeIn(tm))
        self.L(3, [show(tm, 1, 8), Create(y := hl(tm.lines[7], GREEN))])
        msg.move_to(tm.get_center())
        self.L(4, [FadeOut(tm), FadeOut(y), FadeIn(msg)])


HARN = Path("demo/fuzz_tlv.c").read_text(encoding="utf-8").splitlines()


class Harness(Sec):
    SID = "harness"

    def body(self):
        t = title("The harness: one function")
        c = c_(HARN, 20, head="demo/fuzz_tlv.c")
        rules = bullet_list(["tolerate any input", "never call exit()", "deterministic", "fast"], GREEN, 20)
        rules.arrange(RIGHT, buff=0.2)
        b = term(["$ " + BUILD], 18, head=ENV)
        parts = VGroup(chip("fuzzer: edge counters + libFuzzer's main()", YELLOW, 20),
                       chip("address: AddressSanitizer turns silent memory errors into crashes", RED, 20)).arrange(DOWN, buff=0.15)
        fit(VGroup(c, rules, b, parts).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(x := hl(VGroup(*c.lines[4:7]), PURPLE)))
        self.L(2, LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in rules], lag_ratio=0.3, run_time=1.4))
        self.L(3, Transform(x, hl(c.lines[7], YELLOW)))
        self.L(4, FadeOut(x), FadeIn(b, shift=UP * 0.2))
        self.L(5, LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in parts], lag_ratio=0.5, run_time=1.4))


# ---------------------------------------------------------------- the first run
class Run1(Sec):
    SID = "run1"

    def body(self):
        t = title("First run: empty corpus, seed 1")
        k_init = R1.index(r1_line("#2\tINITED"))
        body_ = R1[0:k_init + 10]                          # INFO lines .. first NEW lines
        lines = ["$ ./fuzz_tlv -seed=1 -exact_artifact_path=crash1.bin corpus ..."] + [cut(l, 92) for l in body_]
        tm = term(lines, 16, head=ENV + "  (shortened: lines cut at the right, grep filter left out)")
        fit(tm)
        reveal(tm, 1)
        n1 = k_init + 1                                    # index of INITED in tm
        mods = 3                                           # "Loaded 1 modules" line
        new2696 = next(i for i, l in enumerate(lines) if l.startswith("#2696"))
        last = R1[R1.index(r1_line("#4262")) ]
        fin = chip("... up to " + cut(last, 62), BLUE, 17).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 3))
        self.L(1, show(tm, 3, 5), Create(x := hl(tm.lines[mods], YELLOW)))
        self.L(2, show(tm, 5, n1 + 1), Transform(x, hl(tm.lines[n1], YELLOW)))
        self.L(3, show(tm, n1 + 1, new2696 + 1), Transform(x, hl(tm.lines[new2696], GREEN)))
        self.L(4, Indicate(tm.lines[new2696], color=PURPLE, scale_factor=1.03))
        self.L(5, show(tm, new2696 + 1, len(lines)), FadeOut(x), FadeIn(fin))


class Fields(Sec):
    SID = "fields"

    def body(self):
        t = title("Reading a progress line")
        line = r1_line("#2696").replace("\t", " ")
        head_, ms_ = line.split(" MS:")
        k = head_.index(" lim:")
        ln = VGroup(T(head_[:k], 22, FG, mono=True), T(head_[k + 1:], 22, FG, mono=True)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        ms = T(cut("MS:" + ms_, 80), 17, DIM, mono=True)
        g0 = VGroup(ln, ms).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        expl = bullet_list(["#2696: executions so far",
                            "cov: covered edges     ft: features (edge + how often it was hit)",
                            "corp: inputs in the corpus / their total size     L: this input's length",
                            "MS: the mutations that made it (DE: a dictionary entry used)"], BLUE, 20)
        fit(VGroup(g0, expl).arrange(DOWN, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(g0))
        for k in range(4):
            self.L(k + 1, FadeIn(expl[k], shift=UP * 0.2))


class Crash1(Sec):
    SID = "crash1"

    def body(self):
        t = title("Bug 1: a division by zero")
        k = R1.index("AddressSanitizer:DEADLYSIGNAL")
        rep = [cut(l, 92) for l in R1[k:k + 6]]
        tm = term(["$ ./fuzz_tlv -seed=1 ... (continued)"] + rep, 16, head=ENV + "  (shortened: lines cut at the right)")
        src = c_(PARSE[44:45], 18, head="demo/tlv.c:45")
        x1 = term(["$ xxd crash1.bin"] + run("xxd crash1.bin"), 18, head=ENV)
        rp = term(["$ ./fuzz_tlv crash1.bin 2>&1 | grep -E 'ERROR|#0|#1|SUMMARY'"] + [cut(l, 92) for l in run(C_REPRO)][1:], 16, head=ENV + "  (shortened: ERROR line left out)")
        ub = chip("n == 0: undefined behaviour in C; on x86 the div instruction traps (SIGFPE)", RED, 19)
        g = VGroup(tm, src, x1, ub).arrange(DOWN, buff=0.25)
        fit(g)
        if rp.width > 13:
            rp.scale_to_fit_width(13)
        rp.next_to(tm, DOWN, buff=0.3).set_x(0)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, Create(b := hl(VGroup(*tm.lines[3:5]), RED)))
        self.L(2, FadeIn(src, shift=UP * 0.2), Transform(b, hl(src, RED)))
        self.L(3, FadeIn(x1, shift=UP * 0.2), Transform(b, hl(x1.lines[1], YELLOW)))
        self.L(4, FadeOut(b), FadeIn(ub, shift=UP * 0.2))
        self.L(5, [FadeOut(x1), FadeOut(src), FadeOut(ub), FadeIn(rp)])


class Minimize(Sec):
    SID = "minimize"

    def body(self):
        t = title("Minimize the crash")
        m = run(C_MIN1)
        steps = [l for l in m if "minimizing crash input" in l] + [m[-1]]
        tm = term(["$ ./fuzz_tlv -minimize_crash=1 -runs=10000 -exact_artifact_path=min1.bin crash1.bin 2>&1 | grep CRASH_MIN"] + steps,
                  17, head=ENV + "  (shortened: only the 'minimizing' lines and the last one)")
        x = term(["$ xxd min1.bin"] + run("xxd min1.bin"), 20, head=ENV)
        reg = chip("6 bytes: the perfect regression test; add it before fixing", GREEN, 21)
        fit(VGroup(tm, x, reg).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 2))
        self.L(1, Create(b := hl(tm.lines[0], YELLOW)))
        self.L(2, show(tm, 2, len(steps) + 1), Transform(b, hl(VGroup(*tm.lines[1:len(steps) + 1]), YELLOW)))
        self.L(3, FadeIn(x, shift=UP * 0.2), Transform(b, hl(x.lines[1], GREEN)))
        self.L(4, FadeOut(b), FadeIn(reg, shift=UP * 0.2))


class NoCmp(Sec):
    SID = "nocmp"

    def body(self):
        t = title("Why it found the magic: compare tracing")
        odds = chip("4 exact bytes at random: 1 in 2^32, about 4 billion", RED, 21)
        cmpd = VGroup(box("memcmp(data, \"TLV1\", 4)", 4.6, 0.9, PURPLE, size=20),
                      box("fuzzer sees \"TLV1\"", 3.6, 0.9, GREEN, size=20),
                      box("inserts it into inputs", 3.6, 0.9, YELLOW, size=20)).arrange(RIGHT, buff=0.6)
        tm = term(["$ " + C_NOCMP] + [cut(l, 92) for l in run(C_NOCMP)], 17, head=ENV)
        dic = chip("tokens it cannot see: give it a dictionary with -dict=file", BLUE, 21)
        fit(VGroup(odds, cmpd, tm, dic).arrange(DOWN, buff=0.35))
        a1, a2 = arrow(cmpd[0], cmpd[1]), arrow(cmpd[1], cmpd[2])
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(odds, shift=UP * 0.2))
        self.L(1, FadeIn(cmpd[0]), GrowArrow(a1), FadeIn(cmpd[1]))
        self.L(2, GrowArrow(a2), FadeIn(cmpd[2]))
        self.L(3, FadeIn(tm))
        self.L(4, show(tm, 1, 3), Create(b := hl(VGroup(*tm.lines[1:3]), RED)))
        self.L(5, FadeOut(b), FadeIn(dic, shift=UP * 0.2))


class Crash2(Sec):
    SID = "crash2"

    def body(self):
        t = title("Fix it, fuzz again: bug 2")
        fix = c_(PARSE[41:46], 17, head="demo/tlv.c:42-46 (built with -DFIX2)")
        r2 = run(C_RUN2)
        tm = term(["$ ./fuzz_tlv2 -seed=1 -exact_artifact_path=crash2.bin corpus2 ..."] + [cut(l, 92) for l in r2],
                  16, head=ENV + "  (shortened: lines cut at the right, grep filter left out)")
        x = term(["$ xxd min2.bin"] + run("xxd min2.bin"), 18, head=ENV)
        src = c_(PARSE[53:57], 16, head="demo/tlv.c:54-57")
        rz = chip("libFuzzer passes each input in a heap buffer of exactly its size", YELLOW, 20)
        fit(VGroup(fix, tm, x).arrange(DOWN, buff=0.3))
        low = VGroup(src, rz).arrange(DOWN, buff=0.2)
        fit(low, top=x.get_top()[1] + 0.1)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(fix, shift=UP * 0.2))
        self.L(1, FadeIn(tm), show(tm, 1, 5), Create(b := hl(VGroup(*tm.lines[1:3]), RED)))
        self.L(2, show(tm, 5, len(tm.lines)), Transform(b, hl(tm.lines[5], RED)))
        self.L(3, FadeIn(x, shift=UP * 0.2), Transform(b, hl(x.lines[1], YELLOW)))
        self.L(4, [FadeOut(x), FadeOut(b), FadeIn(src)], Create(b2 := hl(VGroup(src.lines[0], src.lines[3]), RED)))
        self.L(5, FadeOut(b2), FadeIn(rz, shift=UP * 0.2))


class Sanitizers(Sec):
    SID = "sanitizers"

    def body(self):
        t = title("Fuzzers need sanitizers")
        buf = VGroup(*[box(v, 0.75, 0.7, BLUE, size=18) for v in ("54", "4c", "56", "31", "03", "08", "32", "ff")]).arrange(RIGHT, buff=0.03)
        rz = VGroup(*[box("fa", 0.75, 0.7, RED, size=18) for _ in range(3)]).arrange(RIGHT, buff=0.03)
        row = VGroup(buf, rz).arrange(RIGHT, buff=0.03)
        bl = T("the 8-byte input", 18, BLUE).next_to(buf, DOWN, buff=0.15)
        rl = T("ASan red zone", 18, RED).next_to(rz, DOWN, buff=0.15)
        mem = VGroup(row, bl, rl)
        items = bullet_list(["without ASan: reading past the end returns garbage, no crash",
                             "the fuzzer only knows crash / no crash; the sanitizer decides",
                             "ASan: out of bounds, use after free.  UBSan: signed overflow, bad shifts...",
                             "docs: combine with ASan, UBSan or both; MSan support is experimental"], BLUE, 20)
        fit(VGroup(mem, items).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(mem))
        self.L(1, FadeIn(items[0], shift=UP * 0.2), Indicate(rz[0], color=RED))
        for k in range(1, 4):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Clean(Sec):
    SID = "clean"

    def body(self):
        t = title("Both fixed: 10 seconds, no crash", "measured on a small VPS")
        fix = c_(PARSE[48:51], 18, head="demo/tlv.c:49-51 (built with -DFIX1 -DFIX2)")
        tm = term(["$ " + C_RUN3] + run(C_RUN3), 16, head=ENV)
        rate = chip("2,062,947 runs / 11 s = about 188,000 per second, with ASan", GREEN, 20)
        nope = chip("not a proof: nothing found in what was explored", YELLOW, 20)
        rss = chip("rss 326 MB: on a small machine set -rss_limit_mb (default 2048)", RED, 20)
        fit(VGroup(fix, tm, rate, nope, rss).arrange(DOWN, buff=0.25))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(fix, shift=UP * 0.2), FadeIn(tm))
        self.L(1, show(tm, 1, 3), FadeIn(rate, shift=UP * 0.2))
        self.L(2, Create(b := hl(tm.lines[1], GREEN)))
        self.L(3, FadeOut(b), FadeIn(nope, shift=UP * 0.2))
        self.L(4, FadeIn(rss, shift=UP * 0.2))


class Corpus(Sec):
    SID = "corpus"

    def body(self):
        t = title("The corpus is the asset")
        tm = term(["$ ls corpus | wc -l"] + run("ls corpus | wc -l"), 20, head=ENV)
        items = bullet_list(["keep it: the next run resumes deep in the program",
                             "seed it with real files: sample documents, captured packets",
                             "-merge=1: copy only inputs that add coverage",
                             "-jobs=N -workers=N: parallel fuzzers, one shared corpus"], BLUE, 21)
        fit(VGroup(tm, items).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(tm))
        for k in range(4):
            self.L(k + 2, FadeIn(items[k], shift=UP * 0.2))


class Targets(Sec):
    SID = "targets"

    def body(self):
        t = title("What to fuzz, and what to check")
        what = chip("anything that parses bytes it did not create", BLUE, 22)
        kinds = VGroup(*[chip(s, BLUE, 19) for s in ("file formats", "decoders", "protocols", "deserializers", "compilers", "config loaders")]).arrange(RIGHT, buff=0.15)
        props = chip("beyond crashes: assert properties inside the harness", YELLOW, 22)
        rt = chip("round trip: decode(encode(x)) == x", GREEN, 21)
        df = chip("differential: two implementations must agree", GREEN, 21)
        fdp = chip("structured inputs: <fuzzer/FuzzedDataProvider.h>", PURPLE, 21)
        fit(VGroup(what, kinds, props, rt, df, fdp).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(what, shift=UP * 0.2))
        self.L(1, LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in kinds], lag_ratio=0.2, run_time=1.5))
        self.L(2, FadeIn(props, shift=UP * 0.2))
        self.L(3, FadeIn(rt, shift=UP * 0.2))
        self.L(4, FadeIn(df, shift=UP * 0.2))
        self.L(5, FadeIn(fdp, shift=UP * 0.2))


class Ecosystem(Sec):
    SID = "ecosystem"

    def body(self):
        t = title("The ecosystem")
        items = bullet_list(["libFuzzer: authors moved to Centipede; still fully supported (LLVM docs)",
                             "AFL++: runs the same LLVMFuzzerTestOneInput harness",
                             "Rust: cargo fuzz (libFuzzer).  Go: go test fuzzing since 1.18",
                             "OSS-Fuzz: continuous fuzzing for open source",
                             "README, May 2025: 13,000+ vulnerabilities, 50,000 bugs, 1,000 projects"], BLUE, 21)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = bullet_list(["1. fuzzing without sanitizers",
                             "2. a harness that exits, or keeps state between calls",
                             "3. a checksum check the fuzzer cannot pass (skip it in fuzz builds)",
                             "4. fixing the bug and deleting the crash file",
                             "5. throwing the corpus away after every run"], RED)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = bullet_list(["coverage guided: keep inputs that reach new code, mutate them",
                             "harness = LLVMFuzzerTestOneInput; -fsanitize=fuzzer,address",
                             "6 unit tests passed; libFuzzer found a div by zero, then a heap overflow",
                             "minimize: 24 bytes -> 6; keep crashes as tests, keep the corpus",
                             "compare tracing got past the magic; -use_cmp=0 never did"], BLUE)
        nxt = chip("next: tools06, git internals: a commit built by hand", GREEN, 22)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
