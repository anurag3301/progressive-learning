// cpp18 demo: a CRC-32 lookup table generated at compile time.
// CRC-32 as used by zlib, gzip, PNG and Ethernet (reflected polynomial 0xEDB88320).
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string_view>

constexpr std::array<std::uint32_t, 256> make_table() {
    std::array<std::uint32_t, 256> t{};
    for (std::uint32_t i = 0; i < 256; ++i) {
        std::uint32_t c = i;
        for (int k = 0; k < 8; ++k)
            c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        t[i] = c;
    }
    return t;
}

constexpr auto table = make_table();          // computed by the compiler

constexpr std::uint32_t crc32(std::string_view s) {
    std::uint32_t c = 0xFFFFFFFFu;
    for (unsigned char ch : s)
        c = table[(c ^ ch) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

static_assert(table[1] == 0x77073096);        // the well-known first entries
static_assert(crc32("123456789") == 0xCBF43926);   // the standard check value

int main(int argc, char** argv) {
    constexpr std::uint32_t check = crc32("123456789");   // compile time
    std::printf("check   %08x\n", check);
    for (int i = 1; i < argc; ++i)                        // run time, same function
        std::printf("%-7s %08x\n", argv[i], crc32(argv[i]));
}
