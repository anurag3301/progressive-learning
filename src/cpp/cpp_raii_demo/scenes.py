from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import BLUE, DIM, GREEN, RED, YELLOW, Sec, T, arrow, box, code, hl, title

LEAKY = [
    "bool read_header(const char* path) {",
    "    FILE* f = std::fopen(path, \"rb\");",
    "    char magic[4];",
    "    if (std::fread(magic, 1, 4, f) != 4)",
    "        return false;",
    "    std::fclose(f);",
    "    return true;",
    "}",
]

FIXED = [
    "using File = std::unique_ptr<FILE, decltype(&std::fclose)>;",
    "",
    "bool read_header(const char* path) {",
    "    File f{std::fopen(path, \"rb\"), &std::fclose};",
    "    char magic[4];",
    "    if (std::fread(magic, 1, 4, f.get()) != 4)",
    "        return false;",
    "    return true;",
    "}",
]


class Intro(Sec):
    SID = "intro"

    def body(self):
        kicker = T("PROGRESSIVE LEARNING  ·  C++", 20, BLUE, weight="BOLD")
        big = T("RAII", 96, weight="BOLD")
        sub = T("Resource Acquisition Is Initialization", 30, DIM)
        card = VGroup(kicker, big, sub).arrange(DOWN, buff=0.3).shift(UP * 0.6)
        bar = Line(LEFT * 2.5, RIGHT * 2.5, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.35)
        self.L(0, [FadeIn(kicker, shift=DOWN * 0.2), Write(big, run_time=1.2)],
               [FadeIn(sub), GrowFromEdge(bar, LEFT)])

        res = box("resource", 3.4, 1.2, YELLOW, sub="file, lock, socket")
        obj = box("object", 3.4, 1.2, BLUE, sub="lives on the stack")
        row = VGroup(res, obj).arrange(RIGHT, buff=2.4).shift(DOWN * 0.3)
        a = arrow(res, obj)
        note = T("destructor = cleanup, on every exit path", 28, GREEN).next_to(row, DOWN, buff=0.6)
        top = title("RAII", "Resource Acquisition Is Initialization")
        self.L(1, [FadeOut(VGroup(kicker, bar)), Transform(big, top[0]), Transform(sub, top[1])],
               LaggedStart(FadeIn(res), GrowArrow(a), FadeIn(obj), lag_ratio=0.5, run_time=1.4),
               FadeIn(note, shift=UP * 0.2))


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Without RAII")
        c = code(LEAKY, head="example (hand-written)").next_to(t, DOWN, buff=0.4)
        ln = c.lines
        self.add(t)
        box1 = hl(ln[1])
        self.L(0, FadeIn(c, shift=UP * 0.2, run_time=0.8), Create(box1))
        self.L(1, Transform(box1, hl(VGroup(ln[3], ln[4]))))
        leak = T("f is never closed", 26, RED, weight="BOLD").next_to(ln[4], RIGHT, buff=0.8)
        self.L(2, [Transform(box1, hl(ln[4], RED)), ln[5].animate.set_opacity(0.25)],
               FadeIn(leak, shift=LEFT * 0.2))


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("With RAII")
        c = code(FIXED, head="example (hand-written)").next_to(t, DOWN, buff=0.4)
        ln = c.lines
        self.add(t)
        b = VGroup(hl(ln[0]), hl(ln[3]))
        self.L(0, FadeIn(c, shift=UP * 0.2, run_time=0.8), Create(b))
        exits = VGroup(hl(ln[6], GREEN), hl(ln[7], GREEN))
        self.L(1, [FadeOut(b), Create(exits)])
        d = box("~File()  calls  std::fclose(f)", 6.4, 0.85, GREEN, size=26)
        d.next_to(c, DOWN, buff=0.3)
        self.L(2, FadeIn(d, shift=UP * 0.2), Indicate(d, color=GREEN, scale_factor=1.05))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        ctor = box("constructor", 3.8, 1.3, BLUE, size=30, sub="acquire", subsize=20)
        dtor = box("destructor", 3.8, 1.3, GREEN, size=30, sub="release", subsize=20)
        pair = VGroup(ctor, dtor).arrange(RIGHT, buff=2.2).shift(UP * 0.7)
        a = arrow(ctor, dtor)
        chips = VGroup(*[box(s, 3.2, 0.8, DIM, size=22) for s in
                         ("std::lock_guard", "socket fd", "std::unique_ptr")])
        chips.arrange(RIGHT, buff=0.45).next_to(pair, DOWN, buff=1.0)
        self.add(t)
        self.L(0, LaggedStart(FadeIn(ctor), GrowArrow(a), FadeIn(dtor), lag_ratio=0.5, run_time=1.5))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.3, run_time=1.2))
