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
