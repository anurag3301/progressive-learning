// td.cpp: make the compiler print a deduced type, in an error message.
// TD is declared but never defined, so naming TD<X> as a variable type fails.
template <typename T> class TD;

int main() {
    const int cx = 42;
    const int& rx = cx;
    auto a = rx;          // ?
    auto& b = rx;         // ?
    auto&& c = cx;        // ?
    auto&& d = 42;        // ?
    TD<decltype(a)> ta;
    TD<decltype(b)> tb;
    TD<decltype(c)> tc;
    TD<decltype(d)> td;
}
