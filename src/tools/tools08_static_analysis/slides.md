<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

GCC and clang on Linux. These outputs come from a small VPS: Ubuntu 24.04 with **GCC 13.3** and **clang 18.1**. The sanitizer step needs libasan/libubsan (they come with Ubuntu's GCC).

Every command below keeps only the warning lines (`grep`), so each tool's findings fit on one screen. Drop the `grep` to see the carets and the analyzers' paths.

```sh
gcc --version | head -1
clang --version | head -1
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
Ubuntu clang version 18.1.3 (1ubuntu1)
```

---

## buggy.c: 13 planted bugs

A tiny record parser, hand-written for this video. Every bug is marked `B1` to `B13` in a comment.

```c buggy.c
/* buggy.c: a small record parser with 13 planted bugs, B1..B13 (hand-written for
 * tools08). Which compiler warning or analyzer finds which one? */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct rec {
    char name[8];
    int score;
};

static const int bonus[4] = {0, 5, 10, 20};

static char grade(int score) {
    if (score >= 90) return 'A';
    if (score >= 50) return 'B';
}                                            /* B1: no return when score < 50 */

static const char *kind(int k) {
    const char *s = "other";
    switch (k) {
    case 0: s = "zero";                      /* B2: falls through into case 1 */
    case 1: s = "one"; break;
    }
    return s;
}

static int level_of(const char *arg) {
    int level;
    if (arg[0] == 'v') level = 2;
    else if (arg[0] == 'q') level = 0;
    return level;                            /* B3: uninitialised if arg is "x" */
}

static int in_range(int i, size_t n) {
    return i < n;                            /* B4: -1 < n is false (-1 becomes huge) */
}

static struct rec *make(const char *name, int score) {
    struct rec *r = malloc(sizeof *r);
    r->score = score;                        /* B5: malloc may return NULL */
    if (strlen(name) >= sizeof r->name)
        return NULL;                         /* B6: leaks r */
    strcpy(r->name, name);
    return r;
}

static int average(const int *v, int n) {
    double sum = 0;
    for (int i = 0; i < n; i++) {
        int sum = v[i];                      /* B7: shadows the outer sum */
        (void)sum;
    }
    int avg = sum / n;                       /* B8: double -> int, silently */
    return avg;
}

int main(int argc, char **argv) {
    const char *arg = argc > 1 ? argv[1] : "x";
    int idx = argc > 2 ? atoi(argv[2]) : 1;
    int scores[4];
    for (int i = 0; i <= 4; i++)             /* B9: writes scores[4] */
        scores[i] = 40 + 10 * i;
    size_t n = 4;
    printf("%d scores\n", n);                /* B10: %d for a size_t */
    struct rec *r = make("ada", scores[3]);
    if (r->score = 0)                        /* B11: = instead of == */
        puts("zero score");
    free(r);
    int last = r->score;                     /* B12: r used after free */
    printf("%c %s %d %d %d\n", grade(scores[0]), kind(idx), level_of(arg),
           in_range(-1, n), last);
    printf("bonus %d, average %d\n", bonus[idx], average(scores, 4));
    return 0;                                /* B13: bonus[idx]: idx comes from argv */
}
```

- Typos: B1 missing return, B2 fall-through, B7 shadowing, B11 `=` for `==`.
- Types: B4 signed/unsigned compare, B8 double to int, B10 `%d` for `size_t`.
- Memory: B3 uninitialised, B5 unchecked malloc, B6 leak, B9 overrun, B12 use after free. Input: B13.

---

## GCC with no flags

One warning, and only because this Ubuntu GCC turns format warnings on by default:

```sh
gcc -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:65:14: warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘size_t’ {aka ‘long unsigned int’} [-Wformat=]
```

- `-Wformat` catches B10 (`%d` for a `size_t`).

```sh
gcc -Q --help=warnings | grep -E -- '-Wformat( |=|-security )'
```

```output
  -Wformat                    		-Wformat=1
  -Wformat-security           		[enabled]
  -Wformat=<0,2>              		1
```

- Upstream GCC enables `-Wformat` with `-Wall`; without flags you get almost nothing.

---

## -Wall

Four findings: B10, B11, B1 and B12.

```sh
gcc -Wall -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:65:14: warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘size_t’ {aka ‘long unsigned int’} [-Wformat=]
buggy.c:67:9: warning: suggest parentheses around assignment used as truth value [-Wparentheses]
buggy.c:17:1: warning: control reaches end of non-void function [-Wreturn-type]
buggy.c:70:9: warning: pointer ‘r’ used after ‘free’ [-Wuse-after-free]
```

- `-Wuse-after-free=2` is part of `-Wall` since GCC 12.
- The GCC manual: "some warning flags are not implied by -Wall".

```sh
gcc -Q --help=warnings -Wall | grep -c '\[enabled\]'
```

```output
156
```

---

## -Wall -Wextra

Adds B4 (signed vs unsigned) and B2 (switch fall-through).

```sh
gcc -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:36:14: warning: comparison of integer expressions of different signedness: ‘int’ and ‘size_t’ {aka ‘long unsigned int’} [-Wsign-compare]
buggy.c:65:14: warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘size_t’ {aka ‘long unsigned int’} [-Wformat=]
buggy.c:67:9: warning: suggest parentheses around assignment used as truth value [-Wparentheses]
buggy.c:17:1: warning: control reaches end of non-void function [-Wreturn-type]
buggy.c:22:15: warning: this statement may fall through [-Wimplicit-fallthrough=]
buggy.c:70:9: warning: pointer ‘r’ used after ‘free’ [-Wuse-after-free]
```

- `-1 < n` with `size_t n` converts -1 to a huge unsigned value, so the result is false.
- An intended fall-through: write `[[fallthrough]];` (C23/C++17) or a `/* fall through */` comment.

```sh
gcc -Q --help=warnings -Wall -Wextra | grep -c '\[enabled\]'
```

```output
172
```

---

## The same flags with -O2

Three more warnings: they come from the optimiser's own analysis.

```sh
gcc -O2 -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:36:14: warning: comparison of integer expressions of different signedness: ‘int’ and ‘size_t’ {aka ‘long unsigned int’} [-Wsign-compare]
buggy.c:65:14: warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘size_t’ {aka ‘long unsigned int’} [-Wformat=]
buggy.c:67:9: warning: suggest parentheses around assignment used as truth value [-Wparentheses]
buggy.c:22:15: warning: this statement may fall through [-Wimplicit-fallthrough=]
buggy.c:17:1: warning: control reaches end of non-void function [-Wreturn-type]
buggy.c:70:9: warning: pointer ‘r’ used after ‘free’ [-Wuse-after-free]
buggy.c:63:19: warning: iteration 4 invokes undefined behavior [-Waggressive-loop-optimizations]
buggy.c:63:15: warning: array subscript 4 is above array bounds of ‘int[4]’ [-Warray-bounds=]
/usr/include/x86_64-linux-gnu/bits/stdio2.h:86:10: warning: ‘level’ may be used uninitialized [-Wmaybe-uninitialized]
```

- B9: the loop writes `scores[4]` (reported twice).
- B3: `level` may be used uninitialised; the location is a glibc header because inlining moved the code.
- Build your optimised configuration with warnings too.

---

## -Wshadow and -Wconversion

In neither `-Wall` nor `-Wextra`. They find B7 and B8.

```sh
gcc -O2 -Wall -Wextra -Wshadow -Wconversion -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:36:14: warning: comparison of integer expressions of different signedness: ‘int’ and ‘size_t’ {aka ‘long unsigned int’} [-Wsign-compare]
buggy.c:51:13: warning: declaration of ‘sum’ shadows a previous local [-Wshadow]
buggy.c:54:15: warning: conversion from ‘double’ to ‘int’ may change value [-Wfloat-conversion]
buggy.c:65:14: warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘size_t’ {aka ‘long unsigned int’} [-Wformat=]
buggy.c:67:9: warning: suggest parentheses around assignment used as truth value [-Wparentheses]
buggy.c:22:15: warning: this statement may fall through [-Wimplicit-fallthrough=]
buggy.c:17:1: warning: control reaches end of non-void function [-Wreturn-type]
buggy.c:70:9: warning: pointer ‘r’ used after ‘free’ [-Wuse-after-free]
buggy.c:63:19: warning: iteration 4 invokes undefined behavior [-Waggressive-loop-optimizations]
buggy.c:63:15: warning: array subscript 4 is above array bounds of ‘int[4]’ [-Warray-bounds=]
/usr/include/x86_64-linux-gnu/bits/stdio2.h:86:10: warning: ‘level’ may be used uninitialized [-Wmaybe-uninitialized]
```

- GCC's warnings have now found 10 of the 13 bugs.
- Still hidden: B5 (unchecked malloc), B6 (leak), B13 (unchecked index).
- Both flags are noisy in old code: turn them on for new code.

---

## clang 18: -Wall -Wextra

Five warnings, not the same five as GCC.

```sh
clang -Wall -Wextra -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:17:1: warning: non-void function does not return a value in all control paths [-Wreturn-type]
buggy.c:31:14: warning: variable 'level' is used uninitialized whenever 'if' condition is false [-Wsometimes-uninitialized]
buggy.c:29:14: note: initialize the variable 'level' to silence this warning
buggy.c:36:14: warning: comparison of integers of different signs: 'int' and 'size_t' (aka 'unsigned long') [-Wsign-compare]
buggy.c:65:27: warning: format specifies type 'int' but the argument has type 'size_t' (aka 'unsigned long') [-Wformat]
buggy.c:67:18: warning: using the result of an assignment as a condition without parentheses [-Wparentheses]
buggy.c:67:18: note: place parentheses around the assignment to silence this warning
5 warnings generated.
```

- Finds B3 without optimisation (`-Wsometimes-uninitialized`).
- Misses B9 (overrun), B2 (fall-through is not in clang's `-Wextra` for C) and B12 (no such warning).
- Build with both compilers in CI.

---

## clang -Weverything

Every warning clang knows, counted by flag.

```sh
clang -Weverything -c buggy.c -o /dev/null 2>&1 | grep -o '\[-W[a-z-]*\]' | sort | uniq -c
```

```output
      2 [-Wdeclaration-after-statement]
      1 [-Wfloat-conversion]
      1 [-Wformat]
      1 [-Wimplicit-fallthrough]
      1 [-Wparentheses]
      1 [-Wreturn-type]
      1 [-Wshadow]
      1 [-Wsign-compare]
      1 [-Wsometimes-uninitialized]
      1 [-Wswitch-default]
      6 [-Wunsafe-buffer-usage]
```

- Useful additions: `-Wimplicit-fallthrough`, `-Wshadow`, `-Wfloat-conversion`.
- Noise for most projects: `-Wunsafe-buffer-usage`, `-Wdeclaration-after-statement`, `-Wswitch-default`.
- Use it to discover warnings, then enable them by name.

---

## -Werror

Warnings become a failed build.

```sh
gcc -Wall -Werror -c buggy.c -o /dev/null 2>&1 | grep -E 'error'
```

```output
buggy.c:65:14: error: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘size_t’ {aka ‘long unsigned int’} [-Werror=format=]
buggy.c:67:9: error: suggest parentheses around assignment used as truth value [-Werror=parentheses]
buggy.c:17:1: error: control reaches end of non-void function [-Werror=return-type]
buggy.c:70:9: error: pointer ‘r’ used after ‘free’ [-Werror=use-after-free]
cc1: all warnings being treated as errors
```

- Use it in CI; do not ship it in the build files your users run.
- Middle way: `-Werror=return-type` (and others) for the warnings you never want.
- Silence a false positive at that one line, with a comment saying why.

---

## gcc -fanalyzer

Path-sensitive analysis (GCC calls it coverage-guided symbolic execution).

```sh
gcc -fanalyzer -c buggy.c -o /dev/null 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:65:14: warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘size_t’ {aka ‘long unsigned int’} [-Wformat=]
buggy.c:32:12: warning: use of uninitialized value ‘level’ [CWE-457] [-Wanalyzer-use-of-uninitialized-value]
buggy.c:41:14: warning: dereference of possibly-NULL ‘r’ [CWE-690] [-Wanalyzer-possible-null-dereference]
buggy.c:70:9: warning: use after ‘free’ of ‘r’ [CWE-416] [-Wanalyzer-use-after-free]
```

- Finds B3, B5 (possibly-NULL dereference) and B12; the format warning is the default `-Wformat`.
- Misses the leak B6.
- GCC 13 manual: "The analyzer is only suitable for use on C code in this release."

---

## clang --analyze, and its loop limit

The Clang Static Analyzer (the engine behind clang-tidy's `clang-analyzer-*` checks).

```sh
clang --analyze -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'
clang --analyze -Xanalyzer -analyzer-max-loop -Xanalyzer 6 -o /dev/null buggy.c 2>&1 | grep -E 'warning|error'
```

```output
buggy.c:22:13: warning: Value stored to 's' is never read [deadcode.DeadStores]
buggy.c:32:5: warning: Undefined or garbage value returned to caller [core.uninitialized.UndefReturn]
buggy.c:43:16: warning: Potential leak of memory pointed to by 'r' [unix.Malloc]
3 warnings generated.
buggy.c:22:13: warning: Value stored to 's' is never read [deadcode.DeadStores]
buggy.c:32:5: warning: Undefined or garbage value returned to caller [core.uninitialized.UndefReturn]
buggy.c:70:16: warning: Use of memory after it is freed [unix.Malloc]
3 warnings generated.
```

- Default run: B2 (as a dead store), B3 and the leak B6; no use after free.
- The analyzer goes through a loop only a limited number of times; our loop runs 5 times, so the code after it was not reached.
- With `-analyzer-max-loop 6` it reports B12 at line 70, and the leak warning disappears (`make("ada")` is now analyzed in context).

---

## clang-tidy (not run here)

clang-tidy was not installed on the VPS, so these files were written but **not run**; there is no output to show. On Ubuntu: `sudo apt install clang-tidy`.

```yaml .clang-tidy
---
# tools08: a starting set of clang-tidy checks (hand-written; clang-tidy was not
# installed on the VPS where this video's demo ran, so tidy.sh was not run there).
Checks: >
  -*,
  bugprone-*,
  cert-*,
  clang-analyzer-*,
  performance-*,
  -bugprone-easily-swappable-parameters
WarningsAsErrors: 'clang-analyzer-*'
```

```sh tidy.sh
#!/bin/sh
# clang-tidy on the same file (NOT run for the video: clang-tidy is not installed on
# the small VPS, and installing packages there is not allowed). On Ubuntu 24.04:
#   sudo apt install clang-tidy
# It reads .clang-tidy from this directory. Flags after -- are the compile flags.
clang-tidy buggy.c -- -Wall -Wextra
# In a CMake project, export compile_commands.json and point clang-tidy at it:
#   cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
#   clang-tidy -p build src/*.c
```

- Check families: `bugprone-*`, `cert-*`, `clang-analyzer-*`, `performance-*`, `modernize-*`, `readability-*`.
- It needs each file's compile flags: after `--`, or from `compile_commands.json` (`-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`).

---

## At run time: ASan and UBSan

Sanitizers check what really happens, on the paths this run executes. `-ffile-prefix-map` keeps the paths short.

```sh
gcc -g -ffile-prefix-map=$PWD=. -fsanitize=address,undefined buggy.c -o buggy_asan 2>/dev/null
./buggy_asan v 1 2>&1 | grep -E 'ERROR|WRITE|#0|SUMMARY'
```

```output
==841698==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x796d8a409030 at pc 0x5e63339b0b41 bp 0x7ffe65301730 sp 0x7ffe65301720
WRITE of size 4 at 0x796d8a409030 thread T0
    #0 0x5e63339b0b40 in main buggy.c:63
    #0 0x5e63339b07f3 in main buggy.c:58
SUMMARY: AddressSanitizer: stack-buffer-overflow buggy.c:63 in main
```

- The overrun B9 is caught at line 63; the run stops at the first error.
- B13 (`bonus[idx]` with `idx` from argv) was found by no static tool: it needs a test or a fuzzer with bad input.

---

## fixed.c: every tool is quiet

```c fixed.c
/* fixed.c: buggy.c with B1..B13 fixed (hand-written for tools08). Builds with
 * -Wall -Wextra -Wshadow -Wconversion -Werror, -fanalyzer and clang --analyze. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct rec {
    char name[8];
    int score;
};

static const int bonus[4] = {0, 5, 10, 20};

static char grade(int score) {
    if (score >= 90) return 'A';
    if (score >= 50) return 'B';
    return 'C';                              /* B1 */
}

static const char *kind(int k) {
    switch (k) {                             /* B2: no fall-through */
    case 0: return "zero";
    case 1: return "one";
    default: return "other";
    }
}

static int level_of(const char *arg) {
    int level = 1;                           /* B3: a default */
    if (arg[0] == 'v') level = 2;
    else if (arg[0] == 'q') level = 0;
    return level;
}

static int in_range(int i, size_t n) {
    return i >= 0 && (size_t)i < n;          /* B4 */
}

static struct rec *make(const char *name, int score) {
    if (strlen(name) >= sizeof ((struct rec *)0)->name)
        return NULL;                         /* B6: check before allocating */
    struct rec *r = malloc(sizeof *r);
    if (!r)
        return NULL;                         /* B5 */
    r->score = score;
    strcpy(r->name, name);
    return r;
}

static int average(const int *v, int n) {
    long sum = 0;                            /* B8: integer maths, no hidden conversion */
    for (int i = 0; i < n; i++)
        sum += v[i];                         /* B7: one sum */
    return (int)(sum / n);
}

int main(int argc, char **argv) {
    const char *arg = argc > 1 ? argv[1] : "x";
    int idx = argc > 2 ? atoi(argv[2]) : 1;
    int scores[4];
    for (int i = 0; i < 4; i++)              /* B9 */
        scores[i] = 40 + 10 * i;
    size_t n = 4;
    printf("%zu scores\n", n);               /* B10 */
    struct rec *r = make("ada", scores[3]);
    if (!r)
        return 1;
    if (r->score == 0)                       /* B11 */
        puts("zero score");
    int last = r->score;
    free(r);                                 /* B12: freed after the last use */
    printf("%c %s %d %d %d\n", grade(scores[0]), kind(idx), level_of(arg),
           in_range(-1, n), last);
    if (!in_range(idx, 4)) {                 /* B13 */
        fflush(stdout);
        fprintf(stderr, "bad index %d\n", idx);
        return 1;
    }
    printf("bonus %d, average %d\n", bonus[idx], average(scores, 4));
    return 0;
}
```

```sh
gcc -O2 -Wall -Wextra -Wshadow -Wconversion -Werror -fanalyzer -c fixed.c -o /dev/null && echo gcc: clean
clang -Wall -Wextra -Wshadow -Wconversion -Werror -c fixed.c -o /dev/null && echo clang: clean
clang --analyze -o /dev/null fixed.c && echo clang --analyze: clean
gcc -g -fsanitize=address,undefined fixed.c -o fixed_asan && ./fixed_asan v 1 && ./fixed_asan v 7
```

```output
gcc: clean
clang: clean
clang --analyze: clean
4 scores
C one 2 0 70
bonus 5, average 55
4 scores
C other 2 0 70
bad index 7
```

- Index 1 prints the bonus; index 7 is rejected with `bad index 7` (on stderr).
- Remove the binaries afterwards: `rm -f buggy_asan fixed_asan`.

---

## Cheat sheet

- Never compile without warnings: `-Wall -Wextra` everywhere; `-Wshadow -Wconversion` for new code.
- Some GCC warnings (array bounds, maybe-uninitialized) only appear with optimisation: check the `-O2` build too.
- GCC and clang find different bugs: build with both in CI.
- `-Weverything` is for discovering warnings, not a baseline.
- `-Werror` in CI, never in shipped build files; `-Werror=<name>` for the ones you never want.
- Analyzers (`-fanalyzer` for C, `clang --analyze`, clang-tidy) find memory bugs on paths, but are neither sound nor complete.
- Input-dependent bugs need tests, sanitizers and fuzzing.

Next: **tools09_reading_assembly**, reading compiler output: registers, calls, loads and stores, `-O0` vs `-O2`.
