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
