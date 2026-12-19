"""rust06 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, rustc 1.75.0, valgrind 3.22). Code panels are
the demo files (excerpts say so); the RcBox panel is a simplified quote of the 1.75 std
source."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75.0)"
SHORT = ENV + "  (shortened)"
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
    for i in range(k + 1, len(OUT)):
        l = OUT[i]
        if l.startswith("$ "):
            break
        if l == "" and (i + 1 == len(OUT) or OUT[i + 1].startswith("$ ")):
            break
        res.append(l)
    return res


def cmd(c):
    return ["$ " + c] + run(c)


def tm(lines, size=18, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def src(name, first, last=None):
    """Lines of demo/<name> from the line containing `first` to the one containing `last`."""
    L = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    a = next(i for i, l in enumerate(L) if first in l)
    if last is None:
        return L[a:]
    b = next(i for i, l in enumerate(L) if i > a and last in l)
    return L[a:b + 1]


def rs(lines, size=18, head=None):
    return code(lines, size, head=head, language="rust")


def idx(lines, s):
    return next(i for i, l in enumerate(lines) if s in l)


def reveal(t, upto=0):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def chips(items, color=BLUE, size=21, buff=0.18):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  06", 20, BLUE, weight="BOLD")
        big = T("Smart pointers", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("rust02: one owner; shared XOR mutable borrows", DIM, 20)
        misfit = chip("does not fit: several owners, self-containing types, parent links", YELLOW, 20)
        types = VGroup(*[chip(s, c, 22) for s, c in (("Box", GREEN), ("Rc", BLUE), ("Arc", BLUE), ("Weak", PURPLE),
                                                     ("Cell", YELLOW), ("RefCell", YELLOW))]).arrange(RIGHT, buff=0.2)
        how = chip("sizes, std source, and the errors each one prevents", BLUE, 20)
        env = T("a tree with Weak parent links  ·  rustc 1.75  ·  small VPS", 20, GREEN)
        fit(VGroup(card, bar, prev, misfit, types, how, env).arrange(DOWN, buff=0.25), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, up(misfit))
        self.L(2, LaggedStart(*[up(c) for c in types], lag_ratio=0.25, run_time=1.6))
        self.L(3, up(how))
        self.L(4, up(env))


# ---------------------------------------------------------------- Box
class BoxScene(Sec):
    SID = "box"

    def body(self):
        t = title("Box: one owner, on the heap")
        a = tm(cmd("./boxes")[:2], 19, head=SHORT)
        stack = box("stack: b", 2.6, 0.9, BLUE, size=22, sub="8 bytes: a pointer")
        heap = box("heap: 7", 2.6, 0.9, GREEN, size=22, sub="the i32")
        dia = VGroup(stack, heap).arrange(RIGHT, buff=2.0)
        mv = chip("moving the Box moves the pointer, not the value", BLUE, 20)
        raii = chip("out of scope: drop the value, free the memory (like unique_ptr)", GREEN, 20)
        cost = chip("no count, no header, no run-time check: one allocation", YELLOW, 20)
        fit(VGroup(a, dia, mv, raii, cost).arrange(DOWN, buff=0.3))
        ar = Arrow(stack.get_right(), heap.get_left(), buff=0.1, color=DIM, stroke_width=4)
        self.add(t)
        self.L(0, FadeIn(stack), GrowArrow(ar), FadeIn(heap))
        self.L(1, FadeIn(a), Create(x := hl(a.lines[1], YELLOW)))
        self.L(2, FadeOut(x), up(mv))
        self.L(3, up(raii))
        self.L(4, up(cost))


class BoxUses(Sec):
    SID = "box_uses"

    def body(self):
        t = title("Why box a value")
        lst = rs(src("boxes.rs", "enum List", "Nil,") + ["}"], 18, head="demo/boxes.rs (excerpt)")
        dyn = rs(src("boxes.rs", "let list = Cons", "s.area()"), 16, head="demo/boxes.rs (excerpt)")
        out = run("./boxes")
        a = tm(["$ ./boxes"] + out[1:3] + [out[14]], 18, head=SHORT)
        nodes = VGroup(*[box(s, 1.5, 0.7, GREEN, size=20) for s in ("1 | ptr", "2 | ptr", "3 | ptr", "Nil")]).arrange(RIGHT, buff=0.6)
        arrs = VGroup(*[Arrow(nodes[i].get_right(), nodes[i + 1].get_left(), buff=0.05, color=DIM, stroke_width=3) for i in range(3)])
        big = chip("move a large value cheaply: only the pointer moves", YELLOW, 20)
        top = VGroup(lst, VGroup(nodes, arrs)).arrange(RIGHT, buff=0.6)
        fit(VGroup(top, dyn, a, big).arrange(DOWN, buff=0.3))
        arrs = VGroup(*[Arrow(nodes[i].get_right(), nodes[i + 1].get_left(), buff=0.05, color=DIM, stroke_width=3) for i in range(3)])
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(lst))
        self.L(2, LaggedStart(*[FadeIn(n) for n in nodes], lag_ratio=0.3, run_time=1.2), FadeIn(arrs), FadeIn(a), Create(x := hl(a.lines[3], GREEN)))
        self.L(3, FadeIn(dyn), Transform(x, hl(a.lines[2], BLUE)))
        self.L(4, FadeOut(x), up(big))


class Sizes(Sec):
    SID = "sizes"

    def body(self):
        t = title("Sizes (size_of, x86-64)")
        out = run("./boxes")
        a = tm(["$ ./boxes"] + out[3:14], 19, head=SHORT + ": the size lines")
        notes = VGroup(chip("one pointer", BLUE, 20), chip("None = the null value", GREEN, 20),
                       chip("fat: ptr + len / ptr + vtable", YELLOW, 20), chip("RefCell adds a borrow flag", PURPLE, 20)).arrange(DOWN, buff=0.4)
        fit(VGroup(a, notes).arrange(RIGHT, buff=0.5))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[2:4]), BLUE)), Create(y := hl(a.lines[7], BLUE)), up(notes[0]))
        self.L(2, FadeOut(y), Transform(x, hl(a.lines[4], GREEN)), up(notes[1]))
        self.L(3, Transform(x, hl(VGroup(*a.lines[5:7]), YELLOW)), up(notes[2]))
        self.L(4, Transform(x, hl(VGroup(*a.lines[10:12]), PURPLE)), up(notes[3]))


# ---------------------------------------------------------------- Rc
class RcScene(Sec):
    SID = "rc"

    def body(self):
        t = title("Rc: shared ownership")
        c = rs(src("rc.rs", "let a = Rc::new", 'println!("end of main")'), 15, head="demo/rc.rs (excerpt: main)")
        a = tm(cmd("./rc"), 17)
        fit(VGroup(c, a).arrange(RIGHT, buff=0.3, aligned_edge=UP))
        reveal(a, 1)
        conv = chip("write Rc::clone(&a): a count bump, not a deep copy", GREEN, 20).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(a))
        self.L(1, show(a, 1, 2), Create(x := hl(c.lines[0], BLUE)))
        self.L(2, show(a, 2, 3), Transform(x, hl(c.lines[2], BLUE)))
        self.L(3, show(a, 3, 5), Transform(x, hl(VGroup(*c.lines[4:8]), BLUE)))
        self.L(4, show(a, 5, 8), Transform(x, hl(VGroup(*a.lines[5:7]), GREEN)))
        self.L(5, FadeOut(x), up(conv))


class RcInside(Sec):
    SID = "rc_inside"

    def body(self):
        t = title("Inside Rc (std 1.75)")
        c = rs(["#[repr(C)]",
                "struct RcBox<T: ?Sized> {",
                "    strong: Cell<usize>,",
                "    weak: Cell<usize>,",
                "    value: T,",
                "}",
                " ",
                "pub struct Rc<T: ?Sized> {",
                "    ptr: NonNull<RcBox<T>>,",
                "    phantom: PhantomData<RcBox<T>>,",
                "}"], 20, head="library/alloc/src/rc.rs (simplified: allocator parameter and attributes left out)")
        rc = box("Rc", 1.6, 0.8, BLUE, size=22, sub="8 bytes")
        blk = VGroup(box("strong", 1.8, 0.8, YELLOW, size=20), box("weak", 1.8, 0.8, YELLOW, size=20),
                     box("value", 2.2, 0.8, GREEN, size=20)).arrange(RIGHT, buff=0.03)
        bl = T("one heap allocation (like make_shared)", 18, DIM).next_to(blk, DOWN, buff=0.12)
        dia = VGroup(rc, VGroup(blk, bl)).arrange(RIGHT, buff=1.2)
        warn = chip("Cell<usize>: plain adds, not atomics; fast, but one thread only", RED, 20)
        fit(VGroup(c, dia, warn).arrange(DOWN, buff=0.35))
        ar = Arrow(rc.get_right(), blk.get_left(), buff=0.1, color=DIM, stroke_width=4)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(x := hl(VGroup(*c.lines[0:6]), YELLOW)), FadeIn(blk))
        self.L(2, Transform(x, hl(c.lines[8], BLUE)), FadeIn(rc), GrowArrow(ar))
        self.L(3, FadeOut(x), FadeIn(bl))
        self.L(4, Create(y := hl(VGroup(*c.lines[2:4]), RED)), up(warn))


class RcImmut(Sec):
    SID = "rc_immut"

    def body(self):
        t = title("Rc gives shared access only")
        c = rs(src("rc_mut_err.rs", "fn main", "}"), 20, head="demo/rc_mut_err.rs (excerpt; does not compile on purpose)")
        e = run("rustc --edition 2021 rc_mut_err.rs")
        a = tm(["$ rustc --edition 2021 rc_mut_err.rs"] + e[:7], 17, head=SHORT)
        rule = chip("two owners + a &mut through one = aliasing; Rc can share, never mutate", YELLOW, 20)
        fit(VGroup(c, a, rule).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(x := hl(c.lines[3], YELLOW)))
        self.L(2, FadeIn(a), Transform(x, hl(a.lines[1], RED)))
        self.L(3, Transform(x, hl(a.lines[7], BLUE)))
        self.L(4, FadeOut(x), up(rule))


# ---------------------------------------------------------------- Cell and RefCell
class CellScene(Sec):
    SID = "cell"

    def body(self):
        t = title("Interior mutability: Cell")
        idea = chip("change through a shared reference, under the type's own rules", BLUE, 21)
        c = rs(src("refcell.rs", "let hits = Cell::new", 'println!("Cell after'), 20, head="demo/refcell.rs (excerpt)")
        a = tm(["$ ./refcell; echo exit status $?", run("./refcell; echo exit status $?")[0]], 19, head=SHORT)
        why = chip("get a copy out, set a value in, never a reference inside", GREEN, 20)
        free = chip("no run-time cost (4 bytes); get() needs a Copy type", YELLOW, 20)
        base = chip("all built on UnsafeCell: the one legal way to mutate through &", PURPLE, 20)
        fit(VGroup(idea, c, a, why, free, base).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, up(idea))
        self.L(1, FadeIn(c), Create(x := hl(VGroup(*c.lines[3:5]), GREEN)))
        self.L(2, up(why))
        self.L(3, FadeIn(a), Transform(x, hl(a.lines[1], GREEN)))
        self.L(4, FadeOut(x), up(free))
        self.L(5, up(base))


class RefCellScene(Sec):
    SID = "refcell"

    def body(self):
        t = title("RefCell: borrows checked at run time")
        c = rs(src("refcell.rs", "let log = Rc::new", 'println!("log ='), 20, head="demo/refcell.rs (excerpt)")
        out = run("./refcell; echo exit status $?")
        a = tm(["$ ./refcell; echo exit status $?", out[1]], 19, head=SHORT)
        api = VGroup(chip("borrow()  ->  Ref<T>  acts like &T", BLUE, 20), chip("borrow_mut()  ->  RefMut<T>  acts like &mut T", YELLOW, 20)).arrange(RIGHT, buff=0.3)
        flag = VGroup(box("borrow flag: isize", 3.4, 0.8, PURPLE, size=20), box("value", 2.0, 0.8, GREEN, size=20)).arrange(RIGHT, buff=0.03)
        fl = T("std comment: positive = shared borrows active, negative = a mutable borrow", 18, DIM).next_to(flag, DOWN, buff=0.12)
        sz = chip("that flag is why RefCell<i32> is 16 bytes", PURPLE, 20)
        fit(VGroup(api, c, a, VGroup(flag, fl), sz).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(api))
        self.L(2, FadeIn(c), FadeIn(a), Create(x := hl(a.lines[1], GREEN)))
        self.L(3, FadeOut(x), FadeIn(flag), FadeIn(fl))
        self.L(4, up(sz))


class RefCellPanic(Sec):
    SID = "refcell_panic"

    def body(self):
        t = title("Break the rule: a panic")
        c = rs(src("refcell.rs", "let r = log.borrow()", 'println!("never printed")'), 16, head="demo/refcell.rs (excerpt)")
        L = cmd("./refcell; echo exit status $?")
        a = tm(L, 17)
        fit(VGroup(c, a).arrange(DOWN, buff=0.25))
        reveal(a, 1)
        k = lambda s: idx(L, s)
        when = chip("compile error -> run-time panic: keep guards short-lived", YELLOW, 20).move_to([0, -2.2, 0])
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(a), show(a, 0, 3))
        self.L(1, show(a, 3, 5), Create(x := hl(VGroup(*a.lines[k("while borrowed"):k("a second") + 1]), BLUE)))
        self.L(2, show(a, 5, 6), Transform(x, hl(a.lines[k("after drop")], GREEN)))
        self.L(3, show(a, 6, len(a.lines)), Transform(x, hl(VGroup(*a.lines[k("panicked"):k("already borrowed") + 1], a.lines[k("exit status")]), RED)))
        self.L(4, FadeOut(x), FadeOut(c), FadeIn(when))


# ---------------------------------------------------------------- threads
class Threads(Sec):
    SID = "threads"

    def body(self):
        t = title("Rc across threads? No.")
        c = rs(src("rc_thread_err.rs", "fn main", "h.join"), 19, head="demo/rc_thread_err.rs (excerpt; does not compile on purpose)")
        e = run("rustc --edition 2021 rc_thread_err.rs")
        hk = idx(e, "= help:")
        a = tm(["$ rustc --edition 2021 rc_thread_err.rs", e[0], e[1], e[hk]], 16, head=SHORT + ": the error and its help line")
        std = rs(["impl<T: ?Sized, A: Allocator> !Send for Rc<T, A> {}"], 20, head="library/alloc/src/rc.rs (rustc 1.75)")
        race = VGroup(box("thread 1", 2.2, 0.8, BLUE, size=20, sub="reads 1, writes 2"), box("thread 2", 2.2, 0.8, BLUE, size=20, sub="reads 1, writes 2"),
                      box("count = 2, owners = 3", 3.6, 0.8, RED, size=20, sub="freed while still in use")).arrange(RIGHT, buff=0.3)
        cpp = chip("in C++ a non-atomic count is a data race; here, a compile error", GREEN, 20)
        fit(VGroup(c, a, std, race, cpp).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(a), Create(x := hl(VGroup(a.lines[1], a.lines[3]), RED)))
        self.L(2, FadeIn(std), Transform(x, hl(std, YELLOW)))
        self.L(3, FadeOut(x), LaggedStart(*[up(r) for r in race], lag_ratio=0.4, run_time=1.6))
        self.L(4, up(cpp))


class ArcScene(Sec):
    SID = "arc"

    def body(self):
        t = title("Arc: atomic counts, plus a Mutex")
        inner = rs(["struct ArcInner<T: ?Sized> {",
                    "    strong: atomic::AtomicUsize,",
                    "    weak: atomic::AtomicUsize,",
                    "    data: T,",
                    "}"], 17, head="library/alloc/src/sync.rs (rustc 1.75, simplified)")
        c = rs(src("arc.rs", "let total = Arc::new", 'println!("after join'), 15, head="demo/arc.rs (excerpt)")
        a = tm(cmd("./arc"), 17)
        mx = chip("Mutex: one writer at a time, by blocking (RefCell panics instead)", PURPLE, 20)
        left = VGroup(inner, a, mx).arrange(DOWN, buff=0.3)
        fit(VGroup(left, c).arrange(RIGHT, buff=0.3, aligned_edge=UP))
        reveal(a, 1)
        self.add(t)
        self.L(0, FadeIn(inner))
        self.L(1, Create(x := hl(VGroup(*inner.lines[1:3]), YELLOW)))
        self.L(2, FadeIn(c), Transform(x, hl(c.lines[0], BLUE)))
        self.L(3, Transform(x, hl(VGroup(*c.lines[3:9]), BLUE)), FadeIn(a), show(a, 0, 2))
        self.L(4, show(a, 2, 3), Transform(x, hl(a.lines[2], GREEN)))
        self.L(5, FadeOut(x), up(mx))


# ---------------------------------------------------------------- the tree
def tree_diagram():
    names = ("root", "etc", "app.conf")
    ns = VGroup(*[box(n, 2.4, 0.75, GREEN, size=22) for n in names]).arrange(DOWN, buff=1.0)
    return ns


def tree_arrows(ns):
    strong, weak = VGroup(), VGroup()
    for i in range(2):
        a, b = ns[i], ns[i + 1]
        strong.add(Arrow(a.get_bottom() + LEFT * 0.5, b.get_top() + LEFT * 0.5, buff=0.05, color=GREEN, stroke_width=4))
        weak.add(Arrow(b.get_top() + RIGHT * 0.5, a.get_bottom() + RIGHT * 0.5, buff=0.05, color=PURPLE, stroke_width=3))
    return strong, weak


class TreeDesign(Sec):
    SID = "tree_design"

    def body(self):
        t = title("A tree with parent links")
        ns = tree_diagram()
        node = rs(src("tree.rs", "struct Node", "}"), 19, head="demo/tree.rs (excerpt)")
        bad = chip("both links Rc: parent and child keep each other alive", RED, 19)
        wk = chip("Weak: points at the block, does not keep the value alive", PURPLE, 19)
        own = chip("ownership flows down (Rc); links up are Weak", GREEN, 19)
        rc_ = chip("RefCell: links change after the shared nodes exist", YELLOW, 19)
        right = VGroup(node, bad, wk, own, rc_).arrange(DOWN, buff=0.2)
        fit(VGroup(ns, right).arrange(RIGHT, buff=1.4))
        strong, weak = tree_arrows(ns)
        sl = T("Rc", 18, GREEN).next_to(strong[0], LEFT, buff=0.1)
        wl = T("Weak", 18, PURPLE).next_to(weak[0], RIGHT, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(ns), [GrowArrow(s) for s in strong], [GrowArrow(w) for w in weak])
        self.L(1, up(bad))
        self.L(2, up(wk), FadeIn(wl), Indicate(weak, color=PURPLE))
        self.L(3, up(own), FadeIn(sl))
        self.L(4, FadeIn(node))
        self.L(5, up(rc_), Create(x := hl(VGroup(*node.lines[2:4]), YELLOW)))


class TreeCode(Sec):
    SID = "tree_code"

    def body(self):
        t = title("add_child and path")
        add = rs(src("tree.rs", "fn add_child", "}"), 18, head="demo/tree.rs (excerpt)")
        pth = rs(src("tree.rs", "fn path", "parts.join"), 18, head="demo/tree.rs (excerpt)")
        opt = chip("upgrade() -> Option<Rc<Node>>: check before you follow", GREEN, 20)
        wn = chip("Weak::new() does not allocate: std uses a sentinel address", BLUE, 20)
        fit(VGroup(add, pth, VGroup(opt, wn).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(add))
        self.L(1, Create(x := hl(add.lines[1], PURPLE)))
        self.L(2, Transform(x, hl(add.lines[2], GREEN)))
        self.L(3, FadeIn(pth), Transform(x, hl(VGroup(pth.lines[2], pth.lines[5]), BLUE)))
        self.L(4, FadeOut(x), up(opt))
        self.L(5, up(wn))


class TreeRun(Sec):
    SID = "tree_run"

    def body(self):
        t = title("The tree, run")
        a = tm(cmd("./tree"), 18)
        ns = tree_diagram()
        g = VGroup(a, ns).arrange(RIGHT, buff=1.0)
        fit(g)
        strong, weak = tree_arrows(ns)
        reveal(a, 1)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(ns), FadeIn(strong), FadeIn(weak), show(a, 1, 2), Create(x := hl(a.lines[1], BLUE)))
        self.L(1, show(a, 2, 3), Transform(x, hl(a.lines[2], BLUE)))
        self.L(2, show(a, 3, 4), Transform(x, hl(a.lines[3], BLUE)))
        self.L(3, show(a, 4, 5), Transform(x, hl(a.lines[4], GREEN)))
        self.L(4, show(a, 5, 8), Transform(x, hl(VGroup(*a.lines[6:8]), RED)),
               [FadeOut(ns[0]), FadeOut(ns[1]), FadeOut(strong), FadeOut(weak)])
        self.L(5, show(a, 8, len(a.lines)), Transform(x, hl(VGroup(*a.lines[8:]), GREEN)))


class Cycle(Sec):
    SID = "cycle"

    def body(self):
        t = title("The leak: a strong parent link")
        c = rs(src("cycle.rs", "*etc.parent.borrow_mut()", "root.children"), 17, head="demo/cycle.rs (excerpt)")
        a = tm(cmd("./cycle"), 17)
        vg1 = "valgrind --leak-check=full ./cycle 2>&1 | grep -E 'definitely|indirectly|ERROR SUMMARY' | sed 's/^==[0-9]*== //'"
        vg2 = "valgrind --leak-check=full ./tree 2>&1 | grep -E 'in use at exit|ERROR SUMMARY' | sed 's/^==[0-9]*== //'"
        b = tm(["$ valgrind --leak-check=full ./cycle 2>&1 | grep ... (shortened)"] + run(vg1)[1:3], 16, head=ENV + "  (shortened: grep and sed filters)")
        d = tm(["$ valgrind --leak-check=full ./tree 2>&1 | grep ... (shortened)"] + run(vg2)[:1], 16, head=ENV + "  (shortened: grep and sed filters)")
        safe = chip("no warning: leaks are not undefined behaviour; Rust prevents dangling, not leaks", YELLOW, 19)
        fit(VGroup(c, a, b, d, safe).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(a), Create(x := hl(a.lines[1], BLUE)))
        self.L(2, Transform(x, hl(VGroup(*a.lines[2:4]), RED)))
        self.L(3, FadeIn(b), Transform(x, hl(VGroup(*b.lines[1:3]), RED)))
        self.L(4, FadeIn(d), Transform(x, hl(d.lines[1], GREEN)))
        self.L(5, FadeOut(x), up(safe))


# ---------------------------------------------------------------- choosing
class Choose(Sec):
    SID = "choose"

    def body(self):
        t = title("Which one?")
        rows = [("one owner, on the heap", "Box", "unique_ptr", GREEN),
                ("several owners, one thread / threads", "Rc / Arc", "shared_ptr (always atomic)", BLUE),
                ("a link that must not keep its target alive", "Weak", "weak_ptr", PURPLE),
                ("mutate through shared access", "Cell, RefCell / Mutex, RwLock, atomics", "mutable, mutex", YELLOW)]
        g = VGroup()
        for need, rust, cpp, col in rows:
            g.add(VGroup(chip(need, DIM, 19), chip(rust, col, 20), chip("C++: " + cpp, DIM, 18)).arrange(RIGHT, buff=0.2))
        for r in g:
            r[0][0].stretch_to_fit_width(5.6)
            r.arrange(RIGHT, buff=0.2)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        first = chip("first choice: plain ownership and borrowing, which are free", GREEN, 21)
        fit(VGroup(g, first).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3, up(g[2]))
        self.L(4, up(g[3]))
        self.L(5, up(first))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = chips(["Box: one owner, one pointer; recursive types and trait objects",
                       "Rc: count next to the value; clone bumps it; not Send. Arc: atomic counts",
                       "Rc and Arc share; Cell and RefCell mutate (RefCell panics at run time)",
                       "Weak breaks cycles; upgrade() gives an Option; strong cycles leak, safely"], BLUE, 20)
        nxt = chip("next in Rust: rust07, Send, Sync, Mutex, channels, scoped threads", PURPLE, 21)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, up(items[i]))
        self.L(5, up(nxt))
