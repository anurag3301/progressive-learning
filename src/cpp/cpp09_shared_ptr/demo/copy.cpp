// cpp09: the code GCC generates for one shared_ptr copy.
#include <memory>

std::shared_ptr<int> copy(const std::shared_ptr<int>& p) {
    return p;
}
