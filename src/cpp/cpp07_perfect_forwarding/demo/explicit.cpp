// explicit.cpp: emplace_back direct-initializes, so it can call explicit
// constructors; push_back copy-initializes and refuses. -DPUSH fails to compile.
#include <cstdio>
#include <vector>

int main() {
    std::vector<std::vector<int>> vv;
    vv.emplace_back(10);        // explicit vector(size_type): ten zeros
#ifdef PUSH
    vv.push_back(10);           // error: no implicit conversion from int
#endif
    std::printf("vv[0].size() = %zu, vv[0][9] = %d\n", vv[0].size(), vv[0][9]);
}
