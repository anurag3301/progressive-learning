// cpp15: iterator invalidation. Part 1 is undefined behaviour on purpose
// (a reference into the old buffer after a reallocation); run it under ASan.
#include <algorithm>
#include <cstdio>
#include <vector>

int main(int argc, char**) {
    if (argc == 1) {
        std::vector<int> v{1, 2, 3, 4};          // size 4, capacity 4: full
        int& first = v[0];
        std::printf("before: first=%d  &v[0]=%p\n", first, (void*)&v[0]);
        v.push_back(5);                          // reallocates: first now dangles
        std::printf("after:  &v[0]=%p\n", (void*)&v[0]);
        std::printf("first = %d   <- reads the freed old buffer\n", first);
        return 0;
    }
    // part 2: no reallocation, but the element under a pointer changes
    std::vector<int> w{10, 20, 30};
    w.reserve(8);
    int* p = &w[1];
    std::printf("p=%p *p=%d\n", (void*)p, *p);
    w.insert(w.begin(), 5);                      // fits: no reallocation, elements shift right
    std::printf("p=%p *p=%d  (same address, different element)\n", (void*)p, *p);

    // part 3: push_back of its own element at full capacity is fine
    std::vector<int> s{7, 8, 9};
    s.shrink_to_fit();
    std::printf("s: size=%zu capacity=%zu\n", s.size(), s.capacity());
    s.push_back(s[0]);
    std::printf("s.push_back(s[0]) -> back()=%d, capacity=%zu\n", s.back(), s.capacity());

    // part 4: erase while iterating, the safe way
    std::vector<int> e{1, 2, 3, 4, 5, 6};
    for (auto it = e.begin(); it != e.end();)
        it = (*it % 2 == 0) ? e.erase(it) : it + 1;
    std::vector<int> f{1, 2, 3, 4, 5, 6};
    auto n = std::erase_if(f, [](int x) { return x % 2 == 0; });
    std::printf("erase loop: %d %d %d   erase_if removed %zu: %d %d %d\n",
                e[0], e[1], e[2], n, f[0], f[1], f[2]);
}
