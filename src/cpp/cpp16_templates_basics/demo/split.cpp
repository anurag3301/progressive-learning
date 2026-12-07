#include "split.h"

template <typename T>
T twice(T x) {
    return x + x;
}

#ifdef EXPLICIT
template int twice<int>(int);      // explicit instantiation definition
#endif
