"""linux06 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, glibc 2.39, gcc 13.3, 2 vCPU).
/proc/self/maps lines are shown as their whitespace-separated fields. Code panels are
the demo files (line ranges in the heads); diagrams and the interleaving are hand-drawn."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, RoundedRectangle, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, glibc 2.39, gcc 13.3)"
CUTH = ENV + "  (shortened)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
CF = "gcc -O2 -Wall -Wno-unused-result "


def src(path, a=0, b=None):
    """Lines a+1 .. b of a demo file (1-based a+1, like the heads say)."""
    return Path("demo", path).read_text(encoding="utf-8").splitlines()[a:b]


def fit(g, top=TOP, bottom=BOT, w=13.2):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(cmd):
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


def cut(l, n=96):
    return l if len(l) <= n else l[:n - 3] + "..."


def cmd(c, n=96, keep=None, show=None):
    out = run(c)
    if keep is not None:
        out = out[:keep]
    return [cut("$ " + (show or c), n)] + [cut(l, n) for l in out]


def tm(lines, size=18, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def reveal(t, upto=1):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def chips(items, size=20, buff=0.14):
    return VGroup(*[chip(s, c, size) for s, c in items]).arrange(DOWN, buff=buff)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  06", 20, BLUE, weight="BOLD")
        big = T("mmap and shared memory", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("last time: pipes copied every byte through the kernel", DIM, 20).next_to(bar, DOWN, buff=0.4)
        t1 = chip("mmap: two processes, the same physical pages", BLUE, 22).next_to(prev, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("file vs anonymous", "shared vs private", "/proc/self/maps")]).arrange(RIGHT, buff=0.2)
        t2.next_to(t1, DOWN, buff=0.2)
        t3 = VGroup(chip("SIGBUS on purpose", RED, 20), chip("a counter in /dev/shm", PURPLE, 20),
                    chip("two processes at once", PURPLE, 20)).arrange(RIGHT, buff=0.2)
        t3.next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  2 vCPU  ·  Linux 6.8  ·  glibc 2.39  ·  every output is real", 20, GREEN).next_to(t3, DOWN, buff=0.3)
        fit(VGroup(card, bar, prev, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, up(t1))
        self.L(2, LaggedStart(*[up(c) for c in t2], lag_ratio=0.3, run_time=1.2))
        self.L(3, LaggedStart(*[up(c) for c in t3], lag_ratio=0.3, run_time=1.2))
        self.L(4, up(env))


# ---------------------------------------------------------------- what a mapping is
class Mapping(Sec):
    SID = "mapping"

    def body(self):
        t = title("A process is a set of mappings")
        regs = [("[stack]", "anonymous", PURPLE), ("libc.so.6", "file", BLUE), ("a new mmap region", "?", YELLOW),
                ("[heap]", "anonymous", PURPLE), ("program code", "file: the executable", BLUE)]
        col = VGroup(*[box(n, 4.2, 0.85, c, size=22, sub=s) for n, s, c in regs]).arrange(DOWN, buff=0.12)
        hi = T("high addresses", 16, DIM)
        lo = T("low addresses", 16, DIM)
        left = VGroup(hi, col, lo).arrange(DOWN, buff=0.1)
        c1 = chip("region = address range + permissions + backing", FG, 20)
        lg = VGroup(chip("file-backed", BLUE, 20), chip("anonymous: backed by nothing", PURPLE, 20)).arrange(RIGHT, buff=0.2)
        c2 = VGroup(chip("mmap: create a region", GREEN, 20), chip("munmap: remove it", RED, 20)).arrange(RIGHT, buff=0.2)
        c3 = chip("creating a region is cheap: no page filled yet", YELLOW, 20)
        c4 = chip("first touch -> page fault -> file bytes, or zeros", YELLOW, 20)
        right = VGroup(c1, lg, c2, c3, c4).arrange(DOWN, buff=0.3)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(left))
        self.L(1, up(c1))
        self.L(2, up(lg), Indicate(VGroup(col[1], col[4]), color=BLUE), Indicate(VGroup(col[0], col[3]), color=PURPLE))
        self.L(3, up(c2), Indicate(col[2], color=YELLOW))
        self.L(4, up(c3))
        self.L(5, up(c4))


class Signature(Sec):
    SID = "signature"

    def body(self):
        t = title("The call")
        c = code(["void *mmap(void *addr, size_t length, int prot,",
                  "           int flags, int fd, off_t offset);"], 24, head="the prototype, from mmap(2)", language="c")
        rows_s = [("addr", "a hint; NULL lets the kernel choose", BLUE),
                  ("length", "bytes; the kernel works in whole pages (4096 here)", BLUE),
                  ("prot", "PROT_READ | PROT_WRITE | PROT_EXEC, or PROT_NONE", GREEN),
                  ("flags", "MAP_SHARED or MAP_PRIVATE, plus MAP_ANONYMOUS ...", YELLOW),
                  ("fd, offset", "which file, from where: offset is a multiple of the page size", PURPLE)]
        rows = VGroup(*[VGroup(chip(k, col, 20), T(v, 20)).arrange(RIGHT, buff=0.3) for k, v, col in rows_s])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        x0 = max(r[0].width for r in rows)
        for r in rows:
            r[1].next_to(r[0], RIGHT, buff=0.3 + x0 - r[0].width)
        err = chip("on error: MAP_FAILED, that is (void *) -1, not NULL", RED, 21)
        fit(VGroup(c, rows, err).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(c))
        for i in range(5):
            self.L(i + 1, up(rows[i]))
        self.L(6, up(err))


class Axes(Sec):
    SID = "axes"

    def body(self):
        t = title("Four kinds of mapping")
        W, H = 5.0, 1.3
        hs = T("MAP_SHARED", 24, GREEN, mono=True)
        hp = T("MAP_PRIVATE", 24, YELLOW, mono=True)
        rf = T("file", 24, BLUE)
        ra = T("anonymous", 24, PURPLE)

        def cell(s):
            r = RoundedRectangle(width=W, height=H, corner_radius=0.1, color=DIM, stroke_width=1.5,
                                 fill_color=PANEL, fill_opacity=1)
            return VGroup(r, T(s, 19).move_to(r))
        fs, fp = cell("edit a file or a database in place"), cell("programs and libraries\n(the loader)")
        as_, ap = cell("shared with children\nafter fork"), cell("plain memory: big malloc\nblocks, thread stacks")
        grid = VGroup(VGroup(fs, fp).arrange(RIGHT, buff=0.2), VGroup(as_, ap).arrange(RIGHT, buff=0.2)).arrange(DOWN, buff=0.2)
        hs.next_to(fs, UP, buff=0.2)
        hp.next_to(fp, UP, buff=0.2)
        rf.next_to(fs, LEFT, buff=0.3)
        ra.next_to(as_, LEFT, buff=0.3)
        ns = T("stores go to the one copy", 18, GREEN)
        np_ = T("copy-on-write per page", 18, YELLOW)
        frames = VGroup(*[c[0] for c in (fs, fp, as_, ap)])
        whole = VGroup(grid, hs, hp, rf, ra)
        ns.next_to(hs, UP, buff=0.1)
        np_.next_to(hp, UP, buff=0.1)
        fit(VGroup(whole, ns, np_))
        self.add(t)
        self.L(0, FadeIn(frames), FadeIn(VGroup(hs, hp, rf, ra)))
        self.L(1, up(ns), Indicate(hs, color=GREEN))
        self.L(2, up(np_), Indicate(hp, color=YELLOW))
        self.L(3, FadeIn(fp[1]), FadeIn(fs[1]))
        self.L(4, FadeIn(ap[1]))
        self.L(5, FadeIn(as_[1]))


# ---------------------------------------------------------------- kinds.c
class KindsCode(Sec):
    SID = "kinds_code"

    def body(self):
        t = title("One of each: kinds.c")
        c = code(src("kinds.c", 19, 34), 17, head="demo/kinds.c  (lines 20-34)", language="c")
        fit(c)
        L = c.lines   # index = line - 20
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(hl(VGroup(*L[1:3]), BLUE)))
        self.L(2, Create(hl(VGroup(*L[4:8]), YELLOW)))
        self.L(3, Create(hl(L[8], GREEN)))
        self.L(4, Create(hl(VGroup(*L[11:15]), PURPLE)))


class KindsRun(Sec):
    SID = "kinds_run"

    def body(self):
        t = title("How /proc/self/maps shows them")
        c = CF + "kinds.c -o kinds && ./kinds | sed \"s|$PWD|.|\""
        out = run(c)
        head = T("$ " + c, 17, DIM, mono=True)
        maps = [l for l in out if l.startswith(("file ", "anon "))]
        hdr = ["kind", "address range", "perms", "offset", "dev", "inode", "path"]
        rows = [hdr]
        for l in maps:
            kind, rest = l[:15].strip(), l[16:].split()
            rest = rest + [""] * (6 - len(rest)) if len(rest) < 6 else rest[:5] + [" ".join(rest[5:])]
            rows.append([kind] + rest)
        widths = [2.0, 4.3, 0.9, 1.3, 0.8, 0.9, 2.7]
        table = VGroup()
        for i, r in enumerate(rows):
            line = VGroup()
            for j, s in enumerate(r):
                tx = T(s if s else " ", 16 if i == 0 else 17, DIM if i == 0 else FG, mono=(i > 0))
                slot = Rectangle(width=widths[j], height=0.45, stroke_width=0)
                tx.move_to(slot, aligned_edge=LEFT)
                line.add(VGroup(slot, tx))
            table.add(line.arrange(RIGHT, buff=0.1))
        table.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        tail = tm([l for l in out if l.startswith(("anon private starts", "file shared reads"))], size=17, head="the last two lines of the output")
        note = chip("shared anonymous = a hidden file on an internal tmpfs", PURPLE, 19)
        fit(VGroup(head, table, note, tail).arrange(DOWN, aligned_edge=LEFT, buff=0.3))
        perms = VGroup(*[table[i][2] for i in range(1, 5)])
        filecols = VGroup(*[VGroup(table[i][4], table[i][5], table[i][6]) for i in (1, 2)])
        self.add(t)
        self.L(0, [FadeIn(head), FadeIn(table)])
        self.L(1, Create(h1 := hl(perms, YELLOW)))
        self.L(2, FadeOut(h1), Create(h2 := hl(filecols, BLUE)))
        self.L(3, FadeOut(h2), Create(h3 := hl(table[3][6], PURPLE)))
        self.L(4, up(note))
        self.L(5, FadeOut(h3), Create(hl(table[4], GREEN)), up(tail))


# ---------------------------------------------------------------- page cache
class PageCache(Sec):
    SID = "pagecache"

    def body(self):
        t = title("Why file mappings are fast: the page cache")
        buf = box("your buffer", 3.2, 0.9, FG, size=22, sub="read() / write()")
        mp = box("your mapping", 3.2, 0.9, GREEN, size=22, sub="mmap MAP_SHARED")
        topr = VGroup(buf, mp).arrange(RIGHT, buff=4.0)
        pc = box("page cache (RAM)", 4.6, 1.0, BLUE, size=24, sub="the file's pages")
        disk = box("disk", 2.6, 0.8, DIM, size=22)
        n1 = chip("one copy: loads and stores hit the cached file; every process sees it", GREEN, 19)
        n2 = chip("faults and TLB work cost too: measure before switching", YELLOW, 19)
        grp = VGroup(topr, pc, disk, VGroup(n1, n2).arrange(DOWN, buff=0.12)).arrange(DOWN, buff=0.7)
        fit(grp)
        a_pd = arrow(pc, disk, DIM, how="down")
        p1 = pc.get_top() + LEFT * 1.6
        from manim import Arrow
        rd = Arrow(p1, buf.get_bottom() + RIGHT * 0.3, buff=0.1, color=YELLOW, stroke_width=4)
        wr = Arrow(buf.get_bottom() + LEFT * 0.4, p1 + LEFT * 0.7, buff=0.1, color=RED, stroke_width=4)
        lr = T("read(): copy", 18, YELLOW).next_to(rd, RIGHT, buff=0.1)
        lw = T("write(): copy", 18, RED).next_to(wr, LEFT, buff=0.1)
        mpa = Arrow(mp.get_bottom(), pc.get_top() + RIGHT * 1.6, buff=0.1, color=GREEN, stroke_width=4)
        lm = T("page table points here: no copy", 18, GREEN).next_to(mpa, RIGHT, buff=0.1)
        if lm.get_right()[0] > 6.9:
            lm.shift(LEFT * (lm.get_right()[0] - 6.9))
        self.add(t)
        self.L(0, FadeIn(pc), FadeIn(disk), GrowArrow(a_pd))
        self.L(1, FadeIn(buf), GrowArrow(rd), FadeIn(lr))
        self.L(2, GrowArrow(wr), FadeIn(lw))
        self.L(3, FadeIn(mp), GrowArrow(mpa), FadeIn(lm))
        self.L(4, up(n1))
        self.L(5, up(n2))


class SharedCode(Sec):
    SID = "shared_code"

    def body(self):
        t = title("Writing a file through memory: sharedfile.c")
        c = code(src("sharedfile.c", 16, 31), 17, head="demo/sharedfile.c  (lines 17-31)", language="c")
        fit(c)
        L = c.lines   # index = line - 17
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(hl(VGroup(*L[0:4]), BLUE)))
        self.L(2, Create(hl(VGroup(*L[6:9]), YELLOW)))
        self.L(3, Create(hl(VGroup(*L[10:12]), GREEN)))
        self.L(4, Create(hl(VGroup(*L[13:15]), PURPLE)))


class SharedRun(Sec):
    SID = "shared_run"

    def body(self):
        t = title("One page, two views")
        r = tm(cmd(CF + "sharedfile.c -o sharedfile && ./sharedfile && cat data.txt"), size=19)
        cow = chip("first store to a private page: copy-on-write fault, a private copy", YELLOW, 20)
        same = chip("mapping and file are the same page cache page", GREEN, 20)
        fit(VGroup(r, cow, same).arrange(DOWN, buff=0.35))
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, show(r, 1, 2))
        self.L(2, show(r, 2, 4))
        self.L(3, up(cow))
        self.L(4, show(r, 4, 5), Create(hl(r.lines[4], GREEN)))
        self.L(5, show(r, 5, 6), Create(hl(r.lines[5], BLUE)))
        self.L(6, show(r, 6, 7), up(same))


class Msync(Sec):
    SID = "msync"

    def body(self):
        t = title("msync: durability, not visibility")
        c = code(src("sharedfile.c", 32, 33), 22, head="demo/sharedfile.c  (line 33)", language="c")
        cs = chips([("visibility: immediate, every mapper sees the same page", GREEN),
                    ("msync: write the dirty pages to the disk now (like fsync)", BLUE),
                    ("without it: written back later; lost only if the machine crashes", DIM),
                    ("MS_SYNC returns when the data reached the device", YELLOW)], 21, 0.25)
        fit(VGroup(c, cs).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, up(cs[0]))
        self.L(1, FadeIn(c), up(cs[1]))
        self.L(2, up(cs[2]))
        self.L(3, up(cs[3]))


# ---------------------------------------------------------------- SIGBUS
class Sigbus(Sec):
    SID = "sigbus"

    def body(self):
        t = title("Past the end of the file: SIGBUS")
        c = code(src("sigbus.c", 23, 29), 17, head="demo/sigbus.c  (lines 24-29)", language="c")
        pw = 5.2

        def part(w, label, col, fill):
            r = Rectangle(width=w, height=0.8, color=col, fill_color=fill, fill_opacity=0.35, stroke_width=2)
            return VGroup(r, T(label, 18).move_to(r))
        x = part(1.3, "100 x", BLUE, BLUE)
        z = part(pw - 1.3, "zeros (not written back)", DIM, PANEL)
        p0 = VGroup(x, z).arrange(RIGHT, buff=0)
        p1 = part(pw, "no file behind it", RED, PANEL)
        pages = VGroup(p0, p1).arrange(RIGHT, buff=0.15)
        lab0 = T("page 0: bytes 0..4095", 16, DIM).next_to(p0, UP, buff=0.1)
        lab1 = T("page 1: bytes 4096..8191", 16, DIM).next_to(p1, UP, buff=0.1)
        frame = VGroup(*[m[0].copy().set_fill(opacity=0) for m in (x, z, p1)])
        r = tm(cmd(CF + "sigbus.c -o sigbus && ./sigbus; echo \"exit status $?\""), size=18)
        cmp_ = VGroup(chip("SIGSEGV: no mapping, or wrong permissions", YELLOW, 19),
                      chip("SIGBUS: mapping exists, nothing behind it", RED, 19)).arrange(RIGHT, buff=0.25)
        tr = chip("real life: another process truncates a file you have mapped", PURPLE, 19)
        grp = VGroup(c, VGroup(lab0, lab1, pages), r, cmp_, tr).arrange(DOWN, buff=0.25)
        fit(grp)
        frame.move_to(pages)
        reveal(r, 1)
        self.add(t)
        self.L(0, [FadeIn(frame), FadeIn(lab0), FadeIn(lab1)])
        self.L(1, FadeIn(c), FadeIn(r), show(r, 1, 2))
        self.L(2, FadeIn(x), FadeIn(z), show(r, 2, 3))
        self.L(3, Indicate(z, color=YELLOW))
        self.L(4, FadeIn(p1), show(r, 3, 5), Create(hl(r.lines[3], RED)))
        self.L(5, up(cmp_))
        self.L(6, up(tr))


# ---------------------------------------------------------------- POSIX shared memory
class ShmIntro(Sec):
    SID = "shm_intro"

    def body(self):
        t = title("POSIX shared memory")
        a = box("process A", 2.8, 0.9, BLUE, size=22)
        b = box("process B", 2.8, 0.9, BLUE, size=22)
        shm = box("/dev/shm/pl_counter", 4.4, 1.0, PURPLE, size=22, sub="tmpfs: a file system in RAM")
        row = VGroup(a, shm, b).arrange(RIGHT, buff=1.0)
        steps = VGroup(chip("fd = shm_open(\"/pl_counter\", ...)", GREEN, 20),
                       chip("ftruncate(fd, size): a new object has size 0", YELLOW, 20),
                       chip("mmap(..., MAP_SHARED, fd, 0) in each process", BLUE, 20)).arrange(DOWN, buff=0.15)
        n1 = chip("on Linux, shm_open is an open() of a file in /dev/shm", PURPLE, 20)
        n2 = chip("parent + child: MAP_SHARED | MAP_ANONYMOUS before fork, no name", FG, 20)
        n3 = chip("older: System V shmget / shmat", DIM, 20)
        fit(VGroup(row, steps, VGroup(n1, n2, n3).arrange(DOWN, buff=0.15)).arrange(DOWN, buff=0.45))
        a1, a2 = arrow(a, shm, BLUE), arrow(b, shm, BLUE)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, FadeIn(shm), up(steps[0]))
        self.L(2, up(steps[1]), up(steps[2]), GrowArrow(a1), GrowArrow(a2))
        self.L(3, up(n1))
        self.L(4, up(n2))
        self.L(5, up(n3))


class CounterCode(Sec):
    SID = "counter_code"

    def body(self):
        t = title("counter.c")
        p1 = code(src("counter.c", 17, 32), 17, head="demo/counter.c  (lines 18-32)", language="c")
        p2 = code(src("counter.c", 35, 42), 17, head="demo/counter.c  (lines 36-42)", language="c")
        p3 = code(src("counter.c", 42, 58), 17, head="demo/counter.c  (lines 43-58)", language="c")
        fit(p1)
        fit(p2)
        fit(p3)
        L = p1.lines   # index = line - 18
        self.add(t)
        self.L(0, FadeIn(p1), Create(h0 := hl(VGroup(*L[0:4]), PURPLE)))
        self.L(1, FadeOut(h0), Create(h1 := hl(VGroup(*L[6:10]), GREEN)))
        self.L(2, FadeOut(h1), Create(h2 := hl(VGroup(*L[10:13]), BLUE)))
        self.L(3, [FadeOut(p1), FadeOut(h2), FadeIn(p2)], Create(hl(VGroup(*p2.lines[2:6]), YELLOW)))
        self.L(4, [FadeOut(p2), FadeIn(p3)], Create(hl(p3.lines[5], BLUE)))
        M = p3.lines   # index = line - 43
        self.L(5, Create(hl(VGroup(*M[6:9]), RED)), Create(hl(VGroup(*M[9:11]), GREEN)),
               Create(hl(VGroup(*M[11:15]), BLUE)))


class CounterRun(Sec):
    SID = "counter_run"

    def body(self):
        t = title("The object in /dev/shm")
        i = tm(cmd(CF + "counter.c -o counter && ./counter init && ls -l /dev/shm/pl_counter"), size=18)
        s = tm(cmd("strace -e trace=openat,ftruncate,mmap ./counter show 2>&1 | grep -E 'shm|MAP_SHARED|counter ='"), size=18)
        n = chip("no -lrt: shm_open lives in libc in recent glibc (2.39 here)", GREEN, 20)
        fit(VGroup(i, s, n).arrange(DOWN, buff=0.35))
        reveal(i, 2)
        reveal(s, 1)
        self.add(t)
        self.L(0, FadeIn(i))
        self.L(1, show(i, 2, 3), Create(hl(i.lines[2], PURPLE)))
        self.L(2, FadeIn(s))
        self.L(3, show(s, 1, 2), Create(hl(s.lines[1], GREEN)))
        self.L(4, show(s, 2, 4))
        self.L(5, up(n))


# ---------------------------------------------------------------- the race
class Race(Sec):
    SID = "race"

    def body(self):
        t = title("Two processes, one counter, no lock")
        r = tm(cmd("./counter add plain 1000000 & ./counter add plain 1000000 & wait; ./counter show"), size=19)
        lost = chip("2,000,000 - 1,134,137 = 865,863 updates lost", RED, 22)
        rows = [("process A", "process B"), ("load n  (41)", ""), ("", "load n  (41)"),
                ("store 42", ""), ("", "store 42")]
        il = VGroup()
        for k, (x, y) in enumerate(rows):
            col = DIM if k == 0 else FG
            il.add(VGroup(T(x or "·", 19, col if x else DIM, mono=k > 0), T(y or "·", 19, col if y else DIM, mono=k > 0)))
        il.arrange(DOWN, buff=0.12)
        for row in il:
            row[0].set_x(-1.8 + row[0].width / 2)
            row[1].set_x(1.2 + row[1].width / 2)
        ilh = T("illustration: one increment disappears", 16, DIM)
        ilg = VGroup(ilh, il).arrange(DOWN, buff=0.15)
        one = tm(cmd("./counter reset; ./counter add plain 1000000; ./counter show"), size=19)
        n = chip("shared memory brings no synchronisation: that is your job", YELLOW, 20)
        lower = VGroup(ilg, one).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        fit(VGroup(r, lost, lower, n).arrange(DOWN, buff=0.3))
        reveal(r, 1)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, show(r, 1, 4), Create(hl(r.lines[3], RED)))
        self.L(2, up(lost))
        self.L(3, FadeIn(ilh), LaggedStart(*[FadeIn(x) for x in il], lag_ratio=0.4, run_time=2.0))
        self.L(4, up(one))
        self.L(5, up(n))


class Fix(Sec):
    SID = "fix"

    def body(self):
        t = title("Two fixes, and what they cost")
        asm = chip("atomic_fetch_add -> x86: lock addq $1, (%r12)   (gcc -O2 -S on the VPS)", GREEN, 19)
        ra = tm(cmd("./counter reset; ./counter add atomic 1000000 & ./counter add atomic 1000000 & wait; ./counter show"), size=18)
        rm = tm(cmd("./counter reset; ./counter add mutex 1000000 & ./counter add mutex 1000000 & wait; ./counter show"), size=18)
        bounce = chip("cost: the cache line bounces between the two CPUs", YELLOW, 19)
        fx = chip("futex: an atomic in user space; the kernel only when someone must wait", BLUE, 19)
        where = chip("the atomic and the futex word live in the shared pages", PURPLE, 19)
        rule = VGroup(chip("atomics: counters, flags", GREEN, 19), chip("mutex: several fields together", BLUE, 19)).arrange(RIGHT, buff=0.3)
        fit(VGroup(asm, ra, bounce, rm, fx, where, rule).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, up(asm))
        self.L(1, FadeIn(ra), Create(hl(ra.lines[3], GREEN)))
        self.L(2, up(bounce))
        self.L(3, FadeIn(rm), Create(hl(rm.lines[3], GREEN)))
        self.L(4, up(fx))
        self.L(5, up(where))
        self.L(6, up(rule))


class Cleanup(Sec):
    SID = "cleanup"

    def body(self):
        t = title("shm_unlink")
        r = tm(cmd("./counter unlink; ls /dev/shm/pl_counter"), size=20)
        cs = chips([("like unlink: the memory lives until the last munmap", BLUE),
                    ("forget it: the object stays in RAM until removed or reboot", RED),
                    ("decide who owns the name; unlink on error paths too", GREEN)], 21, 0.25)
        fit(VGroup(r, cs).arrange(DOWN, buff=0.45))
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, up(cs[0]))
        self.L(2, up(cs[1]))
        self.L(3, up(cs[2]))


# ---------------------------------------------------------------- malloc
class Malloc(Sec):
    SID = "malloc"

    def body(self):
        t = title("malloc uses mmap too")
        c = code(src("bigalloc.c", 7, 15), 17, head="demo/bigalloc.c  (lines 8-15)", language="c")
        r = tm(cmd(CF + "bigalloc.c -o bigalloc && strace -e trace=brk,mmap,munmap ./bigalloc 2>&1 | sed -n '/main starts/,/main ends/p'",
                   n=100), size=17)
        th = chip("M_MMAP_THRESHOLD: 128 KiB by default (mallopt(3))", YELLOW, 19)
        fit(VGroup(c, r, th).arrange(DOWN, buff=0.3))
        reveal(r, 2)
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(c), FadeIn(r))
        self.L(2, show(r, 2, 4), Create(hl(VGroup(*r.lines[2:4]), BLUE)))
        self.L(3, show(r, 4, 5), Create(hl(r.lines[4], PURPLE)))
        self.L(4, show(r, 5, 6), Create(hl(r.lines[5], YELLOW)))
        self.L(5, show(r, 6, 8), Create(hl(r.lines[6], GREEN)), up(th))


# ---------------------------------------------------------------- mistakes + recap
class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        pairs = [("if (p == NULL)", "if (p == MAP_FAILED)"),
                 ("offset not page-aligned", "EINVAL: use multiples of 4096"),
                 ("map past EOF, or the file is truncated", "SIGBUS"),
                 ("no lock / no PTHREAD_PROCESS_SHARED", "atomics, or a pshared mutex"),
                 ("forgotten shm_unlink;  owner dies holding the lock", "unlink;  robust mutexes")]
        rows = VGroup()
        for i, (bad, good) in enumerate(pairs):
            rows.add(VGroup(T(f"{i + 1}", 24, DIM, weight="BOLD"), chip(bad, RED, 19), T("->", 22, DIM),
                            chip(good, GREEN, 19)).arrange(RIGHT, buff=0.25))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        fit(rows)
        self.add(t)
        self.L(0, 0.2)
        for i in range(5):
            self.L(i + 1, up(rows[i]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("mmap: a region backed by a file or nothing; shared or private", BLUE),
                 ("shared file mapping = the page cache; private = copy-on-write", BLUE),
                 ("msync: durability;  past EOF: SIGBUS", YELLOW),
                 ("shm_open -> ftruncate -> mmap MAP_SHARED -> shm_unlink", PURPLE),
                 ("plain: 1,134,137;  atomic and pshared mutex: 2,000,000", GREEN)]
        cs = VGroup(*[chip(s, c, 20) for s, c in items]).arrange(DOWN, buff=0.18)
        nxt = chip("next in Linux: Unix domain sockets and passing fds (linux08)", YELLOW, 20)
        fit(VGroup(cs, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for i in range(5):
            self.L(i, up(cs[i]))
        self.L(5, up(nxt))
