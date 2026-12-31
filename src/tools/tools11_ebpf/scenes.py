"""tools11 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
kernel 6.8, clang 18.1.3). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, clang 18.1.3)"
TOP, BOT = 2.5, -2.45


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def stack(*ms, buff=0.4, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def hide(p, start=1):
    for ln in p.lines[start:]:
        ln.set_opacity(0)


def show(p, a, b=None):
    return VGroup(*p.lines[a:b or a + 1]).animate.set_opacity(1)


class S(Sec):
    def play_all(self, n, steps):
        """n sentences; steps maps a sentence number to its animations (none = just listen)."""
        for k in range(n):
            self.L(k, *steps.get(k, ()))


class Intro(S):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  11", 20, BLUE, weight="BOLD")
        big = T("eBPF: small programs in the kernel", 50, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        progs = row(*[box(n, 2.3, 0.8, DIM, size=22) for n in ("browser", "editor", "backup", "???")], buff=0.5)
        k = box("the kernel sees everything", 10.7, 0.9, YELLOW, size=26)
        fit(stack(kick, big, bar, progs, k, buff=0.45), top=3.3)
        self.play_all(9, {
            0: [[FadeIn(kick), Write(big, run_time=1.2)]],
            1: [FadeIn(progs)],
            5: [FadeIn(k)],
            8: [GrowFromEdge(bar, LEFT)],
        })


class Danger(S):
    SID = "danger"

    def body(self):
        t = title("Code inside the kernel?")
        a = box("a program crashes", 5.2, 1.4, YELLOW, size=27, sub="start it again", subsize=21)
        b = box("the kernel crashes", 5.2, 1.4, RED, size=27, sub="everything is gone", subsize=21)
        m = box("kernel module", 5.2, 1.1, DIM, size=26, sub="can do anything, nobody checks", subsize=19)
        n = chip("we want the view, without the risk", GREEN, 25)
        fit(stack(row(a, b, buff=1.0), m, n, buff=0.55))
        self.add(t)
        self.play_all(9, {
            2: [FadeIn(a)],
            3: [FadeIn(b)],
            5: [FadeIn(m)],
            8: [up(n)],
        })


class Guest(S):
    SID = "guest"

    def body(self):
        t = title("A note for the chef")
        chef = box("the chef", 3.4, 1.3, YELLOW, size=28, sub="the kernel", subsize=20)
        nt = box("each time you take an egg,\nmake a mark on this sheet", 5.6, 1.4, BLUE, size=24)
        sh = box("| | | | |", 3.0, 1.3, GREEN, size=30, sub="the sheet", subsize=20)
        q = row(chip("short?", FG, 24), chip("safe?", FG, 24), buff=0.6)
        fit(stack(row(nt, chef, sh, buff=0.8), q, buff=0.9))
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(chef)],
            4: [FadeIn(nt)],
            5: [FadeIn(sh)],
            6: [up(q[0], run_time=0.8), up(q[1], run_time=0.8)],
            7: [Indicate(nt, color=GREEN, scale_factor=1.06)],
        })


class Steps(S):
    SID = "steps"

    def body(self):
        t = title("From C to the kernel")
        items = [("your C code", BLUE), ("bytecode", PURPLE), ("the check", YELLOW), ("machine code", GREEN), ("waiting", DIM)]
        bs = row(*[box(n, 2.25, 1.1, c, size=21) for n, c in items], buff=0.45)
        frame = Rectangle(width=8.3, height=2.2, color=DIM, stroke_width=2)
        lab = T("inside the kernel", 22, DIM)
        fit(bs)
        frame.stretch_to_fit_width(bs[4].get_right()[0] - bs[2].get_left()[0] + 0.4)
        frame.move_to([(bs[4].get_right()[0] + bs[2].get_left()[0]) / 2, bs.get_y(), 0])
        lab.next_to(frame, DOWN, buff=0.2)
        ars = [arrow(bs[i], bs[i + 1], how="right", max_tip_length_to_length_ratio=0.4) for i in range(4)]
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(bs[0])],
            2: [[GrowArrow(ars[0]), FadeIn(bs[1])]],
            4: [[Create(frame), FadeIn(lab)]],
            5: [[GrowArrow(ars[1]), FadeIn(bs[2])]],
            6: [[GrowArrow(ars[2]), FadeIn(bs[3])]],
            7: [[GrowArrow(ars[3]), FadeIn(bs[4])]],
        })


class Tiny(S):
    SID = "tiny"

    def body(self):
        t = title("Four lines of bytecode")
        c = code(["long bigger(long a, long b) {", "    if (a > b)", "        return a;", "    return b;", "}"], 23,
                 head="demo/tiny.c", language="c")
        p = term(["$ clang -O2 -target bpf -c tiny.c -o tiny.o",
                  "$ llvm-objdump-18 -d --no-show-raw-insn tiny.o  # shortened",
                  "       0:\tr0 = r1".expandtabs(8),
                  "       1:\tif r0 s> r2 goto +0x1 <LBB0_2>".expandtabs(8),
                  "       2:\tr0 = r2".expandtabs(8),
                  "       3:\texit".expandtabs(8)], 21, head=ENV)
        fit(stack(c, p, buff=0.35))
        hide(p)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(c)],
            2: [FadeIn(p)],
            3: [show(p, 1, 6)],
            5: [Create(h := hl(p.lines[2]))],
            6: [Transform(h, hl(p.lines[3]))],
            7: [Transform(h, hl(p.lines[4]))],
            8: [Transform(h, hl(p.lines[5], GREEN))],
            9: [FadeOut(h)],
        })


class Plan(S):
    SID = "plan"

    def body(self):
        t = title("Who opens all those files?")
        bs = row(box("a file is opened", 3.4, 1.2, BLUE, size=24), box("who was that?", 3.4, 1.2, YELLOW, size=24),
                 box("add one", 3.4, 1.2, GREEN, size=24), buff=1.2)
        n = chip("and back to sleep", DIM, 25)
        fit(stack(bs, n, buff=1.0))
        a = [arrow(bs[i], bs[i + 1], how="right") for i in (0, 1)]
        self.add(t)
        self.play_all(10, {
            3: [FadeIn(bs[0])],
            4: [[GrowArrow(a[0]), FadeIn(bs[1])]],
            5: [[GrowArrow(a[1]), FadeIn(bs[2])]],
            6: [up(n)],
        })


class Map(S):
    SID = "map"

    def body(self):
        t = title("A map: the shared notebook")
        ins = box("our BPF program", 3.4, 1.2, BLUE, size=23, sub="inside the kernel", subsize=18)
        outs = box("a normal program", 3.4, 1.2, GREEN, size=23, sub="outside", subsize=18)
        head = row(box("process", 2.0, 0.6, YELLOW, size=20), box("files", 1.6, 0.6, YELLOW, size=20), buff=0.05)
        rows = VGroup(*[row(box(a, 2.0, 0.55, DIM, size=20), box(b, 1.6, 0.55, DIM, size=20), buff=0.05)
                        for a, b in (("812", "3"), ("1040", "57"), ("2291", "1"))])
        nb = stack(head, *rows, buff=0.05)
        cap = T("example numbers", 18, DIM)
        g = row(ins, stack(nb, cap, buff=0.2), outs, buff=1.5)
        fit(g)
        a1, a2 = arrow(ins, nb, how="right"), arrow(nb, outs, how="right")
        self.add(t)
        self.play_all(11, {
            1: [FadeIn(ins)],
            3: [FadeIn(VGroup(head[0][0], head[1][0], *[x[i][0] for x in rows for i in (0, 1)]))],
            4: [FadeIn(VGroup(head[0][1], *[x[0][1] for x in rows]))],
            5: [[FadeIn(VGroup(head[1][1], *[x[1][1] for x in rows])), FadeIn(cap)]],
            7: [GrowArrow(a1)],
            8: [[GrowArrow(a2), FadeIn(outs)]],
        })


class Hook(S):
    SID = "hook"

    def body(self):
        t = title("When should it run?")
        c = code(["SEC(\"tracepoint/syscalls/sys_enter_openat\")", "int count_open(void *ctx) {", "    // ..."], 28,
                 head="demo/count.c (shortened)", language="c")
        r = row(chip("a file is opened", GREEN, 24), chip("a packet arrives", DIM, 24), chip("a program starts", DIM, 24), buff=0.6)
        fit(stack(c, r, buff=0.9))
        self.add(t)
        self.play_all(8, {
            0: [FadeIn(c)],
            1: [Create(h := hl(c.lines[0]))],
            3: [up(r[0])],
            5: [up(r[1], run_time=0.8), up(r[2], run_time=0.8)],
            7: [Transform(h, hl(c.lines[1], BLUE))],
        })


BODY = ["__u32 pid = bpf_get_current_pid_tgid() >> 32;",
        "__u64 *n = bpf_map_lookup_elem(&opens, &pid);",
        "if (!n) {                                   // not in the map yet",
        "    __u64 one = 1;",
        "    bpf_map_update_elem(&opens, &pid, &one, BPF_ANY);",
        "    return 0;",
        "}",
        "__sync_fetch_and_add(n, 1);                 // one more"]


class Body(S):
    SID = "body"

    def body(self):
        t = title("The whole program")
        c = code(BODY, 25, head="demo/count.c (excerpt)", language="c")
        fit(c)
        self.add(t)
        h = hl(c.lines[0])
        self.play_all(8, {
            0: [FadeIn(c), Create(h)],
            2: [Transform(h, hl(c.lines[1], BLUE))],
            3: [Transform(h, hl(VGroup(*c.lines[2:7])))],
            4: [Transform(h, hl(c.lines[7], GREEN))],
            5: [FadeOut(h)],
        })


class Play(S):
    SID = "play"

    def body(self):
        t = title("Play it through", "a made-up example")
        ed = box("editor", 2.8, 1.0, BLUE, size=25, sub="process 812", subsize=18)
        ba = box("backup", 2.8, 1.0, PURPLE, size=25, sub="process 1040", subsize=18)
        prog = box("our program", 3.2, 1.2, YELLOW, size=25, sub="who was that?", subsize=18)
        head = row(box("process", 2.2, 0.7, DIM, size=22), box("files", 1.8, 0.7, DIM, size=22), buff=0.05)
        lines = [row(box(a, 2.2, 0.7, c, size=24), box(" ", 1.8, 0.7, c, size=24), buff=0.05)
                 for a, c in (("812", BLUE), ("1040", PURPLE))]
        nb = stack(head, *lines, buff=0.06)
        fit(row(stack(ed, ba, buff=0.9), prog, nb, buff=1.6))
        a1, a2 = arrow(ed, prog, how="right"), arrow(ba, prog, how="right")
        a3 = arrow(prog, nb, how="right")

        def num(i, v):
            return T(str(v), 26, mono=True).move_to(lines[i][1])

        one, two = num(0, 1), num(0, 2)
        bs = [num(1, v) for v in (1, 10, 50, 200)]
        self.add(t, head)
        self.play_all(12, {
            0: [[FadeIn(ed), FadeIn(ba), FadeIn(prog)]],
            1: [GrowArrow(a1)],
            2: [Indicate(prog, color=YELLOW, scale_factor=1.08)],
            3: [GrowArrow(a3)],
            4: [[FadeIn(lines[0]), FadeIn(one)]],
            5: [FadeOut(a1)],
            6: [GrowArrow(a2), [FadeIn(lines[1]), FadeIn(bs[0])]],
            7: [[FadeOut(a2), FadeIn(a1)]],
            8: [[FadeOut(one), FadeIn(two)]],
            9: [[FadeOut(a1), FadeIn(a2)], *[[FadeOut(x, run_time=0.6), FadeIn(y, run_time=0.6)] for x, y in zip(bs, bs[1:])]],
            11: [Create(hl(lines[1], RED))],
        })


class Bytecode(S):
    SID = "bytecode"

    def body(self):
        t = title("Twenty-four steps")
        p = term(["$ llvm-objdump-18 -d -r --no-show-raw-insn count.o  # shortened",
                  "       0:       call 0xe",
                  "       7:       call 0x1",
                  "       8:       if r0 != 0x0 goto +0xb <LBB0_2>",
                  "      21:       lock *(u64 *)(r0 + 0x0) += r1",
                  "      23:       exit"], 24, head=ENV)
        r = row(chip("who?", YELLOW, 23), chip("look it up", BLUE, 23), chip("found it?", RED, 23), chip("add one", GREEN, 23), buff=0.6)
        fit(stack(p, r, buff=0.6))
        hide(p)
        self.add(t, p)
        self.play_all(9, {
            2: [show(p, 1, 6)],
            3: [Create(h := hl(p.lines[1])), up(r[0])],
            4: [Transform(h, hl(p.lines[2], BLUE)), up(r[1])],
            5: [Transform(h, hl(p.lines[3], RED)), up(r[2])],
            6: [Transform(h, hl(p.lines[4], GREEN)), up(r[3], run_time=0.8)],
            7: [FadeOut(h)],
        })


class Verifier(S):
    SID = "verifier"

    def body(self):
        t = title("The guard at the door")
        p = box("bytecode", 2.8, 1.2, PURPLE, size=26)
        v = box("the verifier", 3.4, 1.6, YELLOW, size=28, sub="follows every path", subsize=19)
        k = box("the kernel", 2.8, 1.2, GREEN, size=26)
        q = row(chip("whose memory?", FG, 24), chip("does it end?", FG, 24), buff=0.7)
        n = chip("not sure: no", RED, 25)
        fit(stack(row(p, v, k, buff=1.4), q, n, buff=0.6))
        a1, a2 = arrow(p, v, how="right"), arrow(v, k, how="right")
        self.add(t)
        self.play_all(9, {
            0: [[FadeIn(p), FadeIn(k)]],
            2: [FadeIn(v)],
            3: [GrowArrow(a1)],
            5: [up(q[0])],
            6: [up(q[1])],
            7: [up(n)],
            8: [GrowArrow(a2)],
        })


class Careless(S):
    SID = "careless"

    def body(self):
        t = title("One check is missing")
        c = code([BODY[1], BODY[7]], 23, head="demo/count.c, built with -DCARELESS (excerpt)", language="c")
        p = term(["$ llvm-objdump-18 -d -r --no-show-raw-insn careless.o  # shortened",
                  "       7:       call 0x1",
                  "       8:       r1 = 0x1",
                  "       9:       lock *(u64 *)(r0 + 0x0) += r1"], 23, head=ENV)
        ok = chip("compiler: no warning, no error", YELLOW, 24)
        fit(stack(c, ok, p, buff=0.45))
        hide(p)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(c)],
            2: [Create(h := hl(c.lines[1], RED))],
            6: [up(ok)],
            7: [FadeIn(p), show(p, 1, 4)],
            8: [Transform(h, hl(VGroup(*p.lines[1:4]), RED))],
        })


class Refused(S):
    SID = "refused"

    def body(self):
        t = title("What the guard sees", "drawn after the kernel's verifier documentation")
        lk = box("look it up", 3.4, 0.9, BLUE, size=25, sub="could be empty", subsize=18)
        a = box("use it, unchecked", 4.0, 1.0, RED, size=25, sub="refused", subsize=19)
        q = box("found it?", 3.0, 0.8, YELLOW, size=24)
        y, z = box("yes: add one", 2.7, 0.9, GREEN, size=22), box("no: write a one", 2.7, 0.9, GREEN, size=22)
        right = stack(q, row(y, z, buff=0.4), buff=0.7)
        g = stack(lk, row(a, right, buff=1.6), buff=0.8)
        fit(g, top=2.05)
        a1, a2 = arrow(lk, a, how="down"), arrow(lk, q, how="down")
        a3, a4 = arrow(q, y, how="down"), arrow(q, z, how="down")
        lab = lk[1][1]
        lab.set_opacity(0)
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(lk[0]), FadeIn(lk[1][0], run_time=0.8)],
            3: [lab.animate.set_opacity(1)],
            4: [[GrowArrow(a1), FadeIn(a[0]), FadeIn(a[1][0])]],
            5: [FadeIn(a[1][1], run_time=0.7)],
            7: [[GrowArrow(a2), FadeIn(q)], [GrowArrow(a3), GrowArrow(a4), FadeIn(y), FadeIn(z)]],
        })


class Root(S):
    SID = "root"

    def body(self):
        t = title("Not without permission")
        p = term(["$ bpftool prog load count.o /sys/fs/bpf/count  # shortened",
                  "libbpf: Error in bpf_object__probe_loading():Operation not permitted(1).",
                  "libbpf: failed to load object 'count.o'",
                  "Error: failed to load object file"], 23, head=ENV)
        n = chip("loading needs root, or special rights", YELLOW, 25)
        fit(stack(p, n, buff=0.8))
        hide(p)
        self.add(t)
        self.play_all(9, {
            0: [FadeIn(p)],
            1: [show(p, 1, 4)],
            2: [Create(hl(p.lines[1], RED))],
            4: [up(n)],
        })


class Uses(S):
    SID = "uses"

    def body(self):
        t = title("What it's good for")
        r = row(box("watch", 3.8, 1.6, BLUE, size=30, sub="why is it slow?", subsize=21),
                box("network", 3.8, 1.6, GREEN, size=30, sub="drop bad packets early", subsize=21),
                box("guard", 3.8, 1.6, YELLOW, size=30, sub="notice odd things", subsize=21), buff=0.5)
        n = chip("a small program, in the right place", FG, 26)
        fit(stack(r, n, buff=0.9))
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(r[0])],
            4: [FadeIn(r[1])],
            6: [FadeIn(r[2])],
            8: [up(n)],
        })


class Start(S):
    SID = "start"

    def body(self):
        t = title("Start with one line")
        c = code(["bpftrace -e 'tracepoint:syscalls:sys_enter_openat { @[pid] = count(); }'"], 23,
                 head="hand-written, needs root (not run here)", language="bash")
        r = row(box("the program", 3.2, 1.0, BLUE, size=24), box("the map", 3.2, 1.0, YELLOW, size=24),
                box("the loading", 3.2, 1.0, GREEN, size=24), buff=0.7)
        fit(stack(c, r, buff=1.2))
        ars = [arrow(c, x, how="down") for x in r]
        for x, a in zip(r, ars):
            a.put_start_and_end_on([x.get_x(), c.get_bottom()[1] - 0.1, 0], x.get_top() + UP * 0.1)
        self.add(t)
        self.play_all(8, {
            2: [FadeIn(c)],
            3: [[GrowArrow(ars[0]), FadeIn(r[0])]],
            4: [[GrowArrow(ars[1]), FadeIn(r[1])], [GrowArrow(ars[2]), FadeIn(r[2])]],
        })


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("eBPF", "a small program, run when something happens", BLUE),
                 ("the verifier", "checks every path, before it runs", YELLOW),
                 ("a mistake", "is refused, and the machine keeps running", RED),
                 ("a map", "the notebook that brings the answer out", GREEN)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in Tools: git bisect", PURPLE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(8, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            3: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            4: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            6: [up(nx)],
        })
