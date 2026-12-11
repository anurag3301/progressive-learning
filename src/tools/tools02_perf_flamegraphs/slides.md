## What you need

A Linux shell with `g++`, `gcc`, `python3` (with `c++filt`, part of binutils) and `valgrind`. These outputs are from Ubuntu 24.04 under WSL 2 with **valgrind 3.22** and:

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

For `perf` you also need `linux-tools-$(uname -r)` and permission to use it:

```sh
cat /proc/sys/kernel/perf_event_paranoid
```

```output
2
```

On the machine that produced these outputs `perf` was not installed, so the profile here comes from a small `SIGPROF` sampler plus callgrind. The `perf` commands are on the last slide, without output.

---

## The program to profile

```cpp logstats.cpp
// logstats: a deliberately slow log analyser to profile (tools02).
//   ./logstats N slow|fast    generate N access-log lines, parse them, count unique IPs
// "slow" finds unique IPs with a vector and std::find (O(n * unique)),
// "fast" with std::unordered_set (expected O(n)). Everything else is identical.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <string>
#include <unordered_set>
#include <vector>

struct Entry {
    std::string ip, method, path;
    int status = 0;
};

__attribute__((noinline)) std::vector<std::string> make_lines(int n) {
    std::vector<std::string> lines;
    unsigned x = 12345;
    char buf[96];
    for (int i = 0; i < n; ++i) {
        x = x * 1103515245u + 12345u;                  // fixed-seed LCG: same log every run
        unsigned host = (x >> 8) % 6000;
        int status = (x >> 20) % 50 == 0 ? 500 : 200;
        std::snprintf(buf, sizeof buf, "10.%u.%u.%u GET /item/%u %d", host / 2500, (host / 50) % 50,
                      host % 50, (x >> 4) % 1000, status);
        lines.emplace_back(buf);
    }
    return lines;
}

__attribute__((noinline)) Entry parse(const std::string& line) {
    std::istringstream in(line);                       // convenient, and not cheap
    Entry e;
    in >> e.ip >> e.method >> e.path >> e.status;
    return e;
}

__attribute__((noinline)) size_t count_unique_slow(const std::vector<Entry>& es) {
    std::vector<std::string> seen;
    for (const Entry& e : es)
        if (std::find(seen.begin(), seen.end(), e.ip) == seen.end())  // linear scan per line
            seen.push_back(e.ip);
    return seen.size();
}

__attribute__((noinline)) size_t count_unique_fast(const std::vector<Entry>& es) {
    std::unordered_set<std::string> seen;
    seen.reserve(es.size());
    for (const Entry& e : es)
        seen.insert(e.ip);
    return seen.size();
}

__attribute__((noinline)) int count_errors(const std::vector<Entry>& es) {
    return std::count_if(es.begin(), es.end(), [](const Entry& e) { return e.status >= 500; });
}

int main(int argc, char** argv) {
    int n = argc > 1 ? std::atoi(argv[1]) : 100000;
    bool slow = argc < 3 || std::string(argv[2]) == "slow";
    auto t0 = std::chrono::steady_clock::now();
    auto ms = [&] {
        auto t = std::chrono::steady_clock::now();
        double d = std::chrono::duration<double, std::milli>(t - t0).count();
        t0 = t;
        return d;
    };
    std::vector<std::string> lines = make_lines(n);
    double t_make = ms();
    std::vector<Entry> es;
    es.reserve(lines.size());
    for (const std::string& l : lines)
        es.push_back(parse(l));
    double t_parse = ms();
    size_t uniq = slow ? count_unique_slow(es) : count_unique_fast(es);
    double t_uniq = ms();
    int errors = count_errors(es);
    double t_err = ms();
    std::printf("%d lines, %zu unique IPs, %d errors (%s)\n", n, uniq, errors, slow ? "slow" : "fast");
    std::printf("make %.0f ms, parse %.0f ms, unique %.0f ms, errors %.1f ms\n", t_make, t_parse, t_uniq, t_err);
}
```

---

## Build for profiling, and time it

```sh
g++ -O2 -g -fno-omit-frame-pointer -rdynamic -o logstats logstats.cpp
./logstats 100000 slow
```

```output
100000 lines, 6000 unique IPs, 2015 errors (slow)
make 19 ms, parse 22 ms, unique 761 ms, errors 0.4 ms
```

- profile an **optimised** build (`-O2`) with symbols (`-g`)
- `-fno-omit-frame-pointer` keeps stacks walkable; `-rdynamic` exports function names for `backtrace_symbols`
- the program's own timers already point at the unique-IP count, but a profiler finds that without timers

---

## A sampling profiler in 80 lines

```c sampler.c
// sampler.c: a tiny sampling profiler, loaded with LD_PRELOAD (tools02).
// The same idea as `perf record -g`, done in user space: a timer interrupts the
// program 1000 times per CPU second (SIGPROF), and each interrupt records the call
// stack. At exit it writes one line per sample, root first: "main;parse;...".
// Teaching code: backtrace() is not formally async-signal-safe (we call it once at
// start so libgcc is loaded before the first signal), and the symbols need -rdynamic.
#define _GNU_SOURCE
#include <execinfo.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>

#define MAXS 50000
#define DEPTH 48

static void *stacks[MAXS][DEPTH];
static int depths[MAXS];
static volatile int nsamp;

static void on_prof(int sig) {
    (void)sig;
    int i = nsamp;
    if (i >= MAXS) return;
    depths[i] = backtrace(stacks[i], DEPTH);
    nsamp = i + 1;
}

__attribute__((constructor)) static void start(void) {
    void *warm[2];
    backtrace(warm, 2);                         // load the unwinder now, not in the handler
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_prof;
    sa.sa_flags = SA_RESTART;
    sigaction(SIGPROF, &sa, NULL);
    struct itimerval it = {{0, 1000}, {0, 1000}};  // every 1 ms of CPU time
    setitimer(ITIMER_PROF, &it, NULL);
}

static void name_of(const char *sym, char *out, size_t n) {
    // "./logstats(_Z5parseRKNSt7__cxx11...+0x2a) [0x...]" -> "_Z5parseRK..."
    const char *l = strchr(sym, '('), *r = l ? strpbrk(l, "+)") : NULL;
    if (l && r && r > l + 1) {
        snprintf(out, n, "%.*s", (int)(r - l - 1), l + 1);
    } else {                                    // no symbol: use the object's name
        const char *s = strrchr(sym, '/');
        s = s ? s + 1 : sym;
        const char *e = strchr(s, '(');
        snprintf(out, n, "[%.*s]", e ? (int)(e - s) : (int)strlen(s), s);
    }
}

__attribute__((destructor)) static void stop(void) {
    struct itimerval off = {{0, 0}, {0, 0}};
    setitimer(ITIMER_PROF, &off, NULL);
    const char *path = getenv("SAMPLER_OUT");
    FILE *f = fopen(path ? path : "samples.txt", "w");
    if (!f) return;
    for (int i = 0; i < nsamp; ++i) {
        char **syms = backtrace_symbols(stacks[i], depths[i]);
        char line[4096] = "", name[512];
        int started = 0;
        // frame 0 is on_prof, frame 1 the kernel's signal trampoline: skip them.
        // Walk outermost first, and start the stack at main.
        for (int k = depths[i] - 1; k >= 2; --k) {
            name_of(syms[k], name, sizeof name);
            if (!started && strcmp(name, "main") != 0) continue;
            started = 1;
            if (line[0]) strncat(line, ";", sizeof line - strlen(line) - 1);
            strncat(line, name, sizeof line - strlen(line) - 1);
        }
        if (started) fprintf(f, "%s\n", line);
        free(syms);
    }
    fclose(f);
    fprintf(stderr, "sampler: %d samples\n", nsamp);
}
```

A constructor starts a 1 ms CPU-time timer before `main`; each `SIGPROF` stores a stack; a destructor writes them out at exit.

---

## Fold the stacks

```python fold.py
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
```

Identical stacks are counted once with their number of samples: the "folded" format that flame-graph tools draw.

---

## Sample the slow version

```sh
gcc -O2 -shared -fPIC -o libsampler.so sampler.c
mkdir -p out
LD_PRELOAD=./libsampler.so SAMPLER_OUT=out/samples_slow.txt ./logstats 100000 slow
python3 fold.py out/samples_slow.txt out/slow.folded
head -3 out/slow.folded
```

```output
sampler: 185 samples
100000 lines, 6000 unique IPs, 2015 errors (slow)
make 18 ms, parse 21 ms, unique 704 ms, errors 0.4 ms
185 samples, 12 distinct stacks
 children    self  symbol
    65.9%   65.9%  [libc.so.6]
    95.1%   28.6%  count_unique_slow
     2.2%    1.6%  [logstats]
     0.5%    0.5%  void std::vector::_M_realloc_insert
     0.5%    0.5%  __libc_free
     0.5%    0.5%  std::ios_base::_M_init
main 1
main;count_unique_slow 53
main;count_unique_slow;[libc.so.6] 120
```

- **self**: samples where the function was on top; **children**: samples where it was anywhere on the stack
- `count_unique_slow` is on the stack in **95%** of samples: that is the hotspot
- most of it is in an unnamed **libc** function: `backtrace_symbols` sees only exported names
- each folded line is one stack and its count; a flame graph draws it as boxes whose width is the count

---

## Exact counts with callgrind

```sh
valgrind --tool=callgrind --callgrind-out-file=cg.out ./logstats 20000 slow 2>&1 | grep -E "refs|lines"
callgrind_annotate cg.out 2>/dev/null | grep -E "PROGRAM TOTALS|count_unique|parse|memcmp|find" | head -6
```

```output
20000 lines, 5776 unique IPs, 424 errors (slow)
==2459== I   refs:      1,120,394,156
1,120,394,156 (100.0%)  PROGRAM TOTALS
543,145,660 (48.48%)  ./string/../sysdeps/x86_64/multiarch/memcmp-avx2-movbe.S:__memcmp_avx2_movbe [/usr/lib/x86_64-linux-gnu/libc.so.6]
245,684,889 (21.93%)  /usr/include/c++/13/bits/basic_string.h:count_unique_slow(std::vector<Entry, std::allocator<Entry> > const&)
124,716,059 (11.13%)  /usr/include/c++/13/bits/char_traits.h:count_unique_slow(std::vector<Entry, std::allocator<Entry> > const&)
 31,549,155 ( 2.82%)  /usr/include/c++/13/bits/stl_iterator.h:count_unique_slow(std::vector<Entry, std::allocator<Entry> > const&)
 25,579,269 ( 2.28%)  /usr/include/c++/13/bits/stl_algobase.h:count_unique_slow(std::vector<Entry, std::allocator<Entry> > const&)
```

- callgrind simulates the CPU and counts every instruction: exact, but much slower, so only 20000 lines
- the unnamed libc box is **`__memcmp_avx2_movbe`**, 48%: string comparisons inside `std::find`
- the rest is `count_unique_slow` itself, through inlined `basic_string` and `char_traits` code

---

## The fix: a hash set

The `fast` mode (in the same file) uses `count_unique_fast`: one `std::unordered_set` insert per line instead of a linear `std::find` over up to 6000 strings.

```sh
./logstats 100000 fast
LD_PRELOAD=./libsampler.so SAMPLER_OUT=out/samples_fast.txt ./logstats 100000 fast
python3 fold.py out/samples_fast.txt out/fast.folded
```

```output
100000 lines, 6000 unique IPs, 2015 errors (fast)
make 19 ms, parse 21 ms, unique 3 ms, errors 0.2 ms
sampler: 10 samples
make 18 ms, parse 21 ms, unique 3 ms, errors 0.4 ms
10 samples, 8 distinct stacks
 children    self  symbol
    40.0%   40.0%  [libc.so.6]
    20.0%   10.0%  std::basic_istream& std::operator>>
    10.0%   10.0%  std::istreambuf_iterator std::num_get::_M_extract_int
    50.0%   10.0%  parse
    10.0%   10.0%  std::basic_istream::sentry::sentry
    10.0%   10.0%  [libstdc++.so.6]
```

(trimmed: the second run's repeated first line is left out.)

- same answer, and the unique count went from about **700 ms to 3 ms**
- the whole run is now so short that only **10 samples** were taken: far too few to trust the percentages
- even so, `parse` (an `istringstream` per line) is now the biggest box: the next hotspot

---

## The same with perf

On a machine where you may use `perf` (as root: `sysctl kernel.perf_event_paranoid=1`), this script does the whole workflow. It was not run here, so there is no output to show.

```sh run_perf.sh
#!/bin/sh
# tools02: the same profile with perf, for a machine where you may use perf
# (NOT run on the VPS: perf_event_paranoid is 4 there and the nightly has no root).
# Needs: perf (linux-tools-$(uname -r)), and Brendan Gregg's FlameGraph scripts
#   git clone https://github.com/brendangregg/FlameGraph
# Allow perf for your user until reboot (as root):  sysctl kernel.perf_event_paranoid=1
set -x
g++ -O2 -g -fno-omit-frame-pointer -o logstats logstats.cpp

# counters: task-clock, context switches, cycles, instructions, branches, ...
perf stat ./logstats 100000 slow

# sample call stacks at 999 Hz (frame pointers; --call-graph dwarf also works without them)
perf record -F 999 -g -o perf.data ./logstats 100000 slow
perf report -i perf.data --stdio --children | head -40

# flame graph: perf script -> fold the stacks -> SVG
perf script -i perf.data > out.perf
FlameGraph/stackcollapse-perf.pl out.perf > out.folded
FlameGraph/flamegraph.pl out.folded > slow.svg

rm -f logstats perf.data perf.data.old out.perf
```

---

## Cheat sheet

- **sampling** (perf, our sampler): interrupt regularly, record the stack; low overhead, statistical
- **instrumentation** (callgrind): count everything exactly; 10x to 100x slower
- profile what you ship: `-O2 -g`, plus `-fno-omit-frame-pointer` (or `perf record --call-graph dwarf`)
- `perf stat` counts, `perf record -g` samples, `perf report --children` summarises, `perf script` feeds flame graphs
- `perf_event_paranoid` decides who may use perf; lowering it needs root
- **self** = time in the function itself, **children** = time with everything it calls
- a flame graph's widest box is where the time goes; fix it, measure again, then look at the next one
- too few samples tell you nothing: profile a longer run

Next: **net02**, TCP in depth.
