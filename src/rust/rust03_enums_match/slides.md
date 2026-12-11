<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` and `g++` (C++20, for `std::variant`). These outputs are from **rustc 1.75** and **g++ 13.3** on Ubuntu 24.04. Every program is one file, built with `rustc` directly, no Cargo.

```sh
g++ --version | head -1
rustc --version
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

Some commands fail to compile **on purpose**: they switch on a `#[cfg(...)]` line with `--cfg`, or a `#ifndef` block with `-DMISSING`.

---

## The C-style way: a tag plus every field

```cpp tagged.cpp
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
```

```sh
g++ -std=c++20 -O2 -Wall tagged.cpp -o tagged && ./tagged
g++ -std=c++20 -O2 -Wall -DMISSING tagged.cpp -o tagged 2>&1 | grep -E 'warning|note' | head -3
```

```output
idle, session 7
tagged.cpp:14:12: warning: enumeration value ‘Closed’ not handled in switch [-Wswitch]
```

- a session id on an idle connection: an impossible state, compiled without complaint
- the switch over `enum class` is checked, but only as a **warning**, and nothing ties fields to the tag

---

## The protocol as Rust enums

```rust state.rs
// A tiny connection protocol as a state machine: enums carry the data of each state.

#[derive(Debug, Clone, Copy)]
enum State {
    Idle,
    Connecting { attempt: u8 },
    Connected { session: u32 },
    #[cfg(newstate)]
    Draining { pending: usize },
    Closed,
}

#[derive(Debug, Clone, Copy)]
enum Event {
    Connect,
    Timeout,
    Ack(u32),
    Data(usize),
    Close,
}

const MAX_ATTEMPTS: u8 = 3;

fn describe(s: &State) -> String {
    match s {
        State::Idle => "idle".to_string(),
        State::Connecting { attempt } => format!("connecting (attempt {attempt})"),
        State::Connected { session } => format!("connected (session {session})"),
        #[cfg(not(missing))]
        State::Closed => "closed".to_string(),
    }
}

fn step(s: State, e: Event) -> State {
    use Event::*;
    use State::*;
    match (s, e) {
        (Idle, Connect) => Connecting { attempt: 1 },
        (Connecting { attempt }, Timeout) if attempt < MAX_ATTEMPTS => {
            Connecting { attempt: attempt + 1 }
        }
        (Connecting { .. }, Timeout) => Closed,
        (Connecting { .. }, Ack(session)) => Connected { session },
        (Connected { session }, Data(n)) => {
            println!("    session {session}: {n} bytes");
            s
        }
        (_, Close) => Closed,
        (s, e) => {
            println!("    ignored {e:?} in {}", describe(&s));
            s
        }
    }
}

fn main() {
    use Event::*;
    let events = [Connect, Timeout, Ack(7), Data(512), Connect, Close, Data(1)];
    let mut s = State::Idle;
    println!("start: {}", describe(&s));
    for e in events {
        s = step(s, e);
        println!("{e:?} -> {}", describe(&s));
    }
}
```

---

## Run the state machine

```sh
rustc --edition 2021 state.rs -o state && ./state
```

```output
start: idle
Connect -> connecting (attempt 1)
Timeout -> connecting (attempt 2)
Ack(7) -> connected (session 7)
    session 7: 512 bytes
Data(512) -> connected (session 7)
    ignored Connect in connected (session 7)
Connect -> connected (session 7)
Close -> closed
    ignored Data(1) in closed
Data(1) -> closed
```

- each variant carries only its own data: `Connecting { attempt }`, `Connected { session }`
- the guard `if attempt < MAX_ATTEMPTS` retries; arms are tried top to bottom
- a second `Connect` while connected and `Data` after close fall through to the catch-all arm
- the event names come from `#[derive(Debug)]`

---

## Forget one arm: a compile error

```sh
rustc --edition 2021 --cfg missing state.rs -o state_bad
```

```output
error[E0004]: non-exhaustive patterns: `&State::Closed` not covered
  --> state.rs:25:11
   |
25 |     match s {
   |           ^ pattern `&State::Closed` not covered
   |
note: `State` defined here
  --> state.rs:4:6
   |
4  | enum State {
   |      ^^^^^
...
10 |     Closed,
   |     ------ not covered
   = note: the matched value is of type `&State`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
   |
28 ~         State::Connected { session } => format!("connected (session {session})"),
29 ~         &State::Closed => todo!(),
   |

error: aborting due to previous error

For more information about this error, try `rustc --explain E0004`.
```

**E0004** names the missing pattern, points at the variant in the enum, and suggests the arm with `todo!()`. Not a lint, not a warning.

---

## Add a new state later

```sh
rustc --edition 2021 --cfg newstate state.rs -o state_bad
```

```output
error[E0004]: non-exhaustive patterns: `&State::Draining { .. }` not covered
  --> state.rs:25:11
   |
25 |     match s {
   |           ^ pattern `&State::Draining { .. }` not covered
   |
note: `State` defined here
  --> state.rs:4:6
   |
4  | enum State {
   |      ^^^^^
...
9  |     Draining { pending: usize },
   |     -------- not covered
   = note: the matched value is of type `&State`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
   |
30 ~         State::Closed => "closed".to_string(),
31 ~         &State::Draining { .. } => todo!(),
   |

error: aborting due to previous error

For more information about this error, try `rustc --explain E0004`.
```

- rustc finds the match in `describe` that does not handle `Draining`
- `step` is **not** reported: its `(s, e) =>` wildcard swallowed the new state silently
- on your own enums, list variants explicitly instead of using `_`

---

## A tour of patterns

```rust patterns.rs
// A tour of patterns: literals, ranges, |, guards, @ bindings, nesting, slices.

fn classify(n: i32) -> &'static str {
    match n {
        0 => "zero",
        1 | 2 | 3 => "small",
        4..=99 => "medium",
        x if x < 0 => "negative",
        #[cfg(not(nounder))]
        _ => "large",
    }
}

fn port_kind(port: u16) -> String {
    match port {
        p @ 0..=1023 => format!("{p} is a well-known port"),
        p @ 1024..=49151 => format!("{p} is a registered port"),
        p => format!("{p} is a dynamic port"),
    }
}

fn first_two(v: &[u8]) -> String {
    match v {
        [] => "empty".to_string(),
        [a] => format!("one: {a}"),
        [a, b, ..] => format!("starts with {a}, {b}"),
    }
}

fn parse_port(s: &str) -> Option<u16> {
    s.parse().ok()
}

fn main() {
    for n in [0, 2, 42, -5, 1000] {
        println!("{n:>5}: {}", classify(n));
    }
    for p in [22, 8080, 50000] {
        println!("{}", port_kind(p));
    }
    for v in [&[][..], &[7][..], &[1, 2, 3][..]] {
        println!("{}", first_two(v));
    }

    let pair = (Some(3), Some("x"));
    if let (Some(n), Some(s)) = pair {
        println!("both present: {n} {s}");
    }

    for input in ["8080", "http"] {
        let Some(port) = parse_port(input) else {
            println!("{input:?} is not a port");
            continue;
        };
        println!("{input:?} parsed to port {port}");
    }

    let maybe: Option<u16> = None;
    println!("port or default: {}", maybe.unwrap_or(80));
    println!("is it 22? {}", matches!(parse_port("22"), Some(22)));
}
```

---

## Run the patterns

```sh
rustc --edition 2021 patterns.rs -o patterns && ./patterns
```

```output
    0: zero
    2: small
   42: medium
   -5: negative
 1000: large
22 is a well-known port
8080 is a registered port
50000 is a dynamic port
empty
one: 7
starts with 1, 2
both present: 3 x
"8080" parsed to port 8080
"http" is not a port
port or default: 80
is it 22? true
```

- literals, `|`, ranges `4..=99`, guards `x if x < 0`, and `p @ 0..=1023` binding
- slice patterns: `[]`, `[a]`, `[a, b, ..]`
- `if let` for one pattern, `let ... else` to bind or leave, `matches!` for a bool

---

## Guards do not count for exhaustiveness

Remove the final `_` arm of `classify`:

```sh
rustc --edition 2021 --cfg nounder patterns.rs -o patterns_bad 2>&1 | head -6
```

```output
error[E0004]: non-exhaustive patterns: `i32::MIN..=-1_i32` and `100_i32..=i32::MAX` not covered
 --> patterns.rs:4:11
  |
4 |     match n {
  |           ^ patterns `i32::MIN..=-1_i32` and `100_i32..=i32::MAX` not covered
  |
```

`100..=MAX` is expected, but every negative number is listed too: the arm `x if x < 0` has a guard, and the compiler cannot know what an `if` will decide.

---

## How big is an enum?

```rust sizes.rs
// How big is an enum? Tag + largest payload, unless a niche makes the tag free.
use std::mem::size_of;
use std::num::NonZeroU32;

#[allow(dead_code)]
enum State {
    Idle,
    Connecting { attempt: u8 },
    Connected { session: u32 },
    Closed,
}

#[allow(dead_code)]
enum Shape {
    Circle { r: f64 },
    Rect { w: f64, h: f64 },
}

fn main() {
    println!("State            {:2} bytes", size_of::<State>());
    println!("Shape            {:2} bytes", size_of::<Shape>());
    println!("u32              {:2} bytes", size_of::<u32>());
    println!("Option<u32>      {:2} bytes", size_of::<Option<u32>>());
    println!("NonZeroU32       {:2} bytes", size_of::<NonZeroU32>());
    println!("Option<NonZeroU32> {:2} bytes", size_of::<Option<NonZeroU32>>());
    println!("&u32             {:2} bytes", size_of::<&u32>());
    println!("Option<&u32>     {:2} bytes", size_of::<Option<&u32>>());
    println!("Option<Box<u32>> {:2} bytes", size_of::<Option<Box<u32>>>());
    println!("bool             {:2} bytes", size_of::<bool>());
    println!("Option<bool>     {:2} bytes", size_of::<Option<bool>>());
}
```

```sh
rustc --edition 2021 -O sizes.rs -o sizes && ./sizes
```

```output
State             8 bytes
Shape            24 bytes
u32               4 bytes
Option<u32>       8 bytes
NonZeroU32        4 bytes
Option<NonZeroU32>  4 bytes
&u32              8 bytes
Option<&u32>      8 bytes
Option<Box<u32>>  8 bytes
bool              1 bytes
Option<bool>      1 bytes
```

- usually tag plus the largest variant: `State` 8, `Shape` 24, `Option<u32>` 8
- a **niche** (a value the type can never hold) stores the tag for free: `Option<NonZeroU32>` is 4
- references and `Box` are never null, so `Option<&u32>` and `Option<Box<u32>>` are one pointer; `Option<bool>` is one byte

---

## The same machine with std::variant

```cpp state.cpp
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
```

---

## Run the C++ version

```sh
g++ -std=c++20 -O2 -Wall state.cpp -o state_cpp && ./state_cpp
```

```output
start: idle
event 0 -> connecting (attempt 1)
event 1 -> connecting (attempt 2)
event 2 -> connected (session 7)
    session 7: 512 bytes
event 3 -> connected (session 7)
    ignored event 0 in connected (session 7)
event 0 -> connected (session 7)
event 4 -> closed
    ignored event 3 in closed
event 3 -> closed
sizeof(State) = 8, sizeof(Event) = 16
```

- the same transitions; C++ has no `derive`, so events print as their variant **index**
- generic `auto` lambdas play the role of Rust's wildcards
- `sizeof(State)` is 8, like the Rust enum: a 4-byte payload plus an index

---

## Missing a case with std::visit

```sh
g++ -std=c++20 -O2 -DMISSING state.cpp -o state_cpp_bad 2>&1 | grep -m3 'error'
g++ -std=c++20 -O2 -DMISSING state.cpp -o state_cpp_bad 2>&1 | wc -l
```

```output
/usr/include/c++/13/type_traits:3073:11: error: no type named ‘type’ in ‘struct std::invoke_result<overloaded<describe(const State&)::<lambda(const Idle&)>, describe(const State&)::<lambda(const Connecting&)>, describe(const State&)::<lambda(const Connected&)> >, const Closed&>’
/usr/include/c++/13/variant:1867:26: error: ‘constexpr’ call flows off the end of the function
/usr/include/c++/13/variant:1872:29: error: non-constant condition for static assertion
46
```

- rejected too, but the first error is inside `<type_traits>`: no type named `type` in `invoke_result<..., const Closed&>`
- 46 lines of diagnostics, and the missing type is buried in template arguments
- with a generic `auto` lambda in `describe`, it would compile silently

---

## Cheat sheet

- a Rust enum is a **sum type**: exactly one variant at a time, each with its own data
- put the data inside the variant that owns it, instead of a tag plus optional fields
- `match` must be **exhaustive**; a missing arm is E0004, naming the pattern
- wildcard arms on your own enums hide new variants; guards do not count for exhaustiveness
- patterns: literals, `|`, ranges, guards, `@` bindings, nesting, slices
- `if let`, `let ... else` and `matches!` for one pattern
- `Option<T>` replaces null; niches make `Option<&T>` and `Option<Box<T>>` pointer-sized
- an enum is as big as its largest variant: box a big rare payload
- `std::variant` + `std::visit` store the same thing, with weaker checks and longer errors

Next: **rust04**, error handling.
