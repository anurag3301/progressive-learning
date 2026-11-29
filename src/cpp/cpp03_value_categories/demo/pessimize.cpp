// A common mistake: std::move on a returned local.
#include <string>
#include <utility>

std::string build() {
    std::string s = "a fairly long string, no small-string buffer";
    return std::move(s);
}

int main() { return build().size() > 0 ? 0 : 1; }
