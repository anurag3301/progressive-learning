// orphan.rs: a std trait for a std type is not allowed here (the orphan rule).
use std::fmt;

impl fmt::Display for Vec<f64> {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{} numbers", self.len())
    }
}

fn main() {}
