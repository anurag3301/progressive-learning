## What you need

A Linux shell with **rustc** (these outputs are from rustc 1.75 on a small Ubuntu 24.04 VPS). No crates, no Cargo.

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

---

## A parser that copies nothing

```rust borrowed.rs
// rust11: a small parser that copies nothing. Every setting points into the text.
struct Setting<'a> {
    key: &'a str,
    value: &'a str,
}

fn parse(text: &str) -> Vec<Setting<'_>> {
    let mut out = Vec::new();
    for line in text.lines() {
        if let Some((key, value)) = line.split_once('=') {
            out.push(Setting { key: key.trim(), value: value.trim() });
        }
    }
    out
}

fn main() {
    let text = String::from("host = example.com\nport = 8080\n");
    let settings = parse(&text);

    println!("the text starts at {:p}", text.as_ptr());
    for s in &settings {
        println!("{} = {}", s.key, s.value);
        println!("    the value is at {:p}, that's byte {} of the text",
                 s.value.as_ptr(), s.value.as_ptr() as usize - text.as_ptr() as usize);
    }
}
```

```sh
rustc -O --edition 2021 borrowed.rs && ./borrowed
```

```output
the text starts at 0x64f156f7eae0
host = example.com
    the value is at 0x64f156f7eae7, that's byte 7 of the text
port = 8080
    the value is at 0x64f156f7eafa, that's byte 26 of the text
```

- `Setting<'a>` holds references, so it can't outlive the text
- the values are at bytes 7 and 26 **of the text**: nothing was copied
- `Setting<'_>` says "there's a borrow in here" and lets the compiler fill in the label

---

## The text goes away too early

```rust dropped_bad.rs
// rust11: the text goes away while a setting still points into it. Doesn't compile.
struct Setting<'a> {
    key: &'a str,
    value: &'a str,
}

fn parse_line(line: &str) -> Option<Setting<'_>> {
    let (key, value) = line.split_once('=')?;
    Some(Setting { key: key.trim(), value: value.trim() })
}

fn main() {
    let setting;
    {
        let text = String::from("port = 8080");
        setting = parse_line(&text).unwrap();
    }
    println!("{} = {}", setting.key, setting.value);
}
```

```sh
rustc --edition 2021 dropped_bad.rs
```

```output
error[E0597]: `text` does not live long enough
  --> dropped_bad.rs:16:30
   |
15 |         let text = String::from("port = 8080");
   |             ---- binding `text` declared here
16 |         setting = parse_line(&text).unwrap();
   |                              ^^^^^ borrowed value does not live long enough
17 |     }
   |     - `text` dropped here while still borrowed
18 |     println!("{} = {}", setting.key, setting.value);
   |                         ----------- borrow later used here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0597`.
```

- the message shows all three places: where the text is born, where it's dropped, and where it's still used
- a different label wouldn't help. The text has to live longer, or the setting has to own its data

---

## Two inputs, one answer

```rust which_bad.rs
// rust11: two borrowed inputs, one borrowed output. Which one is it? Doesn't compile.
fn find(text: &str, key: &str) -> &str {
    for line in text.lines() {
        if let Some((k, v)) = line.split_once('=') {
            if k.trim() == key {
                return v.trim();
            }
        }
    }
    ""
}

fn main() {
    println!("{}", find("host = example.com\nport = 8080", "port"));
}
```

```sh
rustc --edition 2021 which_bad.rs
```

```output
error[E0106]: missing lifetime specifier
 --> which_bad.rs:2:35
  |
2 | fn find(text: &str, key: &str) -> &str {
  |               ----       ----     ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `text` or `key`
help: consider introducing a named lifetime parameter
  |
2 | fn find<'a>(text: &'a str, key: &'a str) -> &'a str {
  |        ++++        ++            ++          ++

error: aborting due to previous error

For more information about this error, try `rustc --explain E0106`.
```

- with one borrowed input, the compiler fills in the label itself. That's called **elision**
- with two, it doesn't guess
- its suggestion puts `'a` on both inputs. That compiles, but it's stricter than needed

---

## Say which one it is

```rust which.rs
// rust11: the label says it: the answer comes out of the text, not out of the key.
fn find<'a>(text: &'a str, key: &str) -> &'a str {
    for line in text.lines() {
        if let Some((k, v)) = line.split_once('=') {
            if k.trim() == key {
                return v.trim();
            }
        }
    }
    ""
}

fn main() {
    let text = String::from("host = example.com\nport = 8080");
    let answer;
    {
        let key = String::from("port");
        answer = find(&text, &key);
    } // the key is gone here, and that's fine
    println!("port is {answer}");
}
```

```sh
rustc -O --edition 2021 which.rs && ./which
```

```output
port is 8080
```

- only `text` and the result share the label
- so the caller can drop the key and keep the answer

---

## A method tied to the wrong thing

```rust reader_bad.rs
// rust11: a reader that hands out one line at a time, with a label that's too strict.
struct Reader<'a> {
    rest: &'a str,
}

impl<'a> Reader<'a> {
    fn next_line(&mut self) -> &str {
        let (line, rest) = self.rest.split_once('\n').unwrap_or((self.rest, ""));
        self.rest = rest;
        line
    }
}

fn main() {
    let text = String::from("host = example.com\nport = 8080\n");
    let mut reader = Reader { rest: &text };
    let first = reader.next_line();
    let second = reader.next_line();
    println!("{first}");
    println!("{second}");
}
```

```sh
rustc --edition 2021 reader_bad.rs
```

```output
error[E0499]: cannot borrow `reader` as mutable more than once at a time
  --> reader_bad.rs:18:18
   |
17 |     let first = reader.next_line();
   |                 ------ first mutable borrow occurs here
18 |     let second = reader.next_line();
   |                  ^^^^^^ second mutable borrow occurs here
19 |     println!("{first}");
   |               ------- first borrow later used here

error: aborting due to previous error

For more information about this error, try `rustc --explain E0499`.
```

- in a method with `&self` or `&mut self`, a result without a label is borrowed from **self**
- so the reader stays locked for as long as `first` is in use

---

## The fix: one label

```rust reader.rs
// rust11: the same reader. Now the line is tied to the text, not to the reader.
struct Reader<'a> {
    rest: &'a str,
}

impl<'a> Reader<'a> {
    fn next_line(&mut self) -> &'a str {
        let (line, rest) = self.rest.split_once('\n').unwrap_or((self.rest, ""));
        self.rest = rest;
        line
    }
}

fn main() {
    let text = String::from("host = example.com\nport = 8080\n");
    let mut reader = Reader { rest: &text };
    let first = reader.next_line();
    let second = reader.next_line();
    println!("{first}");
    println!("{second}");
}
```

```sh
rustc -O --edition 2021 reader.rs && ./reader
```

```output
host = example.com
port = 8080
```

- `-> &'a str`: the line belongs to the text, and the reader is free again

---

## Owning instead

```rust owned.rs
// rust11: settings that own their text. They can leave the function and live on.
struct Setting {
    key: String,
    value: String,
}

fn load() -> Vec<Setting> {
    let text = String::from("host = example.com\nport = 8080\n"); // imagine a file here
    let mut out = Vec::new();
    for line in text.lines() {
        if let Some((key, value)) = line.split_once('=') {
            out.push(Setting { key: key.trim().to_string(), value: value.trim().to_string() });
        }
    }
    out
} // the text is gone here, but the settings have their own copies

fn main() {
    for s in load() {
        println!("{} = {}", s.key, s.value);
    }
}
```

```sh
rustc -O --edition 2021 owned.rs && ./owned
```

```output
host = example.com
port = 8080
```

- the text only lives inside `load`, so nothing can borrow from it afterwards
- `String` fields need no lifetime, and the settings can go anywhere

---

## What the copies cost

```rust cost.rs
// rust11: what do the copies cost? Parse 200,000 lines both ways and count allocations.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
use std::time::Instant;

struct Counting;
static ALLOCS: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Relaxed);
        System.alloc(l)
    }
    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
        System.dealloc(p, l)
    }
}

#[global_allocator]
static A: Counting = Counting;

fn pairs(text: &str) -> impl Iterator<Item = (&str, &str)> {
    text.lines().filter_map(|l| l.split_once('=')).map(|(k, v)| (k.trim(), v.trim()))
}

fn measure<T>(name: &str, parse: impl Fn() -> Vec<T>) {
    let before = ALLOCS.load(Relaxed);
    let n = parse().len();
    let allocs = ALLOCS.load(Relaxed) - before;
    let mut ms: Vec<f64> = (0..9)
        .map(|_| {
            let t = Instant::now();
            std::hint::black_box(parse());
            t.elapsed().as_secs_f64() * 1000.0
        })
        .collect();
    ms.sort_by(f64::total_cmp);
    println!("{name}: {n} settings, {allocs:6} allocations, {:5.1} ms", ms[4]);
}

fn main() {
    let text: String = (0..200_000).map(|i| format!("key{i} = value{i}\n")).collect();
    measure("borrowed", || pairs(&text).collect());
    measure("owned   ", || pairs(&text).map(|(k, v)| (k.to_string(), v.to_string())).collect());
}
```

```sh
rustc -O --edition 2021 cost.rs && ./cost
```

```output
borrowed: 200000 settings,     17 allocations,  45.9 ms
owned   : 200000 settings, 400017 allocations, 119.0 ms
```

- measured on a small VPS, so look at the trend
- the 17 allocations are the vector growing. The copies add two per setting
- for a small settings file, the difference doesn't matter

---

## Cheat sheet

- `struct S<'a>` means: there are references in here
- a lifetime describes, it doesn't make anything live longer
- one borrowed input: the result is borrowed from it
- `&self` or `&mut self`: the result is borrowed from self
- several borrowed inputs and no self: write the label yourself
- parsers and readers: return `&'a str` when the data is in the input
- look at it briefly: borrow. Keep it or send it away: own
- not sure? Start with `String`

Next: **rust12_cargo_modules**, modules, crates and Cargo
