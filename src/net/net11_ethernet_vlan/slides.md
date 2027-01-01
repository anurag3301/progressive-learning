## What you need

A Linux shell with **Python 3** and `xxd`. These outputs are from **Python 3.12.3** on Ubuntu 24.04.

- no root and no network card needed: the frames are made by hand and never sent
- put every file from the next slides in one folder

---

## Two frames, made by hand

```python make_frames.py
# net11: build two small frames by hand, one plain and one with a VLAN tag.
# The type says IPv4, but the data is only the text "hello", to keep it readable.
to = bytes.fromhex("02 00 00 00 00 0b")
sender = bytes.fromhex("02 00 00 00 00 0a")
ipv4 = bytes.fromhex("08 00")
tag = bytes.fromhex("81 00") + (20).to_bytes(2, "big")      # "a tag follows", then VLAN 20
data = b"hello".ljust(46, b"\0")                            # filled up to the minimum size

with open("plain.bin", "wb") as f:
    f.write(to + sender + ipv4 + data)
with open("tagged.bin", "wb") as f:
    f.write(to + sender + tag + ipv4 + data)
```

```sh
python3 make_frames.py
xxd -g1 -l 24 plain.bin
```

```output
00000000: 02 00 00 00 00 0b 02 00 00 00 00 0a 08 00 68 65  ..............he
00000010: 6c 6c 6f 00 00 00 00 00                          llo.....
```

- bytes 1 to 6: who it's for. Bytes 7 to 12: who sent it
- `08 00`: the kind, here IPv4. Our data is only text, a real frame would carry an IP packet
- `68 65 6c 6c 6f` is "hello"
- addresses that start with `02` are free for your own use, they don't belong to a manufacturer

---

## Reading a frame

```python frame.py
# net11: read an Ethernet frame by hand. The frames are hand-made, nothing goes on a wire.
import sys

TYPES = {0x0800: "IPv4", 0x0806: "ARP", 0x86DD: "IPv6"}


def mac(b):
    return ":".join(f"{x:02x}" for x in b)


def read_frame(frame):
    print("to:     ", mac(frame[0:6]))
    print("from:   ", mac(frame[6:12]))
    kind = int.from_bytes(frame[12:14], "big")
    rest = frame[14:]

    if kind == 0x8100:                              # a VLAN tag sits in between
        tag = int.from_bytes(frame[14:16], "big")
        print("vlan:   ", tag & 0x0FFF)             # the lower 12 bits
        kind = int.from_bytes(frame[16:18], "big")
        rest = frame[18:]

    print("inside: ", TYPES.get(kind, hex(kind)))
    print("data:   ", rest.rstrip(b"\0").decode())


with open(sys.argv[1], "rb") as f:
    read_frame(f.read())
```

```sh
python3 frame.py plain.bin
```

```output
to:      02:00:00:00:00:0b
from:    02:00:00:00:00:0a
inside:  IPv4
data:    hello
```

- every field has a fixed place, so there's nothing to search for
- numbers on the network start with the big end, that's why it says `"big"`

---

## The same frame with a VLAN tag

```sh
xxd -g1 -l 24 tagged.bin
python3 frame.py tagged.bin
ls -l plain.bin tagged.bin | awk "{print \$5, \$9}"
```

```output
00000000: 02 00 00 00 00 0b 02 00 00 00 00 0a 81 00 00 14  ................
00000010: 08 00 68 65 6c 6c 6f 00                          ..hello.
```

```output
to:      02:00:00:00:00:0b
from:    02:00:00:00:00:0a
vlan:    20
inside:  IPv4
data:    hello
```

```output
60 plain.bin
64 tagged.bin
```

- `81 00` stands where the kind used to be, and says: a tag follows
- `00 14` is the tag. The lower 12 bits are the VLAN number, and hex 14 is 20
- the other 4 bits are for priorities, we don't use them here
- the tag makes the frame four bytes longer

---

## A toy switch

This is a small model, to show the idea. A real switch does this in hardware, and also forgets old entries.

```python switch.py
# net11: a toy switch (a model, not a real one). It learns who is behind which port.
class Switch:
    def __init__(self, ports):
        self.ports = ports              # port number -> VLAN
        self.table = {}                 # (VLAN, address) -> port

    def frame(self, port, sender, to):
        vlan = self.ports[port]
        self.table[vlan, sender] = port             # learn: the sender lives here
        out = self.table.get((vlan, to))
        if out is not None:
            print(f"{sender} -> {to}: port {out}")
        else:                                       # no idea: ask everybody in this VLAN
            others = [p for p, v in self.ports.items() if v == vlan and p != port]
            print(f"{sender} -> {to}: unknown, so ports {others}")


print("one network")
s = Switch({1: 1, 2: 1, 3: 1, 4: 1})
s.frame(1, "anna", "ben")
s.frame(2, "ben", "anna")
s.frame(1, "anna", "ben")

print("two VLANs")
s = Switch({1: 10, 2: 10, 3: 20, 4: 20})
s.frame(1, "anna", "ben")
s.frame(3, "camera", "anna")
```

```sh
python3 switch.py
```

```output
one network
anna -> ben: unknown, so ports [2, 3, 4]
ben -> anna: port 1
anna -> ben: port 2
two VLANs
anna -> ben: unknown, so ports [2]
camera -> anna: unknown, so ports [4]
```

- the table is filled only from the **sender** of each frame
- unknown receiver: send it to everybody else in the same VLAN
- the table remembers the VLAN too, so the camera's network knows nothing about Anna

---

## The numbers in the Linux headers

```sh
grep -E "define ETH_(ALEN|HLEN|ZLEN|DATA_LEN|P_IP|P_ARP|P_8021Q|P_IPV6)\s" /usr/include/linux/if_ether.h
```

```output
#define ETH_ALEN	6		/* Octets in one ethernet addr	 */
#define ETH_HLEN	14		/* Total octets in header.	 */
#define ETH_ZLEN	60		/* Min. octets in frame sans FCS */
#define ETH_DATA_LEN	1500		/* Max. octets in payload	 */
#define ETH_P_IP	0x0800		/* Internet Protocol packet	*/
#define ETH_P_ARP	0x0806		/* Address Resolution packet	*/
#define ETH_P_8021Q	0x8100          /* 802.1Q VLAN Extended Header  */
#define ETH_P_IPV6	0x86DD		/* IPv6 over bluebook		*/
```

- "octet" is just another word for a byte
- "sans FCS" means without the checksum: the network card adds four more bytes at the end
- small frames are filled up with zeros to reach the minimum, like our "hello"

---

## Cheat sheet

- a frame: to (6 bytes), from (6), kind (2), then the data
- the MAC address is for the next stop, the IP address is for the whole trip
- a switch learns from senders, and asks everybody when it doesn't know
- a VLAN splits one switch into several networks
- on a shared cable, a 4-byte tag says which VLAN a frame belongs to
- `81 00` means a tag follows, and the number has 12 bits
- to go from one VLAN to another, you need a router
- look at your own addresses with `ip link`

Next: **net12_congestion_control**, how TCP shares the network
