// rust02: borrowing disjoint parts. Fields are tracked separately;
// slice elements are not, so use split_at_mut. Build with --cfg oops for E0499.
struct Stats {
    hits: u32,
    misses: u32,
}

fn main() {
    let mut st = Stats { hits: 0, misses: 0 };
    let h = &mut st.hits;
    let m = &mut st.misses; // a different field: allowed
    *h += 3;
    *m += 1;
    println!("hits {} misses {}", st.hits, st.misses);

    let mut a = [1, 2, 3, 4, 5, 6];
    #[cfg(oops)]
    {
        let x = &mut a[0];
        let y = &mut a[5];
        std::mem::swap(x, y);
    }
    let (left, right) = a.split_at_mut(3);
    std::mem::swap(&mut left[0], &mut right[2]);
    println!("{:?}", a);
}
