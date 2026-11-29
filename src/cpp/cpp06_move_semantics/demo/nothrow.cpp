// The rule of zero gives a noexcept move constructor when every member has one.
#include <memory>
#include <string>
#include <type_traits>
#include <vector>

class Buffer {
    std::string name_;
    std::vector<char> data_;
    std::unique_ptr<int> extra_;
    // no special members: rule of zero
};
static_assert(std::is_nothrow_move_constructible_v<Buffer>);

int main() {}
