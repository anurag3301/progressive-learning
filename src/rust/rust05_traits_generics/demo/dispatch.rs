// dispatch.rs: the same call, static and dynamic, compiled to assembly with -O.
use std::f64::consts::PI;

pub trait Shape {
    fn area(&self) -> f64;
}

pub struct Circle {
    pub r: f64,
}

impl Shape for Circle {
    fn area(&self) -> f64 {
        PI * self.r * self.r
    }
}

// static: the type is known, so area() is inlined
#[no_mangle]
pub fn area_static(c: &Circle) -> f64 {
    c.area()
}

// dynamic: the type is unknown here, so the call goes through the vtable
#[no_mangle]
pub fn area_dyn(s: &dyn Shape) -> f64 {
    s.area()
}

// making a &dyn Shape from a &Circle makes the compiler emit Circle's vtable
#[no_mangle]
pub fn as_dyn(c: &Circle) -> &dyn Shape {
    c
}
