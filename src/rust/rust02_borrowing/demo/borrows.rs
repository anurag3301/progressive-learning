// rust02: the borrow rules, one case at a time.
// Build with --cfg mutmut or --cfg scope to see the errors.
fn main() {
    // two-phase borrow: v.push(v.len()) is accepted
    let mut v = vec![10, 20];
    v.push(v.len());
    println!("two-phase  : {:?}", v);

    // non-lexical lifetimes: r's borrow ends at its last use
    let mut s = String::from("hi");
    let r = &s;
    println!("shared     : {}", r);
    s.push('!'); // fine: r is not used after this point
    println!("after push : {}", s);

    // two mutable borrows at once: E0499
    #[cfg(mutmut)]
    {
        let m1 = &mut s;
        let m2 = &mut s;
        m1.push('?');
        m2.push('?');
    }

    // reference outlives its referent: E0597
    #[cfg(scope)]
    {
        let r;
        {
            let x = 5;
            r = &x;
        }
        println!("r = {}", r);
    }
}
