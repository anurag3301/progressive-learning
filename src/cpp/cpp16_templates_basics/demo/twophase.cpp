// cpp16: two-phase lookup. Each CASE is a separate error; none of these
// templates is ever instantiated, yet cases 1 and 3 are rejected anyway.
#include <vector>

#if CASE == 1
template <typename T>
void f(T x) {
    helper();                  // non-dependent: looked up now, at the definition
    use(x);                    // dependent: looked up later, at instantiation
}
#endif

#if CASE == 2
template <typename T>
struct Base { void g() {} };

template <typename T>
struct Derived : Base<T> {
    void h() { g(); }          // g lives in a dependent base: not found
};

int main() { Derived<int>().h(); }
#endif

#if CASE == 3
template <typename C>
void first(const C& c) {
    C::const_iterator it = c.begin();   // is C::const_iterator a type?
    (void)it;
}
#endif

#if CASE == 4               // the fixes
template <typename T>
struct Base { void g() {} };

template <typename T>
struct Derived : Base<T> {
    void h() { this->g(); }    // this-> makes the name dependent
};

template <typename C>
void first(const C& c) {
    typename C::const_iterator it = c.begin();
    (void)it;
}

int main() {
    Derived<int>().h();
    first(std::vector<int>{1, 2});
}
#endif

#if CASE != 2 && CASE != 4
int main() {}
#endif
