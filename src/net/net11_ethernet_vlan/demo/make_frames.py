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
