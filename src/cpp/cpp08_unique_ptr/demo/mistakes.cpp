// Classic unique_ptr mistakes; each one is switched on by a -D flag.
#include <cstdio>
#include <memory>

#if defined(DOUBLE)
int main() {
    int* raw = new int(1);
    std::unique_ptr<int> a(raw);
    std::unique_ptr<int> b(raw);        // second owner of the same object
    std::puts("two owners built");
}                                       // both destructors delete raw
#elif defined(MISMATCH)
int main() {
    std::unique_ptr<int> p(new int[3]); // wrong form: delete, not delete[]
    std::puts("array owned by the single-object form");
}
#elif defined(GETDELETE)
int main() {
    auto p = std::make_unique<int>(5);
    delete p.get();                     // get() does not give up ownership
    std::puts("deleted through get()");
}
#elif defined(EXPLICIT)
int main() {
    std::unique_ptr<int> p = new int(2);    // the constructor from a raw pointer is explicit
}
#elif defined(INCOMPLETE)
struct Impl;                            // declared, never defined here
struct Widget {
    std::unique_ptr<Impl> impl;
};
int main() {
    Widget w;                           // implicit ~Widget needs ~unique_ptr<Impl>
}
#endif
