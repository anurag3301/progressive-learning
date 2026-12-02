"""cpp11 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, gdb 15.1, x86-64). Source excerpts are
from demo/. Shortened output says so in the panel head or command line."""
import math

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedLine, FadeIn, FadeOut, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, gdb 15.1)"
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


def rows(items, size=24, buff=0.28):
    """Bullet rows: list of (marker colour, text)."""
    g = VGroup()
    for c, s in items:
        dot = T("■", size - 6, c)
        g.add(VGroup(dot, T(s, size)).arrange(RIGHT, buff=0.25))
    return g.arrange(DOWN, buff=buff, aligned_edge=LEFT)


def note(s, color=FG, size=20):
    return T(s, size, color, mono=True)


# ---------------------------------------------------------------- byte grids
def grid(n, cols=8, w=0.8, h=0.55, size=16, step=None):
    """n empty byte cells, `cols` per row, with the offset of each row on the left."""
    nrows = math.ceil(n / cols)
    cs = VGroup(*[Rectangle(width=w, height=h, stroke_color=DIM, stroke_width=1.5,
                            fill_color=PANEL, fill_opacity=1) for _ in range(n)])
    cs.arrange_in_grid(rows=nrows, cols=cols, buff=0)
    labs = VGroup(*[T(str(r * cols), size, DIM, mono=True).next_to(cs[r * cols], LEFT, buff=0.18)
                    for r in range(nrows)])
    g = VGroup(cs, labs)
    g.cells, g.cols = cs, cols
    return g


def span(g, start, n, color, label="", size=16, pad=False):
    """Coloured block over bytes start..start+n-1 of grid g (built after g is placed).
    Wraps across rows; the label goes on the widest piece."""
    cs, cols = g.cells, g.cols
    w, h = cs[0].width, cs[0].height
    pieces, i = VGroup(), start
    while i < start + n:
        end = min(start + n, (i // cols + 1) * cols)
        k = end - i
        r = Rectangle(width=k * w - 0.06, height=h - 0.1, stroke_color=color, stroke_width=2,
                      fill_color=color, fill_opacity=0.12 if pad else 0.4)
        r.move_to(VGroup(cs[i], cs[end - 1]))
        pieces.add(r)
        i = end
    out = VGroup(pieces)
    if label:
        big = max(pieces, key=lambda p: p.width)
        lab = T(label, size, DIM if pad else FG, mono=True)
        if lab.width > big.width - 0.08:
            lab.scale_to_fit_width(big.width - 0.08)
        if lab.height > big.height - 0.08:
            lab.scale_to_fit_height(big.height - 0.08)
        out.add(lab.move_to(big))
    return out


def grow(s):
    return LaggedStart(*[GrowFromEdge(p, LEFT) for p in s[0]], *[FadeIn(m) for m in s[1:]],
                       lag_ratio=0.3, run_time=0.9)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  C++  ·  11", 20, BLUE, weight="BOLD")
        big = T("Object layout", 58, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        prev = chip("cpp05 - cpp10: who owns an object, and when it dies", DIM, 20)
        g = grid(16, cols=16, w=0.55, h=0.45, size=14)
        bytes_ = VGroup(T("today: an object is a row of bytes, laid out by rules", 22, GREEN), g).arrange(DOWN, buff=0.2)
        topics = VGroup(*[chip(s, YELLOW, 20) for s in ("sizeof / alignof", "padding", "Order: 40 -> 24 bytes")])
        topics.arrange(RIGHT, buff=0.3)
        more = VGroup(*[chip(s, PURPLE, 20) for s in ("padding bytes", "packed", "alignas")]).arrange(RIGHT, buff=0.3)
        last = VGroup(*[chip(s, BLUE, 20) for s in ("empty classes", "trivially copyable", "a measurement")]).arrange(RIGHT, buff=0.3)
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  gdb 15.1  ·  x86-64  ·  all output is real", 20, GREEN)
        allg = VGroup(kick, big, bar, prev, bytes_, topics, more, last, env).arrange(DOWN, buff=0.24)
        fit(allg)
        s1 = span(g, 0, 1, BLUE)
        s2 = span(g, 1, 7, DIM, pad=True)
        s3 = span(g, 8, 8, GREEN)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT), FadeIn(prev))
        self.L(1, FadeIn(bytes_, shift=UP * 0.2), [grow(s1), grow(s2), grow(s3)])
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.4))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in more], lag_ratio=0.3, run_time=1.4))
        self.L(4, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in last], lag_ratio=0.3, run_time=1.4))
        self.L(5, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- sizeof / alignof
TYPES = ["$ ./layout              # shortened: first 9 lines",
         "char           sizeof  1  alignof  1",
         "short          sizeof  2  alignof  2",
         "int            sizeof  4  alignof  4",
         "long           sizeof  8  alignof  8",
         "float          sizeof  4  alignof  4",
         "double         sizeof  8  alignof  8",
         "long double    sizeof 16  alignof 16",
         "void*          sizeof  8  alignof  8",
         "std::max_align_t sizeof 32  alignof 16"]


class TwoNumbers(Sec):
    SID = "two_numbers"

    def body(self):
        t = title("Two numbers per type")
        self.add(t)
        a = chip("sizeof(T): bytes the object occupies", BLUE, 22)
        b = chip("alignof(T): its address must be a multiple of this", GREEN, 22)
        c = chip("always a power of two; values from the x86-64 System V ABI", YELLOW, 20)
        left = VGroup(a, b, c).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        r = term(TYPES, 20, head=ENV)
        allg = VGroup(left, r).arrange(DOWN, buff=0.35)
        fit(allg, t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        self.L(1, FadeIn(b, shift=UP * 0.2))
        self.L(2, FadeIn(c, shift=UP * 0.2))
        h = hl(VGroup(*r.lines[1:4]), BLUE)
        self.L(3, FadeIn(r, shift=UP * 0.2), Create(h))
        self.L(4, swap(h, hl(r.lines[7], YELLOW)))
        self.L(5, swap(h, hl(r.lines[9], PURPLE)))


# ---------------------------------------------------------------- why align
class WhyAlign(Sec):
    SID = "why_align"

    def body(self):
        t = title("Why alignment exists")
        self.add(t)
        top = cells(list(range(56, 72)), w=0.75, h=0.55, size=15)
        bot = cells(list(range(56, 72)), w=0.75, h=0.55, size=15)
        lt = T("aligned: 8-byte value at 56", 20, GREEN)
        lb = T("misaligned: 8-byte value at 60", 20, RED)
        g1 = VGroup(lt, top).arrange(DOWN, buff=0.15)
        g2 = VGroup(lb, bot).arrange(DOWN, buff=0.15)
        lines_ = VGroup(g1, g2).arrange(DOWN, buff=0.5)
        unit = chip("CPU <-> cache: 64-byte cache lines", BLUE, 20)
        x86 = chip("x86: hardware splits and stitches (small cost)", YELLOW, 20)
        arm = chip("some other CPUs: misaligned load = fault", RED, 20)
        cpu = VGroup(x86, arm).arrange(RIGHT, buff=0.3)
        pad = chip("so compilers keep objects aligned, using unused bytes: padding", GREEN, 22)
        allg = VGroup(unit, lines_, cpu, pad).arrange(DOWN, buff=0.35)
        fit(allg, t)
        bx = (top[7].get_right()[0] + top[8].get_left()[0]) / 2
        bnd = DashedLine([bx, top.get_top()[1] + 0.15, 0], [bx, bot.get_bottom()[1] - 0.1, 0], color=BLUE)
        blab = T("64: line boundary", 16, BLUE).next_to(top[8:12], UP, buff=0.12)
        blab.set_x(top[10].get_x())
        lt.next_to(top[0:6], UP, buff=0.12).align_to(top, LEFT)
        lb.next_to(bot[0:6], UP, buff=0.12).align_to(bot, LEFT)
        gr = Rectangle(width=top[0].width * 8 - 0.06, height=top[0].height - 0.08, stroke_color=GREEN,
                       fill_color=GREEN, fill_opacity=0.3).move_to(VGroup(top[0], top[7]))
        rr1 = Rectangle(width=top[0].width * 4 - 0.06, height=top[0].height - 0.08, stroke_color=RED,
                        fill_color=RED, fill_opacity=0.3).move_to(VGroup(bot[4], bot[7]))
        rr2 = Rectangle(width=top[0].width * 4 - 0.06, height=top[0].height - 0.08, stroke_color=RED,
                        fill_color=RED, fill_opacity=0.3).move_to(VGroup(bot[8], bot[11]))
        two = T("2 accesses", 18, RED).next_to(bot[12:16], UP, buff=0.12)
        self.L(0, FadeIn(unit, shift=UP * 0.2))
        self.L(1, FadeIn(top), FadeIn(bot), Create(bnd), FadeIn(blab))
        self.L(2, FadeIn(lt), GrowFromEdge(gr, LEFT))
        self.L(3, FadeIn(lb), [GrowFromEdge(rr1, LEFT), GrowFromEdge(rr2, LEFT)], FadeIn(two))
        self.L(4, FadeIn(x86, shift=UP * 0.2), FadeIn(arm, shift=UP * 0.2))
        self.L(5, FadeIn(pad, shift=UP * 0.2))


# ---------------------------------------------------------------- the rules
class Rules(Sec):
    SID = "rules"

    def body(self):
        t = title("Three rules for a plain struct")
        self.add(t)
        items = rows([
            (BLUE, "1. members in declaration order, increasing addresses (no reordering)"),
            (GREEN, "2. each member's offset is a multiple of its alignment: gaps = padding"),
            (YELLOW, "3. alignof(struct) = the largest member alignment"),
            (PURPLE, "   sizeof(struct) rounded up to a multiple of it: tail padding"),
        ], 24, 0.45)
        nxt = chip("now apply them by hand to a real struct", DIM, 22)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.7)
        fit(allg, t, buff=0.6)
        self.L(0, Indicate(t, color=BLUE))
        for k in range(4):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))


# ---------------------------------------------------------------- struct Order
ORDER = ["struct Order {         // members in the order someone thought of them",
         "    bool   active;",
         "    double price;",
         "    int    qty;",
         "    bool   is_buy;",
         "    long   id;",
         "    short  venue;",
         "};"]


class OrderCode(Sec):
    SID = "order_code"

    def body(self):
        t = title("Our example: struct Order")
        self.add(t)
        c = code(ORDER, 24, head="demo/layout.cpp")
        sizes = VGroup(*[note(s, DIM, 22) for s in ("1", "8", "4", "1", "8", "2")])
        sum_ = chip("1 + 8 + 4 + 1 + 8 + 2 = 24 bytes of real data", GREEN, 22)
        al = chip("largest alignment: 8 (double, long), so alignof(Order) = 8", YELLOW, 22)
        allg = VGroup(c, sum_, al).arrange(DOWN, buff=0.35)
        fit(allg, t)
        for s, ln in zip(sizes, c.lines[1:7]):
            s.next_to(ln, RIGHT, buff=0.6).set_x(c.get_right()[0] - 0.6)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        h = hl(VGroup(*c.lines[1:7]), BLUE)
        self.L(1, Create(h))
        self.L(2, LaggedStart(*[FadeIn(s) for s in sizes], lag_ratio=0.2, run_time=1.2), FadeIn(sum_, shift=UP * 0.2))
        self.L(3, swap(h, hl(VGroup(c.lines[2], c.lines[5]), YELLOW)), FadeIn(al, shift=UP * 0.2))


# ---------------------------------------------------------------- walk through Order
class OrderWalk(Sec):
    SID = "order_walk"

    def body(self):
        t = title("Laying out Order, byte by byte")
        self.add(t)
        g = grid(40, w=0.82, h=0.62)
        ns = [note(s, c, 20) for s, c in (
            ("active  @0", BLUE),
            ("price   @8   hole 1..7", GREEN),
            ("qty     @16  no hole", YELLOW),
            ("is_buy  @20", PURPLE),
            ("id      @24  hole 21..23", GREEN),
            ("venue   @32  tail 34..39", BLUE),
            ("sizeof(Order) = 40", FG),
        )]
        notes = VGroup(*ns).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        air = chip("24 bytes data + 16 bytes padding", RED, 22)
        right = VGroup(notes, air).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        allg = VGroup(g, right).arrange(RIGHT, buff=0.7)
        fit(allg, t, buff=0.5)
        sp = {
            "active": span(g, 0, 1, BLUE, "active"),
            "h1": span(g, 1, 7, DIM, "7-byte hole", pad=True),
            "price": span(g, 8, 8, GREEN, "double price"),
            "qty": span(g, 16, 4, YELLOW, "int qty"),
            "is_buy": span(g, 20, 1, PURPLE, "is_buy"),
            "h2": span(g, 21, 3, DIM, "hole", pad=True),
            "id": span(g, 24, 8, GREEN, "long id"),
            "venue": span(g, 32, 2, BLUE, "venue"),
            "tail": span(g, 34, 6, DIM, "tail padding", pad=True),
        }
        self.L(0, FadeIn(g))
        self.L(1, grow(sp["active"]), FadeIn(ns[0]))
        self.L(2, grow(sp["h1"]), grow(sp["price"]), FadeIn(ns[1]))
        self.L(3, grow(sp["qty"]), FadeIn(ns[2]))
        self.L(4, grow(sp["is_buy"]), FadeIn(ns[3]))
        self.L(5, grow(sp["h2"]), grow(sp["id"]), FadeIn(ns[4]))
        self.L(6, grow(sp["venue"]), grow(sp["tail"]), FadeIn(ns[5]), FadeIn(ns[6]))
        self.L(7, FadeIn(air, shift=UP * 0.2),
               [Indicate(sp[k][0], color=RED) for k in ("h1", "h2", "tail")])


# ---------------------------------------------------------------- tail padding and arrays
class TailArray(Sec):
    SID = "tail_array"

    def body(self):
        t = title("Tail padding exists for arrays")
        self.add(t)
        c = code(["struct Tail { double d; char c; };   // 9 bytes of data"], 22, head="demo/layout.cpp")
        g = grid(32, w=0.82, h=0.55)
        e0 = T("Tail[0]", 20, BLUE)
        e1 = T("Tail[1]", 20, GREEN)
        bad = chip("if sizeof were 9: Tail[1].d at offset 9, misaligned", RED, 20)
        ok = term(["$ ./layout | grep Tail      # shortened",
                   "Empty 1, WithEmpty 4, Tail 16, Tail[2] 32, Line 64 (alignof 64)"], 18, head=ENV)
        right = VGroup(bad, ok).arrange(DOWN, buff=0.3)
        mid = VGroup(g, VGroup(e0, e1)).arrange(RIGHT, buff=0.4)
        allg = VGroup(c, mid, right).arrange(DOWN, buff=0.3)
        fit(allg, t)
        e0.next_to(g.cells[7], RIGHT, buff=0.3).shift(DOWN * g.cells[0].height / 2)
        e1.next_to(g.cells[23], RIGHT, buff=0.3).shift(DOWN * g.cells[0].height / 2)
        a = [span(g, 0, 8, BLUE, "d"), span(g, 8, 1, BLUE, "c"), span(g, 9, 7, DIM, "tail padding", pad=True)]
        b = [span(g, 16, 8, GREEN, "d"), span(g, 24, 1, GREEN, "c"), span(g, 25, 7, DIM, "tail padding", pad=True)]
        self.L(0, FadeIn(g))
        self.L(1, FadeIn(c, shift=UP * 0.2), grow(a[0]), grow(a[1]))
        self.L(2, grow(a[2]), FadeIn(e0), [grow(x) for x in b], FadeIn(e1))
        self.L(3, FadeIn(bad, shift=UP * 0.2))
        h = hl(ok.lines[1], GREEN)
        self.L(4, FadeIn(ok, shift=UP * 0.2), Create(h))


# ---------------------------------------------------------------- reorder
SORTED = ["struct OrderSorted {   // largest alignment first",
          "    double price;",
          "    long   id;",
          "    int    qty;",
          "    short  venue;",
          "    bool   active;",
          "    bool   is_buy;",
          "};"]


class Reorder(Sec):
    SID = "reorder"

    def body(self):
        t = title("The fix: reorder the members")
        self.add(t)
        c = code(SORTED, 22, head="demo/layout.cpp")
        g = grid(24, w=0.82, h=0.62)
        no = chip("no holes, no tail padding", GREEN, 22)
        win = chip("sizeof: 40 -> 24 bytes  (-40%)", YELLOW, 24)
        right = VGroup(g, no, win).arrange(DOWN, buff=0.4)
        allg = VGroup(c, right).arrange(RIGHT, buff=0.6)
        fit(allg, t, buff=0.5)
        s = [span(g, 0, 8, GREEN, "double price"), span(g, 8, 8, GREEN, "long id"),
             span(g, 16, 4, YELLOW, "int qty"), span(g, 20, 2, BLUE, "venue"),
             span(g, 22, 1, PURPLE, "active"), span(g, 23, 1, PURPLE, "is_buy")]
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(g))
        h = hl(VGroup(*c.lines[1:7]), BLUE)
        self.L(1, Create(h))
        self.L(2, swap(h, hl(VGroup(*c.lines[1:3]), GREEN)), grow(s[0]), grow(s[1]))
        self.L(3, swap(h, hl(VGroup(*c.lines[3:7]), YELLOW)), [grow(x) for x in s[2:]])
        self.L(4, FadeOut(h), FadeIn(no, shift=UP * 0.2))
        self.L(5, FadeIn(win, shift=UP * 0.2))


# ---------------------------------------------------------------- run layout
OFFS = ["$ ./layout    # shortened: the two structs",
        "Order: sizeof 40, alignof 8",
        "  active   offset  0  size 1",
        "  price    offset  8  size 8",
        "  qty      offset 16  size 4",
        "  is_buy   offset 20  size 1",
        "  id       offset 24  size 8",
        "  venue    offset 32  size 2",
        "OrderSorted: sizeof 24, alignof 8",
        "  price    offset  0  size 8",
        "  id       offset  8  size 8",
        "  qty      offset 16  size 4",
        "  venue    offset 20  size 2",
        "  active   offset 22  size 1",
        "  is_buy   offset 23  size 1"]


class LayoutRun(Sec):
    SID = "layout_run"

    def body(self):
        t = title("Check the prediction")
        self.add(t)
        r = term(OFFS, 20, head=ENV)
        m = code(["#define F(S, m) printf(\"%-8s offset %2zu  size %zu\\n\", \\",
                  "                       #m, offsetof(S, m), sizeof(S::m))"], 18,
                 head="demo/layout.cpp (printf shortened)")
        thumb = chip("rule of thumb: largest alignment first", GREEN, 22)
        read = box("but group by meaning first;\nreorder the types you have millions of", 6.2, 1.2, YELLOW, size=20)
        right = VGroup(m, thumb, read).arrange(DOWN, buff=0.4)
        allg = VGroup(r, right).arrange(RIGHT, buff=0.5)
        fit(allg, t)
        self.L(0, FadeIn(r, shift=UP * 0.2), FadeIn(m, shift=UP * 0.2))
        h = hl(VGroup(*r.lines[1:8]), BLUE)
        self.L(1, Create(h))
        self.L(2, swap(h, hl(VGroup(*r.lines[8:15]), GREEN)))
        self.L(3, FadeOut(h), FadeIn(thumb, shift=UP * 0.2))
        self.L(4, FadeIn(read, shift=UP * 0.2))


# ---------------------------------------------------------------- gdb ptype /o
PT_ORDER = ["$ gdb -q -batch -ex 'ptype /o struct Order' ./layout",
            "/* offset      |    size */  type = struct Order {",
            "/*      0      |       1 */    bool active;",
            "/* XXX  7-byte hole      */",
            "/*      8      |       8 */    double price;",
            "/*     16      |       4 */    int qty;",
            "/*     20      |       1 */    bool is_buy;",
            "/* XXX  3-byte hole      */",
            "/*     24      |       8 */    long id;",
            "/*     32      |       2 */    short venue;",
            "/* XXX  6-byte padding   */",
            "                               /* total size (bytes):   40 */",
            "                             }"]
PT_SORTED = ["$ gdb -q -batch -ex 'ptype /o struct OrderSorted' ./layout",
             "/* offset      |    size */  type = struct OrderSorted {",
             "/*      0      |       8 */    double price;",
             "/*      8      |       8 */    long id;",
             "/*     16      |       4 */    int qty;",
             "/*     20      |       2 */    short venue;",
             "/*     22      |       1 */    bool active;",
             "/*     23      |       1 */    bool is_buy;",
             "                               /* total size (bytes):   24 */",
             "                             }"]


class GdbPtype(Sec):
    SID = "gdb_ptype"

    def body(self):
        t = title("Let the debugger show it: ptype /o")
        self.add(t)
        a = term(PT_ORDER, 18, head=ENV + "   (blank line removed)")
        b = term(PT_SORTED, 18, head=ENV + "   (blank line removed)")
        p1 = chip("pahole -C Order ./layout   (dwarves package): same DWARF info + hole summary", BLUE, 20)
        p2 = chip("not installed on this VPS: gdb's ptype /o shows the same facts", DIM, 20)
        ps = VGroup(p1, p2).arrange(DOWN, buff=0.25)
        allg = VGroup(a, ps).arrange(DOWN, buff=0.35)
        w0 = a.width
        fit(allg, t)
        b.scale(a.width / w0).align_to(a, UP).align_to(a, LEFT)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        h = hl(VGroup(a.lines[2], a.lines[4]), BLUE)
        self.L(1, Create(h))
        self.L(2, swap(h, hl(VGroup(a.lines[3], a.lines[7], a.lines[10], a.lines[11]), RED)))
        self.L(3, FadeOut(h), FadeOut(a), FadeIn(b))
        self.L(4, FadeIn(p1, shift=UP * 0.2))
        self.L(5, FadeIn(p2, shift=UP * 0.2))


# ---------------------------------------------------------------- -Wpadded
WPAD = ["$ g++ -std=c++20 -O2 -Wall -Wextra -Wpadded -c layout.cpp -o /dev/null",
        "# shortened: warning lines only, file name removed",
        "8:12: warning: padding struct to align ‘Order::price’ [-Wpadded]",
        "11:12: warning: padding struct to align ‘Order::id’ [-Wpadded]",
        "6:8: warning: padding struct size to alignment boundary with 6 bytes [-Wpadded]",
        "26:8: warning: padding struct size to alignment boundary with 7 bytes [-Wpadded]",
        "27:20: warning: padding struct size to alignment boundary with 60 bytes [-Wpadded]"]


class Wpadded(Sec):
    SID = "wpadded"

    def body(self):
        t = title("Ask the compiler: -Wpadded")
        self.add(t)
        r = term(WPAD, 20, head=ENV)
        labs = VGroup(chip("Order: holes before price and id", BLUE, 20),
                      chip("Order: 6 bytes tail padding", BLUE, 20),
                      chip("Tail: 7,  Line (alignas 64): 60", PURPLE, 20)).arrange(RIGHT, buff=0.3)
        audit = chip("too noisy for a whole project: a one-time audit for the structs you store by the million", YELLOW, 20)
        allg = VGroup(r, labs, audit).arrange(DOWN, buff=0.4)
        fit(allg, t)
        h = hl(r.lines[0], YELLOW)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(h))
        self.L(1, swap(h, hl(VGroup(*r.lines[2:4]), BLUE)), FadeIn(labs[0]))
        self.L(2, swap(h, hl(r.lines[4], BLUE)), FadeIn(labs[1]))
        self.L(3, swap(h, hl(VGroup(*r.lines[5:7]), PURPLE)), FadeIn(labs[2]))
        self.L(4, FadeOut(h), FadeIn(audit, shift=UP * 0.2))


# ---------------------------------------------------------------- what is in padding: code
BYTES = ["struct Key { char kind; int id; short port; };   // 3 + 2 padding bytes",
         " ",
         "alignas(Key) unsigned char buf1[sizeof(Key)], buf2[sizeof(Key)];",
         "std::memset(buf1, 0xAA, sizeof buf1);       // stale memory, pattern 1",
         "std::memset(buf2, 0x55, sizeof buf2);       // stale memory, pattern 2",
         "Key* a = new (buf1) Key;                    // default-init, then assign",
         "Key* b = new (buf2) Key;",
         "a->kind = b->kind = 'T'; a->id = b->id = 7; a->port = b->port = 443;",
         " ",
         "dump(\"a:\", a, sizeof(Key));                 // print every byte in hex",
         "dump(\"b:\", b, sizeof(Key));",
         "bool same = a->kind == b->kind && a->id == b->id && a->port == b->port;",
         "printf(..., same, std::memcmp(a, b, sizeof(Key)) == 0);"]


class BytesCode(Sec):
    SID = "bytes_code"

    def body(self):
        t = title("What is inside the padding?")
        self.add(t)
        c = code(BYTES, 20, head="demo/bytes.cpp (main, shortened)")
        fit(c, t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        h = hl(c.lines[0], BLUE)
        self.L(1, Create(h))
        self.L(2, swap(h, hl(VGroup(*c.lines[2:5]), YELLOW)))
        self.L(3, swap(h, hl(VGroup(*c.lines[5:8]), GREEN)))
        self.L(4, swap(h, hl(VGroup(*c.lines[9:13]), PURPLE)))


# ---------------------------------------------------------------- what is in padding: run
BYTES_RUN = ["$ ./bytes",
             "sizeof(Key) = 12, sizeof(KeyTight) = 8",
             "a:     54 aa aa aa 07 00 00 00 bb 01 aa aa",
             "b:     54 55 55 55 07 00 00 00 bb 01 55 55",
             "members equal: 1, memcmp == 0: 0",
             "has_unique_object_representations: Key 0, KeyTight 1"]

PADI = (1, 2, 3, 10, 11)


def byte_row(name, vals):
    c = cells(vals, w=0.62, h=0.55, size=18)
    for i in PADI:
        c[i][0].set_stroke(RED)
        c[i][1].set_color(RED)
    lab = T(name, 20, DIM, mono=True)
    return VGroup(lab, c).arrange(RIGHT, buff=0.25), c


class BytesRun(Sec):
    SID = "bytes_run"

    def body(self):
        t = title("Same members, different bytes")
        self.add(t)
        r = term(BYTES_RUN, 20, head=ENV)
        ra, ca = byte_row("a", "54 aa aa aa 07 00 00 00 bb 01 aa aa".split())
        rb, cb = byte_row("b", "54 55 55 55 07 00 00 00 bb 01 55 55".split())
        brs = VGroup(ra, rb).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        lab = VGroup(T("kind 'T'", 16, BLUE), T("id = 7", 16, GREEN), T("port = 443 (0x01bb)", 16, YELLOW))
        std = chip("standard: padding bytes have unspecified values; copies need not keep them", YELLOW, 20)
        allg = VGroup(r, VGroup(brs, lab), std).arrange(DOWN, buff=0.35)
        fit(allg, t)
        lab[0].next_to(ca[0], UP, buff=0.1)
        lab[1].next_to(VGroup(*ca[4:8]), UP, buff=0.1)
        lab[2].next_to(VGroup(*ca[8:10]), UP, buff=0.1)
        reveal(r, 2)
        h = hl(r.lines[1], BLUE)
        self.L(0, FadeIn(r, shift=UP * 0.2), Create(h))
        self.L(1, [show(r, 2, 3), swap(h, hl(r.lines[2], BLUE))], FadeIn(ra), FadeIn(lab))
        self.L(2, [show(r, 3, 4), swap(h, hl(r.lines[3], RED))], FadeIn(rb),
               [Indicate(cb[i], color=RED) for i in PADI])
        self.L(3, [show(r, 4, 5), swap(h, hl(r.lines[4], RED))])
        self.L(4, FadeIn(std, shift=UP * 0.2))
        self.L(5, [show(r, 5, 6), swap(h, hl(r.lines[5], GREEN))])


# ---------------------------------------------------------------- consequences
class PaddingRules(Sec):
    SID = "padding_rules"

    def body(self):
        t = title("Consequences of garbage padding")
        self.add(t)
        items = rows([
            (RED, "no memcmp / raw-byte hashing, unless has_unique_object_representations"),
            (GREEN, "compare members: bool operator==(const Key&) const = default;  (C++20)"),
            (BLUE, "Key k{}: zero-initialised first, padding included"),
        ], 22, 0.35)
        ex = term(["$ ./extras    # shortened: first line",
                   "Key{}:   54 00 00 00 07 00 00 00 bb 01 00 00"], 20, head=ENV)
        leak = rows([(RED, "info leak: write a struct to a file, socket or user space, and stale bytes go too")], 22)
        allg = VGroup(items, ex, leak).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.5)
        self.L(0, Indicate(t, color=RED, run_time=0.8))
        self.L(1, FadeIn(items[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(items[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(items[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(ex, shift=UP * 0.2))
        self.L(5, FadeIn(leak, shift=UP * 0.2))


# ---------------------------------------------------------------- packed
PACKED = ["struct __attribute__((packed)) OrderPacked {",
          "    bool active; double price; int qty;",
          "    bool is_buy; long id; short venue;",
          "};",
          "void bump(int& q) { ++q; }",
          "int main() {",
          "    OrderPacked o{};",
          "#ifdef BIND",
          "    bump(o.qty);              // a reference to a misaligned int",
          "#endif",
          "    int* p = &o.qty;          // a pointer that lies about alignment",
          "}"]
PACKED_RUN = ["$ g++ ... packed.cpp -o packed && ./packed    # shortened",
              "packed.cpp:21:14: warning: taking address of packed member of",
              "  ‘OrderPacked’ may result in an unaligned pointer value",
              "sizeof 24, alignof 1",
              "qty at offset 9",
              "$ g++ ... -DBIND packed.cpp    # shortened",
              "19:12: error: cannot bind packed field ‘o.OrderPacked::qty’ to ‘int&’"]


class Packed(Sec):
    SID = "packed"

    def body(self):
        t = title("attribute packed: no padding at all")
        self.add(t)
        c = code(PACKED, 18, head="demo/packed.cpp (members joined, printf removed)")
        g = grid(24, w=0.62, h=0.5, size=14)
        r = term(PACKED_RUN, 18, head=ENV)
        top = VGroup(c, g).arrange(RIGHT, buff=0.5)
        allg = VGroup(top, r).arrange(DOWN, buff=0.3)
        fit(allg, t)
        s = [span(g, 0, 1, BLUE, "a"), span(g, 1, 8, GREEN, "price"), span(g, 9, 4, YELLOW, "qty"),
             span(g, 13, 1, PURPLE, "b"), span(g, 14, 8, GREEN, "id"), span(g, 22, 2, BLUE, "v")]
        reveal(r, 1)
        self.L(0, FadeIn(c, shift=UP * 0.2), FadeIn(r))
        h = hl(r.lines[3], GREEN)
        self.L(1, FadeIn(g), [grow(x) for x in s], [show(r, 3, 4), Create(h)])
        self.L(2, [Indicate(s[2], color=RED), swap(h, hl(r.lines[4], RED)), show(r, 4, 5)])
        h2 = hl(c.lines[10], YELLOW)
        self.L(3, [show(r, 1, 3), swap(h, hl(VGroup(*r.lines[1:3]), YELLOW)), Create(h2)])
        self.L(4, [show(r, 5, 7), swap(h, hl(r.lines[6], RED)), swap(h2, hl(c.lines[8], RED))])
        self.L(5, Indicate(c.lines[10], color=YELLOW))


# ---------------------------------------------------------------- packed: the cost
class PackedCost(Sec):
    SID = "packed_cost"

    def body(self):
        t = title("What packed costs")
        self.add(t)
        items = rows([
            (YELLOW, "inside the struct: the compiler knows, emits safe (unaligned) loads"),
            (YELLOW, "strict-alignment CPUs: one field access = several byte loads and shifts"),
            (RED, "an escaped int* to a misaligned int: undefined behaviour, even on x86"),
        ], 22, 0.3)
        gp = grid(24, w=0.5, h=0.45, size=13)
        gs = grid(24, w=0.5, h=0.45, size=13)
        lp = T("OrderPacked: 24 bytes, misaligned", 18, RED)
        ls = T("OrderSorted: 24 bytes, all aligned", 18, GREEN)
        vp = VGroup(lp, gp).arrange(DOWN, buff=0.15)
        vs = VGroup(ls, gs).arrange(DOWN, buff=0.15)
        grids = VGroup(vp, vs).arrange(RIGHT, buff=0.8)
        use = chip("packed's real job: bytes someone else defined (network headers, file formats, registers)", BLUE, 20)
        allg = VGroup(items, grids, use).arrange(DOWN, buff=0.35)
        fit(allg, t)
        sp = [span(gp, 0, 1, BLUE), span(gp, 1, 8, GREEN, "price"), span(gp, 9, 4, YELLOW, "qty"),
              span(gp, 13, 1, PURPLE), span(gp, 14, 8, GREEN, "id"), span(gp, 22, 2, BLUE)]
        ss = [span(gs, 0, 8, GREEN, "price"), span(gs, 8, 8, GREEN, "id"), span(gs, 16, 4, YELLOW, "qty"),
              span(gs, 20, 2, BLUE), span(gs, 22, 1, PURPLE), span(gs, 23, 1, PURPLE)]
        self.L(0, FadeIn(items[0], shift=RIGHT * 0.2))
        self.L(1, FadeIn(items[1], shift=RIGHT * 0.2))
        self.L(2, FadeIn(items[2], shift=RIGHT * 0.2))
        self.L(3, FadeIn(vp), FadeIn(vs), [grow(x) for x in sp + ss])
        self.L(4, FadeIn(use, shift=UP * 0.2))


# ---------------------------------------------------------------- alignas
class Alignas(Sec):
    SID = "alignas"

    def body(self):
        t = title("alignas: more alignment on purpose")
        self.add(t)
        c = code(["struct alignas(64) Line { int x; };   // sizeof 64, alignof 64"], 22, head="demo/layout.cpp")
        g = grid(64, cols=16, w=0.42, h=0.42, size=13)
        own = chip("one cache line of its own", GREEN, 20)
        left = VGroup(g, own).arrange(DOWN, buff=0.3)
        c0 = box("core 0", 2.0, 0.8, BLUE, size=20)
        c1 = box("core 1", 2.0, 0.8, PURPLE, size=20)
        cores = VGroup(c0, c1).arrange(RIGHT, buff=0.6)
        ln = cells(["a", "b", "", "", "", ""], w=0.6, h=0.5, size=18)
        ln_lab = T("one 64-byte line", 16, DIM)
        lineg = VGroup(ln, ln_lab).arrange(DOWN, buff=0.1)
        fs = T("false sharing: the line ping-pongs", 20, RED)
        right = VGroup(cores, lineg, fs).arrange(DOWN, buff=0.45)
        top = VGroup(left, right).arrange(RIGHT, buff=0.7)
        k = term(["$ ./extras    # shortened: second line",
                  "hardware_destructive_interference_size = 64"], 18, head=ENV)
        nw = chip("C++17: new of an over-aligned type calls operator new(size, std::align_val_t)", YELLOW, 20)
        allg = VGroup(c, top, VGroup(k, nw).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.35)
        fit(allg, t)
        sx = span(g, 0, 4, GREEN, "x")
        sp = span(g, 4, 60, DIM, "", pad=True)
        a0 = Line(c0.get_bottom(), ln[0].get_top(), color=BLUE, stroke_width=4)
        a1 = Line(c1.get_bottom(), ln[1].get_top(), color=PURPLE, stroke_width=4)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(g), grow(sx), grow(sp))
        self.L(2, FadeIn(own, shift=UP * 0.2))
        self.L(3, FadeIn(cores), FadeIn(lineg), [Create(a0), Create(a1)], FadeIn(fs))
        self.L(4, FadeIn(k, shift=UP * 0.2))
        self.L(5, FadeIn(nw, shift=UP * 0.2))


# ---------------------------------------------------------------- empty classes and friends
EMPTY = ["struct Empty {};                                     // sizeof 1",
         "struct WithEmptyPlain { int x; Empty e; };           // sizeof 8",
         "struct WithEmpty { int x; [[no_unique_address]] Empty e; };   // 4",
         "struct Poly { virtual ~Poly() = default; int x; };   // 16: vptr + int",
         "struct Flags { unsigned ready : 1; unsigned mode : 3;",
         "               unsigned count : 12; };               // 4"]


class EmptyCls(Sec):
    SID = "empty"

    def body(self):
        t = title("Empty classes, vptrs and bit-fields")
        self.add(t)
        c = code(EMPTY, 20, head="demo/layout.cpp + demo/extras.cpp (sizes from their output)")
        r = term(["$ ./layout | tail -2 | head -1; ./extras | tail -1    # shortened",
                  "Empty 1, WithEmpty 4, Tail 16, Tail[2] 32, Line 64 (alignof 64)",
                  "sizeof(Poly) = 16, sizeof(Flags) = 4, sizeof(WithEmptyPlain) = 8"], 18, head=ENV)
        up = chip("unique_ptr<T> with a stateless deleter: 8 bytes, like a raw pointer (video 8)", GREEN, 20)
        allg = VGroup(c, r, up).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(c, 0)
        self.L(0, FadeIn(c))
        self.L(1, show(c, 0, 1), FadeIn(r, shift=UP * 0.2))
        h = hl(c.lines[1], RED)
        self.L(2, show(c, 1, 2), Create(h))
        self.L(3, show(c, 2, 3), swap(h, hl(c.lines[2], GREEN)))
        self.L(4, FadeIn(up, shift=UP * 0.2))
        self.L(5, show(c, 3, 6), swap(h, hl(VGroup(*c.lines[3:6]), PURPLE)))


# ---------------------------------------------------------------- traits
class Trivially(Sec):
    SID = "trivially"

    def body(self):
        t = title("What may you do with the bytes?")
        self.add(t)
        items = rows([
            (BLUE, "standard layout: C-like (no virtuals, members with the same access, ...)"),
            (BLUE, "   offsetof is well defined; first member at offset 0"),
            (GREEN, "trivially copyable: copying the bytes copies the object (memcpy, std::bit_cast)"),
        ], 22, 0.35)
        r = term(["$ ./layout | tail -1",
                  "standard layout: Order 1, trivially copyable: Order 1"], 20, head=ENV)
        no = rows([(RED, "UniqueFd (cpp10): user-provided move/destructor, not trivially copyable: memcpy = two owners")], 22)
        allg = VGroup(items, r, no).arrange(DOWN, buff=0.4)
        fit(allg, t, buff=0.5)
        self.L(0, Indicate(t, color=BLUE))
        self.L(1, FadeIn(items[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(items[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(items[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(r, shift=UP * 0.2))
        self.L(5, FadeIn(no, shift=UP * 0.2))


# ---------------------------------------------------------------- measurement
SCAN = ["for (int rep = 0; rep < 15; ++rep) {          // keep the best of 15",
        "    double s = 0;",
        "    for (const O& o : v)                       // 2'000'000 orders",
        "        if (o.active) s += o.price * o.qty;",
        "    ...",
        "}"]
SCAN_RUN = ["$ ./scan",
            "Order        40 bytes x 2000000 =  80.0 MB   best of 15: 19.01 ms   (checksum 719999310)",
            "OrderSorted  24 bytes x 2000000 =  48.0 MB   best of 15: 17.52 ms   (checksum 719999310)",
            "Order        40 bytes x 2000000 =  80.0 MB   best of 15: 18.75 ms   (checksum 719999310)",
            "OrderSorted  24 bytes x 2000000 =  48.0 MB   best of 15: 17.40 ms   (checksum 719999310)"]


class Scan(Sec):
    SID = "scan"

    def body(self):
        t = title("Is the smaller struct faster?", "measured on a small VPS (2 vCPU Xeon E5-2680 v4)")
        self.add(t)
        c = code(SCAN, 20, head="demo/scan.cpp (template run<O>, shortened)")
        r = term(SCAN_RUN, 18, head=ENV + "  noisy")
        a = chip("40% smaller, a few % faster: not bandwidth-bound here", YELLOW, 20)
        b = chip("still real: less memory, more objects per cache line. Measure your own code.", GREEN, 20)
        allg = VGroup(c, r, a, b).arrange(DOWN, buff=0.3)
        fit(allg, t)
        reveal(r, 1)
        self.L(0, Indicate(t, color=BLUE))
        h = hl(c.lines[3], BLUE)
        self.L(1, FadeIn(c, shift=UP * 0.2), FadeIn(r), Create(h))
        self.L(2, [show(r, 1, 5), swap(h, hl(VGroup(*r.lines[1:3]), BLUE))])
        self.L(3, swap(h, hl(VGroup(*r.lines[1:5]), GREEN)))
        self.L(4, FadeIn(a, shift=UP * 0.2))
        self.L(5, FadeIn(b, shift=UP * 0.2))


# ---------------------------------------------------------------- mistakes
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        self.add(t)
        items = rows([
            (RED, "sizeof(struct) == sum of the members: almost never"),
            (RED, "memcmp or raw-byte hashing of structs with padding"),
            (RED, "packed to save memory, when reordering gives the same size"),
            (RED, "write(fd, &s, sizeof s) and expecting another compiler or CPU to read it"),
            (RED, "memcpy of types that are not trivially copyable (owners, vptrs)"),
        ], 24, 0.45)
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
            (BLUE, "size + alignment per type; members in order, each at a multiple of its alignment"),
            (GREEN, "struct alignment = strictest member; size rounded up so arrays work"),
            (YELLOW, "largest alignment first; check with ptype /o, pahole or -Wpadded"),
            (RED, "padding is garbage: no memcmp; avoid packed for your own data; alignas for hot data"),
        ], 22, 0.4)
        nxt = chip("next: cpp12, virtual functions under the hood (vptr, vtable, call cost)", PURPLE, 22)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.6)
        fit(allg, t, buff=0.6)
        self.add(t)
        self.L(0, Indicate(t, color=BLUE, run_time=0.5))
        for k in range(4):
            self.L(k + 1, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
