int main() {
    int a = 1, b = 2;
    const int* p = &a;       // pointer to const int (same as int const*)
    int* const q = &a;       // const pointer to int
    p = &b;                  // ok: the pointer itself may change
    *p = 3;                  // error: the pointee is const through p
    *q = 3;                  // ok: the pointee is not const
    q = &b;                  // error: q itself is const
}
