// packed.cpp: __attribute__((packed)) shrinks a struct, and costs you (cpp11).
#include <cstdio>

struct __attribute__((packed)) OrderPacked {
    bool   active;
    double price;
    int    qty;
    bool   is_buy;
    long   id;
    short  venue;
};

void bump(int& q) { ++q; }

int main() {
    OrderPacked o{};
    std::printf("sizeof %zu, alignof %zu\n", sizeof(OrderPacked), alignof(OrderPacked));
#ifdef BIND
    bump(o.qty);                 // a reference to a misaligned int
#endif
    int* p = &o.qty;             // a pointer that lies about alignment
    std::printf("qty at offset %td\n", reinterpret_cast<char*>(p) - reinterpret_cast<char*>(&o));
}
