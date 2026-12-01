// cpp09: a reference cycle leaks. Build with -DWEAK to break it with weak_ptr.
#include <cstdio>
#include <memory>
#include <string>

struct Child;

struct Parent {
    std::string name;
    std::shared_ptr<Child> child;
    explicit Parent(std::string n) : name(std::move(n)) {}
    ~Parent() { std::printf("~Parent %s\n", name.c_str()); }
};

struct Child {
    std::string name;
#ifdef WEAK
    std::weak_ptr<Parent> parent;      // observes, does not own
#else
    std::shared_ptr<Parent> parent;    // owns its parent: a cycle
#endif
    explicit Child(std::string n) : name(std::move(n)) {}
    ~Child() { std::printf("~Child %s\n", name.c_str()); }
};

int main() {
    {
        auto p = std::make_shared<Parent>("p");
        auto c = std::make_shared<Child>("c");
        p->child = c;
        c->parent = p;
        std::printf("p.use_count %ld, c.use_count %ld\n", p.use_count(), c.use_count());
#ifdef WEAK
        if (auto pp = c->parent.lock())
            std::printf("child sees parent %s\n", pp->name.c_str());
#endif
    }
    std::printf("end of scope\n");
}
