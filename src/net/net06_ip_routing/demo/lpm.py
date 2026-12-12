"""net06: a model (hand-written, not the kernel's code) of three IPv4 rules:
longest prefix match, fragmentation (RFC 791) and path MTU discovery (RFC 1191).
The addresses are documentation and private ranges, not a real network."""
import ipaddress as ip

# ------------------------------------------------------------ longest prefix match
ROUTES = [  # (prefix, gateway or None for directly connected, device)
    ("0.0.0.0/0", "203.0.113.1", "eth0"),      # default route
    ("203.0.113.0/24", None, "eth0"),          # our LAN
    ("10.0.0.0/8", "203.0.113.254", "eth0"),   # a corporate network behind a router
    ("10.8.0.0/16", None, "wg0"),              # a VPN tunnel
    ("10.8.3.7/32", "10.8.0.1", "wg0"),        # one host route
]


def lookup(dst):
    d = ip.ip_address(dst)
    hits = [(ip.ip_network(p), gw, dev) for p, gw, dev in ROUTES if d in ip.ip_network(p)]
    best = max(hits, key=lambda h: h[0].prefixlen)
    print(f"route get {dst}")
    for net, gw, dev in hits:
        mark = "->" if (net, gw, dev) == best else "  "
        via = f"via {gw}" if gw else "directly connected"
        print(f"   {mark} {str(net):<15} /{net.prefixlen:<2} {via} dev {dev}")
    net, gw, dev = best
    nexthop = gw or dst
    print(f"   send to {nexthop} on {dev}" + ("  (ARP for the gateway)" if gw else "  (ARP for the host itself)"))


# ------------------------------------------------------------ fragmentation
def fragment(payload, mtu, header=20):
    per = (mtu - header) // 8 * 8          # data per fragment, a multiple of 8
    print(f"fragment: {payload} bytes of payload, MTU {mtu}: up to {per} data bytes per fragment")
    off = 0
    while off < payload:
        n = min(per, payload - off)
        mf = 1 if off + n < payload else 0
        print(f"   offset {off:>5} bytes = {off // 8:>4} units  data {n:>4}  total length {n + header:>4}  MF={mf}")
        off += n


# ------------------------------------------------------------ path MTU discovery
LINKS = [("host A", "R1", 1500), ("R1", "R2", 1400), ("R2", "host B", 1500)]


def send_df(size, pmtu_cache, icmp_blocked=False):
    for a, b, mtu in LINKS:
        if size > mtu:
            if icmp_blocked:
                print(f"   {size} bytes, DF: {a} cannot forward to {b} (MTU {mtu}); ICMP dropped by a firewall: silence")
                return False
            print(f"   {size} bytes, DF: {a} cannot forward to {b} (MTU {mtu}) -> ICMP 'fragmentation needed', next-hop MTU {mtu}")
            pmtu_cache["host B"] = mtu
            return False
    print(f"   {size} bytes, DF: delivered to host B")
    return True


def pmtud(icmp_blocked=False):
    cache = {}
    size = LINKS[0][2]
    print("path MTU discovery" + (" with ICMP blocked" if icmp_blocked else "") + ": A -1500- R1 -1400- R2 -1500- B")
    for attempt in range(3):
        if send_df(size, cache, icmp_blocked):
            print(f"   path MTU to host B: {size}")
            return
        if icmp_blocked:
            continue
        size = cache["host B"]
        print(f"   host A caches path MTU {size} for host B and resends")
    print("   3 attempts, nothing arrived: a PMTU black hole")


if __name__ == "__main__":
    for dst in ("10.8.3.7", "10.8.9.9", "10.1.2.3", "203.0.113.50", "8.8.8.8"):
        lookup(dst)
    print()
    fragment(4000, 1500)
    fragment(4000, 1400)
    print()
    pmtud()
    pmtud(icmp_blocked=True)
