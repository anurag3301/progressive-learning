#include "tracer.h"
#include <thread>

Tracer global("global");                 // static storage, namespace scope

void f() {
    static Tracer local("static local"); // static storage, built on first call
    std::printf("  f() runs\n");
}

thread_local Tracer tl("thread_local");  // one per thread

int main() {
    std::printf("main starts\n");
    {
        Tracer a("a");                   // automatic storage
        Tracer b("b");
        std::printf("  leaving scope\n");
    }
    f();
    f();
    Tracer* p = new Tracer("heap");      // dynamic storage
    delete p;
    std::thread t([] { std::printf("  thread uses %s\n", tl.name); });
    t.join();
    std::printf("main returns\n");
}
