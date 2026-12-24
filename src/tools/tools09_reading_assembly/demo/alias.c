/* Why does the compiler load *step twice? Because x might point at it. */
void bump(int *x, int *y, const int *step) {
    *x += *step;
    *y += *step;
}

/* restrict: a promise that these pointers do not overlap */
void bump_r(int *restrict x, int *restrict y, const int *restrict step) {
    *x += *step;
    *y += *step;
}
