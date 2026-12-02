// layout.cpp: sizeof, alignof, offsets and padding (cpp11).
#include <cstddef>
#include <cstdio>
#include <type_traits>

struct Order {              // members in the order someone thought of them
    bool   active;
    double price;
    int    qty;
    bool   is_buy;
    long   id;
    short  venue;
};

struct OrderSorted {        // the same members, largest alignment first
    double price;
    long   id;
    int    qty;
    short  venue;
    bool   active;
    bool   is_buy;
};

struct Empty {};
struct WithEmpty { int x; [[no_unique_address]] Empty e; };
struct Tail { double d; char c; };            // padding at the end
struct alignas(64) Line { int x; };           // over-aligned

#define T(type) std::printf("%-14s sizeof %2zu  alignof %2zu\n", #type, sizeof(type), alignof(type))
#define F(S, m) std::printf("  %-8s offset %2zu  size %zu\n", #m, offsetof(S, m), sizeof(S::m))

int main() {
    T(char); T(short); T(int); T(long); T(float); T(double); T(long double);
    T(void*); T(std::max_align_t);
    std::printf("\nOrder: sizeof %zu, alignof %zu\n", sizeof(Order), alignof(Order));
    F(Order, active); F(Order, price); F(Order, qty); F(Order, is_buy); F(Order, id); F(Order, venue);
    std::printf("\nOrderSorted: sizeof %zu, alignof %zu\n", sizeof(OrderSorted), alignof(OrderSorted));
    F(OrderSorted, price); F(OrderSorted, id); F(OrderSorted, qty); F(OrderSorted, venue);
    F(OrderSorted, active); F(OrderSorted, is_buy);
    std::printf("\nEmpty %zu, WithEmpty %zu, Tail %zu, Tail[2] %zu, Line %zu (alignof %zu)\n",
                sizeof(Empty), sizeof(WithEmpty), sizeof(Tail), sizeof(Tail[2]),
                sizeof(Line), alignof(Line));
    std::printf("standard layout: Order %d, trivially copyable: Order %d\n",
                std::is_standard_layout_v<Order>, std::is_trivially_copyable_v<Order>);
}
