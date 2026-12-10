// cpp20: an argument with no operator<<. Must not compile.
#include "log.hpp"

struct Secret { int key; };

int main() {
    tl::log("value {}", Secret{7});
}
