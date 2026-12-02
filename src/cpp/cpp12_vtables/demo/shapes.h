// cpp12 running example: a tiny class hierarchy with virtual functions.
#pragma once

struct Shape {
    int id;
    explicit Shape(int i) : id(i) {}
    virtual ~Shape() = default;
    virtual double area() const = 0;                      // pure virtual
    virtual const char* name() const { return "shape"; }
};

struct Circle : Shape {
    double r;
    Circle(int i, double r) : Shape(i), r(r) {}
    double area() const override { return 3.14159 * r * r; }
    const char* name() const override { return "circle"; }
};

struct Square : Shape {
    double s;
    Square(int i, double s) : Shape(i), s(s) {}
    double area() const override { return s * s; }
    // name() is not overridden: Square uses Shape::name
};

struct Disk final : Shape {          // final: nothing can derive from Disk
    double r;
    Disk(int i, double r) : Shape(i), r(r) {}
    double area() const override { return 3.14159 * r * r; }
};
