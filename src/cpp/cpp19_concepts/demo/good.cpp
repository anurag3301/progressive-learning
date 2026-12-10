// cpp19: the constrained checksum on the types it should accept, and which
// types satisfy the concepts.
#include <array>
#include <cstdio>
#include <list>
#include <string>
#include <string_view>
#include <vector>

#include "checksum.hpp"

int main() {
    std::string s = "Wikipedia";
    std::vector<std::byte> v;
    for (char c : s) v.push_back(std::byte(c));
    std::array<std::uint8_t, 9> a{'W', 'i', 'k', 'i', 'p', 'e', 'd', 'i', 'a'};
    std::list<char> l(s.begin(), s.end());

    std::printf("string           %08x\n", checksum(s));
    std::printf("vector<byte>     %08x\n", checksum(v));
    std::printf("array<uint8_t>   %08x\n", checksum(a));
    std::printf("list<char>       %08x\n", checksum(l));
    std::printf("string_view      %08x\n", checksum(std::string_view("Wikipedia")));
    std::printf("\"Wikipedia\"      %08x   <- a char[10]: the '\\0' counts too\n", checksum("Wikipedia"));

    std::vector<int> wide{'W', 'i', 'k', 'i', 'p', 'e', 'd', 'i', 'a' + 256};
    std::printf("checksum_any(vector<int>) %08x   <- accepted, 'a'+256 silently truncated\n",
                checksum_any(wide));

    std::printf("ByteRange<std::string>          %d\n", ByteRange<std::string>);
    std::printf("ByteRange<std::vector<int>>     %d\n", ByteRange<std::vector<int>>);
    std::printf("ByteRange<std::list<char>>      %d\n", ByteRange<std::list<char>>);
    std::printf("ByteRange<int>                  %d\n", ByteRange<int>);
    std::printf("Byte<bool>                      %d\n", Byte<bool>);
}
