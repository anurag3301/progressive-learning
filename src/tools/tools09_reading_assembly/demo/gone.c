/* What -O2 deletes: a loop whose result it can compute, and a wasted one. */
int triangle(void) {
    int s = 0;
    for (int i = 1; i <= 100; i++)
        s += i;
    return s;
}

int busy(int x) {
    for (int i = 0; i < 1000000; i++)
        ;                      /* a "delay loop" */
    return x;
}
