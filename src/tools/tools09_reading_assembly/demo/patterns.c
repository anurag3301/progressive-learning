/* Code shapes worth recognising at a glance (compiled with -O2). */
struct item { int id; char tag; double price; };      /* 16 bytes */

double   price_of(const struct item *p, long i) { return p[i].price; }
int      from_signed(const signed char *s)      { return s[1]; }
int      from_unsigned(const unsigned char *u)  { return u[1]; }
int      is_zero(int x)                         { return x == 0; }
unsigned div10(unsigned x)                      { return x / 10; }

int next(int x);
int tail(int x) { return next(x + 1); }
