"""arch08 scenes. Terminal and disassembly panels are read from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, x86-64, gcc 13.3, clang 18.1, gdb 15); tabs are
expanded and panels marked "shortened" leave lines out. C and assembly source panels are
read from the demo files. Stack diagrams are drawn from the addresses in that output."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term,
    title,
)

X86 = "objdump -d -M intel, gcc 13.3 -O2  # shortened"
ARM = "llvm-objdump-18 -d, clang 18 -O2, AArch64  # shortened"
GDB = "gdb -q -batch -x step.gdb ./step  # shortened"
VPS = "bash  (small VPS: Ubuntu 24.04, x86-64)"
TOP, BOT = 2.55, -2.5
OUT = [l.expandtabs(8) for l in Path("demo/out.txt").read_text(encoding="utf-8").splitlines()]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def sect(n):
    """Lines of demo section n ('--- n. ...')."""
    a = next(i for i, l in enumerate(OUT) if l.startswith(f"--- {n}. "))
    b = next((i for i, l in enumerate(OUT) if i > a and l.startswith(f"--- {n + 1}. ")), len(OUT))
    return OUT[a + 1:b]


def fn(n, name, nth=0):
    """Disassembly of one function from section n, without padding nops and relocations."""
    s = sect(n)
    a = [i for i, l in enumerate(s) if l.endswith(f"<{name}>:")][nth]
    res = []
    for l in s[a:]:
        if not l.strip():
            break
        if "nop" in l or "R_X86" in l:
            continue
        res.append(l)
    return res


def grab(lines, *subs):
    """The first line containing each substring, in the given order."""
    return [next(l for l in lines if s in l) for s in subs]


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def src(name, first=None, last=None):
    ls = Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if first is None:
        return ls
    a = at(ls, first)
    return ls[a:at(ls, last, a) + 1]


def asm(lines, size=18, head=X86):
    return code(lines, size, head=head, language="nasm")


def c_(lines, size=18, head=None):
    return code(lines, size, head=head, language="c")


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def rows(items, w=11.0, h=0.8, size=21, buff=0.2):
    return VGroup(*[box(a, w, h, c, size=size, sub=b) for a, b, c in items]).arrange(DOWN, buff=buff)


def regs(names, color, w=1.0, h=0.62, size=20):
    g = VGroup()
    for n in names:
        r = Rectangle(width=w, height=h, color=color, fill_color=PANEL, fill_opacity=1)
        g.add(VGroup(r, T(n, size, mono=True).move_to(r)))
    return g.arrange(RIGHT, buff=0.08)


def labelled(name, g, color=DIM, w=3.4):
    """Label in a fixed-width column on the left of g."""
    lab = T(name, 21, color)
    pad = Rectangle(width=w, height=0.5, stroke_width=0, fill_opacity=0)
    lab.move_to(pad, aligned_edge=LEFT)
    return VGroup(VGroup(pad, lab), g).arrange(RIGHT, buff=0.2)


def stack(slots, w=3.6, h=0.55, size=18):
    """Stack slots, high addresses first: (address label, content, colour)."""
    g = VGroup()
    for addr, text, col in slots:
        r = Rectangle(width=w, height=h, color=col, fill_color=PANEL, fill_opacity=1)
        t = T(text, size).move_to(r)
        a = T(addr, size - 2, DIM, mono=True).next_to(r, LEFT, buff=0.15)
        g.add(VGroup(r, t, a))
    for i in range(1, len(g)):
        g[i].shift(g[i - 1][0].get_bottom() - g[i][0].get_top())
    return g


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE  ·  08", 20, BLUE, weight="BOLD")
        big = T("Calling conventions", 60, weight="BOLD")
        sub = T("and the stack", 30, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        q = VGroup(*[chip(s, YELLOW, 20) for s in ("where do arguments go?", "where is the result?", "which registers survive?")]).arrange(RIGHT, buff=0.25)
        con = chip("a contract between compilers, not a hardware rule", PURPLE, 21)
        two = VGroup(chip("System V AMD64: Linux on x86-64", GREEN, 20), chip("AAPCS64: 64-bit ARM", GREEN, 20)).arrange(RIGHT, buff=0.25)
        demo = VGroup(chip("step a call in GDB", BLUE, 20), chip("walk the stack", BLUE, 20), chip("break the contract, twice", RED, 20)).arrange(RIGHT, buff=0.25)
        env = T("small VPS  ·  gcc 13.3, gdb 15  ·  ARM code compiled with clang 18, not run", 20, GREEN)
        fit(VGroup(card, bar, q, con, two, demo, env).arrange(DOWN, buff=0.25), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], FadeIn(sub), GrowFromEdge(bar, LEFT))
        self.L(1, LaggedStart(*[up(c) for c in q], lag_ratio=0.5, run_time=3.0))
        self.L(2, up(con))
        self.L(3, LaggedStart(*[up(c) for c in two], lag_ratio=0.5, run_time=2.0))
        self.L(4, LaggedStart(*[up(c) for c in demo], lag_ratio=0.5, run_time=3.0))
        self.L(5, up(env))


# ---------------------------------------------------------------- why
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Two sides, compiled separately")
        a = box("your program", 3.6, 1.1, BLUE, size=23, sub="gcc, today")
        b = box("libc: printf", 3.6, 1.1, PURPLE, size=23, sub="someone else, some time ago")
        pair = VGroup(a, b).arrange(RIGHT, buff=2.6)
        decl = code(["int printf(const char *format, ...);"], 22, head="all the caller's compiler sees", language="c")
        abi = box("the ABI", 8.0, 0.9, YELLOW, size=24, sub="application binary interface: the written rules")
        ffi = chip("Rust, Go, Python call C: they follow the C convention at the border", GREEN, 20)
        inn = chip("inside one file: inline, or a private convention for static functions", DIM, 20)
        fit(VGroup(pair, decl, abi, ffi, inn).arrange(DOWN, buff=0.28))
        ar = arrow(a, b, how="right", color=YELLOW)
        lab = T("call", 20, YELLOW).next_to(ar, UP, buff=0.05)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, GrowArrow(ar), FadeIn(lab))
        self.L(2, FadeIn(decl))
        self.L(3, up(abi))
        self.L(4, up(ffi))
        self.L(5, up(inn))


# ---------------------------------------------------------------- argument registers
class ArgsRegs(Sec):
    SID = "args_regs"

    def body(self):
        t = title("Arguments travel in registers")
        x = labelled("x86-64 integers", regs(["rdi", "rsi", "rdx", "rcx", "r8", "r9"], BLUE), BLUE)
        a = labelled("ARM64 integers", regs([f"x{i}" for i in range(8)], GREEN), GREEN)
        xf = labelled("x86-64 floating point", regs(["xmm0", "xmm1", "...", "xmm7"], BLUE), BLUE)
        af = labelled("ARM64 floating point", regs(["v0", "v1", "...", "v7"], GREEN), GREEN)
        r = labelled("result", regs(["rax", "xmm0"], BLUE), YELLOW)
        r2 = regs(["x0", "d0"], GREEN)
        r2.next_to(r, RIGHT, buff=0.5)
        res = VGroup(r, r2)
        st = chip("everything else: on the stack", RED, 21)
        body = VGroup(x, a, xf, af, res)
        body.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(VGroup(body, st).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(x[0]), LaggedStart(*[up(c) for c in x[1]], lag_ratio=0.6, run_time=4.0))
        self.L(2, FadeIn(a[0]), LaggedStart(*[up(c) for c in a[1]], lag_ratio=0.3, run_time=2.0))
        self.L(3, FadeIn(xf), FadeIn(af))
        self.L(4, FadeIn(r), FadeIn(r2))
        self.L(5, up(st))


# ---------------------------------------------------------------- args on x86
class ArgsX86(Sec):
    SID = "args_x86"

    def body(self):
        t = title("Eight arguments on x86-64")
        s = c_(["return sum8(1, 2, 3, 4, 5, 6, 7, 8) + 1;"], 19, head="demo/args.c, caller (excerpt)")
        cl, sl = fn(1, "caller"), fn(1, "sum8")
        c = asm(cl, 18)
        d = asm(sl, 18)
        st = stack([("rsp+16", "8", PURPLE), ("rsp+8", "7", PURPLE), ("rsp", "return address", RED)], w=2.6)
        cap = T("stack on entry to sum8", 17, DIM).next_to(st, DOWN, buff=0.15)
        right = VGroup(d, VGroup(st, cap)).arrange(DOWN, buff=0.3)
        fit(VGroup(s, VGroup(c, right).arrange(RIGHT, buff=0.5, aligned_edge=UP)).arrange(DOWN, buff=0.2))
        C = lambda x: c.lines[at(cl, x)]
        S = lambda x: d.lines[at(sl, x)]
        self.add(t)
        self.L(0, FadeIn(s), FadeIn(c))
        self.L(1, Create(h := hl(VGroup(C("edi"), C("esi"), C("edx"), C("ecx"), C("r8d"), C("r9d")), BLUE)))
        self.L(2, Transform(h, hl(C("edi"), YELLOW)))
        self.L(3, Transform(h, VGroup(hl(C("push   0x8"), PURPLE), hl(C("push   0x7"), PURPLE))))
        self.L(4, FadeOut(h), FadeIn(d), Create(g := hl(VGroup(S("rsp+0x8"), S("rsp+0x10")), PURPLE)))
        self.L(5, FadeIn(st), FadeIn(cap), Indicate(st[2], color=RED))
        self.L(6, Transform(g, hl(VGroup(C("pop    rdx"), C("pop    rcx")), PURPLE)))


# ---------------------------------------------------------------- args on ARM
class ArgsArm(Sec):
    SID = "args_arm"

    def body(self):
        t = title("The same C file on 64-bit ARM")
        cl, sl = fn(2, "caller"), fn(2, "sum8")
        c, d = asm(cl, 18, ARM), asm(sl, 18, ARM)
        n = chip("no stack arguments", GREEN, 20)
        n2 = chip("x29 = frame pointer,  x30 = link register", YELLOW, 20)
        n3 = chip("bl 0x54: placeholder, the linker patches it", DIM, 20)
        right = VGroup(d, n, n2, n3).arrange(DOWN, buff=0.22)
        fit(VGroup(c, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        C = lambda x: c.lines[at(cl, x)]
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(VGroup(C("w0,"), C("w7,")), GREEN)), up(n))
        self.L(2, FadeIn(d))
        self.L(3, Transform(h, VGroup(hl(C("stp"), YELLOW), hl(C("ldp"), YELLOW))))
        self.L(4, up(n2))
        self.L(5, Transform(h, hl(C("bl "), DIM)), up(n3))


# ---------------------------------------------------------------- link register
class LinkRegister(Sec):
    SID = "link_register"

    def body(self):
        t = title("Where is the return address?")
        xh = T("x86-64", 26, BLUE, weight="BOLD")
        x1 = box("call f", 5.4, 1.0, BLUE, size=24, sub="push the return address, then jump")
        x2 = box("ret", 5.4, 1.0, BLUE, size=24, sub="pop it from the stack, then jump")
        ah = T("ARM64", 26, GREEN, weight="BOLD")
        a1 = box("bl f", 5.4, 1.0, GREEN, size=24, sub="x30 = return address, then jump")
        a2 = box("ret", 5.4, 1.0, GREEN, size=24, sub="jump to x30")
        L_ = VGroup(xh, x1, x2).arrange(DOWN, buff=0.25)
        R_ = VGroup(ah, a1, a2).arrange(DOWN, buff=0.25)
        n1 = chip("leaf function: x30 stays untouched, no stack needed", GREEN, 20)
        n2 = chip("nested call: stp x29, x30 saves it first", YELLOW, 20)
        n3 = chip("either way it ends up in stack memory: a buffer overflow can reach it", RED, 20)
        fit(VGroup(VGroup(L_, R_).arrange(RIGHT, buff=0.7), n1, n2, n3).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(xh), up(x1), up(x2))
        self.L(1, FadeIn(ah), up(a1))
        self.L(2, up(a2))
        self.L(3, up(n1))
        self.L(4, up(n2))
        self.L(5, up(n3))


# ---------------------------------------------------------------- mixed kinds
class Mixed(Sec):
    SID = "mixed"

    def body(self):
        t = title("Integers and doubles count separately")
        s = c_(src("args.c", "double scale", "return n") + ["}"], 20, head="demo/args.c (excerpt)")
        m = VGroup(chip("n -> rdi / x0", BLUE, 21), chip("x -> xmm0 / d0", PURPLE, 21), chip("y -> xmm1 / d1", PURPLE, 21)).arrange(RIGHT, buff=0.3)
        xl, al = fn(1, "scale"), fn(2, "scale")
        x, a = asm(xl, 18), asm(al, 18, ARM)
        tip = chip("in a debugger: count only the arguments of the same kind", YELLOW, 20)
        fit(VGroup(s, m, VGroup(x, a).arrange(RIGHT, buff=0.4, aligned_edge=UP), tip).arrange(DOWN, buff=0.27))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, LaggedStart(*[up(c) for c in m], lag_ratio=0.8, run_time=4.0))
        self.L(2, FadeIn(x), Create(h := hl(VGroup(x.lines[at(xl, "cvtsi2sd")], x.lines[at(xl, "addsd")]), BLUE)))
        self.L(3, FadeOut(h), FadeIn(a), Create(hl(a.lines[at(al, "fmadd")], GREEN)))
        self.L(4, up(tip))


# ---------------------------------------------------------------- variadic
class Variadic(Sec):
    SID = "variadic"

    def body(self):
        t = title("printf and the al register")
        s = c_(src("variadic.c", "void ints", "void doubles"), 19, head="demo/variadic.c (excerpt)")
        il, dl = fn(9, "ints"), fn(9, "doubles")
        i, d = asm(il, 18), asm(dl, 18)
        n1 = chip("al = number of vector registers used: an upper bound, 0 to 8", BLUE, 20)
        n2 = chip("xor eax, eax before a printf call = \"no floating point arguments\"", GREEN, 20)
        n3 = chip("handwritten assembly: do not forget it", RED, 20)
        fit(VGroup(s, VGroup(i, d).arrange(RIGHT, buff=0.4, aligned_edge=UP), n1, n2, n3).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(i), FadeIn(d))
        a = hl(i.lines[at(il, "xor")], GREEN)
        b = hl(d.lines[at(dl, "0x2")], YELLOW)
        self.L(2, Create(a), Create(b))
        self.L(3, up(n1))
        self.L(4, up(n2))
        self.L(5, up(n3))


# ---------------------------------------------------------------- structs
class Structs(Sec):
    SID = "structs"

    def body(self):
        t = title("Returning structs")
        s = c_(src("structs.c", "struct pair {", "struct big  {"), 19, head="demo/structs.c (excerpt)")
        px, pa = asm(fn(3, "make_pair"), 17), asm(fn(3, "make_pair", 1), 17, ARM)
        bl, bal = fn(3, "make_big"), fn(3, "make_big", 1)
        bx, ba = asm(bl, 17), asm(bal, 17, ARM)
        r1 = VGroup(px, pa).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        r2 = VGroup(bx, ba).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        n = chip("C++: non-trivial copy constructor or destructor = always through memory", YELLOW, 19)
        fit(VGroup(s, r1, r2, n).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(px), Create(h := hl(s.lines[0], GREEN)))
        self.L(2, FadeIn(pa))
        self.L(3, Transform(h, hl(s.lines[1], RED)))
        self.L(4, FadeOut(h), FadeIn(bx), Create(g := hl(VGroup(bx.lines[at(bl, "xmm0,rsi")], bx.lines[at(bl, "rax,rdi")]), PURPLE)))
        self.L(5, FadeIn(ba), Transform(g, hl(ba.lines[at(bal, "[x8]")], PURPLE)))
        self.L(6, up(n))


# ---------------------------------------------------------------- saved registers
class Saved(Sec):
    SID = "saved"

    def body(self):
        t = title("Which registers survive a call?")
        v = box("caller-saved (volatile)", 6.0, 1.0, RED, size=23, sub="the callee may overwrite them")
        k = box("callee-saved", 6.0, 1.0, GREEN, size=23, sub="use one? put the old value back")
        top = VGroup(v, k).arrange(RIGHT, buff=0.4)
        x = labelled("x86-64 callee-saved", regs(["rbx", "rbp", "r12", "r13", "r14", "r15", "rsp"], BLUE), BLUE)
        xn = T("no vector register is preserved", 18, DIM)
        a = labelled("ARM64 callee-saved", regs(["x19", "...", "x28", "x29", "sp"], GREEN), GREEN)
        an = T("and the low 64 bits of v8 to v15", 18, DIM)
        n = chip("value needed after a call -> callee-saved;  short-lived -> volatile", YELLOW, 20)
        fit(VGroup(top, x, xn, a, an, n).arrange(DOWN, buff=0.27))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(v))
        self.L(2, up(k))
        self.L(3, FadeIn(x), FadeIn(xn))
        self.L(4, FadeIn(a), FadeIn(an))
        self.L(5, up(n))


# ---------------------------------------------------------------- clobber
class Clobber(Sec):
    SID = "clobber"

    def body(self):
        t = title("Breaking the promise")
        s = c_(src("clobber_main.c", "long total", "return start") + ["}"], 17, head="demo/clobber_main.c (excerpt)")
        sec = sect(7)
        dl = [l for l in sec if l.startswith("    11")]
        d = asm(dl, 17, "objdump -M intel --disassemble=total clobber")
        al = src("clobber.S", "bad_twice:", "pop  rbx") + ["    ret"]
        a = asm(al, 17, "demo/clobber.S (excerpt)")
        o = term(["$ ./clobber"] + [l for l in sec if l.startswith(("good:", "bad:"))], 19, head=VPS)
        n = chip("7 + 14: start was overwritten in rbx", RED, 20)
        n2 = chip("no crash, no warning, just a wrong number", YELLOW, 20)
        left = VGroup(s, d).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        right = VGroup(a, o, n, n2).arrange(DOWN, buff=0.2)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        A = lambda x: a.lines[at(al, x)]
        g = at(al, "good_twice:")
        self.add(t)
        self.L(0, FadeIn(s), Create(h := hl(s.lines[2], YELLOW)))
        self.L(1, FadeIn(d), Transform(h, VGroup(hl(d.lines[at(dl, "push   rbx")], GREEN), hl(d.lines[at(dl, "rbx,rsi")], YELLOW),
                                                hl(d.lines[at(dl, "pop    rbx")], GREEN))))
        self.L(2, FadeOut(h), FadeIn(a))
        self.L(3, Create(q := VGroup(hl(A("push rbx"), GREEN), hl(A("pop  rbx"), GREEN))), Indicate(VGroup(*a.lines[0:g]), color=RED))
        self.L(4, FadeIn(o), Transform(q, VGroup(hl(o.lines[1], GREEN), hl(o.lines[2], RED))))
        self.L(5, up(n))
        self.L(6, up(n2))


# ---------------------------------------------------------------- stack frame
class StackFrame(Sec):
    SID = "stack_frame"

    def body(self):
        t = title("A stack frame")
        st = stack([("rbp+16", "stack arguments", PURPLE), ("rbp+8", "return address", RED),
                    ("rbp", "caller's saved rbp", YELLOW), ("rbp-8", "local variable", BLUE),
                    ("...", "more locals", BLUE), ("rsp", "lowest used byte", BLUE)], w=4.0, h=0.62, size=20)
        hi = T("high addresses", 17, DIM).next_to(st[0][0], UP, buff=0.12)
        lo = T("the stack grows down", 17, DIM).next_to(st[5][0], DOWN, buff=0.12)
        left = VGroup(hi, st, lo)
        pro = asm(["push   rbp", "mov    rbp,rsp", "sub    rsp,0x20      ; room for locals"], 21, "prologue (hand-written)")
        epi = asm(["leave                ; rsp = rbp, pop rbp", "ret"], 21, "epilogue (hand-written)")
        own = chip("one frame per active call", GREEN, 20)
        right = VGroup(own, pro, epi).arrange(DOWN, buff=0.4)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.9))
        self.add(t)
        self.L(0, FadeIn(hi), FadeIn(lo), FadeIn(st[5]))
        self.L(1, up(own))
        self.L(2, FadeIn(pro), Create(h := hl(VGroup(*pro.lines[0:2]), YELLOW)))
        self.L(3, FadeIn(st[3]), FadeIn(st[4]), FadeIn(st[2]), FadeIn(st[1]))
        self.L(4, FadeIn(st[0]))
        self.L(5, FadeOut(h), FadeIn(epi))


# ---------------------------------------------------------------- GDB
G = sect(4)
G0 = G[at(G, "gdb -q"):]


def after(marker, *subs):
    k = at(G0, marker)
    return grab(G0[k:], *subs)


G1 = after("--- step to the call", "=> 0x", "rdi=10", "rsp=")
G2 = after("--- stepi: the call", "=> 0x", "rsp=", "0x7ff")
G2[2] = next(l for l in G0[at(G0, "--- stepi: the call"):] if l.startswith("0x7ff"))
G3 = after("--- stepi 3", "=> 0x", "rsp=")
G3.append(next(l for l in G0[at(G0, "--- stepi 3"):] if l.startswith("0x7ff")))
G4 = after("--- step to the ret", "=> 0x", "rax=")
G4.append(next(l for l in G0[at(G0, "--- step to the ret"):] if l.startswith("0x7ff")))
G5 = after("--- stepi: the ret", "=> 0x", "rax=")


class GdbCall(Sec):
    SID = "gdb_call"

    def body(self):
        t = title("Stepping through a call")
        s = c_(src("step.c", "long add3", "return t"), 18, head="demo/step.c (excerpt)")
        a = asm(G1, 18, GDB)
        b = asm(G2, 18, "after one stepi  # shortened")
        left = VGroup(s, a, b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        st = stack([("...3c0", "main's frame", DIM), ("...3b8", "main+32", RED)], w=2.6)
        cap = T("rsp moved down by 8", 18, YELLOW).next_to(st, DOWN, buff=0.2)
        n = chip("call = push + jump", GREEN, 21).next_to(cap, DOWN, buff=0.35)
        fit(VGroup(left, VGroup(st, cap, n)).arrange(RIGHT, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1, FadeIn(a), Create(h := hl(a.lines[1], BLUE)))
        self.L(2, Transform(h, hl(a.lines[2], YELLOW)), FadeIn(st[0]))
        self.L(3, FadeIn(b), Transform(h, hl(b.lines[1], YELLOW)), FadeIn(cap))
        self.L(4, Transform(h, hl(b.lines[2], RED)), FadeIn(st[1]))
        self.L(5, up(n))


class GdbFrame(Sec):
    SID = "gdb_frame"

    def body(self):
        t = title("Prologue, result, return")
        a = asm(G3, 18, "after endbr64, push rbp, mov rbp,rsp  # shortened")
        b = asm(G4, 18, "at the ret  # shortened")
        c = asm(G5, 18, "after the ret  # shortened")
        left = VGroup(a, b, c).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        st = stack([("...3c0", "main's frame", DIM), ("...3b8", "main+32", RED), ("...3b0", "main's rbp", YELLOW)], w=2.6)
        fit(VGroup(left, st).arrange(RIGHT, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(st))
        self.L(1, Create(h := hl(a.lines[1], YELLOW)))
        self.L(2, Transform(h, hl(a.lines[2], RED)), Indicate(VGroup(st[1], st[2]), color=YELLOW))
        self.L(3, FadeIn(b), Transform(h, hl(b.lines[1], GREEN)))
        self.L(4, Transform(h, hl(b.lines[2], RED)), st[2].animate.set_opacity(0.25))
        self.L(5, FadeIn(c), Transform(h, hl(VGroup(*c.lines[0:2]), GREEN)), st[1].animate.set_opacity(0.25))


# ---------------------------------------------------------------- walk
class Walk(Sec):
    SID = "walk"

    def body(self):
        t = title("A backtrace by hand")
        s = c_(src("walk.c", "struct frame {", "};") + src("walk.c", "__attribute__((noinline)) void walk", "f = f->up;"), 16, head="demo/walk.c (excerpt)")
        sec = sect(5)
        w = term(["$ ./walk"] + [l for l in sec if l.startswith("#")], 17, head=VPS + "  # shortened")
        m = term(["$ nm -n walk | grep -E ..."] + [l for l in sec if " T " in l and not l.startswith("$")], 17, head=VPS + "  # shortened")
        right = VGroup(w, m).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        n1 = chip("profilers do this: fast, but every function must keep rbp", YELLOW, 19)
        n2 = chip("-O2: rbp is a general register; debuggers use unwind tables", BLUE, 19)
        n3 = chip("Ubuntu 24.04 packages: built with frame pointers (as far as I know)", DIM, 19)
        fit(VGroup(VGroup(s, right).arrange(RIGHT, buff=0.35, aligned_edge=UP), n1, n2, n3).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(s), Create(h := hl(VGroup(*s.lines[0:4]), YELLOW)))
        self.L(2, FadeIn(w), Transform(h, hl(VGroup(*w.lines[1:4]), BLUE)))
        self.L(3, FadeIn(m), Transform(h, hl(VGroup(*m.lines[2:5]), GREEN)))
        self.L(4, FadeOut(h), up(n1))
        self.L(5, up(n2))
        self.L(6, up(n3))


# ---------------------------------------------------------------- red zone
class RedZone(Sec):
    SID = "red_zone"

    def body(self):
        t = title("The red zone")
        l1, l2 = fn(6, "leaf"), fn(6, "leaf", 1)
        a = asm(l1, 17)
        b = asm(l2, 17, "the same, with -mno-red-zone  # shortened")
        left = VGroup(a, b).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        st = stack([("rsp", "return address", RED), ("rsp-8", "y", YELLOW), ("rsp-16", "x", YELLOW),
                    ("...", "red zone: 128 bytes", GREEN), ("rsp-128", "end of the red zone", GREEN), ("below", "signal handler frame", PURPLE)], w=3.6, h=0.5)
        fit(VGroup(left, st).arrange(RIGHT, buff=0.6), bottom=-1.75)
        n1 = chip("kernel: -mno-red-zone, interrupts push at rsp", RED, 19)
        n2 = chip("Windows x64: none", DIM, 19)
        VGroup(n1, n2).arrange(RIGHT, buff=0.3).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(h := hl(VGroup(*a.lines[1:3]), YELLOW)), FadeIn(st[0:3]))
        self.L(2, FadeIn(st[3:5]))
        self.L(3, FadeIn(st[5]))
        self.L(4, FadeOut(h), FadeIn(b), Create(VGroup(hl(b.lines[at(l2, "sub ")], RED), hl(b.lines[at(l2, "add ")], RED))))
        self.L(5, up(n1))
        self.L(6, up(n2))


# ---------------------------------------------------------------- alignment
class Align(Sec):
    SID = "align"

    def body(self):
        t = title("rsp must be a multiple of 16")
        al = src("align.S", "call_aligned:", "call show               #") + ["    ret"]
        a = asm(al, 17, "demo/align.S (excerpt)")
        sec = sect(8)
        k = at(sec, "$ ./align")
        o = term(sec[k:at(sec, "Segmentation", k) + 1], 17, head=VPS)
        g = asm(grab(sec, "=> 0x", "$1 ="), 17, "gdb ./align: x/i $pc, p $rsp  # shortened")
        rule = chip("at a call: rsp = 16n;  at function entry: rsp = 16n + 8", BLUE, 20)
        math = chip("...3c0 - 0x18 = ...3a8: not a multiple of 16", RED, 20)
        arm = chip("ARM64: SP mod 16 = 0, checked by the hardware", GREEN, 20)
        mid = VGroup(a, o).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        fit(VGroup(rule, mid, g, math, arm).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(rule))
        self.L(2, Indicate(rule, color=BLUE))
        self.L(3, FadeIn(a), Create(h := VGroup(hl(a.lines[at(al, "sub ")], GREEN), hl(a.lines[at(al, "against")], RED))))
        self.L(4, FadeIn(o), Transform(h, VGroup(hl(o.lines[2], GREEN), hl(o.lines[4], RED))))
        self.L(5, FadeIn(g), up(math))
        self.L(6, Indicate(g.lines[0], color=RED))
        self.L(7, up(arm))


# ---------------------------------------------------------------- Windows
class Windows(Sec):
    SID = "windows"

    def body(self):
        t = title("Same chip, other contracts")
        a = labelled("Linux functions", regs(["rdi", "rsi", "rdx", "rcx", "r8", "r9"], BLUE), BLUE)
        w = labelled("Windows functions", regs(["rcx", "rdx", "r8", "r9"], PURPLE), PURPLE)
        s = labelled("Linux system calls", regs(["rdi", "rsi", "rdx", "r10", "r8", "r9"], YELLOW), YELLOW)
        n1 = chip("Windows: the caller reserves a shadow store for these four", PURPLE, 20)
        n2 = chip("Windows: rdi and rsi are callee-saved", PURPLE, 20)
        n3 = chip("same instruction set, different contract", RED, 21)
        g = VGroup(a, w, n1, n2, n3, s).arrange(DOWN, buff=0.28)
        for r in (w, s):
            r.align_to(a, LEFT)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(w))
        self.L(2, up(n1))
        self.L(3, up(n2))
        self.L(4, up(n3))
        self.L(5, FadeIn(s), Indicate(s[1][3], color=RED))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = rows([("a contract", "enforced by nobody but the two sides", DIM),
                  ("rdi rsi rdx rcx r8 r9 -> rax      x0..x7 -> x0", "registers first, then the stack", BLUE),
                  ("callee-saved: rbx rbp r12-r15      x19-x29", "restore them, or an innocent function breaks", GREEN),
                  ("return address: on the stack      in x30", "nested calls save x30", RED),
                  ("rbp chain, red zone, rsp = 16n at every call", "movaps crash: check the alignment", YELLOW)], w=11.5, h=0.8, size=20, buff=0.15)
        nx = chip("Next in architecture  ·  arch09: SIMD basics", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.25))
        self.add(t)
        for i in range(5):
            self.L(i, up(g[i]))
        self.L(5, up(nx))
        self.L(6, 0.3)
