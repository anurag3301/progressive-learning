// pipe.cpp: UniqueFd around pipe2() + fork + exec. Run "./pipe" or "./pipe keep".
#include "unique_fd.h"
#include <cstdio>
#include <cstring>
#include <poll.h>
#include <sys/wait.h>

int main(int argc, char** argv) {
    bool keep = argc > 1 && std::strcmp(argv[1], "keep") == 0;
    bool noexec = argc > 1 && std::strcmp(argv[1], "nocloexec") == 0;
    Pipe p = make_pipe();                       // both ends O_CLOEXEC
    if (noexec) {                               // the same, without O_CLOEXEC
        int raw[2];
        p.read.reset(); p.write.reset();
        if (::pipe(raw) < 0) return 1;
        p = Pipe{UniqueFd(raw[0]), UniqueFd(raw[1])};
    }
    std::printf("pipe: read=%d write=%d\n", p.read.get(), p.write.get());
    std::fflush(stdout);

    pid_t pid = ::fork();
    if (pid == 0) {                             // child
        ::dup2(p.write.get(), 1);               // stdout -> pipe (dup2 clears CLOEXEC on 1)
        ::execlp("ls", "ls", "/proc/self/fd", (char*)nullptr);
        ::_exit(127);
    }
    if (!keep) p.write.reset();                 // parent: drop our write end

    char buf[256];
    for (;;) {
        pollfd pfd{p.read.get(), POLLIN, 0};
        if (::poll(&pfd, 1, 1000) == 0) {
            std::printf("no EOF after 1 s: a write end is still open\n");
            break;
        }
        ssize_t n = ::read(p.read.get(), buf, sizeof buf);
        if (n <= 0) { std::printf("EOF\n"); break; }
        for (ssize_t i = 0; i < n; ++i) if (buf[i] == '\n') buf[i] = ' ';
        std::printf("ls /proc/self/fd in the child: %.*s\n", (int)n, buf);
    }
    int st;
    ::waitpid(pid, &st, 0);
    std::printf("child exited %d\n", WEXITSTATUS(st));
}                                               // p.read (and p.write) closed here
