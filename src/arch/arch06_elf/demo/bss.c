// bss.c: a 16 MiB array of zeros. It lives in .bss: the file only records its size.
// (A global, not static: the compiler must keep it even though main barely uses it.)
char buf[16 << 20];

int main(void) {
    buf[0] = 1;
    return buf[0] - 1;
}
