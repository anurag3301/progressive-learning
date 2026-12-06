// The same protocol state machine with std::variant and std::visit (C++20).
#include <cstdint>
#include <cstdio>
#include <string>
#include <variant>

struct Idle {};
struct Connecting { int attempt; };
struct Connected { std::uint32_t session; };
struct Closed {};
using State = std::variant<Idle, Connecting, Connected, Closed>;

struct Connect {};
struct Timeout {};
struct Ack { std::uint32_t session; };
struct Data { std::size_t n; };
struct Close {};
using Event = std::variant<Connect, Timeout, Ack, Data, Close>;

// the "overload pattern": one callable made of several lambdas
template <class... Ts> struct overloaded : Ts... { using Ts::operator()...; };

constexpr int max_attempts = 3;

std::string describe(const State& s) {
    return std::visit(overloaded{
        [](const Idle&) { return std::string("idle"); },
        [](const Connecting& c) { return "connecting (attempt " + std::to_string(c.attempt) + ")"; },
        [](const Connected& c) { return "connected (session " + std::to_string(c.session) + ")"; },
#ifndef MISSING
        [](const Closed&) { return std::string("closed"); },
#endif
    }, s);
}

State step(const State& s, const Event& e) {
    return std::visit(overloaded{
        [](const Idle&, const Connect&) -> State { return Connecting{1}; },
        [](const Connecting& c, const Timeout&) -> State {
            if (c.attempt < max_attempts) return Connecting{c.attempt + 1};
            return Closed{};
        },
        [](const Connecting&, const Ack& a) -> State { return Connected{a.session}; },
        [&](const Connected& c, const Data& d) -> State {
            std::printf("    session %u: %zu bytes\n", c.session, d.n);
            return s;
        },
        [](const auto&, const Close&) -> State { return Closed{}; },
        [&](const auto&, const auto&) -> State {
            std::printf("    ignored event %zu in %s\n", e.index(), describe(s).c_str());
            return s;
        },
    }, s, e);
}

int main() {
    const Event events[] = {Connect{}, Timeout{}, Ack{7}, Data{512}, Connect{}, Close{}, Data{1}};
    State s = Idle{};
    std::printf("start: %s\n", describe(s).c_str());
    for (const Event& e : events) {
        s = step(s, e);
        std::printf("event %zu -> %s\n", e.index(), describe(s).c_str());
    }
    std::printf("sizeof(State) = %zu, sizeof(Event) = %zu\n", sizeof(State), sizeof(Event));
}
