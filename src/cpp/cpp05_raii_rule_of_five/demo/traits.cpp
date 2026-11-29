// What does the compiler give each type? Ask the type traits.
#include <cstdio>
#include <memory>
#include <string>
#include <type_traits>
#include <utility>

struct Plain   { std::string s; };                       // declares nothing
struct HasDtor { std::string s; ~HasDtor() {} };         // user-declared destructor
struct HasMove {                                         // user-declared move ctor
    std::string s;
    HasMove() = default;
    HasMove(HasMove&&) = default;
};
struct HasUnique { std::unique_ptr<int> p; };            // move-only member

template <class T>
void row(const char* name) {
    std::printf("%-9s  copy %d  move %d  nothrow-move %d  copy= %d  move= %d\n", name,
                std::is_copy_constructible_v<T>, std::is_move_constructible_v<T>,
                std::is_nothrow_move_constructible_v<T>,
                std::is_copy_assignable_v<T>, std::is_move_assignable_v<T>);
}

int main() {
    row<Plain>("Plain");
    row<HasDtor>("HasDtor");
    row<HasMove>("HasMove");
    row<HasUnique>("HasUnique");

    // Does "move" really move? Look at the source string afterwards.
    Plain p{"a string long enough to live on the heap"};
    Plain p2 = std::move(p);
    HasDtor d{"a string long enough to live on the heap"};
    HasDtor d2 = std::move(d);
    std::printf("Plain   after move: source size %zu\n", p.s.size());
    std::printf("HasDtor after move: source size %zu\n", d.s.size());

#ifdef TRY_COPY
    HasMove m1;
    HasMove m2 = m1;   // copy of a type that declared a move ctor
#endif
}
