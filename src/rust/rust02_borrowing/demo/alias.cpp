// rust02: the same function in C++. a and b may point at the same int,
// so the compiler must reload *a after the store through b.
int store_two(int& a, int& b) {
    a = 1;
    b = 2;
    return a;
}

// With the (non-standard) __restrict extension, the programmer promises no aliasing.
int store_two_restrict(int& __restrict a, int& __restrict b) {
    a = 1;
    b = 2;
    return a;
}
