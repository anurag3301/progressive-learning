// dsa05: a hash table with open addressing and linear probing, written from scratch
// and traced, then measured against std's HashMap.
// Modes: probe | load | badhash | std | time
//   rustc -O --edition 2021 hash.rs -o hash && ./hash probe
#[path = "../../_common/trace.rs"]
mod trace;
use std::collections::HashMap;
use std::hash::{BuildHasherDefault, Hasher};
use std::hint::black_box;
use std::time::Instant;
use trace::Tracer;

// ---------------------------------------------------------------- hash functions
#[derive(Clone, Copy)]
enum Hash {
    Mod, // k % cap: easy to follow by hand, terrible on patterned keys
    Fib, // Fibonacci hashing: multiply by 2^64 / golden ratio, keep the top bits
}

fn home(h: Hash, k: u64, cap: usize) -> usize {
    match h {
        Hash::Mod => (k % cap as u64) as usize,
        Hash::Fib => {
            let bits = cap.trailing_zeros(); // cap is a power of two
            (k.wrapping_mul(0x9E37_79B9_7F4A_7C15) >> (64 - bits)) as usize
        }
    }
}

// ---------------------------------------------------------------- the table
#[derive(Clone, Copy, PartialEq)]
enum Slot {
    Empty,
    Tomb, // deleted: a lookup must keep probing past it
    Full(u64, u64),
}

struct Table {
    slots: Vec<Slot>,
    len: usize,  // Full slots
    used: usize, // Full + Tomb slots (both lengthen probe sequences)
    hash: Hash,
    tr: Tracer,
}

impl Table {
    fn new(cap: usize, hash: Hash, tr: Tracer) -> Self {
        Table { slots: vec![Slot::Empty; cap], len: 0, used: 0, hash, tr }
    }
    fn cap(&self) -> usize {
        self.slots.len()
    }

    // Find the slot holding k, or None. Also returns the number of probes.
    fn find(&self, k: u64) -> (Option<usize>, usize) {
        let mask = self.cap() - 1;
        let mut i = home(self.hash, k, self.cap());
        let mut probes = 0;
        loop {
            probes += 1;
            if self.tr.on {
                self.tr.ptr("probe", i);
                self.tr.look(i);
            }
            match self.slots[i] {
                Slot::Empty => return (None, probes), // k would have been here
                Slot::Full(key, _) if key == k => return (Some(i), probes),
                _ => i = (i + 1) & mask, // occupied by another key, or a tombstone
            }
        }
    }

    fn get(&self, k: u64) -> Option<u64> {
        match self.find(k).0 {
            Some(i) => match self.slots[i] {
                Slot::Full(_, v) => Some(v),
                _ => None,
            },
            None => None,
        }
    }

    fn insert(&mut self, k: u64, v: u64) {
        let mask = self.cap() - 1;
        let mut i = home(self.hash, k, self.cap());
        let mut tomb = None; // first tombstone seen: reuse it if k is new
        loop {
            if self.tr.on {
                self.tr.ptr("probe", i);
                self.tr.look(i);
            }
            match self.slots[i] {
                Slot::Full(key, _) if key == k => {
                    self.slots[i] = Slot::Full(k, v); // update in place
                    return;
                }
                Slot::Full(..) => {}
                Slot::Tomb => {
                    if tomb.is_none() {
                        tomb = Some(i);
                    }
                }
                Slot::Empty => break,
            }
            i = (i + 1) & mask;
        }
        let at = match tomb {
            Some(t) => t, // reusing a tombstone: the load does not change
            None => {
                // a fresh slot: keep the load (Full + Tomb) at or below 3/4
                if (self.used + 1) * 4 > self.cap() * 3 {
                    self.grow();
                    if self.tr.on {
                        self.tr.note(&format!("retry insert {} in {} slots", k, self.cap()));
                    }
                    return self.insert(k, v);
                }
                self.used += 1;
                i
            }
        };
        self.slots[at] = Slot::Full(k, v);
        self.len += 1;
        if self.tr.on {
            self.tr.set(at, k);
            self.tr.mark(at, "base");
        }
    }

    fn remove(&mut self, k: u64) -> Option<u64> {
        let (at, _) = self.find(k);
        let i = at?;
        let old = self.slots[i];
        self.slots[i] = Slot::Tomb; // not Empty: that would cut other keys' probe paths
        self.len -= 1;
        self.tr.set(i, "\"DEL\"");
        self.tr.mark(i, "dim");
        match old {
            Slot::Full(_, v) => Some(v),
            _ => None,
        }
    }

    // Double the slots and re-insert every live key; tombstones are dropped.
    fn grow(&mut self) {
        if self.tr.on {
            self.tr.note(&format!("grow: {} -> {} slots, rehash", self.cap(), self.cap() * 2));
        }
        let new_cap = self.cap() * 2;
        let old = std::mem::replace(&mut self.slots, vec![Slot::Empty; new_cap]);
        let mask = self.cap() - 1;
        self.len = 0;
        self.used = 0;
        for (j, s) in old.iter().enumerate() {
            if let Slot::Full(k, v) = *s {
                let mut i = home(self.hash, k, self.cap());
                while self.slots[i] != Slot::Empty {
                    i = (i + 1) & mask;
                }
                self.slots[i] = Slot::Full(k, v);
                self.len += 1;
                self.used += 1;
                if self.tr.on {
                    self.tr.look(j); // read from the old table (slot j)
                    self.tr.set(i, k); // write into the new table (slot i)
                }
            }
        }
    }

    fn show(&self) -> String {
        let cells: Vec<String> = self
            .slots
            .iter()
            .map(|s| match s {
                Slot::Empty => "·".to_string(),
                Slot::Tomb => "DEL".to_string(),
                Slot::Full(k, _) => k.to_string(),
            })
            .collect();
        format!("[{}]  len={} cap={}", cells.join(" "), self.len, self.cap())
    }
}

// ---------------------------------------------------------------- a small PRNG (no crates)
struct XorShift(u64);
impl XorShift {
    fn next(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        x
    }
}

// ---------------------------------------------------------------- modes
fn probe() {
    let tr = Tracer::new();
    let mut t = Table::new(8, Hash::Mod, tr);
    for k in [12, 20, 5, 28, 14, 3] {
        t.tr.note(&format!("insert {}: {} % 8 = {}", k, k, k % 8));
        t.insert(k, k * 10);
    }
    println!("{}", t.show());
    // a traced lookup: found slots flash green
    fn traced_get(t: &Table, k: u64) {
        let (at, probes) = t.find(k);
        let v = at.map(|i| match t.slots[i] {
            Slot::Full(_, v) => v,
            _ => unreachable!(),
        });
        if let Some(i) = at {
            t.tr.mark(i, "done");
            t.tr.mark(i, "base");
        }
        println!("get({}) = {:?} after {} probes", k, v, probes);
    }
    for k in [28, 36] {
        t.tr.note(&format!("get {}: {} % 8 = {}", k, k, k % 8));
        traced_get(&t, k);
    }
    t.tr.note("remove 20: leave a tombstone");
    t.remove(20);
    println!("{}", t.show());
    t.tr.note("get 28 again: probe past DEL");
    traced_get(&t, 28);
    t.tr.note("insert 21: 21 % 8 = 5, reuse DEL");
    t.insert(21, 210);
    println!("{}", t.show());
    t.tr.note("insert 7: 7 % 8 = 7");
    t.insert(7, 70);
    t.tr.note("done");
    println!("{}", t.show());
}

// Average probes for hits and misses at a given load, vs Knuth's estimates for
// linear probing: hit ~ (1 + 1/(1-a)) / 2, miss ~ (1 + 1/(1-a)^2) / 2.
fn load() {
    let cap = 1 << 16;
    println!("linear probing, {} slots, Fibonacci hash, random keys", cap);
    println!("  load   hit probes (Knuth)   miss probes (Knuth)   longest");
    for a in [0.25, 0.5, 0.75, 0.875, 0.95] {
        let n = (cap as f64 * a) as usize;
        let mut t = Table::new(cap, Hash::Fib, Tracer::off());
        let mut rng = XorShift(0x2545F4914F6CDD1D);
        let mut keys = Vec::with_capacity(n);
        while t.len < n {
            let k = rng.next();
            // insert directly (no grow) so the load is exactly a
            let mut i = home(Hash::Fib, k, cap);
            while t.slots[i] != Slot::Empty {
                i = (i + 1) & (cap - 1);
            }
            t.slots[i] = Slot::Full(k, 0);
            t.len += 1;
            keys.push(k);
        }
        let (mut hit, mut longest) = (0, 0);
        for &k in &keys {
            let p = t.find(k).1;
            hit += p;
            longest = longest.max(p);
        }
        let mut miss = 0;
        let m = 100_000;
        for _ in 0..m {
            miss += t.find(rng.next()).1;
        }
        let kh = (1.0 + 1.0 / (1.0 - a)) / 2.0;
        let km = (1.0 + 1.0 / ((1.0 - a) * (1.0 - a))) / 2.0;
        println!(
            "  {:>5.3}  {:>6.2} ({:>6.2})      {:>7.2} ({:>7.2})      {:>5}",
            a,
            hit as f64 / n as f64,
            kh,
            miss as f64 / m as f64,
            km,
            longest
        );
    }
}

// Patterned keys: multiples of 1024. k % cap sends them to 4 home slots.
fn badhash() {
    let cap = 4096;
    let n = 1000;
    println!("{} keys 0, 1024, 2048, ... in {} slots (load {:.2})", n, cap, n as f64 / cap as f64);
    for (name, h) in [("k % cap", Hash::Mod), ("Fibonacci", Hash::Fib)] {
        let mut t = Table::new(cap, h, Tracer::off());
        for i in 0..n {
            t.insert(i * 1024, i);
        }
        let mut homes = std::collections::HashSet::new();
        let (mut total, mut longest) = (0, 0);
        for i in 0..n {
            homes.insert(home(h, i * 1024, cap));
            let p = t.find(i * 1024).1;
            total += p;
            longest = longest.max(p);
        }
        println!(
            "  {:<10} distinct home slots {:>4}   avg probes {:>7.2}   longest {:>4}",
            name,
            homes.len(),
            total as f64 / n as f64,
            longest
        );
    }
}

fn std_map() {
    println!("size_of::<HashMap<u64, u64>>() = {} bytes", std::mem::size_of::<HashMap<u64, u64>>());
    println!(
        "size_of::<std::collections::hash_map::RandomState>() = {} bytes",
        std::mem::size_of::<std::collections::hash_map::RandomState>()
    );
    let mut m: HashMap<u64, u64> = HashMap::new();
    println!("new(): capacity {}", m.capacity());
    let mut last = m.capacity();
    for i in 0..300u64 {
        m.insert(i, i);
        if m.capacity() != last {
            println!("  len {:>3}: capacity {:>3} -> {:>3}", m.len(), last, m.capacity());
            last = m.capacity();
        }
    }
    for c in [10, 100, 1000] {
        println!("with_capacity({}).capacity() = {}", c, HashMap::<u64, u64>::with_capacity(c).capacity());
    }
    let a: HashMap<u32, ()> = (1..=8).map(|k| (k, ())).collect();
    let b: HashMap<u32, ()> = (1..=8).map(|k| (k, ())).collect();
    println!("map a keys: {:?}", a.keys().collect::<Vec<_>>());
    println!("map b keys: {:?}", b.keys().collect::<Vec<_>>());
}

// A fast non-cryptographic hasher for u64 keys (std only): one multiply.
#[derive(Default)]
struct MulHasher(u64);
impl Hasher for MulHasher {
    fn write(&mut self, bytes: &[u8]) {
        for &b in bytes {
            self.0 = (self.0.rotate_left(5) ^ b as u64).wrapping_mul(0x9E37_79B9_7F4A_7C15);
        }
    }
    fn write_u64(&mut self, k: u64) {
        self.0 = (self.0.rotate_left(5) ^ k).wrapping_mul(0x9E37_79B9_7F4A_7C15);
    }
    fn finish(&self) -> u64 {
        self.0
    }
}
type MulMap = HashMap<u64, u64, BuildHasherDefault<MulHasher>>;

fn ns(t: Instant, ops: usize) -> f64 {
    t.elapsed().as_nanos() as f64 / ops as f64
}

fn time() {
    println!("ns per operation, random u64 keys (insert n keys, then look each one up)");
    println!("        n   ours insert  ours get   std insert  std get   std+mul insert  std+mul get");
    for n in [1_000usize, 100_000, 1_000_000] {
        let mut rng = XorShift(0x9E3779B97F4A7C15);
        let keys: Vec<u64> = (0..n).map(|_| rng.next()).collect();
        let reps = 3_000_000 / n; // about the same total work per row

        let (mut oi, mut og) = (0.0, 0.0);
        for _ in 0..reps {
            let t0 = Instant::now();
            let mut t = Table::new(16, Hash::Fib, Tracer::off());
            for &k in &keys {
                t.insert(k, k);
            }
            oi += ns(t0, n);
            let t0 = Instant::now();
            let mut s = 0;
            for &k in &keys {
                s += t.get(k).unwrap();
            }
            og += ns(t0, n);
            black_box(s);
        }
        let (mut si, mut sg) = (0.0, 0.0);
        for _ in 0..reps {
            let t0 = Instant::now();
            let mut m: HashMap<u64, u64> = HashMap::new();
            for &k in &keys {
                m.insert(k, k);
            }
            si += ns(t0, n);
            let t0 = Instant::now();
            let mut s = 0u64;
            for &k in &keys {
                s = s.wrapping_add(m[&k]);
            }
            sg += ns(t0, n);
            black_box(s);
        }
        let (mut mi, mut mg) = (0.0, 0.0);
        for _ in 0..reps {
            let t0 = Instant::now();
            let mut m = MulMap::default();
            for &k in &keys {
                m.insert(k, k);
            }
            mi += ns(t0, n);
            let t0 = Instant::now();
            let mut s = 0u64;
            for &k in &keys {
                s = s.wrapping_add(m[&k]);
            }
            mg += ns(t0, n);
            black_box(s);
        }
        let r = reps as f64;
        println!(
            "  {:>7}   {:>9.1}  {:>8.1}   {:>10.1}  {:>7.1}   {:>14.1}  {:>11.1}",
            n,
            oi / r,
            og / r,
            si / r,
            sg / r,
            mi / r,
            mg / r
        );
    }
}

fn main() {
    match std::env::args().nth(1).as_deref() {
        Some("probe") => probe(),
        Some("load") => load(),
        Some("badhash") => badhash(),
        Some("std") => std_map(),
        Some("time") => time(),
        _ => eprintln!("usage: hash probe|load|badhash|std|time"),
    }
}
