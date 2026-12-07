// cpp15: what a std::vector object is. Peeking at the three pointers is a
// libstdc++ implementation detail, shown only to learn; never do this in real code.
#include <cstdio>
#include <cstring>
#include <vector>

int main() {
    std::vector<int> v;
    std::printf("sizeof(std::vector<int>)    = %zu\n", sizeof v);
    std::printf("sizeof(std::vector<double>) = %zu\n", sizeof(std::vector<double>));
    std::printf("empty: size=%zu capacity=%zu data=%p\n", v.size(), v.capacity(), (void*)v.data());

    v = {10, 20, 30};
    v.reserve(8);
    void* p[3];
    std::memcpy(p, (void*)&v, sizeof p);   // the object's bytes: three pointers
    std::printf("size=%zu capacity=%zu data()=%p\n", v.size(), v.capacity(), (void*)v.data());
    std::printf("_M_start          = %p\n", p[0]);
    std::printf("_M_finish         = %p  (start + %td ints)\n", p[1], (int*)p[1] - (int*)p[0]);
    std::printf("_M_end_of_storage = %p  (start + %td ints)\n", p[2], (int*)p[2] - (int*)p[0]);
}
