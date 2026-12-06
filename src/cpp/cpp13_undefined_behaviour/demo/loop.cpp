// Signed overflow in a loop: i * 1000000000 overflows int when i == 3.
#include <iostream>

int main() {
    for (int i = 0; i < 4; ++i)
        std::cout << i * 1000000000 << '\n';
}
