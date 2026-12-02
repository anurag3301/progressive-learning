// bytes.cpp: padding bytes are not part of the value (cpp11).
#include <cstdio>
#include <cstring>
#include <new>
#include <type_traits>

struct Key { char kind; int id; short port; };          // 3 + 2 padding bytes
struct KeyTight { int id; short port; char kind; char flags; };   // no padding

static void dump(const char* name, const void* p, std::size_t n) {
    const unsigned char* b = static_cast<const unsigned char*>(p);
    std::printf("%-6s", name);
    for (std::size_t i = 0; i < n; ++i) std::printf(" %02x", b[i]);
    std::printf("\n");
}

int main() {
    alignas(Key) unsigned char buf1[sizeof(Key)], buf2[sizeof(Key)];
    std::memset(buf1, 0xAA, sizeof buf1);         // stale memory, pattern 1
    std::memset(buf2, 0x55, sizeof buf2);         // stale memory, pattern 2
    Key* a = new (buf1) Key;                      // default-init, then assign
    Key* b = new (buf2) Key;
    a->kind = b->kind = 'T'; a->id = b->id = 7; a->port = b->port = 443;

    std::printf("sizeof(Key) = %zu, sizeof(KeyTight) = %zu\n", sizeof(Key), sizeof(KeyTight));
    dump("a:", a, sizeof(Key));
    dump("b:", b, sizeof(Key));
    bool same = a->kind == b->kind && a->id == b->id && a->port == b->port;
    std::printf("members equal: %d, memcmp == 0: %d\n", same, std::memcmp(a, b, sizeof(Key)) == 0);
    std::printf("has_unique_object_representations: Key %d, KeyTight %d\n",
                std::has_unique_object_representations_v<Key>,
                std::has_unique_object_representations_v<KeyTight>);
}
