## What you need

A Linux shell with g++ (`optional`, `variant` and `visit` are **C++17**; the short `overloaded` helper needs **C++20**). These outputs are from **g++ 13.3** on Ubuntu 24.04.

- put every file from the next slides in one folder

---

## A value, or nothing

```cpp maybe.cpp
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
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra maybe.cpp -o maybe
./maybe
```

```output
the volume is 0
nobody set a volume
with a default: 5
```

- `std::nullopt` is the empty box
- a volume of 0 and no volume are two different answers
- `value_or(5)` gives you the value, or your default
- `*v` doesn't check: on an empty optional it's undefined behaviour. `.value()` checks and throws

---

## One of four states

This header is shared by the next programs. Every state brings only its own data.

```cpp states.hpp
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
```

- `visit` looks at what's inside and calls the matching lambda
- `overloaded` inherits from all the lambdas, so they become one object with several call operators
- before C++20, `overloaded` also needs a deduction guide: `template <class... Fs> overloaded(Fs...) -> overloaded<Fs...>;`

---

## Taking something out

```cpp look.cpp
// cpp23: one box, one of four things. Ask before you take something out.
#include "states.hpp"
#include <iostream>

int main() {
    State s = Idle{};
    std::cout << describe(s) << '\n';

    s = Connected{7};
    std::cout << describe(s) << '\n';

    if (auto* c = std::get_if<Connected>(&s))       // a pointer, or null
        std::cout << "the session is " << c->session << '\n';

    try {
        std::cout << std::get<Connecting>(s).attempt << '\n';   // a wrong guess
    } catch (const std::bad_variant_access& e) {
        std::cout << "stopped: " << e.what() << '\n';
    }
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra look.cpp -o look
./look
```

```output
idle
connected, session 7
the session is 7
stopped: std::get: wrong index for variant
```

- `std::get_if<T>(&s)` gives a pointer, or null if something else is inside
- `std::get<T>(s)` throws `std::bad_variant_access` on a wrong guess

---

## The whole connection

```cpp machine.cpp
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
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra machine.cpp -o machine
./machine
```

```output
idle
connecting, attempt 1
connecting, attempt 2
connected, session 7
closed
```

- `visit` can take two variants: here the state and the event
- `const auto&` means: any type
- the last lambda catches everything else. It's handy, but the compiler won't tell you about new states in `step` any more

---

## A new state, and a missing case

With `-DDRAINING`, the variant has a fifth state, but `describe` doesn't handle it.

```sh
g++ -std=c++20 -DDRAINING look.cpp -o look2 2>&1 | wc -l
g++ -std=c++20 -DDRAINING look.cpp -o look2 2>&1 | grep -o "const Draining&" | uniq -c
```

```output
47
```

```output
      5 const Draining&
```

- the program doesn't compile, and that's what we want
- the message is long: look for the name of your type
- to fix it, add `[](const Draining& d) { return "draining, " + std::to_string(d.pending) + " left"; },`

---

## What the boxes weigh

```cpp sizes.cpp
// cpp23: what the boxes weigh. Room for the biggest thing inside, plus a label.
#include "states.hpp"
#include <iostream>
#include <optional>

int main() {
    std::cout << "int                  " << sizeof(int) << '\n';
    std::cout << "optional<int>        " << sizeof(std::optional<int>) << '\n';
    std::cout << "State                " << sizeof(State) << '\n';
    std::cout << "string               " << sizeof(std::string) << '\n';
    std::cout << "variant<int, string> " << sizeof(std::variant<int, std::string>) << '\n';
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra sizes.cpp -o sizes
./sizes
```

```output
int                  4
optional<int>        8
State                8
string               32
variant<int, string> 40
```

- a variant has room for its biggest member, plus a label that says which one it is
- the label is small, but the size is rounded up so that the members stay aligned
- the value sits inside the box: optional and variant don't allocate memory for it. A `string` inside may still allocate its own

---

## Cheat sheet

- `std::optional<T>`: a `T`, or nothing
- `return std::nullopt;` for the empty box
- `if (v)` then `*v`, or `v.value_or(x)` for a default
- `std::variant<A, B, C>`: always one of them
- `s = B{...};` changes what's inside
- `std::get_if<B>(&s)` to ask, `std::get<B>(s)` if you're sure
- `std::visit(overloaded{...}, s)` with one lambda per type
- may be missing: optional. May fail with a reason: expected. A closed list of kinds: variant

Next: **cpp24_views_span_string_view**, types that only borrow their data
