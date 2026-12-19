// peek.cpp: an app that tries to use the library's private header.
// It links fdsum like app does, but lib/src is PRIVATE to fdsum, so this fails.
#include <cstdio>
#include "detail.h"

int main() { std::printf("%u\n", fdsum::detail::MOD_ADLER); }
