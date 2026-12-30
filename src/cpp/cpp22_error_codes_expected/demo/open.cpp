// cpp22: the caller gets one box, and looks inside before using it.
#include "fd.hpp"
#include <iostream>

void try_open(const char* path) {
    auto f = Fd::open(path);
    if (!f) {
        std::cout << path << ": " << f.error().message() << '\n';
        return;
    }
    std::cout << path << ": open\n";
}

int main() {
    try_open("settings.txt");
    try_open("setings.txt");
    try_open("locked.txt");
}
