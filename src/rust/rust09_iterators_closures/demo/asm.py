# asm.py: print or compare functions from a rustc assembly file (rust09).
# usage: python3 asm.py <file.s> stats | show <fn>
import collections
import re
import sys

funcs, name = {}, None
for line in open(sys.argv[1]):
    line = line.rstrip()
    m = re.match(r"^(\w+):$", line)
    if m:
        name = m.group(1)
        funcs[name] = []
    elif line.startswith(".Lfunc_end"):
        name = None
    elif name and line.strip() and not re.match(r"^\s+\.", line):
        funcs[name].append(line.expandtabs(8))


def ops(body):
    return [l.split()[0] for l in body if not l.endswith(":")]


if sys.argv[2] == "show":
    print("\n".join([sys.argv[3] + ":"] + funcs[sys.argv[3]]))
else:
    for f, body in funcs.items():
        o = ops(body)
        simd = sum("xmm" in l for l in body)
        panics = sum("panic_bounds_check" in l for l in body)
        print(f"{f:<10} {len(o):>3} instructions, {simd:>2} use xmm registers, bounds-check panics: {panics}")
    a, b = collections.Counter(ops(funcs["sum_chain"])), collections.Counter(ops(funcs["sum_loop"]))
    print("sum_chain and sum_loop: same instruction counts by name:", a == b)
