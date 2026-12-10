// cpp20: two holes, one argument. Must not compile.
#include "log.hpp"

int main() {
    tl::log("x = {}, y = {}", 1);
}
