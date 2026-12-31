## What you need

A Linux machine with gcc, and transparent huge pages switched to `madvise` or `always`. Outputs are from Ubuntu 24.04, kernel 6.8, **gcc 13.3**.

- all timings were measured on a small VPS (a virtual machine with 653 MB RAM), so expect other numbers
- the program is one file, `walk.c`

---

## What does your machine offer?

```sh
getconf PAGESIZE
cat /sys/kernel/mm/transparent_hugepage/enabled
cat /sys/kernel/mm/transparent_hugepage/hpage_pmd_size
```

```output
4096
```

```output
always [madvise] never
```

```output
2097152
```

- a normal page is 4096 bytes, a huge page is 2097152 bytes (2 MiB): 512 times more
- the word in brackets is the active setting. `madvise` means: only for programs that ask

---

## The treasure hunt

```c walk.c
// arch11: hop through memory in random order, with small pages or with huge ones.
//   ./walk MB small|huge          one stop in every 4 KiB page
//   ./walk MB small|huge all      a stop in every 64-byte line
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <time.h>

#define HUGE (2ul << 20)

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static size_t rnd(void) {                       // xorshift: a small random generator
    static uint64_t x = 88172645463325252ull;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    return x;
}

static long huge_mb(void) {                     // how much of us really is in huge pages?
    FILE *f = fopen("/proc/self/smaps_rollup", "r");
    char line[256];
    long kb = 0;
    while (f && fgets(line, sizeof line, f))
        if (sscanf(line, "AnonHugePages: %ld", &kb) == 1) break;
    if (f) fclose(f);
    return kb / 1024;
}

int main(int argc, char **argv) {
    size_t len = strtoul(argc > 1 ? argv[1] : "64", 0, 10) << 20;
    int huge = argc > 2 && !strcmp(argv[2], "huge");

    // book the memory, starting at a multiple of 2 MiB
    char *raw = mmap(0, len + HUGE, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (raw == MAP_FAILED) return 1;
    char *mem = (char *)(((uintptr_t)raw + HUGE - 1) & ~(HUGE - 1));

    madvise(mem, len, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);

    struct rusage r0, r1;
    getrusage(RUSAGE_SELF, &r0);
    double t0 = now();
    memset(mem, 1, len);                        // touch everything once
    double touch = now() - t0;
    getrusage(RUSAGE_SELF, &r1);

    // a treasure hunt: every stop holds the place of the next one
    size_t step = argc > 3 ? 64 : 4096, n = len / step;
    size_t *place = malloc(n * sizeof *place);
    for (size_t i = 0; i < n; i++)              // in every page, stop at another line
        place[i] = i * step + (step == 4096 ? i % 64 * 64 : 0);
    for (size_t i = n - 1; i > 0; i--) {        // shuffle the stops
        size_t j = rnd() % (i + 1), t = place[i];
        place[i] = place[j]; place[j] = t;
    }
    for (size_t i = 0; i < n; i++) *(size_t *)(mem + place[i]) = place[(i + 1) % n];

    size_t hops = 2000000, at = place[0];
    double best = 1e9;
    for (int round = 0; round < 5; round++) {
        double s = now();
        for (size_t i = 0; i < hops; i++) at = *(size_t *)(mem + at);
        double d = now() - s;
        if (d < best) best = d;
    }

    printf("%3zu MB %-5s  huge: %3ld MB  faults: %6ld  first touch: %4.0f ms  one hop: %5.1f ns%s\n",
           len >> 20, huge ? "huge" : "small", huge_mb(), r1.ru_minflt - r0.ru_minflt,
           touch * 1e3, best / hops * 1e9, at == len ? "!" : "");      // using at keeps the loop alive
    free(place);
}
```

- every stop holds the place of the next one, so the CPU can't guess ahead
- in each page it uses a different 64-byte line, so the stops don't all fight over the same cache sets
- `madvise` comes **before** the `memset`, the first touch
- the memory starts at a multiple of 2 MiB, because a huge page has to
- `AnonHugePages` in `/proc/self/smaps_rollup` tells how much really is in huge pages

---

## Small pages and huge pages

```sh
gcc -O2 -Wall -Wextra walk.c -o walk
./walk 16 small
./walk 16 huge
```

```output
 16 MB small  huge:   0 MB  faults:   4099  first touch:   28 ms  one hop:  59.1 ns
```

```output
 16 MB huge   huge:  16 MB  faults:     11  first touch:   17 ms  one hop:  33.5 ns
```

- 16 MB are 4096 small pages, but only 8 huge ones
- fewer page faults too: Linux hands out 2 MiB at once

---

## Again, to see the noise

```sh
for i in 1 2 3; do ./walk 16 small; ./walk 16 huge; done
```

```output
 16 MB small  huge:   0 MB  faults:   4099  first touch:   21 ms  one hop:  62.1 ns
 16 MB huge   huge:  16 MB  faults:     11  first touch:    6 ms  one hop:  31.0 ns
 16 MB small  huge:   0 MB  faults:   4099  first touch:   13 ms  one hop:  54.5 ns
 16 MB huge   huge:  16 MB  faults:     11  first touch:    6 ms  one hop:  30.8 ns
 16 MB small  huge:   0 MB  faults:   4099  first touch:   14 ms  one hop:  49.4 ns
 16 MB huge   huge:  16 MB  faults:     11  first touch:   10 ms  one hop:  29.1 ns
```

- the numbers move, but huge pages win each time

---

## From little memory to more

```sh
for mb in 1 4 8 16; do ./walk $mb small; done
for mb in 2 4 8 16; do ./walk $mb huge; done
```

```output
  1 MB small  huge:   0 MB  faults:    259  first touch:    1 ms  one hop:   4.9 ns
  4 MB small  huge:   0 MB  faults:   1027  first touch:    3 ms  one hop:   7.5 ns
  8 MB small  huge:   0 MB  faults:   2051  first touch:    6 ms  one hop:  22.3 ns
 16 MB small  huge:   0 MB  faults:   4099  first touch:   15 ms  one hop:  49.4 ns
```

```output
  2 MB huge   huge:   2 MB  faults:      4  first touch:    1 ms  one hop:   5.5 ns
  4 MB huge   huge:   4 MB  faults:      5  first touch:    1 ms  one hop:   8.5 ns
  8 MB huge   huge:   8 MB  faults:      7  first touch:    3 ms  one hop:  16.0 ns
 16 MB huge   huge:  16 MB  faults:     11  first touch:    6 ms  one hop:  29.3 ns
```

- this CPU generation has a second-level TLB with 1536 entries: about 6 MB of small pages
- with small pages, the big step comes between 4 and 8 MB
- the hops get slower with huge pages too: that part is the data caches, not the TLB

---

## Asking is not getting

```sh
./walk 128 small all
./walk 128 huge all
```

```output
128 MB small  huge:   0 MB  faults:  32771  first touch:  150 ms  one hop: 144.0 ns
```

```output
128 MB huge   huge:  32 MB  faults:  24595  first touch:  108 ms  one hop: 136.4 ns
```

- we asked for 128 MB in huge pages and got 32 MB, without any error
- a huge page needs 2 MiB of free physical memory in one piece
- `all` stops in every 64-byte line. Here most of the time is the trip to main memory, so the gain is small

---

## Cheat sheet

- TLB: a small table with recent page translations
- TLB reach = entries x page size
- `madvise(p, len, MADV_HUGEPAGE)`: a wish, not an order
- ask before the first touch, on memory aligned to 2 MiB
- check with `AnonHugePages` in `/proc/PID/smaps_rollup`
- good for random access in a lot of memory, not for small or sequential work
- always measure before and after, more than once

Next: **arch12_out_of_order**, the CPU runs what's ready first
