#include <type_traits>

struct Counter {
    int n = 0;
    void bump() { ++n; }
    int get() const {
        static_assert(std::is_same_v<decltype(this), const Counter*>);
        return n;
    }
    void oops() const { ++n; }          // error: this is const Counter*
};

int main() {
    const Counter c;
    c.get();                            // ok
    c.bump();                           // error: bump is not const
}
