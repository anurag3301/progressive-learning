// speed.cpp: 64 MiB of random bytes from mt19937, getrandom() and /dev/urandom.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fcntl.h>
#include <random>
#include <sys/random.h>
#include <unistd.h>
#include <vector>

using Clock = std::chrono::steady_clock;
constexpr size_t CHUNK = 1 << 20, ROUNDS = 64;   // 64 x 1 MiB

static double mib_per_s(Clock::time_point t0) {
    double s = std::chrono::duration<double>(Clock::now() - t0).count();
    return ROUNDS / s;
}

int main() {
    std::vector<uint32_t> buf(CHUNK / 4);
    uint32_t sink = 0;

    std::mt19937 mt(42);
    auto t0 = Clock::now();
    for (size_t r = 0; r < ROUNDS; ++r) {
        for (auto& w : buf) w = mt();
        sink ^= buf[r];
    }
    std::printf("mt19937       %7.0f MiB/s\n", mib_per_s(t0));

    t0 = Clock::now();
    for (size_t r = 0; r < ROUNDS; ++r) {
        auto* p = reinterpret_cast<char*>(buf.data());
        for (size_t got = 0; got < CHUNK;) {          // large requests may be partial
            ssize_t n = getrandom(p + got, CHUNK - got, 0);
            if (n < 0) return 1;
            got += n;
        }
        sink ^= buf[r];
    }
    std::printf("getrandom()   %7.0f MiB/s\n", mib_per_s(t0));

    int fd = open("/dev/urandom", O_RDONLY | O_CLOEXEC);
    t0 = Clock::now();
    for (size_t r = 0; r < ROUNDS; ++r) {
        auto* p = reinterpret_cast<char*>(buf.data());
        for (size_t got = 0; got < CHUNK;) {
            ssize_t n = read(fd, p + got, CHUNK - got);
            if (n <= 0) return 1;
            got += n;
        }
        sink ^= buf[r];
    }
    std::printf("/dev/urandom  %7.0f MiB/s\n", mib_per_s(t0));
    close(fd);
    return sink == 12345 ? 1 : 0;   // keep the work observable
}
