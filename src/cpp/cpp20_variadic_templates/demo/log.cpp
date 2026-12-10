// cpp20: using the type-safe log.
#include <string>
#include "log.hpp"

struct Point { int x, y; };
std::ostream& operator<<(std::ostream& os, const Point& p) {
    return os << '(' << p.x << ", " << p.y << ')';
}

int main() {
    tl::log("starting");
    tl::log("x = {}, name = {}", 42, "Ada");
    tl::log("pi is about {}, and {} is a char", 3.14159, 'c');
    tl::log("user {} moved to {}", std::string("root"), Point{3, 4});
}
