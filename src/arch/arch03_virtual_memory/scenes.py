"""arch03 scenes. Terminal text is copied from one run of demo/run.sh (WSL2, Ubuntu 24.04,
kernel 6.18, gcc 13.3, AMD Ryzen 5 5600X), run from a copy in /tmp/arch03 (demo/out.txt).
Tabs are expanded to spaces; long runs of spaces in /proc/self/maps lines are squeezed
(the panel head says so)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, DashedLine, Dot, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Transform, TransformFromCopy,
    VGroup, VMobject, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip,
    code, hl, term, title,
)

ENV = "bash  (WSL2 Ubuntu 24.04, kernel 6.18, gcc 13.3, Ryzen 5 5600X)"
TOP, BOT = 2.7, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2, x=0.0):
    """Scale g to fit between the title and the subtitle zone, centred on x."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([x, top - g.height / 2, 0])
    return g


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def rect(w, h, color=DIM, fill=PANEL, op=1.0, sw=2):
    return Rectangle(width=w, height=h, color=color, fill_color=fill, fill_opacity=op, stroke_width=sw)


def seg(label, w, h, color, size=18, sub=None):
    """A field of a bit bar: rectangle with a centred label."""
    r = rect(w, h, color, PANEL, 1, 3)
    t = VGroup(T(label, size, FG))
    if sub:
        t.add(T(sub, size - 3, DIM))
    t.arrange(DOWN, buff=0.04).move_to(r)
    return VGroup(r, t)


def bar(specs, h=0.7):
    """specs: [(label, width, color[, sub])] laid side by side."""
    return VGroup(*[seg(s[0], s[1], h, s[2], sub=(s[3] if len(s) > 3 else None)) for s in specs]).arrange(RIGHT, buff=0)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  03", 20, BLUE, weight="BOLD")
        big = T("Virtual memory", 56, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 2.2)
        bar_ = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.25)
        va = chip("virtual address", BLUE, 22)
        tr = box("translate", 2.6, 0.9, YELLOW, size=22, sub="page tables + TLB")
        pa = chip("physical address", GREEN, 22)
        row = VGroup(va, tr, pa).arrange(RIGHT, buff=1.1).next_to(bar_, DOWN, buff=0.45)
        a1, a2 = arrow(va, tr), arrow(tr, pa)
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "page tables", "the TLB", "page faults", "huge pages")]).arrange(RIGHT, buff=0.25)
        topics.next_to(row, DOWN, buff=0.4)
        q = chip("ps shows VSZ and RSS: what are they?", YELLOW, 22).next_to(topics, DOWN, buff=0.3)
        env = T("measured in WSL2  ·  Ryzen 5 5600X  ·  Ubuntu 24.04  ·  gcc 13.3  ·  all output is real", 19, GREEN)
        env.next_to(q, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], GrowFromEdge(bar_, LEFT),
               FadeIn(va), GrowArrow(a1), FadeIn(tr), GrowArrow(a2), FadeIn(pa))
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.6))
        self.L(2, FadeIn(q, shift=UP * 0.2))
        self.L(3, FadeIn(env, shift=UP * 0.2), Indicate(tr, color=YELLOW))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Every address is virtual")
        pA = box("process A", 3.0, 1.0, BLUE, size=22, sub="address 0x5000 holds 7").move_to([-4.9, 1.3, 0])
        pB = box("process B", 3.0, 1.0, PURPLE, size=22, sub="address 0x5000 holds 42").move_to([-4.9, -1.0, 0])
        tA = box("page table A", 2.7, 1.0, BLUE, size=20, sub="0x5000 -> frame 1").move_to([-0.9, 1.3, 0])
        tB = box("page table B", 2.7, 1.0, PURPLE, size=20, sub="0x5000 -> frame 4").move_to([-0.9, -1.0, 0])
        ram = VGroup(*[rect(2.2, 0.5, DIM) for _ in range(6)]).arrange(DOWN, buff=0).move_to([4.2, 0.15, 0])
        rlab = T("physical RAM", 20, DIM).next_to(ram, UP, buff=0.12)
        fl = VGroup(*[T(f"frame {i}", 15, DIM).move_to(ram[i]).align_to(ram[i], LEFT).shift(RIGHT * 0.1) for i in range(6)])
        v7 = T("7", 20, BLUE).move_to(ram[1]).shift(RIGHT * 0.6)
        v42 = T("42", 20, PURPLE).move_to(ram[4]).shift(RIGHT * 0.6)
        aA, aB = arrow(pA, tA), arrow(pB, tB)
        mA = Arrow(tA.get_right(), ram[1].get_left(), buff=0.1, color=BLUE, stroke_width=4)
        mB = Arrow(tB.get_right(), ram[4].get_left(), buff=0.1, color=PURPLE, stroke_width=4)
        perms = VGroup(chip("code: read + execute", GREEN, 18), chip("data: read + write, no execute", GREEN, 18),
                       chip("kernel: no user access", RED, 18)).arrange(RIGHT, buff=0.25).set_y(-2.15)
        lazy = T("0x6000 -> nothing yet", 18, YELLOW).next_to(tA, DOWN, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(pA), FadeIn(pB))
        self.L(1, [GrowArrow(aA), GrowArrow(aB)], [FadeIn(tA), FadeIn(tB)],
               [FadeIn(ram), FadeIn(rlab), FadeIn(fl)], [GrowArrow(mA), GrowArrow(mB), FadeIn(v7), FadeIn(v42)])
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in perms], lag_ratio=0.3, run_time=1.5))
        self.L(3, FadeIn(lazy, shift=DOWN * 0.1), Indicate(lazy, color=YELLOW))


# ---------------------------------------------------------------- pages
class Pages(Sec):
    SID = "pages"

    def body(self):
        t = title("Pages and frames")
        vp = VGroup(*[VGroup(rect(1.3, 0.65, BLUE), T(f"page {i}", 17)) for i in range(8)])
        for c in vp:
            c[1].move_to(c[0])
        vp.arrange(RIGHT, buff=0.12).move_to([0, 1.2, 0])
        vlab = T("virtual pages of one process, 4 KiB each", 20, BLUE).next_to(vp, UP, buff=0.15).align_to(vp, LEFT)
        tm = term(["$ getconf PAGESIZE", "4096"], 18, head="bash (WSL2)")
        tm.scale(0.8).move_to([4.6, 2.35, 0])
        fr = VGroup(*[VGroup(rect(1.3, 0.65, GREEN), T(f"frame {i}", 17)) for i in range(8)])
        for c in fr:
            c[1].move_to(c[0])
        fr.arrange(RIGHT, buff=0.12).move_to([0, -1.0, 0])
        flab = T("physical frames in RAM: frame number = physical address / 4096", 19, GREEN).next_to(fr, DOWN, buff=0.15)
        m = {0: 5, 1: 2, 3: 7, 4: 0, 6: 3}
        maps = VGroup(*[Arrow(vp[a].get_bottom(), fr[b].get_top(), buff=0.06, color=DIM, stroke_width=3,
                              max_tip_length_to_length_ratio=0.08) for a, b in m.items()])
        addr = VGroup(bar([("page number", 3.4, BLUE), ("offset: low 12 bits", 3.4, YELLOW)], 0.5),
                      T("->", 24, DIM),
                      bar([("frame number", 3.4, GREEN), ("same offset", 3.4, YELLOW)], 0.5)).arrange(RIGHT, buff=0.25)
        addr.scale_to_fit_width(12.4).set_y(-2.2)
        unm = VGroup(*[T("not mapped", 15, RED).next_to(vp[i], DOWN, buff=0.12) for i in (2, 5, 7)])
        self.add(t)
        self.L(0, FadeIn(vp), FadeIn(vlab), FadeIn(tm))
        self.L(1, FadeIn(fr), FadeIn(flab))
        self.L(2, LaggedStart(*[GrowArrow(a) for a in maps], lag_ratio=0.2, run_time=1.5), FadeIn(addr, shift=UP * 0.2))
        self.L(3, FadeIn(unm), Indicate(maps[0], color=YELLOW), Indicate(maps[3], color=YELLOW))


# ---------------------------------------------------------------- address48
CPUINFO = ["$ grep -m1 'address sizes' /proc/cpuinfo",
           "address sizes   : 48 bits physical, 48 bits virtual"]


class Address48(Sec):
    SID = "address48"

    def body(self):
        t = title("48 of 64 bits")
        tm = term(CPUINFO, 20, head="bash (WSL2)   # tab expanded")
        fit(tm, top=2.75, bottom=1.3, w=7.6, x=-3.1)
        b = bar([("63 .. 48", 1.6, PURPLE), ("47 .. 0: translated", 4.8, GREEN)], 0.75).move_to([-3.4, 0.55, 0])
        lab = T("a 64-bit pointer", 18, DIM).next_to(b, UP, buff=0.1).align_to(b, LEFT)
        cp = T("all 16 must equal bit 47", 18, PURPLE).next_to(b[0], DOWN, buff=0.15).align_to(b, LEFT)
        bad = T("anything else: general protection fault", 18, RED).next_to(cp, DOWN, buff=0.12).align_to(b, LEFT)
        k = box("kernel half", 4.0, 0.95, RED, size=20, sub="from ffff 8000 0000 0000").move_to([3.9, 1.85, 0])
        hole = Rectangle(width=4.0, height=1.5, color=DIM, stroke_width=2, fill_color=DIM, fill_opacity=0.12)
        hole.next_to(k, DOWN, buff=0)
        hl_ = VGroup(T("non-canonical hole", 20, DIM), T("no pointer may live here", 16, DIM)).arrange(DOWN, buff=0.08).move_to(hole)
        u = box("user space: 128 TiB", 4.0, 0.95, GREEN, size=20, sub="0 .. 7fff ffff ffff").next_to(hole, DOWN, buff=0)
        five = chip("5-level paging: 57 bits (not this CPU)", DIM, 18).move_to([-3.4, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(tm), FadeIn(lab), FadeIn(b))
        self.L(1, Indicate(b[0], color=PURPLE), FadeIn(cp), FadeIn(bad))
        self.L(2, FadeIn(u, shift=UP * 0.2), FadeIn(hole), FadeIn(hl_), FadeIn(k, shift=DOWN * 0.2))
        self.L(3, FadeIn(five, shift=UP * 0.2))


# ---------------------------------------------------------------- split
FIELD_COLORS = [PURPLE, BLUE, YELLOW, GREEN, RED]


class Split(Sec):
    SID = "split"

    def body(self):
        t = title("Four levels of 9 bits")
        flat = chip("one flat table: 2^36 entries, ~69 billion per process", RED, 22).set_y(2.2)
        specs = [("47..39", 2.25), ("38..30", 2.25), ("29..21", 2.25), ("20..12", 2.25), ("11..0  offset", 3.0)]
        f = VGroup(*[seg(n, w, 0.75, c, size=19) for (n, w), c in zip(specs, FIELD_COLORS)]).arrange(RIGHT, buff=0)
        f.move_to([0, 0.95, 0])
        nine = VGroup(*[T("9 bits", 17, c).next_to(f[i], UP, buff=0.08) for i, c in enumerate(FIELD_COLORS[:4])])
        twelve = T("12 bits", 17, RED).next_to(f[4], UP, buff=0.08)
        names = ["PML4\nPGD", "PDPT\nPUD", "PD\nPMD", "PT\nPTE", "byte in\nthe page"]
        nm = VGroup(*[T(n, 18, c).next_to(f[i], DOWN, buff=0.15) for i, (n, c) in enumerate(zip(names, FIELD_COLORS))])
        key = T("Intel name / Linux name", 16, DIM).next_to(nm, DOWN, buff=0.1).align_to(f, LEFT)
        tab = VGroup(*[rect(2.2, 0.16, DIM) for _ in range(8)]).arrange(DOWN, buff=0)
        dots = T("...", 18, DIM).next_to(tab, DOWN, buff=0.02)
        tg = VGroup(tab, dots).move_to([-3.2, -1.75, 0])
        tl = VGroup(T("one table = one 4 KiB page", 20, FG), T("512 entries x 8 bytes", 20, DIM),
                    T("2^9 = 512, so 9 bits pick an entry", 20, YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        tl.next_to(tg, RIGHT, buff=0.5)
        self.add(t)
        self.L(0, FadeIn(flat, shift=DOWN * 0.2))
        self.L(1, FadeOut(flat), FadeIn(f[4]), FadeIn(twelve), FadeIn(nm[4]))
        self.L(2, LaggedStart(*[FadeIn(f[i], shift=DOWN * 0.15) for i in range(4)], lag_ratio=0.25, run_time=1.4), FadeIn(nine))
        self.L(3, LaggedStart(*[FadeIn(nm[i]) for i in range(4)], lag_ratio=0.25, run_time=1.4), FadeIn(key))
        self.L(4, FadeIn(tg), LaggedStart(*[FadeIn(x) for x in tl], lag_ratio=0.4, run_time=1.6))


# ---------------------------------------------------------------- walk
HEAP = 0x56CFB8F9D2A0
IDX = [(HEAP >> s) & 511 for s in (39, 30, 21, 12)] + [HEAP & 4095]   # 173 318 455 413 672


class Walk(Sec):
    SID = "walk"

    def body(self):
        t = title("A page walk, step by step")
        hx = T("heap pointer from the demo: 0x56cfb8f9d2a0", 20, FG).move_to([0, 2.6, 0])
        bits = format(HEAP, "048b")
        cw = 0.25
        cells = VGroup()
        for k, ch in enumerate(bits):
            fi = min(k // 9, 4) if k < 36 else 4
            c = FIELD_COLORS[fi]
            r = rect(cw, 0.38, c, PANEL, 1, 1.5)
            cells.add(VGroup(r, T(ch, 15, FG, mono=True).move_to(r)))
        cells.arrange(RIGHT, buff=0).move_to([0, 2.05, 0])
        groups = [cells[0:9], cells[9:18], cells[18:27], cells[27:36], cells[36:48]]
        vals = VGroup(*[T(str(v), 22, FIELD_COLORS[i], weight="BOLD").next_to(VGroup(*groups[i]), DOWN, buff=0.1)
                        for i, v in enumerate(IDX)])
        # CR3 and the four tables
        cr3 = box("CR3", 1.05, 0.7, FG, size=20).move_to([-6.3, -0.35, 0])
        tx = [-4.3, -1.9, 0.5, 2.9]
        tnames = ["PML4", "PDPT", "PD", "PT"]
        tabs, stripes, elabs, tl = [], [], [], []
        for i, x in enumerate(tx):
            r = rect(1.55, 2.2, FIELD_COLORS[i], PANEL, 1, 3).move_to([x, -0.45, 0])
            lines = VGroup(*[Line(r.get_left() + RIGHT * 0.05 + UP * (1.1 - 0.275 * j), r.get_right() + LEFT * 0.05 + UP * (1.1 - 0.275 * j),
                                  color=DIM, stroke_width=0.8, stroke_opacity=0.4).shift(DOWN * 0.45) for j in range(1, 8)])
            tabs.append(VGroup(r, lines))
            tl.append(T(tnames[i], 19, FIELD_COLORS[i]).next_to(r, UP, buff=0.1))
            y = r.get_top()[1] - 0.12 - (IDX[i] / 512) * 1.96
            s = Rectangle(width=1.45, height=0.3, stroke_width=2, color=FIELD_COLORS[i], fill_color=FIELD_COLORS[i], fill_opacity=0.3).move_to([x, y, 0])
            stripes.append(s)
            elabs.append(T(f"[{IDX[i]}]", 19, FG, weight="BOLD").move_to(s))
        page = rect(1.45, 2.2, RED, PANEL, 1, 3).move_to([5.45, -0.45, 0])
        plab = T("4 KiB page", 19, RED).next_to(page, UP, buff=0.1)
        oy = page.get_top()[1] - 0.12 - (IDX[4] / 4096) * 1.96
        ostr = Rectangle(width=1.35, height=0.3, stroke_width=2, color=RED, fill_color=RED, fill_opacity=0.3).move_to([5.45, oy - 0.05, 0])
        olab = T("+672", 19, FG, weight="BOLD").move_to(ostr)

        def link(a, b_):
            return Arrow(a.get_right(), b_.get_left() + UP * 0.6, buff=0.05, color=DIM, stroke_width=3,
                         max_tip_length_to_length_ratio=0.15)
        a0 = Arrow(cr3.get_right(), tabs[0][0].get_left() + UP * 0.9, buff=0.05, color=FG, stroke_width=3,
                   max_tip_length_to_length_ratio=0.15)
        links = [link(stripes[0], tabs[1][0]), link(stripes[1], tabs[2][0]), link(stripes[2], tabs[3][0]), link(stripes[3], page)]
        loads = chip("4 dependent memory loads before the real one", YELLOW, 20).set_y(-2.15)
        self.add(t)
        self.L(0, FadeIn(hx), LaggedStart(*[FadeIn(c) for c in cells], lag_ratio=0.02, run_time=1.5))
        self.L(1, FadeIn(cr3), FadeIn(tabs[0]), FadeIn(tl[0]), GrowArrow(a0))
        self.L(2, Indicate(VGroup(*groups[0]), color=PURPLE), FadeIn(vals[0]),
               [FadeIn(stripes[0]), TransformFromCopy(vals[0], elabs[0])],
               [FadeIn(tabs[1]), FadeIn(tl[1]), GrowArrow(links[0])])
        self.L(3, FadeIn(vals[1]), [FadeIn(stripes[1]), TransformFromCopy(vals[1], elabs[1])],
               [FadeIn(tabs[2]), FadeIn(tl[2]), GrowArrow(links[1])],
               FadeIn(vals[2]), [FadeIn(stripes[2]), TransformFromCopy(vals[2], elabs[2])],
               [FadeIn(tabs[3]), FadeIn(tl[3]), GrowArrow(links[2])])
        self.L(4, FadeIn(vals[3]), [FadeIn(stripes[3]), TransformFromCopy(vals[3], elabs[3])],
               [FadeIn(page), FadeIn(plab), GrowArrow(links[3])])
        self.L(5, FadeIn(vals[4]), [FadeIn(ostr), TransformFromCopy(vals[4], olab)], FadeIn(loads, shift=UP * 0.2))


# ---------------------------------------------------------------- pte
class Pte(Sec):
    SID = "pte"

    def body(self):
        t = title("A page table entry: 64 bits")
        b = bar([("63", 1.2, RED, "NX"), ("62..52", 1.7, DIM, "other"), ("51..12", 5.6, GREEN, "physical frame number"),
                 ("11..0", 3.7, YELLOW, "flags")], 0.95).move_to([0, 1.75, 0])
        flags = [("6", "D"), ("5", "A"), ("4", ""), ("3", ""), ("2", "U/S"), ("1", "R/W"), ("0", "P")]
        fz = VGroup(*[seg(n, 1.05, 0.85, YELLOW, size=19, sub=s or " ") for n, s in flags]).arrange(RIGHT, buff=0)
        fz.move_to([1.9, 0.05, 0])
        l1 = Line(b[3][0].get_corner(DOWN + LEFT), fz.get_corner(UP + LEFT), color=DIM, stroke_width=1.5)
        l2 = Line(b[3][0].get_corner(DOWN + RIGHT), fz.get_corner(UP + RIGHT), color=DIM, stroke_width=1.5)
        descs = [
            "the same shape at every level: next table, or the page itself",
            "P = 0: not present. Any access raises a page fault",
            "R/W = 0: read only.   U/S = 0: kernel only",
            "A: set by the CPU on use.   D: set by the CPU on a write",
            "NX = 1: no execute (data, heap, stack)",
        ]
        cols = [GREEN, YELLOW, YELLOW, YELLOW, RED]
        dl = [T(s, 22, c).move_to([0, -1.5, 0]) for s, c in zip(descs, cols)]
        self.add(t)
        self.L(0, FadeIn(b), Indicate(b[2], color=GREEN), FadeIn(dl[0]))
        h = hl(fz[6], RED, buff=0.03)
        self.L(1, [Create(l1), Create(l2), FadeIn(fz)], [Create(h), FadeOut(dl[0]), FadeIn(dl[1])])
        self.L(2, Transform(h, hl(fz[4:6], RED, buff=0.03)), FadeOut(dl[1]), FadeIn(dl[2]))
        self.L(3, Transform(h, hl(fz[0:2], RED, buff=0.03)), FadeOut(dl[2]), FadeIn(dl[3]))
        self.L(4, Transform(h, hl(b[0], RED, buff=0.03)), FadeOut(dl[3]), FadeIn(dl[4]))


# ---------------------------------------------------------------- vaddr_run
DECODE = ["uintptr_t va = (uintptr_t)p;",
          "pml4 = (va >> 39) & 511;   pdpt = (va >> 30) & 511;",
          "pd   = (va >> 21) & 511;   pt   = (va >> 12) & 511;",
          "off  = va & 4095;"]
VADDR = ["$ ./vaddr",
         "code    56cfad9be160  pml4 173  pdpt 318  pd 364  pt 446  off  352",
         "global  56cfad9c1010  pml4 173  pdpt 318  pd 364  pt 449  off   16",
         "heap    56cfb8f9d2a0  pml4 173  pdpt 318  pd 455  pt 413  off  672",
         "libc    783ade460100  pml4 240  pdpt 235  pd 242  pt  96  off  256",
         "stack   7ffe4007545c  pml4 255  pdpt 505  pd   0  pt 117  off 1116"]


class VaddrRun(Sec):
    SID = "vaddr_run"

    def body(self):
        t = title("Real addresses, decoded")
        cd = code(DECODE, 20, head="demo/vaddr.c (decode, simplified)")
        tm = term(VADDR, 20, head=ENV)
        g = VGroup(cd, tm).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        fit(g, top=2.75, bottom=-1.55)
        h = VGroup(hl(tm.lines[1], GREEN, buff=0.02), hl(tm.lines[2], GREEN, buff=0.02))
        aslr = chip("ASLR: every run gets new addresses", YELLOW, 20).set_y(-2.1)
        same = T("same PML4, PDPT and PD entries: one page table", 20, GREEN).set_y(-2.1)
        heapt = T("same page directory, different page table", 20, BLUE).set_y(-2.1)
        top_ = T("libc: PML4 240   ·   stack: PML4 255, the top of the user half", 20, PURPLE).set_y(-2.1)
        self.add(t)
        self.L(0, FadeIn(cd), FadeIn(tm))
        self.L(1, Create(h), FadeIn(same))
        h2 = hl(tm.lines[3], BLUE, buff=0.02)
        self.L(2, Transform(h, h2), FadeOut(same), FadeIn(heapt))
        h3 = VGroup(hl(tm.lines[4], PURPLE, buff=0.02), hl(tm.lines[5], PURPLE, buff=0.02))
        self.L(3, Transform(h, h3), FadeOut(heapt), FadeIn(top_))
        self.L(4, FadeOut(h), FadeOut(top_), FadeIn(aslr, shift=UP * 0.2))


# ---------------------------------------------------------------- maps
MAPS = ["$ ./vaddr   # its /proc/self/maps, filtered",
        "56cfad9bd000-56cfad9be000 r--p 00000000 08:30 37172 /tmp/arch03/vaddr",
        "56cfad9be000-56cfad9bf000 r-xp 00001000 08:30 37172 /tmp/arch03/vaddr",
        "56cfad9bf000-56cfad9c0000 r--p 00002000 08:30 37172 /tmp/arch03/vaddr",
        "56cfad9c0000-56cfad9c1000 r--p 00002000 08:30 37172 /tmp/arch03/vaddr",
        "56cfad9c1000-56cfad9c2000 rw-p 00003000 08:30 37172 /tmp/arch03/vaddr",
        "56cfb8f9d000-56cfb8fbe000 rw-p 00000000 00:00 0 [heap]",
        "783ade428000-783ade5b1000 r-xp 00028000 08:30 235039 /usr/lib/x86_64-linux-gnu/libc.so.6",
        "783ade7ab000-783ade7ad000 r-xp 00000000 00:00 0 [vdso]",
        "7ffe40056000-7ffe40078000 rw-p 00000000 00:00 0 [stack]"]


class Maps(Sec):
    SID = "maps"

    def body(self):
        t = title("/proc/self/maps")
        tm = term(MAPS, 18, head=ENV + "  # spaces squeezed")
        fit(tm, top=2.25, bottom=-1.3)
        ln = tm.lines[1]
        cw = ln.width / (len(MAPS[1]) - 0.4)
        x0 = ln.get_left()[0]
        cols = [("address range", 0, 25, BLUE), ("perms", 26, 30, GREEN), ("offset", 31, 39, YELLOW),
                ("dev", 40, 45, PURPLE), ("inode", 46, 51, PURPLE), ("path", 52, 69, FG)]
        labs = VGroup()
        ytop = tm.get_top()[1] + 0.2
        for name, a, b, c in cols:
            labs.add(T(name, 17, c).move_to([x0 + (a + b) / 2 * cw, ytop, 0]))
        legend = ["headers", "code r-x", "rodata", "relro", "data rw-"]
        lc = [DIM, GREEN, BLUE, PURPLE, YELLOW]
        boxes = VGroup(*[hl(tm.lines[1 + i], lc[i], buff=0.02) for i in range(5)])
        leg = VGroup(*[T(s, 18, c) for s, c in zip(legend, lc)]).arrange(RIGHT, buff=0.45).set_y(-1.75)
        anon = VGroup(*[hl(tm.lines[i], RED, buff=0.02) for i in (6, 8, 9)])
        anl = T("[heap]  [vdso]  [stack]: no file behind them", 19, RED).set_y(-1.75)
        vma = chip("the kernel's list of mappings: checked on every page fault", YELLOW, 20).set_y(-2.2)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, LaggedStart(*[FadeIn(l, shift=DOWN * 0.1) for l in labs], lag_ratio=0.2, run_time=1.4))
        self.L(2, Create(boxes), FadeIn(leg))
        self.L(3, FadeOut(boxes), FadeOut(leg), Create(anon), FadeIn(anl))
        self.L(4, FadeOut(anon), FadeOut(anl), FadeIn(vma, shift=UP * 0.2))


# ---------------------------------------------------------------- tlb
class Tlb(Sec):
    SID = "tlb"

    def body(self):
        t = title("The TLB: a cache of translations")
        warn = chip("4 extra loads on every access? too slow", RED, 22).set_y(2.3)
        va = chip("virtual page", BLUE, 20).move_to([-5.4, 1.0, 0])
        rows = [("VPN", "frame", "flags"), ("56cfb8f9d", "frame A", "rw-"), ("56cfad9be", "frame B", "r-x"),
                ("7ffe40075", "frame C", "rw-"), ("...", "", "")]
        tab = VGroup()
        for r in rows:
            row = VGroup(*[VGroup(rect(w, 0.42, YELLOW, PANEL, 1, 1.5), T(s, 16, FG, mono=True)) for s, w in zip(r, (1.9, 1.4, 0.9))])
            for c in row:
                c[1].move_to(c[0])
            tab.add(row.arrange(RIGHT, buff=0))
        tab.arrange(DOWN, buff=0).move_to([-0.6, 1.0, 0])
        tlab = T("TLB (illustration)", 18, YELLOW).next_to(tab, UP, buff=0.1)
        pa = chip("frame", GREEN, 20).move_to([4.6, 1.0, 0])
        a1 = Arrow(va.get_right(), tab.get_left(), buff=0.1, color=DIM, stroke_width=3)
        a2 = Arrow(tab.get_right(), pa.get_left(), buff=0.1, color=GREEN, stroke_width=3)
        hit = T("hit: nearly free", 20, GREEN).next_to(a2, UP, buff=0.1)
        walker = box("page walker", 4.0, 0.75, RED, size=20, sub="reads 4 levels, often from cache").move_to([-0.6, -1.25, 0])
        a3 = Arrow(tab.get_bottom(), walker.get_top(), buff=0.1, color=RED, stroke_width=3)
        miss = T("miss", 20, RED).next_to(a3, RIGHT, buff=0.1)
        sizes = VGroup(chip("L1 DTLB: 64 entries", BLUE, 18), chip("L2 DTLB: 2048 entries", PURPLE, 18),
                       chip("2048 x 4 KiB = 8 MiB reach", YELLOW, 18)).arrange(RIGHT, buff=0.25).set_y(-2.2)
        pcid = chip("new CR3 on a context switch; PCID tags keep entries", DIM, 18).set_y(-2.2)
        self.add(t)
        self.L(0, FadeIn(warn, shift=DOWN * 0.2))
        self.L(1, FadeOut(warn), FadeIn(va), FadeIn(tab), FadeIn(tlab), GrowArrow(a1))
        dot = Dot(va.get_right(), color=GREEN, radius=0.09)
        self.L(2, [GrowArrow(a2), FadeIn(pa), FadeIn(hit)], FadeIn(dot), dot.animate.move_to(pa.get_left()),
               [FadeOut(dot), GrowArrow(a3), FadeIn(miss), FadeIn(walker)])
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in sizes], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeOut(sizes), FadeIn(pcid, shift=UP * 0.2))


# ---------------------------------------------------------------- fault
class Fault(Sec):
    SID = "fault"

    def body(self):
        t = title("The page fault")
        A = box("load / store", 2.6, 0.9, BLUE, size=20).move_to([-5.0, 1.9, 0])
        B = box("entry not present", 3.0, 0.9, YELLOW, size=20, sub="or not allowed").move_to([-1.0, 1.9, 0])
        C = box("page fault: exception 14", 3.6, 0.9, RED, size=20, sub="CR2 = the address").move_to([3.9, 1.9, 0])
        D = box("kernel: which mapping", 3.6, 0.9, PURPLE, size=20, sub="covers CR2? allowed?").move_to([3.9, 0.3, 0])
        E = box("SIGSEGV", 3.0, 0.9, RED, size=22, sub="no mapping, bad access").move_to([4.5, -1.35, 0])
        F = box("get a frame, fill it", 3.4, 0.9, GREEN, size=20, sub="write the entry, return").move_to([-0.3, -1.35, 0])
        G = box("retry the instruction", 3.0, 0.9, GREEN, size=20).move_to([-5.0, -1.35, 0])
        ab, bc, cd = arrow(A, B), arrow(B, C), arrow(C, D, how="down")
        de = Arrow(D.get_bottom(), E.get_top(), buff=0.1, color=RED, stroke_width=4)
        df = Arrow(D.get_left(), F.get_top(), buff=0.1, color=GREEN, stroke_width=4)
        fg = arrow(F, G)
        ga = arrow(G, A, how="up")
        flow = VGroup(A, B, C, D, E, F, G, ab, bc, cd, de, df, fg, ga)

        def card(head, sub, c, x):
            r = rect(5.6, 2.0, c, PANEL, 1, 3).move_to([x, 0.3, 0])
            tx = VGroup(T(head, 28, c, weight="BOLD"), *[T(s, 21, FG) for s in sub.split("\n")])
            tx.arrange(DOWN, buff=0.14).move_to(r)
            return VGroup(r, tx)
        mn = card("minor fault", "no I/O: a fresh zeroed page,\nor a file page already in RAM", GREEN, -3.2)
        mj = card("major fault", "I/O first: read from disk\nor from swap", RED, 3.2)
        ru = T("both counted by getrusage: ru_minflt, ru_majflt", 20, DIM).set_y(-1.4)
        self.add(t)
        self.L(0, FadeIn(A), GrowArrow(ab), FadeIn(B), GrowArrow(bc), FadeIn(C))
        self.L(1, Indicate(C, color=RED))
        self.L(2, GrowArrow(cd), FadeIn(D), [GrowArrow(de), FadeIn(E)])
        self.L(3, [GrowArrow(df), FadeIn(F)], [GrowArrow(fg), FadeIn(G)], GrowArrow(ga))
        self.L(4, FadeOut(flow), FadeIn(mn, shift=UP * 0.2))
        self.L(5, FadeIn(mj, shift=UP * 0.2), FadeIn(ru))


# ---------------------------------------------------------------- touch_code
TOUCH = ["char *raw = mmap(NULL, len + (2ul << 20), PROT_READ | PROT_WRITE,",
         "                 MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);    /* 256 MiB */",
         "report(\"mmap 256 MiB\");",
         "for (size_t i = 0; i < len; i += 4096) sum += p[i];   /* read */",
         "report(\"read every page\");",
         "for (size_t i = 0; i < len; i += 4096) p[i] = 1;      /* write */",
         "report(\"write every page\");",
         "for (size_t i = 0; i < len; i += 4096) p[i] = 2;      /* again */",
         "report(\"write again\");",
         "madvise(p, len, MADV_DONTNEED);",
         "report(\"MADV_DONTNEED\");",
         "/* report(): VmSize and VmRSS from /proc/self/status,",
         "   new faults from getrusage(RUSAGE_SELF).ru_minflt */"]


class TouchCode(Sec):
    SID = "touch_code"

    def body(self):
        t = title("Demo 2: touching pages")
        cd = code(TOUCH, 19, head="demo/touch.c (excerpt, simplified)")
        fit(cd, top=2.75, bottom=-2.45)
        h = hl(VGroup(cd.lines[0], cd.lines[1]), buff=0.02)
        self.add(t)
        self.L(0, FadeIn(cd), Create(h))
        self.L(1, Transform(h, hl(VGroup(*cd.lines[3:11]), buff=0.02)))
        self.L(2, Transform(h, hl(VGroup(cd.lines[11], cd.lines[12]), buff=0.02)))


# ---------------------------------------------------------------- touch_run
TOUCH_OUT = ["$ ./touch",
             "start                  VSZ    2696 KiB  RSS   1352 KiB  minflt     +0",
             "mmap 256 MiB           VSZ  266888 KiB  RSS   1608 KiB  minflt     +0",
             "read every page        VSZ  266888 KiB  RSS   1608 KiB  minflt +65536",
             "write every page       VSZ  266888 KiB  RSS 263816 KiB  minflt +65538",
             "write again            VSZ  266888 KiB  RSS 263816 KiB  minflt     +0",
             "MADV_DONTNEED          VSZ  266888 KiB  RSS   1672 KiB  minflt     +0",
             "first write pass 140.5 ms, second pass 0.70 ms"]


class TouchRun(Sec):
    SID = "touch_run"

    def body(self):
        t = title("VSZ grows at mmap, RSS at the first write")
        tm = term(TOUCH_OUT, 19, head=ENV)
        fit(tm, top=2.75, bottom=-0.6)
        reveal(tm, 1)
        sc = 10.0 / 266888

        def mk(kb, color):
            return Rectangle(width=max(0.04, kb * sc), height=0.32, stroke_width=0, fill_color=color, fill_opacity=1)
        vl = T("VSZ", 20, BLUE).move_to([-6.3, -1.05, 0])
        rl = T("RSS", 20, GREEN).move_to([-6.3, -1.55, 0])
        vb = mk(2696, BLUE)
        rb = mk(1352, GREEN)
        vb.next_to(vl, RIGHT, buff=0.3)
        rb.next_to(rl, RIGHT, buff=0.3)

        def grow(b_, kb, ref):
            n = mk(kb, b_.get_fill_color())
            n.next_to(ref, RIGHT, buff=0.3)
            return Transform(b_, n)
        note = chip("mmap only made a mapping: no frame, no page table entry", YELLOW, 18).set_y(-2.2)
        zero = chip("reads map the shared zero page: RSS stays flat", PURPLE, 18).set_y(-2.2)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 3), FadeIn(vl), FadeIn(rl), FadeIn(vb), FadeIn(rb), grow(vb, 266888, vl))
        self.L(1, FadeIn(note, shift=UP * 0.2))
        h = hl(tm.lines[3], buff=0.02)
        self.L(2, show(tm, 3, 4), Create(h))
        self.L(3, FadeOut(note), FadeIn(zero, shift=UP * 0.2))
        self.L(4, show(tm, 4, 5), Transform(h, hl(tm.lines[4], GREEN, buff=0.02)), grow(rb, 263816, rl), FadeOut(zero))
        self.L(5, show(tm, 5, 6), show(tm, 7, 8), Transform(h, VGroup(hl(tm.lines[5], buff=0.02), hl(tm.lines[7], buff=0.02))))
        self.L(6, show(tm, 6, 7), Transform(h, hl(tm.lines[6], RED, buff=0.02)), grow(rb, 1672, rl))


# ---------------------------------------------------------------- vsz_rss
TIME_OUT = ["$ /usr/bin/time -v ./touch 2>&1 | grep -E 'Maximum resident|page faults'",
            "  Maximum resident set size (kbytes): 263648",
            "  Major (requiring I/O) page faults: 0",
            "  Minor (reclaiming a frame) page faults: 131147"]


class VszRss(Sec):
    SID = "vsz_rss"

    def body(self):
        t = title("VSZ and RSS")
        v = box("VSZ: virtual size", 6.0, 1.15, BLUE, size=24, sub="all mappings, touched or not").move_to([-3.25, 2.05, 0])
        r = box("RSS: resident set size", 6.0, 1.15, GREEN, size=24, sub="pages in physical RAM right now").move_to([3.25, 2.05, 0])
        cheap = chip("gigabytes of VSZ, megabytes of RSS: normal", YELLOW, 20).set_y(0.9)
        tm = term(TIME_OUT, 19, head=ENV + "  # tabs expanded")
        fit(tm, top=0.6, bottom=-1.45)
        h = hl(VGroup(*tm.lines[1:4]), buff=0.02)
        p1 = box("process 1", 2.0, 0.6, BLUE, size=18).move_to([-4.4, -2.05, 0])
        p2 = box("process 2", 2.0, 0.6, BLUE, size=18).move_to([4.4, -2.05, 0])
        lib = box("libc pages: counted in both RSS", 4.4, 0.6, PURPLE, size=18).move_to([0, -2.05, 0])
        l1 = arrow(p1, lib)
        l2 = arrow(p2, lib)
        self.add(t)
        self.L(0, FadeIn(v), FadeIn(r, shift=LEFT * 0.2))
        self.L(1, FadeIn(cheap, shift=UP * 0.2))
        self.L(2, FadeOut(cheap), FadeIn(tm))
        self.L(3, Create(h))
        self.L(4, FadeIn(p1), FadeIn(p2), FadeIn(lib), [GrowArrow(l1), GrowArrow(l2)])


# ---------------------------------------------------------------- pagemap
PM_OUT = ["$ ./pagemap",
          "page 0  7eb7bce04000  present 1  pfn 0",
          "page 1  7eb7bce05000  present 0  pfn 0",
          "page 2  7eb7bce06000  present 1  pfn 0",
          "page 3  7eb7bce07000  present 0  pfn 0"]


class Pagemap(Sec):
    SID = "pagemap"

    def body(self):
        t = title("/proc/self/pagemap: one entry per page")
        b = bar([("63", 1.3, GREEN, "present"), ("62", 1.3, DIM, "swapped"), ("61", 1.3, DIM, "file/shared"),
                 ("60..55", 1.8, DIM, "other flags"), ("54..0", 5.2, YELLOW, "physical frame number")], 0.95)
        b.move_to([0, 2.05, 0])
        tm = term(PM_OUT, 20, head=ENV)
        fit(tm, top=1.35, bottom=-1.25, w=7.6, x=-2.6)
        pg = VGroup(*[VGroup(rect(1.0, 0.7, GREEN if i in (0, 2) else DIM, PANEL, 1, 3), T(f"page {i}", 16)) for i in range(4)])
        for c in pg:
            c[1].move_to(c[0])
        pg.arrange(RIGHT, buff=0.1).move_to([4.4, 0.05, 0])
        pgl = T("written: 0 and 2", 18, GREEN).next_to(pg, UP, buff=0.12)
        hid = T("pfn reads 0: hidden without CAP_SYS_ADMIN (since Linux 4.2)", 20, YELLOW).set_y(-1.62)
        rh = chip("reason given in the kernel docs: Rowhammer", RED, 18).set_y(-2.2)
        self.add(t)
        self.L(0, FadeIn(b))
        h = VGroup(hl(tm.lines[1], GREEN, buff=0.02), hl(tm.lines[3], GREEN, buff=0.02))
        self.L(1, FadeIn(tm), FadeIn(pg), FadeIn(pgl), Create(h), Indicate(b[0], color=GREEN))
        self.L(2, Indicate(b[4], color=YELLOW), FadeIn(hid))
        self.L(3, FadeIn(rh, shift=UP * 0.2))


# ---------------------------------------------------------------- major
MAJ_OUT = ["$ ./major",
           "cold (not in page cache) minor     0   major  4096",
           "warm (in page cache)     minor   256   major     0"]


class Major(Sec):
    SID = "major"

    def body(self):
        t = title("Demo 4: major faults")
        steps = VGroup(chip("write 16 MiB", BLUE, 18), chip("fsync", BLUE, 18),
                       chip("posix_fadvise(DONTNEED)", PURPLE, 18), chip("mmap + read 1 byte per page", YELLOW, 18))
        steps.arrange(RIGHT, buff=0.45).set_y(2.4)
        ars = VGroup(*[arrow(steps[i], steps[i + 1]) for i in range(3)])
        tm = term(MAJ_OUT, 21, head=ENV)
        tm.move_to([0, 0.65, 0])
        reveal(tm, 1)
        fa = VGroup(*[rect(0.55, 0.5, DIM, PANEL, 1, 2) for _ in range(16)]).arrange(RIGHT, buff=0.04).move_to([0, -0.85, 0])
        fl = T("one fault maps up to 16 cached pages (fault around, 64 KiB): 4096 / 16 = 256", 19, GREEN)
        fl.next_to(fa, DOWN, buff=0.15)
        wsl = chip("on /mnt/c (9p) every file fault was major: the demo runs from /tmp", DIM, 18).set_y(-2.2)
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.3, run_time=1.5), FadeIn(ars), FadeIn(tm))
        h = hl(tm.lines[1], RED, buff=0.02)
        self.L(1, show(tm, 1, 2), Create(h))
        self.L(2, show(tm, 2, 3), Transform(h, hl(tm.lines[2], GREEN, buff=0.02)))
        self.L(3, FadeIn(fa), LaggedStart(*[c.animate.set_fill(GREEN, 0.5) for c in fa], lag_ratio=0.08, run_time=1.2), FadeIn(fl))
        self.L(4, FadeIn(wsl, shift=UP * 0.2))


# ---------------------------------------------------------------- huge
THP = ["$ cat /sys/kernel/mm/transparent_hugepage/enabled",
       "always [madvise] never"]


class Huge(Sec):
    SID = "huge"

    def body(self):
        t = title("Huge pages: 2 MiB per entry")

        def chain(names, colors, y):
            bs = VGroup(*[box(n, 1.9 if i < len(names) - 1 else 2.3, 0.62, c, size=18) for i, (n, c) in enumerate(zip(names, colors))])
            bs.arrange(RIGHT, buff=0.5).move_to([0, y, 0]).align_to([-6.0, 0, 0], LEFT)
            ars = VGroup(*[arrow(bs[i], bs[i + 1]) for i in range(len(bs) - 1)])
            return VGroup(bs, ars)
        c4 = chain(["PML4", "PDPT", "PD", "PT", "4 KiB page"], [PURPLE, BLUE, YELLOW, GREEN, RED], 2.25)
        c2 = chain(["PML4", "PDPT", "PD  PS=1", "2 MiB page"], [PURPLE, BLUE, YELLOW, RED], 1.35)
        lab4 = T("normal", 17, DIM).next_to(c4, RIGHT, buff=0.25)
        lab2 = T("bit 7 set", 17, YELLOW).next_to(c2, RIGHT, buff=0.25)
        sb = VGroup(*[seg(n, w, 0.55, c, size=16) for n, w, c in
                      [("9", 1.1, PURPLE), ("9", 1.1, BLUE), ("9", 1.1, YELLOW), ("21-bit offset", 3.4, RED)]]).arrange(RIGHT, buff=0)
        sb.move_to([-2.9, 0.35, 0])
        reach = T("1 TLB entry = 512 x 4 KiB", 20, GREEN).next_to(sb, RIGHT, buff=0.4)
        tm = term(THP, 18, head="bash (WSL2)")
        tm.scale(0.85).move_to([-3.6, -1.0, 0])
        rows = [("", "4 KiB", "2 MiB"), ("read faults", "65536", "128"), ("write faults", "65538", "130"),
                ("1st write", "140 ms", "50 ms")]
        tab = VGroup()
        for k, r in enumerate(rows):
            y = -0.55 - k * 0.42
            row = VGroup(T(r[0] or " ", 18, DIM).move_to([1.2, y, 0], aligned_edge=LEFT),
                         T(r[1], 19, BLUE, mono=True).move_to([3.3, y, 0], aligned_edge=LEFT),
                         T(r[2], 19, GREEN, mono=True).move_to([4.95, y, 0], aligned_edge=LEFT))
            tab.add(row)
        price = chip("price: memory in 2 MiB pieces", RED, 18).move_to([-3.6, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(c4), FadeIn(lab4), FadeIn(c2), FadeIn(lab2), Indicate(c2[0][2], color=YELLOW))
        self.L(1, FadeIn(sb), FadeIn(reach))
        self.L(2, FadeIn(tm))
        self.L(3, FadeIn(tab[0]), FadeIn(tab[1]), FadeIn(tab[2]))
        self.L(4, FadeIn(tab[3]), FadeIn(price, shift=UP * 0.2))


# ---------------------------------------------------------------- tlb_code
TLBC = ["madvise(buf, span, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);",
        "/* node i: page perm[i], cache line perm[i] % 64 of it */",
        "for (size_t i = 0; i < pages; i++) {",
        "    size_t a = perm[i], b = perm[(i + 1) % pages];",
        "    *(void **)(buf + a * 4096 + (a % 64) * 64) =",
        "               buf + b * 4096 + (b % 64) * 64;",
        "}",
        "for (size_t i = 0; i < loads; i++) p = *(void **)p;",
        "*thp = anon_huge_kb();   /* AnonHugePages, smaps_rollup */"]


class TlbCode(Sec):
    SID = "tlb_code"

    def body(self):
        t = title("Demo 5: measuring TLB reach")
        cd = code(TLBC, 20, head="demo/tlb.c (excerpt)")
        fit(cd, top=2.75, bottom=-2.45)
        h = hl(cd.lines[7], buff=0.02)
        self.add(t)
        self.L(0, FadeIn(cd), Create(h))
        self.L(1, Transform(h, hl(VGroup(*cd.lines[1:7]), buff=0.02)))
        self.L(2, Transform(h, VGroup(hl(cd.lines[0], buff=0.02), hl(cd.lines[8], buff=0.02))))


# ---------------------------------------------------------------- tlb_run
NPAGES = ["16", "32", "64", "128", "256", "512", "1024", "2048", "4096", "8192", "16384", "65536"]
L4K = [0.89, 0.89, 0.89, 2.45, 2.45, 2.46, 4.47, 11.31, 16.11, 23.22, 22.38, 27.71]
L2M = [0.89, 0.89, 0.89, 0.89, 0.90, 1.84, 4.12, 4.55, 7.46, 12.59, 19.28, 25.40]
TLB_OUT = ["$ ./tlb",
           "  pages       span     4K ns     2M ns   THP KiB",
           "     16     64 KiB      0.89      0.89      2048",
           "     32    128 KiB      0.89      0.89      2048",
           "     64    256 KiB      0.89      0.89      2048",
           "    128    512 KiB      2.45      0.89      2048",
           "    256   1024 KiB      2.45      0.90      2048",
           "    512   2048 KiB      2.46      1.84      2048",
           "   1024   4096 KiB      4.47      4.12      4096",
           "   2048   8192 KiB     11.31      4.55      8192",
           "   4096  16384 KiB     16.11      7.46     16384",
           "   8192  32768 KiB     23.22     12.59     32768",
           "  16384  65536 KiB     22.38     19.28     65536",
           "  65536 262144 KiB     27.71     25.40    262144"]


def gx(i):
    return -5.3 + i * 0.93


def gy(v):
    return -1.55 + v * 0.13


class TlbRun(Sec):
    SID = "tlb_run"

    def body(self):
        t = title("TLB reach, measured in WSL2")
        tm = term(TLB_OUT, 18, head=ENV)
        fit(tm, top=2.75, bottom=-2.45)
        h0 = hl(VGroup(*tm.lines[2:5]), GREEN, buff=0.02)
        # chart
        ax = VGroup(Line([gx(-0.5), gy(0), 0], [gx(11.5), gy(0), 0], color=DIM, stroke_width=2))
        for v in (10, 20):
            ax.add(Line([gx(-0.5), gy(v), 0], [gx(11.5), gy(v), 0], color=DIM, stroke_width=0.8, stroke_opacity=0.5))
            ax.add(T(f"{v} ns", 15, DIM).move_to([gx(-0.5) - 0.45, gy(v), 0]))
        for i, n in enumerate(NPAGES):
            ax.add(T(n, 14, DIM).move_to([gx(i), gy(0) - 0.25, 0]))
        ax.add(T("pages touched, one load per page, random order", 16, DIM).move_to([gx(5.5), gy(0) - 0.6, 0]))
        key = VGroup(T("4 KiB pages", 19, BLUE), T("2 MiB pages", 19, GREEN)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        key.move_to([gx(-0.3), gy(26), 0], aligned_edge=LEFT)

        def series(vals, a, b, color):
            pts = [[gx(i), gy(vals[i]), 0] for i in range(a, b + 1)]
            pl = VMobject(color=color, stroke_width=4)
            pl.set_points_as_corners(pts)
            return VGroup(pl, VGroup(*[Dot(p, radius=0.06, color=color) for p in pts]))
        s4a, s2a = series(L4K, 0, 5, BLUE), series(L2M, 0, 5, GREEN)
        s4b, s2b = series(L4K, 5, 6, BLUE), series(L2M, 5, 6, GREEN)
        s4c, s2c = series(L4K, 6, 8, BLUE), series(L2M, 6, 8, GREEN)
        s4d, s2d = series(L4K, 8, 11, BLUE), series(L2M, 8, 11, GREEN)
        m64 = DashedLine([gx(2.5), gy(0), 0], [gx(2.5), gy(25), 0], color=YELLOW, stroke_width=2)
        m64l = T("L1 DTLB: 64", 16, YELLOW).next_to(m64, UP, buff=0.05)
        reg = Rectangle(width=gx(11.5) - gx(5.5), height=gy(28) - gy(0), stroke_width=0, fill_color=RED, fill_opacity=0.08)
        reg.move_to([(gx(5.5) + gx(11.5)) / 2, (gy(28) + gy(0)) / 2, 0])
        regl = T("lines no longer fit the 32 KiB L1 cache", 16, RED).move_to([(gx(5.5) + gx(11.5)) / 2, gy(28) - 0.2, 0])
        m2k = DashedLine([gx(7), gy(0), 0], [gx(7), gy(25), 0], color=PURPLE, stroke_width=2)
        m2kl = T("L2 DTLB: 2048", 16, PURPLE).move_to([gx(7) - 1.0, gy(23), 0])
        v1 = VGroup(T("11.3", 16, BLUE).next_to([gx(7), gy(11.31), 0], LEFT, buff=0.12),
                    T("4.6", 16, GREEN).next_to([gx(7), gy(4.55), 0], DOWN + RIGHT, buff=0.05),
                    T("16.1", 16, BLUE).next_to([gx(8), gy(16.11), 0], RIGHT, buff=0.12),
                    T("7.5", 16, GREEN).next_to([gx(8), gy(7.46), 0], DOWN + RIGHT, buff=0.05))
        vm = chip("WSL2 is a VM: a miss may walk two sets of tables", DIM, 17)
        vm.move_to([-5.5, gy(17), 0], aligned_edge=LEFT)
        bm = chip("bare metal (arch02, 24 MiB): 151 -> 59 ns", GREEN, 17)
        bm.move_to([-5.5, gy(12.3), 0], aligned_edge=LEFT)
        self.add(t)
        self.L(0, FadeIn(tm), Create(h0))
        self.L(1, FadeOut(tm), FadeOut(h0), FadeIn(ax), FadeIn(key), [Create(s4a[0]), FadeIn(s4a[1]), Create(s2a[0]), FadeIn(s2a[1])],
               [Create(m64), FadeIn(m64l)])
        self.L(2, FadeIn(reg), FadeIn(regl), [Create(s4b[0]), FadeIn(s4b[1]), Create(s2b[0]), FadeIn(s2b[1])])
        self.L(3, [Create(s4c[0]), FadeIn(s4c[1]), Create(s2c[0]), FadeIn(s2c[1])], FadeIn(v1))
        self.L(4, Create(m2k), FadeIn(m2kl), Indicate(v1[0], color=BLUE))
        self.L(5, [Create(s4d[0]), FadeIn(s4d[1]), Create(s2d[0]), FadeIn(s2d[1])], FadeIn(vm, shift=UP * 0.2))
        self.L(6, FadeIn(bm, shift=UP * 0.2))


# ---------------------------------------------------------------- rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("What this means for your code")
        items = [("1", "reserving is cheap; the first touch of each page is a fault", BLUE),
                 ("2", "need it warm? touch it first, or mmap with MAP_POPULATE", GREEN),
                 ("3", "VSZ = promises, RSS = resident, shared pages count twice", YELLOW),
                 ("4", "big random working sets: try huge pages, measure both", PURPLE)]
        rows = VGroup()
        for n, s, c in items:
            r = VGroup(box(n, 0.7, 0.7, c, size=24), T(s, 24, FG)).arrange(RIGHT, buff=0.35)
            rows.add(r)
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        fit(rows, top=2.4, bottom=-2.3)
        self.add(t)
        for k in range(4):
            self.L(k, FadeIn(rows[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("every address is virtual: 4 KiB pages -> frames", BLUE),
                 ("CR3 -> PML4 -> PDPT -> PD -> PT: 9+9+9+9+12 bits", PURPLE),
                 ("TLB: steps at 64 and 2048 pages", YELLOW),
                 ("faults on demand: minor (no I/O), major (disk); VSZ vs RSS", GREEN),
                 ("next: arch04, how Linux schedules threads", DIM)]
        rows = VGroup(*[T("·  " + s, 26, c) for s, c in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        fit(rows, top=2.5, bottom=-2.3)
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(rows[k], shift=RIGHT * 0.2))
