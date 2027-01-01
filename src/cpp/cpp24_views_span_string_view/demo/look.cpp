// cpp24: a string_view is a pointer and a length. It looks at text that somebody else owns.
#include <iostream>
#include <string>
#include <string_view>

std::string_view first_word(std::string_view text) {
    return text.substr(0, text.find(' '));      // no copy, just a smaller window
}

int main() {
    std::string line = "hello from the other side";
    std::string_view word = first_word(line);

    std::cout << "the word:  " << word << '\n';
    std::cout << "same text? " << std::boolalpha << (word.data() == line.data()) << '\n';
    std::cout << "a view is  " << sizeof(word) << " bytes\n";

    line[0] = 'J';                              // the owner changes the text
    std::cout << "now it is: " << word << '\n';
}
