// bench.cpp: one blocking client, N requests, with and without keep-alive (net05).
#include "unique_fd.h"
#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>

static UniqueFd dial(int port) {
    UniqueFd s(socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0));
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (connect(s.get(), (sockaddr*)&a, sizeof a) < 0) { perror("connect"); exit(1); }
    return s;
}

int main(int argc, char** argv) {
    int port = argc > 1 ? atoi(argv[1]) : 8080, n = argc > 2 ? atoi(argv[2]) : 2000;
    const std::string req = "GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\n";
    for (bool keep : {true, false}) {
        auto t0 = std::chrono::steady_clock::now();
        UniqueFd s;
        for (int i = 0; i < n; i++) {
            if (!s) s = dial(port);
            if (send(s.get(), req.data(), req.size(), 0) != (ssize_t)req.size()) return 1;
            std::string got;
            char buf[1024];
            while (got.size() < 6 || got.compare(got.size() - 6, 6, "hello\n") != 0) {
                ssize_t r = read(s.get(), buf, sizeof buf);
                if (r <= 0) { puts("connection lost"); return 1; }
                got.append(buf, r);
            }
            if (!keep) s.reset();
        }
        double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        printf("%-27s %d requests, %6.1f us each\n",
               keep ? "one kept-alive connection:" : "a new connection each time:", n, sec / n * 1e6);
    }
}
