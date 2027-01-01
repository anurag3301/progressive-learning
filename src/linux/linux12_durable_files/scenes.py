"""linux12 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS: Ubuntu 24.04,
kernel 6.8, ext4). Panels that show only some lines say "shortened"."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, ext4)"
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
        kick = T("SYSTEMS PROGRAMMING  ·  LINUX  ·  12", 20, BLUE, weight="BOLD")
        big = T("Is my file really saved?", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("saved!", 3.0, 1.1, GREEN, size=30), box("power cut", 3.0, 1.1, RED, size=30),
                box("?", 2.0, 1.1, YELLOW, size=36), buff=1.0)
        fit(stack(kick, big, bar, r, buff=0.6), top=3.3)
        self.play_all(7, {
            0: [[FadeIn(kick), Write(big, run_time=1.2)], FadeIn(r[0])],
            1: [FadeIn(r[1])],
            2: [FadeIn(r[2])],
            5: [GrowFromEdge(bar, LEFT)],
        })


class Desk(S):
    SID = "desk"

    def body(self):
        t = title("A desk, and an archive")
        r = row(box("you", 2.6, 1.3, BLUE, size=28), box("the desk", 3.4, 1.3, YELLOW, size=28, sub="quick", subsize=20),
                box("the archive", 3.6, 1.3, GREEN, size=28, sub="down the stairs", subsize=20), buff=1.5)
        letters = row(*[box("letter", 1.5, 0.55, FG, size=18) for _ in range(3)], buff=0.15)
        fit(stack(letters, r, buff=0.5))
        letters.set_x(r[1].get_x())
        a, b = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.add(t)
        self.play_all(9, {
            0: [FadeIn(r[2])],
            1: [FadeIn(r[0])],
            3: [FadeIn(r[1]), [GrowArrow(a), FadeIn(letters[0])]],
            5: [[FadeIn(letters[1]), FadeIn(letters[2])], GrowArrow(b)],
            7: [Indicate(letters[0], color=YELLOW, scale_factor=1.15)],
        })


def chain():
    return row(box("your program", 3.2, 1.3, BLUE, size=25), box("page cache", 3.4, 1.3, YELLOW, size=27, sub="in memory", subsize=20),
               box("disk", 2.8, 1.3, GREEN, size=27, sub="stays", subsize=20), buff=1.9)


class Cache(S):
    SID = "cache"

    def body(self):
        t = title("The page cache")
        r = chain()
        n = chip("done = it's on the desk", YELLOW, 26)
        fit(stack(r, n, buff=0.9))
        a, b = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        la = T("write", 22, mono=True).next_to(a, UP, buff=0.15)
        lb = T("later", 22, DIM).next_to(b, UP, buff=0.15)
        self.add(t)
        self.play_all(9, {
            0: [FadeIn(r[2])],
            1: [FadeIn(r[1])],
            2: [FadeIn(r[0]), [GrowArrow(a), FadeIn(la)]],
            4: [up(n)],
            6: [[GrowArrow(b), FadeIn(lb)]],
        })


class Read(S):
    SID = "read"

    def body(self):
        t = title("Everybody looks on the desk first")
        r = chain()
        who = box("another program", 3.4, 1.0, PURPLE, size=23)
        cap = row(chip("program crashes: fine", GREEN, 24), chip("machine stops: gone", RED, 24), buff=0.8)
        fit(stack(who, r, cap, buff=0.75))
        who.set_x(r[1].get_x())
        a, c = arrow(r[0], r[1], how="right"), arrow(r[1], who, PURPLE, how="up")
        self.add(t, r, a)
        self.play_all(9, {
            0: [FadeIn(who)],
            2: [GrowArrow(c)],
            5: [up(cap[0]), r[0].animate.set_opacity(0.25)],
            7: [up(cap[1])],
            8: [r[1].animate.set_opacity(0.2)],
        })


class Dirty(S):
    SID = "dirty"

    def body(self):
        t = title("The pile on the desk")
        p = term(["$ ./dirty", "before        Dirty:               264 kB", "after write   Dirty:             36848 kB"], 27, head=ENV)
        n = chip("dirty = not on the disk yet", YELLOW, 26)
        fit(stack(n, p, buff=0.8))
        hide(p)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(n)],
            3: [FadeIn(p)],
            4: [show(p, 1)],
            5: [show(p, 2)],
            7: [Create(hl(p.lines[2], RED))],
        })


class Fsync(S):
    SID = "fsync"

    def body(self):
        t = title("fsync: I'll wait here")
        c = code(["write(fd, mb, sizeof mb);      // on the desk",
                  "fsync(fd);                     // on the disk"], 26, head="simplified from demo/dirty.c", language="c")
        p = term(["$ ./dirty", "before        Dirty:               264 kB", "after write   Dirty:             36848 kB",
                  "after fsync   Dirty:               112 kB"], 25, head=ENV)
        fit(stack(c, p, buff=0.6))
        c.lines[1].set_opacity(0)
        hide(p, 3)
        self.add(t)
        self.play_all(10, {
            0: [FadeIn(c)],
            3: [show(c, 1)],
            4: [Create(hl(c.lines[1], GREEN))],
            6: [FadeIn(p)],
            7: [show(p, 3), Create(hl(p.lines[3], GREEN))],
        })


class Cost(S):
    SID = "cost"

    def body(self):
        t = title("What does waiting cost?")
        p = term(["$ ./timing", "write only:        0.001 ms per note", "write + fsync:     1.162 ms per note"], 28, head=ENV)
        n = chip("about a thousand times slower", RED, 26)
        m = T("measured on a small VPS", 20, DIM)
        fit(stack(p, n, m, buff=0.5))
        hide(p)
        self.add(t)
        self.play_all(11, {
            2: [FadeIn(p)],
            4: [show(p, 1)],
            6: [show(p, 2)],
            7: [up(n)],
            8: [FadeIn(m)],
        })


class When(S):
    SID = "when"

    def body(self):
        t = title("When is it worth it?")
        left = stack(T("just write", 27, YELLOW), box("log file", 4.4, 0.85, YELLOW, size=25), box("temporary file", 4.4, 0.85, YELLOW, size=25), buff=0.3)
        right = stack(T("wait for the disk", 27, GREEN), box("your only photo", 4.4, 0.85, GREEN, size=25), box("a payment", 4.4, 0.85, GREEN, size=25), buff=0.3)
        n = chip("a hundred writes, one fsync", BLUE, 26)
        fit(stack(row(left, right, buff=1.2), n, buff=0.7))
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(left)],
            3: [[FadeIn(right[0]), FadeIn(right[1])]],
            4: [FadeIn(right[2])],
            6: [up(n)],
        })


class Replace(S):
    SID = "replace"

    def body(self):
        t = title("Changing a file, the simple way")
        c = code(["int fd = open(\"settings.txt\", O_WRONLY | O_CREAT | O_TRUNC, 0644);",
                  "write_all(fd, text);",
                  "close(fd);"], 24, head="demo/save.c, save_naive (shortened)", language="c")
        r = row(box("volume=5", 3.2, 1.1, BLUE, size=27), box("(empty)", 3.2, 1.1, RED, size=27),
                box("volume=7", 3.2, 1.1, GREEN, size=27), buff=1.2)
        fit(stack(c, r, buff=0.9))
        a, b = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        hide(c, 0)
        self.add(t)
        self.play_all(10, {
            1: [FadeIn(r[0])],
            3: [FadeIn(c[0]), FadeIn(c[1][0])],
            4: [show(c, 0), [GrowArrow(a), FadeIn(r[1])]],
            5: [show(c, 1, 3), [GrowArrow(b), FadeIn(r[2])]],
            7: [Create(hl(r[1], RED, buff=0.15))],
        })


class NaiveRun(S):
    SID = "naive_run"

    def body(self):
        t = title("Crash, exactly there")
        p = term(["$ ./save naive volume=5", "$ cat settings.txt", "volume=5", "$ ./save naive volume=7 crash", "crash!",
                  "$ wc -c settings.txt", "0 settings.txt"], 25, head=ENV)
        fit(p)
        hide(p, 0)
        self.add(t)
        self.play_all(11, {
            1: [FadeIn(p[0]), FadeIn(p[1][0])],
            3: [show(p, 0, 3)],
            4: [show(p, 3, 5)],
            5: [show(p, 5)],
            7: [show(p, 6), Create(hl(p.lines[6], RED))],
        })


class Idea(S):
    SID = "idea"

    def body(self):
        t = title("Paint a new sign first")
        old = box("open 9 to 5", 4.2, 1.4, BLUE, size=30, sub="on the wall", subsize=20)
        new = box("open 9 to 7", 4.2, 1.4, GREEN, size=30, sub="still on the floor", subsize=20)
        r = row(old, new, buff=1.6)
        n = chip("the old one, or the new one. Never an empty wall", GREEN, 25)
        fit(stack(r, n, buff=1.0))
        po, pn = old.get_center(), new.get_center()
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(old)],
            3: [FadeIn(new)],
            4: [[old.animate.move_to(pn), new.animate.move_to(po)], new[1][1].animate.set_opacity(0), old[1][1].animate.set_opacity(0)],
            6: [up(n)],
        })


STEPS = [("1", "write settings.tmp", BLUE), ("2", "fsync: wait for the disk", YELLOW), ("3", "rename it to settings.txt", GREEN)]


def ladder(items):
    g = VGroup()
    for n, s, c in items:
        g.add(row(box(n, 0.8, 0.8, c, size=27), box(s, 6.8, 0.8, c, size=26), buff=0.15))
    return g.arrange(DOWN, buff=0.35)


class Steps(S):
    SID = "steps"

    def body(self):
        t = title("Three steps")
        g = ladder(STEPS)
        c = code(["rename(\"settings.tmp\", \"settings.txt\")"], 27, head="from demo/save.c, save_safely", language="c")
        fit(stack(g, c, buff=0.65))
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(g[0])],
            3: [FadeIn(g[1])],
            4: [FadeIn(g[2])],
            6: [FadeIn(c)],
        })


class SafeRun(S):
    SID = "safe_run"

    def body(self):
        t = title("The same crash again")
        p = term(["$ ./save safe volume=5", "$ cat settings.txt", "volume=5", "$ ./save safe volume=7 crash", "crash!",
                  "$ cat settings.txt", "volume=5", "$ ./save safe volume=7", "$ cat settings.txt", "volume=7"], 23, head=ENV)
        fit(p)
        hide(p, 0)
        self.add(t, p[0], p[1][0])
        self.play_all(11, {
            1: [show(p, 0, 3)],
            2: [show(p, 3, 5)],
            3: [show(p, 5, 7), Create(hl(p.lines[6], GREEN))],
            6: [show(p, 7, 10)],
        })


class Order(S):
    SID = "order"

    def body(self):
        t = title("Why wait in the middle?")
        desk = row(box("new text", 3.4, 1.0, BLUE, size=26), box("new name", 3.4, 1.0, YELLOW, size=26), buff=0.6)
        disk = row(box("nothing?", 3.4, 1.0, RED, size=26), box("new name", 3.4, 1.0, YELLOW, size=26), buff=0.6)
        g = VGroup(row(T("desk", 25, DIM), desk, buff=0.8), row(T("disk", 25, DIM), disk, buff=0.8)).arrange(DOWN, buff=1.0)
        n = chip("first the text, and then the name", GREEN, 26)
        fit(stack(g, n, buff=0.6))
        a = arrow(desk[1], disk[1], how="down")
        self.add(t)
        self.play_all(9, {
            2: [FadeIn(g[0][0])],
            3: [FadeIn(desk[0]), FadeIn(desk[1])],
            5: [FadeIn(g[1][0]), [GrowArrow(a), FadeIn(disk[1])], FadeIn(disk[0])],
            7: [up(n)],
        })


class Directory(S):
    SID = "directory"

    def body(self):
        t = title("Where does a name live?")
        d = box("the directory: a list of names", 7.4, 0.8, BLUE, size=26)
        names = row(chip("notes.txt", DIM, 24), chip("settings.txt", GREEN, 24), chip("photo.jpg", DIM, 24), buff=0.5)
        c = code(["int dir = open(\".\", O_RDONLY | O_DIRECTORY);",
                  "fsync(dir);"], 26, head="demo/save.c, save_safely (shortened)", language="c")
        fit(stack(d, names, c, buff=0.55))
        self.add(t)
        self.play_all(11, {
            2: [FadeIn(d)],
            3: [FadeIn(names)],
            4: [Indicate(names[1], color=GREEN, scale_factor=1.12)],
            6: [FadeIn(c)],
        })


class Moments(S):
    SID = "moments"

    def body(self):
        t = title("Pull the plug")
        items = [("writing the new file", "volume=5", BLUE), ("waiting for the disk", "volume=5", BLUE),
                 ("swapping the names", "5 or 7, but complete", YELLOW), ("after the last step", "volume=7", GREEN)]
        rows = VGroup()
        for a, b, c in items:
            left = box(a, 5.4, 0.85, DIM, size=25)
            rows.add(VGroup(left, box(b, 4.6, 0.85, c, size=25).next_to(left, RIGHT, buff=1.1)))
        rows.arrange(DOWN, buff=0.35)
        fit(rows)
        ars = [arrow(x[0], x[1], how="right") for x in rows]

        def res(i):
            return [GrowArrow(ars[i]), FadeIn(rows[i][1])]

        self.add(t)
        self.play_all(10, {
            1: [FadeIn(rows[0][0])],
            2: [res(0)],
            3: [FadeIn(rows[1][0])],
            4: [res(1)],
            5: [FadeIn(rows[2][0])],
            6: [res(2)],
            7: [FadeIn(rows[3][0]), res(3)],
        })


class Strace(S):
    SID = "strace"

    def body(self):
        t = title("The whole trick, live")
        p = term(["$ strace -e trace=openat,write,fsync,rename ./save safe volume=8",
                  "openat(AT_FDCWD, \"settings.tmp\", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3",
                  "write(3, \"volume=8\\n\", 9)               = 9",
                  "fsync(3)                                = 0",
                  "rename(\"settings.tmp\", \"settings.txt\")  = 0",
                  "openat(AT_FDCWD, \".\", O_RDONLY|O_DIRECTORY) = 3",
                  "fsync(3)                                = 0"], 22, head="bash  (small VPS, strace 6.8; shortened)")
        fit(p)
        hide(p)
        self.add(t)
        self.play_all(8, {
            0: [FadeIn(p)],
            1: [show(p, 1)],
            2: [show(p, 2)],
            3: [show(p, 3)],
            4: [show(p, 4)],
            5: [show(p, 5, 7)],
            6: [Create(hl(VGroup(*p.lines[1:7]), GREEN))],
        })


class Recap(S):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = [("write", "on the desk: fast, but not saved yet", YELLOW),
                 ("fsync", "waits until it's on the disk", GREEN),
                 ("the price", "waiting, so use it where it matters", RED),
                 ("replacing", "new file, fsync, then swap the names", BLUE)]
        rows = VGroup()
        for n, d, c in items:
            b = box(n, 3.0, 0.75, c, size=23)
            rows.add(VGroup(b, T(d, 25, FG).next_to(b, RIGHT, buff=0.45)))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        nx = chip("next in Linux: /proc and /sys", BLUE, 24)
        fit(stack(rows, nx, buff=0.55))
        self.add(t)
        self.play_all(9, {
            1: [FadeIn(rows[0], shift=RIGHT * 0.2)],
            2: [FadeIn(rows[1], shift=RIGHT * 0.2)],
            3: [FadeIn(rows[2], shift=RIGHT * 0.2)],
            5: [FadeIn(rows[3], shift=RIGHT * 0.2)],
            7: [up(nx)],
        })
