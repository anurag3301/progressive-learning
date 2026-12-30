// cpp22: a million words, some of them aren't numbers. Report that by return value or by throw.
#include <charconv>
#include <chrono>
#include <cstdio>
#include <expected>
#include <string>
#include <system_error>
#include <vector>

[[gnu::noinline]] std::expected<int, std::errc> parse(const std::string& s) {
    int v = 0;
    auto r = std::from_chars(s.data(), s.data() + s.size(), v);
    if (r.ec != std::errc{}) return std::unexpected(r.ec);
    return v;
}

[[gnu::noinline]] int parse_or_throw(const std::string& s) {
    int v = 0;
    auto r = std::from_chars(s.data(), s.data() + s.size(), v);
    if (r.ec != std::errc{}) throw std::system_error(std::make_error_code(r.ec));
    return v;
}

template <class F>
double ms(F f) {
    auto a = std::chrono::steady_clock::now();
    f();
    return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count();
}

int main() {
    const int n = 1'000'000;
    for (int every : {0, 2}) {                  // 0: all good, 2: every second one is bad
        std::vector<std::string> words;
        for (int i = 0; i < n; ++i)
            words.push_back(every && i % every == 0 ? "oops" : std::to_string(i));

        long bad1 = 0, bad2 = 0, sum1 = 0, sum2 = 0;
        double a = ms([&] {
            for (auto& w : words) {
                auto r = parse(w);
                if (r) sum1 += *r; else ++bad1;
            }
        });
        double b = ms([&] {
            for (auto& w : words) {
                try { sum2 += parse_or_throw(w); } catch (const std::system_error&) { ++bad2; }
            }
        });
        if (sum1 != sum2 || bad1 != bad2) return 1;
        std::printf("%7ld bad words:  expected %7.0f ms   throw %7.0f ms\n", bad1, a, b);
    }
}
