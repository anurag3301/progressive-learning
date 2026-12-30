// cpp22: an error_code is a number, plus who the number belongs to.
#include <future>
#include <iostream>
#include <system_error>

void show(std::error_code e) {
    std::cout << e.value() << " from " << e.category().name() << ": " << e.message() << '\n';
}

int main() {
    show(std::error_code(2, std::system_category()));
    show(std::error_code(2, std::future_category()));

    std::error_code e(2, std::system_category());
    if (e == std::errc::no_such_file_or_directory)      // compare with a name, not with 2
        std::cout << "same thing as no_such_file_or_directory\n";
}
