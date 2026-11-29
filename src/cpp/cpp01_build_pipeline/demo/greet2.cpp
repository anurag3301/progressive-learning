// A second, conflicting definition of greet, to trigger the ODR link error.
#include "greet.h"
#include <cstdio>

void greet(const char* name) {
    std::printf("Hi, %s!\n", name);
}
