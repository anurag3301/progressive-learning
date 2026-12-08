// deduce.cpp: what T and the parameter type become, for four parameter forms.
#include <cstdio>
#include <string_view>
#include "type_name.h"

#define SHOW(form) std::printf("  %-12s T = %-22.*s param = %.*s\n", form, \
    (int)type_name<T>().size(), type_name<T>().data(),                     \
    (int)type_name<decltype(param)>().size(), type_name<decltype(param)>().data())

template <typename T> void by_value(T param)       { SHOW("f(T)"); }
template <typename T> void by_ref(T& param)        { SHOW("f(T&)"); }
template <typename T> void by_cref(const T& param) { SHOW("f(const T&)"); }
template <typename T> void by_fwd(T&& param)       { SHOW("f(T&&)"); }

void func(int, double) {}

#define ALL(arg, label)                     \
    std::printf("%s\n", label);             \
    by_value(arg); by_ref(arg); by_cref(arg); by_fwd(arg);

int main() {
    int x = 27;
    const int cx = x;
    const int& rx = x;
    const char name[] = "J. P. Briggs";
    ALL(x, "int x");
    ALL(cx, "const int cx");
    ALL(rx, "const int& rx");
    std::printf("27 (a prvalue; f(T&) cannot take it)\n");
    by_value(27); by_cref(27); by_fwd(27);
    ALL(name, "const char name[13]");
    ALL(func, "void func(int, double)");
}
