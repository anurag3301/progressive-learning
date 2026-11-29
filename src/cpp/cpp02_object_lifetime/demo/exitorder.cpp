#include "tracer.h"
#include <cstdlib>

Tracer g1("g1");
Tracer g2("g2");

Tracer& late() { static Tracer s("late static"); return s; }

int main() {
    std::printf("main starts\n");
    late();
    Tracer a("automatic a");
    std::printf("calling std::exit(0)\n");
    std::exit(0);      // automatic objects are NOT destroyed
}
