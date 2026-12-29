"""tools03 scenes. Terminal text is copied from demo/out.txt (the full run of demo/run.sh on a small
VPS: Ubuntu 24.04, kernel 6.8, GCC 13.3, clang 18.1, valgrind 3.22). Panels that drop lines or cut long
lines say "shortened" in their header."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line, Rectangle,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, GCC 13.3, valgrind 3.22)"
SHORT = ENV + "  # shortened"
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def block(cmd):
    """The command line '$ cmd' and everything it printed (trailing blanks dropped)."""
    i = OUT.index("$ " + cmd)
    j = i + 1
    while j < len(OUT) and not OUT[j].startswith("$ "):
        j += 1
    b = OUT[i:j]
    while b and not b[-1].strip():
        b.pop()
    return b
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=0):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def lines(panel, a, b, color=YELLOW):
    """Outline lines a..b-1 of a panel."""
    return hl(VGroup(*panel.lines[a:b]), color)


def recap(self, items, nxt):
    g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in items], buff=0.22)
    n = T(nxt, 22, DIM)
    fit(stack(g, n, buff=0.35))
    self.add(title("What to remember"))
    return g, n


def intro(self, num, name, *body, size=56):
    kick = T(f"SYSTEMS PROGRAMMING  ·  TOOLS  ·  {num}", 20, BLUE, weight="BOLD")
    big = T(name, size, weight="BOLD")
    bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
    fit(stack(kick, big, bar, *body, buff=0.5), top=3.3)
    return [FadeIn(kick), Write(big, run_time=1.2), FadeIn(bar)]


def src(name, a, b):
    """Lines a..b (1-based, inclusive) of a demo source file, without the // hints."""
    ls = Path("demo", name).read_text(encoding="utf-8").splitlines()[a - 1:b]
    return [l.split("//")[0].rstrip() for l in ls]


def c_(ls, name, size=22, note="excerpt"):
    return code(ls, size, head=f"demo/{name}  ({note})", language="c")


def vg(l):
    """A Valgrind line without its ==pid== prefix (the header says shortened)."""
    return l.split("== ", 1)[1] if l.startswith("==") and "== " in l else l


def wall(vals, w=1.15, color=BLUE):
    return row(*[box(v or " ", w, 0.95, color, size=24) for v in vals], buff=0.08)


VG = block("valgrind --leak-check=full ./inventory")
AS = block("./inventory_asan")


class Intro(Sec):
    SID = "intro"

    def body(self):
        p = term(block("./inventory"), 26, head=ENV)
        n = chip("two hidden memory bugs", RED, 25)
        k = row(chip("Valgrind", BLUE, 26), chip("AddressSanitizer", PURPLE, 26), buff=0.8)
        first = intro(self, "03", "The bugs you can't see", p, n, k)
        self.L(0, first)
        self.L(1, FadeIn(p))
        self.L(2, up(n))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(k[0]), up(k[1]))
        self.L(8)


class Lockers(Sec):
    SID = "lockers"

    def body(self):
        t = title("Memory is a wall of lockers")
        w = wall([""] * 10, color=DIM)
        k = row(box("malloc", 3.6, 1.0, GREEN, size=26, sub="give me some lockers", subsize=17),
                box("free", 3.6, 1.0, BLUE, size=26, sub="here they are back", subsize=17), buff=1.0)
        e = row(chip("forgot to give one back", YELLOW, 24), chip("opened the one next door", RED, 24), buff=0.8)
        fit(stack(w, k, e, buff=0.85))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(w))
        self.L(2, [w[i][0].animate.set_stroke(GREEN) for i in (3, 4, 5)])
        self.L(3, up(k[0]))
        self.L(4, up(k[1]), [w[i][0].animate.set_stroke(DIM) for i in (3, 4, 5)])
        self.L(5)
        self.L(6, up(e[0]))
        self.L(7, up(e[1]))
        self.L(8)
        self.L(9)
        self.L(10)


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("A tiny inventory")
        a = c_(src("inventory.c", 12, 14) + ["..."] + src("inventory.c", 18, 20), "inventory.c")
        b = c_(src("inventory.c", 31, 34), "inventory.c")
        fit(stack(a, b, buff=0.45, aligned_edge=LEFT))
        n1 = T("the name?", 24, YELLOW).next_to(a.lines[5], RIGHT, buff=0.9)
        n2 = T("4 rounds, 3 counts", 24, RED).next_to(b.lines[1], RIGHT, buff=0.6)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a), Create(h := lines(a, 0, 2, BLUE)))
        self.L(2, Transform(h, lines(a, 4, 7)))
        self.L(3, FadeIn(n1))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(b))
        self.L(6, Create(h := hl(b.lines[1], RED)))
        self.L(7, FadeIn(n2))
        self.L(8)


class Silent(Sec):
    SID = "silent"

    def body(self):
        t = title("Sixty is exactly right")
        p = term(block("gcc -g -O0 -Wall inventory.c -o inventory") + block("./inventory"), 24, head=ENV)
        w = row(wall(["10", "20", "30"], color=GREEN), wall(["0"], color=RED), buff=0.08)
        cap = T("our three counts, and the locker next door", 22, DIM)
        n = chip("right answer, by luck", YELLOW, 26)
        fit(stack(p, stack(w, cap, buff=0.25), n, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 0))
        self.L(2, show(p, 1, 3))
        self.L(3, FadeIn(w[0]))
        self.L(4)
        self.L(5, [FadeIn(w[1]), FadeIn(cap)])
        self.L(6)
        self.L(7, up(n))
        self.L(8)
        self.L(9)


class TwoWays(Sec):
    SID = "two_ways"

    def body(self):
        t = title("Two ways to get a guard")
        a = [box("finished program", 3.6, 1.0, DIM, size=23), box("Valgrind", 3.6, 1.2, BLUE, size=28, sub="watches from outside", subsize=17)]
        b = [box("your source", 3.6, 1.0, DIM, size=23), box("ASan", 3.6, 1.2, PURPLE, size=28, sub="guards built in", subsize=17)]
        ca, cb = chip("no rebuild, slow", BLUE, 22), chip("rebuild, much faster", PURPLE, 22)
        ra, rb = row(a[0], a[1], ca, buff=1.1), row(b[0], b[1], cb, buff=1.1)
        fit(stack(ra, rb, buff=1.0))
        aa, ab = arrow(a[0], a[1], how="right"), arrow(b[0], b[1], how="right")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(a[1]))
        self.L(2, FadeIn(a[0]), GrowArrow(aa))
        self.L(3, Indicate(a[1], color=BLUE))
        self.L(4, up(ca))
        self.L(5, FadeIn(b[1]))
        self.L(6, FadeIn(b[0]), GrowArrow(ab))
        self.L(7)
        self.L(8, up(cb))
        self.L(9)


class MemcheckRead(Sec):
    SID = "memcheck_read"

    def body(self):
        t = title("Valgrind finds the wrong locker")
        p = term([VG[0]] + [vg(l) for l in VG[6:9]], 23, head=SHORT)
        w = row(wall(["10", "20", "30"], color=GREEN), wall(["?"], color=RED), buff=0.08)
        a = T("our 12 bytes", 22, GREEN)
        b = T("0 bytes after", 22, RED)
        fit(stack(p, w, buff=0.8), bottom=-2.0)
        a.next_to(w[0], DOWN, buff=0.2)
        b.next_to(w[1], DOWN, buff=0.2).align_to(w[1], LEFT)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 0))
        self.L(1, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(2)
        self.L(3, show(p, 2), Transform(h, hl(p.lines[2])))
        self.L(4, FadeOut(h))
        self.L(5, show(p, 3), Create(h := hl(p.lines[3])))
        self.L(6, FadeIn(w[0]), FadeIn(a))
        self.L(7, FadeIn(w[1]), FadeIn(b))
        self.L(8)
        self.L(9, FadeOut(h))


class MemcheckLeak(Sec):
    SID = "memcheck_leak"

    def body(self):
        t = title("Valgrind finds the forgotten lockers")
        i = next(k for k, l in enumerate(VG) if "definitely lost in" in l)
        p = term([VG[0]] + [vg(l) for l in VG[i:i + 5]], 21, head=SHORT)
        w = row(*[box(s, 2.6, 0.9, YELLOW, size=24) for s in ('"bolts"', '"nuts"', '"washers"')], buff=0.4)
        n = T("three forgotten names: 19 bytes", 24, YELLOW)
        fit(stack(p, w, n, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p), show(p, 0))
        self.L(1)
        self.L(2, show(p, 1), Create(h := hl(p.lines[1], RED)))
        self.L(3)
        self.L(4)
        self.L(5, FadeOut(h))
        self.L(6, show(p, 2, 6))
        self.L(7, Create(h := hl(p.lines[4])))
        self.L(8, [FadeIn(x) for x in w], FadeIn(n))
        self.L(9)
        self.L(10, FadeOut(h))


class Fixed(Sec):
    SID = "fixed"

    def body(self):
        t = title("Two small fixes")
        c = c_(src("inventory_fixed.c", 18, 21) + ["..."] + src("inventory_fixed.c", 33, 34), "inventory_fixed.c", 21)
        f = block("valgrind --leak-check=full ./inventory_fixed")
        pick = [vg(l) for l in f if "All heap blocks" in l or "ERROR SUMMARY" in l]
        p = term([f[0], "3 items, total 60"] + pick, 21, head=SHORT)
        fit(stack(c, p, buff=0.4, aligned_edge=LEFT))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := lines(c, 1, 3, GREEN)))
        self.L(2)
        self.L(3, Transform(h, hl(c.lines[5], GREEN)))
        self.L(4, FadeOut(h), [FadeIn(p), show(p, 0)])
        self.L(5, show(p, 2))
        self.L(6, show(p, 3))
        self.L(7, Create(h := hl(p.lines[3], GREEN)))
        self.L(8, show(p, 1), Transform(h, hl(p.lines[1], GREEN)))
        self.L(9)


class Asan(Sec):
    SID = "asan"

    def body(self):
        t = title("The same bug, seen by ASan")
        ls = ["$ gcc -g -O0 -fsanitize=address inventory.c -o inventory_asan", "$ ./inventory_asan",
              "ERROR: AddressSanitizer: heap-buffer-overflow ...", "READ of size 4 ...",
              "    #0 ... in main .../inventory.c:33", "... is located 0 bytes after 12-byte region ..."]
        p = term(ls, 23, head=SHORT)
        n = chip("no word about the leak: it stops at the first error", YELLOW, 24)
        fit(stack(p, n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p), show(p, 0))
        self.L(2, show(p, 1))
        self.L(3, show(p, 2, 4), Create(h := hl(p.lines[2], RED)))
        self.L(4)
        self.L(5, show(p, 4), Transform(h, hl(p.lines[4])))
        self.L(6, show(p, 5), Transform(h, hl(p.lines[5])))
        self.L(7, FadeOut(h))
        self.L(8, up(n))
        self.L(9)


class Shadow(Sec):
    SID = "shadow"

    def body(self):
        t = title("Paint the wall")
        l, m, r = wall(["", ""], color=RED), wall(["10", "20", "30"], color=GREEN), wall(["", ""], color=RED)
        w = row(l, m, r, buff=0.08)
        lab = row(T("red: don't touch", 22, RED), T("green: yours", 22, GREEN), buff=1.2)
        mp = row(*[Rectangle(width=0.5, height=0.35, color=c, fill_color=c, fill_opacity=0.7, stroke_width=1)
                   for c in (RED, RED, GREEN, GREEN, GREEN, RED, RED)], buff=0.06)
        mc = T("the small map on the side", 22, DIM)
        n = chip("before every access: a quick look", PURPLE, 25)
        fit(stack(w, lab, stack(mp, mc, buff=0.15), n, buff=0.6))
        eye = Rectangle(width=1.35, height=1.15, color=YELLOW, stroke_width=6).move_to(m[2])
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(m), FadeIn(lab[1]))
        self.L(3, [FadeIn(l), FadeIn(r)])
        self.L(4, FadeIn(lab[0]))
        self.L(5, [FadeIn(mp), FadeIn(mc)])
        self.L(6, up(n))
        self.L(7)
        self.L(8, FadeIn(eye), eye.animate.move_to(r[0]))
        self.L(9)


class Uninit(Sec):
    SID = "uninit"

    def body(self):
        t = title("A locker nobody filled")
        c = c_(src("uninit.c", 6, 10), "uninit.c", 22)
        w = row(wall(["0", "1", "2"], color=GREEN), wall(["?"], color=YELLOW), buff=0.08)
        u = block("valgrind ./uninit")
        p = term([u[0]] + [vg(l) for l in u if "Conditional" in l or "uninit.c:9" in l], 20, head=SHORT)
        q = term(block("./uninit_asan"), 20, head=ENV)
        fit(stack(row(c, w, buff=0.6), p, q, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), FadeIn(w))
        self.L(2, Create(h := hl(c.lines[3])))
        self.L(3, Indicate(w[1], color=YELLOW))
        self.L(4, FadeOut(h), FadeIn(p), Create(hl(p.lines[1], GREEN)))
        self.L(5, FadeIn(q))
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9)


class Stack(Sec):
    SID = "stack"

    def body(self):
        t = title("One step past a local array")
        c = c_(["int s = 0;", "for (int i = 0; i <= n; i++)", "    s += a[i];", "...", "int a[4] = {1, 2, 3, 4};"],
               "stack.c", 22, "shortened")
        p = term(["$ ./stack_asan", "ERROR: AddressSanitizer: stack-buffer-overflow ...",
                  "[32, 48) 'a' (line 12) <== Memory access at offset 48 overflows this variable"], 20, head=SHORT)
        k = row(chip("ASan: sees each variable", GREEN, 23), chip("Valgrind: sees one big area", RED, 23), buff=0.8)
        fit(stack(c, p, k, buff=0.45))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[4], BLUE)))
        self.L(2, Transform(h, hl(c.lines[1], RED)))
        self.L(3, FadeOut(h), FadeIn(p), Create(h2 := hl(p.lines[2])))
        self.L(4, up(k[0]))
        self.L(5, FadeOut(h2))
        self.L(6, up(k[1]))
        self.L(7)
        self.L(8)
        self.L(9)
        self.L(10)


def runs(cmd):
    return min(float(l.split(",")[1].split()[0]) for l in block(cmd)[1:4])


class Cost(Sec):
    SID = "cost"

    def body(self):
        t = title("What does a guard cost?")
        rows = [("no guard", runs("./work; ./work; ./work"), GREEN),
                ("ASan", runs("./work_asan; ./work_asan; ./work_asan"), PURPLE),
                ("Valgrind", runs("valgrind -q ./work; valgrind -q ./work; valgrind -q ./work"), BLUE)]
        g = []
        for i, (s, ms, c) in enumerate(rows):
            r = Rectangle(width=8.0 * ms / 600, height=0.75, color=c, fill_color=c, fill_opacity=0.6, stroke_width=2)
            r.move_to([-3.9 + r.width / 2, 1.8 - i * 1.15, 0])
            g.append((r, T(s, 24, FG).next_to([-3.9, r.get_y(), 0], LEFT, buff=0.3),
                      T(f"{ms:.0f} ms", 24, c, weight="BOLD").next_to(r, RIGHT, buff=0.2)))
        cap = T("best of 3 runs of demo/work.c on a small VPS", 18, DIM).move_to([0, -1.3, 0])
        k = row(chip("ASan: every day", PURPLE, 24), chip("Valgrind: to dig deep", BLUE, 24), buff=0.8).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(cap))
        for i in range(3):
            r, l, v = g[i]
            self.L(i + 2, FadeIn(l), [GrowFromEdge(r, LEFT), FadeIn(v)])
        self.L(5)
        self.L(6, up(k[0]))
        self.L(7, up(k[1]))
        self.L(8)


class Massif(Sec):
    SID = "massif"

    def body(self):
        t = title("No leak, but it keeps growing")
        ms = block("ms_print massif.out > out/ms_print.txt; head -36 out/ms_print.txt")
        i = ms.index("    MB")
        gr = term(ms[i:i + 23], 14, head="ms_print massif.out  # the graph", max_h=3.9)
        p = term(["->92.54% (4,096,000B) 0x109201: make_record (cache.c:10)"], 22, head="at the peak  # shortened")
        fit(stack(gr, p, buff=0.3))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(gr))
        self.L(6)
        self.L(7)
        self.L(8, FadeIn(p), Create(hl(p.lines[0])))
        self.L(9)


class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which one should you use?")
        g = stack(*[box(s, 11.0, 0.8, c, size=24) for s, c in (
            ("you can rebuild: ASan, in all your tests", PURPLE),
            ("you can't rebuild, or values look random: Valgrind", BLUE),
            ("never both at the same time", RED), ("always build with -g", GREEN),
            ("read the first error first", YELLOW))], buff=0.22)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2)
        for k in range(1, 5):
            self.L(k + 2, up(g[k]))
        self.L(7)
        self.L(8)


class Recap(Sec):
    SID = "recap"

    def body(self):
        g, n = recap(self, (("a right answer proves nothing", RED), ("Valgrind: watches from outside", BLUE),
                            ("ASan: guards built in, much faster", PURPLE),
                            ("Valgrind: unset values   ASan: local arrays", YELLOW)),
                     "Next: tools 04, tracing with strace")
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, up(n))
