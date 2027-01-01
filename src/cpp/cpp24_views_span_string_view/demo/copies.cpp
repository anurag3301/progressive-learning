// cpp24: count how often we ask for memory, just to look at some text.
#include <cstdio>
#include <cstdlib>
#include <new>
#include <string>
#include <string_view>

static int allocations = 0;
void* operator new(std::size_t n) {
    ++allocations;
    if (void* p = std::malloc(n)) return p;
    throw std::bad_alloc{};
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

bool is_error_s(const std::string& line)  { return line.find("error") == 0; }
bool is_error_v(std::string_view line)    { return line.find("error") == 0; }

int main() {
    const char* line = "error: the disk is full, please delete something";
    int hits = 0;

    allocations = 0;
    for (int i = 0; i < 1000; ++i) hits += is_error_s(line);
    std::printf("const string&  %4d allocations\n", allocations);

    allocations = 0;
    for (int i = 0; i < 1000; ++i) hits += is_error_v(line);
    std::printf("string_view    %4d allocations\n", allocations);

    return hits == 2000 ? 0 : 1;
}
