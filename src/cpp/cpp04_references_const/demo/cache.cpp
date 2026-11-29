#include <cstdio>
#include <mutex>
#include <string>

class Doc {
    std::string text_;
    mutable std::mutex m_;           // locking does not change the value
    mutable bool cached_ = false;    // cache: invisible to callers
    mutable std::size_t words_ = 0;
public:
    explicit Doc(std::string t) : text_(std::move(t)) {}
    std::size_t words() const {
        std::lock_guard<std::mutex> lock(m_);
        if (!cached_) {
            std::puts("counting...");
            words_ = 1;
            for (char c : text_) words_ += (c == ' ');
            cached_ = true;
        }
        return words_;
    }
};

int main() {
    const Doc d("const is a promise to the caller");
    std::printf("%zu words\n", d.words());
    std::printf("%zu words\n", d.words());
}
