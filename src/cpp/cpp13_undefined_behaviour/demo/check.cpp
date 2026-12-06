// An "overflow check" that relies on wrap-around.
#include <climits>
#include <cstdio>

__attribute__((noinline)) bool will_overflow(int x) {
    return x + 1 < x;          // UB when x == INT_MAX
}

int main() {
    std::printf("will_overflow(INT_MAX) = %d\n", will_overflow(INT_MAX));
}
