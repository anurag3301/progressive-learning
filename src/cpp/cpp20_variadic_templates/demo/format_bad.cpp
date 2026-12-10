// cpp20: std::format (C++20) checks its format string at compile time too.
#include <format>

int main() {
    auto s = std::format("x = {}, y = {}", 1);
    return s.size() > 0;
}
