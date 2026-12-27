// size.rs: a future is a value. Its size is what must survive an .await.
use std::future::ready;
use std::mem::size_of_val;

async fn nothing() {}
async fn one(x: u64) -> u64 {
    ready(()).await;
    x + 1 // x is needed after the await
}
async fn across() -> usize {
    let buf = [1u8; 4096];
    ready(()).await;
    buf.len() // buf is needed after the await
}
async fn before() -> usize {
    let n = {
        let buf = [1u8; 4096];
        buf.len()
    }; // buf is gone here
    ready(()).await;
    n
}

fn main() {
    println!("nothing(): {:5} bytes", size_of_val(&nothing()));
    println!("one(1):    {:5} bytes", size_of_val(&one(1)));
    println!("across():  {:5} bytes", size_of_val(&across()));
    println!("before():  {:5} bytes", size_of_val(&before()));
}
