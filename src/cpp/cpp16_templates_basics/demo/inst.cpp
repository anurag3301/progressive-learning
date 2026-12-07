// cpp16: a function template and a class template, used with a few types.
// Built with -O0 so every instantiation stays visible as a symbol for nm.
#include <cstdio>
#include <string>

template <typename T>
T max_of(T a, T b) {
    return a < b ? b : a;
}

template <typename T>
struct Box {
    T value;
    T get() const { return value; }
    void set(T v) { value = v; }
    void twice() { value = value + value; }   // never called below
};

template <std::size_t N>
struct Buf {
    char data[N];
};

int main() {
    int i = max_of(3, 7);                     // T = int
    double d = max_of(2.5, 1.5);              // T = double
    std::string s = max_of(std::string("pear"), std::string("apple"));
    Box<int> bi{41};
    bi.set(bi.get() + 1);
    Box<std::string> bs{"box"};
    std::printf("%d %.1f %s %d %s\n", i, d, s.c_str(), bi.get(), bs.get().c_str());
    std::printf("sizeof(Buf<16>) = %zu, sizeof(Buf<100>) = %zu\n", sizeof(Buf<16>), sizeof(Buf<100>));
}
