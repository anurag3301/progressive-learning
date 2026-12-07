// cpp15: the reserve-vs-resize mistake. reserve() gives capacity, not elements,
// so v[0] below is out of bounds (undefined behaviour). With -D_GLIBCXX_ASSERTIONS
// libstdc++ checks operator[] and aborts instead.
#include <cstdio>
#include <vector>

int main() {
    std::vector<int> v;
    v.reserve(5);
    v[0] = 42;                                   // bug: size() is 0
    std::printf("v[0] = %d, size = %zu\n", v[0], v.size());
}
