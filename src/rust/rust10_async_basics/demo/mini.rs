// mini.rs: a complete async executor with timers, on one thread. std only.
use std::cell::{Cell, RefCell};
use std::collections::{BTreeMap, HashMap, VecDeque};
use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};
use std::time::{Duration, Instant};

type Queue = Arc<Mutex<VecDeque<usize>>>; // ids of the tasks that should be polled

// ---- the waker: "put my task back into the queue"
struct TaskWaker {
    id: usize,
    ready: Queue,
}
impl Wake for TaskWaker {
    fn wake(self: Arc<Self>) {
        self.ready.lock().unwrap().push_back(self.id);
    }
}

// ---- the executor: poll what is ready, sleep when nothing is
#[derive(Default)]
pub struct Executor {
    tasks: HashMap<usize, Pin<Box<dyn Future<Output = ()>>>>,
    ready: Queue,
    spawned: usize,
    pub polls: usize,
}
impl Executor {
    pub fn spawn(&mut self, f: impl Future<Output = ()> + 'static) {
        let id = self.spawned;
        self.spawned += 1;
        self.tasks.insert(id, Box::pin(f));
        self.ready.lock().unwrap().push_back(id); // poll it once to get it started
    }
    /// Runs until every task is finished. Returns the number of tasks that are stuck.
    pub fn run(&mut self) -> usize {
        loop {
            loop {
                let next = self.ready.lock().unwrap().pop_front(); // unlock before polling
                let Some(id) = next else { break };
                let Some(task) = self.tasks.get_mut(&id) else { continue };
                let waker = Waker::from(Arc::new(TaskWaker { id, ready: self.ready.clone() }));
                self.polls += 1;
                if task.as_mut().poll(&mut Context::from_waker(&waker)).is_ready() {
                    self.tasks.remove(&id);
                }
            }
            if self.tasks.is_empty() || !wait_for_timer() {
                return self.tasks.len();
            }
        }
    }
}

// ---- the timers: which waker to call, and when
thread_local! {
    static TIMERS: RefCell<BTreeMap<(Instant, u64), Waker>> = RefCell::default();
    static SERIAL: Cell<u64> = Cell::new(0); // two timers may have the same Instant
}
fn wait_for_timer() -> bool {
    let first = TIMERS.with(|t| t.borrow_mut().pop_first());
    let Some(((when, _), waker)) = first else { return false };
    std::thread::sleep(when.saturating_duration_since(Instant::now())); // the only place that waits
    waker.wake();
    true
}

pub struct Sleep(Instant);
pub fn sleep(ms: u64) -> Sleep {
    Sleep(Instant::now() + Duration::from_millis(ms))
}
impl Future for Sleep {
    type Output = ();
    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<()> {
        if Instant::now() >= self.0 {
            return Poll::Ready(());
        }
        let n = SERIAL.with(|s| s.replace(s.get() + 1));
        TIMERS.with(|t| t.borrow_mut().insert((self.0, n), cx.waker().clone()));
        Poll::Pending
    }
}
