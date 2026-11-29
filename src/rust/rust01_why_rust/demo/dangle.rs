// rust01: a reference must not outlive what it points to.
// This file does NOT compile, on purpose.
fn first_line(path: &str) -> &str {
    let text = std::fs::read_to_string(path).unwrap();
    text.lines().next().unwrap_or("")
}

fn main() {
    println!("{}", first_line("/etc/os-release"));
}
