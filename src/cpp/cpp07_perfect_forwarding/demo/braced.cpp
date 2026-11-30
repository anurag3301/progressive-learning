// braced.cpp: a braced list has no type, so it cannot be deduced and
// forwarded. Expected to FAIL to compile.
#include <memory>
#include <vector>

int main() {
    auto ok = std::make_unique<std::vector<int>>(std::initializer_list<int>{1, 2, 3});
    auto bad = std::make_unique<std::vector<int>>({1, 2, 3});
}
