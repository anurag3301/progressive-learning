#include <cstdio>
#include <fdsum/fdsum.h>

int main(int argc, char** argv) {
    const char* s = argc > 1 ? argv[1] : "Wikipedia";
    std::printf("adler32(\"%s\") = %08x\n", s, fdsum::adler32(s));
#ifdef FDSUM_TRACE
    std::puts("FDSUM_TRACE leaked into the app");
#endif
}
