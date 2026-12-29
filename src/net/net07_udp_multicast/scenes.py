"""net07 scenes. Every terminal panel is cut from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, kernel 6.8, GCC 13.3, as a normal user, over lo). Long commands and
dropped lines are marked "shortened". Code panels are simplified from demo/mcast.c."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

SHORT = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, all on lo)  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred there."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def run(prefix):
    """Output of the first command in demo/out.txt that starts with prefix."""
    i = next(k for k, l in enumerate(OUT) if l.startswith("$ " + prefix))
    j = next(k for k in range(i, len(OUT)) if not OUT[k])
    return [l.replace("\t", "    ") for l in OUT[i + 1:j]]


def got(lines, *names):
    """Only the 'X got ...' lines of the named receivers."""
    return [l for l in lines if any(l.startswith(n + " got") for n in names)]


def tm(cmd, lines, size=22):
    return term(["$ " + cmd] + lines, size, head=SHORT)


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


def fan(color, n=4, w=2.4):
    """A sender on the left, n hosts on the right, and one arrow to each."""
    s = box("sender", 2.4, 1.0, GREEN, size=24)
    hs = stack(*[box(f"host {i + 1}", w, 0.75, DIM, size=20) for i in range(n)], buff=0.3)
    row(s, hs, buff=4.2)
    return s, hs


def arrows(s, hs, color, which=None):
    return VGroup(*[arrow(s, h, color, how="right") for i, h in enumerate(hs) if which is None or i in which])


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  07", 20, BLUE, weight="BOLD")
        big = T("One packet, many listeners", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("call everybody", 4.4, 1.1, RED, size=25, sub="say it 100 times", subsize=18),
                box("stand up in the room", 4.4, 1.1, GREEN, size=25, sub="say it once", subsize=18), buff=1.0)
        tp = row(chip("broadcast", YELLOW, 24), chip("multicast", PURPLE, 24), buff=0.6)
        fit(stack(kick, big, bar, r, tp, buff=0.5), top=3.3)
        self.L(0, FadeIn(kick))
        self.L(1, up(r[0]))
        self.L(2)
        self.L(3, up(r[1]))
        self.L(4)
        self.L(5)
        self.L(6, Write(big, run_time=1.2), GrowFromEdge(bar, LEFT))
        self.L(7, up(tp))


class Calls(Sec):
    SID = "calls"

    def body(self):
        t = title("Unicast: one copy for each receiver")
        s, hs = fan(BLUE)
        g = VGroup(s, hs)
        n = chip("the same bytes, once per receiver", RED, 25)
        fit(stack(g, n, buff=0.5))
        ar = arrows(s, hs, BLUE)
        self.add(t)
        self.L(0, FadeIn(s), [FadeIn(hs[0]), GrowArrow(ar[0])])
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(VGroup(*hs[1:])))
        self.L(4, *[GrowArrow(a, run_time=0.8) for a in ar[1:]])
        self.L(5, up(n))
        self.L(6)
        self.L(7)
        self.L(8)


class Shout(Sec):
    SID = "shout"

    def body(self):
        t = title("Broadcast: a shout")
        s, hs = fan(YELLOW)
        fit(VGroup(s, hs), top=2.2, bottom=-1.6, w=8.6)
        room = Rectangle(width=VGroup(s, hs).width + 1.0, height=VGroup(s, hs).height + 0.4, color=YELLOW, stroke_width=2).move_to(VGroup(s, hs))
        lab = T("the local network", 20, YELLOW).next_to(room, DOWN, buff=0.12)
        ar = arrows(s, hs, YELLOW)
        rt = box("router", 1.6, 0.9, RED, size=20).next_to(room, RIGHT, buff=0.15)
        self.add(t)
        self.L(0, [FadeIn(s), FadeIn(hs)])
        self.L(1, [GrowArrow(a) for a in ar])
        self.L(2, [Create(room), FadeIn(lab)])
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, FadeIn(rt))


class Careful(Sec):
    SID = "careful"

    def body(self):
        t = title("Do you really mean it?")
        r = row(box("receiver A", 3.0, 0.9, BLUE, size=22), box("receiver B", 3.0, 0.9, GREEN, size=22), buff=1.0)
        l = run("./mcast brecv A 5009")
        p = tm("./mcast bsend 127.255.255.255 5009 0", l[:1], 23)
        c = code(["int yes = 1;", "setsockopt(s, SOL_SOCKET, SO_BROADCAST, &yes, sizeof yes);"], 22,
                 head="demo/mcast.c (simplified)", language="c")
        fit(stack(r, p, c, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1)
        self.L(2, FadeIn(p))
        self.L(3, show(p, 1))
        self.L(4, Create(h := hl(p.lines[1], RED)))
        self.L(5)
        self.L(6)
        self.L(7)
        self.L(8)
        self.L(9, FadeOut(h), FadeIn(c))
        self.L(10, Create(hl(c.lines[1], GREEN)))


class Both(Sec):
    SID = "both"

    def body(self):
        t = title("Sent once, received twice")
        l, u = run("./mcast brecv A 5009"), run("./mcast brecv A 5010")
        p = tm("./mcast bsend 127.255.255.255 5009 1", l[1:4], 21)
        q = tm("./mcast bsend 127.0.0.1 5010 0", got(u, "B") + [x for x in u if x.startswith("A: ")], 21)
        la, lb = chip("broadcast: everybody", YELLOW, 22), chip("a normal packet: one receiver", BLUE, 22)
        fit(stack(la, p, lb, q, buff=0.3))
        hide(p)
        hide(q)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2, 4))
        self.L(3, Create(h := hl(VGroup(*p.lines[2:4]), GREEN)))
        self.L(4)
        self.L(5, FadeOut(h), FadeIn(q))
        self.L(6, show(q, 1))
        self.L(7, show(q, 2), Create(hl(q.lines[2], RED)))
        self.L(8, up(lb))
        self.L(9, up(la))


class Rude(Sec):
    SID = "rude"

    def body(self):
        t = title("Everybody has to listen")
        s, hs = fan(YELLOW)
        fit(VGroup(s, hs), w=9.0)
        ar = arrows(s, hs, YELLOW)
        mc = VGroup(*[arrow(s, hs[i], PURPLE, how="right") for i in (0, 2)])
        no = VGroup(*[T("not interested", 18, DIM).next_to(hs[i], RIGHT, buff=0.2) for i in (1, 3)])
        self.add(t)
        self.L(0, [FadeIn(s), FadeIn(hs)], [GrowArrow(a) for a in ar])
        self.L(1, FadeIn(no))
        self.L(2, Indicate(VGroup(hs[1], hs[3]), color=RED))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, FadeOut(ar))
        self.L(7)
        self.L(8, [GrowArrow(a) for a in mc], [hs[i][0].animate.set_stroke(PURPLE) for i in (0, 2)])


class Radio(Sec):
    SID = "radio"

    def body(self):
        t = title("Multicast: a radio station")
        st = box("the station", 3.2, 1.2, GREEN, size=25, sub="sends once", subsize=18)
        ch = box("channel", 4.0, 1.4, PURPLE, size=24, sub="239.1.2.3", subsize=30)
        ls = stack(box("listener", 2.6, 0.9, BLUE, size=22), box("listener", 2.6, 0.9, BLUE, size=22), buff=0.6)
        r = row(st, ch, ls, buff=1.5)
        n = chip("group address: the name of a channel", PURPLE, 25)
        fit(stack(r, n, buff=0.9))
        ip = ch[1][1]
        ch[1].remove(ip)
        a1 = arrow(st, ch, GREEN, how="right")
        a2 = VGroup(*[arrow(ch, x, PURPLE, how="right") for x in ls])
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(st))
        self.L(2, FadeIn(ch), GrowArrow(a1))
        self.L(3)
        self.L(4, FadeIn(ls), [GrowArrow(a) for a in a2])
        self.L(5, [FadeOut(a2[1]), ls[1].animate.set_opacity(0.3)])
        self.L(6, Indicate(ch, color=PURPLE))
        self.L(7)
        self.L(8, up(n))
        self.L(9, FadeIn(ip))
        self.L(10)
        self.L(11)


class Join(Sec):
    SID = "join"

    def body(self):
        t = title("Tuning in")
        c = code(["bind(s, &port_5007, len);", "", 'mr.imr_multiaddr = "239.1.2.3";   /* which group   */',
                  'mr.imr_address   = "127.0.0.1";   /* which network */',
                  "setsockopt(s, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mr, sizeof mr);", "", "recvfrom(s, buf, ...);", "close(s);"],
                 22, head="demo/mcast.c, recv_group() (simplified: address conversions left out)", language="c")
        fit(c)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0], BLUE)))
        self.L(2, FadeOut(h))
        self.L(3, Create(h2 := hl(VGroup(*c.lines[2:4]))))
        self.L(4, Transform(h2, hl(c.lines[4], GREEN)))
        self.L(5)
        self.L(6, Transform(h2, hl(c.lines[6], BLUE)))
        self.L(7, Transform(h2, hl(c.lines[7])))


class Send(Sec):
    SID = "send"

    def body(self):
        t = title("The sender just sends")
        c = code(['sendto(s, "tick 1", 6, 0, "239.1.2.3", ...);'], 26, head="simplified from demo/mcast.c", language="c")
        m = box("your machine", 3.2, 1.2, GREEN, size=24)
        ns = stack(*[box(s, 3.4, 0.75, cc, size=20) for s, cc in (("network 1", BLUE), ("network 2", BLUE), ("loopback", PURPLE))], buff=0.25)
        r = row(m, ns, buff=3.0)
        fit(stack(c, r, buff=0.7))
        ar = arrows(m, ns, DIM)
        q = T("which one?", 24, YELLOW).move_to([m.get_x(), m.get_bottom()[1] - 0.4, 0])
        pick = arrow(m, ns[2], PURPLE, how="right")
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, FadeIn(c))
        self.L(4)
        self.L(5, [FadeIn(m), FadeIn(ns)], [GrowArrow(a) for a in ar] + [FadeIn(q)])
        self.L(6)
        self.L(7)
        self.L(8, Indicate(q, color=YELLOW))
        self.L(9, [FadeOut(ar), FadeOut(q), GrowArrow(pick)])


class Ticks(Sec):
    SID = "ticks"

    def body(self):
        t = title("One sender, two listeners")
        l = run("./mcast recv A 239.1.2.3 5007 & ./mcast recv B 239.1.2.3 5007 & sleep 0.3; ./mcast send")
        p = tm("./mcast send 239.1.2.3 5007 3", l[:7], 23)
        n = row(chip("3 messages out", GREEN, 24), chip("6 messages in", PURPLE, 24), buff=0.8)
        fit(stack(p, n, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1))
        self.L(3)
        self.L(4, show(p, 2, 5), Create(h := hl(VGroup(*p.lines[2:5]), BLUE)))
        self.L(5, show(p, 5, 8), Transform(h, hl(VGroup(*p.lines[5:8]), GREEN)))
        self.L(6, FadeOut(h), Create(hl(p.lines[1])))
        self.L(7, up(n))
        self.L(8)
        self.L(9)
        self.L(10)


class Copies(Sec):
    SID = "copies"

    def body(self):
        t = title("Who makes the copies?")
        l = [x for x in run("./mcast recv A 239.1.2.3 5007 >/dev/null & ./mcast recv B") if "239.1.2.3" in x or x.endswith("lo")]
        p = tm("ip maddr show dev lo", l, 23)
        r = row(box("your computer", 3.2, 1.1, BLUE, size=23), box("switch, router", 3.2, 1.1, YELLOW, size=23), buff=5.0)
        n = chip("IGMP: the notes about who wants what", PURPLE, 25)
        fit(stack(p, r, n, buff=0.5))
        a = arrow(r[0], r[1], PURPLE, how="right")
        w = T("I'd like this channel", 21, PURPLE).next_to(a, UP, buff=0.1)
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(p))
        self.L(2)
        self.L(3, show(p, 1, 3), Create(hl(p.lines[2], GREEN)))
        self.L(4, FadeIn(r[1]))
        self.L(5)
        self.L(6, FadeIn(r[0]), GrowArrow(a))
        self.L(7, FadeIn(w))
        self.L(8, up(n))
        self.L(9)
        self.L(10)


class Far(Sec):
    SID = "far"

    def body(self):
        t = title("How far does it travel?")
        r = row(box("sender", 2.6, 1.0, GREEN, size=24), box("router", 2.6, 1.0, YELLOW, size=24), box("elsewhere", 2.6, 1.0, DIM, size=24), buff=2.0)
        p = tm("./mcast defaults", run("./mcast defaults")[:1], 24)
        n = chip("local network only, unless you ask for more", BLUE, 25)
        fit(stack(r, p, n, buff=0.7))
        hide(p)
        a = arrow(r[0], r[1], GREEN, how="right")
        one = T("1", 34, GREEN, weight="BOLD").next_to(a, UP, buff=0.1)
        zero = T("0: stop", 24, RED, weight="BOLD").next_to(r[1], RIGHT, buff=0.3)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4, FadeIn(p), show(p, 1))
        self.L(5, [GrowArrow(a), FadeIn(one)], FadeIn(zero))
        self.L(6, up(n))
        self.L(7)
        self.L(8, Indicate(r[1], color=RED))


SURPRISE = "./mcast recv A 239.1.1.1 5008 any & "


class Surprise(Sec):
    SID = "surprise"

    def body(self):
        t = title("A message that B never asked for")
        r = row(box("A", 4.6, 1.1, BLUE, size=26, sub="group 239.1.1.1, port 5008", subsize=18),
                box("B", 4.6, 1.1, GREEN, size=26, sub="group 239.2.2.2, port 5008", subsize=18), buff=0.9)
        p = tm("./mcast send 239.1.1.1 5008 1", run(SURPRISE)[:3], 24)
        fit(stack(r, p, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(r[0]), FadeIn(r[1]))
        self.L(2)
        self.L(3, [Indicate(r[0][1][1], color=YELLOW), Indicate(r[1][1][1], color=YELLOW)])
        self.L(4)
        self.L(5, FadeIn(p), show(p, 1))
        self.L(6, show(p, 2))
        self.L(7)
        self.L(8, show(p, 3), Create(hl(p.lines[3], RED)))
        self.L(9, r[1][0].animate.set_stroke(RED))
        self.L(10)


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Only my own groups, please")
        m = box("the whole machine", 9.0, 0.95, YELLOW, size=24, sub="receives every group that somebody joined", subsize=18)
        c = code(["int all = 0;", "setsockopt(s, IPPROTO_IP, IP_MULTICAST_ALL, &all, sizeof all);"], 22,
                 head="demo/mcast.c, recv_group() (simplified)", language="c")
        l = run("./mcast recv A 239.1.1.1 5008 any 0")
        p = tm("./mcast send 239.1.1.1 5008 1", got(l, "A") + [x for x in l if x.startswith("B: ")], 22)
        fit(stack(m, c, p, buff=0.45))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, up(m))
        self.L(4)
        self.L(5, Indicate(m, color=YELLOW))
        self.L(6, FadeIn(c), Create(hl(c.lines[1], GREEN)))
        self.L(7, FadeIn(p), show(p, 1))
        self.L(8, show(p, 2), Create(hl(p.lines[2], GREEN)))
        self.L(9)


class Lost(Sec):
    SID = "lost"

    def body(self):
        t = title("Nobody checks if it arrived")
        ms = row(*[box(str(i), 1.2, 0.9, BLUE, size=28) for i in range(4, 10)], buff=0.4)
        n = chip("it's still UDP", YELLOW, 26)
        a = chip("number 7, please?", GREEN, 26)
        fit(stack(ms, n, a, buff=0.75))
        for b in ms:
            b[1].set_opacity(0)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(VGroup(*[b[0] for b in ms])))
        self.L(3, ms[3][0].animate.set_stroke(RED).set_fill(RED, 0.25))
        self.L(4)
        self.L(5, up(n))
        self.L(6)
        self.L(7, [b[1].animate.set_opacity(1) for b in ms])
        self.L(8, up(a))
        self.L(9)


class Where(Sec):
    SID = "where"

    def body(self):
        t = title("Where you meet it")
        g = stack(*[box(a, 9.5, 0.85, c, size=24, sub=s, subsize=17) for a, s, c in (
            ("names that end in .local", "multicast DNS, 224.0.0.251", BLUE),
            ("television from your provider", "inside its own network", PURPLE),
            ("stock exchanges", "one feed of prices, many listeners", GREEN),
            ("not on the public internet", "only inside managed networks", RED))], buff=0.25)
        fit(g)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(g[0]))
        self.L(3)
        self.L(4, up(g[1]))
        self.L(5, up(g[2]))
        self.L(6, up(g[3]))
        self.L(7)


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.7, c, size=23) for s, c in (
            ("broadcast: a shout, everybody listens", YELLOW),
            ("multicast: a channel, only members hear it", PURPLE),
            ("the listener joins, the sender just sends", BLUE),
            ("messages may get lost: number them", RED),
            ("it stays on the local network by default", BLUE),
            ("on Linux: listen to your own groups only", GREEN))], buff=0.15)
        n = T("Next: net 08, socket options that matter", 22, DIM)
        fit(stack(g, n, buff=0.3))
        self.add(t)
        self.L(0)
        for i in range(6):
            self.L(i + 1, up(g[i]))
        self.L(7)
        self.L(8, up(n))
        self.L(9)
