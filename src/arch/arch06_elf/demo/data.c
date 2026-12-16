// data.c: the same 16 MiB array, but one byte is non-zero. Now it lives in .data,
// and every byte of it is stored in the file.
char buf[16 << 20] = {1};

int main(void) {
    buf[1] = 1;
    return buf[0] - 1;
}
