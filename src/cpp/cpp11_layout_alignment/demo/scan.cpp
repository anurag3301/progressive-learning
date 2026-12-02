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
