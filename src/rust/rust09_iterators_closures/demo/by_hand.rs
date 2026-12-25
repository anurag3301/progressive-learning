// by_hand.rs: an iterator and an adapter, written by hand (rust09).
struct Countdown {
    left: u32,
}

impl Iterator for Countdown {
    type Item = u32;
    fn next(&mut self) -> Option<u32> {
        if self.left == 0 {
            return None;
        }
        self.left -= 1;
        Some(self.left + 1)
    }
}

// An adapter is a struct that owns another iterator and a closure.
struct MyMap<I, F> {
    inner: I,
    f: F,
}

impl<I: Iterator, B, F: FnMut(I::Item) -> B> Iterator for MyMap<I, F> {
    type Item = B;
    fn next(&mut self) -> Option<B> {
        match self.inner.next() {
            Some(x) => Some((self.f)(x)),
            None => None,
        }
    }
}

fn main() {
    for n in (Countdown { left: 3 }) {
        println!("for:   {n}");
    }

    // what the for loop turns into (simplified)
    let mut it = IntoIterator::into_iter(Countdown { left: 3 });
    while let Some(n) = it.next() {
        println!("while: {n}");
    }

    // next() is the only method we wrote; the rest are provided by the trait
    let total: u32 = Countdown { left: 4 }.filter(|n| n % 2 == 0).sum();
    println!("sum of even: {total}");
    let pairs: Vec<_> = Countdown { left: 3 }.zip("abc".chars()).collect();
    println!("zip: {pairs:?}");

    let k = 10;
    let mine = MyMap { inner: Countdown { left: 3 }, f: |n| n * k };
    println!("size of MyMap: {} bytes", std::mem::size_of_val(&mine));
    println!("MyMap: {:?}", mine.collect::<Vec<_>>());
}
