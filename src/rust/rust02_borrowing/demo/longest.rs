// rust02: lifetime parameters. The example is the one from The Rust
// Programming Language, chapter 10.3. Build with --cfg nolife or --cfg short.
#[cfg(not(nolife))]
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() { x } else { y }
}

#[cfg(nolife)]
fn longest(x: &str, y: &str) -> &str {
    if x.len() > y.len() { x } else { y }
}

fn main() {
    let s1 = String::from("long string is long");
    {
        let s2 = String::from("xyz");
        let result = longest(s1.as_str(), s2.as_str());
        println!("inside : {}", result);
    }

    #[cfg(short)]
    {
        let result;
        {
            let s2 = String::from("xyz");
            result = longest(s1.as_str(), s2.as_str());
        }
        println!("outside: {}", result);
    }
}
