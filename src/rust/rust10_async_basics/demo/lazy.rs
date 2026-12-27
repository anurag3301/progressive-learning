// lazy.rs: calling an async fn runs nothing. Polling runs it.
use std::future::Future;
use std::pin::{pin, Pin};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};

struct Nobody; // a waker that does nothing: we poll by hand
impl Wake for Nobody {
    fn wake(self: Arc<Self>) {}
}

struct Countdown(u32); // a future written by hand
impl Future for Countdown {
    type Output = &'static str;
    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output> {
        if self.0 == 0 {
            return Poll::Ready("liftoff");
        }
        self.0 -= 1;
        cx.waker().wake_by_ref(); // "poll me again"
        Poll::Pending
    }
}

async fn launch() -> usize {
    println!("  launch: started");
    let word = Countdown(2).await;
    println!("  launch: got {word:?}");
    word.len()
}

fn main() {
    let mut fut = pin!(launch());
    println!("called launch(): nothing has run yet");
    let waker = Waker::from(Arc::new(Nobody));
    let mut cx = Context::from_waker(&waker);
    for i in 1.. {
        println!("poll number {i}");
        let state = fut.as_mut().poll(&mut cx);
        println!("  -> {state:?}");
        if state.is_ready() {
            break;
        }
    }
}
