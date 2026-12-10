// cpp19: the classic. std::sort needs random-access iterators; a list has
// bidirectional ones. -DWHICH=1: std::sort (unconstrained), 2: std::ranges::sort.
#include <algorithm>
#include <list>

int main() {
    std::list<int> l{3, 1, 2};
#if WHICH == 1
    std::sort(l.begin(), l.end());
#else
    std::ranges::sort(l);
#endif
}
