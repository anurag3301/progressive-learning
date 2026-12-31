// cpp23: the whole connection. A state and an event go in, and a new state comes out.
#include "states.hpp"
#include <iostream>

struct Connect {};
struct Timeout {};
struct Ack { int session; };
struct Close {};
using Event = std::variant<Connect, Timeout, Ack, Close>;

State step(const State& s, const Event& e) {
    return std::visit(overloaded{
        [](const Idle&, const Connect&) -> State { return Connecting{1}; },
        [](const Connecting& c, const Timeout&) -> State {
            if (c.attempt < 3) return Connecting{c.attempt + 1};
            return Closed{};
        },
        [](const Connecting&, const Ack& a) -> State { return Connected{a.session}; },
        [](const auto&, const Close&) -> State { return Closed{}; },
        [&](const auto&, const auto&) -> State { return s; },     // anything else: stay
    }, s, e);
}

int main() {
    const Event events[] = {Connect{}, Timeout{}, Ack{7}, Close{}};
    State s = Idle{};
    std::cout << describe(s) << '\n';
    for (const Event& e : events) {
        s = step(s, e);
        std::cout << describe(s) << '\n';
    }
}
