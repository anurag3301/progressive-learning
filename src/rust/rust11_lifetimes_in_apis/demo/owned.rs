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
