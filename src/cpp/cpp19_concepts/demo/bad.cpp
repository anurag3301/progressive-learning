// cpp19: the same mistake against all three versions. Build with -DWHICH=1, 2 or 3.
#include <list>
#include <string>

#include "checksum.hpp"

int main() {
    std::list<std::string> names{"alice", "bob"};   // a range, but not of bytes
#if WHICH == 1
    return checksum_any(names);
#elif WHICH == 2
    return checksum_sfinae(names);
#else
    return checksum(names);
#endif
}
