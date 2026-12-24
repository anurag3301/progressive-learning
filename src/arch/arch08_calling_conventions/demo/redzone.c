/* leaf() calls nobody, so it may use the 128 bytes below rsp without moving rsp. */
long leaf(long a, long b) {
    volatile long x = a;       /* volatile: force real stack slots */
    volatile long y = b;
    return x * y;
}
