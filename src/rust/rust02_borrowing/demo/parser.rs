// rust02: a struct that holds a reference, and elided lifetimes on its methods.
// Build with --cfg early to drop the input while a token still borrows it.
struct Parser<'a> {
    input: &'a str,
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a str) -> Self {
        Parser { input, pos: 0 }
    }

    // The returned &str borrows from the input ('a), not from the parser.
    fn next_word(&mut self) -> Option<&'a str> {
        let rest = &self.input[self.pos..];
        let rest_trim = rest.trim_start();
        if rest_trim.is_empty() {
            return None;
        }
        let start = self.pos + (rest.len() - rest_trim.len());
        let len = rest_trim.find(' ').unwrap_or(rest_trim.len());
        self.pos = start + len;
        Some(&self.input[start..start + len])
    }
}

// Elided: one input lifetime, so the output gets it.
fn first_word(s: &str) -> &str {
    s.split(' ').next().unwrap_or("")
}

fn main() {
    let text = String::from("move borrow drop");
    let words: Vec<&str>;
    {
        let mut p = Parser::new(&text);
        let mut v = Vec::new();
        while let Some(w) = p.next_word() {
            v.push(w);
        }
        words = v; // the parser is gone; the words still borrow `text`
    }
    println!("words: {:?}", words);
    println!("first: {}", first_word(&text));

    #[cfg(early)]
    {
        let w;
        {
            let owned = String::from("short lived");
            let mut p = Parser::new(&owned);
            w = p.next_word();
        }
        println!("{:?}", w);
    }
}
