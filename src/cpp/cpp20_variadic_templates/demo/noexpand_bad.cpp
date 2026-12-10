// cpp20: using a pack without expanding it. Does not compile.
#include <cstdio>

void take(int, int) {}

template <class... Ts>
void f(Ts... xs) {
    take(xs);            // forgot the ...
}

int main() { f(1, 2); }
