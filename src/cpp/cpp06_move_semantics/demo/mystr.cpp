// A tiny string-like class that owns a heap buffer, to show what copy and move do.
#include <cstdio>
#include <cstring>
#include <utility>

class Str {
    char* data_;
    std::size_t len_;
public:
    explicit Str(const char* s) : len_(std::strlen(s)) {
        data_ = new char[len_ + 1];
        std::memcpy(data_, s, len_ + 1);
    }
    ~Str() { delete[] data_; }

    // copy: allocate a new buffer and copy every byte
    Str(const Str& o) : data_(new char[o.len_ + 1]), len_(o.len_) {
        std::memcpy(data_, o.data_, len_ + 1);
        std::puts("copy ctor");
    }
    // move: steal the pointer, leave the source empty
    Str(Str&& o) noexcept : data_(o.data_), len_(o.len_) {
        o.data_ = nullptr;
        o.len_ = 0;
        std::puts("move ctor");
    }
    Str& operator=(const Str& o) {
        if (this != &o) {
            Str tmp(o);             // copy first (may throw)
            std::swap(data_, tmp.data_);
            std::swap(len_, tmp.len_);
        }
        std::puts("copy assign");
        return *this;
    }
    Str& operator=(Str&& o) noexcept {
        if (this != &o) {
            delete[] data_;         // free what we own
            data_ = std::exchange(o.data_, nullptr);
            len_ = std::exchange(o.len_, 0);
        }
        std::puts("move assign");
        return *this;
    }
    const void* ptr() const { return data_; }
    std::size_t size() const { return len_; }
};

int main() {
    Str a("hello, move semantics");
    std::printf("a: buf=%p len=%zu\n", a.ptr(), a.size());

    Str b = a;                      // lvalue: copy
    std::printf("b: buf=%p len=%zu\n", b.ptr(), b.size());

    Str c = std::move(a);           // rvalue: move
    std::printf("c: buf=%p len=%zu\n", c.ptr(), c.size());
    std::printf("a: buf=%p len=%zu\n", a.ptr(), a.size());

    b = std::move(c);               // move assignment
    std::printf("b: buf=%p len=%zu\n", b.ptr(), b.size());
    std::printf("c: buf=%p len=%zu\n", c.ptr(), c.size());

    a = b;                          // copy assignment into a moved-from object
    std::printf("a: buf=%p len=%zu\n", a.ptr(), a.size());
}
