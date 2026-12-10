// cpp20: the C++11 way to walk a pack: peel off the first argument, recurse.
#include <iostream>

void print() { std::cout << '\n'; }          // base case: empty pack

template <class T, class... Rest>
void print(const T& first, const Rest&... rest) {
    std::cout << first;
    if (sizeof...(rest) > 0) std::cout << ", ";
    print(rest...);                          // one argument fewer
}

int main() {
    print(1, 2.5, "three", 'c');
}
