// emplace.cpp: push_back vs emplace_back.
#include <vector>
#include "tracer.h"

int main() {
    std::vector<Tracer> v;
    v.reserve(8);                                  // no reallocation noise
    std::puts("push_back(Tracer(\"a\")):");      v.push_back(Tracer("a"));
    std::puts("emplace_back(\"b\"):");           v.emplace_back("b");
    std::puts("Tracer c(\"c\"):");             Tracer c("c");
    std::puts("push_back(c):");                  v.push_back(c);
    std::puts("emplace_back(c):");               v.emplace_back(c);
    std::puts("emplace_back(std::move(c)):");    v.emplace_back(std::move(c));
    std::puts("push_back(\"e\"):");              v.push_back("e");
}
