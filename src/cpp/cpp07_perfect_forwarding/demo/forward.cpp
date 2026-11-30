// forward.cpp: a wrapper that passes its argument on, three ways.
#include "tracer.h"

void take(Tracer t) { (void)t; }    // by value: we see a copy or a move

template <class T>
void no_forward(T&& x) { take(x); }                     // x is an lvalue: always copies

template <class T>
void with_forward(T&& x) { take(std::forward<T>(x)); }  // keeps the caller's category

template <class T>
void always_move(T&& x) { take(std::move(x)); }         // steals even from lvalues

int main() {
    Tracer a("a");
    std::puts("no_forward(a):");               no_forward(a);
    std::puts("no_forward(Tracer(\"t1\")):");   no_forward(Tracer("t1"));
    std::puts("with_forward(a):");             with_forward(a);
    std::puts("with_forward(Tracer(\"t2\")):"); with_forward(Tracer("t2"));
    std::puts("always_move(a):");              always_move(a);
    std::printf("a.name is now \"%s\"\n", a.name.c_str());
}
