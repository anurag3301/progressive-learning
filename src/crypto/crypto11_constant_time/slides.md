## What you need

A Linux shell on an x86-64 machine with gcc and python3 (these outputs are from **gcc 13.3** on Ubuntu 24.04, measured on a small VPS).

Put every file from the next slides in one folder. Everything here measures your own function, inside your own program.

```sh
gcc --version | head -1
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

---

## Two ways to compare, and a stopwatch

This header is shared by the next two programs.

```c same.h
// crypto11: two ways to compare a secret with a guess, and a stopwatch.
#include <stdio.h>
#include <string.h>
#include <time.h>

// (noipa: the compiler must really make every call, even if nobody uses the answer)
// stops at the first difference
__attribute__((noipa)) int same_early(const char *a, const char *b, int n) {
    for (int i = 0; i < n; i++)
        if (a[i] != b[i])
            return 0;
    return 1;
}

// always looks at everything, and decides at the end
__attribute__((noipa)) int same_steady(const char *a, const char *b, int n) {
    unsigned char diff = 0;
    for (int i = 0; i < n; i++)
        diff |= a[i] ^ b[i];
    return diff == 0;
}

typedef int (*compare)(const char *, const char *, int);

static double now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e9 + t.tv_nsec;
}

// nanoseconds for one compare: 1000 calls per try, and the best of many tries
static double measure(compare same, const char *secret, const char *guess, int n) {
    double best = 1e18;
    for (int t = 0; t < 300; t++) {
        double a = now_ns();
        for (int k = 0; k < 1000; k++) {
            same(secret, guess, n);
            __builtin_ia32_lfence();    // x86: finish this call before the next one starts
        }
        double b = now_ns();
        if (b - a < best)
            best = b - a;
    }
    return best / 1000;
}
```

- `same_early` returns at the first difference: its time depends on the secret
- `same_steady` collects all differences in `diff` and looks at it once, at the end
- `measure` asks 1000 times, divides, and keeps the best of 300 tries
- `lfence` keeps two calls from overlapping inside the CPU. Without it, our times had dents in the staircase

---

## The staircase

```c timing.c
// crypto11: how long does a compare take, when more and more letters are right?
#include "same.h"

int main(void) {
    const char *secret = "opensesame";
    const char *guess[] = {"xxxxxxxxxx", "opxxxxxxxx", "openxxxxxx",
                           "opensexxxx", "opensesaxx", "opensesame"};
    printf("%-12s %8s %8s\n", "guess", "early", "steady");
    for (int i = 0; i < 6; i++)
        printf("%-12s %5.1f ns %5.1f ns\n", guess[i],
               measure(same_early, secret, guess[i], 10),
               measure(same_steady, secret, guess[i], 10));
}
```

```sh
gcc -O2 -Wall -Wextra timing.c -o timing
./timing
```

```output
guess           early   steady
xxxxxxxxxx     8.0 ns  14.7 ns
opxxxxxxxx     9.6 ns  14.6 ns
openxxxxxx    10.5 ns  14.6 ns
opensexxxx    12.1 ns  14.7 ns
opensesaxx    13.4 ns  14.6 ns
opensesame    14.2 ns  14.7 ns
```

- **early** climbs with every letter that's right
- **steady** stays flat, whatever you guess
- your numbers will differ. The shape is what matters

---

## Let the clock spell the secret

```c guess.c
// crypto11: find our own toy secret, letter by letter, only by looking at the clock.
// The slowest letter wins. Everything happens inside this one program.
#include "same.h"

static const char *secret = "opensesame";

static void attack(const char *name, compare same) {
    char guess[11] = "..........";
    int tries = 0;
    printf("%s\n", name);
    for (int pos = 0; pos < 10; pos++) {
        double slowest = 0;
        char pick = '?';
        for (char c = 'a'; c <= 'z'; c++) {
            guess[pos] = c;
            tries++;
            double t = measure(same, secret, guess, 10);
            if (same(secret, guess, 10)) { pick = c; break; }   // the door opened
            if (t > slowest) { slowest = t; pick = c; }
        }
        guess[pos] = pick;
        printf("  %s\n", guess);
    }
    printf("  %s after %d guesses\n", strcmp(guess, secret) ? "wrong" : "found", tries);
}

int main(void) {
    attack("early exit:", same_early);
    attack("steady:", same_steady);
}
```

```sh
gcc -O2 -Wall -Wextra guess.c -o guess
./guess
```

```output
early exit:
  o.........
  op........
  ope.......
  open......
  opens.....
  opense....
  openses...
  opensesa..
  opensesam.
  opensesame
  found after 239 guesses
steady:
  a.........
  af........
  afa.......
  afaa......
  afaat.....
  afaata....
  afaataf...
  afaatafa..
  afaatafaa.
  afaatafaad
  wrong after 260 guesses
```

- for each place, the slowest letter wins
- 239 guesses instead of 26 to the power of 10, about 141 trillion
- noise can win: in five more runs on our VPS, the early-exit attack found the secret three times. Run it again if it gets lost
- the last letter needs no clock: the right guess simply opens the door

---

## What the compiler made of it

The early version has a jump that depends on the letters.

```sh
objdump -d --no-show-raw-insn --no-addresses --disassemble=same_early timing | grep -A 30 "<same_early>:"
```

```output
<same_early>:
	endbr64
	test   %edx,%edx
	jle    <same_early+0x28>
	movslq %edx,%rdx
	xor    %eax,%eax
	jmp    <same_early+0x19>
	nop
	add    $0x1,%rax
	cmp    %rax,%rdx
	je     <same_early+0x28>
	movzbl (%rsi,%rax,1),%ecx
	cmp    %cl,(%rdi,%rax,1)
	je     <same_early+0x10>
	xor    %eax,%eax
	ret
	nopl   (%rax)
	mov    $0x1,%eax
	ret
```

- `cmp %cl,...` and the `je` after it: keep going, or leave

---

## The steady version

```sh
objdump -d --no-show-raw-insn --no-addresses --disassemble=same_steady timing | grep -A 40 "<same_steady>:"
```

```output
<same_steady>:
	endbr64
	test   %edx,%edx
	jle    <same_steady+0x30>
	movslq %edx,%rdx
	xor    %eax,%eax
	xor    %r8d,%r8d
	movzbl (%rdi,%rax,1),%ecx
	xor    (%rsi,%rax,1),%cl
	add    $0x1,%rax
	or     %ecx,%r8d
	cmp    %rdx,%rax
	jne    <same_steady+0x10>
	xor    %eax,%eax
	test   %r8b,%r8b
	sete   %al
	ret
	nopl   0x0(%rax)
	mov    $0x1,%eax
	ret
```

- `xor` and `or` for every letter, and no jump that depends on them
- the only loop condition is the length
- nothing in C promises this. Another compiler or flag may choose differently, so leave it to people who watch for that

---

## The one to use

```python library.py
# crypto11: in real code, use the compare function your library already has.
import hashlib
import hmac

key = b"a key for this demo only"
good = hmac.new(key, b"pay 10 euros", hashlib.sha256).digest()
bad = hmac.new(key, b"pay 9999 euros", hashlib.sha256).digest()

print("right tag:", hmac.compare_digest(good, good))
print("wrong tag:", hmac.compare_digest(good, bad))
```

```sh
python3 library.py
```

```output
right tag: True
wrong tag: False
```

- `hmac.compare_digest` is made for this. In OpenSSL it's `CRYPTO_memcmp`
- the Linux man page of `memcmp` says it too: don't use it for secrets
- if the lengths differ, the length may still leak

---

## Cheat sheet

- stopping early tells the attacker how far they got
- then each letter can be guessed on its own: trillions become hundreds
- waiting a random time doesn't help: it averages out
- look at everything, collect the differences, decide at the end
- no `if` and no table lookup that depends on a secret
- take the compare function of your crypto library
- it also works over a network: Brumley and Boneh, "Remote timing attacks are practical", USENIX Security 2003

Next: **crypto12_key_storage**, where keys should live
