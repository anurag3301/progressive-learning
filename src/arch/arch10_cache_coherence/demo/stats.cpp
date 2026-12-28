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
