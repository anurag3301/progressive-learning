// Wrapping a C resource: FILE* owned by a unique_ptr with a custom deleter.
#include <cstdio>
#include <memory>
#include <utility>

struct FileCloser {
    void operator()(std::FILE* f) const noexcept {
        std::puts("  FileCloser: fclose");
        std::fclose(f);
    }
};
using File = std::unique_ptr<std::FILE, FileCloser>;

File open_file(const char* path, const char* mode) {
    return File(std::fopen(path, mode));         // null on failure: the deleter is skipped
}

long count_bytes(std::FILE* f) {                 // borrows the raw handle
    long n = 0;
    while (std::fgetc(f) != EOF) ++n;
    return n;
}

int main() {
    File f = open_file("/etc/hostname", "r");
    if (!f) { std::puts("open failed"); return 1; }
    std::printf("bytes in /etc/hostname: %ld\n", count_bytes(f.get()));

    File g = std::move(f);                       // the handle moves, nothing is closed
    std::printf("f is %s, g is %s\n", f ? "open" : "empty", g ? "open" : "empty");

    File missing = open_file("/no/such/file", "r");
    std::printf("missing is %s\n", missing ? "open" : "empty");   // dtor does not call fclose(nullptr)

    std::puts("leaving main:");
}
