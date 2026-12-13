<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

**clang** with libFuzzer and AddressSanitizer (Ubuntu's `clang` package has both), plus `xxd`. These outputs are from clang 18.1.3 on Ubuntu 24.04, on a small VPS (2 vCPU Xeon E5-2680 v4, 653 MB RAM).

```sh
clang --version | head -1
```

```output
Ubuntu clang version 18.1.3 (1ubuntu1)
```

Four files: the parser (`tlv.h`, `tlv.c`), its unit tests and the fuzz harness.

---

## The parser

A made-up format: magic `TLV1`, then records of type, length and value. It has two bugs; `-DFIX1` and `-DFIX2` build the fixed versions.

```c tlv.h
// tlv.h: a tiny parser for a made-up record format (see tlv.c).
#pragma once
#include <stddef.h>
#include <stdint.h>

struct tlv_info {
    char name[32];    // from a type 1 record
    unsigned avg;     // average of the numbers in a type 2 record
    int crc_ok;       // a type 3 record matched the byte sum of the records before it
    unsigned records; // number of records parsed
};

// 0 on success, a negative number for malformed input.
int tlv_parse(const uint8_t *data, size_t size, struct tlv_info *out);
```

```c tlv.c
// tlv.c: a tiny parser for a made-up record format, with two real bugs.
// Input: the magic "TLV1", then records of: type (1 byte), len (1 byte), value.
//   type 1: name    len bytes of text, at most 31
//   type 2: numbers len/2 little-endian u16 values; we keep their average
//   type 3: crc     4 bytes, little-endian: the byte sum of the earlier values
//   other types are skipped
// Build with -DFIX1 and/or -DFIX2 to get the fixed versions.
#include <string.h>

#include "tlv.h"

static uint32_t add_bytes(uint32_t sum, const uint8_t *p, size_t n) {
    for (size_t i = 0; i < n; i++)
        sum += p[i];
    return sum;
}

int tlv_parse(const uint8_t *data, size_t size, struct tlv_info *out) {
    memset(out, 0, sizeof *out);
    if (size < 4 || memcmp(data, "TLV1", 4) != 0)
        return -1;
    const uint8_t *p = data + 4, *end = data + size;
    uint32_t sum = 0;
    while (p < end) {
        if (end - p < 2)
            return -2; // a record needs type and len
        uint8_t type = p[0], len = p[1];
        p += 2;
        switch (type) {
        case 1: // name
            if (len > end - p || len > 31)
                return -3;
            memcpy(out->name, p, len);
            out->name[len] = '\0';
            break;
        case 2: { // numbers: their average
            if (len > end - p)
                return -3;
            unsigned n = len / 2, total = 0;
            for (unsigned i = 0; i < n; i++)
                total += p[2 * i] | p[2 * i + 1] << 8;
#ifdef FIX2
            out->avg = n ? total / n : 0;
#else
            out->avg = total / n; // BUG 2: n is 0 when len < 2
#endif
            break;
        }
        case 3: { // crc: always 4 bytes, len is ignored
#ifdef FIX1
            if (end - p < 4)
                return -3;
#else
            if (end - p < 2) // BUG 1: reads 4 bytes, checks for 2
                return -3;
#endif
            uint32_t crc = p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24;
            out->crc_ok = (crc == sum);
            p += 4;
            out->records++;
            continue;
        }
        default: // unknown type: skip it
            if (len > end - p)
                return -3;
        }
        sum = add_bytes(sum, p, len);
        p += len;
        out->records++;
    }
    return 0;
}
```

---

## Unit tests: all pass

```c test_tlv.c
// test_tlv.c: hand-written unit tests. They all pass, with both bugs still in tlv.c.
#include <stdio.h>
#include <string.h>

#include "tlv.h"

#define INPUT(s) (const uint8_t *)(s), sizeof(s) - 1

static int failed;

static void check(const char *what, int cond) {
    printf("%-34s %s\n", what, cond ? "ok" : "FAIL");
    failed += !cond;
}

int main(void) {
    struct tlv_info i;
    check("name record", tlv_parse(INPUT("TLV1\x01\x03" "bob"), &i) == 0 && strcmp(i.name, "bob") == 0);
    check("average of 10 and 20", tlv_parse(INPUT("TLV1\x02\x04\x0a\x00\x14\x00"), &i) == 0 && i.avg == 15);
    check("name + matching crc", tlv_parse(INPUT("TLV1\x01\x02" "hi" "\x03\x04\xd1\x00\x00\x00"), &i) == 0 && i.crc_ok);
    check("bad magic is rejected", tlv_parse(INPUT("TLV2"), &i) == -1);
    check("name longer than 31 is rejected", tlv_parse(INPUT("TLV1\x01\x20" "0123456789abcdef0123456789abcdef"), &i) == -3);
    check("truncated record is rejected", tlv_parse(INPUT("TLV1\x01\x09" "abc"), &i) == -3);
    printf("%d failed\n", failed);
    return failed != 0;
}
```

```sh
clang -g -O1 test_tlv.c tlv.c -o test_tlv
./test_tlv
```

```output
name record                        ok
average of 10 and 20               ok
name + matching crc                ok
bad magic is rejected              ok
name longer than 31 is rejected    ok
truncated record is rejected       ok
0 failed
```

- Every record type is tested, and both bugs are still in `tlv.c`.

---

## The harness

```c fuzz_tlv.c
// fuzz_tlv.c: the libFuzzer harness. libFuzzer calls this function with every
// input it generates; any crash or sanitizer report counts as a finding.
#include "tlv.h"

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    struct tlv_info info;
    tlv_parse(data, size, &info);
    return 0; // values other than 0 and -1 are reserved
}
```

```sh
clang -g -O1 -fdebug-prefix-map=$(pwd)=. -fsanitize=fuzzer,address fuzz_tlv.c tlv.c -o fuzz_tlv
mkdir corpus
```

- `fuzzer` adds edge counters and links libFuzzer's `main()`; `address` adds AddressSanitizer.
- `-fdebug-prefix-map` only makes the file names in reports relative.

---

## First run (trimmed: the NEW and REDUCE lines in the middle are left out)

```sh
./fuzz_tlv -seed=1 -exact_artifact_path=crash1.bin corpus 2>&1 | grep -v -E '^ +#([2-9]|1[0-9]) '
```

```output
INFO: Running with entropic power schedule (0xFF, 100).
INFO: Seed: 1
INFO: Loaded 1 modules   (25 inline 8-bit counters): 25 [0x652980a7cf00, 0x652980a7cf19), 
INFO: Loaded 1 PC tables (25 PCs): 25 [0x652980a7cf20,0x652980a7d0b0), 
INFO:        0 files found in corpus
INFO: -max_len is not provided; libFuzzer will not generate inputs larger than 4096 bytes
INFO: A corpus is not provided, starting from an empty corpus
#2	INITED cov: 3 ft: 4 corp: 1/1b exec/s: 0 rss: 31Mb
#12	NEW    cov: 4 ft: 5 corp: 2/5b lim: 4 exec/s: 0 rss: 32Mb L: 4/4 MS: 5 CrossOver-InsertByte-CopyPart-ChangeBit-CrossOver-
#2696	NEW    cov: 6 ft: 7 corp: 3/26b lim: 29 exec/s: 0 rss: 33Mb L: 21/21 MS: 4 InsertRepeatedBytes-CopyPart-ChangeBinInt-CMP- DE: "TLV1"-
#2699	NEW    cov: 10 ft: 11 corp: 4/39b lim: 29 exec/s: 0 rss: 33Mb L: 13/21 MS: 3 CMP-CMP-PersAutoDict- DE: "\005\000\000\000\000\000\000\000"-"TLV1"-"TLV1"-
#2718	NEW    cov: 11 ft: 12 corp: 5/44b lim: 29 exec/s: 0 rss: 33Mb L: 5/21 MS: 4 CMP-ChangeBit-InsertByte-CrossOver- DE: "\001\000\000\000\000\000\000\000"-
```

```output
#4262	NEW    cov: 21 ft: 44 corp: 23/398b lim: 29 exec/s: 0 rss: 34Mb L: 24/29 MS: 1 ChangeBinInt-
AddressSanitizer:DEADLYSIGNAL
=================================================================
==666435==ERROR: AddressSanitizer: FPE on unknown address 0x652980a368fb (pc 0x652980a368fb bp 0x7ffc55881730 sp 0x7ffc558816e0 T0)
    #0 0x652980a368fb in tlv_parse tlv.c:45:30
    #1 0x652980a36428 in LLVMFuzzerTestOneInput fuzz_tlv.c:7:5
```

- `DE: "TLV1"` at execution 2696: the magic came from the `memcmp` operands (compare tracing).
- After execution 4262: `FPE` at `tlv.c:45:30`, the `total / n` with `n == 0`.

---

## Look at it, reproduce it

```sh
xxd crash1.bin
./fuzz_tlv crash1.bin 2>&1 | grep -E 'ERROR|#0|#1|SUMMARY'
```

```output
00000000: 544c 5631 0200 0000 0000 efff 0000 0000  TLV1............
00000010: 0d00 0000 0000 0000                      ........
```

```output
==666442==ERROR: AddressSanitizer: FPE on unknown address 0x60def46558fb (pc 0x60def46558fb bp 0x7fff546f11f0 sp 0x7fff546f11a0 T0)
    #0 0x60def46558fb in tlv_parse tlv.c:45:30
    #1 0x60def4655428 in LLVMFuzzerTestOneInput fuzz_tlv.c:7:5
SUMMARY: AddressSanitizer: FPE tlv.c:45:30 in tlv_parse
```

- Passing a file instead of a directory runs only that input.

---

## Minimize the crash

```sh
./fuzz_tlv -minimize_crash=1 -runs=10000 -exact_artifact_path=min1.bin crash1.bin 2>&1 | grep CRASH_MIN
xxd min1.bin
```

```output
CRASH_MIN: minimizing crash input: 'crash1.bin' (24 bytes)
CRASH_MIN: minimizing crash input: 'min1.bin' (22 bytes)
CRASH_MIN: minimizing crash input: 'min1.bin' (12 bytes)
CRASH_MIN: minimizing crash input: 'min1.bin' (9 bytes)
CRASH_MIN: minimizing crash input: 'min1.bin' (6 bytes)
CRASH_MIN: failed to minimize beyond min1.bin (6 bytes), exiting
```

```output
00000000: 544c 5631 0200                           TLV1..
```

(trimmed: only the "minimizing" lines and the last line are shown)

- 24 bytes down to 6: `TLV1`, type 2, length 0. Keep it as a regression test.

---

## Without compare tracing

```sh
ls corpus | wc -l
mkdir nocmp
./fuzz_tlv -seed=1 -use_cmp=0 -runs=2000000 nocmp 2>&1 | tail -2
```

```output
22
```

```output
#2000000	DONE   cov: 4 ft: 5 corp: 2/5b lim: 4096 exec/s: 666666 rss: 185Mb
Done 2000000 runs in 3 second(s)
```

- The first run kept 22 corpus inputs. With `-use_cmp=0`, 2 million runs stay at `cov: 4`: random mutation never guesses the 4-byte magic.

---

## Fix bug 2, fuzz again

```sh
clang -g -O1 -fdebug-prefix-map=$(pwd)=. -DFIX2 -fsanitize=fuzzer,address fuzz_tlv.c tlv.c -o fuzz_tlv2
mkdir corpus2
./fuzz_tlv2 -seed=1 -exact_artifact_path=crash2.bin corpus2 2>&1 | grep -E 'ERROR|READ of|in tlv_parse|in LLVMFuzzer|is located|SUMMARY|^0x|Test unit'
./fuzz_tlv2 -minimize_crash=1 -runs=10000 -exact_artifact_path=min2.bin crash2.bin 2>&1 | grep CRASH_MIN | tail -2
xxd min2.bin
```

```output
==666513==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x502000020258 at pc 0x63b8012b1b40 bp 0x7ffd285f13a0 sp 0x7ffd285f1398
READ of size 1 at 0x502000020258 thread T0
    #0 0x63b8012b1b3f in tlv_parse tlv.c:57:47
    #1 0x63b8012b1428 in LLVMFuzzerTestOneInput fuzz_tlv.c:7:5
0x502000020258 is located 0 bytes after 8-byte region [0x502000020250,0x502000020258)
SUMMARY: AddressSanitizer: heap-buffer-overflow tlv.c:57:47 in tlv_parse
0x54,0x4c,0x56,0x31,0x3,0x8,0x32,0xff,
artifact_prefix='./'; Test unit written to crash2.bin
```

```output
CRASH_MIN: executing: ./fuzz_tlv2 -runs=10000 crash2.bin -minimize_crash_internal_step=1 -exact_artifact_path=min2.bin 2>&1
CRASH_MIN: failed to minimize beyond min2.bin (8 bytes), exiting
```

```output
00000000: 544c 5631 0308 32ff                      TLV1..2.
```

- `READ of size 1`, 0 bytes after the 8-byte input: the crc case checks for 2 bytes and reads 4 (`tlv.c:57:47` is `p[2]`).

---

## Both fixed

```sh
clang -g -O1 -fdebug-prefix-map=$(pwd)=. -DFIX1 -DFIX2 -fsanitize=fuzzer,address fuzz_tlv.c tlv.c -o fuzz_tlv3
mkdir corpus3
./fuzz_tlv3 -seed=1 -max_total_time=10 corpus3 2>&1 | grep -E 'DONE|^Done'
```

```output
#2062947	DONE   cov: 27 ft: 125 corp: 72/5349b lim: 4096 exec/s: 187540 rss: 326Mb
Done 2062947 runs in 11 second(s)
```

- Measured on a small VPS: about 188,000 runs per second with ASan, and no crash in 10 seconds. Not a proof, just nothing found.
- rss reached 326 MB: on a small machine, consider `-rss_limit_mb` (default 2048).

---

## Cheat sheet

- harness: `int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size)`, return 0
- build: `clang -g -O1 -fsanitize=fuzzer,address harness.c code.c`
- run: `./fuzzer corpus_dir` (add `-seed=N` to repeat a run, `-max_total_time=S` to stop)
- reproduce: `./fuzzer crash-file`; shrink: `-minimize_crash=1 -runs=N`
- `-exact_artifact_path=f` names the crash file; `-dict=f` adds tokens; `-merge=1` keeps a small corpus
- `cov:` edges, `ft:` features, `corp:` corpus inputs/bytes, `MS:` mutation sequence
- always fuzz with a sanitizer; keep the corpus and the minimized crashes

Next: **tools06**, git internals.
