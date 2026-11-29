#include <cstdio>

const int global = 1;                // may live in read-only memory

void legal(const int* p) {
    int* q = const_cast<int*>(p);    // fine: the object is not const
    *q = 5;
}

int main() {
    int plain = 1;
    legal(&plain);
    std::printf("plain = %d\n", plain);

    const int local = 1;
    int* p = const_cast<int*>(&local);
    *p = 2;                          // undefined behaviour
    std::printf("local = %d, *p = %d\n", local, *p);

    int* g = const_cast<int*>(&global);
    *g = 2;                          // undefined behaviour
    std::printf("global = %d\n", global);
}
