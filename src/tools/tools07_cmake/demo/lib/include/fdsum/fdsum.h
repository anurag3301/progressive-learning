// fdsum: a tiny checksum library (the public header, what users include)
#pragma once
#include <cstdint>
#include <string_view>

namespace fdsum {
// Adler-32 of a byte string (RFC 1950, section 8.2)
std::uint32_t adler32(std::string_view data);
}
