// How big is an enum? Tag + largest payload, unless a niche makes the tag free.
use std::mem::size_of;
use std::num::NonZeroU32;

#[allow(dead_code)]
enum State {
    Idle,
    Connecting { attempt: u8 },
    Connected { session: u32 },
    Closed,
}

#[allow(dead_code)]
enum Shape {
    Circle { r: f64 },
    Rect { w: f64, h: f64 },
}

fn main() {
    println!("State            {:2} bytes", size_of::<State>());
    println!("Shape            {:2} bytes", size_of::<Shape>());
    println!("u32              {:2} bytes", size_of::<u32>());
    println!("Option<u32>      {:2} bytes", size_of::<Option<u32>>());
    println!("NonZeroU32       {:2} bytes", size_of::<NonZeroU32>());
    println!("Option<NonZeroU32> {:2} bytes", size_of::<Option<NonZeroU32>>());
    println!("&u32             {:2} bytes", size_of::<&u32>());
    println!("Option<&u32>     {:2} bytes", size_of::<Option<&u32>>());
    println!("Option<Box<u32>> {:2} bytes", size_of::<Option<Box<u32>>>());
    println!("bool             {:2} bytes", size_of::<bool>());
    println!("Option<bool>     {:2} bytes", size_of::<Option<bool>>());
}
