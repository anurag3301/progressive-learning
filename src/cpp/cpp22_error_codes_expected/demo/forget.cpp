// cpp22: two ways to be careless. The compiler sees the first, value() stops the second.
#include "fd.hpp"
#include <iostream>

int main() {
    Fd::open("setings.txt");                    // nobody takes the box

    try {
        Fd f = Fd::open("setings.txt").value(); // takes the file without looking
        std::cout << "never printed\n";
    } catch (const std::exception& e) {
        std::cout << "stopped: " << e.what() << '\n';
    }
}
