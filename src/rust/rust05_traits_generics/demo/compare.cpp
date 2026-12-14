// compare.cpp: the C++ way to get both dispatch styles: a concept and a virtual base.
#include <concepts>
#include <cstdio>
#include <memory>
#include <vector>

// static: a concept checks the shape of T, the template is instantiated per type
template <typename T>
concept Shape = requires(const T& s) {
    { s.area() } -> std::convertible_to<double>;
};

struct Circle {
    double r;
    double area() const { return 3.14159 * r * r; }
};

template <Shape T>
double describe(const T& s) { return s.area(); }

// dynamic: a separate base class, and every type must inherit from it
struct ShapeBase {
    virtual ~ShapeBase() = default;
    virtual double area() const = 0;
};

struct VCircle : ShapeBase {
    double r;
    explicit VCircle(double r) : r(r) {}
    double area() const override { return 3.14159 * r * r; }
};

int main() {
    std::printf("%.3f\n", describe(Circle{1.0}));
    std::vector<std::unique_ptr<ShapeBase>> all;
    all.push_back(std::make_unique<VCircle>(2.0));
    std::printf("%.3f\n", all[0]->area());
    std::printf("sizeof(Circle)=%zu sizeof(VCircle)=%zu\n", sizeof(Circle), sizeof(VCircle));
}
