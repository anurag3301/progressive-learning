// rust01: the same drop-order program in C++, for comparison.
#include <cstdio>

struct Noisy {
    const char* s;
    ~Noisy() { std::printf("destroy %s\n", s); }
};

struct Pair {
    Noisy first;
    Noisy second;
};

int main() {
    Noisy x{"local x"};
    Noisy y{"local y"};
    Pair p{{"field first"}, {"field second"}};
    std::puts("end of main");
}
