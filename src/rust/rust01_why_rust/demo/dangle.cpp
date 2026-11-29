// rust01: the same function in C++. It compiles; ASan catches it at run time.
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <string_view>

std::string_view first_line(const char* path) {
    std::ifstream in(path);
    std::stringstream ss;
    ss << in.rdbuf();
    std::string text = ss.str();
    return std::string_view(text).substr(0, text.find('\n'));
}   // text is destroyed here; the view points into freed memory

int main() {
    std::cout << first_line("/etc/os-release") << "\n";
}
