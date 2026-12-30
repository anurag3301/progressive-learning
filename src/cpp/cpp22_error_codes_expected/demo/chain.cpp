// cpp22: two steps, and each one can fail. By hand first, then with and_then.
#include "fd.hpp"
#include <iostream>

using Text = std::expected<std::string, std::error_code>;

Text load_by_hand(const char* path) {
    auto f = Fd::open(path);
    if (!f)
        return std::unexpected(f.error());      // pass the reason on
    return f->read_some();
}

Text load(const char* path) {
    return Fd::open(path)
        .and_then([](const Fd& f) { return f.read_some(); });
}

void show(const char* path, const Text& t) {
    if (t)
        std::cout << path << ": " << *t;
    else
        std::cout << path << ": " << t.error().message() << '\n';
}

int main() {
    for (const char* path : {"settings.txt", "setings.txt", "/tmp"}) {
        show(path, load_by_hand(path));
        show(path, load(path));
    }
    std::cout << load("setings.txt").value_or("volume=5\n");
}
