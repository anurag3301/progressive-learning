// cpp24: the same program, but now somebody owns the text.
#include <iostream>
#include <string>
#include <string_view>

std::string make_greeting(const std::string& name) {
    return "a very warm welcome to you, " + name;
}

int main() {
    std::string s = make_greeting("Ada");       // s owns the text
    std::string_view v = s;                     // and v looks at it
    std::cout << v << '\n';
}
