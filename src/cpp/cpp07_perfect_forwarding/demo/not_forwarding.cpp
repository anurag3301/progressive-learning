// not_forwarding.cpp: T&& is a forwarding reference only when T is deduced
// for this very call. Expected to FAIL to compile.
#include <string>
#include <utility>

template <class T>
struct Box {
    T value;
    void set(T&& x) { value = std::move(x); }   // T is fixed by Box<T>: plain rvalue ref
};

int main() {
    Box<std::string> b;
    std::string s = "hello";
    b.set(std::string("temp"));   // OK: rvalue
    b.set(s);                     // error: s is an lvalue
}
