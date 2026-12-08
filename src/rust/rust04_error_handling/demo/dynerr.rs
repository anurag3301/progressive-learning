// dynerr.rs: the quick way. Box<dyn Error> plus ?, and main returning Result.
use std::error::Error;
use std::fs;

fn read_port(path: &str) -> Result<u16, Box<dyn Error>> {
    let text = fs::read_to_string(path)?; // io::Error -> Box<dyn Error>
    let line = text
        .lines()
        .find(|l| l.trim_start().starts_with("port"))
        .ok_or("no port line")?; // &str -> Box<dyn Error>
    let value = line.split_once('=').ok_or("no '=' after port")?.1.trim();
    Ok(value.parse::<u16>()?) // ParseIntError -> Box<dyn Error>
}

fn main() -> Result<(), Box<dyn Error>> {
    let path = std::env::args().nth(1).unwrap_or_else(|| "good.conf".to_string());
    let port = read_port(&path)?;
    println!("port = {port}");
    Ok(())
}
