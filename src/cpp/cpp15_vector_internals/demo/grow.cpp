// cpp15: watch a vector grow. Prints a line whenever push_back reallocated.
#include <cstdio>
#include <cstdlib>
#include <vector>

static void grow(std::size_t n, bool verbose) {
    std::vector<int> v;
    std::size_t reallocs = 0, relocated = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const int* old = v.data();
        std::size_t cap = v.capacity(), size = v.size();
        v.push_back(int(i));
        if (v.capacity() != cap) {
            ++reallocs;
            relocated += size;                 // every old element went to the new buffer
            if (verbose)
                std::printf("push %3zu: capacity %3zu -> %3zu, data %14p -> %p\n",
                            i + 1, cap, v.capacity(), (const void*)old, (const void*)v.data());
        }
    }
    std::printf("%zu push_backs: %zu reallocations, %zu elements relocated (%.2f per push)\n",
                n, reallocs, relocated, double(relocated) / double(n));
}

int main(int argc, char** argv) {
    if (argc > 1) {
        grow(std::strtoul(argv[1], nullptr, 10), false);
        return 0;
    }
    grow(100, true);
}
