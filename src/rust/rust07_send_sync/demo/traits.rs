// traits.rs: ask the compiler which types are Send and Sync.
// A function with a `T: Send` bound only compiles for Send types, so each line
// below that compiles is a proof. The commented-out lines are the ones it rejects.
use std::cell::{Cell, RefCell};
use std::sync::atomic::AtomicU64;
use std::sync::{Arc, Mutex, MutexGuard};

fn is_send<T: Send>() {}
fn is_sync<T: Sync>() {}

fn main() {
    is_send::<u64>();            is_sync::<u64>();
    is_send::<String>();         is_sync::<String>();
    is_send::<Arc<u64>>();       is_sync::<Arc<u64>>();
    is_send::<Mutex<u64>>();     is_sync::<Mutex<u64>>();
    is_send::<AtomicU64>();      is_sync::<AtomicU64>();
    is_send::<Cell<u64>>();      // is_sync::<Cell<u64>>();     Cell: Send, not Sync
    is_send::<RefCell<u64>>();   // is_sync::<RefCell<u64>>();  RefCell: Send, not Sync
    is_send::<Mutex<Cell<u64>>>(); is_sync::<Mutex<Cell<u64>>>(); // Mutex makes it Sync
    is_sync::<MutexGuard<u64>>(); // is_send::<MutexGuard<u64>>(); Sync, not Send
    // is_send::<std::rc::Rc<u64>>();  is_sync::<std::rc::Rc<u64>>();  Rc: neither
    // is_send::<Arc<Cell<u64>>>();  Arc<T> is Send only if T is Send + Sync
    println!("every bound above holds");
}
