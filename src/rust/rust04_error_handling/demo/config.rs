// config.rs: a small config-file parser with its own error type (std only).
// Format: "key = value" lines, '#' comments. Keys: name, port, workers, verbose.
use std::error::Error;
use std::fmt;
use std::fs;
use std::io;
use std::num::ParseIntError;
use std::process::ExitCode;
use std::str::ParseBoolError;

#[derive(Debug)]
struct Config {
    name: String,
    port: u16,
    workers: u32,
    verbose: bool,
}

#[derive(Debug)]
enum ConfigError {
    Io { path: String, source: io::Error },
    Syntax { line: usize, text: String },
    BadNumber { line: usize, key: String, source: ParseIntError },
    BadBool { line: usize, source: ParseBoolError },
    UnknownKey { line: usize, key: String },
    Missing(&'static str),
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            ConfigError::Io { path, .. } => write!(f, "cannot read {path}"),
            ConfigError::Syntax { line, text } => write!(f, "line {line}: expected key = value, got {text:?}"),
            ConfigError::BadNumber { line, key, .. } => write!(f, "line {line}: bad number for {key}"),
            ConfigError::BadBool { line, .. } => write!(f, "line {line}: bad value for verbose"),
            ConfigError::UnknownKey { line, key } => write!(f, "line {line}: unknown key {key:?}"),
            ConfigError::Missing(key) => write!(f, "missing key {key:?}"),
        }
    }
}

impl Error for ConfigError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            ConfigError::Io { source, .. } => Some(source),
            ConfigError::BadNumber { source, .. } => Some(source),
            ConfigError::BadBool { source, .. } => Some(source),
            _ => None,
        }
    }
}

fn parse(text: &str) -> Result<Config, ConfigError> {
    let (mut name, mut port, mut workers, mut verbose) = (None, None, None, false);
    for (i, raw) in text.lines().enumerate() {
        let line = i + 1;
        let s = raw.trim();
        if s.is_empty() || s.starts_with('#') {
            continue;
        }
        let (key, value) = s
            .split_once('=')
            .ok_or_else(|| ConfigError::Syntax { line, text: s.to_string() })?;
        let (key, value) = (key.trim(), value.trim());
        let bad = |source| ConfigError::BadNumber { line, key: key.to_string(), source };
        match key {
            "name" => name = Some(value.to_string()),
            "port" => port = Some(value.parse::<u16>().map_err(bad)?),
            "workers" => workers = Some(value.parse::<u32>().map_err(bad)?),
            "verbose" => {
                verbose = value.parse().map_err(|source| ConfigError::BadBool { line, source })?
            }
            _ => return Err(ConfigError::UnknownKey { line, key: key.to_string() }),
        }
    }
    Ok(Config {
        name: name.ok_or(ConfigError::Missing("name"))?,
        port: port.ok_or(ConfigError::Missing("port"))?,
        workers: workers.unwrap_or(1),
        verbose,
    })
}

fn load(path: &str) -> Result<Config, ConfigError> {
    let text = fs::read_to_string(path)
        .map_err(|source| ConfigError::Io { path: path.to_string(), source })?;
    parse(&text)
}

fn report(e: &dyn Error) {
    eprintln!("error: {e}");
    let mut cur = e.source();
    while let Some(cause) = cur {
        eprintln!("  caused by: {cause}");
        cur = cause.source();
    }
}

fn main() -> ExitCode {
    let path = std::env::args().nth(1).unwrap_or_else(|| "good.conf".to_string());
    match load(&path) {
        Ok(cfg) => {
            println!("{cfg:?}");
            println!("{} listens on {} with {} workers", cfg.name, cfg.port, cfg.workers);
            if cfg.verbose {
                println!("verbose logging on");
            }
            ExitCode::SUCCESS
        }
        Err(e) => {
            report(&e);
            ExitCode::from(2)
        }
    }
}
