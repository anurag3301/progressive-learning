// cpp21: nobody catches. The search finds no handler, so nothing is cleaned.
#include <iostream>
#include <stdexcept>

struct Room {
    const char* name;
    Room(const char* n) : name(n) { std::cout << "enter " << name << std::endl; }
    ~Room() { std::cout << "clean " << name << std::endl; }
};

void load_song() {
    Room r("load_song");
    throw std::runtime_error("disk is gone");
}

int main() {
    load_song();
}
