<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux x86-64 machine with **gcc** (these outputs: **gcc 13.3**, Ubuntu 24.04 in WSL2), `objdump` from binutils, and **valgrind** (for `cachegrind` and `cg_annotate`).

```sh
lscpu | grep -E 'Model name|^CPU\(s\)|L1d|L1i|L2|L3'
gcc --version | head -1
```

```output
CPU(s):                                  12
Model name:                              AMD Ryzen 5 5600X 6-Core Processor
L1d cache:                               192 KiB (6 instances)
L1i cache:                               192 KiB (6 instances)
L2 cache:                                3 MiB (6 instances)
L3 cache:                                32 MiB (1 instance)
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Timings change from run to run and from CPU to CPU (the video used a 2 vCPU Xeon VPS): compare the ratios, not the exact seconds. The demo's `run.sh` echoes each command as `+ ...` (`set -x`); those trace lines are left out on every slide.

---

## The benchmark: one branch per element

```c branch.c
// arch01: the sorted-vs-unsorted branch benchmark.
// Same data, same loop, same result. Only the order of the elements changes.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 32768

static int cmp(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

// The hot loop: one data-dependent branch per element.
__attribute__((noinline, noipa)) long long sum_big(const int *data, int n) {
    long long sum = 0;
    for (int i = 0; i < n; i++)
        if (data[i] >= 128)
            sum += data[i];
    return sum;
}

int main(int argc, char **argv) {
    int sorted = argc > 1 && argv[1][0] == 's';
    int reps = argc > 2 ? atoi(argv[2]) : 10000;
    static int data[N];
    srand(1);
    for (int i = 0; i < N; i++)
        data[i] = rand() % 256;          // values 0..255, half of them >= 128
    if (sorted)
        qsort(data, N, sizeof data[0], cmp);

    double t0 = now();
    long long sum = 0;
    for (int r = 0; r < reps; r++)
        sum += sum_big(data, N);
    double t1 = now();
    printf("%-8s %.3f s   sum=%lld\n", sorted ? "sorted" : "unsorted", t1 - t0, sum);
    return 0;
}
```

- random values 0..255: the `if` goes either way with 50% probability, no pattern
- sorted: not taken for the first half, taken for the second half
- 10000 calls x 32768 elements = about 328 million elements per run

---

## Plain -O2: no difference

```sh
gcc -O2 -o branch_cmov branch.c
./branch_cmov unsorted
./branch_cmov sorted
```

```output
unsorted 0.290 s   sum=31493160000
sorted   0.273 s   sum=31493160000
```

Same sum, and almost the same time. The famous sorted-is-faster effect is missing. The assembly says why.

---

## gcc wrote a conditional move

```sh
objdump -d --no-addresses --disassemble=sum_big branch_cmov | grep -v '^$' | tail -n +5 | head -n -1
```

```output
<sum_big>:
	f3 0f 1e fa          	endbr64
	85 f6                	test   %esi,%esi
	7e 30                	jle    <sum_big+0x38>
	48 63 f6             	movslq %esi,%rsi
	31 d2                	xor    %edx,%edx
	48 8d 34 b7          	lea    (%rdi,%rsi,4),%rsi
	0f 1f 80 00 00 00 00 	nopl   0x0(%rax)
	48 63 07             	movslq (%rdi),%rax
	48 89 c1             	mov    %rax,%rcx
	48 01 d0             	add    %rdx,%rax
	83 f9 7f             	cmp    $0x7f,%ecx
	48 0f 4f d0          	cmovg  %rax,%rdx
	48 83 c7 04          	add    $0x4,%rdi
	48 39 fe             	cmp    %rdi,%rsi
	75 e7                	jne    <sum_big+0x18>
	48 89 d0             	mov    %rdx,%rax
	c3                   	ret
	0f 1f 00             	nopl   (%rax)
	31 d2                	xor    %edx,%edx
	48 89 d0             	mov    %rdx,%rax
	c3                   	ret
```

(trimmed: the two `Disassembly of section` lines are left out.)

- the loop always computes `sum + data[i]`, then `cmovg` keeps it only if `data[i] > 127`
- no jump depends on the data, so there is nothing to mispredict: **if-conversion**
- the only loop branch is `jne` back to the top, taken every time but the last

---

## Turn if-conversion off: a real jump

```sh
gcc -O2 -fno-if-conversion -fno-if-conversion2 -o branch_jump branch.c
objdump -d --no-addresses --disassemble=sum_big branch_jump | grep -v '^$' | tail -n +5 | head -n -1
```

```output
<sum_big>:
	f3 0f 1e fa          	endbr64
	85 f6                	test   %esi,%esi
	7e 28                	jle    <sum_big+0x30>
	48 63 f6             	movslq %esi,%rsi
	31 d2                	xor    %edx,%edx
	48 8d 0c b7          	lea    (%rdi,%rsi,4),%rcx
	0f 1f 80 00 00 00 00 	nopl   0x0(%rax)
	48 63 07             	movslq (%rdi),%rax
	83 f8 7f             	cmp    $0x7f,%eax
	7e 03                	jle    <sum_big+0x23>
	48 01 c2             	add    %rax,%rdx
	48 83 c7 04          	add    $0x4,%rdi
	48 39 f9             	cmp    %rdi,%rcx
	75 ec                	jne    <sum_big+0x18>
	48 89 d0             	mov    %rdx,%rax
	c3                   	ret
	31 d2                	xor    %edx,%edx
	48 89 d0             	mov    %rdx,%rax
	c3                   	ret
```

(trimmed: the two `Disassembly of section` lines are left out.) Now `jle` skips the `add` when the value is 127 or less: one data-dependent branch per element.

---

## Random data is several times slower

```sh
./branch_jump unsorted
./branch_jump sorted
./branch_jump unsorted
./branch_jump sorted
```

```output
unsorted 0.962 s   sum=31493160000
sorted   0.297 s   sum=31493160000
unsorted 1.151 s   sum=31493160000
sorted   0.379 s   sum=31493160000
```

- same instructions, same sum: unsorted is about **3x slower** here (the video's VPS showed 6-7x)
- about 2 ns extra per element; half the elements mispredict, so roughly 4 ns, or 15-20 cycles, per misprediction
- the sorted branch version is about as fast as the `cmov` one: a well-predicted branch is nearly free

---

## Count the mispredictions with cachegrind

No hardware counters needed: cachegrind **simulates** a simple branch predictor (100 reps, so it finishes quickly).

```sh
for m in unsorted sorted; do
  valgrind --tool=cachegrind --cache-sim=no --branch-sim=yes --cachegrind-out-file=cg.$m ./branch_jump $m 100 >/dev/null 2>&1
  echo "== $m"; cg_annotate cg.$m | grep -E ' sum_big$'
done
rm -f cg.unsorted cg.sorted
```

```output
== unsorted
  21,307,700 (89.9%)        6,553,700 (94.9%)        1,640,448 (99.7%)             0                 0                 sum_big
== sorted
  21,307,700 (61.5%)        6,553,700 (76.1%)            223  (0.1%)              0                 0                   sum_big
```

- columns: instructions, conditional branches, **mispredicted** conditional branches, then indirect ones
- 6.55 million branches in both runs: two per element (the `if` and the loop)
- unsorted: 1.64 million misses, half of the 3.28 million data-dependent branches
- sorted: **223** misses, at the start and where the values cross 128

---

## -O3: vectorised, no branch again

```sh
gcc -O3 -o branch_O3 branch.c
./branch_O3 unsorted
./branch_O3 sorted
objdump -d --no-addresses --disassemble=sum_big branch_O3 | grep -E 'pcmpgtd|pand|paddq' | head -4
```

```output
unsorted 0.090 s   sum=31493160000
sorted   0.096 s   sum=31493160000
	66 0f 66 e0          	pcmpgtd %xmm0,%xmm4
	66 41 0f 66 c8       	pcmpgtd %xmm8,%xmm1
	66 0f 66 e9          	pcmpgtd %xmm1,%xmm5
	66 0f db df          	pand   %xmm7,%xmm3
```

- `pcmpgtd` compares four ints at once, `pand` masks out the small ones: no branch per element
- sorted and unsorted are the same again, and about 3x faster than `-O2`
- whether you see the sorted effect depends on compiler and flags: read the assembly first

---

## Instruction-level parallelism: one chain vs four

```c ilp.c
// arch01: instruction-level parallelism. The same additions, as one long
// dependency chain or as four independent chains. Built without -ffast-math,
// so the compiler may not reorder the floating-point additions itself.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 4096                 // 32 KiB of doubles: stays in the L1/L2 cache
#define REPS 100000

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

__attribute__((noinline, noipa)) double sum1(const double *a, int n) {
    double s = 0;
    for (int i = 0; i < n; i++)
        s += a[i];             // every add waits for the previous one
    return s;
}

__attribute__((noinline, noipa)) double sum4(const double *a, int n) {
    double s0 = 0, s1 = 0, s2 = 0, s3 = 0;
    for (int i = 0; i < n; i += 4) {
        s0 += a[i];            // four chains that do not depend on each other
        s1 += a[i + 1];
        s2 += a[i + 2];
        s3 += a[i + 3];
    }
    return (s0 + s1) + (s2 + s3);
}

int main(void) {
    static double a[N];
    for (int i = 0; i < N; i++)
        a[i] = (i % 10) * 0.5;

    double t0 = now(), r1 = 0;
    for (int r = 0; r < REPS; r++) r1 += sum1(a, N);
    double t1 = now(), r4 = 0;
    for (int r = 0; r < REPS; r++) r4 += sum4(a, N);
    double t2 = now();

    double adds = (double)N * REPS;
    printf("1 chain : %.3f s  %.2f ns per add  (result %.0f)\n", t1 - t0, (t1 - t0) / adds * 1e9, r1);
    printf("4 chains: %.3f s  %.2f ns per add  (result %.0f)\n", t2 - t1, (t2 - t1) / adds * 1e9, r4);
    return 0;
}
```

---

## Four chains are almost 4x faster

`-fno-tree-vectorize` keeps the plain scalar code we wrote.

```sh
gcc -O2 -fno-tree-vectorize -o ilp ilp.c
./ilp
./ilp
objdump -d --no-addresses --disassemble=sum4 ilp | grep -E 'addsd'
```

```output
1 chain : 0.315 s  0.77 ns per add  (result 921000000)
4 chains: 0.082 s  0.20 ns per add  (result 921000000)
1 chain : 0.294 s  0.72 ns per add  (result 921000000)
4 chains: 0.076 s  0.19 ns per add  (result 921000000)
	f2 0f 58 07          	addsd  (%rdi),%xmm0
	f2 0f 58 5f 08       	addsd  0x8(%rdi),%xmm3
	f2 0f 58 4f f0       	addsd  -0x10(%rdi),%xmm1
	f2 0f 58 57 f8       	addsd  -0x8(%rdi),%xmm2
	f2 0f 58 c3          	addsd  %xmm3,%xmm0
	f2 0f 58 ca          	addsd  %xmm2,%xmm1
	f2 0f 58 c1          	addsd  %xmm1,%xmm0
```

- one chain: each `addsd` waits for the previous result, so the time per add is the add's **latency**
- four chains: four independent accumulators (`xmm0`..`xmm3`), the out-of-order core overlaps them
- same number of additions, same result, about 3.8x faster
- the last three `addsd` lines combine the four sums after the loop

---

## With vectorisation: SIMD adds

```sh
gcc -O2 -o ilp_vec ilp.c
./ilp_vec
objdump -d --no-addresses --disassemble=sum4 ilp_vec | grep -E 'addpd'
rm -f branch_cmov branch_jump branch_O3 ilp ilp_vec
```

```output
1 chain : 0.299 s  0.73 ns per add  (result 921000000)
4 chains: 0.078 s  0.19 ns per add  (result 921000000)
	66 0f 58 d3          	addpd  %xmm3,%xmm2
	66 0f 58 cc          	addpd  %xmm4,%xmm1
```

- `addpd` adds two doubles per instruction: gcc packed the four chains into two SIMD registers
- `sum1` stays scalar: without `-ffast-math` gcc may not reorder its additions
- on this Ryzen the SIMD version is no faster than the scalar four-chain one (on the video's Xeon it was a bit faster): measure, don't assume

---

## Cheat sheet

- a CPU fetches, decodes (x86: into micro-ops) and executes; a **pipeline** overlaps those steps
- out-of-order cores run **independent** work in parallel and retire it in program order
- a long dependency chain runs at the instruction's latency; split it into several chains
- branches are **predicted** and executed speculatively; a misprediction flushes the pipeline (around 15-20 cycles)
- predictable branches are nearly free; random ones are expensive
- compilers often remove the branch (`cmov`, SIMD masks): **read the assembly** before explaining a benchmark
- branchless code wins on unpredictable conditions with cheap sides; a branch wins when it is predictable or skips expensive work
- measure mispredictions with `perf stat` on real hardware, or `cachegrind --branch-sim=yes` anywhere

Next: **arch02**, caches and the memory hierarchy.
