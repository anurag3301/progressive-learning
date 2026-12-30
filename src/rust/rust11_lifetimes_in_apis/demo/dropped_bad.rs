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
