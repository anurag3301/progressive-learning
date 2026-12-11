<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux x86-64 machine with **gcc** (these outputs: **gcc 13.3**, Ubuntu 24.04 in **WSL2**, kernel 6.18, AMD Ryzen 5 5600X) and GNU `time` at `/usr/bin/time` (package `time`). Work in a folder on a Linux filesystem (e.g. under `/tmp` or your home), not on `/mnt/c`: there every file fault counts as major.

```sh
uname -r
grep -m1 'address sizes' /proc/cpuinfo
getconf PAGESIZE
cat /sys/kernel/mm/transparent_hugepage/enabled
```

```output
6.18.33.2-microsoft-standard-WSL2
address sizes	: 48 bits physical, 48 bits virtual
4096
always [madvise] never
```

- 48-bit virtual addresses, **4 KiB** pages
- transparent huge pages: `madvise`, so only regions marked `MADV_HUGEPAGE` get 2 MiB pages

The demo's `run.sh` echoes each command as `+ ...` (`set -x`); those trace lines are left out on every slide.

---

## Where things live, and the four table indexes

```c vaddr.c
// Where things live in a process, and how x86-64 4-level paging splits each
// virtual address: 9 bits per table level (512 entries) + a 12-bit page offset.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

int global = 42;                       /* .data */

static void decode(const char *name, const void *p) {
    uintptr_t va = (uintptr_t)p;
    printf("%-7s %012lx  pml4 %3lu  pdpt %3lu  pd %3lu  pt %3lu  off %4lu\n", name, va,
           (va >> 39) & 511, (va >> 30) & 511, (va >> 21) & 511, (va >> 12) & 511, va & 4095);
}

int main(void) {
    int local = 7;                     /* stack */
    int *heap = malloc(sizeof *heap);  /* heap (small malloc: brk) */
    decode("code", (void *)main);
    decode("global", &global);
    decode("heap", heap);
    decode("libc", (void *)printf);
    decode("stack", &local);

    /* this process's own memory map, filtered to the interesting lines */
    FILE *f = fopen("/proc/self/maps", "r");
    char line[512];
    while (fgets(line, sizeof line, f))
        if (strstr(line, "vaddr") || strstr(line, "[heap]") || strstr(line, "[stack]") ||
            strstr(line, "[vdso]") || (strstr(line, "libc.so") && strstr(line, "r-xp")))
            fputs(line, stdout);
    fclose(f);
    free(heap);
    return 0;
}
```

---

## Decoding real addresses

```sh
gcc -O2 -Wall vaddr.c -o vaddr
./vaddr
```

```output
code    56cfad9be160  pml4 173  pdpt 318  pd 364  pt 446  off  352
global  56cfad9c1010  pml4 173  pdpt 318  pd 364  pt 449  off   16
heap    56cfb8f9d2a0  pml4 173  pdpt 318  pd 455  pt 413  off  672
libc    783ade460100  pml4 240  pdpt 235  pd 242  pt  96  off  256
stack   7ffe4007545c  pml4 255  pdpt 505  pd   0  pt 117  off 1116
```

(trimmed: the map lines that follow are on the next slide.)

- each address = four 9-bit table indexes + a 12-bit offset inside the 4 KiB page
- code and global share PML4, PDPT and PD index: one 2 MiB region, one page table
- the heap shares the page directory but needs its own page table; libc and the stack are far away (the stack at PML4 255, the top of the user half)
- run it again and every address changes: **ASLR**

---

## The process's own map

The same run then prints its filtered `/proc/self/maps`:

```output
56cfad9bd000-56cfad9be000 r--p 00000000 08:30 37172                      /tmp/arch03/vaddr
56cfad9be000-56cfad9bf000 r-xp 00001000 08:30 37172                      /tmp/arch03/vaddr
56cfad9bf000-56cfad9c0000 r--p 00002000 08:30 37172                      /tmp/arch03/vaddr
56cfad9c0000-56cfad9c1000 r--p 00002000 08:30 37172                      /tmp/arch03/vaddr
56cfad9c1000-56cfad9c2000 rw-p 00003000 08:30 37172                      /tmp/arch03/vaddr
56cfb8f9d000-56cfb8fbe000 rw-p 00000000 00:00 0                          [heap]
783ade428000-783ade5b1000 r-xp 00028000 08:30 235039                     /usr/lib/x86_64-linux-gnu/libc.so.6
783ade7ab000-783ade7ad000 r-xp 00000000 00:00 0                          [vdso]
7ffe40056000-7ffe40078000 rw-p 00000000 00:00 0                          [stack]
```

- columns: address range, permissions (`p` = private, copy-on-write), file offset, device, inode, path
- the program is five mappings: headers, code (`r-xp`), read-only data, data made read-only after startup, writable data
- `[heap]`, `[stack]` and `[vdso]` have no file behind them
- on a page fault, this list decides whether the access was legal

---

## Demand paging: VSZ vs RSS

```c touch.c
// Demand paging: mmap reserves address space (VSZ), but RAM (RSS) is only
// used when a page is first touched. Every first touch is a minor page fault.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/mman.h>
#include <sys/resource.h>

static long status_kb(const char *key) {          /* VmSize / VmRSS from /proc/self/status */
    FILE *f = fopen("/proc/self/status", "r");
    char line[256];
    long v = -1;
    while (fgets(line, sizeof line, f))
        if (strncmp(line, key, strlen(key)) == 0) v = atol(line + strlen(key));
    fclose(f);
    return v;
}

static long minflt(void) {
    struct rusage ru;
    getrusage(RUSAGE_SELF, &ru);
    return ru.ru_minflt;
}

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static long f0;
static void report(const char *what) {
    long f = minflt();
    printf("%-22s VSZ %7ld KiB  RSS %6ld KiB  minflt %+6ld\n",
           what, status_kb("VmSize:"), status_kb("VmRSS:"), f - f0);
    f0 = minflt();      /* reading /proc/self/status can fault too: start counting after it */
}

int main(int argc, char **argv) {
    size_t len = 256ul << 20;                       /* 256 MiB = 65536 pages of 4 KiB */
    int huge = argc > 1 && strcmp(argv[1], "huge") == 0;
    f0 = minflt();
    report("start");
    /* over-allocate by 2 MiB so the region can start on a 2 MiB boundary */
    char *raw = mmap(NULL, len + (2ul << 20), PROT_READ | PROT_WRITE,
                     MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (raw == MAP_FAILED) { perror("mmap"); return 1; }
    char *p = (char *)(((unsigned long)raw + (2ul << 20) - 1) & ~((2ul << 20) - 1));
    if (huge) madvise(p, len, MADV_HUGEPAGE);
    report("mmap 256 MiB");

    volatile long sum = 0;
    for (size_t i = 0; i < len; i += 4096) sum += p[i];        /* read every page */
    report("read every page");

    double t0 = now();
    for (size_t i = 0; i < len; i += 4096) p[i] = 1;            /* first write */
    double t1 = now();
    report("write every page");

    for (size_t i = 0; i < len; i += 4096) p[i] = 2;            /* second write */
    double t2 = now();
    report("write again");

    madvise(p, len, MADV_DONTNEED);                              /* give the RAM back */
    report("MADV_DONTNEED");
    printf("first write pass %.1f ms, second pass %.2f ms\n", (t1 - t0) * 1e3, (t2 - t1) * 1e3);
    return 0;
}
```

---

## A fault per page, on first touch

```sh
gcc -O2 -Wall touch.c -o touch
./touch
```

```output
start                  VSZ    2696 KiB  RSS   1352 KiB  minflt     +0
mmap 256 MiB           VSZ  266888 KiB  RSS   1608 KiB  minflt     +0
read every page        VSZ  266888 KiB  RSS   1608 KiB  minflt +65536
write every page       VSZ  266888 KiB  RSS 263816 KiB  minflt +65538
write again            VSZ  266888 KiB  RSS 263816 KiB  minflt     +0
MADV_DONTNEED          VSZ  266888 KiB  RSS   1672 KiB  minflt     +0
first write pass 140.5 ms, second pass 0.70 ms
```

- `mmap` grows **VSZ** by 258 MiB (256 + 2 for alignment); **RSS** does not move, no fault
- reading: 65,536 minor faults, one per page, but RSS stays: every page maps the shared **zero page**
- writing: another 65,538 faults, and now each page gets its own frame (RSS +256 MiB)
- the second write: no faults, about 200x faster; `MADV_DONTNEED` gives the RAM back, VSZ stays

---

## The same with transparent huge pages

```sh
./touch huge
```

```output
start                  VSZ    2696 KiB  RSS   1348 KiB  minflt     +0
mmap 256 MiB           VSZ  266888 KiB  RSS   1604 KiB  minflt     +0
read every page        VSZ  266888 KiB  RSS   1604 KiB  minflt   +128
write every page       VSZ  266888 KiB  RSS 263812 KiB  minflt   +130
write again            VSZ  266888 KiB  RSS 263812 KiB  minflt     +0
MADV_DONTNEED          VSZ  266888 KiB  RSS   1668 KiB  minflt     +0
first write pass 50.1 ms, second pass 0.57 ms
```

- with `MADV_HUGEPAGE`, 128 faults instead of 65,536: one per **2 MiB** page (256 MiB / 2 MiB = 128)
- the first write pass is almost 3x faster
- the price: memory comes in 2 MiB pieces, so sparse use wastes it

---

## Which pages are present: /proc/self/pagemap

```c pagemap.c
// Ask the kernel which pages are really there: /proc/self/pagemap has one
// 64-bit entry per virtual page. Bit 63 = present; bits 0-54 = the physical frame
// number, which reads as 0 unless you have CAP_SYS_ADMIN (since Linux 4.2).
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <unistd.h>
#include <sys/mman.h>

int main(void) {
    char *p = mmap(NULL, 4 * 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    p[0] = 1;                       /* touch pages 0 and 2 only */
    p[2 * 4096] = 1;
    int fd = open("/proc/self/pagemap", O_RDONLY);
    for (int i = 0; i < 4; i++) {
        uint64_t e;
        uintptr_t va = (uintptr_t)(p + i * 4096);
        if (pread(fd, &e, 8, (va / 4096) * 8) != 8) return 1;   /* entry index = page number */
        printf("page %d  %lx  present %lu  pfn %lu\n", i, va, e >> 63, e & ((1ul << 55) - 1));
    }
    close(fd);
    return 0;
}
```

```sh
gcc -O2 -Wall pagemap.c -o pagemap
./pagemap
```

```output
page 0  7eb7bce04000  present 1  pfn 0
page 1  7eb7bce05000  present 0  pfn 0
page 2  7eb7bce06000  present 1  pfn 0
page 3  7eb7bce07000  present 0  pfn 0
```

- only the two written pages are present
- the frame number (pfn) reads as 0 without root: physical addresses help attacks such as Rowhammer

---

## Major faults: a file mapping, cold and warm

```c major.c
// Major vs minor faults on a file mapping. A page that is already in the page
// cache costs a minor fault; one that must be read from disk costs a major fault.
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/resource.h>

static void faults(long *mn, long *mj) {
    struct rusage ru;
    getrusage(RUSAGE_SELF, &ru);
    *mn = ru.ru_minflt; *mj = ru.ru_majflt;
}

static void pass(const char *what, const char *path, size_t len) {
    int fd = open(path, O_RDONLY);
    char *p = mmap(NULL, len, PROT_READ, MAP_PRIVATE, fd, 0);
    madvise(p, len, MADV_RANDOM);                /* no read-ahead: one fault per page */
    long mn0, mj0, mn1, mj1;
    faults(&mn0, &mj0);
    volatile long sum = 0;
    for (size_t i = 0; i < len; i += 4096) sum += p[i];
    faults(&mn1, &mj1);
    printf("%-24s minor %5ld   major %5ld\n", what, mn1 - mn0, mj1 - mj0);
    munmap(p, len);
    close(fd);
}

int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "data.bin";
    size_t len = 16ul << 20;                                 /* 16 MiB = 4096 pages */
    int fd = open(path, O_RDWR | O_CREAT | O_TRUNC, 0644);
    char *buf = malloc(1 << 20);
    for (int i = 0; i < (1 << 20); i++) buf[i] = (char)i;
    for (int k = 0; k < 16; k++)
        if (write(fd, buf, 1 << 20) != 1 << 20) return 1;
    fsync(fd);                                               /* clean pages can be dropped */
    posix_fadvise(fd, 0, len, POSIX_FADV_DONTNEED);          /* evict them from the page cache */
    close(fd);
    pass("cold (not in page cache)", path, len);
    pass("warm (in page cache)", path, len);
    unlink(path);
    free(buf);
    return 0;
}
```

---

## Disk vs page cache

```sh
gcc -O2 -Wall major.c -o major
./major
```

```output
cold (not in page cache) minor     0   major  4096
warm (in page cache)     minor   256   major     0
```

- cold: **4096 major faults**, one per page, each read from disk
- warm: no major faults, and only 256 minor ones: 4096 / 16, most likely because Linux maps up to 16 cached neighbours per fault ("fault-around")
- on WSL2's `/mnt/c` every file fault counts as major: run it from a Linux filesystem

---

## The same counters from outside

```sh
/usr/bin/time -v ./touch 2>&1 | grep -E 'Maximum resident|page faults'
```

```output
	Maximum resident set size (kbytes): 263648
	Major (requiring I/O) page faults: 0
	Minor (reclaiming a frame) page faults: 131147
```

- `/usr/bin/time -v` reports the peak RSS and the faults of a whole command
- 131,147 minor faults: the read pass and the write pass of `touch`, plus startup
- shared library pages count in the RSS of every process that maps them: don't sum RSS over processes

---

## TLB reach: one load per page

```c tlb.c
// TLB reach: one load per page, pages visited in a random cycle, so every load
// needs a different translation. 4 KiB pages vs 2 MiB transparent huge pages.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <sys/mman.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static uint64_t rng = 88172645463325252ull;
static uint64_t xorshift(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

static long anon_huge_kb(void) {        /* how much of this process is in 2 MiB pages */
    FILE *f = fopen("/proc/self/smaps_rollup", "r");
    char line[256];
    long v = 0;
    while (fgets(line, sizeof line, f))
        if (sscanf(line, "AnonHugePages: %ld", &v) == 1) break;
    fclose(f);
    return v;
}

static double run(size_t pages, int huge, long *thp) {
    size_t len = pages * 4096, two = 2ul << 20;
    size_t span = (len + two - 1) & ~(two - 1);              /* whole 2 MiB pages */
    char *raw = mmap(NULL, span + two, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    char *buf = (char *)(((uintptr_t)raw + two - 1) & ~(uintptr_t)(two - 1));
    madvise(buf, span, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);
    size_t *perm = malloc(pages * sizeof *perm);
    for (size_t i = 0; i < pages; i++) perm[i] = i;
    for (size_t i = pages - 1; i > 0; i--) {                 /* Sattolo: one single cycle */
        size_t j = xorshift() % i, t = perm[i];
        perm[i] = perm[j]; perm[j] = t;
    }
    /* one node per page, at a different cache line in each page (spreads the cache sets) */
    for (size_t i = 0; i < pages; i++) {
        size_t a = perm[i], b = perm[(i + 1) % pages];
        *(void **)(buf + a * 4096 + (a % 64) * 64) = buf + b * 4096 + (b % 64) * 64;
    }
    void *p = buf + perm[0] * 4096 + (perm[0] % 64) * 64;
    size_t loads = 8u << 20;
    for (size_t i = 0; i < pages; i++) p = *(void **)p;      /* warm up */
    double best = 1e9;
    for (int k = 0; k < 5; k++) {
        double t0 = now();
        for (size_t i = 0; i < loads; i++) p = *(void **)p;
        double t = now() - t0;
        if (t < best) best = t;
    }
    if ((uintptr_t)p == 1) puts("");                         /* keep p alive */
    *thp = anon_huge_kb();
    munmap(raw, span + two);
    free(perm);
    return best / loads * 1e9;
}

int main(void) {
    static const size_t counts[] = {16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384, 65536};
    printf("%7s %10s %9s %9s %9s\n", "pages", "span", "4K ns", "2M ns", "THP KiB");
    for (size_t i = 0; i < sizeof counts / sizeof *counts; i++) {
        size_t n = counts[i];
        long t4, t2;
        double a = run(n, 0, &t4), b = run(n, 1, &t2);
        printf("%7zu %6zu KiB %9.2f %9.2f %9ld\n", n, n * 4, a, b, t2);
    }
    return 0;
}
```

---

## Steps at the TLB sizes

```sh
gcc -O2 -Wall tlb.c -o tlb
./tlb
rm -f vaddr touch pagemap major tlb
```

```output
  pages       span     4K ns     2M ns   THP KiB
     16     64 KiB      0.89      0.89      2048
     32    128 KiB      0.89      0.89      2048
     64    256 KiB      0.89      0.89      2048
    128    512 KiB      2.45      0.89      2048
    256   1024 KiB      2.45      0.90      2048
    512   2048 KiB      2.46      1.84      2048
   1024   4096 KiB      4.47      4.12      4096
   2048   8192 KiB     11.31      4.55      8192
   4096  16384 KiB     16.11      7.46     16384
   8192  32768 KiB     23.22     12.59     32768
  16384  65536 KiB     22.38     19.28     65536
  65536 262144 KiB     27.71     25.40    262144
```

- up to 64 pages: both 0.89 ns; at **128 pages** the 4 KiB column jumps, huge pages stay: the 64-entry first-level TLB
- from 1024 pages both slow down: the touched lines no longer fit in the 32 KiB L1 cache
- past **2048 pages** (the second-level TLB) most 4 KiB loads need a page walk: huge pages are about 2x faster
- `THP KiB` confirms the huge-page run really got 2 MiB pages
- WSL2 is a VM, so a TLB miss walks two sets of tables: trust where the steps are, not the absolute numbers

---

## Cheat sheet

- every address a program uses is **virtual**, translated page by page (4 KiB on x86-64)
- 48-bit address = four 9-bit indexes (PML4, PDPT, PD, PT) + 12-bit offset; the walk starts at CR3
- the **TLB** caches translations; its reach is small (steps at 64 and 2048 pages here)
- `mmap` only reserves (**VSZ**); RAM is used on first write (**RSS**), one minor fault per page
- reads of untouched anonymous memory map the shared zero page
- **major** faults read from disk; minor faults don't
- touch memory (or use `MAP_POPULATE`) before a time-critical loop
- huge pages (`MADV_HUGEPAGE`): far fewer faults and TLB misses, at the cost of 2 MiB granularity
- RSS counts shared pages in every process: don't sum it

Next: **arch04**, how Linux schedules threads.
