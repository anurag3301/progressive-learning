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
