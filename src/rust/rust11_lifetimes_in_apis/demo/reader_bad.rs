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
