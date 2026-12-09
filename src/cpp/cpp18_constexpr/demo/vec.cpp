// cpp18 demo: C++20 allows new/delete (and std::vector) during constant evaluation,
// but the memory must be freed before the evaluation ends.
#include <vector>

constexpr int sum_squares(int n) {
    std::vector<int> v;                      // allocates at compile time
    for (int i = 1; i <= n; ++i) v.push_back(i * i);
    int s = 0;
    for (int x : v) s += x;
    return s;                                // v is freed here
}
static_assert(sum_squares(10) == 385);

#ifdef KEEP
constexpr std::vector<int> kept{1, 2, 3};    // the allocation would outlive it
#endif

int main() { return sum_squares(3); }
