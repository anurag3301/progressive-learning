#include "tracer.h"
#include <thread>

thread_local Tracer tl("tl");
thread_local int counter = 0;

void work(const char* who) {
    for (int i = 0; i < 3; ++i) ++counter;
    std::printf("  %s: counter = %d\n", who, counter);
}

int main() {
    std::printf("main starts\n");
    work("main");
    std::thread t1([] { std::printf("  t1 sees %s\n", tl.name); work("t1"); });
    t1.join();
    std::thread t2([] { work("t2"); });   // never touches tl
    t2.join();
    std::printf("  main sees %s\n", tl.name);
    std::printf("main returns\n");
}
