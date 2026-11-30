// hijack.cpp: a forwarding constructor beats the copy constructor for a
// non-const lvalue. Expected to FAIL to compile; -DFIXED adds the constraint.
#include <string>
#include <type_traits>
#include <utility>

struct Person {
    std::string name;
    template <class S>
#ifdef FIXED
        requires (!std::is_same_v<std::remove_cvref_t<S>, Person>)
#endif
    explicit Person(S&& n) : name(std::forward<S>(n)) {}
    Person(const Person&) = default;
};

int main() {
    Person p("ada");
    const Person cp("grace");
    Person ok(cp);   // const lvalue: the copy constructor is an exact match
    Person bad(p);   // non-const lvalue: the template (S = Person&) is a better match
}
