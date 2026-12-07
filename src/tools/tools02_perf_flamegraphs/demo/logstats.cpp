// logstats: a deliberately slow log analyser to profile (tools02).
//   ./logstats N slow|fast    generate N access-log lines, parse them, count unique IPs
// "slow" finds unique IPs with a vector and std::find (O(n * unique)),
// "fast" with std::unordered_set (expected O(n)). Everything else is identical.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <string>
#include <unordered_set>
#include <vector>

struct Entry {
    std::string ip, method, path;
    int status = 0;
};

__attribute__((noinline)) std::vector<std::string> make_lines(int n) {
    std::vector<std::string> lines;
    unsigned x = 12345;
    char buf[96];
    for (int i = 0; i < n; ++i) {
        x = x * 1103515245u + 12345u;                  // fixed-seed LCG: same log every run
        unsigned host = (x >> 8) % 6000;
        int status = (x >> 20) % 50 == 0 ? 500 : 200;
        std::snprintf(buf, sizeof buf, "10.%u.%u.%u GET /item/%u %d", host / 2500, (host / 50) % 50,
                      host % 50, (x >> 4) % 1000, status);
        lines.emplace_back(buf);
    }
    return lines;
}

__attribute__((noinline)) Entry parse(const std::string& line) {
    std::istringstream in(line);                       // convenient, and not cheap
    Entry e;
    in >> e.ip >> e.method >> e.path >> e.status;
    return e;
}

__attribute__((noinline)) size_t count_unique_slow(const std::vector<Entry>& es) {
    std::vector<std::string> seen;
    for (const Entry& e : es)
        if (std::find(seen.begin(), seen.end(), e.ip) == seen.end())  // linear scan per line
            seen.push_back(e.ip);
    return seen.size();
}

__attribute__((noinline)) size_t count_unique_fast(const std::vector<Entry>& es) {
    std::unordered_set<std::string> seen;
    seen.reserve(es.size());
    for (const Entry& e : es)
        seen.insert(e.ip);
    return seen.size();
}

__attribute__((noinline)) int count_errors(const std::vector<Entry>& es) {
    return std::count_if(es.begin(), es.end(), [](const Entry& e) { return e.status >= 500; });
}

int main(int argc, char** argv) {
    int n = argc > 1 ? std::atoi(argv[1]) : 100000;
    bool slow = argc < 3 || std::string(argv[2]) == "slow";
    auto t0 = std::chrono::steady_clock::now();
    auto ms = [&] {
        auto t = std::chrono::steady_clock::now();
        double d = std::chrono::duration<double, std::milli>(t - t0).count();
        t0 = t;
        return d;
    };
    std::vector<std::string> lines = make_lines(n);
    double t_make = ms();
    std::vector<Entry> es;
    es.reserve(lines.size());
    for (const std::string& l : lines)
        es.push_back(parse(l));
    double t_parse = ms();
    size_t uniq = slow ? count_unique_slow(es) : count_unique_fast(es);
    double t_uniq = ms();
    int errors = count_errors(es);
    double t_err = ms();
    std::printf("%d lines, %zu unique IPs, %d errors (%s)\n", n, uniq, errors, slow ? "slow" : "fast");
    std::printf("make %.0f ms, parse %.0f ms, unique %.0f ms, errors %.1f ms\n", t_make, t_parse, t_uniq, t_err);
}
