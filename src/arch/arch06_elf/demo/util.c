// util.c: the second translation unit.
int calls;                        // zero-initialized -> .bss

int add(int a, int b) {
    calls++;
    return a + b;
}
