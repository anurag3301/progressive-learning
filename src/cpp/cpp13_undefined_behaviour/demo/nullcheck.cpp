// Dereference first, check later: the check is dead code to the optimizer.
#include <cstdio>

__attribute__((noinline)) int read_or_default(int* p) {
    int v = *p;                // if p is null, this is UB ...
    if (p == nullptr)          // ... so p cannot be null here
        return -1;
    return v;
}

int main() {
    int x = 42;
    std::printf("%d\n", read_or_default(&x));
}
