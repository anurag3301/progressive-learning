// Ownership transfer with std::unique_ptr (libstdc++ 13, GCC 13.3).
#include <cstdio>
#include <memory>
#include <type_traits>
#include <utility>

struct Res {
    int id;
    explicit Res(int i) : id(i) { std::printf("  Res(%d) built at %p\n", id, static_cast<void*>(this)); }
    ~Res() { std::printf("  Res(%d) destroyed\n", id); }
};

static_assert(!std::is_copy_constructible_v<std::unique_ptr<Res>>);
static_assert(std::is_nothrow_move_constructible_v<std::unique_ptr<Res>>);

std::unique_ptr<Res> make(int id) { return std::make_unique<Res>(id); }

void sink(std::unique_ptr<Res> p) {          // takes ownership
    std::printf("  sink owns Res(%d)\n", p->id);
}                                            // destroyed here

void peek(const Res& r) {                    // only borrows
    std::printf("  peek sees Res(%d)\n", r.id);
}

int main() {
    auto a = make(1);
    std::printf("a.get()=%p\n", static_cast<void*>(a.get()));
    std::unique_ptr<Res> b = std::move(a);
    std::printf("after move: a.get()=%p  b.get()=%p\n", static_cast<void*>(a.get()),
                static_cast<void*>(b.get()));
#ifdef TRY_COPY
    std::unique_ptr<Res> c = b;
#endif
    peek(*b);
    sink(std::move(b));
    std::printf("after sink: b is %s\n", b ? "set" : "null");

    auto d = make(2);
    d = make(3);                             // move assignment destroys Res(2)
    std::puts("reset:");
    d.reset();                               // destroys Res(3)

    auto e = make(4);
    Res* raw = e.release();                  // gives up ownership, deletes nothing
    std::printf("after release: e is %s, raw->id=%d\n", e ? "set" : "null", raw->id);
    delete raw;                              // now it is our job
    std::puts("end of main");
}
