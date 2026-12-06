// Off-by-one read past the end of an array.
#include <cstdio>

int table[4] = {1, 2, 3, 4};

__attribute__((noinline)) bool exists(int v) {
    for (int i = 0; i <= 4; ++i)   // i == 4 reads table[4]: out of bounds
        if (table[i] == v)
            return true;
    return false;
}

int main() {
    std::printf("exists(42) = %d\n", exists(42));
}
