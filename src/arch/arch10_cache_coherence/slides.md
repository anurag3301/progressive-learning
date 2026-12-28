<!-- Code slides for arch10: files from demo/, output from demo/out.txt (small VPS). -->

---

## What you need

**g++** and a machine with at least two CPUs that is otherwise idle. No root.

```sh
g++ --version | head -1
grep -m1 'model name' /proc/cpuinfo; nproc
cat /sys/devices/system/cpu/cpu0/cache/index0/coherency_line_size
```

```output
$ g++ --version | head -1
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0

$ grep -m1 'model name' /proc/cpuinfo; nproc
model name	: Intel(R) Xeon(R) CPU E5-2680 v4 @ 2.40GHz
2

$ cat /sys/devices/system/cpu/cpu0/cache/index0/coherency_line_size
64
```

- All timings here were **measured on a small VPS** with two virtual CPUs. Yours will differ; the shape should not.
- `sh run.sh` in `demo/` runs everything. A cache line is 64 bytes on this machine; some other CPUs use 128.

---

## Two counters at a chosen distance: share.cpp

Each thread is pinned to its own CPU and only writes its own counter.

```cpp share.cpp
// share.cpp: two threads, two separate counters, at a chosen distance.
//   ./share          one thread alone, then distances 8 .. 256 bytes
//   ./share read     two threads that only read the same line
#include <pthread.h>
#include <sched.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <thread>

constexpr long N = 50'000'000;
using Counter = std::atomic<long>;
alignas(4096) static char memory[4096];

static void run_on(int cpu) {                      // keep the thread on one core
    cpu_set_t s;
    CPU_ZERO(&s);
    CPU_SET(cpu, &s);
    pthread_setaffinity_np(pthread_self(), sizeof s, &s);
}

static void count(Counter* c) {                    // only this thread writes *c
    for (long i = 0; i < N; i++) c->fetch_add(1, std::memory_order_relaxed);
}

static void only_read(Counter* c) {
    for (long i = 0; i < N; i++) c->load(std::memory_order_relaxed);
}

static double ms(void (*work)(Counter*), Counter* a, Counter* b) {
    double best = 1e9;
    for (int round = 0; round < 5; round++) {      // the best of five
        auto t0 = std::chrono::steady_clock::now();
        std::thread one([=] { run_on(0); work(a); });
        std::thread two([=] { run_on(1); if (b) work(b); });
        one.join();
        two.join();
        std::chrono::duration<double, std::milli> d = std::chrono::steady_clock::now() - t0;
        best = std::min(best, d.count());
    }
    return best;
}

int main(int argc, char**) {
    auto* first = new (memory) Counter(0);
    if (argc > 1) {
        printf("one thread reads:           %5.0f ms\n", ms(only_read, first, nullptr));
        printf("both read the same counter: %5.0f ms\n", ms(only_read, first, first));
        return 0;
    }
    printf("one thread alone:   %5.0f ms\n", ms(count, first, nullptr));
    for (int distance : {8, 16, 32, 56, 64, 128, 256}) {
        auto* second = new (memory + distance) Counter(0);
        printf("%3d bytes apart:    %5.0f ms\n", distance, ms(count, first, second));
    }
}
```

- `memory_order_relaxed` asks for no ordering at all. The slowdown is not about ordering, it is about owning the line.
- Without the atomic, the compiler could turn the loop into one addition.

---

## The cliff at 64 bytes

```sh
g++ -std=c++20 -O2 -Wall -pthread share.cpp -o share
./share
```

```output
$ ./share
one thread alone:     342 ms
  8 bytes apart:     1309 ms
 16 bytes apart:     1779 ms
 32 bytes apart:     1712 ms
 56 bytes apart:     1913 ms
 64 bytes apart:      402 ms
128 bytes apart:      406 ms
256 bytes apart:      412 ms
```

- Below 64 bytes both counters are on **one line**, and the line bounces.
- From 64 bytes on, each thread owns its line. More distance gains nothing.
- Two threads are still a little slower than one alone here. The cause was not investigated.

---

## Many readers are fine

```sh
./share read
```

```output
$ ./share read
one thread reads:              12 ms
both read the same counter:    12 ms
```

- Both caches hold the line in the **shared** state, so nobody has to ask anybody.

---

## One trip of a line: pingpong.cpp

```cpp pingpong.cpp
// pingpong.cpp: how long does one trip of a cache line between two cores take?
#include <pthread.h>
#include <sched.h>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <thread>

constexpr int ROUNDS = 5'000'000;
alignas(64) static std::atomic<int> ball{0};

static void run_on(int cpu) {
    cpu_set_t s;
    CPU_ZERO(&s);
    CPU_SET(cpu, &s);
    pthread_setaffinity_np(pthread_self(), sizeof s, &s);
}

static void play(int cpu, int mine, int other) {
    run_on(cpu);
    for (int i = 0; i < ROUNDS; i++) {
        while (ball.load() != mine) {}             // wait for the ball
        ball.store(other);                         // and hit it back
    }
}

int main() {
    auto t0 = std::chrono::steady_clock::now();
    std::thread a(play, 0, 0, 1), b(play, 1, 1, 0);
    a.join();
    b.join();
    std::chrono::duration<double, std::nano> d = std::chrono::steady_clock::now() - t0;
    printf("one trip: %.0f ns\n", d.count() / (2.0 * ROUNDS));
}
```

```sh
g++ -std=c++20 -O2 -Wall -pthread pingpong.cpp -o pingpong
./pingpong; ./pingpong; ./pingpong
```

```output
$ ./pingpong; ./pingpong; ./pingpong
one trip: 102 ns
one trip: 117 ns
one trip: 98 ns
```

- About 100 ns for one hand-over between the two virtual CPUs of this VPS.
- Physical machines are often faster between cores of one chip, and slower between two sockets.

---

## As it looks in real code: stats.cpp

```cpp stats.cpp
// stats.cpp: the same bug as it looks in real code, and the one-word fix.
#include <pthread.h>
#include <sched.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <thread>

struct Plain {
    std::atomic<long> sent{0};                     // written by thread 1
    std::atomic<long> received{0};                 // written by thread 2
};

struct Padded {
    alignas(64) std::atomic<long> sent{0};
    alignas(64) std::atomic<long> received{0};
};

static void work(std::atomic<long>& c, int cpu) {
    cpu_set_t s;
    CPU_ZERO(&s);
    CPU_SET(cpu, &s);
    pthread_setaffinity_np(pthread_self(), sizeof s, &s);
    for (long i = 0; i < 50'000'000; i++) c.fetch_add(1, std::memory_order_relaxed);
}

template <class Stats>
static void test(const char* name) {
    double best = 1e9;
    for (int round = 0; round < 5; round++) {
        Stats s;
        auto t0 = std::chrono::steady_clock::now();
        std::thread a([&] { work(s.sent, 0); }), b([&] { work(s.received, 1); });
        a.join();
        b.join();
        std::chrono::duration<double, std::milli> d = std::chrono::steady_clock::now() - t0;
        best = std::min(best, d.count());
    }
    printf("%-7s %3zu bytes  %5.0f ms\n", name, sizeof(Stats), best);
}

int main() {
    test<Plain>("Plain");
    test<Padded>("Padded");
}
```

---

## Plain against padded

```sh
g++ -std=c++20 -O2 -Wall -pthread stats.cpp -o stats
./stats
```

```output
$ ./stats
Plain    16 bytes   1978 ms
Padded  128 bytes    408 ms
```

- Same work, same threads: almost five times faster.
- The price is size: 128 bytes instead of 16.

---

## The four states

What a cache remembers about each of its lines:

- **M**, modified: changed here, the only correct copy. Memory is out of date.
- **E**, exclusive: the only copy, same as memory. Can be written without asking.
- **S**, shared: others may have it. Read only.
- **I**, invalid: don't use it.
- To write a line in **S** or **I**, a core must first make all other copies invalid.
- Real CPUs add states: Intel describes **MESIF**, AMD **MOESI**. The rule stays the same.

---

## Cheat sheet

- Caches move whole **lines**, usually 64 bytes.
- **Many readers or one writer**, per line.
- Two writers on one line: the line bounces, and both wait.
- **False sharing**: different variables, same line.
- Fix: `alignas(64)` on data that different threads write all the time.
- C++17 has `std::hardware_destructive_interference_size` in `<new>` for that 64.
- Often better: count in a local variable and add it to the shared one at the end.
- On a machine where you may use `perf`, `perf c2c` finds the lines that bounce (not available on this VPS).

Next: **arch11_huge_pages**, the TLB and huge pages.
