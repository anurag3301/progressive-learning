//! Trace output for DSA demos: one `TRACE {json}` line per step, replayed by
//! algo.py in the video. Include it from a demo with
//!
//!     #[path = "../../_common/trace.rs"]
//!     mod trace;
//!     use trace::Tracer;
//!
//! A Tracer is a no-op unless enabled, so the same code is benchmarked silently.
#![allow(dead_code)]

pub struct Tracer {
    pub on: bool,
}

impl Tracer {
    pub fn new() -> Self {
        Tracer { on: std::env::var_os("NO_TRACE").is_none() }
    }
    pub fn off() -> Self {
        Tracer { on: false }
    }
    fn emit(&self, body: String) {
        if self.on {
            println!("TRACE {{{}}}", body);
        }
    }
    /// compared slots i and j (j is optional for "looked at i")
    pub fn cmp(&self, i: usize, j: usize) {
        self.emit(format!("\"op\":\"cmp\",\"i\":{},\"j\":{}", i, j));
    }
    pub fn look(&self, i: usize) {
        self.emit(format!("\"op\":\"cmp\",\"i\":{}", i));
    }
    pub fn swap(&self, i: usize, j: usize) {
        self.emit(format!("\"op\":\"swap\",\"i\":{},\"j\":{}", i, j));
    }
    pub fn set<V: std::fmt::Display>(&self, i: usize, v: V) {
        self.emit(format!("\"op\":\"set\",\"i\":{},\"v\":{}", i, v));
    }
    /// a named index (lo, hi, i, j, top, head...) now points at slot i
    pub fn ptr(&self, name: &str, i: usize) {
        self.emit(format!("\"op\":\"ptr\",\"name\":\"{}\",\"i\":{}", name, i));
    }
    /// tag: done | pivot | active | dim | base
    pub fn mark(&self, i: usize, tag: &str) {
        self.emit(format!("\"op\":\"mark\",\"i\":{},\"tag\":\"{}\"", i, tag));
    }
    pub fn note(&self, text: &str) {
        self.emit(format!("\"op\":\"note\",\"text\":\"{}\"", text.replace('"', "'")));
    }
}
