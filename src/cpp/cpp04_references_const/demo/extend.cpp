#include <iostream>
#include <string>

std::string make() { return "temporary"; }

int main() {
    const std::string& s = make();   // the temporary lives as long as s
    std::string&& t = make();        // rvalue refs extend too
    t += "!";
    std::cout << s << " " << t << "\n";
}
