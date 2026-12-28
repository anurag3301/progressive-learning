"""crypto10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, OpenSSL 3.0.13). The board is a model made of files."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def cmd(prefix, nth=0):
    """The nth command of demo/out.txt that starts with prefix, plus its output."""
    k = [i for i, l in enumerate(OUT) if l.startswith("$ " + prefix)][nth]
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def tm(lines, size=20, head=ENV):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


STAGES = (("boot ROM", "inside the chip", GREEN), ("bootloader", "starts the kernel", BLUE),
          ("kernel", "runs the system", BLUE), ("root filesystem", "all the programs", BLUE))


def stages(w=2.7, h=1.2, buff=0.7):
    """The four stages in a row; arrows between them (positions are final)."""
    b = row(*[box(n, w, h, c, size=21, sub=s, subsize=15) for n, s, c in STAGES], buff=buff)
    return b


class Board:
    """fuses -> root key -> bootloader -> kernel -> rootfs; each arrow is one check of boot.sh."""

    def __init__(self, y=1.55):
        spec = (("fuses", "hash of root key", GREEN), ("root key", "public", BLUE),
                ("bootloader", "holds kernel key", BLUE), ("kernel", "holds rootfs hash", BLUE),
                ("rootfs", "the programs", BLUE))
        self.b = row(*[box(n, 2.05, 0.95, c, size=20, sub=s, subsize=14) for n, s, c in spec], buff=0.6)
        self.b.move_to([0, y, 0])
        self.a = VGroup(*[arrow(self.b[i], self.b[i + 1], how="right") for i in range(4)])
        self.frame = hl(VGroup(*self.b[1:]), RED, buff=0.16).set_stroke(width=2, opacity=0.7)
        self.label = T("flash: Mallory can rewrite all of this", 16, RED).next_to(self.frame, DOWN, buff=0.08)
        self.all = VGroup(self.b, self.a, self.frame, self.label)

    def tag(self, i, s):
        return T(s, 16, RED).next_to(self.frame, UP, buff=0.08).set_x(self.b[i].get_x())

    def bad(self, i):
        return self.b[i][0].animate.set_stroke(RED)

    def check(self, i, ok=True):
        return self.a[i].animate.set_color(GREEN if ok else RED)


def boot_panel(nth, y=-1.05):
    """Output of the nth 'sh boot.sh', hidden line by line, under the board."""
    p = tm(cmd("sh boot.sh", nth), 20)
    if p.height > 2.75:
        p.scale_to_fit_height(2.75)
    p.move_to([0, y, 0])
    hide(p)
    return p


# ---------------------------------------------------------------- opening
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  10", 20, BLUE, weight="BOLD")
        big = T("Secure boot", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        d = row(*[box(s, 2.8, 0.9, DIM, size=24) for s in ("door lock", "car", "camera")], buff=0.5)
        q = T("Is my software still the real one?", 32, YELLOW)
        n = chip("build one, then try to break it", GREEN, 24)
        fit(stack(kick, big, bar, d, q, n, buff=0.42), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], LaggedStart(*[up(x) for x in d], lag_ratio=0.4, run_time=2.4))
        self.L(1, Indicate(d, color=FG, scale_factor=1.04))
        self.L(2)
        self.L(3, up(q))
        self.L(4, GrowFromEdge(bar, LEFT))
        self.L(5, up(n))


class Problem(Sec):
    SID = "problem"

    def body(self):
        t = title("Without secure boot")
        dev = box("device", 3.6, 1.6, BLUE, size=28, sub="CPU + memory", subsize=18)
        fl = box("flash chip", 3.6, 1.6, BLUE, size=28, sub="the software", subsize=18)
        r = row(dev, fl, buff=1.6)
        m = box("Mallory", 3.0, 0.9, RED, size=26)
        s = chip("+ spyware", RED, 22)
        n = chip("looks normal", GREEN, 24)
        q = T("Nobody told it to check.", 28, YELLOW)
        g = stack(r, row(n, m, buff=2.2), q, buff=0.6)
        fit(g)
        m.set_x(fl.get_x())
        n.set_x(dev.get_x())
        a, b = arrow(fl, dev, how="right"), arrow(m, fl, RED, how="up")
        s.next_to(fl, RIGHT, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(dev))
        self.L(1, FadeIn(fl), GrowArrow(a))
        self.L(2, up(m), GrowArrow(b))
        self.L(3, fl[0].animate.set_stroke(RED), FadeIn(s, shift=LEFT * 0.3))
        self.L(4, up(n))
        self.L(5)
        self.L(6, up(q))
        self.L(7, Indicate(fl, color=RED))
        self.L(8)


class Stages(Sec):
    SID = "stages"

    def body(self):
        t = title("A device starts in small steps")
        b = stages()
        s = row(*[T(x, 20, DIM) for x in ("1", "2", "3", "4")])
        n = T("a relay race: load the next one, then hand over", 26, YELLOW)
        fit(stack(b, n, buff=1.1))
        for x, y in zip(s, b):
            x.next_to(y, UP, buff=0.15)
        a = VGroup(*[arrow(b[i], b[i + 1], how="right") for i in range(3)])
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(x) for x in s], lag_ratio=0.4, run_time=1.8))
        self.L(2, up(b[0]))
        self.L(3, [GrowArrow(a[0]), FadeIn(b[1])], 0.6, [GrowArrow(a[1]), FadeIn(b[2])])
        self.L(4, [GrowArrow(a[2]), FadeIn(b[3])])
        self.L(5, up(n))
        self.L(6, [x[0].animate.set_stroke(RED) for x in b[1:]])
        self.L(7, [x[0].animate.set_stroke(BLUE) for x in b[1:]])


class Idea(Sec):
    SID = "idea"

    def body(self):
        t = title("Check before you hand over")
        b = stages()
        n = T("chain of trust", 40, GREEN, weight="BOLD")
        m = T("each one checks only the next one", 24, DIM)
        fit(stack(b, n, m, buff=0.75))
        a = VGroup(*[arrow(b[i], b[i + 1], how="right") for i in range(3)])
        ck = VGroup(*[T("check", 17, GREEN).next_to(x, UP, buff=0.35) for x in a])
        self.add(t, b)
        self.L(0, Indicate(b, color=FG, scale_factor=1.03))
        self.L(1, [GrowArrow(a[0]), FadeIn(ck[0])], a[0].animate.set_color(GREEN))
        self.L(2)
        self.L(3, [GrowArrow(a[1]), FadeIn(ck[1])], a[1].animate.set_color(GREEN))
        self.L(4, [GrowArrow(a[2]), FadeIn(ck[2])], a[2].animate.set_color(GREEN))
        self.L(5)
        self.L(6, up(m))
        self.L(7, Write(n, run_time=1.2))
        self.L(8, LaggedStart(*[Indicate(x, color=GREEN) for x in b], lag_ratio=0.6, run_time=3.0))
        self.L(9, [x[0].animate.set_stroke(GREEN) for x in b])


class Tool(Sec):
    SID = "tool"

    def body(self):
        t = title("The tool: a signature")
        f = box("factory", 4.6, 2.2, YELLOW, size=28, sub="private key: signs", subsize=20)
        d = box("device", 4.6, 2.2, BLUE, size=28, sub="public key: only checks", subsize=20)
        r = row(f, d, buff=3.0)
        n = chip("no secret inside the device", GREEN, 26)
        fit(stack(r, n, buff=0.9))
        a = arrow(f, d, how="right")
        l = stack(T("software", 20, FG), T("+ signature", 20, YELLOW), buff=0.08).next_to(a, UP, buff=0.15)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(f))
        self.L(2, up(l))
        self.L(3, FadeIn(d), GrowArrow(a))
        self.L(4, Indicate(d[1][1], color=BLUE))
        self.L(5, up(n))
        self.L(6, d[0].animate.set_stroke(RED), d[0].animate.set_stroke(BLUE))
        self.L(7)


# ---------------------------------------------------------------- the model
class Build(Sec):
    SID = "build"

    def body(self):
        t = title("Our board is a folder")
        ls = tm(cmd("ls flash"), 20, "the flash")
        bl = tm(cmd("head -4 flash/bootloader"), 18, "first lines of the bootloader file")
        k = tm(cmd("cat flash/kernel"), 18, "the kernel file")
        right = stack(bl, k, buff=0.35, aligned_edge=LEFT)
        n = chip("each piece carries what it needs to check the next", GREEN, 22)
        fit(stack(row(ls, right, buff=0.4), n, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(ls))
        self.L(1, Create(h := hl(VGroup(*ls.lines[1:]), RED)))
        self.L(2, FadeOut(h), FadeIn(bl))
        self.L(3, Create(h2 := hl(VGroup(*bl.lines[2:]))))
        self.L(4)
        self.L(5, [FadeOut(h2), FadeIn(k)], Create(h3 := hl(k.lines[2])))
        self.L(6, up(n))
        self.L(7)


class Fuses(Sec):
    SID = "fuses"

    def body(self):
        t = title("Who checks the first piece?")
        rom = box("boot ROM", 3.4, 1.2, GREEN, size=26, sub="needs a key", subsize=17)
        key = box("root public key", 3.4, 1.2, BLUE, size=26, sub="in flash", subsize=17)
        fu = box("fuses", 3.4, 1.2, GREEN, size=26, sub="burned once, in the chip", subsize=17)
        r = row(rom, key, fu, buff=1.2)
        o = tm(cmd("cat fuses"), 18)
        n = T("the hash of the root public key", 24, YELLOW)
        fit(stack(r, o, n, buff=0.7))
        a = arrow(rom, key, how="right")
        b = arrow(fu, key, GREEN, how="right")
        self.add(t)
        self.L(0, FadeIn(rom))
        self.L(1, FadeIn(key), GrowArrow(a))
        self.L(2, key[0].animate.set_stroke(RED))
        self.L(3, FadeIn(fu))
        self.L(4, GrowArrow(b))
        self.L(5)
        self.L(6, FadeIn(o))
        self.L(7, up(n))
        self.L(8)
        self.L(9, Indicate(fu, color=GREEN))


class Boot(Sec):
    SID = "boot"

    def body(self):
        t = title("Power on")
        bd = Board()
        bd.frame.set_stroke(DIM)
        bd.label.become(T("flash", 16, DIM).move_to(bd.label))
        p = boot_panel(0)
        self.add(t, bd.all)
        self.L(0, FadeIn(p))
        self.L(1, bd.check(0), show(p, 1))
        self.L(2, bd.b[1][0].animate.set_stroke(GREEN))
        self.L(3, bd.check(1), show(p, 2))
        self.L(4, bd.check(2), show(p, 3))
        self.L(5, bd.check(3), show(p, 4))
        self.L(6, show(p, 5))
        self.L(7, LaggedStart(*[Indicate(a, color=YELLOW) for a in bd.a], lag_ratio=0.6, run_time=3.0))
        self.L(8, [bd.frame.animate.set_stroke(RED), bd.b[1][0].animate.set_stroke(BLUE)])


# ---------------------------------------------------------------- the attacks
class Attack1(Sec):
    SID = "attack1"

    def body(self):
        t = title("Attack 1: change the filesystem")
        bd, p = Board(), boot_panel(1)
        g = bd.tag(4, "+ spyware")
        self.add(t, bd.all)
        self.L(0, bd.bad(4), up(g))
        self.L(1, FadeIn(p))
        self.L(2, [*[bd.check(i) for i in range(3)], show(p, 1, 4)])
        self.L(3, Indicate(bd.b[3], color=GREEN))
        self.L(4, bd.check(3, False), show(p, 4, 6))
        self.L(5, Create(h := hl(p.lines[4], RED)))
        self.L(6, FadeOut(h))
        self.L(7)
        self.L(8, Indicate(bd.b[3], color=RED))


class Attack2(Sec):
    SID = "attack2"

    def body(self):
        t = title("Attack 2: fix the hash too")
        bd, p = Board(), boot_panel(2)
        g, g2 = bd.tag(4, "+ spyware"), bd.tag(3, "new hash")
        bd.b[4][0].set_stroke(RED)
        self.add(t, bd.all, g)
        self.L(0, bd.bad(3), up(g2))
        self.L(1, bd.check(3), FadeIn(p))
        self.L(2)
        self.L(3, [bd.check(0), bd.check(1), show(p, 1, 3)], [bd.check(2, False), show(p, 3, 5)])
        self.L(4, Create(h := hl(p.lines[3], RED)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h))


class Attack3(Sec):
    SID = "attack3"

    def body(self):
        t = title("Attack 3: bring her own key")
        bd, p = Board(), boot_panel(3)
        g, g2, g3 = bd.tag(4, "+ spyware"), bd.tag(3, "her signature"), bd.tag(2, "her key inside")
        for i in (3, 4):
            bd.b[i][0].set_stroke(RED)
        self.add(t, bd.all, g)
        self.L(0, up(g2))
        self.L(1, Indicate(bd.b[2], color=BLUE))
        self.L(2, bd.bad(2), up(g3))
        self.L(3)
        self.L(4, FadeIn(p))
        self.L(5)
        self.L(6, [bd.check(0), show(p, 1)], [bd.check(1, False), show(p, 2, 4)])
        self.L(7)
        self.L(8, Create(h := hl(p.lines[2], RED)))
        self.L(9, FadeOut(h))


class Attack4(Sec):
    SID = "attack4"

    def body(self):
        t = title("Attack 4: replace everything")
        bd, p = Board(), boot_panel(4)
        g = [bd.tag(4, "+ spyware"), bd.tag(3, "her signature"), bd.tag(2, "her signature"), bd.tag(1, "her key")]
        for i in (2, 3, 4):
            bd.b[i][0].set_stroke(RED)
        self.add(t, bd.all, g[0], g[1])
        self.L(0, up(g[2]), [bd.bad(1), up(g[3])])
        self.L(1, Indicate(bd.frame, color=RED, scale_factor=1.02))
        self.L(2)
        self.L(3, [bd.check(i) for i in (1, 2, 3)])
        self.L(4)
        self.L(5, FadeIn(p), [bd.check(0, False), show(p, 1, 3)])
        self.L(6, Create(h := hl(p.lines[1], RED)))
        self.L(7, Indicate(bd.b[0], color=GREEN))
        self.L(8, FadeOut(h))


class Lesson(Sec):
    SID = "lesson"

    def body(self):
        t = title("The problem climbs")
        bd = Board(y=1.0)
        n = T("root of trust", 38, GREEN, weight="BOLD")
        q = T("Where does the trust begin?", 28, YELLOW)
        stack(n, q, buff=0.5).move_to([0, -1.4, 0])
        a = arrow(n, bd.b[0], GREEN, how="up")
        w = [T(f"attack {k}", 17, RED).next_to(bd.a[4 - k], UP, buff=0.62) for k in (1, 2, 3, 4)]
        n.align_to(bd.b[0], LEFT)
        a = arrow(n, bd.b[0], GREEN, how="up")
        a.put_start_and_end_on([bd.b[0].get_x(), n.get_top()[1] + 0.1, 0], [bd.b[0].get_x(), bd.b[0].get_bottom()[1] - 0.1, 0])
        self.add(t, bd.all)
        self.L(0)
        self.L(1, up(w[0]), up(w[1]))
        self.L(2, up(w[2]), up(w[3]))
        self.L(3)
        self.L(4, Indicate(bd.b[0], color=GREEN))
        self.L(5, up(n), GrowArrow(a))
        self.L(6, Indicate(bd.frame, color=RED, scale_factor=1.02))
        self.L(7, Indicate(n, color=GREEN))
        self.L(8, up(q))


# ---------------------------------------------------------------- real boards
class Real(Sec):
    SID = "real"

    def body(self):
        t = title("On a real board: i.MX")
        a = row(box("our boot ROM", 4.6, 0.95, GREEN, size=23), box("high assurance boot (HAB)", 5.6, 0.95, GREEN, size=23), buff=1.2)
        b = row(box("our fuses", 4.6, 0.95, GREEN, size=23), box("key table hash in fuses", 5.6, 0.95, GREEN, size=23), buff=1.2)
        c = row(box("open", 4.6, 1.1, YELLOW, size=25, sub="bad signature: a report", subsize=18),
                box("closed", 5.6, 1.1, RED, size=25, sub="bad signature: no boot", subsize=18), buff=1.2)
        fit(stack(a, b, c, buff=0.55))
        ar = arrow(c[0], c[1], RED, how="right")
        l = T("fuse", 17, RED).next_to(ar, UP, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(a[0]))
        self.L(1, FadeIn(a[1]))
        self.L(2, FadeIn(b[0]), FadeIn(b[1]))
        self.L(3, FadeIn(c[1]))
        self.L(4, FadeIn(c[0]))
        self.L(5, [GrowArrow(ar), FadeIn(l)])
        self.L(6)
        self.L(7, Indicate(c[1], color=RED))


class Fit(Sec):
    SID = "fit"

    def body(self):
        t = title("U-Boot and the FIT image")
        ub = box("U-Boot", 4.4, 2.3, BLUE, size=28, sub="its own device tree\nholds the public key", subsize=19)
        its = ["images {", "    kernel { ... };", "    fdt    { ... };", "};", "configurations {",
               "    conf-1 { kernel; fdt; signature; };", "};"]
        f = code(its, 21, head="kernel.fit (simplified sketch, hand-written)", language="c")
        n = chip("a package can't vouch for itself", YELLOW, 24)
        m = T("mkimage is not installed here: a sketch, not a run", 18, DIM)
        r = row(ub, f, buff=1.3)
        fit(stack(r, n, m, buff=0.45))
        a = arrow(ub, f, GREEN, how="right")
        self.add(t)
        self.L(0, FadeIn(ub[0]), FadeIn(ub[1][0]))
        self.L(1, FadeIn(f))
        self.L(2, Create(h := hl(VGroup(*f.lines[1:3]))), 0.5, Transform(h, hl(f.lines[5], GREEN)))
        self.L(3, FadeOut(h), [FadeIn(ub[1][1]), GrowArrow(a)])
        self.L(4, up(n))
        self.L(5)
        self.L(6, FadeIn(m))
        self.L(7, Indicate(a, color=GREEN))


class Rollback(Sec):
    SID = "rollback"

    def body(self):
        t = title("Signed does not mean new")
        v = row(box("version 1", 4.0, 0.95, RED, size=24, sub="has a bug, signed", subsize=16),
                box("version 2", 4.0, 0.95, GREEN, size=24, sub="fixed, signed", subsize=16), buff=1.5)
        c = cmd("cp old/kernel") + cmd("sh boot.sh", 6)
        p = tm(c, 19)
        n = chip("minimum version: 2, stored in the hardware", GREEN, 22)
        fit(stack(v, p, n, buff=0.35))
        a = arrow(v[0], v[1], GREEN, how="right")
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(v[0]), GrowArrow(a), FadeIn(v[1]))
        self.L(2, Indicate(v[0], color=RED))
        self.L(3, FadeIn(p), show(p, 1, len(c)))
        self.L(4)
        self.L(5, Create(h := hl(p.lines[len(c) - 1], RED)))
        self.L(6, Transform(h, hl(VGroup(*p.lines[2:len(c) - 1]), GREEN)))
        self.L(7)
        self.L(8, FadeOut(h))
        self.L(9)
        self.L(10, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.8, c, size=24) for s, c in (
            ("check the next stage before running it", BLUE),
            ("carry what the check needs: a key or a hash", PURPLE),
            ("the first link lives in the hardware", GREEN),
            ("signed does not mean new", YELLOW))], buff=0.25)
        n = T("Next: crypto 11, secrets that leak through time", 22, DIM)
        fit(stack(g, n, buff=0.4))
        self.add(t)
        self.L(0)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, Indicate(g[2], color=GREEN))
        self.L(6, up(n))
