// cpp09: handing out a shared_ptr to `this`.
// Default: shared_ptr<Session>(this) makes a second control block -> double delete.
// -DFIXED: enable_shared_from_this finds the existing control block.
#include <cstdio>
#include <memory>
#include <vector>

#ifdef FIXED
struct Session : std::enable_shared_from_this<Session> {
    std::shared_ptr<Session> self() { return shared_from_this(); }
#else
struct Session {
    std::shared_ptr<Session> self() { return std::shared_ptr<Session>(this); }
#endif
    ~Session() { std::printf("~Session\n"); }
};

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0);   // print before ASan aborts
    std::vector<std::shared_ptr<Session>> pending;
    auto s = std::make_shared<Session>();
    pending.push_back(s->self());
    std::printf("s.use_count %ld, pending[0].use_count %ld\n", s.use_count(), pending[0].use_count());
}
