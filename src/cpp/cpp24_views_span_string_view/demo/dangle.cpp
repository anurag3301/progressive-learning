// cpp24: the window is still there, but the house behind it is gone.
#include <iostream>
#include <string>
#include <string_view>

std::string make_greeting(const std::string& name) {
    return "a very warm welcome to you, " + name;
}

int main() {
    std::string_view v = make_greeting("Ada");  // the string dies on this line
    std::cout << v << '\n';                     // and here we look at it
}
