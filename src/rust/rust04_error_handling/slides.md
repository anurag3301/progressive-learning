<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```rust file.rs   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc`. These outputs are from **rustc 1.75** on Ubuntu 24.04 (x86-64). Everything uses the standard library only: no Cargo, no crates.

```sh
rustc --version
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
```

Several runs fail **on purpose**; each command is followed by `echo "exit code $?"` so you can see how the program ended.

---

## Result values, sizes, and unwrap

```rust basics.rs
// basics.rs: Result values, matching, sizes, and what unwrap does on Err.
use std::error::Error;
use std::mem::size_of;
use std::num::ParseIntError;

fn main() {
    println!("{:?}", "8080".parse::<u16>());
    println!("{:?}", "80800".parse::<u16>());
    println!("{:?}", "eighty".parse::<u16>());
    println!("{:?}", "".parse::<u16>());

    match "80800".parse::<u16>() {
        Ok(port) => println!("port {port}"),
        Err(e) => println!("error: {e}"),          // Display, for humans
    }
    let port = "eighty".parse::<u16>().unwrap_or(80);
    println!("unwrap_or(80) -> {port}");

    println!("size_of Result<u16, ParseIntError>      = {}", size_of::<Result<u16, ParseIntError>>());
    println!("size_of Result<u64, std::io::Error>     = {}", size_of::<Result<u64, std::io::Error>>());
    println!("size_of std::io::Error                  = {}", size_of::<std::io::Error>());
    println!("size_of Box<dyn Error>                  = {}", size_of::<Box<dyn Error>>());
    println!("size_of Result<(), Box<dyn Error>>      = {}", size_of::<Result<(), Box<dyn Error>>>());

    let p: u16 = "80800".parse().unwrap();       // panics: Err is not a u16
    println!("never printed {p}");
}
```

---

## Run it

```sh
rustc --edition 2021 basics.rs -o basics 2>&1
./basics; echo "exit code $?"
```

```output
Ok(8080)
Err(ParseIntError { kind: PosOverflow })
Err(ParseIntError { kind: InvalidDigit })
Err(ParseIntError { kind: Empty })
error: number too large to fit in target type
unwrap_or(80) -> 80
size_of Result<u16, ParseIntError>      = 4
size_of Result<u64, std::io::Error>     = 16
size_of std::io::Error                  = 8
size_of Box<dyn Error>                  = 16
size_of Result<(), Box<dyn Error>>      = 16
thread 'main' panicked at basics.rs:25:34:
called `Result::unwrap()` on an `Err` value: ParseIntError { kind: PosOverflow }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
exit code 101
```

- every parse failure is a value: `PosOverflow`, `InvalidDigit`, `Empty`
- `{e}` (Display) gives the human message; `{:?}` (Debug) shows the structure
- `Result<u16, ParseIntError>` is 4 bytes; `Result<(), Box<dyn Error>>` stays 16 because Ok is stored as a null box (a niche)
- `unwrap()` on Err **panics**: the message names `basics.rs:25`, and the exit code is **101**

---

## Ignoring a Result is a warning

```rust mustuse.rs
// mustuse.rs: ignoring a Result is a warning, because Result is #[must_use].
fn save() -> Result<(), String> {
    Err("disk full".to_string())
}

fn main() {
    save();                 // warning: unused `Result` that must be used
    let _ = save();         // explicitly ignored: no warning
}
```

```sh
rustc --edition 2021 mustuse.rs -o mustuse 2>&1 | head -8
```

```output
warning: unused `Result` that must be used
 --> mustuse.rs:7:5
  |
7 |     save();                 // warning: unused `Result` that must be used
  |     ^^^^^^
  |
  = note: this `Result` may be an `Err` variant, which should be handled
  = note: `#[warn(unused_must_use)]` on by default
```

`Result` is `#[must_use]`. `let _ = save();` says on purpose that the error is ignored, and gets no warning.

---

## A config parser with its own error type

Format: `key = value` lines, `#` comments; keys `name`, `port`, `workers` (default 1), `verbose`.

```rust config.rs
// config.rs: a small config-file parser with its own error type (std only).
// Format: "key = value" lines, '#' comments. Keys: name, port, workers, verbose.
use std::error::Error;
use std::fmt;
use std::fs;
use std::io;
use std::num::ParseIntError;
use std::process::ExitCode;
use std::str::ParseBoolError;

#[derive(Debug)]
struct Config {
    name: String,
    port: u16,
    workers: u32,
    verbose: bool,
}

#[derive(Debug)]
enum ConfigError {
    Io { path: String, source: io::Error },
    Syntax { line: usize, text: String },
    BadNumber { line: usize, key: String, source: ParseIntError },
    BadBool { line: usize, source: ParseBoolError },
    UnknownKey { line: usize, key: String },
    Missing(&'static str),
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            ConfigError::Io { path, .. } => write!(f, "cannot read {path}"),
            ConfigError::Syntax { line, text } => write!(f, "line {line}: expected key = value, got {text:?}"),
            ConfigError::BadNumber { line, key, .. } => write!(f, "line {line}: bad number for {key}"),
            ConfigError::BadBool { line, .. } => write!(f, "line {line}: bad value for verbose"),
            ConfigError::UnknownKey { line, key } => write!(f, "line {line}: unknown key {key:?}"),
            ConfigError::Missing(key) => write!(f, "missing key {key:?}"),
        }
    }
}

impl Error for ConfigError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            ConfigError::Io { source, .. } => Some(source),
            ConfigError::BadNumber { source, .. } => Some(source),
            ConfigError::BadBool { source, .. } => Some(source),
            _ => None,
        }
    }
}

fn parse(text: &str) -> Result<Config, ConfigError> {
    let (mut name, mut port, mut workers, mut verbose) = (None, None, None, false);
    for (i, raw) in text.lines().enumerate() {
        let line = i + 1;
        let s = raw.trim();
        if s.is_empty() || s.starts_with('#') {
            continue;
        }
        let (key, value) = s
            .split_once('=')
            .ok_or_else(|| ConfigError::Syntax { line, text: s.to_string() })?;
        let (key, value) = (key.trim(), value.trim());
        let bad = |source| ConfigError::BadNumber { line, key: key.to_string(), source };
        match key {
            "name" => name = Some(value.to_string()),
            "port" => port = Some(value.parse::<u16>().map_err(bad)?),
            "workers" => workers = Some(value.parse::<u32>().map_err(bad)?),
            "verbose" => {
                verbose = value.parse().map_err(|source| ConfigError::BadBool { line, source })?
            }
            _ => return Err(ConfigError::UnknownKey { line, key: key.to_string() }),
        }
    }
    Ok(Config {
        name: name.ok_or(ConfigError::Missing("name"))?,
        port: port.ok_or(ConfigError::Missing("port"))?,
        workers: workers.unwrap_or(1),
        verbose,
    })
}

fn load(path: &str) -> Result<Config, ConfigError> {
    let text = fs::read_to_string(path)
        .map_err(|source| ConfigError::Io { path: path.to_string(), source })?;
    parse(&text)
}

fn report(e: &dyn Error) {
    eprintln!("error: {e}");
    let mut cur = e.source();
    while let Some(cause) = cur {
        eprintln!("  caused by: {cause}");
        cur = cause.source();
    }
}

fn main() -> ExitCode {
    let path = std::env::args().nth(1).unwrap_or_else(|| "good.conf".to_string());
    match load(&path) {
        Ok(cfg) => {
            println!("{cfg:?}");
            println!("{} listens on {} with {} workers", cfg.name, cfg.port, cfg.workers);
            if cfg.verbose {
                println!("verbose logging on");
            }
            ExitCode::SUCCESS
        }
        Err(e) => {
            report(&e);
            ExitCode::from(2)
        }
    }
}
```

---

## The config files

```text good.conf
# server config
name = demo
port = 8080
workers = 4
verbose = true
```

```text bad_port.conf
# server config
name = demo
port = 80800
workers = 4
```

```text bad_line.conf
# server config
name = demo
port 8080
```

```text unknown.conf
name = demo
port = 8080
colour = blue
```

```text no_port.conf
name = demo
verbose = yes
```

There is deliberately no `nosuch.conf`.

---

## Run the parser on every file

```sh
rustc --edition 2021 config.rs -o config 2>&1
for f in good.conf nosuch.conf bad_port.conf bad_line.conf unknown.conf no_port.conf; do
    echo "\$ ./config $f"
    ./config $f; echo "exit code $?"
done
```

```output
$ ./config good.conf
Config { name: "demo", port: 8080, workers: 4, verbose: true }
demo listens on 8080 with 4 workers
verbose logging on
exit code 0
$ ./config nosuch.conf
error: cannot read nosuch.conf
  caused by: No such file or directory (os error 2)
exit code 2
$ ./config bad_port.conf
error: line 3: bad number for port
  caused by: number too large to fit in target type
exit code 2
$ ./config bad_line.conf
error: line 3: expected key = value, got "port 8080"
exit code 2
$ ./config unknown.conf
error: line 3: unknown key "colour"
exit code 2
$ ./config no_port.conf
error: line 2: bad value for verbose
  caused by: provided string was not `true` or `false`
exit code 2
```

- each variant carries the context to fix the file: the path, line 3, key `port`
- `report` walks `source()` and prints the chain: `caused by:` the `io::Error` or `ParseIntError`
- `provided string was not ...` comes from the standard library's `ParseBoolError`
- `main` returns `ExitCode`, so every failure exits with **2**

---

## Fix one line, find the next problem

```sh
sed -i 's/^verbose = yes/verbose = true/' no_port.conf
echo '$ ./config no_port.conf      # after fixing verbose = true'
./config no_port.conf; echo "exit code $?"
sed -i 's/^verbose = true/verbose = yes/' no_port.conf
```

```output
$ ./config no_port.conf      # after fixing verbose = true
error: missing key "port"
exit code 2
```

After the loop, `port.ok_or(ConfigError::Missing("port"))?` turns the missing key into an error. (The last `sed` puts the file back.)

---

## The quick way: Box<dyn Error>

```rust dynerr.rs
// dynerr.rs: the quick way. Box<dyn Error> plus ?, and main returning Result.
use std::error::Error;
use std::fs;

fn read_port(path: &str) -> Result<u16, Box<dyn Error>> {
    let text = fs::read_to_string(path)?; // io::Error -> Box<dyn Error>
    let line = text
        .lines()
        .find(|l| l.trim_start().starts_with("port"))
        .ok_or("no port line")?; // &str -> Box<dyn Error>
    let value = line.split_once('=').ok_or("no '=' after port")?.1.trim();
    Ok(value.parse::<u16>()?) // ParseIntError -> Box<dyn Error>
}

fn main() -> Result<(), Box<dyn Error>> {
    let path = std::env::args().nth(1).unwrap_or_else(|| "good.conf".to_string());
    let port = read_port(&path)?;
    println!("port = {port}");
    Ok(())
}
```

```sh
rustc --edition 2021 dynerr.rs -o dynerr 2>&1
for f in good.conf nosuch.conf bad_port.conf; do
    echo "\$ ./dynerr $f"
    ./dynerr $f; echo "exit code $?"
done
```

```output
$ ./dynerr good.conf
port = 8080
exit code 0
$ ./dynerr nosuch.conf
Error: Os { code: 2, kind: NotFound, message: "No such file or directory" }
exit code 1
$ ./dynerr bad_port.conf
Error: ParseIntError { kind: PosOverflow }
exit code 1
```

- `?` boxes any error through `From`, even a `&str` from `ok_or`
- `main` returning `Err` prints `Error: ` plus the **Debug** form, and exits with **1**
- lost: which file, which line; and a caller cannot easily match on a boxed error

---

## Adding context, anyhow style

A hand-written imitation of anyhow's `.context()`, in std only.

```rust context.rs
// context.rs: a hand-written imitation of anyhow's .context(), std only.
// (The real crates were not used: the VPS builds offline.)
use std::error::Error;
use std::fmt;
use std::fs;

type BoxError = Box<dyn Error + Send + Sync + 'static>;

#[derive(Debug)]
struct WithContext {
    msg: String,
    source: BoxError,
}

impl fmt::Display for WithContext {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        f.write_str(&self.msg)
    }
}

impl Error for WithContext {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        Some(self.source.as_ref())
    }
}

trait Context<T> {
    fn context(self, msg: impl Into<String>) -> Result<T, BoxError>;
}

impl<T, E: Into<BoxError>> Context<T> for Result<T, E> {
    fn context(self, msg: impl Into<String>) -> Result<T, BoxError> {
        self.map_err(|e| Box::new(WithContext { msg: msg.into(), source: e.into() }) as BoxError)
    }
}

fn read_port(path: &str) -> Result<u16, BoxError> {
    let text = fs::read_to_string(path).context(format!("reading {path}"))?;
    let line = text.lines().find(|l| l.trim_start().starts_with("port")).ok_or("no port line")?;
    let value = line.split_once('=').ok_or("no '=' after port")?.1.trim();
    value.parse::<u16>().context(format!("parsing port value {value:?}"))
}

fn main() {
    let path = std::env::args().nth(1).unwrap_or_else(|| "good.conf".to_string());
    match read_port(&path).context("loading the server config") {
        Ok(port) => println!("port = {port}"),
        Err(e) => {
            eprintln!("Error: {e}");
            let mut cur = e.source();
            if cur.is_some() {
                eprintln!("\nCaused by:");
            }
            let mut i = 0;
            while let Some(cause) = cur {
                eprintln!("    {i}: {cause}");
                cur = cause.source();
                i += 1;
            }
            std::process::exit(1);
        }
    }
}
```

---

## Run it

```sh
rustc --edition 2021 context.rs -o context 2>&1
for f in nosuch.conf bad_port.conf; do
    echo "\$ ./context $f"
    ./context $f; echo "exit code $?"
done
```

```output
$ ./context nosuch.conf
Error: loading the server config

Caused by:
    0: reading nosuch.conf
    1: No such file or directory (os error 2)
exit code 1
$ ./context bad_port.conf
Error: loading the server config

Caused by:
    0: parsing port value "80800"
    1: number too large to fit in target type
exit code 1
```

Each layer wraps the error with what it was trying to do, and keeps the original as `source()`: from "loading the server config" down to the root cause.

---

## Cheat sheet

- bugs **panic** (exit code 101); expected failures are `Result<T, E>` values, visible in the signature
- handle with `match`, `unwrap_or`, `map_err`, `ok_or`, `and_then`; `unwrap`/`expect` panic on Err
- `Result` is `#[must_use]`; ignore one on purpose with `let _ =`
- `?` returns early on Err, converting the error with `From`; it works on `Option` too
- a custom error enum carries context, implements `Display` and `Error`, and links causes with `source()`
- `Box<dyn Error>` is the quick way, but loses context and is hard to match on
- add context at each layer; the crates **thiserror** (typed errors) and **anyhow** (`.context()`, `bail!`) do this for you (not used here)
- common split: libraries return typed errors, applications use anyhow-style errors

Next: **rust05**, traits and generics.
