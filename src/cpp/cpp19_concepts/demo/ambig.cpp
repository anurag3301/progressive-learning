// cpp19: the subsumption trap. The same condition written twice as a plain
// expression is two different atomic constraints, so neither overload is more
// constrained, and the call is ambiguous.
#include <ranges>
#include <string>

template <class R>
    requires (sizeof(std::ranges::range_value_t<R>) == 1)
int f(const R&) { return 1; }

template <class R>
    requires (sizeof(std::ranges::range_value_t<R>) == 1) && std::ranges::contiguous_range<R>
int f(const R&) { return 2; }

int main() { return f(std::string("x")); }
