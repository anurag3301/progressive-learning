// mt_predict.cpp: clone a std::mt19937 from 624 of its outputs, then predict it.
#include <cstdint>
#include <cstdio>
#include <random>
#include <sstream>

// mt19937 tempers each state word before returning it:
//   y ^= y >> 11;  y ^= (y << 7) & 0x9d2c5680;  y ^= (y << 15) & 0xefc60000;  y ^= y >> 18;
// every step is invertible, so undo them in reverse order.
static uint32_t untemper(uint32_t y) {
    y ^= y >> 18;
    y ^= (y << 15) & 0xefc60000u;
    uint32_t x = y;
    for (int i = 0; i < 4; ++i)          // 7 more correct bits per round
        x = y ^ ((x << 7) & 0x9d2c5680u);
    x ^= x >> 11;
    x ^= x >> 22;
    return x;
}

int main() {
    std::random_device rd;
    std::mt19937 victim(rd());          // seeded with real randomness: the seed is unknown

    uint32_t seen[624];                 // 624 outputs the attacker gets to see
    for (auto& v : seen)
        v = victim();
    std::printf("observed: %08x %08x %08x ... (624 outputs)\n", seen[0], seen[1], seen[2]);

    // the 624 untempered words ARE the generator's state. Load them with the
    // engine's own text format: libstdc++ writes the 624 words, then the
    // position in them; 624 means "all used, twist on the next call".
    std::stringstream state;
    for (uint32_t v : seen)
        state << untemper(v) << ' ';
    state << 624;
    std::mt19937 clone;
    state >> clone;
    std::printf("state loaded: %s\n", state.fail() ? "no" : "yes");

    for (int i = 0; i < 5; ++i) {
        uint32_t p = clone(), r = victim();
        std::printf("predicted %08x   actual %08x   %s\n", p, r, p == r ? "match" : "MISS");
    }
}
