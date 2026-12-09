// cpp18 demo: the same table, filled at run time (for comparison with crc.cpp).
#include <cstdint>
#include <cstdio>
#include <cstring>

std::uint32_t table[256];                     // zero-initialized, lives in .bss

void make_table() {                           // must run before the first crc32()
    for (std::uint32_t i = 0; i < 256; ++i) {
        std::uint32_t c = i;
        for (int k = 0; k < 8; ++k)
            c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        table[i] = c;
    }
}

std::uint32_t crc32(const char* s) {
    std::uint32_t c = 0xFFFFFFFFu;
    for (; *s; ++s)
        c = table[(c ^ (unsigned char)*s) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

int main(int argc, char** argv) {
    make_table();
    std::printf("check   %08x\n", crc32("123456789"));
    for (int i = 1; i < argc; ++i)
        std::printf("%-7s %08x\n", argv[i], crc32(argv[i]));
}
