#include <string>
std::string make() { return "temporary"; }

int main() {
    int a = 1;
    int& r1 = a;              // ok: lvalue
    int& r2 = 42;             // error: 42 is not an lvalue
    int& r3 = a + 1;          // error: a + 1 is a temporary
    const int& r4 = a + 1;    // ok: const& binds a temporary
    std::string& s1 = make(); // error
    (void)r1; (void)r2; (void)r3; (void)r4; (void)s1;
}
