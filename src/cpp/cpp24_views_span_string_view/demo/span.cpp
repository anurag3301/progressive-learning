// cpp24: a span is the same idea for any row of things, here ints.
#include <array>
#include <iostream>
#include <span>
#include <vector>

int sum(std::span<const int> numbers) {
    int total = 0;
    for (int n : numbers) total += n;
    return total;
}

int main() {
    int plain[] = {1, 2, 3};
    std::array<int, 3> arr = {10, 20, 30};
    std::vector<int> vec = {1, 2, 3, 4, 5, 6};

    std::cout << "plain array:  " << sum(plain) << '\n';
    std::cout << "std::array:   " << sum(arr) << '\n';
    std::cout << "vector:       " << sum(vec) << '\n';
    std::cout << "middle of it: " << sum(std::span(vec).subspan(2, 2)) << '\n';

    std::span<int> window = std::span(vec).first(2);    // without const, we may write
    window[0] = 100;
    std::cout << "vec[0] is     " << vec[0] << '\n';
}
