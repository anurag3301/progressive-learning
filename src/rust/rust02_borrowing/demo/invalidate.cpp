// rust02: the classic iterator-invalidation bug, in C++.
// Range-for keeps an iterator into v; push_back may reallocate the buffer,
// and the iterator then points into freed memory. Compiles without a warning.
#include <cstdio>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3, 4};
    std::printf("size %zu, capacity %zu, data %p\n", v.size(), v.capacity(), (void*)v.data());
    for (int x : v) {
        if (x % 2 == 0)
            v.push_back(x * 10);  // may reallocate: every iterator into v dangles
    }
    std::printf("size %zu, capacity %zu, data %p\n", v.size(), v.capacity(), (void*)v.data());
}
