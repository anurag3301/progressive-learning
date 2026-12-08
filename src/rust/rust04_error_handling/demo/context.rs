// context.rs: a hand-written imitation of anyhow's .context(), std only.
// (The real crates were not used: the VPS builds offline.)
use std::error::Error;
use std::fmt;
use std::fs;

type BoxError = Box<dyn Error + Send + Sync + 'static>;

#[derive(Debug)]
struct WithContext {
    msg: String,
    source: BoxError,
}

impl fmt::Display for WithContext {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        f.write_str(&self.msg)
    }
}

impl Error for WithContext {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        Some(self.source.as_ref())
    }
}

trait Context<T> {
    fn context(self, msg: impl Into<String>) -> Result<T, BoxError>;
}

impl<T, E: Into<BoxError>> Context<T> for Result<T, E> {
    fn context(self, msg: impl Into<String>) -> Result<T, BoxError> {
        self.map_err(|e| Box::new(WithContext { msg: msg.into(), source: e.into() }) as BoxError)
    }
}

fn read_port(path: &str) -> Result<u16, BoxError> {
    let text = fs::read_to_string(path).context(format!("reading {path}"))?;
    let line = text.lines().find(|l| l.trim_start().starts_with("port")).ok_or("no port line")?;
    let value = line.split_once('=').ok_or("no '=' after port")?.1.trim();
    value.parse::<u16>().context(format!("parsing port value {value:?}"))
}

fn main() {
    let path = std::env::args().nth(1).unwrap_or_else(|| "good.conf".to_string());
    match read_port(&path).context("loading the server config") {
        Ok(port) => println!("port = {port}"),
        Err(e) => {
            eprintln!("Error: {e}");
            let mut cur = e.source();
            if cur.is_some() {
                eprintln!("\nCaused by:");
            }
            let mut i = 0;
            while let Some(cause) = cur {
                eprintln!("    {i}: {cause}");
                cur = cause.source();
                i += 1;
            }
            std::process::exit(1);
        }
    }
}
