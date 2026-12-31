// cpp23: the connection from rust03. Each state is a small struct with only its own data.
#pragma once
#include <string>
#include <variant>

struct Idle {};
struct Connecting { int attempt; };
struct Connected { int session; };
struct Closed {};

#ifndef DRAINING
using State = std::variant<Idle, Connecting, Connected, Closed>;
#else                                   // half a year later: one more state
struct Draining { int pending; };
using State = std::variant<Idle, Connecting, Connected, Draining, Closed>;
#endif

// several lambdas, glued together into one visitor
template <class... Fs>
struct overloaded : Fs... { using Fs::operator()...; };

inline std::string describe(const State& s) {
    return std::visit(overloaded{
        [](const Idle&)         { return std::string("idle"); },
        [](const Connecting& c) { return "connecting, attempt " + std::to_string(c.attempt); },
        [](const Connected& c)  { return "connected, session " + std::to_string(c.session); },
        [](const Closed&)       { return std::string("closed"); },
    }, s);
}
