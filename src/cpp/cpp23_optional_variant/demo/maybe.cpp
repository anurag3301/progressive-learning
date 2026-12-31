// cpp23: optional is a value, or nothing. No magic number needed.
#include <iostream>
#include <map>
#include <optional>
#include <string>

using Settings = std::map<std::string, int>;

std::optional<int> find_volume(const Settings& s) {
    auto it = s.find("volume");
    if (it == s.end())
        return std::nullopt;            // nothing
    return it->second;                  // a value
}

void show(const Settings& s) {
    auto v = find_volume(s);
    if (v)
        std::cout << "the volume is " << *v << '\n';
    else
        std::cout << "nobody set a volume\n";
}

int main() {
    show({{"volume", 0}});              // zero is a real answer
    show({});                           // and this is no answer
    std::cout << "with a default: " << find_volume({}).value_or(5) << '\n';
}
