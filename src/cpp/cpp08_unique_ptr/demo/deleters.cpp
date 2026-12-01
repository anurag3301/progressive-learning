// Three kinds of deleter, and when each one runs.
#include <cstdio>
#include <memory>

void fn_deleter(int* p) { std::printf("  function deleter(%d)\n", *p); delete p; }

struct Functor {
    const char* tag;
    void operator()(int* p) const { std::printf("  functor deleter [%s](%d)\n", tag, *p); delete p; }
};

int main() {
    {
        std::puts("function pointer:");
        std::unique_ptr<int, void (*)(int*)> p(new int(1), fn_deleter);   // pointer stored in the object
    }
    {
        std::puts("lambda:");
        auto del = [](int* p) { std::printf("  lambda deleter(%d)\n", *p); delete p; };
        std::unique_ptr<int, decltype(del)> p(new int(2), del);
    }
    {
        std::puts("stateful functor:");
        std::unique_ptr<int, Functor> p(new int(3), Functor{"from main"});
        std::printf("  get_deleter().tag = %s\n", p.get_deleter().tag);
    }
    {
        std::puts("empty unique_ptr, deleter not called:");
        std::unique_ptr<int, Functor> p(nullptr, Functor{"never"});
    }
    {
        std::puts("reset(new) calls the deleter on the old pointer:");
        std::unique_ptr<int, Functor> p(new int(4), Functor{"A"});
        p.reset(new int(5));
        std::puts("  reset returned");
    }
    std::puts("done");
}
