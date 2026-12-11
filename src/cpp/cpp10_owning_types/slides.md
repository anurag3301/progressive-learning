<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ and C++20, and **strace** (6.8) for one slide. These outputs are from:

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

All slides compile with the same flags, and run in one empty folder (the programs create `a.txt`, `b.txt`, `log.txt`, `app.log`, `app2.log`):

```sh
CXX="g++ -std=c++20 -O2 -Wall -Wextra"
```

---

## The naive wrapper: an implicit copy

```cpp bad_copy.cpp
// bad_copy.cpp: an fd wrapper that forgot to delete its copy operations.
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>

struct NaiveFd {                       // destructor closes, copy is implicit
    int fd;
    ~NaiveFd() { std::printf("  ~NaiveFd closes fd %d\n", fd); ::close(fd); }
};

int main() {
    int log = -1;
    {
        NaiveFd a{::open("a.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644)};
        {
            NaiveFd b = a;             // compiles: copies the int
            std::printf("a.fd = %d, b.fd = %d\n", a.fd, b.fd);
        }                              // b closes fd 3
        log = ::open("log.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
        std::printf("log.txt opened as fd %d\n", log);
    }                                  // a closes fd 3 too: that is log.txt now
    if (::write(log, "hello\n", 6) < 0)
        std::printf("write(log) failed: %s\n", std::strerror(errno));
}
```

```sh
$CXX bad_copy.cpp -o bad_copy && ./bad_copy
```

```output
a.fd = 3, b.fd = 3
  ~NaiveFd closes fd 3
log.txt opened as fd 3
  ~NaiveFd closes fd 3
write(log) failed: Bad file descriptor
```

- the copy shares fd 3; `b` closes it, and the kernel **reuses** the number 3 for `log.txt`
- `a`'s destructor then closes the wrong file, and the write to the log fails
- a resource owner must forbid copying (or define what a copy means)

---

## UniqueFd: the move-only owner

```cpp unique_fd.h
// unique_fd.h: a move-only owner of one POSIX file descriptor (cpp10).
#pragma once
#include <cerrno>
#include <system_error>
#include <utility>
#include <fcntl.h>
#include <unistd.h>

class UniqueFd {
public:
    UniqueFd() noexcept = default;                       // empty: owns nothing
    explicit UniqueFd(int fd) noexcept : fd_(fd) {}      // adopt an fd we own

    UniqueFd(const UniqueFd&) = delete;                  // one owner only
    UniqueFd& operator=(const UniqueFd&) = delete;

    UniqueFd(UniqueFd&& o) noexcept : fd_(o.release()) {}
    UniqueFd& operator=(UniqueFd&& o) noexcept {
        reset(o.release());                              // safe for self-move too
        return *this;
    }
    ~UniqueFd() { reset(); }

    int get() const noexcept { return fd_; }
    explicit operator bool() const noexcept { return fd_ >= 0; }

    [[nodiscard]] int release() noexcept {               // give up ownership
        return std::exchange(fd_, -1);
    }
    void reset(int fd = -1) noexcept {                   // close the old one
        int old = std::exchange(fd_, fd);
        if (old >= 0) ::close(old);                      // errors ignored here
    }
    int close() noexcept {                               // close and report
        int r = ::close(release());
        return r == 0 ? 0 : errno;
    }
    friend void swap(UniqueFd& a, UniqueFd& b) noexcept {
        std::swap(a.fd_, b.fd_);
    }

private:
    int fd_ = -1;                                        // 0 is a valid fd!
};

// Factories: the only places that call the raw syscalls.
inline UniqueFd open_fd(const char* path, int flags, mode_t mode = 0644) {
    int fd = ::open(path, flags | O_CLOEXEC, mode);
    if (fd < 0) throw std::system_error(errno, std::generic_category(), path);
    return UniqueFd(fd);
}

struct Pipe { UniqueFd read, write; };

inline Pipe make_pipe() {
    int p[2];
    if (::pipe2(p, O_CLOEXEC) < 0)
        throw std::system_error(errno, std::generic_category(), "pipe2");
    return {UniqueFd(p[0]), UniqueFd(p[1])};
}
```

---

## The design, in short

- empty state is **-1**, because 0 is a valid descriptor
- copy deleted; move = `release()` from the source, `reset()` into the target, all `noexcept`
- move assignment is `reset(o.release())`: with self-move, `release()` returns our own fd and `reset()` puts it straight back, nothing closed
- `reset()` swaps in the new value **first**, then closes the old one; `close()` reports the error, the destructor cannot
- factories (`open_fd`, `make_pipe`) are the only places that call raw syscalls, and they add `O_CLOEXEC`

libstdc++'s `unique_ptr` does the same:

```sh
grep -n -A6 'operator=(__uniq_ptr_impl&& __u) noexcept' /usr/include/c++/13/bits/unique_ptr.h
grep -n -A7 'void reset(pointer __p) noexcept' /usr/include/c++/13/bits/unique_ptr.h | head -8
```

```output
189:      __uniq_ptr_impl& operator=(__uniq_ptr_impl&& __u) noexcept
190-      {
191-	reset(__u.release());
192-	_M_deleter() = std::forward<_Dp>(__u._M_deleter());
193-	return *this;
194-      }
195-
206:      void reset(pointer __p) noexcept
207-      {
208-	const pointer __old_p = _M_ptr();
209-	_M_ptr() = __p;
210-	if (__old_p)
211-	  _M_deleter()(__old_p);
212-      }
213-
```

---

## UniqueFd in action

```cpp basic.cpp
// basic.cpp: UniqueFd in action (move, release, reset, self-move, sizeof).
#include "unique_fd.h"
#include <cstdio>
#include <type_traits>
#include <vector>

static_assert(!std::is_copy_constructible_v<UniqueFd>);
static_assert(std::is_nothrow_move_constructible_v<UniqueFd>);
static_assert(std::is_nothrow_move_assignable_v<UniqueFd>);
static_assert(sizeof(UniqueFd) == sizeof(int));

int main() {
    UniqueFd a = open_fd("a.txt", O_WRONLY | O_CREAT | O_TRUNC);
    std::printf("a=%d\n", a.get());
    UniqueFd b = std::move(a);                  // ownership moves, no syscall
    std::printf("after move: a=%d b=%d\n", a.get(), b.get());

    b = std::move(b);                           // self-move: must not close
    std::printf("after self-move: b=%d\n", b.get());

    b.reset(::open("b.txt", O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644));
    std::printf("after reset: b=%d\n", b.get());   // old fd closed first? see strace

    int raw = b.release();                      // we own raw now
    std::printf("after release: b=%d raw=%d\n", b.get(), raw);
    ::close(raw);

    std::vector<UniqueFd> v;
    for (int i = 0; i < 3; ++i)
        v.push_back(open_fd("a.txt", O_RDONLY));   // moves only, never copies
    std::printf("vector holds fds %d %d %d\n", v[0].get(), v[1].get(), v[2].get());
    std::printf("sizeof(UniqueFd) = %zu\n", sizeof(UniqueFd));
    std::printf("end of main\n");
}                                               // v's three fds closed here
```

---

## Run it

```sh
$CXX basic.cpp -o basic && ./basic
```

```output
basic.cpp: In function ‘int main()’:
basic.cpp:18:7: warning: moving ‘b’ of type ‘UniqueFd’ to itself [-Wself-move]
   18 |     b = std::move(b);                           // self-move: must not close
      |     ~~^~~~~~~~~~~~~~
basic.cpp:18:7: note: remove ‘std::move’ call
a=3
after move: a=-1 b=3
after self-move: b=3
after reset: b=4
after release: b=-1 raw=4
vector holds fds 3 4 5
sizeof(UniqueFd) = 4
end of main
```

- g++ warns about the deliberate self-move (`-Wself-move`); `b` still holds fd 3 afterwards
- the moved-from `a` is -1; `release()` leaves `b` at -1 and hands fd 4 to us
- moves only, so a `std::vector<UniqueFd>` works; the wrapper costs nothing: 4 bytes, like an `int`

---

## The syscalls, with strace

```sh
strace -o basic.strace -e trace=openat,close ./basic > /dev/null
sed -n '/"a.txt"/,$p' basic.strace
```

```output
openat(AT_FDCWD, "a.txt", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0644) = 3
openat(AT_FDCWD, "b.txt", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0644) = 4
close(3)                                = 0
close(4)                                = 0
openat(AT_FDCWD, "a.txt", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "a.txt", O_RDONLY|O_CLOEXEC) = 4
openat(AT_FDCWD, "a.txt", O_RDONLY|O_CLOEXEC) = 5
close(3)                                = 0
close(4)                                = 0
close(5)                                = 0
+++ exited with 0 +++
```

- the move and the self-move make **no** syscalls
- `reset` opens `b.txt` (fd 4) before closing fd 3; `close(4)` is our manual `::close(raw)`
- every fd is closed exactly once; the vector's three at the end of `main`

---

## Copying is a compile error

```sh
printf '#include "unique_fd.h"\nint main(){ UniqueFd a; UniqueFd b = a; }\n' > copy_err.cpp
$CXX -c copy_err.cpp -o /dev/null 2>&1 | grep -E 'error|deleted here' | sed 's/^.*copy_err/copy_err/'
```

```output
copy_err.cpp:2:38: error: use of deleted function ‘UniqueFd::UniqueFd(const UniqueFd&)’
```

The mistake from `bad_copy.cpp` cannot be written any more.

---

## An exception between open and close

```cpp leak.cpp
// leak.cpp: an exception between open() and close() leaks a raw fd.
#include "unique_fd.h"
#include <cstdio>
#include <stdexcept>
#include <string>

static int open_fds() {                         // count valid fds, opening none
    int n = 0;
    for (int fd = 0; fd < 4096; ++fd) n += ::fcntl(fd, F_GETFD) != -1;
    return n;
}

static void parse(int fd) {                     // pretend the content is bad
    char c;
    if (::read(fd, &c, 1) >= 0) throw std::runtime_error("bad header");
}

static void load_raw(const char* path) {
    int fd = ::open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0) throw std::system_error(errno, std::generic_category(), path);
    parse(fd);                                  // throws: close() never runs
    ::close(fd);
}

static void load_owned(const char* path) {
    UniqueFd fd = open_fd(path, O_RDONLY);
    parse(fd.get());                            // throws: ~UniqueFd closes
}

int main() {
    std::printf("open fds at start: %d\n", open_fds());
    std::string last;
    for (int i = 0; i < 1000; ++i)
        try { load_raw("a.txt"); } catch (const std::exception& e) { last = e.what(); }
    std::printf("after 1000 failed load_raw:   %d  (last error: %s)\n", open_fds(), last.c_str());
    for (int i = 0; i < 1000; ++i)
        try { load_owned("a.txt"); } catch (const std::exception&) {}
    std::printf("after 1000 failed load_owned: %d\n", open_fds());
    try { load_owned("missing.txt"); }
    catch (const std::system_error& e) {
        std::printf("open_fd threw: %s (errno %d)\n", e.what(), e.code().value());
    }
}
```

---

## Run it, then with a 64-fd limit

`a.txt` comes from the earlier `basic` run.

```sh
$CXX leak.cpp -o leak && ./leak
sh -c 'ulimit -n 64; ./leak'
```

```output
open fds at start: 4
after 1000 failed load_raw:   1004  (last error: bad header)
after 1000 failed load_owned: 1004
open_fd threw: missing.txt: No such file or directory (errno 2)
open fds at start: 4
after 1000 failed load_raw:   64  (last error: a.txt: Too many open files)
after 1000 failed load_owned: 64
open_fd threw: missing.txt: Too many open files (errno 24)
```

- each failed `load_raw` leaks one fd: 1000 more; `load_owned` leaks **none** (the count stays 1004)
- with `ulimit -n 64` the raw leaks fill the table, and then even `open_fd` fails with `EMFILE` (errno 24)
- the 4th fd at start was inherited from the shell (here: WSL's fd 7)

---

## Basic vs strong exception guarantee

```cpp strong.cpp
// strong.cpp: basic vs strong exception guarantee for "reopen the log file".
#include "unique_fd.h"
#include <cstdio>
#include <string>

class Log {
public:
    explicit Log(std::string p)
        : fd_(open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND)), path_(std::move(p)) {}

    void reopen_basic(const std::string& p) {    // basic guarantee only
        fd_.reset();                             // old file closed first
        path_ = p;
        fd_ = open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND);   // may throw
    }
    void reopen_strong(const std::string& p) {   // strong guarantee
        UniqueFd nf = open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND);  // may throw
        std::string np = p;                                               // may throw
        fd_ = std::move(nf);                     // commit: noexcept from here on
        path_ = std::move(np);
    }
    void show(const char* when) const {
        std::printf("%-22s fd=%d path=%s\n", when, fd_.get(), path_.c_str());
    }

private:
    UniqueFd fd_;
    std::string path_;
};

int main() {
    Log a("app.log");
    a.show("start:");
    try { a.reopen_basic("/no/such/dir/app.log"); }
    catch (const std::exception& e) { std::printf("  threw: %s\n", e.what()); }
    a.show("after reopen_basic:");

    Log b("app.log");
    b.show("start:");
    try { b.reopen_strong("/no/such/dir/app.log"); }
    catch (const std::exception& e) { std::printf("  threw: %s\n", e.what()); }
    b.show("after reopen_strong:");
    b.reopen_strong("app2.log");
    b.show("reopen_strong ok:");
}
```

---

## Run it

```sh
$CXX strong.cpp -o strong && ./strong
```

```output
start:                 fd=3 path=app.log
  threw: /no/such/dir/app.log: No such file or directory
after reopen_basic:    fd=-1 path=/no/such/dir/app.log
start:                 fd=3 path=app.log
  threw: /no/such/dir/app.log: No such file or directory
after reopen_strong:   fd=3 path=app.log
reopen_strong ok:      fd=4 path=app2.log
```

- **basic**: after the throw, `a` is valid but changed: no file, and a path that was never opened
- **strong**: do everything that can throw into locals first, then commit with `noexcept` moves; on failure nothing changed
- on success, the move assignment closes the old fd 3 and keeps the new fd 4

---

## pipe2, fork, exec: why O_CLOEXEC

```cpp pipe.cpp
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
```

---

## Run it three ways

```sh
$CXX pipe.cpp -o pipe && ./pipe
./pipe nocloexec
./pipe keep
```

```output
pipe: read=3 write=4
ls /proc/self/fd in the child: 0 1 2 3 7 
EOF
child exited 0
pipe: read=3 write=4
ls /proc/self/fd in the child: 0 1 2 3 4 5 7 
EOF
child exited 0
pipe: read=3 write=4
ls /proc/self/fd in the child: 0 1 2 3 7 
no EOF after 1 s: a write end is still open
child exited 0
```

- with `O_CLOEXEC`, the pipe's fds 3 and 4 vanish at `exec`; the child's 3 is `ls`'s own directory handle
- without it (`nocloexec`), the child **inherits** both pipe ends (3, 4) and `ls` opens 5
- `keep`: the parent never drops its write end, so the reader never sees EOF; every write end must be closed
- fd 7 was already open in the WSL shell this ran from, without close-on-exec

---

## Cheat sheet

- an owning type: one resource, closed in the destructor, empty state that cannot be confused with a real handle (-1, not 0)
- delete copy; implement move as `release()` + `reset()`, all `noexcept`
- `reset()`: store the new value first, then release the old; this also makes self-move safe
- `release()` is `[[nodiscard]]`: the caller now owns the raw handle
- the destructor ignores close errors; give callers an explicit `close()` that reports them
- wrap the raw syscalls in factories that throw and set `O_CLOEXEC`
- strong guarantee: do the throwing work into locals, then commit with non-throwing moves
- close every write end of a pipe, or the reader never sees EOF

Next: **cpp11**, object layout.
