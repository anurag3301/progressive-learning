#include <iostream>
#include <string>

std::string make() { return "temporary"; }
const std::string& first(const std::string& s) { return s; }

int main() {
    const std::string& r = first(make());   // temporary dies at the ;
    std::cout << r << "\n";
}
