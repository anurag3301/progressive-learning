// cpp18 demo: the compiler limits how much work constant evaluation may do.
constexpr long sum(long n) {
    long s = 0;
    for (long i = 0; i < n; ++i) s += i;
    return s;
}

constexpr long ok = sum(100000);
constexpr long too_much = sum(1000000);

int main() { return ok + too_much > 0; }
