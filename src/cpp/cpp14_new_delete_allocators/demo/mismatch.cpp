// new[] must be paired with delete[], and new with delete.
// And allocation can fail: by throwing, or by returning null with nothrow.
#include <cstdio>
#include <new>

int main() {
    int* a = new int[10];
    delete a;                         // wrong: should be delete[] a

    const std::size_t n = 1ULL << 44; // 2^44 ints = 64 TiB
    int* huge = new (std::nothrow) int[n];
    std::printf("nothrow new returned %p\n", static_cast<void*>(huge));
    try {
        int* h2 = new int[n];
        std::printf("got %p\n", static_cast<void*>(h2));   // the pointer escapes
        delete[] h2;
    } catch (const std::bad_alloc& e) {
        std::printf("caught %s\n", e.what());
    }
}
