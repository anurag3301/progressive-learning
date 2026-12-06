// The C-style way: a tag plus fields for every state. Nothing ties the fields to the tag.
#include <cstdint>
#include <cstdio>

enum class Kind { Idle, Connecting, Connected, Closed };

struct Conn {
    Kind kind;
    int attempt;             // meaningful only when Connecting
    std::uint32_t session;   // meaningful only when Connected
};

const char* name(Kind k) {
    switch (k) {
        case Kind::Idle: return "idle";
        case Kind::Connecting: return "connecting";
        case Kind::Connected: return "connected";
#ifndef MISSING
        case Kind::Closed: return "closed";
#endif
    }
    return "?";
}

int main() {
    Conn c{Kind::Idle, 0, 0};
    c.session = 7;           // a session id while idle: compiles fine
    std::printf("%s, session %u\n", name(c.kind), c.session);
}
