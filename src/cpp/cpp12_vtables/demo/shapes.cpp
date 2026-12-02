// cpp12: dynamic dispatch on the running example, plus a peek at the vptr.
// Reading the vptr through a void** is NOT portable C++; it is only a look
// at what GCC does on x86-64 (Itanium C++ ABI).
#include <cstdio>
#include "shapes.h"

// the vtable symbols, named by their mangled names (_ZTV = "vtable for")
extern void* vtable_Circle[] asm("_ZTV6Circle");
extern void* vtable_Square[] asm("_ZTV6Square");

void describe(const Shape& s) {             // s.area() is a virtual call
    std::printf("%-6s id=%d area=%.2f\n", s.name(), s.id, s.area());
}

int main() {
    Circle c(1, 2.0);
    Square q(2, 3.0);
    const Shape* shapes[] = {&c, &q};
    for (const Shape* s : shapes) describe(*s);

    void** vp_c = *(void***)&c;             // first 8 bytes of the object
    void** vp_q = *(void***)&q;
    std::printf("vptr(c) = %p = vtable for Circle + %td\n", (void*)vp_c,
                (char*)vp_c - (char*)vtable_Circle);
    std::printf("vptr(q) = %p = vtable for Square + %td\n", (void*)vp_q,
                (char*)vp_q - (char*)vtable_Square);
    Circle c2(3, 1.0);
    std::printf("vptr(c2) == vptr(c): %s\n", *(void***)&c2 == vp_c ? "yes" : "no");
}
