// cpp20: C varargs know nothing about types. Arguments swapped by mistake.
#include <cstdio>

int main() {
    std::printf("x = %d, name = %s\n", "Ada", 42);
}
