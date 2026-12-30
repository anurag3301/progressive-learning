// cpp21: an error in the middle. What does the playlist look like afterwards?
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Songs = std::vector<std::string>;

std::string load(const std::string& name) {
    if (name == "broken") throw std::runtime_error("can't read broken");
    return name;
}

struct Playlist {
    Songs songs{"old one", "old two"};

    void replace_risky(const Songs& names) {
        songs.clear();
        for (const auto& n : names) songs.push_back(load(n));
    }

    void replace_safe(const Songs& names) {
        Songs fresh;
        for (const auto& n : names) fresh.push_back(load(n));
        songs.swap(fresh);
    }
};

void show(const char* label, const Playlist& p) {
    std::cout << label << ':';
    for (const auto& s : p.songs) std::cout << " [" << s << ']';
    std::cout << '\n';
}

int main() {
    const Songs names{"new one", "broken", "new three"};
    Playlist a, b;
    show("before", a);
    try { a.replace_risky(names); } catch (const std::exception& e) { std::cout << e.what() << '\n'; }
    show("risky ", a);
    try { b.replace_safe(names); } catch (const std::exception& e) { std::cout << e.what() << '\n'; }
    show("safe  ", b);
}
