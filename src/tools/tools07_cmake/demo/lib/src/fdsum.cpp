#include "fdsum/fdsum.h"
#include "detail.h"

namespace fdsum {
std::uint32_t adler32(std::string_view data) {
    std::uint32_t a = 1, b = 0;
    for (unsigned char c : data) {
        a = (a + c) % detail::MOD_ADLER;
        b = (b + a) % detail::MOD_ADLER;
    }
#ifdef FDSUM_TRACE
    // a PRIVATE definition: set for this library's sources only
#endif
    return (b << 16) | a;
}
}
