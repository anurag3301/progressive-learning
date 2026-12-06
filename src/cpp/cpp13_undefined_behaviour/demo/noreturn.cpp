// Flowing off the end of a non-void function is UB.
#include <cstdio>

__attribute__((noinline)) int sign(int x) {
    if (x > 0) return 1;
    if (x < 0) return -1;
    // forgot: return 0;
}

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0);   // unbuffered: output survives a crash
    std::printf("sign(5) = %d\n", sign(5));
    std::printf("sign(0) = %d\n", sign(0));
}
