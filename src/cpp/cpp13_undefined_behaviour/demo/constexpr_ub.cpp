// Constant evaluation is not allowed to contain UB: the compiler must reject it.
#include <climits>

constexpr int next(int x) { return x + 1; }

static_assert(next(41) == 42);        // fine
static_assert(next(INT_MAX) > 0);     // overflow: compile error, not a silent wrap

int main() {}
