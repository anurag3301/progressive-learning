<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell on x86-64 with g++ and C++20, plus **gdb** (15.1) and, optionally, **pahole** (from the `dwarves` package). These outputs are from:

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

All slides compile with the same flags:

```sh
CXX="g++ -std=c++20 -O2 -Wall -Wextra"
```

---

## sizeof, alignof, offsetof

```cpp layout.cpp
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
```

---

## Run it

```sh
$CXX -g layout.cpp -o layout && ./layout
```

```output
char           sizeof  1  alignof  1
short          sizeof  2  alignof  2
int            sizeof  4  alignof  4
long           sizeof  8  alignof  8
float          sizeof  4  alignof  4
double         sizeof  8  alignof  8
long double    sizeof 16  alignof 16
void*          sizeof  8  alignof  8
std::max_align_t sizeof 32  alignof 16

Order: sizeof 40, alignof 8
  active   offset  0  size 1
  price    offset  8  size 8
  qty      offset 16  size 4
  is_buy   offset 20  size 1
  id       offset 24  size 8
  venue    offset 32  size 2

OrderSorted: sizeof 24, alignof 8
  price    offset  0  size 8
  id       offset  8  size 8
  qty      offset 16  size 4
  venue    offset 20  size 2
  active   offset 22  size 1
  is_buy   offset 23  size 1

Empty 1, WithEmpty 4, Tail 16, Tail[2] 32, Line 64 (alignof 64)
standard layout: Order 1, trivially copyable: Order 1
```

- every member starts at a multiple of its alignment; the struct's alignment is its largest member's
- `Order` holds 24 bytes of data in **40**; sorting by alignment gives `OrderSorted` **24**, no padding
- `Tail` is padded to 16 so that in `Tail[2]` the second `double` is aligned too
- an empty class is 1 byte; with `[[no_unique_address]]` it costs nothing; `alignas(64)` makes `Line` 64

---

## The holes, as pahole sees them

```sh
pahole -C Order layout
```

```output
struct Order {
	bool                       active;               /*     0     1 */

	/* XXX 7 bytes hole, try to pack */

	double                     price;                /*     8     8 */
	int                        qty;                  /*    16     4 */
	bool                       is_buy;               /*    20     1 */

	/* XXX 3 bytes hole, try to pack */

	long int                   id;                   /*    24     8 */
	short int                  venue;                /*    32     2 */

	/* size: 40, cachelines: 1, members: 6 */
	/* sum members: 24, holes: 2, sum holes: 10 */
	/* padding: 6 */
	/* last cacheline: 40 bytes */
};
```

(`-g` in the build is what gives pahole and gdb the layout.) 7 bytes before `price`, 3 before `id`, 6 at the end: 16 wasted bytes out of 40.

---

## The same with gdb, side by side

```sh
gdb -q -batch -ex 'ptype /o struct Order' -ex 'ptype /o struct OrderSorted' ./layout
```

```output
/* offset      |    size */  type = struct Order {
/*      0      |       1 */    bool active;
/* XXX  7-byte hole      */
/*      8      |       8 */    double price;
/*     16      |       4 */    int qty;
/*     20      |       1 */    bool is_buy;
/* XXX  3-byte hole      */
/*     24      |       8 */    long id;
/*     32      |       2 */    short venue;
/* XXX  6-byte padding   */

                               /* total size (bytes):   40 */
                             }
/* offset      |    size */  type = struct OrderSorted {
/*      0      |       8 */    double price;
/*      8      |       8 */    long id;
/*     16      |       4 */    int qty;
/*     20      |       2 */    short venue;
/*     22      |       1 */    bool active;
/*     23      |       1 */    bool is_buy;

                               /* total size (bytes):   24 */
                             }
```

`ptype /o` works wherever gdb does, no extra package needed.

---

## -Wpadded names every hole

```sh
$CXX -Wpadded -c layout.cpp -o /dev/null 2>&1 | grep -E 'warning' | sed 's/^layout.cpp://'
```

```output
8:12: warning: padding struct to align ‘Order::price’ [-Wpadded]
11:12: warning: padding struct to align ‘Order::id’ [-Wpadded]
6:8: warning: padding struct size to alignment boundary with 6 bytes [-Wpadded]
26:8: warning: padding struct size to alignment boundary with 7 bytes [-Wpadded]
27:20: warning: padding struct size to alignment boundary with 60 bytes [-Wpadded]
```

- lines 8 and 11 are the two holes in `Order`, line 6 its tail padding
- line 26 is `Tail` (7 bytes), line 27 `Line` (60 bytes, on purpose)
- `OrderSorted` gets no warning: it has no padding

---

## Padding bytes are not part of the value

```cpp bytes.cpp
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
```

---

## Run it

```sh
$CXX bytes.cpp -o bytes && ./bytes
```

```output
sizeof(Key) = 12, sizeof(KeyTight) = 8
a:     54 aa aa aa 07 00 00 00 bb 01 aa aa
b:     54 55 55 55 07 00 00 00 bb 01 55 55
members equal: 1, memcmp == 0: 0
has_unique_object_representations: Key 0, KeyTight 1
```

- `'T'` = `54`, `7` = `07 00 00 00`, `443` = `bb 01` (little-endian)
- the padding bytes keep whatever was in memory before (`aa` or `55`)
- so equal members, but `memcmp` says **different**: never `memcmp` or hash raw bytes of a padded struct
- `has_unique_object_representations` tells you at compile time whether that is safe

---

## Value-init zeroes the padding

```cpp extras.cpp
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
```

```sh
$CXX extras.cpp -o extras && ./extras
```

```output
Key{}:   54 00 00 00 07 00 00 00 bb 01 00 00
hardware_destructive_interference_size = 64
sizeof(Poly) = 16, sizeof(Flags) = 4, sizeof(WithEmptyPlain) = 8
```

- `Key{}` (value-init) zero-fills the whole object first, padding included
- 64 bytes is the cache-line size to keep apart data written by different threads (`alignas(64)`)
- a virtual function adds an 8-byte vptr; 16 bits of bit-fields fit in one `unsigned`; a plain empty member costs 4 here

---

## packed: smaller, misaligned

```cpp packed.cpp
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
```

---

## Run it, and the compiler pushes back

```sh
$CXX packed.cpp -o packed && ./packed
```

```output
packed.cpp: In function ‘int main()’:
packed.cpp:21:14: warning: taking address of packed member of ‘OrderPacked’ may result in an unaligned pointer value [-Waddress-of-packed-member]
   21 |     int* p = &o.qty;             // a pointer that lies about alignment
      |              ^~~~~~
sizeof 24, alignof 1
qty at offset 9
```

```sh
$CXX -DBIND packed.cpp -o packed_bind 2>&1 | grep -E 'error|warning' | sed 's/^packed.cpp://'
```

```output
19:12: error: cannot bind packed field ‘o.OrderPacked::qty’ to ‘int&’
21:14: warning: taking address of packed member of ‘OrderPacked’ may result in an unaligned pointer value [-Waddress-of-packed-member]
```

- packed removes all padding: 24 bytes, alignment 1, `qty` at the odd offset 9
- an `int*` to it claims an alignment it does not have; a reference cannot be bound at all
- reordering gave the same 24 bytes **without** misaligned members

---

## Does the smaller struct scan faster?

```cpp scan.cpp
// scan.cpp: the same loop over 40-byte and 24-byte orders (cpp11).
#include <chrono>
#include <cstdio>
#include <vector>

struct Order       { bool active; double price; int qty; bool is_buy; long id; short venue; };
struct OrderSorted { double price; long id; int qty; short venue; bool active; bool is_buy; };

template <class O>
static void run(const char* name) {
    const std::size_t n = 2'000'000;
    std::vector<O> v(n);
    for (std::size_t i = 0; i < n; ++i) {
        v[i].active = true; v[i].price = 1.0 + i % 7; v[i].qty = int(i % 13);
        v[i].is_buy = i & 1; v[i].id = long(i); v[i].venue = short(i % 5);
    }
    double best = 1e9, total = 0;
    for (int rep = 0; rep < 15; ++rep) {
        auto t0 = std::chrono::steady_clock::now();
        double s = 0;
        for (const O& o : v)
            if (o.active) s += o.price * o.qty;
        auto t1 = std::chrono::steady_clock::now();
        best = std::min(best, std::chrono::duration<double, std::milli>(t1 - t0).count());
        total += s;
    }
    std::printf("%-12s %2zu bytes x %zu = %5.1f MB   best of 15: %5.2f ms   (checksum %.0f)\n",
                name, sizeof(O), n, sizeof(O) * n / 1e6, best, total);
}

int main() {
    run<Order>("Order");
    run<OrderSorted>("OrderSorted");
    run<Order>("Order");
    run<OrderSorted>("OrderSorted");
}
```

```sh
$CXX scan.cpp -o scan && ./scan
```

```output
Order        40 bytes x 2000000 =  80.0 MB   best of 15:  3.63 ms   (checksum 719999310)
OrderSorted  24 bytes x 2000000 =  48.0 MB   best of 15:  2.09 ms   (checksum 719999310)
Order        40 bytes x 2000000 =  80.0 MB   best of 15:  2.99 ms   (checksum 719999310)
OrderSorted  24 bytes x 2000000 =  48.0 MB   best of 15:  2.02 ms   (checksum 719999310)
```

- same work, same checksum; the 24-byte layout moves 40% less memory
- here it was about 1.5x to 1.7x faster; timings are noisy and depend on your machine (these are from one WSL run)

---

## Cheat sheet

- every type has a size and an alignment; a member starts at a multiple of its alignment
- a struct's alignment is its largest member's; its size is rounded up to it (for arrays)
- order members from largest to smallest alignment to remove padding
- see the layout with `offsetof`, `pahole`, gdb's `ptype /o`, or `-Wpadded`
- padding bytes hold garbage: do not `memcmp` or hash padded structs; `Key{}` zeroes them
- `packed` removes padding but makes members misaligned: no references, risky pointers
- `alignas(64)` puts data on its own cache line; empty members are free with `[[no_unique_address]]`
- a vptr adds 8 bytes at the front

Next: **cpp12**, virtual functions under the hood.
