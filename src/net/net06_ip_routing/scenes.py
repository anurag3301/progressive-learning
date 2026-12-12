"""net06 scenes. Terminal panels are cut from demo/out.txt, the real run of demo/run.sh on
a small VPS (public addresses and MACs masked by demo/mask.py, as the commands show).
Panels from demo/lpm.py are a model and say so. Tabs in `ip rule` are shown as spaces."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, Cross, DashedLine, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Rectangle, Succession, Transform, VGroup,
    Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8; addresses masked)"
MODEL = "python3 lpm.py  (a hand-written model, not the kernel)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def block(cmd):
    """'$ cmd' and its output from demo/out.txt, up to the blank line (tabs -> spaces)."""
    k = OUT.index("$ " + cmd)
    lines = []
    for l in OUT[k:]:
        if not l:
            break
        lines.append(l.expandtabs(4).rstrip())
    return lines


def model(start, n):
    """n lines of lpm.py output, starting at the first line that starts with `start`."""
    k = OUT.index("$ python3 lpm.py")
    body = OUT[k + 1:]
    i = next(j for j, l in enumerate(body) if l.startswith(start))
    return body[i:i + n]


def tm(lines, size=18, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def reveal(p, upto=0):
    for ln in p.lines[upto:]:
        ln.set_opacity(0)


def show(p, a, b):
    return VGroup(*p.lines[a:b]).animate.set_opacity(1)


def bullets(items, color=BLUE, size=22):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=0.2, aligned_edge=LEFT)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  06", 20, BLUE, weight="BOLD")
        big = T("IP, routing and the MTU", 58, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("net03: UDP, DNS and Wireshark", DIM, 20).next_to(bar, DOWN, buff=0.4)
        qs = VGroup(*[chip(s, YELLOW, 20) for s in ("where does it go?", "whose MAC?", "how big may it be?")]).arrange(RIGHT, buff=0.25)
        qs.next_to(prev, DOWN, buff=0.3)
        topics = VGroup(*[chip(s, PURPLE, 20) for s in ("prefixes + routes", "ARP + neighbours", "MTU, fragments, PMTUD")]).arrange(RIGHT, buff=0.25)
        topics.next_to(qs, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  normal user  ·  public addresses masked", 20, GREEN).next_to(topics, DOWN, buff=0.3)
        mdl = T("no root: a small Python model where root would be needed, labelled", 18, DIM).next_to(env, DOWN, buff=0.15)
        fit(VGroup(card, bar, prev, qs, topics, env, mdl), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in qs], lag_ratio=0.3, run_time=1.5))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.3, run_time=1.5))
        self.L(3, FadeIn(env, shift=UP * 0.2))
        self.L(4, FadeIn(mdl, shift=UP * 0.2))


# ---------------------------------------------------------------- addresses
def bits_row(addr, prefix):
    octs = [int(x) for x in addr.split(".")]
    bits = "".join(f"{o:08b}" for o in octs)
    cells = VGroup()
    for k, b in enumerate(bits):
        r = Rectangle(width=0.34, height=0.48, stroke_width=1.5, stroke_color=DIM, fill_color=PANEL, fill_opacity=1)
        cells.add(VGroup(r, T(b, 18, FG, mono=True).move_to(r)))
    groups = VGroup(*[VGroup(*cells[8 * i:8 * i + 8]).arrange(RIGHT, buff=0) for i in range(4)]).arrange(RIGHT, buff=0.15)
    labs = VGroup(*[T(str(o), 22, YELLOW, mono=True).next_to(groups[i], UP, buff=0.15) for i, o in enumerate(octs)])
    return cells, groups, labs


class Addresses(Sec):
    SID = "addresses"

    def body(self):
        t = title("An IPv4 address and its prefix")
        cells, groups, labs = bits_row("192.0.2.77", 24)
        dotted = T("192.0.2.77/24", 30, FG, mono=True)
        top = VGroup(dotted, VGroup(labs, groups)).arrange(DOWN, buff=0.3)
        net_b = hl(VGroup(*cells[:24]), BLUE, buff=0.05)
        host_b = hl(VGroup(*cells[24:]), GREEN, buff=0.05)
        sizes = VGroup(chip("/24: 8 host bits = 256 addresses", BLUE, 20), chip("/23: 9 host bits = 512", BLUE, 20)).arrange(RIGHT, buff=0.3)
        ends = VGroup(chip("/32: exactly one host", PURPLE, 20), chip("/0: every address", PURPLE, 20)).arrange(RIGHT, buff=0.3)
        cidr = chip("CIDR, RFC 4632 (replaced classes A, B, C)", DIM, 20)
        res = VGroup(*[chip(s, YELLOW, 18) for s in ("127.0.0.0/8 loopback", "10.0.0.0/8 private", "192.0.2.0/24 documentation")]).arrange(RIGHT, buff=0.25)
        fit(VGroup(top, sizes, ends, cidr, res).arrange(DOWN, buff=0.3))
        nl = T("network: 24 bits", 18, BLUE).next_to(net_b, DOWN, buff=0.1)
        hl_ = T("host", 18, GREEN).next_to(host_b, DOWN, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(dotted), FadeIn(labs), FadeIn(groups))
        self.L(1, Create(net_b), Create(host_b), FadeIn(nl), FadeIn(hl_))
        self.L(2, FadeIn(sizes, shift=UP * 0.2))
        self.L(3, FadeIn(ends, shift=UP * 0.2))
        self.L(4, FadeIn(cidr, shift=UP * 0.2))
        self.L(5, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in res], lag_ratio=0.3, run_time=1.5))


class IpAddr(Sec):
    SID = "ip_addr"

    def body(self):
        t = title("The VPS's addresses")
        p = tm(block("ip -br addr | python3 mask.py"), 20)
        note = chip("mask.py: first two bytes -> 10.20, prefix length kept", YELLOW, 20)
        share = chip("a /23: 512 addresses, shared with other customers", BLUE, 20)
        fit(VGroup(p, note, share).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(b := hl(p.lines[1], YELLOW)))
        self.L(2, Transform(b, hl(p.lines[2], YELLOW)), FadeIn(note, shift=UP * 0.2))
        self.L(3, Indicate(p.lines[2], color=PURPLE))
        self.L(4, FadeOut(b), FadeIn(share, shift=UP * 0.2))


class Routes(Sec):
    SID = "routes"

    def body(self):
        t = title("The routing table")
        p = tm(block("ip route | python3 mask.py"), 19)
        r = tm(block("ip rule"), 19)
        fit(VGroup(p, r).arrange(DOWN, buff=0.4))
        r.set_opacity(0)
        rule = chip("on my link? send directly. otherwise: the gateway", GREEN, 21)
        rule.next_to(p, DOWN, buff=0.4)
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(b := hl(p.lines[1], BLUE)))
        self.L(2, Transform(b, hl(p.lines[2], GREEN)))
        self.L(3, Indicate(p.lines[2], color=YELLOW))
        self.L(4, FadeOut(b), FadeIn(rule, shift=UP * 0.2))
        self.L(5, FadeOut(rule), r.animate.set_opacity(1))


# ---------------------------------------------------------------- longest prefix match
ROUTES = ["0.0.0.0/0       via 203.0.113.1   dev eth0   # default",
          "203.0.113.0/24  directly connected dev eth0   # our LAN",
          "10.0.0.0/8      via 203.0.113.254 dev eth0   # corporate",
          "10.8.0.0/16     directly connected dev wg0    # VPN",
          "10.8.3.7/32     via 10.8.0.1      dev wg0    # one host"]


class Lpm(Sec):
    SID = "lpm"

    def body(self):
        t = title("Longest prefix match", "the most specific route wins")
        rt = code(ROUTES, 18, language="text", head="demo/lpm.py: the model's ROUTES (condensed)")
        a = tm(model("route get 10.8.3.7", 6), 18, head=MODEL)
        b = tm(model("route get 10.8.9.9", 5), 18, head=MODEL)
        fit(rt, top=2.3)
        for x in (a, b):
            fit(x, top=rt.get_bottom()[1] - 0.25)
        reveal(a)
        trie = chip("Linux: routes in a compressed trie, not a list", DIM, 20).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(rt))
        self.L(2, FadeIn(a), show(a, 0, 5))
        self.L(3, show(a, 5, 7), Create(x := hl(a.lines[4], GREEN)))
        self.L(4, [FadeOut(a), FadeOut(x)], FadeIn(b), Create(y := hl(b.lines[3], GREEN)))
        self.L(5, [FadeOut(b), FadeOut(y)], FadeIn(trie, shift=UP * 0.2))


class LpmMore(Sec):
    SID = "lpm_more"

    def body(self):
        t = title("Next hop: the gateway or the host itself")
        a = tm(model("route get 10.1.2.3", 4) + model("route get 203.0.113.50", 4) + model("route get 8.8.8.8", 3), 18, head=MODEL)
        fit(a)
        reveal(a)
        same = chip("the destination IP never changes; only the next hop does", GREEN, 21)
        same.move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, [FadeIn(a), show(a, 0, 1)])
        self.L(1, show(a, 1, 4), Create(x := hl(a.lines[3], BLUE)))
        self.L(2, show(a, 4, 12), Transform(x, hl(VGroup(a.lines[9], a.lines[10]), BLUE)))
        self.L(3, Transform(x, hl(VGroup(a.lines[3], a.lines[7], a.lines[10]), YELLOW)))
        self.L(4, FadeOut(x), FadeIn(same, shift=UP * 0.2))


class RouteGet(Sec):
    SID = "route_get"

    def body(self):
        t = title("ip route get: ask the kernel")
        a = tm(block("ip route get 1.1.1.1 | python3 mask.py") + block("ip route get 192.0.2.1 | python3 mask.py"), 19)
        b = tm(block("ip route get 127.0.0.2") + block("ip route show table local dev lo"), 19)
        fit(a)
        fit(b)
        reveal(a)
        first = chip("rule 0: the local table is consulted first", GREEN, 21).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 1))
        self.L(1, show(a, 1, 3), Create(x := hl(a.lines[1], BLUE)))
        self.L(2, show(a, 3, 6), Transform(x, hl(a.lines[4], BLUE)))
        self.L(3, [FadeOut(a), FadeOut(x)], FadeIn(b), Create(y := hl(b.lines[1], GREEN)))
        self.L(4, Transform(y, hl(VGroup(*b.lines[4:7]), YELLOW)))
        self.L(5, FadeIn(first, shift=UP * 0.2))


# ---------------------------------------------------------------- ARP
class Arp(Sec):
    SID = "arp"

    def body(self):
        t = title("ARP: from an IP address to a MAC")
        me = box("this VPS", 2.6, 0.8, BLUE, size=20, sub="10.20.205.48")
        gw = box("gateway", 2.6, 0.8, GREEN, size=20, sub="10.20.204.1")
        row = VGroup(me, gw).arrange(RIGHT, buff=5.0)
        q = T("broadcast: who has 10.20.204.1? tell 10.20.205.48", 18, YELLOW)
        a_ = T("reply: 10.20.204.1 is at 02:00:00:00:a3:43", 18, GREEN)
        p = tm(block("ip neigh show dev eth0 | python3 mask.py"), 18)
        g = VGroup(row, p).arrange(DOWN, buff=1.2)
        fit(g)
        ar1 = arrow(me, gw, color=YELLOW).shift(UP * 0.15)
        ar2 = arrow(gw, me, color=GREEN).shift(DOWN * 0.15)
        q.next_to(row, UP, buff=0.1)
        a_.next_to(row, DOWN, buff=0.1)
        self.add(t)
        self.L(0, FadeIn(row))
        self.L(1, GrowArrow(ar1), FadeIn(q))
        self.L(2, GrowArrow(ar2), FadeIn(a_))
        self.L(3, FadeIn(p, shift=UP * 0.2))
        self.L(4, Create(x := hl(p.lines[3], GREEN)), 0.5, Transform(x, hl(VGroup(p.lines[1], p.lines[2], p.lines[5]), DIM)))
        self.L(5, Transform(x, hl(p.lines[4], RED)))


class NeighStates(Sec):
    SID = "neigh_states"

    def body(self):
        t = title("Neighbour states")
        p = tm(block("cat /proc/sys/net/ipv4/neigh/eth0/base_reachable_time_ms /proc/sys/net/ipv4/neigh/eth0/gc_stale_time"), 18)
        r = box("REACHABLE", 2.6, 0.75, GREEN, size=20, sub="confirmed recently")
        s = box("STALE", 2.6, 0.75, YELLOW, size=20, sub="known, unconfirmed")
        c = box("check", 2.6, 0.75, BLUE, size=20, sub="on the next send")
        f = box("FAILED", 2.6, 0.75, RED, size=20, sub="no answer")
        row = VGroup(r, s, c).arrange(RIGHT, buff=1.0)
        f.next_to(c, DOWN, buff=0.7)
        diag = VGroup(row, f)
        rnd = chip("arp(7): valid for a random time between 0.5x and 1.5x base_reachable_time", DIM, 18)
        nd = chip("IPv6: Neighbor Discovery over ICMPv6, not ARP", PURPLE, 20)
        fit(VGroup(p, diag, rnd, nd).arrange(DOWN, buff=0.35))
        a1, a2 = arrow(r, s), arrow(s, c)
        a3 = arrow(c, f, how="down")
        back = DashedLine(c.get_top() + UP * 0.05, r.get_top() + UP * 0.05, color=GREEN, path_arc=-0.6)
        self.add(t)
        self.L(0, FadeIn(r))
        self.L(1, FadeIn(p), FadeIn(rnd))
        self.L(2, LaggedStart(GrowArrow(a1), FadeIn(s), GrowArrow(a2), FadeIn(c), Create(back), FadeIn(f), GrowArrow(a3),
                              lag_ratio=0.5, run_time=5.0))
        self.L(3, Indicate(p.lines[2], color=YELLOW))
        self.L(4, FadeIn(nd, shift=UP * 0.2))


# ---------------------------------------------------------------- MTU
def layout(parts, total_w=11.0, total=1500):
    g = VGroup()
    for name, n, col in parts:
        w = max(0.9, total_w * n / total)
        r = Rectangle(width=w, height=0.6, stroke_color=col, stroke_width=2.5, fill_color=PANEL, fill_opacity=1)
        g.add(VGroup(r, T(f"{name} {n}", 18, col).move_to(r)))
    return g.arrange(RIGHT, buff=0)


class Mtu(Sec):
    SID = "mtu"

    def body(self):
        t = title("MTU: the largest packet a link carries")
        a = tm(block("ip -d link show eth0 | grep -o 'mtu [0-9]*\\|minmtu [0-9]*\\|maxmtu [0-9]*'"), 18)
        b = tm(block("ip link show lo | head -1"), 16)
        rfc = chip("RFC 791: every IPv4 module forwards 68 bytes unfragmented", DIM, 19)
        u = layout([("IPv4", 20, BLUE), ("UDP", 8, PURPLE), ("payload", 1472, GREEN)])
        tc = layout([("IPv4", 20, BLUE), ("TCP", 20, PURPLE), ("data (MSS)", 1460, GREEN)])
        ul = T("1500 = 20 + 8 + 1472", 18, DIM)
        tl = T("1500 = 20 + 20 + 1460", 18, DIM)
        bars = VGroup(VGroup(u, ul).arrange(DOWN, buff=0.1), VGroup(tc, tl).arrange(DOWN, buff=0.1)).arrange(DOWN, buff=0.25)
        top = VGroup(a, rfc).arrange(RIGHT, buff=0.4)
        fit(VGroup(top, b, bars).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(a), Create(x := hl(a.lines[1], GREEN)))
        self.L(2, Transform(x, hl(a.lines[2], YELLOW)), FadeIn(rfc))
        self.L(3, FadeOut(x), FadeIn(b))
        self.L(4, FadeIn(bars[0], shift=UP * 0.2))
        self.L(5, FadeIn(bars[1], shift=UP * 0.2))


class PingDf(Sec):
    SID = "ping_df"

    def body(self):
        t = title("ping -M do: don't fragment")
        a = tm(block("ping -c1 -W2 -M do -s 1472 1.1.1.1")[:3] + block("ping -c1 -W2 -M do -s 1473 1.1.1.1")[:3], 18,
               head=ENV + "  ·  statistics lines left out")
        b = tm(block("tracepath -n -m 2 1.1.1.1 | python3 mask.py"), 18)
        fit(a)
        fit(b)
        reveal(a)
        far = chip("this is our own link's limit; a smaller link further on answers differently", YELLOW, 19).move_to([0, -2.1, 0])
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 1))
        self.L(1, show(a, 1, 3), Create(x := hl(a.lines[2], GREEN)))
        self.L(2, show(a, 3, 6), Transform(x, hl(a.lines[5], RED)))
        self.L(3, FadeOut(x), FadeIn(far, shift=UP * 0.2))
        self.L(4, [FadeOut(a), FadeOut(far)], FadeIn(b), Create(y := hl(b.lines[1], GREEN)))
        self.L(5, Transform(y, hl(VGroup(b.lines[2], b.lines[3], b.lines[4]), BLUE)))


# ---------------------------------------------------------------- fragmentation
class Fragmentation(Sec):
    SID = "fragmentation"

    def body(self):
        t = title("IPv4 fragmentation")
        fields = VGroup(*[chip(s, c, 20) for s, c in (("identification: same in every fragment", BLUE),
                                                      ("MF: more fragments", PURPLE),
                                                      ("offset: in 8-byte units", YELLOW))]).arrange(RIGHT, buff=0.25)
        a = tm(model("fragment: 4000 bytes of payload, MTU 1500", 4), 18, head=MODEL)
        b = tm(model("fragment: 4000 bytes of payload, MTU 1400", 4), 18, head=MODEL)
        frs = VGroup()
        for n, mf in ((1480, 1), (1480, 1), (1040, 0)):
            r = Rectangle(width=3.6 * n / 1480, height=0.55, stroke_color=PURPLE if mf else GREEN, stroke_width=2.5,
                          fill_color=PANEL, fill_opacity=1)
            frs.add(VGroup(r, T(f"{n} B  MF={mf}", 17, FG).move_to(r)))
        frs.arrange(RIGHT, buff=0.15)
        g = VGroup(fields, a, frs).arrange(DOWN, buff=0.35)
        fit(g)
        b.move_to(a, aligned_edge=UP)
        if b.width > 13:
            b.scale_to_fit_width(13)
        reveal(a)
        self.add(t)
        self.L(0, 0.4)
        self.L(1, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in fields], lag_ratio=0.3, run_time=1.5))
        self.L(2, Indicate(fields[2], color=YELLOW))
        self.L(3, FadeIn(a), show(a, 0, 1))
        self.L(4, show(a, 1, 5), LaggedStart(*[FadeIn(f, shift=RIGHT * 0.2) for f in frs], lag_ratio=0.4, run_time=1.6))
        self.L(5, [FadeOut(a), FadeOut(frs)], FadeIn(b))


class FragCost(Sec):
    SID = "frag_cost"

    def body(self):
        t = title("Why fragmentation is avoided")
        items = bullets(["only the destination reassembles, holding fragments in memory",
                         "lose one fragment, lose the whole datagram",
                         "only the first fragment carries the UDP/TCP ports",
                         "IPv6: routers never fragment; every link carries >= 1280 bytes"], RED)
        items[3][0].set_stroke(GREEN)
        fit(items)
        self.add(t)
        self.L(0, 0.4)
        for k in range(4):
            self.L(k + 1, FadeIn(items[k], shift=UP * 0.2))


UDP = ["setsockopt(s, IPPROTO_IP, IP_MTU_DISCOVER, &mode, sizeof mode);",
       "connect(s, (struct sockaddr *)&a, sizeof a);   // sends nothing",
       "getsockopt(s, IPPROTO_IP, IP_MTU, &mtu, &len);",
       "long before = frag_creates();                  // /proc/net/snmp",
       "ssize_t n = send(s, buf, size, 0);"]


class UdpDemo(Sec):
    SID = "udp_demo"

    def body(self):
        t = title("The real kernel: udp_mtu.c")
        c = code(UDP, 19, language="c", head="demo/udp_mtu.c (excerpt of try_send, declarations omitted)")
        o = tm(block("./udp_mtu"), 17)
        fit(VGroup(c, o).arrange(DOWN, buff=0.3))
        reveal(o, 1)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(o))
        self.L(1, Create(x := hl(VGroup(c.lines[1], c.lines[2]), BLUE)))
        self.L(2, FadeOut(x), show(o, 1, 3), Create(y := hl(o.lines[2], RED)))
        self.L(3, show(o, 3, 5), Transform(y, hl(VGroup(o.lines[3], o.lines[4]), PURPLE)))
        self.L(4, show(o, 5, 7), Transform(y, hl(VGroup(o.lines[5], o.lines[6]), YELLOW)))
        self.L(5, show(o, 7, 8), Transform(y, hl(o.lines[7], RED)))
        self.L(6, FadeOut(y), Indicate(VGroup(*o.lines[1:5]), color=DIM, scale_factor=1.0))


# ---------------------------------------------------------------- path MTU discovery
def path_diag():
    nodes = VGroup(box("host A", 1.8, 0.7, BLUE, size=20), box("R1", 1.3, 0.7, DIM, size=20),
                   box("R2", 1.3, 0.7, DIM, size=20), box("host B", 1.8, 0.7, BLUE, size=20)).arrange(RIGHT, buff=1.6)
    links = VGroup()
    for k, m in enumerate((1500, 1400, 1500)):
        ln = Line(nodes[k].get_right(), nodes[k + 1].get_left(), color=RED if m == 1400 else DIM, stroke_width=4)
        links.add(VGroup(ln, T(str(m), 18, RED if m == 1400 else DIM).next_to(ln, UP, buff=0.08)))
    return VGroup(nodes, links)


class Pmtud(Sec):
    SID = "pmtud"

    def body(self):
        t = title("Path MTU discovery (RFC 1191)")
        d = path_diag()
        o = tm(model("path MTU discovery: A", 5), 17, head=MODEL)
        s = tm(block("cat /proc/sys/net/ipv4/ip_no_pmtu_disc /proc/sys/net/ipv4/tcp_mtu_probing"), 17)
        fit(VGroup(d, o).arrange(DOWN, buff=0.5))
        reveal(o)
        nodes = d[0]
        pk = VGroup(Rectangle(width=0.9, height=0.4, fill_color=YELLOW, fill_opacity=0.9, stroke_width=0),
                    T("1500 DF", 14, "#14161b")).move_to(nodes[0].get_center() + UP * 0.7)
        pk[1].move_to(pk[0])
        icmp = T("ICMP: frag needed, MTU 1400", 17, RED).next_to(d, DOWN, buff=0.1)
        tcp = chip("TCP does this itself and shrinks its segments", GREEN, 20).move_to([0, -2.15, 0])
        s.move_to(o, aligned_edge=UP)
        self.add(t)
        self.L(0, FadeIn(d))
        self.L(1, Indicate(d[1][1], color=RED), FadeIn(o), show(o, 0, 1))
        self.L(2, FadeIn(pk), pk.animate.move_to(nodes[1].get_center() + UP * 0.7), FadeIn(icmp), show(o, 1, 2))
        pk2 = VGroup(Rectangle(width=0.9, height=0.4, fill_color=GREEN, fill_opacity=0.9, stroke_width=0),
                     T("1400 DF", 14, "#14161b")).move_to(nodes[0].get_center() + UP * 0.7)
        pk2[1].move_to(pk2[0])
        self.L(3, [FadeOut(pk), FadeOut(icmp)], show(o, 2, 5), FadeIn(pk2),
               pk2.animate(run_time=2.0).move_to(nodes[3].get_center() + UP * 0.7))
        self.L(4, FadeIn(tcp, shift=UP * 0.2))
        self.L(5, [FadeOut(o), FadeOut(tcp), FadeIn(s)], Create(hl(s.lines[1], GREEN)))


class Blackhole(Sec):
    SID = "blackhole"

    def body(self):
        t = title("The PMTU black hole")
        d = path_diag()
        o = tm(model("path MTU discovery with ICMP blocked", 5), 17, head=MODEL)
        fit(VGroup(d, o).arrange(DOWN, buff=0.5), top=2.4)
        reveal(o)
        fw = box("firewall: drop all ICMP", 3.4, 0.6, RED, size=18)
        fw.next_to(d, DOWN, buff=0.05).align_to(d[0][0], LEFT)
        nodes = d[0]
        x = Cross(scale_factor=0.25, stroke_color=RED).move_to(nodes[1].get_center() + DOWN * 0.6)
        sym = chip("connects, small requests work, the first big response hangs", YELLOW, 19)
        fixes = bullets(["let ICMP 'fragmentation needed' through",
                         "clamp the TCP MSS on the tunnel router",
                         "PLPMTUD (RFC 4821): tcp_mtu_probing"], GREEN, 19)
        s = tm(block("cat /proc/sys/net/ipv4/ip_no_pmtu_disc /proc/sys/net/ipv4/tcp_mtu_probing"), 16)
        low = VGroup(fixes, s).arrange(RIGHT, buff=0.5)
        sym.move_to([0, -2.15, 0])
        fit(low, top=-0.2)
        self.add(t)
        self.L(0, FadeIn(d), FadeIn(fw))
        self.L(1, Create(x), FadeIn(o), show(o, 0, 2))
        self.L(2, show(o, 2, 5))
        self.L(3, FadeIn(sym, shift=UP * 0.2))
        self.L(4, [FadeOut(o), FadeOut(sym)], FadeIn(fixes, shift=UP * 0.2))
        self.L(5, FadeIn(s), Create(hl(s.lines[2], YELLOW)))


class Ipv6(Sec):
    SID = "ipv6"

    def body(self):
        t = title("IPv6: the same ideas, other messages")
        a = tm(block("ping -6 -c1 -W2 -M do -s 1453 2606:4700:4700::1111")[:3], 18, head=ENV + "  ·  statistics left out")
        math_ = layout([("IPv6", 40, BLUE), ("ICMPv6", 8, PURPLE), ("payload", 1453, RED)], total=1501)
        ml = T("40 + 8 + 1453 = 1501 > 1500", 18, DIM)
        items = bullets(["on the path: ICMPv6 Packet Too Big, never a fragment",
                         "blocking ICMPv6 also breaks Neighbor Discovery",
                         "never drop all ICMP, in either version"], PURPLE, 20)
        fit(VGroup(a, VGroup(math_, ml).arrange(DOWN, buff=0.1), items).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.4)
        self.L(1, FadeIn(a), FadeIn(math_), FadeIn(ml), Create(hl(a.lines[2], RED)))
        self.L(2, FadeIn(items[0], shift=UP * 0.2))
        self.L(3, FadeIn(items[1], shift=UP * 0.2))
        self.L(4, FadeIn(items[2], shift=UP * 0.2))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = bullets(["address + prefix length; the longest matching prefix wins",
                         "directly connected or via a gateway: whose MAC ARP asks for",
                         "neighbour table: REACHABLE, STALE, FAILED",
                         "MTU 1500: 1472 bytes of UDP; bigger IPv4 datagrams fragment",
                         "PMTUD = DF + ICMP; drop the ICMP and get a black hole"], BLUE)
        nxt = chip("next: net07, UDP broadcast and multicast", GREEN, 22)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=UP * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
