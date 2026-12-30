## What you need

A Linux shell with g++ 13 or newer: `std::expected` is **C++23**. These outputs are from **g++ 13.3** on Ubuntu 24.04.

Put every file from the next slides in one folder, and create two small files to open:

```sh
echo volume=7 > settings.txt
echo secret > locked.txt; chmod 000 locked.txt
```

- run it as a normal user: root may open the locked file anyway

---

## The old wrapper stays silent

A constructor can't return anything, so the failure is hidden in a `-1`.

```cpp old.cpp
// cpp22: the old wrapper. A constructor can't return anything, so a failure stays silent.
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>

class Fd {
public:
    explicit Fd(const char* path) : fd_(::open(path, O_RDONLY)) {}
    ~Fd() { if (fd_ >= 0) ::close(fd_); }
    Fd(const Fd&) = delete;
    Fd& operator=(const Fd&) = delete;
    int get() const { return fd_; }
private:
    int fd_;                       // -1 means: it didn't work
};

int main() {
    Fd f("setings.txt");           // a typo: this file doesn't exist
    std::puts("file opened, let's read");

    char buf[64];
    if (::read(f.get(), buf, sizeof buf) < 0)
        std::printf("read: %s\n", std::strerror(errno));
}
```

```sh
g++ -std=c++23 -O2 -Wall -Wextra old.cpp -o old
./old
```

```output
file opened, let's read
read: Bad file descriptor
```

- the real problem was a missing file, but nobody looked
- the `read` on fd -1 fails later, with a message about something else

---

## A number, and who it belongs to

```cpp codes.cpp
// cpp22: an error_code is a number, plus who the number belongs to.
#include <future>
#include <iostream>
#include <system_error>

void show(std::error_code e) {
    std::cout << e.value() << " from " << e.category().name() << ": " << e.message() << '\n';
}

int main() {
    show(std::error_code(2, std::system_category()));
    show(std::error_code(2, std::future_category()));

    std::error_code e(2, std::system_category());
    if (e == std::errc::no_such_file_or_directory)      // compare with a name, not with 2
        std::cout << "same thing as no_such_file_or_directory\n";
}
```

```sh
g++ -std=c++23 -O2 -Wall -Wextra codes.cpp -o codes
./codes
```

```output
2 from system: No such file or directory
2 from future: Promise already satisfied
same thing as no_such_file_or_directory
```

- an `error_code` is a value plus a **category**: the same 2 means two different things
- `std::errc` has names for the common errors, so you don't compare with bare numbers
- the numbers of `std::future_category` are up to the library: these are from libstdc++

---

## A file, or the reason

This header is shared by the next programs.

```cpp fd.hpp
// cpp22: the new wrapper. open() hands back a file, or the reason why there is none.
#pragma once
#include <cerrno>
#include <expected>
#include <fcntl.h>
#include <string>
#include <system_error>
#include <unistd.h>
#include <utility>

inline std::error_code last_error() { return {errno, std::system_category()}; }

class Fd {
public:
    [[nodiscard]] static std::expected<Fd, std::error_code> open(const char* path) {
        int fd = ::open(path, O_RDONLY);
        if (fd < 0)
            return std::unexpected(last_error());
        return Fd(fd);
    }

    [[nodiscard]] std::expected<std::string, std::error_code> read_some() const {
        std::string s(64, '\0');
        ssize_t n = ::read(fd_, s.data(), s.size());
        if (n < 0)
            return std::unexpected(last_error());
        s.resize(static_cast<std::size_t>(n));
        return s;
    }

    Fd(Fd&& o) noexcept : fd_(std::exchange(o.fd_, -1)) {}
    Fd& operator=(Fd&& o) noexcept { std::swap(fd_, o.fd_); return *this; }
    ~Fd() { if (fd_ >= 0) ::close(fd_); }

private:
    explicit Fd(int fd) : fd_(fd) {}     // private: only open() can make one
    int fd_;
};
```

- `open` returns `std::expected<Fd, std::error_code>`: one of the two, never both
- `std::unexpected(...)` fills the error side
- the constructor is private, so `open` is the only way to get a new `Fd`
- a moved-from `Fd` still holds -1, so don't use it after `std::move`

---

## Look inside first

```cpp open.cpp
// cpp22: the caller gets one box, and looks inside before using it.
#include "fd.hpp"
#include <iostream>

void try_open(const char* path) {
    auto f = Fd::open(path);
    if (!f) {
        std::cout << path << ": " << f.error().message() << '\n';
        return;
    }
    std::cout << path << ": open\n";
}

int main() {
    try_open("settings.txt");
    try_open("setings.txt");
    try_open("locked.txt");
}
```

```sh
g++ -std=c++23 -O2 -Wall -Wextra open.cpp -o open
./open
```

```output
settings.txt: open
setings.txt: No such file or directory
locked.txt: Permission denied
```

- `if (!f)` asks: is there an error in the box?
- `f.error()` is the reason, `*f` or `f->` is the file
- each failure now has its own true message

---

## Forgetting to look

```cpp forget.cpp
// cpp22: two ways to be careless. The compiler sees the first, value() stops the second.
#include "fd.hpp"
#include <iostream>

int main() {
    Fd::open("setings.txt");                    // nobody takes the box

    try {
        Fd f = Fd::open("setings.txt").value(); // takes the file without looking
        std::cout << "never printed\n";
    } catch (const std::exception& e) {
        std::cout << "stopped: " << e.what() << '\n';
    }
}
```

```sh
g++ -std=c++23 -O2 -Wall -Wextra forget.cpp -o forget
./forget
```

(trimmed: only the warning line and the program's output)

```output
forget.cpp:6:28: warning: ignoring return value of ‘static std::expected<Fd, std::error_code> Fd::open(const char*)’, declared with attribute ‘nodiscard’ [-Wunused-result]
```

```output
stopped: bad access to std::expected without expected value
```

- the warning comes from `[[nodiscard]]` on our `open`
- `.value()` checks, and throws `std::bad_expected_access`
- `*f` and `f->` don't check: on an error that's undefined behaviour

---

## Two steps

By hand, and then with `and_then`. Both do the same.

```cpp chain.cpp
// cpp22: two steps, and each one can fail. By hand first, then with and_then.
#include "fd.hpp"
#include <iostream>

using Text = std::expected<std::string, std::error_code>;

Text load_by_hand(const char* path) {
    auto f = Fd::open(path);
    if (!f)
        return std::unexpected(f.error());      // pass the reason on
    return f->read_some();
}

Text load(const char* path) {
    return Fd::open(path)
        .and_then([](const Fd& f) { return f.read_some(); });
}

void show(const char* path, const Text& t) {
    if (t)
        std::cout << path << ": " << *t;
    else
        std::cout << path << ": " << t.error().message() << '\n';
}

int main() {
    for (const char* path : {"settings.txt", "setings.txt", "/tmp"}) {
        show(path, load_by_hand(path));
        show(path, load(path));
    }
    std::cout << load("setings.txt").value_or("volume=5\n");
}
```

```sh
g++ -std=c++23 -O2 -Wall -Wextra chain.cpp -o chain
./chain
```

```output
settings.txt: volume=7
settings.txt: volume=7
setings.txt: No such file or directory
setings.txt: No such file or directory
/tmp: Is a directory
/tmp: Is a directory
volume=5
```

- `and_then` runs the next step only if there's a value, else it passes the error on
- opening a directory for reading works, but reading it fails: the second step has its own error
- `value_or` gives you a fallback, here a default setting

---

## What it costs

```cpp cost.cpp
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
```

```sh
g++ -std=c++23 -O2 -Wall -Wextra cost.cpp -o cost
./cost
```

```output
      0 bad words:  expected      56 ms   throw      56 ms
 500000 bad words:  expected      51 ms   throw    1260 ms
```

- measured on a small VPS, so your numbers will differ
- with no errors, both take about the same time
- with half a million errors, the box doesn't get slower, and throwing takes more than a second

---

## Cheat sheet

- `std::expected<T, E>`: a `T`, or an `E` that says why not
- `return value;` for success, `return std::unexpected(e);` for failure
- `if (!r)` then `r.error()`, else `*r`
- `.value()` checks and throws, `*r` doesn't check
- `.and_then(f)` for the next step that can fail, `.value_or(x)` for a fallback
- `std::error_code`: number plus category, with a `message()`
- put `[[nodiscard]]` on functions that return an error
- the caller will deal with it: return it. Rare, and far from help: throw

Next: **cpp23_optional_variant**, more boxes that hold one of several things
