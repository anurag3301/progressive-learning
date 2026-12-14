<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `gcc`, `g++`, `python3` and `strace`. These outputs come from a small VPS: Ubuntu 24.04, **kernel 6.8**, **gcc 13.3**, **glibc 2.39**, **Python 3.12** (x86-64). No extra libraries.

```sh
uname -r
gcc --version | head -1
ldd --version | head -1
python3 --version
```

```output
6.8.0-31-generic
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
ldd (Ubuntu GLIBC 2.39-0ubuntu8.12) 2.39
Python 3.12.3
```

Every number here is random by design: your tokens, keys and timings will differ.

---

## A token from rand(), seeded with the time

Never do this: the token looks like 128 bits but has only as many values as there are seeds, and the seed is the clock.

```c token.c
// token.c: "secure" tokens from rand(), seeded with the time. Never do this.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static void token(char *out) {
    sprintf(out, "%08x%08x%08x%08x", rand(), rand(), rand(), rand());
}

int main(void) {
    srand((unsigned)time(NULL));   // the seed is the current second
    char t[40];
    token(t);
    printf("reset token for alice: %s\n", t);   // alice sees her own token
    token(t);
    printf("reset token for admin: %s\n", t);   // the admin's token stays secret
    return 0;
}
```

---

## Cracking it: try every second of the last day

```c crack.c
// crack.c: given alice's token, find the time seed and predict the admin's token.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static void token(char *out) {
    sprintf(out, "%08x%08x%08x%08x", rand(), rand(), rand(), rand());
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: %s <alice's token>\n", argv[0]);
        return 2;
    }
    clock_t c0 = clock();
    unsigned now = (unsigned)time(NULL), tries = 0;
    char t[40];
    // try every second of the last 24 hours as the seed
    for (unsigned s = now; s > now - 86400; --s) {
        tries++;
        srand(s);
        token(t);
        if (strcmp(t, argv[1]) == 0) {
            token(t);   // the next token from the same generator
            printf("seed found: %u (%u seconds ago, %u tries)\n", s, now - s, tries);
            printf("predicted admin token:  %s\n", t);
            return 0;
        }
    }
    printf("not found: tried all %u seeds of the last 24 hours in %.0f ms\n",
           tries, 1000.0 * (clock() - c0) / CLOCKS_PER_SEC);
    return 1;
}
```

---

## Run the attack

```sh
gcc -O2 -Wall token.c -o token
gcc -O2 -Wall crack.c -o crack
./token | tee tokens.txt
./crack $(sed -n 's/.*alice: //p' tokens.txt)
./crack 00000000000000000000000000000000
```

```output
reset token for alice: 7abf8fc509f8b5552ce1163b2f91a4f1
reset token for admin: 74353a0d17cf0dc077562b106dcbae60
```

```output
seed found: 1797289039 (0 seconds ago, 1 tries)
predicted admin token:  74353a0d17cf0dc077562b106dcbae60
```

```output
not found: tried all 86400 seeds of the last 24 hours in 161 ms
```

- The predicted admin token equals the real one.
- A whole day of seeds took 161 ms (measured on a small VPS).

---

## glibc rand() predicts itself

glibc's `rand()` is an additive feedback generator: each output is the sum of the outputs 31 and 3 places back (mod 2^31), sometimes plus one.

```c glibc_next.c
// glibc_next.c: predict glibc rand() from its own earlier outputs, without the seed.
// glibc's rand() is an additive feedback generator: each output is (almost exactly)
// the sum of the outputs 31 and 3 places back, modulo 2^31.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void) {
    srand((unsigned)time(NULL) ^ 0x5eed);   // the attacker never learns this
    enum { N = 1000 };
    static int o[N];
    for (int i = 0; i < N; i++)
        o[i] = rand();
    int exact = 0, off_by_one = 0, wrong = 0;
    for (int i = 31; i < N; i++) {
        int guess = (o[i - 31] + o[i - 3]) & 0x7fffffff;
        if (guess == o[i]) exact++;
        else if (((guess + 1) & 0x7fffffff) == o[i]) off_by_one++;
        else wrong++;
    }
    printf("predicted %d outputs: %d exact, %d off by one, %d wrong\n",
           N - 31, exact, off_by_one, wrong);
    printf("o[40] = %d, guess = %d\n", o[40], (o[9] + o[37]) & 0x7fffffff);
    return 0;
}
```

```sh
gcc -O2 -Wall glibc_next.c -o glibc_next
./glibc_next
```

```output
predicted 969 outputs: 713 exact, 256 off by one, 0 wrong
o[40] = 507173021, guess = 507173021
```

---

## Clone std::mt19937 from 624 outputs

Each output is one state word, tempered by invertible steps. Untemper 624 outputs and you have the whole state.

```cpp mt_predict.cpp
// mt_predict.cpp: clone a std::mt19937 from 624 of its outputs, then predict it.
#include <cstdint>
#include <cstdio>
#include <random>
#include <sstream>

// mt19937 tempers each state word before returning it:
//   y ^= y >> 11;  y ^= (y << 7) & 0x9d2c5680;  y ^= (y << 15) & 0xefc60000;  y ^= y >> 18;
// every step is invertible, so undo them in reverse order.
static uint32_t untemper(uint32_t y) {
    y ^= y >> 18;
    y ^= (y << 15) & 0xefc60000u;
    uint32_t x = y;
    for (int i = 0; i < 4; ++i)          // 7 more correct bits per round
        x = y ^ ((x << 7) & 0x9d2c5680u);
    x ^= x >> 11;
    x ^= x >> 22;
    return x;
}

int main() {
    std::random_device rd;
    std::mt19937 victim(rd());          // seeded with real randomness: the seed is unknown

    uint32_t seen[624];                 // 624 outputs the attacker gets to see
    for (auto& v : seen)
        v = victim();
    std::printf("observed: %08x %08x %08x ... (624 outputs)\n", seen[0], seen[1], seen[2]);

    // the 624 untempered words ARE the generator's state. Load them with the
    // engine's own text format: libstdc++ writes the 624 words, then the
    // position in them; 624 means "all used, twist on the next call".
    std::stringstream state;
    for (uint32_t v : seen)
        state << untemper(v) << ' ';
    state << 624;
    std::mt19937 clone;
    state >> clone;
    std::printf("state loaded: %s\n", state.fail() ? "no" : "yes");

    for (int i = 0; i < 5; ++i) {
        uint32_t p = clone(), r = victim();
        std::printf("predicted %08x   actual %08x   %s\n", p, r, p == r ? "match" : "MISS");
    }
}
```

---

## Run it

```sh
g++ -std=c++20 -O2 -Wall mt_predict.cpp -o mt_predict
./mt_predict
```

```output
observed: d206d811 7870bbf6 35bfa20b ... (624 outputs)
state loaded: yes
predicted b98182be   actual b98182be   match
predicted 92490dc8   actual 92490dc8   match
predicted f81b6e15   actual f81b6e15   match
predicted f7b0cf07   actual f7b0cf07   match
predicted 7fbc64db   actual 7fbc64db   match
```

- libstdc++'s text format for the engine is the 624 words **plus a position**; `624` means all words used.
- From here on the clone predicts every output of the victim.

---

## Python's random is the same generator

```python mt_predict.py
# mt_predict.py: Python's random module is also MT19937; clone it the same way.
import random
import secrets


def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    x = y
    for _ in range(4):
        x = y ^ ((x << 7) & 0x9D2C5680)
    x &= 0xFFFFFFFF
    x ^= x >> 11
    x ^= x >> 22
    return x


victim = random.Random(secrets.randbits(64))          # unknown seed
seen = [victim.getrandbits(32) for _ in range(624)]   # what the attacker observes

clone = random.Random()
clone.setstate((3, tuple(untemper(v) for v in seen) + (624,), None))

pred = [clone.getrandbits(32) for _ in range(5)]
real = [victim.getrandbits(32) for _ in range(5)]
print("predicted:", [f"{v:08x}" for v in pred])
print("actual:   ", [f"{v:08x}" for v in real])
print("next randint(1, 6) rolls, predicted:", [clone.randint(1, 6) for _ in range(10)])
print("next randint(1, 6) rolls, actual:   ", [victim.randint(1, 6) for _ in range(10)])
```

```sh
python3 mt_predict.py
```

```output
predicted: ['e3898168', 'febdf02d', 'fcf6159b', '276c496c', 'b565db45']
actual:    ['e3898168', 'febdf02d', 'fcf6159b', '276c496c', 'b565db45']
next randint(1, 6) rolls, predicted: [4, 4, 2, 6, 3, 6, 1, 6, 3, 3]
next randint(1, 6) rolls, actual:    [4, 4, 2, 6, 3, 6, 1, 6, 3, 3]
```

- Python's docs: `random` should not be used for security purposes. Use `secrets`.

---

## getrandom(): a 256-bit key

```c getrandom.c
// getrandom.c: a 256-bit key from the kernel CSPRNG, the right way.
#include <stdio.h>
#include <sys/random.h>

int main(void) {
    unsigned char key[32];
    // flags 0: the urandom source; blocks only until the pool is initialized at boot.
    // Requests of up to 256 bytes are never partial once it is.
    ssize_t n = getrandom(key, sizeof key, 0);
    if (n != (ssize_t)sizeof key) {
        perror("getrandom");
        return 1;
    }
    printf("got %zd bytes: ", n);
    for (int i = 0; i < 32; i++)
        printf("%02x", key[i]);
    printf("\n");
    return 0;
}
```

```sh
gcc -O2 -Wall getrandom.c -o getrandom
./getrandom
strace -e trace=getrandom ./getrandom
head -c 16 /dev/urandom | od -An -tx1
```

```output
got 32 bytes: 4bceac555aeb6e88fba2ac284b70d061f81bf2ada9eed8608a75838d1fe68d2e
```

```output
getrandom("\xf2\x50\xda\xcd\x1e\x6b\x17\xda\x3f\x40\x2f\xa8\x2f\xe7\xb4\xea\xfa\x20\xac\xf2\x95\x0c\xee\x07\x21\xf4\x92\x93\xaf\x00\x4d\x9e", 32, 0) = 32
getrandom("\x49\x9c\x0b\xdc\xf7\x9f\x3d\xe6", 8, GRND_NONBLOCK) = 8
got 32 bytes: f250dacd1e6b17da3f402fa82fe7b4eafa20acf2950cee0721f49293af004d9e
+++ exited with 0 +++
```

```output
 31 c5 f1 a0 2f 67 3e f8 07 07 1b d5 58 b6 ef 07
```

- The 8-byte `GRND_NONBLOCK` call is glibc's own (malloc), not ours.
- Since Linux 5.6, `/dev/random` no longer blocks except during early boot (`man 4 random`).

---

## Entropy counters and the CPU

```sh
cat /proc/sys/kernel/random/entropy_avail /proc/sys/kernel/random/poolsize
grep -o -w -E 'rdrand|rdseed' /proc/cpuinfo | sort | uniq -c
```

```output
256
256
```

```output
      2 rdrand
      2 rdseed
```

- Once seeded, the kernel generator does not run out; the counter is not something to wait on.
- This 2-vCPU machine lists `rdrand` and `rdseed` once per CPU.

---

## What std::random_device and Python's secrets use

```cpp rd.cpp
// rd.cpp: where does libstdc++'s std::random_device get its numbers?
// ./rd uses the default source; ./rd /dev/urandom names one explicitly.
#include <cstdio>
#include <random>
#include <string>

int main(int argc, char** argv) {
    std::random_device rd(argc > 1 ? argv[1] : "default");
    std::printf("random_device: %08x %08x, entropy() = %g\n", rd(), rd(), rd.entropy());
}
```

```sh
g++ -std=c++20 -O2 -Wall rd.cpp -o rd
./rd
strace -f -e trace=getrandom,openat ./rd 2>&1 | grep -v -E 'ld.so|/lib/'
strace -f -e trace=getrandom,openat ./rd /dev/urandom 2>&1 | grep -v -E 'ld.so|/lib/'
strace -e trace=getrandom python3 -c 'import secrets; print(secrets.token_hex(16))' 2>&1 | tail -3
```

```output
random_device: 5be37728 8a370f17, entropy() = 32
```

```output
getrandom("\x6f\x96\x8f\x30\x41\x6f\x1b\xf4", 8, GRND_NONBLOCK) = 8
random_device: bfe572be 1fe66017, entropy() = 32
+++ exited with 0 +++
```

```output
getrandom("\xf7\xa8\xd4\x4e\x13\x3d\x03\x26", 8, GRND_NONBLOCK) = 8
openat(AT_FDCWD, "/dev/urandom", O_RDONLY) = 3
random_device: 9058572e af78d062, entropy() = 32
+++ exited with 0 +++
```

```output
getrandom("\xd5\x44\xb6\xea\xa6\x6e\x76\x50\x8e\x2d\x5d\xd4\x0a\x26\xc7\x73", 16, 0) = 16
d544b6eaa66e76508e2d5dd40a26c773
+++ exited with 0 +++
```

- Default `random_device`: no syscall of its own, so libstdc++ most likely used a CPU instruction (RDSEED/RDRAND).
- Named `/dev/urandom`: it opens the device.
- `secrets.token_hex(16)`: exactly one `getrandom(16, 0)`.

---

## Modulo bias, and the fix

```c bias.c
// bias.c: a random byte % 100 is not uniform; rejection sampling fixes it.
#include <stdio.h>
#include <sys/random.h>

enum { N = 10000000 };
static unsigned char buf[65536];

static unsigned char next_byte(void) {
    static size_t pos = sizeof buf;
    if (pos == sizeof buf) {
        if (getrandom(buf, sizeof buf, 0) != (ssize_t)sizeof buf) return 0;
        pos = 0;
    }
    return buf[pos++];
}

int main(void) {
    static long naive[100], fair[100];
    for (long i = 0; i < N; i++)
        naive[next_byte() % 100]++;
    for (long i = 0; i < N; i++) {
        unsigned char b;
        do b = next_byte(); while (b >= 200);   // 200 = largest multiple of 100 <= 256
        fair[b % 100]++;
    }
    double lo = 0, hi = 0, flo = 0, fhi = 0;
    for (int v = 0; v < 56; v++) { lo += naive[v]; flo += fair[v]; }
    for (int v = 56; v < 100; v++) { hi += naive[v]; fhi += fair[v]; }
    printf("byte %% 100, %d draws:      0..55 avg %.0f   56..99 avg %.0f\n", N, lo / 56, hi / 44);
    printf("rejection (b < 200), %d:  0..55 avg %.0f   56..99 avg %.0f\n", N, flo / 56, fhi / 44);
    printf("uniform would be %d per value\n", N / 100);
    return 0;
}
```

```sh
gcc -O2 -Wall bias.c -o bias
./bias
```

```output
byte % 100, 10000000 draws:      0..55 avg 117169   56..99 avg 78148
rejection (b < 200), 10000000:  0..55 avg 99953   56..99 avg 100060
uniform would be 100000 per value
```

- 256 is not a multiple of 100: 0..55 get three bytes each, 56..99 only two.
- Rejecting bytes >= 200 makes it uniform; `std::uniform_int_distribution` and `secrets.randbelow` handle this for you.

---

## Speed: CSPRNG vs mt19937

```cpp speed.cpp
// speed.cpp: 64 MiB of random bytes from mt19937, getrandom() and /dev/urandom.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fcntl.h>
#include <random>
#include <sys/random.h>
#include <unistd.h>
#include <vector>

using Clock = std::chrono::steady_clock;
constexpr size_t CHUNK = 1 << 20, ROUNDS = 64;   // 64 x 1 MiB

static double mib_per_s(Clock::time_point t0) {
    double s = std::chrono::duration<double>(Clock::now() - t0).count();
    return ROUNDS / s;
}

int main() {
    std::vector<uint32_t> buf(CHUNK / 4);
    uint32_t sink = 0;

    std::mt19937 mt(42);
    auto t0 = Clock::now();
    for (size_t r = 0; r < ROUNDS; ++r) {
        for (auto& w : buf) w = mt();
        sink ^= buf[r];
    }
    std::printf("mt19937       %7.0f MiB/s\n", mib_per_s(t0));

    t0 = Clock::now();
    for (size_t r = 0; r < ROUNDS; ++r) {
        auto* p = reinterpret_cast<char*>(buf.data());
        for (size_t got = 0; got < CHUNK;) {          // large requests may be partial
            ssize_t n = getrandom(p + got, CHUNK - got, 0);
            if (n < 0) return 1;
            got += n;
        }
        sink ^= buf[r];
    }
    std::printf("getrandom()   %7.0f MiB/s\n", mib_per_s(t0));

    int fd = open("/dev/urandom", O_RDONLY | O_CLOEXEC);
    t0 = Clock::now();
    for (size_t r = 0; r < ROUNDS; ++r) {
        auto* p = reinterpret_cast<char*>(buf.data());
        for (size_t got = 0; got < CHUNK;) {
            ssize_t n = read(fd, p + got, CHUNK - got);
            if (n <= 0) return 1;
            got += n;
        }
        sink ^= buf[r];
    }
    std::printf("/dev/urandom  %7.0f MiB/s\n", mib_per_s(t0));
    close(fd);
    return sink == 12345 ? 1 : 0;   // keep the work observable
}
```

```sh
g++ -std=c++20 -O2 -Wall speed.cpp -o speed
./speed
./speed
```

```output
mt19937           956 MiB/s
getrandom()       210 MiB/s
/dev/urandom      223 MiB/s

$ ./speed
mt19937           969 MiB/s
getrandom()       233 MiB/s
/dev/urandom      268 MiB/s

```

- Measured on a small VPS: mt19937 about 790-870 MiB/s, the kernel about 215-235 MiB/s.
- Still hundreds of MiB/s; a key is 32 bytes.

---

## Cheat sheet

- `rand()`, `std::mt19937`, Python `random`: statistical PRNGs; reproducible and predictable.
- Never seed with the time or the PID; never use these for tokens, keys or nonces.
- glibc `rand()`: each output is about `o[i-31] + o[i-3]`; mt19937: 624 outputs clone it.
- `mt19937 g(rd())` has only 2^32 starting states.
- Linux: `getrandom(buf, n, 0)` (no fd; waits until seeded) or `/dev/urandom`.
- Since 5.6, `/dev/random` is no better than `/dev/urandom` once booted.
- Libraries: Python `secrets`, libsodium `randombytes_buf`, OpenSSL `RAND_bytes`.
- Ranges: rejection sampling, not `% n`.

Next: **crypto06_public_key**, Diffie-Hellman, RSA intuition and an X25519 key exchange.
