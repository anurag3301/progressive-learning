// extras.cpp: value-init zeroes padding, interference size, vptr, bit-fields (cpp11).
#include <cstdio>
#include <cstring>
#include <new>

struct Key { char kind; int id; short port; };           // same Key as bytes.cpp
struct Poly { virtual ~Poly() = default; int x; };        // a vptr comes first
struct Flags { unsigned ready : 1; unsigned mode : 3; unsigned count : 12; };
struct Empty {};
struct WithEmptyPlain { int x; Empty e; };                // no [[no_unique_address]]

static void dump(const char* name, const void* p, std::size_t n) {
    const unsigned char* b = static_cast<const unsigned char*>(p);
    std::printf("%-8s", name);
    for (std::size_t i = 0; i < n; ++i) std::printf(" %02x", b[i]);
    std::printf("\n");
}

int main() {
    alignas(Key) unsigned char buf[sizeof(Key)];
    std::memset(buf, 0xAA, sizeof buf);               // stale memory
    Key* k = new (buf) Key{};                         // value-init: zero-initialised first
    k->kind = 'T'; k->id = 7; k->port = 443;
    dump("Key{}:", k, sizeof(Key));

    std::printf("hardware_destructive_interference_size = %zu\n",
                std::hardware_destructive_interference_size);
    std::printf("sizeof(Poly) = %zu, sizeof(Flags) = %zu, sizeof(WithEmptyPlain) = %zu\n",
                sizeof(Poly), sizeof(Flags), sizeof(WithEmptyPlain));
}
