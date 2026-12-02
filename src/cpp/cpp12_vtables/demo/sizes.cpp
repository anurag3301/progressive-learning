// sizeof with and without virtual functions (x86-64, Itanium C++ ABI)
#include <cstdio>
#include "shapes.h"

struct Plain   { int id; double area() const { return 0; } };
struct Virt1   { int id; virtual double area() const { return 0; } };
struct Virt5   {
    int id;
    virtual void a() {} virtual void b() {} virtual void c() {}
    virtual void d() {} virtual void e() {}
};

#define SHOW(T) std::printf("%-8s %2zu\n", #T, sizeof(T))

int main() {
    SHOW(Plain);
    SHOW(Virt1);
    SHOW(Virt5);
    SHOW(Shape);
    SHOW(Circle);
    SHOW(Square);
    Circle c(1, 2.0);
    std::printf("offset of id in Circle: %td\n", (char*)&c.id - (char*)&c);
    std::printf("offset of r  in Circle: %td\n", (char*)&c.r - (char*)&c);
}
