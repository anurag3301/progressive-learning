<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

GCC, clang (only for MemorySanitizer) and Valgrind, which includes massif and `ms_print`. On Ubuntu: `sudo apt install build-essential clang valgrind`. These outputs are from a small VPS running Ubuntu 24.04 (kernel 6.8).

```sh
gcc --version | head -1
clang --version | head -1
valgrind --version
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
Ubuntu clang version 18.1.3 (1ubuntu1)
valgrind-3.22.0
```

- Valgrind prefixes its lines with `==PID==`; your PIDs will differ
- run.sh sets `DEBUGINFOD_URLS=` (empty) so Valgrind does not try to download debug info

---

## The program: two silent bugs

A leak (the name from `strdup` is never freed) and an invalid read (`i <= n`).

```c inventory.c
// tools03: a tiny inventory with two memory bugs that never show up in a normal run.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct item {
    char *name;
    int count;
};

static struct item *item_new(const char *name, int count) {
    struct item *it = malloc(sizeof *it);
    it->name = strdup(name);
    it->count = count;
    return it;
}

static void item_free(struct item *it) {
    free(it);                       // BUG 1 (leak): it->name is never freed
}

int main(void) {
    const char *names[] = {"bolts", "nuts", "washers"};
    int n = 3;
    struct item **items = malloc(n * sizeof *items);
    int *counts = malloc(n * sizeof *counts);
    for (int i = 0; i < n; i++) {
        items[i] = item_new(names[i], (i + 1) * 10);
        counts[i] = items[i]->count;
    }
    int total = 0;
    for (int i = 0; i <= n; i++)    // BUG 2 (invalid read): i == n is past the end
        total += counts[i];
    printf("%d items, total %d\n", n, total);
    for (int i = 0; i < n; i++)
        item_free(items[i]);
    free(items);
    free(counts);
    return 0;
}
```

```sh
gcc -g -O0 -Wall inventory.c -o inventory
./inventory
```

```output
3 items, total 60
```

- no warning, and the right answer: the read past the end hit malloc padding that happened to be 0

---

## memcheck: the report

```sh
valgrind --leak-check=full ./inventory
```

```output
==620057== Memcheck, a memory error detector
==620057== Copyright (C) 2002-2022, and GNU GPL'd, by Julian Seward et al.
==620057== Using Valgrind-3.22.0 and LibVEX; rerun with -h for copyright info
==620057== Command: ./inventory
==620057== 
==620057== Invalid read of size 4
==620057==    at 0x109343: main (inventory.c:33)
==620057==  Address 0x4a780ac is 0 bytes after a block of size 12 alloc'd
==620057==    at 0x4846828: malloc (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==620057==    by 0x109298: main (inventory.c:26)
==620057== 
3 items, total 60
==620057== 
==620057== HEAP SUMMARY:
==620057==     in use at exit: 19 bytes in 3 blocks
==620057==   total heap usage: 9 allocs, 6 frees, 4,199 bytes allocated
==620057== 
==620057== 19 bytes in 3 blocks are definitely lost in loss record 1 of 1
==620057==    at 0x4846828: malloc (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==620057==    by 0x491643E: strdup (strdup.c:42)
==620057==    by 0x1091F5: item_new (inventory.c:13)
==620057==    by 0x1092DE: main (inventory.c:28)
==620057== 
==620057== LEAK SUMMARY:
==620057==    definitely lost: 19 bytes in 3 blocks
==620057==    indirectly lost: 0 bytes in 0 blocks
==620057==      possibly lost: 0 bytes in 0 blocks
==620057==    still reachable: 0 bytes in 0 blocks
==620057==         suppressed: 0 bytes in 0 blocks
==620057== 
==620057== For lists of detected and suppressed errors, rerun with: -s
==620057== ERROR SUMMARY: 2 errors from 2 contexts (suppressed: 0 from 0)
```

- **Invalid read of size 4** at line 33, **0 bytes after a block of size 12** allocated at line 26: the off-by-one
- **19 bytes in 3 blocks are definitely lost**, allocated by `strdup` in `item_new` (line 13): the three names
- add `--error-exitcode=1` in CI so that any error fails the run

---

## The fix, and a clean report

```c inventory_fixed.c
// tools03: inventory.c with both bugs fixed.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct item {
    char *name;
    int count;
};

static struct item *item_new(const char *name, int count) {
    struct item *it = malloc(sizeof *it);
    it->name = strdup(name);
    it->count = count;
    return it;
}

static void item_free(struct item *it) {
    free(it->name);                 // FIX 1: free what the item owns first
    free(it);
}

int main(void) {
    const char *names[] = {"bolts", "nuts", "washers"};
    int n = 3;
    struct item **items = malloc(n * sizeof *items);
    int *counts = malloc(n * sizeof *counts);
    for (int i = 0; i < n; i++) {
        items[i] = item_new(names[i], (i + 1) * 10);
        counts[i] = items[i]->count;
    }
    int total = 0;
    for (int i = 0; i < n; i++)     // FIX 2: < n, not <= n
        total += counts[i];
    printf("%d items, total %d\n", n, total);
    for (int i = 0; i < n; i++)
        item_free(items[i]);
    free(items);
    free(counts);
    return 0;
}
```

```sh
gcc -g -O0 -Wall inventory_fixed.c -o inventory_fixed
valgrind --leak-check=full ./inventory_fixed
```

```output
==620065== Memcheck, a memory error detector
==620065== Copyright (C) 2002-2022, and GNU GPL'd, by Julian Seward et al.
==620065== Using Valgrind-3.22.0 and LibVEX; rerun with -h for copyright info
==620065== Command: ./inventory_fixed
==620065== 
3 items, total 60
==620065== 
==620065== HEAP SUMMARY:
==620065==     in use at exit: 0 bytes in 0 blocks
==620065==   total heap usage: 9 allocs, 9 frees, 4,199 bytes allocated
==620065== 
==620065== All heap blocks were freed -- no leaks are possible
==620065== 
==620065== For lists of detected and suppressed errors, rerun with: -s
==620065== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
```

---

## AddressSanitizer: stops at the first error

```sh
gcc -g -O0 -fsanitize=address inventory.c -o inventory_asan
./inventory_asan
```

```output
=================================================================
==620073==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x50200000001c at pc 0x5f93ddb25701 bp 0x7ffc1dc20980 sp 0x7ffc1dc20970
READ of size 4 at 0x50200000001c thread T0
    #0 0x5f93ddb25700 in main /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory.c:33
    #1 0x7a771dc2a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #2 0x7a771dc2a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #3 0x5f93ddb25224 in _start (/home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory_asan+0x1224) (BuildId: 61c523dcd58ab750405ab1939a897b75361fe99e)

0x50200000001c is located 0 bytes after 12-byte region [0x502000000010,0x50200000001c)
allocated by thread T0 here:
    #0 0x7a771e0fd9c7 in malloc ../../../../src/libsanitizer/asan/asan_malloc_linux.cpp:69
    #1 0x5f93ddb25508 in main /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory.c:26
    #2 0x7a771dc2a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #3 0x7a771dc2a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #4 0x5f93ddb25224 in _start (/home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory_asan+0x1224) (BuildId: 61c523dcd58ab750405ab1939a897b75361fe99e)

SUMMARY: AddressSanitizer: heap-buffer-overflow /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory.c:33 in main
Shadow bytes around the buggy address:
  0x501ffffffd80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x501ffffffe00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x501ffffffe80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x501fffffff00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x501fffffff80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
=>0x502000000000: fa fa 00[04]fa fa 00 00 fa fa 06 fa fa fa 00 00
  0x502000000080: fa fa 05 fa fa fa 00 00 fa fa 00 fa fa fa fa fa
  0x502000000100: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
  0x502000000180: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
  0x502000000200: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
  0x502000000280: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
Shadow byte legend (one shadow byte represents 8 application bytes):
  Addressable:           00
  Partially addressable: 01 02 03 04 05 06 07 
  Heap left redzone:       fa
  Freed heap region:       fd
  Stack left redzone:      f1
  Stack mid redzone:       f2
  Stack right redzone:     f3
  Stack after return:      f5
  Stack use after scope:   f8
  Global redzone:          f9
  Global init order:       f6
  Poisoned by user:        f7
  Container overflow:      fc
  Array cookie:            ac
  Intra object redzone:    bb
  ASan internal:           fe
  Left alloca redzone:     ca
  Right alloca redzone:    cb
==620073==ABORTING
```

- same bug, line 33, **0 bytes after 12-byte region** allocated at line 26
- in the shadow bytes, `00[04]` is the 12-byte block (8 + 4 valid bytes), `fa` is a heap redzone
- no leak report and no program output: ASan aborted at the first error

---

## ASan in recover mode, with LeakSanitizer

```sh
gcc -g -O0 -fsanitize=address -fsanitize-recover=address inventory.c -o inventory_asan2
ASAN_OPTIONS=halt_on_error=0 ./inventory_asan2
```

(trimmed: only the end; the overflow report before it is the same as on the previous slide.)

```output
==620081==ERROR: LeakSanitizer: detected memory leaks

Direct leak of 19 byte(s) in 3 object(s) allocated from:
    #0 0x70a41c4f74e8 in strdup ../../../../src/libsanitizer/asan/asan_interceptors.cpp:578
    #1 0x5e41a4f76316 in item_new /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory.c:13
    #2 0x5e41a4f765a2 in main /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory.c:28
    #3 0x70a41c02a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #4 0x70a41c02a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #5 0x5e41a4f76224 in _start (/home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/inventory_asan2+0x1224) (BuildId: 25e48010c99b7986e6563689f017d5fab551663f)

SUMMARY: AddressSanitizer: 19 byte(s) leaked in 3 allocation(s).
3 items, total 60
```

---

## Uninitialised reads: memcheck and MSan, not ASan

```c uninit.c
// tools03: a branch on memory that was never written. Valgrind and MSan see it, ASan does not.
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *level = malloc(4 * sizeof *level);
    for (int i = 0; i < 3; i++)     // BUG: level[3] is never written
        level[i] = i;
    if (level[3] > 2)
        puts("warning: level high");
    else
        puts("level ok");
    free(level);
    return 0;
}
```

```sh
gcc -g -O0 uninit.c -o uninit
valgrind ./uninit
gcc -g -O0 -fsanitize=address uninit.c -o uninit_asan
./uninit_asan
clang -g -O0 -fsanitize=memory -fsanitize-memory-track-origins uninit.c -o uninit_msan
./uninit_msan
```

```output
==620090== Memcheck, a memory error detector
==620090== Copyright (C) 2002-2022, and GNU GPL'd, by Julian Seward et al.
==620090== Using Valgrind-3.22.0 and LibVEX; rerun with -h for copyright info
==620090== Command: ./uninit
==620090== 
==620090== Conditional jump or move depends on uninitialised value(s)
==620090==    at 0x1091DC: main (uninit.c:9)
==620090== 
level ok
==620090== 
==620090== HEAP SUMMARY:
==620090==     in use at exit: 0 bytes in 0 blocks
==620090==   total heap usage: 2 allocs, 2 frees, 4,112 bytes allocated
==620090== 
==620090== All heap blocks were freed -- no leaks are possible
==620090== 
==620090== Use --track-origins=yes to see where uninitialised values come from
==620090== For lists of detected and suppressed errors, rerun with: -s
==620090== ERROR SUMMARY: 1 errors from 1 contexts (suppressed: 0 from 0)
```

```output
level ok
```

```output
==620106==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5a256766e69b in main /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/uninit.c:9:9
    #1 0x796613a2a1c9 in __libc_start_call_main csu/../sysdeps/nptl/libc_start_call_main.h:58:16
    #2 0x796613a2a28a in __libc_start_main csu/../csu/libc-start.c:360:3
    #3 0x5a25675d62f4 in _start (/home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/uninit_msan+0x322f4) (BuildId: 09ce6611f507f880fd986cfc4bed639b22f04e76)

  Uninitialized value was created by a heap allocation
    #0 0x5a2567611f66 in malloc (/home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/uninit_msan+0x6df66) (BuildId: 09ce6611f507f880fd986cfc4bed639b22f04e76)
    #1 0x5a256766e3b7 in main /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/uninit.c:6:18
    #2 0x796613a2a1c9 in __libc_start_call_main csu/../sysdeps/nptl/libc_start_call_main.h:58:16
    #3 0x796613a2a28a in __libc_start_main csu/../csu/libc-start.c:360:3
    #4 0x5a25675d62f4 in _start (/home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/uninit_msan+0x322f4) (BuildId: 09ce6611f507f880fd986cfc4bed639b22f04e76)

SUMMARY: MemorySanitizer: use-of-uninitialized-value /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/uninit.c:9:9 in main
Exiting
```

- ASan tracks addressability only: `level[3]` is inside the block, so it says nothing
- MSan's documentation says all code should be instrumented, even libc; this tiny program got away without it

---

## A stack overrun: ASan, not memcheck

```c stack.c
// tools03: an off-by-one read on a STACK array. ASan sees it, Valgrind does not.
#include <stdio.h>

static int sum(const int *a, int n) {
    int s = 0;
    for (int i = 0; i <= n; i++)    // BUG: reads a[n]
        s += a[i];
    return s;
}

int main(void) {
    int a[4] = {1, 2, 3, 4};
    printf("sum %d\n", sum(a, 4));
    return 0;
}
```

```sh
gcc -g -O0 stack.c -o stack
valgrind ./stack
gcc -g -O0 -fsanitize=address stack.c -o stack_asan
./stack_asan
```

```output
==620115== Memcheck, a memory error detector
==620115== Copyright (C) 2002-2022, and GNU GPL'd, by Julian Seward et al.
==620115== Using Valgrind-3.22.0 and LibVEX; rerun with -h for copyright info
==620115== Command: ./stack
==620115== 
==620115== Conditional jump or move depends on uninitialised value(s)
==620115==    at 0x48CC0CB: __printf_buffer (vfprintf-process-arg.c:58)
==620115==    by 0x48CD73A: __vfprintf_internal (vfprintf-internal.c:1544)
==620115==    by 0x48C21B2: printf (printf.c:33)
==620115==    by 0x10920F: main (stack.c:13)
==620115== 
==620115== Use of uninitialised value of size 8
==620115==    at 0x48C10BB: _itoa_word (_itoa.c:183)
==620115==    by 0x48CBC9B: __printf_buffer (vfprintf-process-arg.c:155)
==620115==    by 0x48CD73A: __vfprintf_internal (vfprintf-internal.c:1544)
==620115==    by 0x48C21B2: printf (printf.c:33)
==620115==    by 0x10920F: main (stack.c:13)
==620115== 
==620115== Conditional jump or move depends on uninitialised value(s)
==620115==    at 0x48C10CC: _itoa_word (_itoa.c:183)
==620115==    by 0x48CBC9B: __printf_buffer (vfprintf-process-arg.c:155)
==620115==    by 0x48CD73A: __vfprintf_internal (vfprintf-internal.c:1544)
==620115==    by 0x48C21B2: printf (printf.c:33)
==620115==    by 0x10920F: main (stack.c:13)
==620115== 
==620115== Conditional jump or move depends on uninitialised value(s)
==620115==    at 0x48CBD89: __printf_buffer (vfprintf-process-arg.c:186)
==620115==    by 0x48CD73A: __vfprintf_internal (vfprintf-internal.c:1544)
==620115==    by 0x48C21B2: printf (printf.c:33)
==620115==    by 0x10920F: main (stack.c:13)
==620115== 
sum -16775894
==620115== 
==620115== HEAP SUMMARY:
==620115==     in use at exit: 0 bytes in 0 blocks
==620115==   total heap usage: 1 allocs, 1 frees, 4,096 bytes allocated
==620115== 
==620115== All heap blocks were freed -- no leaks are possible
==620115== 
==620115== Use --track-origins=yes to see where uninitialised values come from
==620115== For lists of detected and suppressed errors, rerun with: -s
==620115== ERROR SUMMARY: 18 errors from 4 contexts (suppressed: 0 from 0)
```

```output
=================================================================
==620123==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7f0056409030 at pc 0x55c9f35e72b8 bp 0x7ffed478bf50 sp 0x7ffed478bf40
READ of size 4 at 0x7f0056409030 thread T0
    #0 0x55c9f35e72b7 in sum /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/stack.c:7
    #1 0x55c9f35e745c in main /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/stack.c:13
    #2 0x7f005862a1c9 in __libc_start_call_main ../sysdeps/nptl/libc_start_call_main.h:58
    #3 0x7f005862a28a in __libc_start_main_impl ../csu/libc-start.c:360
    #4 0x55c9f35e7184 in _start (/home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/stack_asan+0x1184) (BuildId: 574b695e03dbfbe802f01cbc25e4b9b11af928ac)

Address 0x7f0056409030 is located in stack of thread T0 at offset 48 in frame
    #0 0x55c9f35e72dd in main /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/stack.c:11

  This frame has 1 object(s):
    [32, 48) 'a' (line 12) <== Memory access at offset 48 overflows this variable
HINT: this may be a false positive if your program uses some custom stack unwind mechanism, swapcontext or vfork
      (longjmp and C++ exceptions *are* supported)
SUMMARY: AddressSanitizer: stack-buffer-overflow /home/anurag/progressive-learning/src/tools/tools03_valgrind_memory/demo/stack.c:7 in sum
Shadow bytes around the buggy address:
  0x7f0056408d80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056408e00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056408e80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056408f00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056408f80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
=>0x7f0056409000: f1 f1 f1 f1 00 00[f3]f3 00 00 00 00 00 00 00 00
  0x7f0056409080: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056409100: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056409180: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056409200: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x7f0056409280: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
Shadow byte legend (one shadow byte represents 8 application bytes):
  Addressable:           00
  Partially addressable: 01 02 03 04 05 06 07 
  Heap left redzone:       fa
  Freed heap region:       fd
  Stack left redzone:      f1
  Stack mid redzone:       f2
  Stack right redzone:     f3
  Stack after return:      f5
  Stack use after scope:   f8
  Global redzone:          f9
  Global init order:       f6
  Poisoned by user:        f7
  Container overflow:      fc
  Array cookie:            ac
  Intra object redzone:    bb
  ASan internal:           fe
  Left alloca redzone:     ca
  Right alloca redzone:    cb
==620123==ABORTING
```

- memcheck cannot see overruns of stack or static arrays (its quick start says so); it only flagged the garbage value later, inside `printf`
- ASan names the variable: `'a' (line 12)`

---

## massif: memory that grows without a leak

```c cache.c
// tools03: a "cache" that never evicts. No leak: everything is freed at exit.
// But memory grows the whole run. massif shows where it comes from.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define RECORDS 4000

static char *make_record(int i) {
    char *r = malloc(1024);         // one 1 KiB record per request
    snprintf(r, 1024, "record %d", i);
    return r;
}

static char **cache_grow(char **cache, int n) {
    return realloc(cache, (n + 1) * sizeof *cache);
}

int main(void) {
    char **cache = NULL;
    char *scratch = malloc(256 * 1024);   // a fixed 256 KiB work buffer
    memset(scratch, 0, 256 * 1024);
    for (int i = 0; i < RECORDS; i++) {
        cache = cache_grow(cache, i);
        cache[i] = make_record(i);
    }
    printf("%d records cached, last: %s\n", RECORDS, cache[RECORDS - 1]);
    for (int i = 0; i < RECORDS; i++)
        free(cache[i]);
    free(cache);
    free(scratch);
    return 0;
}
```

```sh
gcc -g -O0 cache.c -o cache
valgrind --tool=massif --massif-out-file=massif.out ./cache
ms_print massif.out > out/ms_print.txt; head -36 out/ms_print.txt
```

```output
--------------------------------------------------------------------------------
Command:            ./cache
Massif arguments:   --massif-out-file=massif.out
ms_print arguments: massif.out
--------------------------------------------------------------------------------


    MB
4.221^                                                                     #  
     |                                                                  @::#  
     |                                                               :::@::#  
     |                                                           :::::::@::#  
     |                                                         @::::::::@::#  
     |                                                     ::::@::::::::@::#  
     |                                                  :::::: @::::::::@::#: 
     |                                               ::::::::: @::::::::@::#: 
     |                                            :::::::::::: @::::::::@::#: 
     |                                         ::::::::::::::: @::::::::@::#: 
     |                                     ::::::::::::::::::: @::::::::@::#: 
     |                                  :::::::::::::::::::::: @::::::::@::#::
     |                               ::::::::::::::::::::::::: @::::::::@::#::
     |                           :::@::::::::::::::::::::::::: @::::::::@::#::
     |                        :@::::@::::::::::::::::::::::::: @::::::::@::#::
     |                      :::@::::@::::::::::::::::::::::::: @::::::::@::#::
     |                  :::@:::@::::@::::::::::::::::::::::::: @::::::::@::#::
     |               ::::: @:::@::::@::::::::::::::::::::::::: @::::::::@::#::
     |            ::@::::: @:::@::::@::::::::::::::::::::::::: @::::::::@::#::
     |   :::::::::::@::::: @:::@::::@::::::::::::::::::::::::: @::::::::@::#::
   0 +----------------------------------------------------------------------->Mi
     0                                                                   3.059

Number of snapshots: 66
 Detailed snapshots: [6, 12, 17, 22, 49, 59, 62 (peak)]

--------------------------------------------------------------------------------
  n        time(i)         total(B)   useful-heap(B) extra-heap(B)    stacks(B)
```

---

## massif: the peak snapshot

```sh
P=$(grep -o "[0-9]* (peak)" out/ms_print.txt | cut -d" " -f1); sed -n "/^ *$P  /,/^\$/p" out/ms_print.txt
```

```output
 62      3,081,029        4,426,360        4,394,240        32,120            0
99.27% (4,394,240B) (heap allocation functions) malloc/new/new[], --alloc-fns, etc.
->92.54% (4,096,000B) 0x109201: make_record (cache.c:10)
| ->92.54% (4,096,000B) 0x1092D7: main (cache.c:25)
|   
->05.92% (262,144B) 0x109280: main (cache.c:21)
| 
->00.82% (36,096B) in 1+ places, all below ms_print's threshold (01.00%)
```

- columns: snapshot, time in instructions executed, total, useful heap, extra heap (allocator overhead), stacks
- 92.54% of the peak comes from `make_record` (line 10) called at line 25: the cache that never evicts

---

## The cost

```c work.c
// tools03: the same work timed natively, under ASan and under Valgrind.
// Many small allocations plus plain arithmetic; it prints its own wall time.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    long sum = 0;
    for (int round = 0; round < 200; round++) {
        int *v[1000];
        for (int i = 0; i < 1000; i++) {
            v[i] = malloc(64 * sizeof(int));
            for (int j = 0; j < 64; j++)
                v[i][j] = i + j;
        }
        for (int i = 0; i < 1000; i++) {
            for (int j = 0; j < 64; j++)
                sum += v[i][j];
            free(v[i]);
        }
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double ms = (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6;
    printf("sum %ld, %.1f ms\n", sum, ms);
    return 0;
}
```

```sh
gcc -O2 work.c -o work
./work; ./work; ./work
gcc -O2 -fsanitize=address work.c -o work_asan
./work_asan; ./work_asan; ./work_asan
valgrind -q ./work; valgrind -q ./work; valgrind -q ./work
```

```output
sum 6796800000, 44.2 ms
sum 6796800000, 44.3 ms
sum 6796800000, 62.9 ms
```

```output
sum 6796800000, 214.7 ms
sum 6796800000, 177.3 ms
sum 6796800000, 186.9 ms
```

```output
sum 6796800000, 593.9 ms
sum 6796800000, 683.6 ms
sum 6796800000, 796.3 ms
```

- measured on a small VPS: ASan about 4x, memcheck about 14x slower than native on this malloc-heavy loop
- the docs give typical figures of 2x for ASan and 20 to 30x for memcheck; it depends on the workload

---

## Cheat sheet

- `valgrind --leak-check=full ./prog`: invalid reads/writes on the heap, uninitialised values that matter, leaks, no rebuild
- leak kinds: **definitely** lost (fix), **indirectly** lost, **possibly** lost, **still reachable**
- `-fsanitize=address`: heap, stack and global overruns, use-after-free, double free, leaks (LSan); aborts at the first error
- recover mode: `-fsanitize-recover=address` plus `ASAN_OPTIONS=halt_on_error=0`
- uninitialised reads: memcheck or clang's `-fsanitize=memory` (MSan), not ASan
- `valgrind --tool=massif` + `ms_print`: heap over time and the allocation sites at the peak
- build with `-g`; never run an ASan binary under Valgrind
- ASan in every CI test run; memcheck for binaries you cannot rebuild and for focused hunts

Next: **tools04**, tracing with strace, ltrace, ftrace and bpftrace.
