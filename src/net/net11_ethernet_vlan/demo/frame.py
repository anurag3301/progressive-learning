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
