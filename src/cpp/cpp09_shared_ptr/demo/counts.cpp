// cpp09: shared ownership step by step. Copies add an owner, moves do not,
// and the object dies with the last owner.
#include <cstdio>
#include <memory>

struct Widget {
    int id;
    explicit Widget(int i) : id(i) { std::printf("  Widget(%d) constructed\n", id); }
    ~Widget() { std::printf("  Widget(%d) destroyed\n", id); }
};

int main() {
    std::printf("sizeof unique_ptr %zu, shared_ptr %zu, weak_ptr %zu\n",
                sizeof(std::unique_ptr<Widget>), sizeof(std::shared_ptr<Widget>),
                sizeof(std::weak_ptr<Widget>));

    auto a = std::make_shared<Widget>(1);
    std::printf("a            : use_count %ld\n", a.use_count());
    {
        auto b = a;                       // copy: one more owner
        std::printf("b = a        : use_count %ld\n", a.use_count());
        auto c = std::move(b);            // move: same owners, b is now empty
        std::printf("c = move(b)  : use_count %ld, b is %s\n", a.use_count(), b ? "set" : "null");
    }                                     // c destroyed here
    std::printf("after scope  : use_count %ld\n", a.use_count());
    std::weak_ptr<Widget> w = a;          // an observer: not an owner
    std::printf("weak w = a   : use_count %ld, expired %d\n", a.use_count(), w.expired());
    a.reset();                            // last owner gone
    std::printf("a.reset()    : expired %d, lock() is %s\n", w.expired(), w.lock() ? "set" : "null");
}
