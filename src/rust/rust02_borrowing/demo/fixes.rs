// rust02: three ways to write the loop that rustc accepts.
fn main() {
    // 1. index loop: no borrow is held across the push; the bound is read once
    let mut a = vec![1, 2, 3, 4];
    let n = a.len();
    for i in 0..n {
        if a[i] % 2 == 0 {
            a.push(a[i] * 10);
        }
    }
    println!("index loop : {:?}", a);

    // 2. collect first (shared borrow ends), then extend (mutable borrow)
    let mut b = vec![1, 2, 3, 4];
    let extra: Vec<i32> = b.iter().filter(|x| *x % 2 == 0).map(|x| x * 10).collect();
    b.extend(extra);
    println!("collect    : {:?}", b);

    // 3. build a new vector instead of mutating the one being read
    let c = vec![1, 2, 3, 4];
    let d: Vec<i32> = c.iter().copied()
        .chain(c.iter().filter(|x| *x % 2 == 0).map(|x| x * 10))
        .collect();
    println!("new vector : {:?}", d);
}
