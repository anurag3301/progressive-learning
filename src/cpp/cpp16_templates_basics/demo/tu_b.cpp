#include <cstdio>
#include "maxof.h"

#ifdef EXTERN
extern template int max_of<int>(int, int);   // do not instantiate here
#endif

int from_a(int x);

int main() {
    std::printf("%d %d\n", from_a(3), max_of(20, 5));
}
