// rd.cpp: where does libstdc++'s std::random_device get its numbers?
// ./rd uses the default source; ./rd /dev/urandom names one explicitly.
#include <cstdio>
#include <random>
#include <string>

int main(int argc, char** argv) {
    std::random_device rd(argc > 1 ? argv[1] : "default");
    std::printf("random_device: %08x %08x, entropy() = %g\n", rd(), rd(), rd.entropy());
}
