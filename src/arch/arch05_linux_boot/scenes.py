"""arch05 scenes. Terminal text is copied from the real run on a small VPS (demo/out/run.txt:
Ubuntu 24.04, kernel 6.8, a QEMU guest with SeaBIOS); script lines are from that VPS's initramfs."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, CurvedArrow, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code,
    hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
TOP, BOT = 2.5, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def lines(panel, a, b):
    return VGroup(*panel.lines[a:b])


NAMES = (("firmware", YELLOW), ("bootloader", PURPLE), ("kernel", BLUE), ("init", GREEN))


def relay(y=1.0, w=2.6, h=1.0):
    """The four runners, bigger from left to right, with arrows between them."""
    g = VGroup(*[box(n, w, h + 0.25 * i, c, size=26) for i, (n, c) in enumerate(NAMES)])
    g.arrange(RIGHT, buff=0.75).move_to([0, y, 0])
    return g, VGroup(*[arrow(g[i], g[i + 1], how="right") for i in range(3)])


def disk(x, y, label="disk", color=DIM, w=2.6, h=1.3):
    return box(label, w, h, color, size=26).move_to([x, y, 0])


# ---------------------------------------------------------------- scenes
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE & OS  ·  05", 20, BLUE, weight="BOLD")
        big = T("How Linux wakes up", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, q, b = box("power button", 3.4, 1.1, YELLOW), T("?", 60, RED, weight="BOLD"), box("login screen", 3.4, 1.1, GREEN)
        r = row(a, q, b, buff=1.3)
        c = chip("Linux is on the disk, and Linux reads the disk", RED, 26)
        fit(stack(kick, big, bar, r, c, buff=0.55), top=3.3)
        self.L(0, [FadeIn(kick), Write(big, run_time=1.2)], [FadeIn(a), FadeIn(b)])
        self.L(1, GrowFromEdge(bar, LEFT))
        self.L(2)
        self.L(3, up(c))
        self.L(4, FadeIn(q))
        self.L(5)
        self.L(6, Indicate(a, color=YELLOW), Indicate(b, color=GREEN))
        self.L(7)
        self.L(8)


class Relay(Sec):
    SID = "relay"

    def body(self):
        t = title("A relay race")
        g, ar = relay(0.8)
        n = chip("find the next runner, and hand over", YELLOW, 28).move_to([0, -1.5, 0])
        labels = [b[1] for b in g]
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g[0][0]))
        self.L(2, up(n))
        self.L(3, GrowArrow(ar[0]), FadeIn(g[1][0]))
        self.L(4, [GrowArrow(ar[1]), FadeIn(g[2][0])], [GrowArrow(ar[2]), FadeIn(g[3][0])])
        self.L(5, Indicate(n, color=YELLOW))
        self.L(6)
        self.L(7, LaggedStart(*[FadeIn(x) for x in labels], lag_ratio=0.8, run_time=3.2))
        self.L(8)
        self.L(9, Create(hl(g[0])))


class First(Sec):
    SID = "first"

    def body(self):
        t = title("The very first instruction")
        cpu = box("processor", 3.0, 1.4, GREEN, size=26)
        mem = box("memory", 3.0, 1.4, DIM, size=26, sub="empty", subsize=20)
        rom = box("firmware chip", 3.0, 1.4, YELLOW, size=26, sub="a small program", subsize=20)
        mem.move_to([-4.6, 0.9, 0])
        cpu.move_to([0, 0.9, 0])
        rom.move_to([4.6, 0.9, 0])
        q = T("where's the first instruction?", 28, FG).move_to([0, -0.8, 0])
        fx = chip("always the same fixed address", GREEN, 28).move_to([0, -1.8, 0])
        ar = arrow(cpu, rom, color=GREEN, how="right")
        self.add(t)
        self.L(0, FadeIn(cpu))
        self.L(1, FadeIn(mem))
        self.L(2)
        self.L(3, FadeIn(q))
        self.L(4, up(fx))
        self.L(5, Indicate(fx, color=GREEN))
        self.L(6, FadeIn(rom), GrowArrow(ar))
        self.L(7, Create(hl(rom)))
        self.L(8)


FW = ["$ cat /sys/class/dmi/id/...",
      "bios_vendor   SeaBIOS",
      "sys_vendor    QEMU",
      "product_name  Standard PC (i440FX + PIIX, 1996)"]


class Firmware(Sec):
    SID = "firmware"

    def body(self):
        t = title("Runner one: the firmware")
        kinds = row(box("BIOS", 3.2, 0.9, YELLOW, sub="older PCs"), box("UEFI", 3.2, 0.9, YELLOW, sub="newer PCs"), buff=0.8)
        jobs = row(*[chip(s, BLUE, 22) for s in ("memory", "keyboard", "screen")], buff=0.4)
        tm = term(FW, 22, head=ENV + "  # shortened")
        fit(stack(kinds, jobs, tm, buff=0.4))
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(kinds[0]), FadeIn(kinds[1]))
        self.L(2, LaggedStart(*[up(j) for j in jobs], lag_ratio=0.4, run_time=1.6))
        self.L(3)
        self.L(4, FadeIn(tm))
        self.L(5, Create(h := hl(lines(tm, 1, 3))))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)


class Bootloader(Sec):
    SID = "bootloader"

    def body(self):
        t = title("Runner two: the bootloader")
        gr = box("GRUB", 3.0, 1.2, PURPLE, size=30, sub="knows disks and files", subsize=16).move_to([0, 1.8, 0])
        dk = box("", 4.2, 2.6, DIM).move_to([-4.2, -0.9, 0])
        me = box("", 4.2, 2.6, GREEN).move_to([4.2, -0.9, 0])
        dl, ml = T("disk", 22, DIM).next_to(dk, UP, buff=0.12), T("memory", 22, GREEN).next_to(me, UP, buff=0.12)
        k1, i1 = box("kernel", 3.0, 0.8, BLUE).move_to([-4.2, -0.35, 0]), box("?", 3.0, 0.8, YELLOW).move_to([-4.2, -1.45, 0])
        k2, i2 = k1.copy(), i1.copy()
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(gr))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(VGroup(dk, dl)), FadeIn(VGroup(k1, i1)))
        self.L(5, FadeIn(VGroup(me, ml)))
        self.L(6, k2.animate.move_to([4.2, -0.35, 0]))
        self.L(7, i2.animate.move_to([4.2, -1.45, 0]))
        self.L(8, Create(hl(k2, GREEN)), gr.animate.set_opacity(0.35))


CMDL = ["$ cat /proc/cmdline",
        "BOOT_IMAGE=/boot/vmlinuz-6.8.0-31-generic root=UUID=... ro"]


class Note(Sec):
    SID = "note"

    def body(self):
        t = title("A note for the kernel")
        a, b = box("GRUB", 2.8, 1.0, PURPLE), box("kernel", 2.8, 1.0, BLUE)
        r = row(a, b, buff=4.6)
        tm = term(CMDL, 23, head=ENV + "  # shortened, number hidden")
        n = row(chip("here's your kernel", BLUE, 24), chip("there's your home", GREEN, 24), buff=0.8)
        fit(stack(r, tm, n, buff=0.6))
        ar = arrow(a, b, how="right")
        lb = T("one line of text", 20, YELLOW).next_to(ar, UP, buff=0.12)
        ln = tm.lines[1]
        def span(i, j):             # characters i..j of the (monospace) line
            w = ln.width / len(CMDL[1])
            r = Rectangle(width=w * (j - i), height=ln.height).move_to([ln.get_left()[0] + w * (i + j) / 2, ln.get_y(), 0])
            return r
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, GrowArrow(ar), FadeIn(lb))
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(tm))
        self.L(5, Create(h := hl(span(0, 41), BLUE)))
        self.L(6, Transform(h, hl(span(42, 55), GREEN)))
        self.L(7)
        self.L(8, FadeOut(h), up(n))


BOOT = ["$ ls -l /boot",
        "-rw-r--r-- 67114764 initrd.img-6.8.0-31-generic",
        "-rw------- 14928264 vmlinuz-6.8.0-31-generic"]


class Files(Sec):
    SID = "files"

    def body(self):
        t = title("Two files in /boot")
        tm = term(BOOT, 22, head=ENV + "  # shortened").move_to([0, 1.4, 0])
        x0 = -3.6

        def bar(name, mb, color, y):
            r = Rectangle(width=mb * 0.12, height=0.7, color=color, fill_color=color, fill_opacity=0.55)
            r.move_to([x0 + r.width / 2, y, 0])
            return VGroup(r, T(name, 24, color).next_to([x0, y, 0], LEFT, buff=0.25),
                          T(f"{mb} MB", 22, FG, weight="BOLD").next_to(r, RIGHT, buff=0.2))
        b1, b2 = bar("kernel", 15, BLUE, -0.6), bar("initrd", 67, YELLOW, -1.6)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tm))
        self.L(2, FadeIn(b1))
        self.L(3)
        self.L(4, Create(h := hl(tm.lines[1])))
        self.L(5, FadeIn(b2))
        self.L(6)
        self.L(7, FadeOut(h))
        self.L(8)
        self.L(9)


class Kernel(Sec):
    SID = "kernel"

    def body(self):
        t = title("Runner three: the kernel")
        k = box("kernel", 3.2, 1.6, BLUE, size=30).move_to([-4.2, 0.6, 0])
        todo = VGroup(*[box(s, 3.0, 0.75, GREEN, size=22) for s in ("unpack", "memory", "clock", "scheduler")])
        todo.arrange(DOWN, buff=0.2).move_to([0, 0.6, 0])
        d = disk(4.6, 0.6, "disk", DIM, 2.8, 1.6)
        p = T("the first program", 20, FG).next_to(d, DOWN, buff=0.2)
        n = chip("it needs a driver", RED, 28).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, FadeIn(k))
        self.L(1, up(todo[0]))
        self.L(2)
        self.L(3, up(todo[1]), up(todo[2]))
        self.L(4, up(todo[3]))
        self.L(5)
        self.L(6, FadeIn(d), FadeIn(p))
        self.L(7, up(n))


class Egg(Sec):
    SID = "egg"

    def body(self):
        t = title("The key is inside the car")
        ks = row(*[box(s, 3.2, 0.85, DIM, size=22) for s in ("a fast card", "an encrypted drive", "another computer")], buff=0.4)
        ks.move_to([0, 1.9, 0])
        d, v = box("the disk", 3.4, 1.3, BLUE, size=28).move_to([-3.4, -0.5, 0]), box("the driver", 3.4, 1.3, YELLOW, size=28).move_to([3.4, -0.5, 0])
        a1 = CurvedArrow(d.get_top() + UP * 0.1, v.get_top() + UP * 0.1, angle=-0.6, color=RED)
        a2 = CurvedArrow(v.get_bottom() + DOWN * 0.1, d.get_bottom() + DOWN * 0.1, angle=-0.6, color=RED)
        l1, l2 = T("to read it, you need", 20, RED).move_to([0, -0.05, 0]), T("is stored on", 20, RED).move_to([0, -1.25, 0])
        self.add(t)
        self.L(0)
        self.L(1, LaggedStart(*[FadeIn(x) for x in ks], lag_ratio=0.3, run_time=1.2))
        self.L(2, Indicate(ks[0]), Indicate(ks[1]))
        self.L(3, Indicate(ks[2]))
        self.L(4)
        self.L(5, FadeIn(v))
        self.L(6, FadeIn(d))
        self.L(7, [Create(a1), FadeIn(l1)], [Create(a2), FadeIn(l2)])
        self.L(8)
        self.L(9)
        self.L(10)


class Toolbox(Sec):
    SID = "toolbox"

    def body(self):
        t = title("A toolbox in memory")
        m = box("", 12.0, 3.6, GREEN).move_to([0, 0.5, 0])
        ml = T("memory", 22, GREEN).next_to(m[0].get_corner(UP + LEFT), DOWN + RIGHT, buff=0.18)
        k = box("kernel", 2.8, 1.4, BLUE, size=26).move_to([-4.0, 0.4, 0])
        b = box("", 6.6, 2.7, YELLOW).move_to([2.2, 0.4, 0])
        bl = T("initramfs", 26, YELLOW, weight="BOLD").move_to([2.2, 1.35, 0])
        dots = VGroup(*[Rectangle(width=0.2, height=0.2, color=DIM, fill_color=DIM, fill_opacity=0.6, stroke_width=1)
                        for _ in range(60)]).arrange_in_grid(5, 12, buff=0.08).move_to([0.9, 0.1, 0])
        dl = T("1001 drivers", 20, FG).next_to(dots, DOWN, buff=0.12)
        tl = VGroup(*[box(s, 1.9, 0.55, PURPLE, size=18) for s in ("tools", "scripts")]).arrange(DOWN, buff=0.2).move_to([4.2, 0.1, 0])
        n = chip("just enough to find the real system", GREEN, 24).move_to([0, -2.05, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(m), FadeIn(ml), FadeIn(b))
        self.L(2, FadeIn(k))
        self.L(3, FadeIn(bl))
        self.L(4)
        self.L(5, FadeIn(dots), FadeIn(dl))
        self.L(6)
        self.L(7, FadeIn(tl))
        self.L(8, up(n))


INIT = ["for x in $(cat /proc/cmdline); do     # read the note",
        "...",
        "mountroot                             # find home",
        "...",
        "exec run-init ... \"${rootmnt}\" \"${init}\" ...   # hand over"]


class Script(Sec):
    SID = "script"

    def body(self):
        t = title("The first program is a script")
        c = code(INIT, 23, head="/init in the initramfs  (shortened, comments are ours)", language="bash")
        b1, b2 = box("the toolbox", 3.4, 1.0, YELLOW), box("the real disk", 3.4, 1.0, GREEN)
        r = row(b1, b2, buff=3.0)
        fit(stack(c, r, buff=0.7))
        ar = arrow(b1, b2, how="right")
        self.add(t)
        self.L(0, FadeIn(b1))
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c))
        self.L(4)
        self.L(5, Create(h := hl(c.lines[0])))
        self.L(6, Transform(h, hl(c.lines[2], GREEN)), FadeIn(b2))
        self.L(7, Transform(h, hl(c.lines[4], PURPLE)), GrowArrow(ar))
        self.L(8)
        self.L(9, FadeOut(h), b1.animate.set_opacity(0.25))


PS = ["$ ps -o pid,ppid,comm -p 1,2",
      "    PID    PPID COMMAND",
      "      1       0 systemd",
      "      2       0 kthreadd"]


class Pid(Sec):
    SID = "pid"

    def body(self):
        t = title("Runner four: number one")
        tm = term(PS, 24, head=ENV)
        a, b = box("the script", 3.6, 1.1, YELLOW, size=26, sub="number 1", subsize=20), box("systemd", 3.6, 1.1, GREEN, size=26, sub="still number 1", subsize=20)
        r = row(a, b, buff=2.4)
        fit(stack(tm, r, buff=0.7))
        ar = arrow(a, b, how="right")
        lb = T("turns into", 20, DIM).next_to(ar, UP, buff=0.1)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(b))
        self.L(3, FadeIn(tm))
        self.L(4, Create(h := hl(tm.lines[2], GREEN)))
        self.L(5)
        self.L(6, FadeOut(h), FadeIn(a))
        self.L(7, GrowArrow(ar), FadeIn(lb))
        self.L(8)


class Systemd(Sec):
    SID = "systemd"

    def body(self):
        t = title("Number one starts the rest")
        s = box("systemd", 3.4, 1.1, GREEN, size=30, sub="number 1", subsize=20).move_to([0, 1.7, 0])
        ks = row(*[box(x, 2.6, 0.9, BLUE, size=24) for x in ("network", "clock", "login", "services")], buff=0.5).move_to([0, -0.4, 0])
        ar = VGroup(*[arrow(s, k, how="down") for k in ks])
        p = chip("if it dies: kernel panic", RED, 28).move_to([0, -1.9, 0])
        self.add(t)
        self.L(0, FadeIn(s))
        self.L(1)
        self.L(2, LaggedStart(*[FadeIn(k) for k in ks], lag_ratio=0.4, run_time=2.2))
        self.L(3, [GrowArrow(a) for a in ar])
        self.L(4)
        self.L(5, s[0].animate.set_stroke(YELLOW))
        self.L(6)
        self.L(7, up(p))
        self.L(8)
        self.L(9)


TM = ["$ systemd-analyze",
      "Startup finished in 2.923s (kernel) + 5.118s (userspace) = 8.041s"]


class Time(Sec):
    SID = "time"

    def body(self):
        t = title("Eight seconds")
        tm = term(TM, 22, head=ENV).move_to([0, 1.5, 0])
        x0, sc = -5.4, 1.32
        a = Rectangle(width=2.9 * sc, height=0.9, color=BLUE, fill_color=BLUE, fill_opacity=0.5)
        b = Rectangle(width=5.1 * sc, height=0.9, color=GREEN, fill_color=GREEN, fill_opacity=0.5)
        a.move_to([x0 + a.width / 2, -0.5, 0])
        b.next_to(a, RIGHT, buff=0)
        la, lb = T("kernel 2.9 s", 24).move_to(a), T("systemd 5.1 s", 24).move_to(b)
        f = T("firmware: not measured here", 22, DIM).move_to([0, -1.4, 0])
        n = chip("systemd-analyze blame: overlapping times", YELLOW, 22).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(tm))
        self.L(2, FadeIn(VGroup(a, la)))
        self.L(3)
        self.L(4, FadeIn(VGroup(b, lb)))
        self.L(5)
        self.L(6, Create(h := hl(VGroup(a, b), YELLOW)))
        self.L(7, FadeOut(h), FadeIn(f))
        self.L(8)
        self.L(9, up(n))
        self.L(10)
        self.L(11)


class Stuck(Sec):
    SID = "stuck"

    def body(self):
        t = title("Who was the last runner?")
        rows = [("black screen, no menu", "firmware or bootloader", YELLOW),
                ("a shell: (initramfs)", "can't find the real disk", RED),
                ("emergency mode", "a service failed", GREEN)]
        g = VGroup()
        for a, b, c in rows:
            g.add(row(box(a, 5.2, 1.0, c, size=24), T(b, 26), buff=0.6))
        g.arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(g[0]))
        self.L(3, up(g[1][0]))
        self.L(4, up(g[1][1]))
        self.L(5)
        self.L(6, up(g[2][0]))
        self.L(7, up(g[2][1]))
        self.L(8)


class Board(Sec):
    SID = "board"

    def body(self):
        t = title("The same race on a small board")
        cols = VGroup()
        for (n, c), m in zip(NAMES, ("chip's own code", "U-Boot", "kernel", "init")):
            cols.add(stack(box(n, 2.8, 0.9, DIM, size=22), box(m, 2.8, 1.1, c, size=24), buff=0.7))
        cols.arrange(RIGHT, buff=0.55)
        n = chip("the disk driver is built in: often no toolbox", GREEN, 24)
        fit(stack(cols, n, buff=0.7))
        ar = VGroup(*[arrow(cols[i][1], cols[i + 1][1], how="right") for i in range(3)])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(VGroup(*[c[0] for c in cols])))
        self.L(2)
        self.L(3, up(cols[0][1]))
        self.L(4, up(cols[1][1]))
        self.L(5, up(cols[2][1]))
        self.L(6, up(n))
        self.L(7)
        self.L(8, up(cols[3][1]), [GrowArrow(a) for a in ar])


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g, ar = relay(1.3)
        n = VGroup(*[chip(s, c, 24) for s, c in (("the note: where home is", PURPLE), ("the toolbox: drivers", YELLOW))]).arrange(RIGHT, buff=0.6).move_to([0, -0.7, 0])
        nx = chip("Next  ·  inside a program file (ELF)", BLUE, 24).move_to([0, -2.0, 0])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(g), FadeIn(ar))
        self.L(2, Indicate(g[1], color=PURPLE), up(n[0]))
        self.L(3, up(n[1]))
        self.L(4, Create(hl(g[3], GREEN)))
        self.L(5)
        self.L(6, up(nx))
        self.L(7)
