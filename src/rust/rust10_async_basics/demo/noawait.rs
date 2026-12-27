// noawait.rs: the classic beginner mistake.
async fn save() {
    println!("saved");
}
async fn handler() {
    save(); // no .await: nothing happens
}
fn main() {
    let _ = handler();
}
