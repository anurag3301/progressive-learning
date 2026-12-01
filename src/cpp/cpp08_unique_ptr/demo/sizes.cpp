// sizeof tricks: what the deleter costs. libstdc++ 13, x86-64.
#include <cstdio>
#include <functional>
#include <memory>
#include <tuple>
#include <utility>

struct Empty { void operator()(int* p) const noexcept { delete p; } };
struct FinalEmpty final { void operator()(int* p) const noexcept { delete p; } };
struct WithState { int flags; void operator()(int* p) const noexcept { delete p; } };

void free_fn(int* p) { delete p; }

struct PairEmpty { int* p; Empty e; };                       // empty member takes a byte, then padding
struct NoUniq { int* p; [[no_unique_address]] Empty e; };    // the attribute libstdc++ uses

#define SZ(...) std::printf("%-46s %2zu\n", #__VA_ARGS__, sizeof(__VA_ARGS__))

int main() {
    auto stateless = [](int* p) { delete p; };
    long a = 1, b = 2;
    auto cap1 = [a](int* p) { (void)a; delete p; };
    auto cap2 = [a, b](int* p) { (void)a; (void)b; delete p; };

    SZ(int*);
    SZ(Empty);
    SZ(std::unique_ptr<int>);
    SZ(std::unique_ptr<int, Empty>);
    SZ(std::unique_ptr<int, decltype(stateless)>);
    SZ(std::unique_ptr<int, WithState>);
    SZ(std::unique_ptr<int, void (*)(int*)>);
    SZ(std::unique_ptr<int, decltype(cap1)>);
    SZ(std::unique_ptr<int, decltype(cap2)>);
    SZ(std::unique_ptr<int, std::function<void(int*)>>);
    SZ(std::unique_ptr<int, FinalEmpty>);
    SZ(std::unique_ptr<int[]>);
    SZ(std::pair<int*, Empty>);
    SZ(std::tuple<int*, Empty>);
    SZ(PairEmpty);
    SZ(NoUniq);
    SZ(std::shared_ptr<int>);
    (void)free_fn;
}
