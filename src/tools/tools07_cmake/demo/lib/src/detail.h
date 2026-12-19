// private header: only the library's own sources may include it
#pragma once
#include <cstdint>

namespace fdsum::detail {
inline constexpr std::uint32_t MOD_ADLER = 65521; // largest prime below 2^16
}
