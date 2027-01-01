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
