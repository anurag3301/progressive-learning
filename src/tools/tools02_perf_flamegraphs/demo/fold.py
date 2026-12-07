"""Fold sampler output into flame-graph input (the format of FlameGraph's
stackcollapse scripts: "root;child;leaf count"), and print a perf-report-like
summary. Names are demangled with c++filt and shortened (no argument lists or
template arguments) so they fit on screen.
usage: python3 fold.py samples.txt out.folded"""
import collections
import re
import subprocess
import sys


def short(name):
    name = name.strip()
    while True:                                    # drop template arguments, innermost first
        new = re.sub(r"<[^<>]*>", "", name)
        if new == name:
            break
        name = new
    name = re.sub(r"\(.*\)( const)?$", "", name)   # drop the parameter list
    name = name.replace("std::__cxx11::", "std::")
    return name


raw = open(sys.argv[1]).read()
dem = subprocess.run(["c++filt"], input=raw, capture_output=True, text=True).stdout
stacks = collections.Counter()
for line in dem.splitlines():
    if line:
        stacks[";".join(short(f) for f in line.split(";"))] += 1
total = sum(stacks.values())
with open(sys.argv[2], "w") as f:
    for s, c in sorted(stacks.items()):
        f.write(f"{s} {c}\n")

self_t, incl = collections.Counter(), collections.Counter()
for s, c in stacks.items():
    fr = s.split(";")
    self_t[fr[-1]] += c
    for name in set(fr):
        incl[name] += c
print(f"{total} samples, {len(stacks)} distinct stacks")
print(f"{'children':>9} {'self':>7}  symbol")
for name, c in self_t.most_common(6):
    print(f"{100 * incl[name] / total:8.1f}% {100 * c / total:6.1f}%  {name}")
