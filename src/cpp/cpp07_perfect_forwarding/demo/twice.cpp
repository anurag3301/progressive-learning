// twice.cpp: forwarding the same argument twice moves from it twice.
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

std::vector<std::string> names, audit;

template <class S>
void record(S&& s) {
    names.push_back(std::forward<S>(s));   // may move from s
    audit.push_back(std::forward<S>(s));   // bug: s may be moved-from now
}

int main() {
    std::string n = "a name long enough for the heap";
    record(n);                             // lvalue: both copy, fine
    record(std::string("another long name, on the heap"));
    for (std::size_t i = 0; i < 2; ++i)
        std::printf("names[%zu] = \"%s\"   audit[%zu] = \"%s\"\n",
                    i, names[i].c_str(), i, audit[i].c_str());
}
