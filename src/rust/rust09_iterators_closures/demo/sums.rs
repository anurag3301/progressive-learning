// sums.rs: the same work as a chain and as loops, for comparing assembly (rust09).
#[no_mangle]
#[inline(never)]
pub fn sum_chain(v: &[u32]) -> u32 {
    v.iter().filter(|x| *x % 2 == 0).map(|x| x.wrapping_mul(3)).fold(0, u32::wrapping_add)
}

#[no_mangle]
#[inline(never)]
pub fn sum_loop(v: &[u32]) -> u32 {
    let mut total = 0u32;
    for i in 0..v.len() {
        if v[i] % 2 == 0 {
            total = total.wrapping_add(v[i].wrapping_mul(3));
        }
    }
    total
}

#[no_mangle]
#[inline(never)]
pub fn dot_index(a: &[u32], b: &[u32]) -> u32 {
    let mut total = 0u32;
    for i in 0..a.len() {
        total = total.wrapping_add(a[i].wrapping_mul(b[i])); // b[i] may be out of bounds
    }
    total
}

#[no_mangle]
#[inline(never)]
pub fn dot_zip(a: &[u32], b: &[u32]) -> u32 {
    a.iter().zip(b).fold(0, |t, (x, y)| t.wrapping_add(x.wrapping_mul(*y)))
}
