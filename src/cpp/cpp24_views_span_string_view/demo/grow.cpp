// cpp24: the owner is alive, but it moved house.
#include <iostream>
#include <span>
#include <vector>

int main() {
    std::vector<int> vec = {1, 2, 3};
    std::span<int> window = vec;
    vec.push_back(4);                   // no room left, so the vector moves
    std::cout << window[0] << '\n';     // the window still shows the old place
}
