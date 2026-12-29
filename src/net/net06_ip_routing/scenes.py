"""net06 scenes. Terminal panels are cut from demo/out.txt (real run on a small VPS: Ubuntu 24.04,
kernel 6.8; public addresses and MACs masked by demo/mask.py). Lines from demo/lpm.py are a model
and the panel head says so. Dropped lines are marked "shortened"."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate, Line,
    Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8; addresses masked)"
SHORT = ENV + "  # shortened"
MODEL = "python3 lpm.py  (a hand-written model, not the kernel)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred there."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def block(cmd):
    """'$ cmd' and its output from demo/out.txt, up to the blank line."""
    k = OUT.index("$ " + cmd)
    j = next(i for i in range(k, len(OUT)) if not OUT[i])
    return [l.rstrip() for l in OUT[k:j]]


def model(start, n):
    """n lines of lpm.py output, starting at the first line that starts with `start`."""
    k = OUT.index("$ python3 lpm.py")
    i = next(j for j in range(k + 1, len(OUT)) if OUT[j].startswith(start))
    return OUT[i:i + n]


def tm(lines, size=22, head=ENV):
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


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  06", 20, BLUE, weight="BOLD")
        big = T("How a packet finds its way", 56, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a, b = chip("small things: fine", GREEN, 26), chip("big things: hang forever", RED, 26)
        r = row(box("you", 2.4, 1.0, BLUE), box("the internet", 3.4, 1.0, DIM), box("server", 2.4, 1.0, GREEN), buff=1.3)
        fit(stack(kick, big, bar, r, row(a, b, buff=0.7), buff=0.5), top=3.3)
        a1, a2 = arrow(r[0], r[1], how="right"), arrow(r[1], r[2], how="right")
        self.L(0, FadeIn(kick))
        self.L(1, FadeIn(r), [GrowArrow(a1), GrowArrow(a2)])
        self.L(2, up(a))
        self.L(3, up(b))
        self.L(4)
        self.L(5, Indicate(r[1], color=RED))
        self.L(6, Write(big, run_time=1.2))
        self.L(7, GrowFromEdge(bar, LEFT))


class Address(Sec):
    SID = "address"

    def body(self):
        t = title("A street and a house number")
        a = T("192.0.2.", 60, BLUE, mono=True)
        b = T("7", 60, YELLOW, mono=True)
        s = T("/24", 60, PURPLE, mono=True)
        ad = row(a, b, s, buff=0.12, aligned_edge=DOWN)
        n = chip("prefix = the street part", BLUE, 26)
        ba = Rectangle(width=7.5, height=0.7, color=BLUE, fill_color=BLUE, fill_opacity=0.35, stroke_width=2)
        bb = Rectangle(width=2.5, height=0.7, color=YELLOW, fill_color=YELLOW, fill_opacity=0.35, stroke_width=2)
        bits = row(ba, bb, buff=0)
        fit(stack(ad, bits, n, buff=1.0))
        s.align_to(a, UP)
        la = T("the street", 24, BLUE).next_to(a, UP, buff=0.2)
        lb = T("the house", 24, YELLOW).next_to(b, UP, buff=0.2).align_to(b, LEFT)
        ta, tb = T("24 bits", 22).move_to(ba), T("8 bits", 22).move_to(bb)
        room = T("256 addresses", 22, YELLOW).next_to(bb, DOWN, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1)
        self.L(2, FadeIn(la), FadeIn(lb))
        self.L(3)
        self.L(4, FadeIn(s))
        self.L(5, [FadeIn(ba), FadeIn(ta)])
        self.L(6, [FadeIn(bb), FadeIn(tb)])
        self.L(7, FadeIn(room))
        self.L(8, up(n))


class Routes(Sec):
    SID = "routes"

    def body(self):
        t = title("The routing table")
        p = tm(block("ip route | python3 mask.py"), 21)
        me = box("our server", 2.6, 0.95, BLUE, size=22)
        gw = box("gateway", 2.6, 0.95, YELLOW, size=22, sub="10.20.204.1", subsize=16)
        w = box("the world", 2.6, 0.95, DIM, size=22)
        r = row(me, gw, w, buff=1.5)
        ln = T("our street: 10.20.204.0/23", 20, GREEN)
        fit(stack(p, r, ln, buff=0.55))
        a1, a2 = arrow(me, gw, how="right"), arrow(gw, w, how="right")
        ln.set_x((me.get_x() + gw.get_x()) / 2)
        hide(p)
        self.add(t)
        self.L(0, FadeIn(me))
        self.L(1, FadeIn(p))
        self.L(2, show(p, 1, 3))
        self.L(3)
        self.L(4)
        self.L(5, Create(h := hl(p.lines[2], GREEN)), up(ln))
        self.L(6, Transform(h, hl(p.lines[1], YELLOW)), FadeIn(w))
        self.L(7, FadeIn(gw), GrowArrow(a1))
        self.L(8, GrowArrow(a2))
        self.L(9)


class NextStep(Sec):
    SID = "next_step"

    def body(self):
        t = title("Everybody just knows the next step")
        q = box("Is this address on my street?", 7.0, 0.9, BLUE, size=26)
        y = box("yes: deliver it myself", 5.0, 0.85, GREEN, size=23)
        n = box("no: give it to the gateway", 5.0, 0.85, YELLOW, size=23)
        hops = row(*[box(s, 2.0, 0.8, c, size=20) for s, c in
                     (("you", BLUE), ("gateway", YELLOW), ("router", YELLOW), ("router", YELLOW), ("server", GREEN))], buff=0.75)
        fit(stack(q, row(y, n, buff=0.8), hops, buff=0.75))
        ar = [arrow(a, b, how="right") for a, b in zip(hops, hops[1:])]
        self.add(t)
        self.L(0)
        self.L(1, up(q))
        self.L(2, up(y))
        self.L(3, up(n))
        self.L(4, [FadeIn(hops[0]), FadeIn(hops[4])])
        self.L(5)
        self.L(6, [GrowArrow(ar[0]), FadeIn(hops[1])])
        self.L(7, [GrowArrow(ar[1]), FadeIn(hops[2])], [GrowArrow(ar[2]), FadeIn(hops[3])])
        self.L(8, GrowArrow(ar[3]))
        self.L(9)
        self.L(10)


class Ask(Sec):
    SID = "ask"

    def body(self):
        t = title("Ask the kernel")
        a = tm(block("ip route get 1.1.1.1 | python3 mask.py")[:2], 23, SHORT)
        b = tm(block("ip route get 127.0.0.2")[:2], 23, SHORT)
        n = chip("ip route get <address>", BLUE, 26)
        fit(stack(n, a, b, buff=0.55, aligned_edge=LEFT))
        n.set_x(0)
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1, up(n))
        self.L(2, FadeIn(a))
        self.L(3, show(a, 1), Create(hl(a.lines[1], YELLOW)))
        self.L(4, FadeIn(b))
        self.L(5, show(b, 1), Create(hl(b.lines[1], GREEN)))
        self.L(6)
        self.L(7, Indicate(n, color=BLUE))


class Specific(Sec):
    SID = "specific"

    def body(self):
        t = title("Which sign do you follow?")
        g = stack(box("all other directions", 9.0, 0.95, DIM, size=26), box("city center", 6.5, 0.95, BLUE, size=26),
                  box("the hospital", 4.0, 0.95, GREEN, size=26), buff=0.35)
        n = chip("the most specific line wins", GREEN, 26)
        fit(stack(g, n, buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, up(g[0]))
        self.L(4, up(g[1]))
        self.L(5, up(g[2]))
        self.L(6)
        self.L(7, Create(hl(g[2], YELLOW)))
        self.L(8, up(n))


class Lookup(Sec):
    SID = "lookup"

    def body(self):
        t = title("Four lines fit, one wins")
        l = model("route get 10.8.3.7", 5)
        p = tm(l, 23, MODEL + "  # shortened")
        n = chip("the longest prefix wins", GREEN, 26)
        fit(stack(p, n, buff=0.7))
        hide(p)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1, 5))
        self.L(2, Create(h := hl(p.lines[1])))
        self.L(3, Transform(h, hl(p.lines[2])))
        self.L(4, Transform(h, hl(p.lines[3])))
        self.L(5, Transform(h, hl(p.lines[4])))
        self.L(6, Transform(h, hl(p.lines[4], GREEN)), up(n))
        self.L(7)
        self.L(8)


class Arp(Sec):
    SID = "arp"

    def body(self):
        t = title("Shouting down the street: ARP")
        me = box("our server", 2.8, 1.1, BLUE, size=24)
        ns = stack(*[box(s, 3.0, 0.8, c, size=21) for s, c in (("neighbor", DIM), ("gateway", YELLOW), ("neighbor", DIM))], buff=0.45)
        r = row(me, ns, buff=5.6)
        fit(r, bottom=-1.2)
        q = T("who has 10.20.204.1?", 24, BLUE).move_to([(me.get_right()[0] + ns.get_left()[0]) / 2, r.get_top()[1] + 0.1, 0])
        ar = [arrow(me, x, BLUE, how="right") for x in ns]
        back = arrow(ns[1], me, YELLOW, how="right")
        ans = T("me: 02:00:00:00:a3:43", 24, YELLOW).move_to([0, -1.85, 0])
        ip = T("IP address: known", 18, DIM).next_to(ns[1], RIGHT, buff=0.2)
        if ip.get_right()[0] > 6.9:
            ip.next_to(ns, DOWN, buff=0.2)
        mac = T("MAC address: ?", 24, RED).move_to([me.get_x(), me.get_bottom()[1] - 0.4, 0])
        self.add(t)
        self.L(0, FadeIn(me))
        self.L(1, FadeIn(ns[1]))
        self.L(2, FadeIn(ip))
        self.L(3, FadeIn(mac))
        self.L(4)
        self.L(5, [FadeIn(ns[0]), FadeIn(ns[2])])
        self.L(6, [GrowArrow(x) for x in ar] + [FadeIn(q)])
        self.L(7, [FadeOut(x) for x in ar], GrowArrow(back))
        self.L(8, FadeIn(ans), FadeOut(mac))
        self.L(9)


class Neighbors(Sec):
    SID = "neighbors"

    def body(self):
        t = title("The table of neighbors")
        l = block("ip neigh show dev eth0 | python3 mask.py")[:6]
        p = fit(tm(l, 25, SHORT))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, FadeIn(p), show(p, 1, 6))
        self.L(3, Create(h := hl(p.lines[3], GREEN)))
        self.L(4)
        self.L(5, Transform(h, VGroup(hl(VGroup(*p.lines[1:3])), hl(p.lines[5]))))
        self.L(6)
        self.L(7, Transform(h, hl(p.lines[4], RED)))
        self.L(8)
        self.L(9)
        self.L(10)
        self.L(11)


class Envelope(Sec):
    SID = "envelope"

    def body(self):
        t = title("Same letter, new envelope")
        hops = row(box("you", 2.2, 0.85, BLUE, size=22), box("gateway", 2.2, 0.85, YELLOW, size=22),
                   box("server", 2.2, 0.85, GREEN, size=22), buff=3.6)
        env = Rectangle(width=4.4, height=1.7, color=YELLOW, stroke_width=4)
        n = row(chip("envelope: hardware address", YELLOW, 23), chip("letter: IP address", BLUE, 23), buff=0.7)
        fit(stack(hops, env, n, buff=0.6))
        a1, a2 = arrow(hops[0], hops[1], how="right"), arrow(hops[1], hops[2], how="right")
        x1, x2 = a1.get_x(), a2.get_x()
        env.set_x(x1)
        let = box("letter to: server", 3.4, 0.7, BLUE, size=21).move_to(env).shift(DOWN * 0.25)
        e1 = T("next: gateway", 20, YELLOW).move_to([x1, env.get_top()[1] - 0.28, 0])
        env2 = env.copy().set_x(x2).set_stroke(GREEN)
        e2 = T("next: server", 20, GREEN).move_to([x2, env.get_top()[1] - 0.28, 0])
        self.add(t)
        self.L(0, FadeIn(hops))
        self.L(1, FadeIn(let))
        self.L(2, Create(env), GrowArrow(a1))
        self.L(3, FadeIn(e1))
        self.L(4, [FadeOut(env), FadeOut(e1)], let.animate.set_x(x2), [Create(env2), FadeIn(e2), GrowArrow(a2)])
        self.L(5)
        self.L(6, Indicate(let, color=BLUE))
        self.L(7, up(n[0]))
        self.L(8, up(n[1]))


class Size(Sec):
    SID = "size"

    def body(self):
        t = title("How big can a packet be?")
        m = chip("MTU: 1500 bytes on Ethernet", YELLOW, 26)
        a = tm(block("ping -c1 -W2 -M do -s 1472 1.1.1.1")[:3], 21, SHORT)
        b = tm(block("ping -c1 -W2 -M do -s 1473 1.1.1.1")[:3], 21, SHORT)
        n = T("1472 bytes of data, plus 28 bytes of headers", 19, DIM)
        fit(stack(m, a, n, b, buff=0.32))
        hide(a)
        hide(b)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, up(m))
        self.L(3)
        self.L(4, FadeIn(a))
        self.L(5, show(a, 1), FadeIn(n))
        self.L(6, show(a, 2), Create(hl(a.lines[2], GREEN)))
        self.L(7, FadeIn(b), show(b, 1))
        self.L(8, show(b, 2), Create(hl(b.lines[2], RED)))
        self.L(9)
        self.L(10)


class Cut(Sec):
    SID = "cut"

    def body(self):
        t = title("Cutting a packet into pieces")
        big = box("4000 bytes", 10.0, 0.9, BLUE, size=26)
        ps = row(*[box(s, w, 0.9, BLUE, size=22) for s, w in (("piece 1: 1480", 3.7), ("piece 2: 1480", 3.7), ("piece 3: 1040", 2.6))], buff=0.45)
        m = T("data bytes per piece, from our model (MTU 1500)", 19, DIM)
        n = chip("one piece lost: everything lost", RED, 25)
        fit(stack(big, ps, m, n, buff=0.6))
        x = Line(ps[1].get_corner(UP + LEFT), ps[1].get_corner(DOWN + RIGHT), color=RED, stroke_width=6)
        self.add(t)
        self.L(0, FadeIn(big))
        self.L(1)
        self.L(2, FadeIn(ps), FadeIn(m))
        self.L(3)
        self.L(4)
        self.L(5, Create(x))
        self.L(6, up(n))
        self.L(7)
        self.L(8)


def road():
    """you - router - tunnel - server, with the tunnel drawn as the narrow road."""
    you = box("you", 2.0, 1.0, BLUE, size=23)
    rt = box("router", 2.2, 1.0, YELLOW, size=23)
    tun = Rectangle(width=3.0, height=0.55, color=RED, fill_color=RED, fill_opacity=0.2, stroke_width=3)
    sv = box("server", 2.0, 1.0, GREEN, size=23)
    g = row(you, Line(LEFT * 1.3, RIGHT * 1.3, color=DIM, stroke_width=14), rt, tun, sv, buff=0.15)
    g.move_to([0, 0.75, 0])
    l1 = T("1500", 24, FG).next_to(g[1], DOWN, buff=0.25)
    l2 = T("tunnel: 1400", 24, RED).next_to(tun, DOWN, buff=0.35)
    return g, l1, l2


class Narrow(Sec):
    SID = "narrow"

    def body(self):
        t = title("A narrow road on the way")
        g, l1, l2 = road()
        pk = box("1500", 1.5, 0.6, BLUE, size=20).move_to([g[1].get_x(), 1.75, 0])
        no = T("doesn't fit", 24, RED).move_to([g[2].get_x(), -1.5, 0])
        self.add(t)
        self.L(0)
        self.L(1, [FadeIn(g[0]), FadeIn(g[1]), FadeIn(l1)])
        self.L(2, [FadeIn(g[2]), FadeIn(g[4])])
        self.L(3, FadeIn(g[3]))
        self.L(4, FadeIn(l2))
        self.L(5, FadeIn(pk), pk.animate.set_x(g[2].get_x()))
        self.L(6, FadeIn(no))
        self.L(7, FadeOut(pk, shift=DOWN * 0.4))


class Message(Sec):
    SID = "message"

    def body(self):
        t = title("Sorry, too big")
        g, l1, l2 = road()
        m = box("too big: 1400", 2.8, 0.6, YELLOW, size=20).move_to([g[2].get_x(), 1.75, 0])
        note = T("limit: 1400", 22, YELLOW).next_to(g[0], DOWN, buff=0.25)
        pk = box("1400", 1.4, 0.5, BLUE, size=20).move_to([g[1].get_x(), 1.75, 0])
        n = chip("path MTU discovery", GREEN, 27).move_to([0, -1.7, 0])
        self.add(t, g, l1, l2)
        self.L(0)
        self.L(1, FadeIn(m), m.animate.set_x(g[0].get_x()))
        self.L(2)
        self.L(3, [FadeOut(m), FadeIn(note)], FadeIn(pk))
        self.L(4, pk.animate(run_time=1.3).set_x(g[4].get_x()))
        self.L(5)
        self.L(6, up(n))
        self.L(7)


class BlackHole(Sec):
    SID = "blackhole"

    def body(self):
        t = title("The black hole")
        g, l1, l2 = road()
        fw = Rectangle(width=0.35, height=1.7, color=RED, fill_color=RED, fill_opacity=0.6, stroke_width=2).move_to([g[1].get_x(), 0.75, 0])
        fl = T("firewall: no ICMP", 22, RED).next_to(fw, UP, buff=0.15)
        l1.next_to(fw, DOWN, buff=0.2)
        y = -1.1
        rx = g[2].get_x()

        def pkt():
            return box("1500", 1.4, 0.55, BLUE, size=20).move_to([g[0].get_x(), y, 0])
        p1, p2, p3 = pkt(), pkt(), pkt()
        m = box("too big", 1.6, 0.55, YELLOW, size=20).move_to([rx, y, 0])
        n = chip("no error, no answer, just silence", RED, 25).move_to([0, -2.05, 0])
        self.add(t, g, l1, l2)
        self.L(0)
        self.L(1)
        self.L(2, [FadeIn(fw), FadeIn(fl)])
        self.L(3)
        self.L(4, FadeIn(p1, run_time=0.5), p1.animate.set_x(rx), FadeOut(p1, run_time=0.6))
        self.L(5, FadeIn(m))
        self.L(6, m.animate(run_time=0.8).set_x(fw.get_x() + 1.0), FadeOut(m, run_time=0.6))
        self.L(7, up(n))
        self.L(8, FadeIn(p2, run_time=0.5), p2.animate.set_x(rx), FadeOut(p2, run_time=0.6))
        self.L(9, FadeIn(p3, run_time=0.4))
        self.L(10, p3.animate(run_time=0.8).set_x(rx), FadeOut(p3, run_time=0.5))
        self.L(11)


class Symptom(Sec):
    SID = "symptom"

    def body(self):
        t = title("Small works, big hangs")
        g = stack(box("open the connection: small", 8.5, 0.75, GREEN, size=24), box("a short question: small", 8.5, 0.75, GREEN, size=24),
                  box("the first big answer: gone", 8.5, 0.75, RED, size=24), buff=0.22)
        f = row(chip("let ICMP through", GREEN, 24), chip("smaller packets at the tunnel", YELLOW, 24), buff=0.6)
        fit(stack(g, f, buff=0.8))
        self.add(t)
        self.L(0)
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3, up(g[2]))
        self.L(4, Create(hl(g[2], YELLOW)))
        self.L(5, up(f[0]))
        self.L(6, up(f[1]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.75, c, size=24) for s, c in (
            ("every machine only decides the next step", BLUE),
            ("the most specific route wins", BLUE),
            ("ARP finds the neighbor; the envelope changes", YELLOW),
            ("a packet has a maximum size: the MTU", PURPLE),
            ("never block all of ICMP", RED))], buff=0.2)
        n = T("Next: net 07, one sender and many receivers", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7, up(n))
        self.L(8)
