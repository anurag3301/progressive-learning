// basics.rs: Result values, matching, sizes, and what unwrap does on Err.
use std::error::Error;
use std::mem::size_of;
use std::num::ParseIntError;

fn main() {
    println!("{:?}", "8080".parse::<u16>());
    println!("{:?}", "80800".parse::<u16>());
    println!("{:?}", "eighty".parse::<u16>());
    println!("{:?}", "".parse::<u16>());

    match "80800".parse::<u16>() {
        Ok(port) => println!("port {port}"),
        Err(e) => println!("error: {e}"),          // Display, for humans
    }
    let port = "eighty".parse::<u16>().unwrap_or(80);
    println!("unwrap_or(80) -> {port}");

    println!("size_of Result<u16, ParseIntError>      = {}", size_of::<Result<u16, ParseIntError>>());
    println!("size_of Result<u64, std::io::Error>     = {}", size_of::<Result<u64, std::io::Error>>());
    println!("size_of std::io::Error                  = {}", size_of::<std::io::Error>());
    println!("size_of Box<dyn Error>                  = {}", size_of::<Box<dyn Error>>());
    println!("size_of Result<(), Box<dyn Error>>      = {}", size_of::<Result<(), Box<dyn Error>>>());

    let p: u16 = "80800".parse().unwrap();       // panics: Err is not a u16
    println!("never printed {p}");
}
