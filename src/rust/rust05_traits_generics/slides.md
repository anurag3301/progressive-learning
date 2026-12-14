<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```<lang> file   source file (the word after the language is the file name)
  ```sh            commands to type
  ```output        what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with `rustc` and, for the last demo, `g++`. These outputs come from **rustc 1.75** and **g++ 13.3** on a small VPS (Ubuntu 24.04, x86-64). Standard library only: no Cargo, no crates.

```sh
rustc --version
g++ --version | head -1
```

```output
rustc 1.75.0 (82e1608df 2023-12-21) (built from a source tarball)
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Some compiles fail **on purpose**: their error message is the point.

---

## One trait, two types, both dispatch styles

`area` is required, `name` is provided (Rect keeps the default). `describe` is generic (static dispatch); `describe_dyn` takes `&dyn Shape` (dynamic dispatch).

```rust shapes.rs
// shapes.rs: one trait, two types, a default method, and both dispatch styles.
use std::f64::consts::PI;
use std::mem::size_of;

trait Shape {
    fn area(&self) -> f64; // required
    fn name(&self) -> String {
        // provided (default)
        String::from("shape")
    }
}

struct Circle {
    r: f64,
}
struct Rect {
    w: f64,
    h: f64,
}

impl Shape for Circle {
    fn area(&self) -> f64 {
        PI * self.r * self.r
    }
    fn name(&self) -> String {
        format!("circle r={}", self.r)
    }
}

impl Shape for Rect {
    fn area(&self) -> f64 {
        self.w * self.h
    } // keeps the default name()
}

// static dispatch: one copy of this function per T (monomorphization)
fn describe<T: Shape>(s: &T) -> String {
    format!("{} has area {:.2}", s.name(), s.area())
}

// dynamic dispatch: one copy; the call goes through a vtable
fn describe_dyn(s: &dyn Shape) -> String {
    format!("{} has area {:.2}", s.name(), s.area())
}

fn main() {
    let c = Circle { r: 1.0 };
    let r = Rect { w: 2.0, h: 3.0 };
    println!("{}", describe(&c));
    println!("{}", describe(&r));
    println!("{}", describe_dyn(&c));

    // one Vec holds different types only behind a pointer to dyn Shape
    let all: Vec<Box<dyn Shape>> = vec![Box::new(c), Box::new(r), Box::new(Circle { r: 0.5 })];
    let total: f64 = all.iter().map(|s| s.area()).sum();
    println!("{} shapes, total area {:.2}", all.len(), total);

    println!("size_of &Circle        = {}", size_of::<&Circle>());
    println!("size_of &dyn Shape     = {}", size_of::<&dyn Shape>());
    println!("size_of Box<dyn Shape> = {}", size_of::<Box<dyn Shape>>());
}
```

---

## Run it

```sh
rustc -O --edition 2021 shapes.rs -o shapes
./shapes
```

```output
circle r=1 has area 3.14
shape has area 6.00
circle r=1 has area 3.14
3 shapes, total area 9.93
size_of &Circle        = 8
size_of &dyn Shape     = 16
size_of Box<dyn Shape> = 16
```

- `Rect` printed **shape**: the default `name()`.
- One `Vec<Box<dyn Shape>>` holds circles and a rect together.
- `&dyn Shape` is **16 bytes**: a data pointer plus a vtable pointer (a fat pointer).

---

## Traits across types

A std trait (`Display`) for our type, and our trait for a std type (a tuple). `impl Trait` in argument position and a `where` clause are two more ways to write a bound.

```rust extend.rs
// extend.rs: implement a std trait for our type, and our trait for a std type.
use std::fmt;

trait Shape {
    fn area(&self) -> f64;
}

struct Circle {
    r: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
}

// a std trait for our type: now println!("{}") works on Circle
impl fmt::Display for Circle {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "Circle(r={})", self.r)
    }
}

// our trait for a type we did not write: a (w, h) tuple is a rectangle
impl Shape for (f64, f64) {
    fn area(&self) -> f64 {
        self.0 * self.1
    }
}

// impl Trait in argument position: short for a generic <T: Shape + Display>
fn report(s: &(impl Shape + fmt::Display)) {
    println!("{s}: area {:.2}", s.area());
}

// the same bound written with a where clause
fn sum_areas<T>(xs: &[T]) -> f64
where
    T: Shape,
{
    xs.iter().map(|s| s.area()).sum()
}

fn main() {
    report(&Circle { r: 2.0 });
    println!("tuple area: {}", (2.0, 4.5).area());
    println!("sum: {}", sum_areas(&[(1.0, 2.0), (3.0, 4.0)]));
}
```

```sh
rustc -O --edition 2021 extend.rs -o extend
./extend
```

```output
Circle(r=2): area 12.57
tuple area: 9
sum: 14
```

---

## The orphan rule

A std trait for a std type is refused: the trait or the type must be defined in your crate. Wrap the type in a newtype instead.

```rust orphan.rs
// orphan.rs: a std trait for a std type is not allowed here (the orphan rule).
use std::fmt;

impl fmt::Display for Vec<f64> {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{} numbers", self.len())
    }
}

fn main() {}
```

```sh
rustc --edition 2021 orphan.rs
```

```output
error[E0117]: only traits defined in the current crate can be implemented for types defined outside of the crate
 --> orphan.rs:4:1
  |
4 | impl fmt::Display for Vec<f64> {
  | ^^^^^^^^^^^^^^^^^^^^^^--------
  | |                     |
  | |                     `Vec` is not defined in the current crate
  | impl doesn't use only types from inside the current crate
  |
  = note: define and implement a trait or new type instead
```

---

## A bound is checked at the call

```rust bound_err.rs
// bound_err.rs: calling a generic function with a type that lacks the trait.
trait Shape {
    fn area(&self) -> f64;
}
struct Circle {
    r: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
}
struct Triangle {
    b: f64,
    h: f64,
} // no impl Shape

fn describe<T: Shape>(s: &T) -> f64 {
    s.area()
}

fn main() {
    let c = Circle { r: 1.0 };
    let t = Triangle { b: 2.0, h: 3.0 };
    println!("{}", describe(&c));
    println!("{} {}", describe(&t), t.b * t.h);
}
```

```sh
rustc --edition 2021 bound_err.rs
```

```output
error[E0277]: the trait bound `Triangle: Shape` is not satisfied
  --> bound_err.rs:26:32
   |
26 |     println!("{} {}", describe(&t), t.b * t.h);
   |                       -------- ^^ the trait `Shape` is not implemented for `Triangle`
   |                       |
   |                       required by a bound introduced by this call
   |
   = help: the trait `Shape` is implemented for `Circle`
note: required by a bound in `describe`
  --> bound_err.rs:18:16
   |
18 | fn describe<T: Shape>(s: &T) -> f64 {
   |                ^^^^^ required by this bound in `describe`
```

- The error names the caller's type and the bound in the signature; the body of `describe` is not involved.

---

## ... and in the body

No caller is needed: a generic body may only use what its bounds promise. (C++ concepts constrain callers; a template body is still checked per instantiation.)

```rust body_err.rs
// body_err.rs: a generic body may only use what its bounds promise.
trait Shape {
    fn area(&self) -> f64;
}

fn bigger<T: Shape>(a: &T, b: &T) -> f64 {
    if a.area() > b.area() {
        a.perimeter()
    } else {
        b.area()
    }
}

fn main() {}
```

```sh
rustc --edition 2021 body_err.rs
```

```output
error[E0599]: no method named `perimeter` found for reference `&T` in the current scope
 --> body_err.rs:8:11
  |
8 |         a.perimeter()
  |           ^^^^^^^^^ method not found in `&T`
```

---

## Monomorphization: one copy per type

```rust mono.rs
// mono.rs: a generic function becomes one machine-code copy per type it is used with.
trait Shape {
    fn area(&self) -> f64;
}
struct Circle {
    r: f64,
}
struct Rect {
    w: f64,
    h: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
}
impl Shape for Rect {
    fn area(&self) -> f64 {
        self.w * self.h
    }
}

#[inline(never)]
fn total<T: Shape>(xs: &[T]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

#[inline(never)]
fn total_dyn(xs: &[&dyn Shape]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn main() {
    let cs = [Circle { r: 1.0 }, Circle { r: 2.0 }];
    let rs = [Rect { w: 1.0, h: 2.0 }];
    let mixed: [&dyn Shape; 2] = [&cs[0], &rs[0]];
    println!("{:.3} {:.3} {:.3}", total(&cs), total(&rs), total_dyn(&mixed));
}
```

```sh
rustc -O --edition 2021 -C symbol-mangling-version=v0 mono.rs -o mono
./mono
nm -C mono | grep total
```

```output
15.708 2.000 5.142
```

```output
0000000000008ad0 t mono::total::<mono::Rect>
0000000000008af0 t mono::total::<mono::Circle>
0000000000008b30 t mono::total_dyn
```

- Two copies of the generic `total` (Rect and Circle), one `total_dyn`.
- `-C symbol-mangling-version=v0` keeps the type parameters in the demangled names.

---

## Static call vs vtable call, in assembly

```rust dispatch.rs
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
```

```sh
rustc -O --edition 2021 --crate-type=lib --emit asm -C llvm-args=-x86-asm-syntax=intel dispatch.rs -o dispatch.s
grep -vE '^\s*\.(cfi|p2align|type|size|globl|section|file|ident|text)|^\.Lfunc_end' dispatch.s
```

(trimmed: the output is shown in full except blank lines)

```output
	.intel_syntax noprefix
_ZN4core3ptr37drop_in_place$LT$dispatch..Circle$GT$17h6f742bd010cddb24E:
	ret
.LCPI1_0:
	.quad	0x400921fb54442d18
area_static:
	movsd	xmm1, qword ptr [rdi]
	movsd	xmm0, qword ptr [rip + .LCPI1_0]
	mulsd	xmm0, xmm1
	mulsd	xmm0, xmm1
	ret
area_dyn:
	jmp	qword ptr [rsi + 24]
as_dyn:
	mov	rax, rdi
	lea	rdx, [rip + .L__unnamed_1]
	ret
.L__unnamed_1:
	.quad	_ZN4core3ptr37drop_in_place$LT$dispatch..Circle$GT$17h6f742bd010cddb24E
	.asciz	"\b\000\000\000\000\000\000\000\b\000\000\000\000\000\000"
	.quad	area_static
```

- `area_static`: `area` is inlined (two `mulsd`).
- `area_dyn`: one `jmp` through `[rsi + 24]`; `rsi` is the vtable half of the fat pointer.
- The vtable `.L__unnamed_1`: `drop_in_place`, size 8 and align 8 (the `\b` bytes), then `area`, which LLVM merged with `area_static`. This layout is a rustc implementation detail.

---

## Object safety

A method returning `Self` cannot go in a vtable: the size of the result is unknown behind `dyn`.

```rust objsafe.rs
// objsafe.rs: a trait with a method returning Self cannot be used as dyn.
trait Shape {
    fn area(&self) -> f64;
    fn scaled(&self, k: f64) -> Self;
}
struct Circle {
    r: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
    fn scaled(&self, k: f64) -> Self {
        Circle { r: self.r * k }
    }
}

fn main() {
    let c = Circle { r: 1.0 };
    let s: &dyn Shape = &c;
    println!("{}", s.area());
}
```

```sh
rustc --edition 2021 objsafe.rs 2>&1 | head -18
```

```output
error[E0038]: the trait `Shape` cannot be made into an object
  --> objsafe.rs:20:12
   |
20 |     let s: &dyn Shape = &c;
   |            ^^^^^^^^^^ `Shape` cannot be made into an object
   |
note: for a trait to be "object safe" it needs to allow building a vtable to allow the call to be resolvable dynamically; for more information visit <https://doc.rust-lang.org/reference/items/traits.html#object-safety>
  --> objsafe.rs:4:33
   |
2  | trait Shape {
   |       ----- this trait cannot be made into an object...
3  |     fn area(&self) -> f64;
4  |     fn scaled(&self, k: f64) -> Self;
   |                                 ^^^^ ...because method `scaled` references the `Self` type in its return type
   = help: consider moving `scaled` to another trait
   = help: only type `Circle` implements the trait, consider using it directly instead
```

---

## The fix: where Self: Sized

The method stays callable on concrete types and is left out of the vtable. Newer Rust docs call this property *dyn compatibility*.

```rust fixsafe.rs
// fixsafe.rs: `where Self: Sized` keeps scaled() but leaves it out of the vtable.
trait Shape {
    fn area(&self) -> f64;
    fn scaled(&self, k: f64) -> Self
    where
        Self: Sized;
}
struct Circle {
    r: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
    fn scaled(&self, k: f64) -> Self {
        Circle { r: self.r * k }
    }
}

fn main() {
    let c = Circle { r: 1.0 }.scaled(2.0); // fine on the concrete type
    let s: &dyn Shape = &c; // and the trait can be used as dyn again
    println!("area {:.3}", s.area());
}
```

```sh
rustc -O --edition 2021 fixsafe.rs -o fixsafe
./fixsafe
```

```output
area 12.566
```

---

## What a vtable call costs

```rust bench.rs
// bench.rs: sum the areas of 1,000,000 circles: generic, &dyn, and Box<dyn>.
use std::hint::black_box;
use std::time::Instant;

trait Shape {
    fn area(&self) -> f64;
}
struct Circle {
    r: f64,
}
impl Shape for Circle {
    fn area(&self) -> f64 {
        3.14159 * self.r * self.r
    }
}

fn total<T: Shape>(xs: &[T]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn total_dyn(xs: &[&dyn Shape]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn total_box(xs: &[Box<dyn Shape>]) -> f64 {
    xs.iter().map(|s| s.area()).sum()
}

fn main() {
    const N: usize = 1_000_000;
    let plain: Vec<Circle> = (0..N).map(|i| Circle { r: (i % 100) as f64 }).collect();
    let boxed: Vec<Box<dyn Shape>> = (0..N)
        .map(|i| Box::new(Circle { r: (i % 100) as f64 }) as Box<dyn Shape>)
        .collect();
    // same circles as `plain`, seen through &dyn: only the call is dynamic
    let refs: Vec<&dyn Shape> = plain.iter().map(|c| c as &dyn Shape).collect();
    for round in 0..5 {
        let t = Instant::now();
        let a = total(black_box(&plain));
        let ts = t.elapsed();
        let t = Instant::now();
        let b = total_dyn(black_box(&refs));
        let td = t.elapsed();
        let t = Instant::now();
        let c = total_box(black_box(&boxed));
        let tb = t.elapsed();
        println!(
            "round {round}: static {:6.3} ms  &dyn {:6.3} ms  Box<dyn> {:6.3} ms  same sum: {}",
            ts.as_secs_f64() * 1e3,
            td.as_secs_f64() * 1e3,
            tb.as_secs_f64() * 1e3,
            a == b && b == c
        );
    }
}
```

```sh
rustc -O --edition 2021 bench.rs -o bench
./bench
```

```output
round 0: static  7.969 ms  &dyn 15.409 ms  Box<dyn> 19.614 ms  same sum: true
round 1: static  4.945 ms  &dyn 15.222 ms  Box<dyn> 28.999 ms  same sum: true
round 2: static  7.297 ms  &dyn 18.294 ms  Box<dyn> 20.064 ms  same sum: true
round 3: static  4.883 ms  &dyn 14.497 ms  Box<dyn> 19.858 ms  same sum: true
round 4: static  4.744 ms  &dyn 16.302 ms  Box<dyn> 31.568 ms  same sum: true
```

- Measured on a small VPS (2 vCPU, noisy): generic about 5-8 ms, `&dyn` about 14-18 ms, `Box<dyn>` about 20-32 ms.
- `&dyn` walks the same circles in the same order: the gap is the indirect call and the inlining it blocks.
- `Box<dyn>` adds one heap allocation per element, so the loop also chases pointers.

---

## The same two styles in C++

```cpp compare.cpp
// compare.cpp: the C++ way to get both dispatch styles: a concept and a virtual base.
#include <concepts>
#include <cstdio>
#include <memory>
#include <vector>

// static: a concept checks the shape of T, the template is instantiated per type
template <typename T>
concept Shape = requires(const T& s) {
    { s.area() } -> std::convertible_to<double>;
};

struct Circle {
    double r;
    double area() const { return 3.14159 * r * r; }
};

template <Shape T>
double describe(const T& s) { return s.area(); }

// dynamic: a separate base class, and every type must inherit from it
struct ShapeBase {
    virtual ~ShapeBase() = default;
    virtual double area() const = 0;
};

struct VCircle : ShapeBase {
    double r;
    explicit VCircle(double r) : r(r) {}
    double area() const override { return 3.14159 * r * r; }
};

int main() {
    std::printf("%.3f\n", describe(Circle{1.0}));
    std::vector<std::unique_ptr<ShapeBase>> all;
    all.push_back(std::make_unique<VCircle>(2.0));
    std::printf("%.3f\n", all[0]->area());
    std::printf("sizeof(Circle)=%zu sizeof(VCircle)=%zu\n", sizeof(Circle), sizeof(VCircle));
}
```

```sh
g++ -std=c++20 -O2 -Wall compare.cpp -o compare
./compare
```

```output
3.142
12.566
sizeof(Circle)=8 sizeof(VCircle)=16
```

- C++ needs two mechanisms: a concept (static) and a base class (dynamic).
- `VCircle` carries its own vptr (16 bytes); a Rust `Circle` stays 8 bytes and the `&dyn` reference carries the vtable pointer.

---

## Cheat sheet

- `trait T { fn req(&self); fn prov(&self) { ... } }`: required and provided methods.
- `impl T for Type { ... }`: a separate block; the trait or the type must be local (orphan rule).
- `fn f<X: T>(x: &X)`, `fn f(x: &impl T)`, `where X: T`: the same static bound, three spellings.
- Bounds are checked at every call and in the generic body itself.
- Generics are monomorphized: one copy per type (see it with `nm -C` and v0 mangling).
- `&dyn T` / `Box<dyn T>`: a 16-byte fat pointer, data + vtable (drop, size, align, methods).
- A dyn call is an indirect jump that blocks inlining: 2-3x slower here for a tiny method.
- Methods returning `Self`, or generic methods: add `where Self: Sized` to keep `dyn T` usable.

Next: **rust06_smart_pointers**, Box, Rc, Arc, RefCell and Weak.
