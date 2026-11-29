// A reference parameter and a pointer parameter compile to the same code.
void inc_ref(int& x) { ++x; }
void inc_ptr(int* x) { ++*x; }
