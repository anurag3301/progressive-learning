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
