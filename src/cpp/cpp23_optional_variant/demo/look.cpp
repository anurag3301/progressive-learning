// cpp23: one box, one of four things. Ask before you take something out.
#include "states.hpp"
#include <iostream>

int main() {
    State s = Idle{};
    std::cout << describe(s) << '\n';

    s = Connected{7};
    std::cout << describe(s) << '\n';

    if (auto* c = std::get_if<Connected>(&s))       // a pointer, or null
        std::cout << "the session is " << c->session << '\n';

    try {
        std::cout << std::get<Connecting>(s).attempt << '\n';   // a wrong guess
    } catch (const std::bad_variant_access& e) {
        std::cout << "stopped: " << e.what() << '\n';
    }
}
