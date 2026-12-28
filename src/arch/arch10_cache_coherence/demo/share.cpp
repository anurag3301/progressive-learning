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
