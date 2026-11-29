#include <iostream>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    int& first = v[0];            // reference into the vector's buffer
    std::cout << "capacity " << v.capacity() << "\n";
    v.push_back(4);               // full: reallocates, frees old buffer
    std::cout << "capacity " << v.capacity() << "\n";
    std::cout << first << "\n";   // reads freed memory
}
