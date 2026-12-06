// Placement new: construct an object in memory you already have.
#include <cstddef>
#include <cstdio>
#include <memory>
#include <new>
#include <string>
#include <vector>

struct Point {
    double x, y;
    Point(double a, double b) : x(a), y(b) { std::printf("  Point(%g, %g)\n", x, y); }
    ~Point() { std::puts("  ~Point()"); }
};

int main() {
    alignas(Point) std::byte buf[sizeof(Point)];       // raw storage, no object yet

    Point* p = new (buf) Point(1.5, 2.5);              // construct in place: no allocation
    std::printf("buf=%p p=%p same=%d\n", static_cast<void*>(buf), static_cast<void*>(p),
                static_cast<void*>(buf) == static_cast<void*>(p));
    p->~Point();                                       // destroy by hand, never delete

    Point* q = std::construct_at(reinterpret_cast<Point*>(buf), 3.0, 4.0);   // C++20 spelling
    std::destroy_at(q);

    // the same idea is how std::vector builds elements in its spare capacity
    std::vector<std::string> v;
    v.reserve(4);
    std::printf("size=%zu capacity=%zu\n", v.size(), v.capacity());
}
