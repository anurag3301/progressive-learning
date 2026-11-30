// orders.cpp: a small program with two bugs, for the GDB demo (tools01).
// Bug 1: count() indexes by_size[] without a bounds check.
// Bug 2: note_length() calls strlen on a note that may be null.
#include <cstdio>
#include <cstring>
#include <map>
#include <string>
#include <vector>

struct Order {
    std::string customer;
    std::vector<int> items;
    const char* note;
};

struct Stats {
    int by_size[4];     // how many orders had 0, 1, 2, 3 items
    int orders;         // how many orders we counted
};
Stats g_stats;

void count(const Order& o) {
    g_stats.orders++;
    std::size_t n = o.items.size();
    g_stats.by_size[n]++;               // bug 1: n can be 4
}

std::size_t note_length(const Order& o) {
    return std::strlen(o.note);         // bug 2: note can be null
}

int main() {
    std::vector<Order> orders = {
        {"ada",   {3, 1},       "leave at door"},
        {"linus", {7, 7, 2, 9}, "ring twice"},
        {"grace", {5},          nullptr},
    };
    std::map<std::string, int> spent;
    for (const Order& o : orders) {
        count(o);
        for (int p : o.items) spent[o.customer] += p;
    }
    std::printf("orders counted: %d (expected %zu)\n", g_stats.orders, orders.size());
    for (const Order& o : orders)
        std::printf("%s: note has %zu chars\n", o.customer.c_str(), note_length(o));
}
