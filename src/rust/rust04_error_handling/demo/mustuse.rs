// mustuse.rs: ignoring a Result is a warning, because Result is #[must_use].
fn save() -> Result<(), String> {
    Err("disk full".to_string())
}

fn main() {
    save();                 // warning: unused `Result` that must be used
    let _ = save();         // explicitly ignored: no warning
}
