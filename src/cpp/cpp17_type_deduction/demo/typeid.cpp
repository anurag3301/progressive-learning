// typeid.cpp: typeid(...).name() is not a type-deduction tool.
#include <cstdio>
#include <typeinfo>
#include "type_name.h"

template <typename T> void f(const T& param) {
    std::printf("typeid: T = %-4s param = %-4s   ", typeid(T).name(), typeid(param).name());
    std::printf("compiler: T = %.*s, param = %.*s\n",
                (int)type_name<T>().size(), type_name<T>().data(),
                (int)type_name<decltype(param)>().size(), type_name<decltype(param)>().data());
}

int main() {
    const int* p = nullptr;
    f(p);
    f(42);
}
