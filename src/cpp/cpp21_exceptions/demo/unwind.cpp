// cpp21: a throw walks back up the stack and cleans every room on the way.
#include <iostream>
#include <stdexcept>

struct Room {
    const char* name;
    Room(const char* n) : name(n) { std::cout << "enter " << name << '\n'; }
    ~Room() { std::cout << "clean " << name << '\n'; }
};

void read_file() {
    Room r("read_file");
    throw std::runtime_error("disk is gone");
    std::cout << "never printed\n";
}

void load_song() {
    Room r("load_song");
    read_file();
    std::cout << "never printed\n";
}

int main() {
    try {
        load_song();
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';
    }
    std::cout << "still running\n";
}
