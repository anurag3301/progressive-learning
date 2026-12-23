// main.cpp: a C++ program calling the Rust static library.
#include <cstdint>
#include <cstdio>
#include <cstring>

extern "C" {                     // what rslib.rs exports
uint32_t rs_adler32(const uint8_t* data, size_t len);
int rs_parse_port(const char* s);
}

int main() {
    const char* msg = "Wikipedia";
    auto* bytes = reinterpret_cast<const uint8_t*>(msg);
    std::printf("adler32(\"%s\") = 0x%08x\n", msg,
                rs_adler32(bytes, std::strlen(msg)));
    std::printf("parse_port(\"8080\")  = %d\n", rs_parse_port("8080"));
    std::printf("parse_port(\"99999\") = %d\n", rs_parse_port("99999"));
    std::printf("still running after the panic\n");
}
