// cpp23: what the boxes weigh. Room for the biggest thing inside, plus a label.
#include "states.hpp"
#include <iostream>
#include <optional>

int main() {
    std::cout << "int                  " << sizeof(int) << '\n';
    std::cout << "optional<int>        " << sizeof(std::optional<int>) << '\n';
    std::cout << "State                " << sizeof(State) << '\n';
    std::cout << "string               " << sizeof(std::string) << '\n';
    std::cout << "variant<int, string> " << sizeof(std::variant<int, std::string>) << '\n';
}
