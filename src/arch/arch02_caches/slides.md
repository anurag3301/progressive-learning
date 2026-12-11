<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux machine with **gcc** (these outputs: **gcc 13.3**, Ubuntu 24.04), **valgrind** (for `cachegrind`), and `taskset` from util-linux. The outputs are from the video's laptop, an **Intel Core Ultra 7 265H**; every test is pinned to CPU 0, a performance core there.

```sh
gcc --version | head -1
lscpu | grep -E 'Model name|L1d|L2|L3'
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
Model name:                              Intel(R) Core(TM) Ultra 7 265H
L1d cache:                               480 KiB (12 instances)
L2 cache:                                28 MiB (9 instances)
L3 cache:                                24 MiB (1 instance)
```

The demo's `run.sh` echoes each command as `+ ...` (`set -x`); those trace lines are left out on every slide. Your timings will differ: compare ratios and where the steps are.

---

## Ask the kernel for the cache geometry

`lscpu` sums the private caches over all cores (of two kinds here). sysfs describes the caches of one CPU:

```sh
(set +x; for i in 0 1 2 3; do d=/sys/devices/system/cpu/cpu0/cache/index$i; echo "L$(cat $d/level) $(cat $d/type): $(cat $d/size), $(cat $d/ways_of_associativity) ways, $(cat $d/number_of_sets) sets, $(cat $d/coherency_line_size)-byte lines"; done)
getconf LEVEL1_DCACHE_LINESIZE
```

```output
L1 Data: 48K, 12 ways, 64 sets, 64-byte lines
L1 Instruction: 64K, 16 ways, 64 sets, 64-byte lines
L2 Unified: 3072K, 12 ways, 4096 sets, 64-byte lines
L3 Unified: 24576K, 12 ways, 32768 sets, 64-byte lines
64
```

- every level moves **64-byte lines**
- L1d: 64 sets x 12 ways x 64 bytes = 48 KiB; addresses 4096 bytes apart land in the **same set**
- write down your own numbers: the later slides' cliffs sit at these sizes

---

## Rows vs columns: same work, same data

```c rowcol.c
// Sum an N x N int matrix, row by row and column by column. Same work, same data.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

__attribute__((noinline)) long sum_rows(const int *a, int n) {
    long s = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            s += a[(size_t)i * n + j];
    return s;
}

__attribute__((noinline)) long sum_cols(const int *a, int n) {
    long s = 0;
    for (int j = 0; j < n; j++)
        for (int i = 0; i < n; i++)
            s += a[(size_t)i * n + j];
    return s;
}

static volatile long sink;

static double best(long (*f)(const int *, int), const int *a, int n, int reps) {
    double b = 1e9;
    for (int k = 0; k < 5; k++) {
        double t0 = now();
        for (int r = 0; r < reps; r++) sink = f(a, n);
        double t = (now() - t0) / reps;
        if (t < b) b = t;
    }
    return b;
}

int main(int argc, char **argv) {
    printf("%6s %9s %12s %12s %12s %7s\n", "N", "matrix", "rows ms", "cols ms", "cols ns/el", "ratio");
    for (int ai = 1; ai < argc; ai++) {
        int n = atoi(argv[ai]);
        size_t total = (size_t)n * n;
        int *a = malloc(total * sizeof(int));
        for (size_t i = 0; i < total; i++) a[i] = (int)(i & 7);
        int reps = (int)(64000000 / total);
        if (reps < 1) reps = 1;
        double tr = best(sum_rows, a, n, reps);
        double tc = best(sum_cols, a, n, reps);
        printf("%6d %6zu KiB %12.3f %12.3f %12.2f %6.1fx\n", n, total * 4 / 1024,
               tr * 1e3, tc * 1e3, tc / total * 1e9, tc / tr);
        free(a);
    }
    return 0;
}
```

---

## Columns are up to 50x slower

```sh
gcc -O2 -Wall rowcol.c -o rowcol
taskset -c 0 ./rowcol 256 1024 4096 8192
```

```output
     N    matrix      rows ms      cols ms   cols ns/el   ratio
   256    256 KiB        0.013        0.034         0.52    2.6x
  1024   4096 KiB        0.218        4.147         3.95   19.1x
  4096  65536 KiB       14.494      163.065         9.72   11.3x
  8192 262144 KiB       52.968     2716.984        40.49   51.3x
```

- rows walk memory in order: every 64-byte line gives 16 ints
- columns jump a whole row per step: one line fetched for one int
- the gap grows once the matrix no longer fits in a cache (2.6x when it fits in L2, 51x at 256 MiB)

---

## A power-of-two row is the worst case

```sh
taskset -c 0 ./rowcol 1000 1024 1025
```

```output
     N    matrix      rows ms      cols ms   cols ns/el   ratio
  1000   3906 KiB        0.445        0.776         0.78    1.7x
  1024   4096 KiB        0.472        4.798         4.58   10.2x
  1025   4104 KiB        0.466        0.790         0.75    1.7x
```

- at N = 1024 a column step is 4096 bytes = 64 sets x 64 bytes: every element of a column maps to **one L1 set**
- only 12 lines fit in that set, so the column evicts itself before the neighbouring ints are used
- one extra int per row (1025) spreads the lines over all sets: about 6x faster on a bigger matrix. That is **padding**

---

## What the compiler made of it

```c cgmat.c
// One pass over a 1024 x 1024 int matrix (4 MiB), for cachegrind: rows or cols.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define N 1024

__attribute__((noinline)) long sum_rows(const int *a) {
    long s = 0;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            s += a[i * N + j];
    return s;
}

__attribute__((noinline)) long sum_cols(const int *a) {
    long s = 0;
    for (int j = 0; j < N; j++)
        for (int i = 0; i < N; i++)
            s += a[i * N + j];
    return s;
}

int main(int argc, char **argv) {
    int *a = malloc(N * N * sizeof(int));
    for (int i = 0; i < N * N; i++) a[i] = 1;
    long s = argc > 1 && strcmp(argv[1], "cols") == 0 ? sum_cols(a) : sum_rows(a);
    printf("sum = %ld\n", s);
    return 0;
}
```

```sh
gcc -O2 -Wall cgmat.c -o cgmat
objdump -d --no-addresses --disassemble=sum_cols cgmat | grep -E 'movslq|add +\$0x1000'
```

```output
	48 63 08             	movslq (%rax),%rcx
	48 05 00 10 00 00    	add    $0x1000,%rax
```

One load, then `add $0x1000`: the pointer moves 4096 bytes, one row of 1024 ints, per step. gcc kept our loop order.

---

## -O3 can swap the loops (sometimes)

```sh
gcc -O2 -fopt-info-loop-optimized cgmat.c -o cgmat_o2 2>&1 | grep -c interchanged
gcc -O3 -fopt-info-loop-optimized cgmat.c -o cgmat_o3 2>&1 | grep interchanged
```

```output
0
cgmat.c:18:23: optimized: loops interchanged in loop nest
```

- `-O2`: no loop interchange; `-O3`: gcc swaps the loops of `sum_cols`
- here `N` is a compile-time constant; in `rowcol.c` it is only known at run time
- don't count on it: write the loop with the last index changing fastest

---

## cachegrind counts the misses

cachegrind **simulates** a cache; we give it this laptop's L1d (48 KiB, 12 ways, 64-byte lines) and a 24 MiB last level. It has no prefetcher, so use it for counting, not timing.

```sh
for m in rows cols; do
  valgrind --tool=cachegrind --cache-sim=yes --D1=49152,12,64 --LL=25165824,12,64 --cachegrind-out-file=cg.$m ./cgmat $m 2>&1 | grep -E 'D refs|D1  misses'
  cg_annotate --show=Dr,D1mr cg.$m | grep -E "sum_(rows|cols)$"
done
```

```output
==44987== D refs:          570,368  (295,919 rd   + 274,449 wr)
==44987== D1  misses:      132,730  ( 66,790 rd   +  65,940 wr)
  262,145 (88.6%)        65,538 (98.1%)           sum_rows
==44991== D refs:        1,356,800  (1,082,351 rd   + 274,449 wr)
==44991== D1  misses:    1,115,769  (1,049,829 rd   +  65,940 wr)
  1,048,577 (96.9%)        1,048,577 (99.9%)           sum_cols
```

- columns: data reads (`Dr`) and L1 read misses (`D1mr`) for `sum_cols`
- `sum_rows`: 65,538 misses for 1 Mi ints, one per 16-int line
- `sum_cols`: 1,048,577 misses, **every read misses**: 16x more

---

## Stride: you pay per line, not per int

```c stride.c
// Touch every s-th int of a 64 MiB array. One cache line holds 16 ints.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    size_t n = 16u << 20;                       /* 16 Mi ints = 64 MiB */
    int *a = malloc(n * sizeof(int));
    for (size_t i = 0; i < n; i++) a[i] = 1;
    printf("%7s %8s %10s %10s %10s\n", "stride", "bytes", "accesses", "best ms", "ns/access");
    for (size_t s = 1; s <= 256; s *= 2) {
        double b = 1e9;
        for (int k = 0; k < 7; k++) {
            double t0 = now();
            for (size_t i = 0; i < n; i += s) a[i] *= 3;
            double t = now() - t0;
            if (t < b) b = t;
        }
        printf("%7zu %8zu %10zu %10.2f %10.2f\n", s, s * 4, n / s, b * 1e3, b / (n / s) * 1e9);
    }
    printf("check %d\n", a[0] & 1);
    return 0;
}
```

```sh
gcc -O2 -Wall stride.c -o stride
taskset -c 0 ./stride
```

```output
 stride    bytes   accesses    best ms  ns/access
      1        4   16777216       7.49       0.45
      2        8    8388608       4.64       0.55
      4       16    4194304       3.12       0.74
      8       32    2097152       2.74       1.31
     16       64    1048576       2.28       2.18
     32      128     524288       1.96       3.73
     64      256     262144       1.73       6.58
    128      512     131072       1.52      11.58
    256     1024      65536       1.08      16.43
check 1
```

- stride 1 to 16: 16x fewer accesses, but only about 3x less time; every line is still fetched
- past stride 16 (one int per line) the time falls slowly: now lines are skipped, and pages start to matter

---

## The latency ladder: pointer chasing

```c chase.c
// Pointer chasing: every load needs the previous one, so we measure latency.
// Nodes are one cache line (64 bytes) apart, linked in a random cycle (Sattolo),
// so the hardware prefetcher cannot guess the next address.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <string.h>
#include <sys/mman.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static uint64_t rng = 88172645463325252ull;
static uint64_t xorshift(void) {
    rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17;
    return rng;
}

int main(int argc, char **argv) {
    int huge = argc > 1 && strcmp(argv[1], "huge") == 0;     /* ask for 2 MiB pages */
    printf("%-12s %10s   (%s pages)\n", "working set", "ns / load", huge ? "2 MiB" : "4 KiB");
    static const size_t sizes[] = {4, 8, 16, 32, 48, 64, 128, 256, 512, 1024, 2048, 3072, 4096, 8192,
                                   16384, 24576, 32768, 65536, 131072, 262144, 524288};
    for (size_t si = 0; si < sizeof sizes / sizeof *sizes; si++) {
        size_t kib = sizes[si];
        size_t lines = kib * 1024 / 64;
        char *buf = aligned_alloc(huge ? 2u << 20 : 64, (lines * 64 + (2u << 20) - 1) & ~((size_t)(2u << 20) - 1));
        if (huge) madvise(buf, lines * 64, MADV_HUGEPAGE);
        size_t *perm = malloc(lines * sizeof(size_t));
        for (size_t i = 0; i < lines; i++) perm[i] = i;
        for (size_t i = lines - 1; i > 0; i--) {        /* Sattolo: one single cycle */
            size_t j = xorshift() % i;
            size_t t = perm[i]; perm[i] = perm[j]; perm[j] = t;
        }
        for (size_t i = 0; i < lines; i++)
            *(void **)(buf + perm[i] * 64) = buf + perm[(i + 1) % lines] * 64;
        void *p = buf + perm[0] * 64;
        size_t loads = kib <= 8192 ? 20u << 20 : 4u << 20;
        for (size_t i = 0; i < lines && i < loads; i++) p = *(void **)p;   /* warm up */
        double b = 1e9;
        for (int k = 0; k < 5; k++) {
            double t0 = now();
            for (size_t i = 0; i < loads; i++) p = *(void **)p;
            double t = now() - t0;
            if (t < b) b = t;
        }
        printf("%8zu KiB %10.2f%s\n", kib, b / loads * 1e9, (uintptr_t)p == 1 ? " " : "");
        free(buf); free(perm);
    }
    return 0;
}
```

---

## One step per cache level

```sh
gcc -O2 -Wall chase.c -o chase
taskset -c 0 ./chase
```

```output
working set   ns / load   (4 KiB pages)
       4 KiB       1.75
       8 KiB       1.75
      16 KiB       1.75
      32 KiB       1.75
      48 KiB       1.76
      64 KiB       3.92
     128 KiB       3.95
     256 KiB       6.23
     512 KiB       7.46
    1024 KiB       8.97
    2048 KiB      11.18
    3072 KiB      16.93
    4096 KiB      23.15
    8192 KiB      31.31
   16384 KiB      42.77
   24576 KiB     151.09
   32768 KiB     279.43
   65536 KiB     391.42
  131072 KiB     447.52
  262144 KiB     444.14
  524288 KiB     455.47
```

- up to **48 KiB** (the L1d size): 1.75 ns per load
- 64 KiB to 3 MiB: L2, from 3.9 ns creeping up to 17 ns
- 4 to 16 MiB: L3, tens of ns; from 24 MiB on: DRAM, hundreds of ns (about 450 here)
- each step down costs several times more than the one above it

---

## Huge pages flatten the creep

```sh
taskset -c 0 ./chase huge
```

```output
working set   ns / load   (2 MiB pages)
       4 KiB       1.75
       8 KiB       1.75
      16 KiB       1.75
      32 KiB       1.75
      48 KiB       1.75
      64 KiB       3.92
     128 KiB       3.93
     256 KiB       6.68
     512 KiB       7.42
    1024 KiB       8.95
    2048 KiB       7.44
    3072 KiB      13.15
    4096 KiB      22.49
    8192 KiB      26.45
   16384 KiB      28.74
   24576 KiB      58.92
   32768 KiB     248.19
   65536 KiB     335.36
  131072 KiB     380.45
  262144 KiB     385.52
  524288 KiB     401.41
```

- `madvise(MADV_HUGEPAGE)` asks for 2 MiB pages: far fewer address translations to cache in the TLB
- L1 and L2 numbers do not move; 2 MiB falls from 11.2 to 7.4 ns, 24 MiB from 151 to 59 ns
- the caches are the same, only the translation got cheaper: that is the next video

---

## Conflict misses: 13 lines in one set

```c conflict.c
// Chase K lines laid out `stride` bytes apart. With stride 4096 every line maps to the
// same L1 set (64 sets x 64 bytes = 4096), so more than 12 of them cannot all stay in L1.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static double chase(size_t stride, int k) {
    char *buf = aligned_alloc(4096, stride * (size_t)k + 4096);
    for (int i = 0; i < k; i++)
        *(void **)(buf + i * stride) = buf + ((i + 1) % k) * stride;
    void *p = buf;
    size_t loads = 50u << 20;
    for (int i = 0; i < 1000; i++) p = *(void **)p;
    double b = 1e9;
    for (int r = 0; r < 5; r++) {
        double t0 = now();
        for (size_t i = 0; i < loads; i++) p = *(void **)p;
        double t = now() - t0;
        if (t < b) b = t;
    }
    free(buf);
    return b / loads * 1e9 + ((uintptr_t)p == 1 ? 1e-12 : 0);
}

int main(void) {
    printf("%7s %18s %18s\n", "lines", "stride 4096 (ns)", "stride 4160 (ns)");
    int ks[] = {4, 8, 12, 13, 16, 24, 32, 64};
    for (int i = 0; i < 8; i++)
        printf("%7d %18.2f %18.2f\n", ks[i], chase(4096, ks[i]), chase(4160, ks[i]));
    return 0;
}
```

```sh
gcc -O2 -Wall conflict.c -o conflict
taskset -c 0 ./conflict
```

```output
  lines   stride 4096 (ns)   stride 4160 (ns)
      4               1.75               1.75
      8               1.75               1.75
     12               1.84               1.75
     13               3.93               1.75
     16               3.86               1.61
     24               3.69               1.75
     32               1.81               1.75
     64               4.68               1.75
```

- stride 4160 (one extra line): always 1.75 ns, an L1 hit
- stride 4096: fast up to **12 lines**, L2 latency from **13**: exactly the 12 ways, with only 832 bytes of data
- the 32-line row is fast again; the video could not explain it either
- on a CPU with a different L1 (e.g. 8 ways), the cliff moves

---

## The prefetcher: order matters

```c seqrand.c
// Same 64 MiB, same number of loads, independent of each other. Only the ORDER differs.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    size_t n = 16u << 20;
    int *a = malloc(n * sizeof(int));
    uint32_t *idx = malloc(n * sizeof(uint32_t));
    for (size_t i = 0; i < n; i++) { a[i] = 1; idx[i] = (uint32_t)i; }
    uint64_t r = 88172645463325252ull;
    printf("%-12s %10s\n", "order", "best ms");
    for (int mode = 0; mode < 2; mode++) {
        if (mode == 1)                                     /* Fisher-Yates shuffle */
            for (size_t i = n - 1; i > 0; i--) {
                r ^= r << 13; r ^= r >> 7; r ^= r << 17;
                size_t j = r % (i + 1);
                uint32_t t = idx[i]; idx[i] = idx[j]; idx[j] = t;
            }
        double b = 1e9;
        long s = 0;
        for (int k = 0; k < 5; k++) {
            double t0 = now();
            for (size_t i = 0; i < n; i++) s += a[idx[i]];
            double t = now() - t0;
            if (t < b) b = t;
        }
        printf("%-12s %10.1f%s\n", mode ? "random" : "sequential", b * 1e3, s == 12345 ? "!" : "");
    }
    return 0;
}
```

```sh
gcc -O2 -Wall seqrand.c -o seqrand
taskset -c 0 ./seqrand
```

```output
order           best ms
sequential         11.3
random            227.0
```

- same 16 Mi loads, only the order differs: random is **20x slower**
- sequential lines are fetched by the hardware prefetcher before they are needed
- random is still only about 13 ns per load, far below DRAM latency: independent misses overlap (a linked list cannot do that)

---

## Array of structs vs struct of arrays

```c aos.c
// Array of structs vs struct of arrays: sum one field of 4 Mi particles.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

struct particle { float x, y, z, vx, vy, vz; int id; char name[36]; };   /* 64 bytes */

#define N (4u << 20)

__attribute__((noinline)) float sum_aos(const struct particle *p) {
    float s = 0;
    for (size_t i = 0; i < N; i++) s += p[i].x;
    return s;
}
__attribute__((noinline)) float sum_soa(const float *x) {
    float s = 0;
    for (size_t i = 0; i < N; i++) s += x[i];
    return s;
}

int main(void) {
    struct particle *p = calloc(N, sizeof *p);
    float *x = calloc(N, sizeof *x);
    for (size_t i = 0; i < N; i++) { p[i].x = 1; x[i] = 1; }
    printf("sizeof(struct particle) = %zu\n", sizeof(struct particle));
    double ba = 1e9, bs = 1e9;
    volatile float sink;
    for (int k = 0; k < 7; k++) {
        double t0 = now(); sink = sum_aos(p); double t1 = now(); sink = sum_soa(x); double t2 = now();
        if (t1 - t0 < ba) ba = t1 - t0;
        if (t2 - t1 < bs) bs = t2 - t1;
    }
    printf("(sink %g)\n", (double)sink);
    printf("AoS: %7.2f ms   (reads 256 MiB of lines)\n", ba * 1e3);
    printf("SoA: %7.2f ms   (reads  16 MiB)\n", bs * 1e3);
    return 0;
}
```

```sh
gcc -O2 -Wall aos.c -o aos
taskset -c 0 ./aos
rm -f rowcol cgmat cgmat_o2 cgmat_o3 stride chase conflict seqrand aos cg.rows cg.cols
```

```output
sizeof(struct particle) = 64
(sink 4.1943e+06)
AoS:   17.37 ms   (reads 256 MiB of lines)
SoA:    3.84 ms   (reads  16 MiB)
```

- AoS: each `x` sits in its own 64-byte line, and 4 of the 64 bytes are used
- SoA: 16 `x` values per line, 16x less data, **4.5x faster** here
- not 16x: the faster loop is probably limited by its chain of dependent float adds (not verified in the video)

---

## Cheat sheet

- caches move **64-byte lines**; an address splits into offset, set index and tag; each set holds a fixed number of **ways**
- latency ladder (this laptop): L1 about 1.75 ns, L2 a few ns, L3 tens, DRAM hundreds
- walk memory in order: in C, row by row, last index fastest
- you pay per **line** touched, not per byte used: keep hot data together (struct of arrays, hot/cold split)
- power-of-two strides (4096 bytes) hit one set: **pad** the row
- the prefetcher loves sequential access; dependent random loads (linked lists) defeat it and cannot overlap
- huge pages cut translation cost for large working sets
- count misses with `cachegrind`, decide with a timer; `-O3` may interchange loops, but don't rely on it

Next: **arch03**, virtual memory, page tables and the TLB.
