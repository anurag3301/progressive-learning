<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c   source file (the word after the language is its path relative to demo/)
  ```sh         commands to type
  ```output     what they printed (real, from demo/out.txt)
-->

---

## What you need

**gcc**, **clang** (only for its remarks) and **objdump** on x86-64 Linux. Measured on a small VPS (2 vCPU Xeon E5-2680 v4, Ubuntu 24.04).

```sh
gcc --version | head -1
clang --version | head -1
grep -owE 'sse2|avx|avx2|fma|avx512f' /proc/cpuinfo | sort -u
```

```output
$ gcc --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0

$ clang --version | head -1
Ubuntu clang version 18.1.3 (1ubuntu1)

$ grep -owE 'sse2|avx|avx2|fma|avx512f' /proc/cpuinfo | sort -u
avx
avx2
fma
sse2
```

- The third command shows which vector extensions the CPU has: here SSE2 and AVX2, no AVX-512.
- `run.sh` runs every command below in order.

---

## kernels.c: the loops

```c kernels.c
// kernels.c: small loops. Some can be vectorized, some cannot.
#include "kernels.h"

void add(float *restrict a, const float *restrict b,
         const float *restrict c, int n) {
    for (int i = 0; i < n; i++)          // independent steps
        a[i] = b[i] + c[i];
}

void add1024(float *restrict a, const float *restrict b,
             const float *restrict c) {
    for (int i = 0; i < 1024; i++)       // the same, n is known
        a[i] = b[i] + c[i];
}

void add_u8(uint8_t *restrict a, const uint8_t *restrict b,
            const uint8_t *restrict c, int n) {
    for (int i = 0; i < n; i++)          // 1-byte elements
        a[i] = b[i] + c[i];
}

void mul(float *a, const float *b, int n) {
    for (int i = 0; i < n; i++)          // a and b may overlap
        a[i] *= b[i];
}

void clamp(float *a, int n, float hi) {
    for (int i = 0; i < n; i++)          // stores only sometimes
        if (a[i] > hi)
            a[i] = hi;
}

void clamp_all(float *a, int n, float hi) {
    for (int i = 0; i < n; i++)          // stores always
        a[i] = a[i] > hi ? hi : a[i];
}

int sum_int(const int *a, int n) {
    int s = 0;
    for (int i = 0; i < n; i++)          // integer reduction
        s += a[i];
    return s;
}

float sum_float(const float *a, int n) {
    float s = 0;
    for (int i = 0; i < n; i++)          // float reduction
        s += a[i];
    return s;
}

void prefix(float *a, int n) {
    for (int i = 1; i < n; i++)          // needs the step before
        a[i] += a[i - 1];
}

int find(const int *a, int n, int x) {
    for (int i = 0; i < n; i++)          // may stop early
        if (a[i] == x)
            return i;
    return -1;
}

void apply(float *a, int n) {
    for (int i = 0; i < n; i++)          // unknown function
        a[i] = other(a[i]);
}
```

```c kernels.h
// kernels.h
#include <stdint.h>
void add(float *restrict a, const float *restrict b, const float *restrict c, int n);
void add1024(float *restrict a, const float *restrict b, const float *restrict c);
void add_u8(uint8_t *restrict a, const uint8_t *restrict b, const uint8_t *restrict c, int n);
void mul(float *a, const float *b, int n);
void clamp(float *a, int n, float hi);
void clamp_all(float *a, int n, float hi);
int sum_int(const int *a, int n);
float sum_float(const float *a, int n);
void prefix(float *a, int n);
int find(const int *a, int n, int x);
void apply(float *a, int n);
float other(float x);
```

- All loops of the video in one file, compiled several times with different options.
- `restrict` promises that the arrays do not overlap.

---

## The scalar loop

```sh
gcc -O2 -fno-tree-vectorize -c kernels.c -o scalar.o
objdump -d --no-show-raw-insn --disassemble=add scalar.o | grep '^ '
```

```output
$ gcc -O2 -fno-tree-vectorize -c kernels.c -o scalar.o

$ objdump -d --no-show-raw-insn --disassemble=add scalar.o | grep '^ '
   0:	endbr64
   4:	test   %ecx,%ecx
   6:	jle    30 <add+0x30>
   8:	movslq %ecx,%rcx
   b:	xor    %eax,%eax
   d:	shl    $0x2,%rcx
  11:	nopl   0x0(%rax)
  18:	movss  (%rsi,%rax,1),%xmm0
  1d:	addss  (%rdx,%rax,1),%xmm0
  22:	movss  %xmm0,(%rdi,%rax,1)
  27:	add    $0x4,%rax
  2b:	cmp    %rax,%rcx
  2e:	jne    18 <add+0x18>
  30:	ret
```

- `movss` / `addss`: **s**calar **s**ingle, one float at a time.
- The index moves by 4 bytes per round.

---

## The vector loop

The first 17 instructions of `add` with AVX2; the code for the leftovers follows after them.

```sh
gcc -O3 -mavx2 -c kernels.c -o avx2.o
objdump -d --no-show-raw-insn --disassemble=add avx2.o | grep '^ ' | head -17
```

```output
$ gcc -O3 -mavx2 -c kernels.c -o avx2.o

$ objdump -d --no-show-raw-insn --disassemble=add avx2.o | grep '^ ' | head -17
   0:	endbr64
   4:	test   %ecx,%ecx
   6:	jle    d7 <add+0xd7>
   c:	lea    -0x1(%rcx),%eax
   f:	cmp    $0x6,%eax
  12:	jbe    e4 <add+0xe4>
  18:	mov    %ecx,%r8d
  1b:	xor    %eax,%eax
  1d:	shr    $0x3,%r8d
  21:	shl    $0x5,%r8
  25:	nopl   (%rax)
  28:	vmovups (%rsi,%rax,1),%ymm1
  2d:	vaddps (%rdx,%rax,1),%ymm1,%ymm0
  32:	vmovups %ymm0,(%rdi,%rax,1)
  37:	add    $0x20,%rax
  3b:	cmp    %rax,%r8
  3e:	jne    28 <add+0x28>
```

- `vaddps` on `ymm`: **p**acked **s**ingle, 8 floats at a time. The index moves by 0x20 = 32 bytes.
- The lines before the loop compute `n / 8` rounds and send short arrays to the scalar code.

---

## bench.c: time them

Nanoseconds per 1000 elements, best of 200 batches, arrays in the L1 cache.

```c bench.c
// bench.c: time the kernels on 2048 elements (fits in the L1 cache).
// ns per 1000 elements, best of 200 batches.
#include "kernels.h"
#include <stdio.h>
#include <time.h>

enum { N = 2048, INNER = 100, BATCHES = 200 };
static float fa[N], fb[N], fc[N];
static int ia[N];
static uint8_t ua[N], ub[N], uc[N];
static volatile float fsink;
static volatile int isink;

float other(float x) { return x * 0.5f; }

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

#define BENCH(name, call) do {                                 \
        double best = 1e18;                                    \
        for (int b = 0; b < BATCHES; b++) {                    \
            double t = now_ns();                               \
            for (int k = 0; k < INNER; k++) { call; }          \
            t = now_ns() - t;                                  \
            if (t < best) best = t;                            \
        }                                                      \
        printf("%-10s %6.0f\n", name, best / INNER / N * 1000);\
    } while (0)

int main(void) {
    for (int i = 0; i < N; i++) {
        fa[i] = fb[i] = 1.0f + i % 7 * 1e-7f;
        fc[i] = 1.0f;
        ia[i] = ub[i] = uc[i] = i % 100;
    }
    BENCH("add", add(fa, fb, fc, N));
    BENCH("add_u8", add_u8(ua, ub, uc, N));
    BENCH("mul", mul(fc, fb, N));
    BENCH("clamp", clamp(fa, N, 1.5f));
    BENCH("clamp_all", clamp_all(fa, N, 1.5f));
    BENCH("sum_int", isink = sum_int(ia, N));
    BENCH("sum_float", fsink = sum_float(fa, N));
    BENCH("find", isink = find(ia, N, -1));
    return 0;
}
```

```sh
gcc -O2 -fno-tree-vectorize bench.c kernels.c -o b_scalar && ./b_scalar
gcc -O2 bench.c kernels.c -o b_o2 && ./b_o2
gcc -O3 bench.c kernels.c -o b_o3 && ./b_o3
gcc -O3 -mavx2 bench.c kernels.c -o b_avx2 && ./b_avx2
```

---

## Results

```output
$ gcc -O2 -fno-tree-vectorize bench.c kernels.c -o b_scalar && ./b_scalar
add           630
add_u8        640
mul           630
clamp         839
clamp_all     531
sum_int       539
sum_float    1229
find          423

$ gcc -O2 bench.c kernels.c -o b_o2 && ./b_o2
add           630
add_u8        638
mul           631
clamp         839
clamp_all     531
sum_int       539
sum_float    1229
find          423

$ gcc -O3 bench.c kernels.c -o b_o3 && ./b_o3
add           165
add_u8         48
mul           171
clamp         839
clamp_all     166
sum_int       136
sum_float    1227
find          423

$ gcc -O3 -mavx2 bench.c kernels.c -o b_avx2 && ./b_avx2
add            98
add_u8         30
mul            92
clamp         114
clamp_all      65
sum_int        66
sum_float    1228
find          423
```

- Measured on a small VPS; compare the columns, not the absolute numbers.
- `-O2` equals the scalar build: its cost model skips loops with an unknown length.
- `add_u8` gains most: 32 one-byte lanes per register.
- `clamp` needs AVX masked stores; `clamp_all` always stores and works with SSE too.
- `sum_float` and `find` never get faster.

---

## Ask the compiler

```sh
gcc -O2 -fopt-info-vec -c kernels.c -o /dev/null
gcc -O3 -fopt-info-vec -c kernels.c -o /dev/null
gcc -O3 -fopt-info-vec-missed -c kernels.c -o /dev/null 2>&1 | grep "couldn't vectorize loop" | sort -u
clang -O2 -Rpass-analysis=loop-vectorize -c kernels.c -o /dev/null 2>&1 | grep -oE 'kernels.*(loop not vectorized: [^;.[]*)'
```

```output
$ gcc -O2 -fopt-info-vec -c kernels.c -o /dev/null
kernels.c:12:23: optimized: loop vectorized using 16 byte vectors

$ gcc -O3 -fopt-info-vec -c kernels.c -o /dev/null
kernels.c:6:23: optimized: loop vectorized using 16 byte vectors
kernels.c:6:23: optimized: loop vectorized using 8 byte vectors
kernels.c:12:23: optimized: loop vectorized using 16 byte vectors
kernels.c:18:23: optimized: loop vectorized using 16 byte vectors
kernels.c:18:23: optimized: loop vectorized using 8 byte vectors
kernels.c:23:23: optimized: loop vectorized using 16 byte vectors
kernels.c:23:23: optimized:  loop versioned for vectorization because of possible aliasing
kernels.c:23:23: optimized: loop vectorized using 8 byte vectors
kernels.c:34:23: optimized: loop vectorized using 16 byte vectors
kernels.c:34:23: optimized: loop vectorized using 8 byte vectors
kernels.c:40:23: optimized: loop vectorized using 16 byte vectors
kernels.c:47:23: optimized: loop vectorized using 16 byte vectors

$ gcc -O3 -fopt-info-vec-missed -c kernels.c -o /dev/null 2>&1 | grep "couldn't vectorize loop" | sort -u
kernels.c:28:23: missed: couldn't vectorize loop
kernels.c:53:23: missed: couldn't vectorize loop
kernels.c:59:14: missed: couldn't vectorize loop
kernels.c:65:23: missed: couldn't vectorize loop

$ clang -O2 -Rpass-analysis=loop-vectorize -c kernels.c -o /dev/null 2>&1 | grep -oE 'kernels.*(loop not vectorized: [^;.[]*)'
kernels.c:48:11: remark: loop not vectorized: cannot prove it is safe to reorder floating-point operations
kernels.c:54:14: remark: loop not vectorized: unsafe dependent memory operations in loop
kernels.c:58:5: remark: loop not vectorized: could not determine number of loop iterations 
kernels.c:66:16: remark: loop not vectorized: call instruction cannot be vectorized 
kernels.c:65:5: remark: loop not vectorized: instruction cannot be vectorized 
```

- Line numbers refer to `kernels.c`. At `-O2` only `add1024` (known length) is vectorized.
- Line 23, `mul`: GCC adds a run-time check for overlapping arrays.
- Missed by GCC: `clamp` (28), `prefix` (53), `find` (59), `apply` (65). clang gives reasons.

---

## "Vectorized", but not faster

```sh
gcc -O3 -c kernels.c -o sse.o
objdump -d --no-show-raw-insn --disassemble=sum_float sse.o | grep '^ ' | sed -n '10,24p'
```

```output
$ gcc -O3 -c kernels.c -o sse.o

$ objdump -d --no-show-raw-insn --disassemble=sum_float sse.o | grep '^ ' | sed -n '10,24p'
 477:	pxor   %xmm0,%xmm0
 47b:	shr    $0x2,%edx
 47e:	shl    $0x4,%rdx
 482:	add    %rdi,%rdx
 485:	nopl   (%rax)
 488:	addss  (%rax),%xmm0
 48c:	add    $0x10,%rax
 490:	addss  -0xc(%rax),%xmm0
 495:	addss  -0x8(%rax),%xmm0
 49a:	addss  -0x4(%rax),%xmm0
 49f:	cmp    %rdx,%rax
 4a2:	jne    488 <sum_float+0x28>
 4a4:	mov    %ecx,%eax
 4a6:	and    $0xfffffffc,%eax
 4a9:	test   $0x3,%cl
```

- GCC reports line 47 (`sum_float`) as vectorized, but the loop is four `addss` in a row, in the original order.
- Float addition rounds, so the compiler must not regroup it.

---

## order.c: the order matters

```c order.c
// order.c: float addition depends on the order.
#include "kernels.h"
#include <stdio.h>

static float a[1 << 20];

float other(float x) { return x; }

int main(void) {
    float x = 1e8f, y = -1e8f, z = 1.0f;
    printf("(x + y) + z = %g\n", (x + y) + z);
    printf("x + (y + z) = %g\n", x + (y + z));
    for (int i = 0; i < 1 << 20; i++)
        a[i] = 0.1f;
    printf("sum of 1048576 x 0.1 = %.2f\n", sum_float(a, 1 << 20));
    return 0;
}
```

```sh
gcc -O3 order.c kernels.c -o order && ./order
gcc -O3 -ffast-math order.c kernels.c -o order_fast && ./order_fast
gcc -O3 -mavx2 -ffast-math bench.c kernels.c -o b_fast && ./b_fast | grep sum_float
```

```output
$ gcc -O3 order.c kernels.c -o order && ./order
(x + y) + z = 1
x + (y + z) = 0
sum of 1048576 x 0.1 = 105891.84

$ gcc -O3 -ffast-math order.c kernels.c -o order_fast && ./order_fast
(x + y) + z = 1
x + (y + z) = 0
sum of 1048576 x 0.1 = 104598.48

$ gcc -O3 -mavx2 -ffast-math bench.c kernels.c -o b_fast && ./b_fast | grep sum_float
sum_float     138
```

- The exact sum is close to 104857.6. Both results are off, by different amounts.
- With `-ffast-math` the sum takes 138 instead of 1228 ns per 1000 elements (small VPS).
- `-ffast-math` also assumes that there are no NaNs and infinities. The narrower set: `-fassociative-math -fno-signed-zeros -fno-trapping-math`.

---

## hand.c: AVX2 intrinsics

```c hand.c
// hand.c: the float sum with AVX2 intrinsics, chosen at run time.
#include <immintrin.h>
#include <stdio.h>
#include <time.h>

static float sum_scalar(const float *a, int n) {
    float s = 0;
    for (int i = 0; i < n; i++)
        s += a[i];
    return s;
}

__attribute__((target("avx2")))
static float sum_avx2(const float *a, int n) {
    __m256 v0 = _mm256_setzero_ps();         // 8 floats each
    __m256 v1 = _mm256_setzero_ps();
    int i = 0;
    for (; i + 16 <= n; i += 16) {           // 16 per step
        v0 = _mm256_add_ps(v0, _mm256_loadu_ps(a + i));
        v1 = _mm256_add_ps(v1, _mm256_loadu_ps(a + i + 8));
    }
    float part[8], s = 0;
    _mm256_storeu_ps(part, _mm256_add_ps(v0, v1));
    for (int k = 0; k < 8; k++)              // 8 partial sums
        s += part[k];
    for (; i < n; i++)                       // the leftovers
        s += a[i];
    return s;
}

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

static float a[4099];                        // not a multiple of 16

static void run(const char *name, float (*f)(const float *, int)) {
    double best = 1e18;
    volatile float s = 0;
    for (int b = 0; b < 200; b++) {
        double t = now_ns();
        for (int k = 0; k < 50; k++)
            s = f(a, 4099);
        t = now_ns() - t;
        if (t < best)
            best = t;
    }
    printf("%-7s sum %.1f   %4.0f ns per 1000 floats\n",
           name, s, best / 50 / 4099 * 1000);
}

int main(void) {
    for (int i = 0; i < 4099; i++)
        a[i] = 0.5f;
    run("scalar", sum_scalar);
    if (__builtin_cpu_supports("avx2"))      // ask the CPU first
        run("avx2", sum_avx2);
    else
        puts("no AVX2 on this CPU");
    return 0;
}
```

```sh
gcc -O2 -Wall hand.c -o hand && ./hand
objdump -d --no-show-raw-insn --disassemble=sum_avx2 hand | grep -m1 -A4 'vaddps (%rax)'
```

```output
$ gcc -O2 -Wall hand.c -o hand && ./hand
scalar  sum 2049.5   1240 ns per 1000 floats
avx2    sum 2049.5     77 ns per 1000 floats

$ objdump -d --no-show-raw-insn --disassemble=sum_avx2 hand | grep -m1 -A4 'vaddps (%rax)'
    23a0:	vaddps (%rax),%ymm1,%ymm1
    23a4:	vaddps 0x20(%rax),%ymm0,%ymm0
    23a9:	add    $0x40,%rax
    23ad:	cmp    %rcx,%rax
    23b0:	jne    23a0 <sum_avx2+0x30>
```

- Two accumulators, 16 floats per round: about 16 times faster than the scalar loop here.
- The last loop handles the leftovers (4099 is not a multiple of 16).
- `__builtin_cpu_supports` asks the CPU before calling the AVX2 version.

---

## sizes.c: when memory is the limit

```c sizes.c
// sizes.c: add() on arrays of growing size, ns per 1000 elements.
#include "kernels.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

float other(float x) { return x; }

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

int main(void) {
    for (int kb = 12; kb <= 98304; kb *= 8) {      // all 3 arrays
        int n = kb * 1024 / 3 / 4;
        size_t bytes = ((size_t)n * 4 + 63) / 64 * 64;
        float *a = aligned_alloc(64, bytes);
        float *b = aligned_alloc(64, bytes);
        float *c = aligned_alloc(64, bytes);
        memset(a, 0, bytes); memset(b, 0, bytes); memset(c, 0, bytes);
        int inner = 8000000 / n + 1;
        double best = 1e18;
        for (int r = 0; r < 12; r++) {
            double t = now_ns();
            for (int k = 0; k < inner; k++)
                add(a, b, c, n);
            t = (now_ns() - t) / inner / n * 1000;
            if (t < best)
                best = t;
        }
        printf("%6d KB  %5.0f\n", kb, best);
        free(a); free(b); free(c);
    }
    return 0;
}
```

```sh
gcc -O2 -fno-tree-vectorize sizes.c kernels.c -o s_scalar && ./s_scalar
gcc -O3 -mavx2 sizes.c kernels.c -o s_avx2 && ./s_avx2
```

```output
$ gcc -O2 -fno-tree-vectorize sizes.c kernels.c -o s_scalar && ./s_scalar
    12 KB    644
    96 KB    746
   768 KB   1516
  6144 KB   1537
 49152 KB   5962

$ gcc -O3 -mavx2 sizes.c kernels.c -o s_avx2 && ./s_avx2
    12 KB     96
    96 KB    255
   768 KB    457
  6144 KB    453
 49152 KB   2157
```

- The first column is the size of all three arrays together. Measured on a small VPS.
- The gain shrinks from 6.7 times in L1 to 2.8 times for 49 MB: the CPU waits for memory.

---

## The wrong instructions

```sh
gcc -O3 -mavx512f -mprefer-vector-width=512 bench.c kernels.c -o b_512
./b_512; echo exit status $?
```

```output
$ gcc -O3 -mavx512f -mprefer-vector-width=512 bench.c kernels.c -o b_512

$ ./b_512; echo exit status $?
Illegal instruction (core dumped)
exit status 132
```

- Built for AVX-512, started on a CPU without it: `SIGILL`, exit status 128 + 4.
- The same happens with `-march=native` on a new machine and a copy to an older one.

---

## clones.c: one source, two versions

```c clones.c
// clones.c: let GCC build two versions and pick one at load time.
#include <stdio.h>

__attribute__((target_clones("avx2", "default")))
void scale(float *a, int n, float k) {
    for (int i = 0; i < n; i++)
        a[i] *= k;
}

int main(void) {
    float a[10] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    scale(a, 10, 3);
    printf("%g %g %g\n", a[0], a[1], a[9]);
    return 0;
}
```

```sh
gcc -O3 clones.c -o clones && ./clones
nm clones | grep scale
```

```output
$ gcc -O3 clones.c -o clones && ./clones
3 6 30

$ nm clones | grep scale
0000000000002470 i scale
00000000000023a0 t scale.avx2
0000000000002310 t scale.default
0000000000002470 W scale.resolver
```

- `scale.avx2` and `scale.default` are the two versions; `scale.resolver` picks one when the program is loaded.
- The `i` marks an indirect function (ifunc) in glibc/ELF.

---

## Cheat sheet

- `xmm` = 128 bits (SSE), `ymm` = 256 bits (AVX), `zmm` = 512 bits (AVX-512).
- `ss` = one float, `ps` = a register full of floats.
- `-O3 -fopt-info-vec` lists what was vectorized; `-fopt-info-vec-missed` what was not.
- clang: `-Rpass-analysis=loop-vectorize`.
- Overlap: `restrict`, or `#pragma GCC ivdep` for one loop.
- Prefer a select that always stores over a conditional store.
- Float sums need permission to reorder, or partial sums by hand.
- Different CPUs: `target_clones` or `__builtin_cpu_supports`.
- Read the assembly, then measure.

Next: **arch10_cache_coherence**, how cores agree on memory (MESI).
