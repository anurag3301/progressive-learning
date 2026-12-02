// cpp12: virtual calls during construction and destruction use the class
// being constructed, because each constructor stores its own vptr.
#include <cstdio>

struct Base {
    Base() {
        std::printf("Base():     who() = %s\n", who());
#ifdef PURE
        helper();                            // hides the pure call from the compiler
#endif
    }
    virtual ~Base() { std::printf("~Base():    who() = %s\n", who()); }
    virtual const char* who() const { return "Base"; }
#ifdef PURE
    void helper() const { std::printf("calling area()...\n"); area(); }
    virtual double area() const = 0;
#endif
};

struct Derived : Base {
    Derived()  { std::printf("Derived():  who() = %s\n", who()); }
    ~Derived() { std::printf("~Derived(): who() = %s\n", who()); }
    const char* who() const override { return "Derived"; }
#ifdef PURE
    double area() const override { return 1; }
#endif
};

int main() {
    Derived d;
    std::printf("main:       who() = %s\n", static_cast<Base&>(d).who());
}
