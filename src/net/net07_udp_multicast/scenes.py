"""net07 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, kernel 6.8, GCC 13.3, as a normal user, over lo).
Long command lines are shortened on screen and the panel head says so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, everything on lo)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()
CMDS = [l[2:] for l in OUT if l.startswith("$ ")]
SRC = Path("demo/mcast.c").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(k):
    """Output lines of the k-th command in demo/out.txt."""
    i = OUT.index("$ " + CMDS[k])
    res = []
    for l in OUT[i + 1:]:
        if l == "" or l.startswith("$ "):
            break
        res.append(l.replace("\t", "    "))
    return res


def panel(k, shown=None, size=18, note=""):
    """Terminal panel for command k; `shown` replaces a long command line on screen."""
    head = ENV + ("  (command shortened)" if shown else "") + note
    return term(["$ " + (shown or CMDS[k])] + run(k), size, head=head)


def c_(lines, size=17, head=None):
    return code(lines, size, head=head, language="c")


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def bullet_list(items, color=BLUE, size=22):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=0.2, aligned_edge=LEFT)


def host(name, color=BLUE, w=1.6):
    return box(name, w, 0.7, color, size=20)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  07", 20, BLUE, weight="BOLD")
        big = T("UDP broadcast and multicast", 54, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("net06: IP, routing and the MTU", DIM, 20).next_to(bar, DOWN, buff=0.4)
        t1 = chip("one sender, many receivers", BLUE, 22).next_to(prev, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("broadcast", "group addresses", "IP_ADD_MEMBERSHIP", "TTL and loopback", "IGMP")]).arrange(RIGHT, buff=0.2)
        t2.next_to(t1, DOWN, buff=0.2)
        t3 = chip("demo: 1 sender + 2 receivers, only over lo: nothing leaves the machine", PURPLE, 20).next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  Linux 6.8  ·  normal user  ·  all output is real", 20, GREEN).next_to(t3, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(t1, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.25, run_time=1.5))
        self.L(3, FadeIn(t3, shift=UP * 0.2))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- one to many
def fan(label, n_hit, color):
    s = host("sender", GREEN, 1.8)
    rs = VGroup(*[host(f"host {k + 1}", color if k < n_hit else DIM, 1.5) for k in range(4)]).arrange(DOWN, buff=0.15)
    g = VGroup(s, rs).arrange(RIGHT, buff=1.0)
    lab = T(label, 22, color, weight="BOLD").next_to(g, UP, buff=0.2)
    return VGroup(lab, g)


class OneToMany(Sec):
    SID = "one_to_many"

    def body(self):
        t = title("One sender, many receivers")
        uni, bc, mc = fan("unicast: one copy each", 4, BLUE), fan("broadcast: everyone on the link", 4, YELLOW), fan("multicast: only group members", 2, PURPLE)
        row = VGroup(uni, bc, mc).arrange(RIGHT, buff=0.6)
        udp = chip("UDP only: TCP has exactly two endpoints", RED, 21)
        fit(VGroup(row, udp).arrange(DOWN, buff=0.5))

        def arrows(f, n, many):
            s, rs = f[1][0], f[1][1]
            return [arrow(s, rs[k], how="right", color=f[0].color) for k in range(n)]
        au, ab, am = arrows(uni, 4, True), arrows(bc, 4, False), arrows(mc, 2, False)
        self.add(t)
        self.L(0, FadeIn(uni[1][0]), FadeIn(bc[1][0]), FadeIn(mc[1][0]))
        self.L(1, FadeIn(uni[0]), FadeIn(uni[1][1]), LaggedStart(*[GrowArrow(a) for a in au], lag_ratio=0.4, run_time=1.6))
        self.L(2, FadeIn(bc[0]), FadeIn(bc[1][1]), [GrowArrow(a) for a in ab])
        self.L(3, FadeIn(mc[0]), FadeIn(mc[1][1]), [GrowArrow(a) for a in am])
        self.L(4, FadeIn(udp, shift=UP * 0.2))
        self.L(5, Indicate(bc[0], color=YELLOW))


class Broadcast(Sec):
    SID = "broadcast"

    def body(self):
        t = title("IPv4 broadcast")
        items = bullet_list(["255.255.255.255: limited broadcast, every host on this link",
                             "directed broadcast: the last address of a subnet, e.g. 192.168.1.255/24",
                             "Ethernet ff:ff:ff:ff:ff:ff: every card passes it up, wanted or not",
                             "routers do not forward it; DHCP uses it (no address yet)",
                             "RFC 4291: \"There are no broadcast addresses in IPv6\""], YELLOW, 21)
        items[4][0].set_stroke(RED)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class BcastDemo(Sec):
    SID = "bcast_demo"

    def body(self):
        t = title("Broadcast on lo: SO_BROADCAST")
        rt = panel(13, size=18)
        bc = panel(14, "./mcast brecv A 5009 & ./mcast brecv B 5009 & ... ./mcast bsend 127.255.255.255 5009 0|1", 18)
        uc = panel(15, "./mcast brecv A 5010 & ./mcast brecv B 5010 & ... ./mcast bsend 127.0.0.1 5010 0", 18)
        man = chip("ip(7): broadcasts only with SO_BROADCAST set; not privileged, a safety catch", BLUE, 19)
        fit(VGroup(rt, bc, man).arrange(DOWN, buff=0.25))
        uc.scale(bc.lines[0].height / uc.lines[0].height)
        uc.move_to(bc).align_to(bc, UP)
        reveal(bc, 1)
        self.add(t)
        self.L(0, FadeIn(rt), Create(b := hl(rt.lines[3], YELLOW)))
        self.L(1, FadeOut(b), FadeIn(bc))
        self.L(2, show(bc, 1, 2), Create(b2 := hl(bc.lines[1], RED)))
        self.L(3, FadeIn(man, shift=UP * 0.2))
        self.L(4, FadeOut(man), show(bc, 2, len(bc.lines)), Transform(b2, hl(VGroup(*bc.lines[3:5]), GREEN)))
        self.L(5, [FadeOut(bc), FadeOut(b2), FadeIn(uc)])


class Addresses(Sec):
    SID = "addresses"

    def body(self):
        t = title("Multicast addresses: 224.0.0.0/4")
        bits = VGroup(*[box(b, 0.55, 0.6, PURPLE, size=20) for b in "1110"]).arrange(RIGHT, buff=0.03)
        rest = box("28 bits: the group", 4.0, 0.6, BLUE, size=20)
        row = VGroup(bits, rest).arrange(RIGHT, buff=0.03)
        rfc = T("RFC 5771 blocks", 22, FG, weight="BOLD")
        b1 = chip("224.0.0.0/24  local network control, never forwarded off link", YELLOW, 20)
        b1s = T("224.0.0.1 all systems  ·  224.0.0.22 IGMPv3 reports  ·  224.0.0.251 mDNS", 18, DIM)
        b2 = chip("232.0.0.0/8  source-specific multicast (one chosen sender)", BLUE, 20)
        b3 = chip("239.0.0.0/8  administratively scoped, local use: our 239.1.2.3", GREEN, 20)
        src = chip("a group is only a destination; the source is the sender's unicast address", PURPLE, 20)
        fit(VGroup(row, rfc, b1, b1s, b2, b3, src).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(row))
        self.L(1, FadeIn(rfc))
        self.L(2, FadeIn(b1, shift=UP * 0.2), FadeIn(b1s))
        self.L(3, FadeIn(b2, shift=UP * 0.2))
        self.L(4, FadeIn(b3, shift=UP * 0.2))
        self.L(5, FadeIn(src, shift=UP * 0.2))


class Mac(Sec):
    SID = "mac"

    def body(self):
        t = title("Group address to Ethernet MAC (RFC 1112)")
        ip = VGroup(*[box(s, 1.3, 0.7, BLUE, size=22) for s in ("239", "1", "2", "3")]).arrange(RIGHT, buff=0.05)
        ipl = T("239.1.2.3: low 23 bits = 01 02 03", 20, DIM).next_to(ip, DOWN, buff=0.15)
        mac = VGroup(*[box(s, 1.0, 0.7, PURPLE if k < 3 else GREEN, size=22) for k, s in enumerate(("01", "00", "5e", "01", "02", "03"))]).arrange(RIGHT, buff=0.05)
        macl = T("01:00:5e prefix + the low 23 bits of the group", 20, DIM).next_to(mac, DOWN, buff=0.15)
        g = VGroup(VGroup(ip, ipl), VGroup(mac, macl)).arrange(DOWN, buff=0.9)
        share = chip("28 group bits, 23 fit: 32 groups share each MAC address", RED, 21)
        filt = chip("the card filters by MAC; the kernel drops groups nobody joined", GREEN, 21)
        fit(VGroup(g, share, filt).arrange(DOWN, buff=0.4))
        arrs = [arrow(ip[k], mac[k + 2], how="down", color=YELLOW) for k in (1, 2, 3)]
        self.add(t)
        self.L(0, FadeIn(ip), FadeIn(ipl))
        self.L(1, FadeIn(mac[:3]), FadeIn(macl))
        self.L(2, LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.3, run_time=1.2), FadeIn(mac[3:]))
        self.L(3, FadeIn(share, shift=UP * 0.2))
        self.L(4, FadeIn(filt, shift=UP * 0.2))


# ---------------------------------------------------------------- code
class Receiver(Sec):
    SID = "receiver"

    def body(self):
        t = title("The receiver")
        c = c_(SRC[66:87], 17, head="demo/mcast.c (excerpt)")
        fit(c)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[1:6]), BLUE)))
        self.L(2, Transform(b, hl(VGroup(*c.lines[6:10]), BLUE)))
        self.L(3, Transform(b, hl(VGroup(*c.lines[11:14]), PURPLE)))
        self.L(4, Transform(b, hl(VGroup(*c.lines[14:16]), GREEN)))
        self.L(5, Transform(b, hl(c.lines[19], YELLOW)))


class Sender(Sec):
    SID = "sender"

    def body(self):
        t = title("The sender: no join needed")
        c = c_(SRC[88:106], 17, head="demo/mcast.c (excerpt)")
        ttl = chip("IP_MULTICAST_TTL: not set, the default is kept", DIM, 19)
        fit(VGroup(c, ttl).arrange(DOWN, buff=0.25))
        warn = chip("no IP_MULTICAST_IF: the routing table picks the interface", RED, 19).move_to(ttl)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b := hl(VGroup(*c.lines[2:5]), PURPLE)))
        self.L(2, Transform(b, hl(VGroup(*c.lines[5:7]), YELLOW)))
        self.L(3, FadeIn(ttl, shift=UP * 0.2))
        self.L(4, Transform(b, hl(VGroup(*c.lines[7:15]), GREEN)))
        self.L(5, [FadeOut(ttl), FadeIn(warn)], Transform(b, hl(VGroup(*c.lines[2:5]), RED)))


class Defaults(Sec):
    SID = "defaults"

    def body(self):
        t = title("What a fresh socket starts with")
        tm = panel(3, size=22)
        reveal(tm, 1)
        man = chip("ip(7): TTL 1 = multicast packets don't leave the local network", BLUE, 20)
        scope = VGroup(chip("TTL 1: this link", GREEN, 20), chip("each router: TTL - 1", YELLOW, 20),
                       chip("larger: crosses multicast routers", PURPLE, 20)).arrange(RIGHT, buff=0.25)
        loop = chip("LOOP 1: your own host hears what you send", BLUE, 20)
        allc = chip("ALL 1: remember this one", RED, 20)
        fit(VGroup(tm, man, scope, loop, allc).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 2), FadeIn(man, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in scope], lag_ratio=0.3, run_time=1.2))
        self.L(3, show(tm, 2, 3), FadeIn(loop, shift=UP * 0.2))
        self.L(4, show(tm, 3, 4), FadeIn(allc, shift=UP * 0.2))


class Demo1(Sec):
    SID = "demo1"

    def body(self):
        t = title("One sender, two receivers")
        s = host("sender", GREEN, 1.8)
        g = box("239.1.2.3:5007", 3.0, 0.7, PURPLE, size=20)
        a, b = host("A"), host("B")
        rs = VGroup(a, b).arrange(DOWN, buff=0.3)
        dia = VGroup(s, g, rs).arrange(RIGHT, buff=1.0)
        tm = panel(4, "./mcast recv A 239.1.2.3 5007 & ./mcast recv B ... & sleep 0.3; ./mcast send 239.1.2.3 5007 3; wait", 17)
        fit(VGroup(dia, tm).arrange(DOWN, buff=0.35))
        reveal(tm, 1)
        a1, a2, a3 = arrow(s, g, how="right"), arrow(g, a, how="right", color=PURPLE), arrow(g, b, how="right", color=PURPLE)
        il = chip("background processes: lines may interleave in any order", DIM, 18).move_to(dia)
        self.add(t)
        self.L(0, FadeIn(dia[0]), FadeIn(g))
        self.L(1, FadeIn(rs), GrowArrow(a2), GrowArrow(a3), FadeIn(tm))
        self.L(2, GrowArrow(a1), show(tm, 1, 2))
        self.L(3, show(tm, 2, 8), Create(x := hl(VGroup(*tm.lines[2:8]), GREEN)))
        self.L(4, show(tm, 8, 10), Transform(x, hl(VGroup(*tm.lines[8:10]), GREEN)))
        self.L(5, FadeOut(x), FadeOut(VGroup(dia, a1, a2, a3)), FadeIn(il))


class KernelState(Sec):
    SID = "kernel_state"

    def body(self):
        t = title("What the kernel records")
        m = panel(5, "./mcast recv A ... & ./mcast recv B ... & sleep 0.3; ip maddr show dev lo; wait", 18)
        ig = panel(6, "./mcast recv A ... & sleep 0.3; awk '...lo...' /proc/net/igmp; wait", 18)
        sy = panel(7, "sysctl net.ipv4.igmp_max_memberships ...", 18)
        mn = panel(8, size=18)
        hexn = chip("030201EF = bytes reversed: 239.1.2.3", YELLOW, 19)
        fit(VGroup(m, ig, hexn).arrange(DOWN, buff=0.25))
        low = VGroup(sy, mn).arrange(DOWN, buff=0.3)
        fit(low)
        self.add(t)
        self.L(0, FadeIn(m))
        self.L(1, Create(b := hl(m.lines[2], GREEN)))
        self.L(2, Transform(b, hl(m.lines[3], BLUE)))
        self.L(3, FadeIn(ig), Transform(b, hl(ig.lines[2], YELLOW)), FadeIn(hexn))
        self.L(4, [FadeOut(m), FadeOut(ig), FadeOut(b), FadeOut(hexn)], FadeIn(sy), FadeIn(mn))
        self.L(5, Create(hl(mn.lines[1], RED)))


class Igmp(Sec):
    SID = "igmp"

    def body(self):
        t = title("IGMP: telling the network who listens")
        router = box("router", 2.2, 0.8, BLUE, size=22)
        sw = box("switch", 2.2, 0.8, YELLOW, size=22, sub="IGMP snooping")
        hs = VGroup(host("host 1", GREEN), host("host 2", DIM), host("host 3", GREEN)).arrange(RIGHT, buff=0.6)
        net = VGroup(router, sw, hs).arrange(DOWN, buff=0.8)
        rep = chip("join: membership report to 224.0.0.22 (IGMPv3)", GREEN, 19)
        qry = chip("router: general query to 224.0.0.1, hosts answer", BLUE, 19)
        lv = chip("last member leaves: the router stops forwarding", DIM, 19)
        snp = chip("snooping: the group goes only to ports with members", YELLOW, 19)
        cap = chip("capture needs root (not run here): tcpdump -i <dev> igmp", RED, 19)
        notes = VGroup(rep, qry, lv, snp, cap).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        fit(VGroup(net, notes).arrange(RIGHT, buff=0.6))
        a1 = arrow(router, sw, how="down")
        lines_ = [arrow(sw, h, how="down", color=DIM) for h in hs]
        self.add(t)
        self.L(0, FadeIn(router), GrowArrow(a1), FadeIn(sw), FadeIn(hs), *[GrowArrow(l) for l in lines_][:1])
        self.L(1, FadeIn(rep, shift=UP * 0.2), Indicate(hs[0], color=GREEN))
        self.L(2, FadeIn(qry, shift=UP * 0.2), Indicate(router, color=BLUE))
        self.L(3, FadeIn(lv, shift=UP * 0.2))
        self.L(4, FadeIn(snp, shift=UP * 0.2), *[GrowArrow(l) for l in lines_[1:]])
        self.L(5, FadeIn(cap, shift=UP * 0.2))


class Loop0(Sec):
    SID = "loop0"

    def body(self):
        t = title("IP_MULTICAST_LOOP = 0, on lo")
        tm = panel(9, "./mcast recv A 239.1.2.3 5007 & sleep 0.3; ./mcast send 239.1.2.3 5007 2 0; wait", 19)
        why = chip("likely: on lo, sending is receiving; the packet comes straight back in", YELLOW, 20)
        real = chip("on a real interface, loop 0 stops the local copy", BLUE, 20)
        lesson = chip("test on the interface you will really use", GREEN, 20)
        fit(VGroup(tm, why, real, lesson).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 2))
        self.L(1, show(tm, 2, 5), Create(b := hl(VGroup(*tm.lines[2:5]), RED)))
        self.L(2, FadeIn(why, shift=UP * 0.2))
        self.L(3, FadeIn(real, shift=UP * 0.2))
        self.L(4, FadeOut(b), FadeIn(lesson, shift=UP * 0.2))


class MulticastAll(Sec):
    SID = "multicast_all"

    def body(self):
        t = title("The IP_MULTICAST_ALL surprise")
        p1 = panel(10, "A joins 239.1.1.1, B joins 239.2.2.2, both bind 0.0.0.0:5008; send to 239.1.1.1", 17)
        p2 = panel(11, "same, with IP_MULTICAST_ALL = 0", 17)
        p3 = panel(12, "same, each bound to its group address", 17)
        fit(VGroup(p1, p2).arrange(DOWN, buff=0.3))
        p3.scale(p1.lines[0].height / p3.lines[0].height)
        p3.move_to(p2).align_to(p2, UP)
        man = chip("ip(7): wildcard-bound sockets receive all groups joined on the whole system", RED, 19)
        man.next_to(p1, DOWN, buff=0.3)
        reveal(p1, 1)
        self.add(t)
        self.L(0, FadeIn(p1))
        self.L(1, show(p1, 1, 2))
        self.L(2, show(p1, 2, 6), Create(b := hl(p1.lines[3], RED)))
        self.L(3, FadeIn(man, shift=UP * 0.2))
        self.L(4, [FadeOut(man), FadeIn(p2), Transform(b, hl(p2.lines[3], GREEN))])
        self.L(5, [FadeOut(p2), FadeIn(p3)], Transform(b, hl(p3.lines[3], GREEN)))


class Reliability(Sec):
    SID = "reliability"

    def body(self):
        t = title("It is still UDP")
        items = bullet_list(["no acknowledgements, retransmission, ordering or congestion control",
                             "a slow receiver cannot slow the sender: its buffer fills, it drops",
                             "protocols add sequence numbers + recovery (often over unicast)",
                             "market data: two identical feeds + a gap-recovery service",
                             "stay under the path MTU: a lost fragment loses it for everyone"], BLUE, 21)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Where(Sec):
    SID = "where"

    def body(self):
        t = title("Where you meet it")
        items = bullet_list(["mDNS (.local): 224.0.0.251 port 5353    SSDP / UPnP: 239.255.255.250 port 1900",
                             "routing protocols: OSPF 224.0.0.5, VRRP 224.0.0.18",
                             "IPv6 neighbour discovery: multicast instead of ARP broadcasts",
                             "routed multicast: IPTV, financial market data",
                             "not on the public internet; many clouds do not carry it by default"], BLUE, 20)
        items[4][0].set_stroke(RED)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Mistakes(Sec):
    SID = "mistakes"

    def body(self):
        t = title("Common mistakes")
        items = bullet_list(["1. no SO_REUSEADDR: the second receiver cannot bind",
                             "2. bound to 0.0.0.0: other groups leak in (IP_MULTICAST_ALL)",
                             "3. no IP_MULTICAST_IF on a multi-homed host: wrong interface",
                             "4. expecting the default TTL 1 to cross a router",
                             "5. no SO_BROADCAST: EACCES is not a permissions problem"], RED)
        fit(items)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = bullet_list(["broadcast: whole link, SO_BROADCAST, never routed, gone in IPv6",
                             "multicast: only members, 224.0.0.0/4; 239/8 for local use",
                             "receivers: IP_ADD_MEMBERSHIP; senders: IF, TTL, LOOP, sendto",
                             "Linux: wildcard sockets hear every joined group unless ALL = 0",
                             "IGMP tells routers and switches who listens; still plain UDP"], BLUE)
        nxt = chip("next: net08, socket options that matter", GREEN, 22)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
