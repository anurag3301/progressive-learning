// cpp09: what a shared_ptr copy costs. libstdc++ skips the atomic
// instructions while the process is single-threaded (__libc_single_threaded),
// so we time the same loop before and after starting one thread.
#include <chrono>
#include <cstdio>
#include <memory>
#include <sys/single_threaded.h>
#include <thread>

__attribute__((noipa)) int use(std::shared_ptr<int> p) { return *p; }        // by value: copy
__attribute__((noipa)) int use_ref(const std::shared_ptr<int>& p) { return *p; }  // by reference

template <class F>
static double ns_per_call(F f) {
    constexpr int N = 20'000'000;
    long sum = 0;
    auto t0 = std::chrono::steady_clock::now();
    for (int i = 0; i < N; ++i) sum += f();
    auto t1 = std::chrono::steady_clock::now();
    if (sum == 42) std::puts("");   // keep sum alive
    return std::chrono::duration<double, std::nano>(t1 - t0).count() / N;
}

int main() {
    auto p = std::make_shared<int>(1);
    std::printf("__libc_single_threaded = %d\n", (int)__libc_single_threaded);
    std::printf("  by value     : %5.2f ns/call\n", ns_per_call([&] { return use(p); }));
    std::printf("  by const ref : %5.2f ns/call\n", ns_per_call([&] { return use_ref(p); }));
    std::thread([] {}).join();          // the process is now multi-threaded, for good
    std::printf("__libc_single_threaded = %d\n", (int)__libc_single_threaded);
    std::printf("  by value     : %5.2f ns/call\n", ns_per_call([&] { return use(p); }));
    std::printf("  by const ref : %5.2f ns/call\n", ns_per_call([&] { return use_ref(p); }));
}
