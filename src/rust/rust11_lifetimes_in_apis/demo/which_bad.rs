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
