// Prints the value category of an expression, using decltype((expr)).
#include <cstdio>
#include <utility>

template <class T> struct cat      { static constexpr const char* name = "prvalue"; };
template <class T> struct cat<T&>  { static constexpr const char* name = "lvalue"; };
template <class T> struct cat<T&&> { static constexpr const char* name = "xvalue"; };

#define SHOW(e) std::printf("%-24s %s\n", #e, cat<decltype((e))>::name)

struct S { int m; };
int  val()  { return 1; }
int& ref()  { static int g; return g; }
int&& rref() { static int g; return std::move(g); }

int main() {
    int x = 0;
    int a[3] = {};
    S s{};
    int&& r = 5;
    SHOW(x);
    SHOW(42);
    SHOW(x + 1);
    SHOW(++x);
    SHOW(x++);
    SHOW(a[0]);
    SHOW("hi");
    SHOW(val());
    SHOW(ref());
    SHOW(rref());
    SHOW(std::move(x));
    SHOW(static_cast<int&&>(x));
    SHOW(s.m);
    SHOW(S{}.m);
    SHOW(std::move(s).m);
    SHOW(r);
}
