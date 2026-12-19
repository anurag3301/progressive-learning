// racy.cpp: two threads increment one plain int, a data race (undefined behaviour).
// It compiles without a single warning.
#include <cstdio>
#include <thread>

int main() {
    long counter = 0;
    auto work = [&counter] {
        for (int i = 0; i < 1'000'000; ++i)
            counter += 1;            // load, add, store: not atomic
    };
    std::thread a(work), b(work);
    a.join();
    b.join();
    std::printf("counter = %ld (expected 2000000)\n", counter);
}
