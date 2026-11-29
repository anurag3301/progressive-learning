// What is left in standard objects after a move (libstdc++, GCC 13).
#include <cstdio>
#include <memory>
#include <string>
#include <utility>
#include <vector>

int main() {
    std::string shortS = "hi";                                  // fits in the SSO buffer
    std::string longS = "this string is too long for SSO";      // heap allocated
    std::string t1 = std::move(shortS);
    std::string t2 = std::move(longS);
    std::printf("short after move: size=%zu \"%s\"\n", shortS.size(), shortS.c_str());
    std::printf("long  after move: size=%zu \"%s\"\n", longS.size(), longS.c_str());

    std::vector<int> v{1, 2, 3};
    std::vector<int> w = std::move(v);
    std::printf("vector after move: size=%zu\n", v.size());

    auto p = std::make_unique<int>(42);
    auto q = std::move(p);
    std::printf("unique_ptr after move: %s\n", p ? "non-null" : "null");

    int i = 7;
    int j = std::move(i);                                       // an int just copies
    std::printf("int after move: i=%d j=%d\n", i, j);

    // a moved-from object is valid: we may assign to it and use it again
    longS = "reused";
    std::printf("reassigned: \"%s\"\n", longS.c_str());
}
