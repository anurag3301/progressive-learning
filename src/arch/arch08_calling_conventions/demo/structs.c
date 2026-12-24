/* How structs come back: in registers up to 16 bytes, through memory above that. */
struct pair { long x, y; };        /* 16 bytes */
struct big  { long v[4]; };        /* 32 bytes */

struct pair make_pair(long a, long b) {
    return (struct pair){a, b};
}

struct big make_big(long a) {
    return (struct big){{a, a, a, a}};
}
