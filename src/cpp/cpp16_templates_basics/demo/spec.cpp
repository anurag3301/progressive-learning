// cpp16: primary template, full specialization, partial specialization.
#include <cstdio>

template <typename T>
struct Describe {                          // primary template
    static const char* what() { return "some type"; }
};

template <>
struct Describe<bool> {                    // full (explicit) specialization
    static const char* what() { return "bool, specialized"; }
};

template <typename T>
struct Describe<T*> {                      // partial specialization: any pointer
    static const char* what() { return "a pointer"; }
};

template <typename T>
const char* kind(T) { return "generic"; }

template <>
const char* kind<double>(double) { return "double, specialized"; }

const char* kind(int) { return "plain overload for int"; }   // not a template

int main() {
    std::printf("Describe<int>:    %s\n", Describe<int>::what());
    std::printf("Describe<bool>:   %s\n", Describe<bool>::what());
    std::printf("Describe<char*>:  %s\n", Describe<char*>::what());
    std::printf("Describe<int**>:  %s\n", Describe<int**>::what());
    std::printf("kind('x'):  %s\n", kind('x'));
    std::printf("kind(2.0):  %s\n", kind(2.0));
    std::printf("kind(7):    %s\n", kind(7));
}
