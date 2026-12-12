<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

Linux with `iproute2` (`ip`), `ping`, `tracepath` (package `iputils-tracepath`), `gcc` and `python3`. No root. These outputs are from Ubuntu 24.04 (kernel 6.8) on a small VPS, run as a normal user.

```sh
ip -V
```

```output
ip utility, iproute2-6.1.0, libbpf 1.3.0
```

- the VPS's public addresses and MACs go through `mask.py` (next slide) before they reach the screen; on your machine you can leave it out

---

## mask.py: hide the real addresses

Reads stdin, writes stdout: public IPv4 `a.b.c.d` becomes `10.20.c.d` (prefix lengths stay valid), MACs become `02:00:00:00:xx:yy`, IPv6 is masked too.

```python mask.py
"""Mask this VPS's public addresses before they reach the video: reads stdin, writes
stdout. Public IPv4 a.b.c.d -> 10.20.c.d (prefix lengths stay valid), MACs ->
02:00:00:00:xx:yy, global IPv6 -> 2001:db8:..., link-local IPv6 -> fe80::masked.
Loopback, 0.0.0.0, 1.1.1.1 and documentation addresses (192.0.2.x) are kept."""
import re
import sys

KEEP = ("127.", "0.", "1.1.1.1", "192.0.2.", "255.")


def v4(m):
    s = m.group(0)
    if s.startswith(KEEP):
        return s
    a, b, c, d = s.split(".")
    return f"10.20.{c}.{d}"


def mac(m):
    p = m.group(0).split(":")
    if p == ["00"] * 6 or p == ["ff"] * 6:
        return m.group(0)
    return "02:00:00:00:" + ":".join(p[4:])


for line in sys.stdin:
    line = re.sub(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", mac, line)
    line = re.sub(r"\bfe80::[0-9a-f:]+", "fe80::masked", line)
    line = re.sub(r"\b2[0-9a-f]{3}:[0-9a-f]{1,4}:", "2001:db8:", line)
    line = re.sub(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", v4, line)
    sys.stdout.write(line)
```

---

## Addresses and routes

```sh
ip -br addr | python3 mask.py
ip route | python3 mask.py
ip rule
```

```output
lo               UNKNOWN        127.0.0.1/8 ::1/128 
eth0             UP             10.20.205.48/23 fe80::masked/64 
default via 10.20.204.1 dev eth0 proto static 
10.20.204.0/23 dev eth0 proto kernel scope link src 10.20.205.48 
0:	from all lookup local
32766:	from all lookup main
32767:	from all lookup default
```

- one IPv4 address in a `/23` (512 addresses), plus an IPv6 link-local `fe80::` address
- `default via ...`: everything not matched elsewhere goes to the gateway
- `proto kernel scope link`: the connected route the kernel added with the address; `src` is the source address it picks
- `ip rule`: the `local` table is consulted first, then `main` (what `ip route` shows), then `default`

---

## Ask the kernel: ip route get

```sh
ip route get 1.1.1.1 | python3 mask.py
ip route get 192.0.2.1 | python3 mask.py
ip route get 127.0.0.2
ip route show table local dev lo
```

```output
1.1.1.1 via 10.20.204.1 dev eth0 src 10.20.205.48 uid 1000 
    cache 
192.0.2.1 via 10.20.204.1 dev eth0 src 10.20.205.48 uid 1000 
    cache 
local 127.0.0.2 dev lo src 127.0.0.1 uid 1000 
    cache <local> 
local 127.0.0.0/8 proto kernel scope host src 127.0.0.1 
local 127.0.0.1 proto kernel scope host src 127.0.0.1 
broadcast 127.255.255.255 proto kernel scope link src 127.0.0.1 
```

- any non-local destination takes the default route on this machine
- the whole `127.0.0.0/8` is local, from the `local` table, so it never leaves the machine

---

## The model: lpm.py

A hand-written model (not the kernel's code) of longest prefix match, IPv4 fragmentation (RFC 791) and path MTU discovery (RFC 1191), with documentation and private addresses.

```python lpm.py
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
```

---

## Longest prefix match

```sh
python3 lpm.py
```

```output
route get 10.8.3.7
      0.0.0.0/0       /0  via 203.0.113.1 dev eth0
      10.0.0.0/8      /8  via 203.0.113.254 dev eth0
      10.8.0.0/16     /16 directly connected dev wg0
   -> 10.8.3.7/32     /32 via 10.8.0.1 dev wg0
   send to 10.8.0.1 on wg0  (ARP for the gateway)
route get 10.8.9.9
      0.0.0.0/0       /0  via 203.0.113.1 dev eth0
      10.0.0.0/8      /8  via 203.0.113.254 dev eth0
   -> 10.8.0.0/16     /16 directly connected dev wg0
   send to 10.8.9.9 on wg0  (ARP for the host itself)
route get 10.1.2.3
      0.0.0.0/0       /0  via 203.0.113.1 dev eth0
   -> 10.0.0.0/8      /8  via 203.0.113.254 dev eth0
   send to 203.0.113.254 on eth0  (ARP for the gateway)
route get 203.0.113.50
      0.0.0.0/0       /0  via 203.0.113.1 dev eth0
   -> 203.0.113.0/24  /24 directly connected dev eth0
   send to 203.0.113.50 on eth0  (ARP for the host itself)
route get 8.8.8.8
   -> 0.0.0.0/0       /0  via 203.0.113.1 dev eth0
   send to 203.0.113.1 on eth0  (ARP for the gateway)
```

(trimmed: the first 22 lines; the rest are on the next slides)

- several routes match; the longest prefix wins (`/32` beats `/16` beats `/8` beats `/0`)
- **via a gateway**: the frame goes to the gateway's MAC; **directly connected**: to the destination's own
- the destination IP in the packet never changes

---

## ARP and the neighbour table

```sh
ip neigh show dev eth0 | python3 mask.py
cat /proc/sys/net/ipv4/neigh/eth0/base_reachable_time_ms /proc/sys/net/ipv4/neigh/eth0/gc_stale_time
```

```output
10.20.205.218 lladdr 02:00:00:00:42:b4 STALE 
10.20.204.194 lladdr 02:00:00:00:6f:57 STALE 
10.20.204.1 lladdr 02:00:00:00:a3:43 REACHABLE 
10.20.205.49 FAILED 
10.20.205.248 lladdr 02:00:00:00:8c:32 STALE 
fe80::masked router FAILED 
30000
60
```

- `REACHABLE`: confirmed recently; `STALE`: known, rechecked on the next send; `FAILED`: no ARP answer
- reachable for a random time around `base_reachable_time_ms` (30 s here), per `arp(7)`
- the `fe80::` router entry comes from IPv6 Neighbor Discovery, not ARP

---

## The MTU

```sh
ip -d link show eth0 | grep -o 'mtu [0-9]*\|minmtu [0-9]*\|maxmtu [0-9]*'
ip link show lo | head -1
```

```output
mtu 1500
minmtu 68
maxmtu 65535
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN mode DEFAULT group default qlen 1000
```

- Ethernet: 1500 bytes per IP packet = 20 (IPv4) + 8 (UDP or ICMP) + **1472** payload
- TCP: 20 + 20 + **1460** (the usual MSS)
- 68 is the minimum every IPv4 module must forward unfragmented (RFC 791)

---

## ping with don't fragment

```sh
ping -c1 -W2 -M do -s 1472 1.1.1.1
ping -c1 -W2 -M do -s 1473 1.1.1.1
tracepath -n -m 2 1.1.1.1 | python3 mask.py
```

```output
PING 1.1.1.1 (1.1.1.1) 1472(1500) bytes of data.
1480 bytes from 1.1.1.1: icmp_seq=1 ttl=55 time=3.26 ms
PING 1.1.1.1 (1.1.1.1) 1473(1501) bytes of data.
ping: local error: message too long, mtu=1500
 1?: [LOCALHOST]                      pmtu 1500
 1:  10.20.204.1                                         1.048ms 
 1:  10.20.204.1                                         0.579ms 
 2:  no reply
     Too many hops: pmtu 1500
     Resume: pmtu 1500 
```

- `-M do` sets DF; 1472 + 28 = 1500 passes, 1473 is refused locally: `message too long, mtu=1500`
- `tracepath` reports the path MTU it found (`pmtu 1500`)

---

## The real kernel: udp_mtu.c

Each case sets `IP_MTU_DISCOVER`, connects (no packet sent), reads `IP_MTU` and sends one datagram; `FragCreates` from `/proc/net/snmp` counts the fragments. `192.0.2.1` is a documentation address: the datagrams go to the gateway and are dropped.

```c udp_mtu.c
// net06: what the kernel does with a UDP datagram bigger than the MTU.
// For each case: set IP_MTU_DISCOVER, connect (no packet is sent), read IP_MTU,
// send one datagram, and count the fragments the kernel created (/proc/net/snmp).
// 192.0.2.1 is TEST-NET-1 (RFC 5737): routed to the default gateway, never answered.
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

// the "Ip:" FragCreates counter from /proc/net/snmp (header line, then values)
static long frag_creates(void) {
    FILE *f = fopen("/proc/net/snmp", "r");
    char head[1024], vals[1024];
    long v = -1;
    while (f && fgets(head, sizeof head, f) && fgets(vals, sizeof vals, f)) {
        if (strncmp(head, "Ip:", 3) != 0)
            continue;
        char *hs, *vs;
        char *h = strtok_r(head, " \n", &hs), *x = strtok_r(vals, " \n", &vs);
        while (h && x) {
            if (strcmp(h, "FragCreates") == 0)
                v = atol(x);
            h = strtok_r(NULL, " \n", &hs);
            x = strtok_r(NULL, " \n", &vs);
        }
        break;
    }
    if (f)
        fclose(f);
    return v;
}

static void try_send(const char *ip, int mode, const char *mname, int size) {
    int s = socket(AF_INET, SOCK_DGRAM, 0);
    setsockopt(s, IPPROTO_IP, IP_MTU_DISCOVER, &mode, sizeof mode);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(9)};
    inet_pton(AF_INET, ip, &a.sin_addr);
    connect(s, (struct sockaddr *)&a, sizeof a);
    int mtu = 0;
    socklen_t len = sizeof mtu;
    getsockopt(s, IPPROTO_IP, IP_MTU, &mtu, &len);
    char *buf = calloc(size, 1);
    long before = frag_creates();
    ssize_t n = send(s, buf, size, 0);
    int err = errno;
    long frags = frag_creates() - before;
    printf("%-9s %-4s IP_MTU %5d  send %5d bytes: ", ip, mname, mtu, size);
    if (n < 0)
        printf("%s\n", strerror(err));
    else
        printf("ok, fragments created: %ld\n", frags);
    free(buf);
    close(s);
}

int main(void) {
    try_send("192.0.2.1", IP_PMTUDISC_DO, "DO", 1472);    // 1472 + 8 UDP + 20 IP = 1500
    try_send("192.0.2.1", IP_PMTUDISC_DO, "DO", 1473);    // one byte too many
    try_send("192.0.2.1", IP_PMTUDISC_WANT, "WANT", 3000);
    try_send("192.0.2.1", IP_PMTUDISC_DONT, "DONT", 3000);
    try_send("127.0.0.1", IP_PMTUDISC_DO, "DO", 3000);    // loopback: MTU 65536
    try_send("127.0.0.1", IP_PMTUDISC_DO, "DO", 65507);   // the largest UDP payload
    try_send("127.0.0.1", IP_PMTUDISC_DO, "DO", 65508);
    return 0;
}
```

---

## udp_mtu: DO, WANT, DONT

```sh
gcc -O2 -Wall udp_mtu.c -o udp_mtu
./udp_mtu
```

```output

192.0.2.1 DO   IP_MTU  1500  send  1472 bytes: ok, fragments created: 0
192.0.2.1 DO   IP_MTU  1500  send  1473 bytes: Message too long
192.0.2.1 WANT IP_MTU  1500  send  3000 bytes: ok, fragments created: 3
192.0.2.1 DONT IP_MTU  1500  send  3000 bytes: ok, fragments created: 3
127.0.0.1 DO   IP_MTU 65535  send  3000 bytes: ok, fragments created: 0
127.0.0.1 DO   IP_MTU 65535  send 65507 bytes: ok, fragments created: 0
127.0.0.1 DO   IP_MTU 65535  send 65508 bytes: Message too long
```

- `DO`: 1473 bytes fail with `EMSGSIZE` ("Message too long"), like ping
- `WANT` (the default) and `DONT`: 3000 bytes go out as **3 fragments**
- loopback: `IP_MTU` is 65535 (the IPv4 total length limit), although `lo` has MTU 65536
- 65507 = 65535 - 20 - 8 is the largest UDP payload

---

## Fragments and path MTU discovery (model)

```sh
python3 lpm.py
```

```output
fragment: 4000 bytes of payload, MTU 1500: up to 1480 data bytes per fragment
   offset     0 bytes =    0 units  data 1480  total length 1500  MF=1
   offset  1480 bytes =  185 units  data 1480  total length 1500  MF=1
   offset  2960 bytes =  370 units  data 1040  total length 1060  MF=0
fragment: 4000 bytes of payload, MTU 1400: up to 1376 data bytes per fragment
   offset     0 bytes =    0 units  data 1376  total length 1396  MF=1
   offset  1376 bytes =  172 units  data 1376  total length 1396  MF=1
   offset  2752 bytes =  344 units  data 1248  total length 1268  MF=0

path MTU discovery: A -1500- R1 -1400- R2 -1500- B
   1500 bytes, DF: R1 cannot forward to R2 (MTU 1400) -> ICMP 'fragmentation needed', next-hop MTU 1400
   host A caches path MTU 1400 for host B and resends
   1400 bytes, DF: delivered to host B
   path MTU to host B: 1400
path MTU discovery with ICMP blocked: A -1500- R1 -1400- R2 -1500- B
   1500 bytes, DF: R1 cannot forward to R2 (MTU 1400); ICMP dropped by a firewall: silence
   1500 bytes, DF: R1 cannot forward to R2 (MTU 1400); ICMP dropped by a firewall: silence
   1500 bytes, DF: R1 cannot forward to R2 (MTU 1400); ICMP dropped by a firewall: silence
   3 attempts, nothing arrived: a PMTU black hole
```

(trimmed: the routing lookups are left out)

- offsets count 8-byte units: 1480 bytes = 185 units; MF is set on every fragment but the last
- PMTUD: DF set, a router answers ICMP "fragmentation needed" with the next-hop MTU, the sender caches it
- with that ICMP blocked: a black hole

---

## Path MTU settings and IPv6

```sh
cat /proc/sys/net/ipv4/ip_no_pmtu_disc /proc/sys/net/ipv4/tcp_mtu_probing
ping -6 -c1 -W2 -M do -s 1453 2606:4700:4700::1111
```

```output
0
0
PING 2606:4700:4700::1111 (2606:4700:4700::1111) 1453 data bytes
ping: local error: message too long, mtu: 1500
```

- `ip_no_pmtu_disc` 0: path MTU discovery on (the default)
- `tcp_mtu_probing` 0: TCP's own probing (RFC 4821) is off; 1 enables it when a black hole is suspected
- IPv6: 1453 + 8 + 40 = 1501, refused locally; on the path, routers send ICMPv6 Packet Too Big and never fragment

---

## Cheat sheet

- `ip -br addr`, `ip route`, `ip rule`: addresses, the main table, the table order
- `ip route get <addr>`: which route, which device, which source address the kernel would use
- longest prefix wins; "via" means the gateway's MAC, "directly connected" the host's own
- `ip neigh`: the ARP / Neighbor Discovery cache (`REACHABLE`, `STALE`, `FAILED`)
- MTU 1500: 1472 bytes of UDP payload, 1460 of TCP; `ping -M do -s N` tests it
- IPv4 fragments: offsets in 8-byte units, MF flag; one lost fragment loses the datagram
- `IP_MTU_DISCOVER` = `DO` gives `EMSGSIZE`; `IP_MTU` reads the known path MTU of a connected socket
- never drop all ICMP: path MTU discovery depends on it

Next: **net07**, UDP broadcast and multicast.
