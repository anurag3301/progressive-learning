// cpp15: std::vector<bool> is a packed specialization, not a vector of bools.
#include <cstdio>
#include <type_traits>
#include <vector>

int main() {
    std::vector<bool> vb(1000);
    std::vector<char> vc(1000);
    std::printf("vector<bool>(1000): capacity=%zu, packed into %zu words of %zu bytes\n",
                vb.capacity(), (vb.capacity() + 63) / 64, sizeof(unsigned long));
    std::printf("vector<char>(1000): capacity=%zu bytes\n", vc.capacity());
    auto r = vb[3];                              // not a bool&: a proxy object
    std::printf("decltype(vb[3]) is bool&? %d   sizeof proxy = %zu\n",
                (int)std::is_same_v<decltype(vb[3]), bool&>, sizeof r);
    r = true;
    std::printf("after r = true: vb[3] = %d\n", (int)vb[3]);
    // bool* p = &vb[3];   // error: no conversion from proxy* to bool*
}
