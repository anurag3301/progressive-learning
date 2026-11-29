#include <iostream>

int& bad() {
    int x = 42;
    return x;          // returns a reference to a dead local
}

int main() {
    int& r = bad();
    std::cout << r << "\n";
}
