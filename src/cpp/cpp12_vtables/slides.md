<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell on x86-64 with g++ (these outputs are from **g++ 13.3** on Ubuntu 24.04). Some slides also use **gdb 15.1**, **pahole 1.25** (package `dwarves`) and **clang 18.1**.

Most programs include this small class hierarchy. Save it as `shapes.h` next to the `.cpp` files.

```cpp shapes.h
// cpp12 running example: a tiny class hierarchy with virtual functions.
#pragma once

struct Shape {
    int id;
    explicit Shape(int i) : id(i) {}
    virtual ~Shape() = default;
    virtual double area() const = 0;                      // pure virtual
    virtual const char* name() const { return "shape"; }
};

struct Circle : Shape {
    double r;
    Circle(int i, double r) : Shape(i), r(r) {}
    double area() const override { return 3.14159 * r * r; }
    const char* name() const override { return "circle"; }
};

struct Square : Shape {
    double s;
    Square(int i, double s) : Shape(i), s(s) {}
    double area() const override { return s * s; }
    // name() is not overridden: Square uses Shape::name
};

struct Disk final : Shape {          // final: nothing can derive from Disk
    double r;
    Disk(int i, double r) : Shape(i), r(r) {}
    double area() const override { return 3.14159 * r * r; }
};
```

---

## sizeof with and without virtual

```cpp sizes.cpp
// sizeof with and without virtual functions (x86-64, Itanium C++ ABI)
#include <cstdio>
#include "shapes.h"

struct Plain   { int id; double area() const { return 0; } };
struct Virt1   { int id; virtual double area() const { return 0; } };
struct Virt5   {
    int id;
    virtual void a() {} virtual void b() {} virtual void c() {}
    virtual void d() {} virtual void e() {}
};

#define SHOW(T) std::printf("%-8s %2zu\n", #T, sizeof(T))

int main() {
    SHOW(Plain);
    SHOW(Virt1);
    SHOW(Virt5);
    SHOW(Shape);
    SHOW(Circle);
    SHOW(Square);
    Circle c(1, 2.0);
    std::printf("offset of id in Circle: %td\n", (char*)&c.id - (char*)&c);
    std::printf("offset of r  in Circle: %td\n", (char*)&c.r - (char*)&c);
}
```

```sh
CXX="g++ -std=c++20 -O2 -Wall -Wextra"
$CXX sizes.cpp -o sizes && ./sizes
```

```output
Plain     4
Virt1    16
Virt5    16
Shape    16
Circle   24
Square   24
offset of id in Circle: 8
offset of r  in Circle: 16
```

- one `virtual` turns a 4-byte struct into 16: an 8-byte hidden pointer (the **vptr**) plus padding
- five virtual functions cost the same as one: the vptr is per object, not per function
- in `Circle`, `id` starts at offset **8**: the vptr takes offset 0

---

## Dynamic dispatch, and the vptr itself

```cpp shapes.cpp
// cpp12: dynamic dispatch on the running example, plus a peek at the vptr.
// Reading the vptr through a void** is NOT portable C++; it is only a look
// at what GCC does on x86-64 (Itanium C++ ABI).
#include <cstdio>
#include "shapes.h"

// the vtable symbols, named by their mangled names (_ZTV = "vtable for")
extern void* vtable_Circle[] asm("_ZTV6Circle");
extern void* vtable_Square[] asm("_ZTV6Square");

void describe(const Shape& s) {             // s.area() is a virtual call
    std::printf("%-6s id=%d area=%.2f\n", s.name(), s.id, s.area());
}

int main() {
    Circle c(1, 2.0);
    Square q(2, 3.0);
    const Shape* shapes[] = {&c, &q};
    for (const Shape* s : shapes) describe(*s);

    void** vp_c = *(void***)&c;             // first 8 bytes of the object
    void** vp_q = *(void***)&q;
    std::printf("vptr(c) = %p = vtable for Circle + %td\n", (void*)vp_c,
                (char*)vp_c - (char*)vtable_Circle);
    std::printf("vptr(q) = %p = vtable for Square + %td\n", (void*)vp_q,
                (char*)vp_q - (char*)vtable_Square);
    Circle c2(3, 1.0);
    std::printf("vptr(c2) == vptr(c): %s\n", *(void***)&c2 == vp_c ? "yes" : "no");
}
```

```sh
$CXX shapes.cpp -o shapes && ./shapes
```

```output
circle id=1 area=12.57
shape  id=2 area=9.00
vptr(c) = 0x5ec0edc64d18 = vtable for Circle + 16
vptr(q) = 0x5ec0edc64d48 = vtable for Square + 16
vptr(c2) == vptr(c): yes
```

- one call site in `describe`, two different `area()`/`name()` functions at run time
- `Square` does not override `name()`, so it prints `shape`
- every vptr points **16 bytes into** its class's vtable, and all circles share the same one (addresses change per run)

---

## GCC's own view of the vtables

`-fdump-lang-class` writes the layout GCC chose to `shapes.cpp.001l.class`.

```sh
g++ -std=c++20 -O2 -fdump-lang-class -c shapes.cpp -o /dev/null
sed -n '/^Vtable for Shape/,/^$/p;/^Vtable for Circle/,/^$/p;/^Vtable for Square/,/^$/p' shapes.cpp.001l.class
```

```output
Vtable for Shape
Shape::_ZTV5Shape: 6 entries
0     (int (*)(...))0
8     (int (*)(...))(& _ZTI5Shape)
16    0
24    0
32    (int (*)(...))__cxa_pure_virtual
40    (int (*)(...))Shape::name

Vtable for Circle
Circle::_ZTV6Circle: 6 entries
0     (int (*)(...))0
8     (int (*)(...))(& _ZTI6Circle)
16    (int (*)(...))Circle::~Circle
24    (int (*)(...))Circle::~Circle
32    (int (*)(...))Circle::area
40    (int (*)(...))Circle::name

Vtable for Square
Square::_ZTV6Square: 6 entries
0     (int (*)(...))0
8     (int (*)(...))(& _ZTI6Square)
16    (int (*)(...))Square::~Square
24    (int (*)(...))Square::~Square
32    (int (*)(...))Square::area
40    (int (*)(...))Shape::name
```

- offset 0: **offset to top**, offset 8: **type info** (for `dynamic_cast` and `typeid`)
- offset 16 is the **address point** the vptr holds: two destructor slots, then `area`, then `name`
- `Shape` is abstract: its `area` slot is `__cxa_pure_virtual`
- `Square`'s `name` slot still points at `Shape::name`

---

## The object layout: one vptr at offset 0

```sh
sed -n '/^Class Circle/,/^$/p' shapes.cpp.001l.class
g++ -std=c++20 -O0 -g shapes.cpp -o shapes_g
pahole -C Shape ./shapes_g
```

```output
Class Circle
   size=24 align=8
   base size=24 base align=8
Circle (0x0x797c6da6e208) 0
    vptr=((& Circle::_ZTV6Circle) + 16)
Shape (0x0x797c6da743c0) 0
      primary-for Circle (0x0x797c6da6e208)
struct Shape {
	void Shape(struct Shape *, const struct Shape  &);

	int ()(void) * *           _vptr.Shape;          /*     0     8 */
	int                        id;                   /*     8     4 */
	void Shape(struct Shape *, int);

	virtual void ~Shape(struct Shape *, int);

	virtual double area(const struct Shape  *);

	virtual const char  * name(const struct Shape  *);

	/* vtable has 2 entries: {
	   [2] = area((null)), 
	   [3] = name((null)), 
	} */
	/* size: 16, cachelines: 1, members: 2 */
	/* padding: 4 */
	/* last cacheline: 16 bytes */
};
```

- `Circle` has no vptr of its own: `Shape` is its **primary base** and they share the one at offset 0
- pahole shows the hidden member `_vptr.Shape` (0, 8 bytes), `id` (8, 4 bytes) and **4 bytes of padding**

---

## The same thing in gdb

```sh
gdb -q -batch -ex 'set debuginfod enabled off' -ex 'break describe' -ex run \
    -ex 'p s' -ex 'info vtbl s' -ex 'p *(Circle*)&s' -ex 'x/6ag *(void***)&s - 2' \
    -ex continue -ex 'p s' -ex 'info vtbl s' ./shapes_g 2>&1 | grep -vE '^\[(Thread|Inferior)|^Breakpoint 1 at|libthread_db'
```

```output
Breakpoint 1, describe (s=...) at shapes.cpp:12
12	    std::printf("%-6s id=%d area=%.2f\n", s.name(), s.id, s.area());
$1 = (const Shape &) @0x7fffffffd4c0: {_vptr.Shape = 0x555555557d00 <vtable for Circle+16>, id = 1}
vtable for 'Shape' @ 0x555555557d00 (subobject @ 0x7fffffffd4c0):
[0]: 0x5555555555ec <Circle::~Circle()>
[1]: 0x55555555561a <Circle::~Circle()>
[2]: 0x55555555553a <Circle::area() const>
[3]: 0x55555555556a <Circle::name() const>
$2 = {<Shape> = {_vptr.Shape = 0x555555557d00 <vtable for Circle+16>, id = 1}, r = 2}
0x555555557cf0 <_ZTV6Circle>:	0x0	0x555555557d68 <_ZTI6Circle>
0x555555557d00 <_ZTV6Circle+16>:	0x5555555555ec <_ZN6CircleD2Ev>	0x55555555561a <_ZN6CircleD0Ev>
0x555555557d10 <_ZTV6Circle+32>:	0x55555555553a <_ZNK6Circle4areaEv>	0x55555555556a <_ZNK6Circle4nameEv>

Breakpoint 1, describe (s=...) at shapes.cpp:12
12	    std::printf("%-6s id=%d area=%.2f\n", s.name(), s.id, s.area());
$3 = (const Shape &) @0x7fffffffd4e0: {_vptr.Shape = 0x555555557cd0 <vtable for Square+16>, id = 2}
vtable for 'Shape' @ 0x555555557cd0 (subobject @ 0x7fffffffd4e0):
[0]: 0x55555555564a <Square::~Square()>
[1]: 0x555555555678 <Square::~Square()>
[2]: 0x5555555555c8 <Square::area() const>
[3]: 0x55555555548e <Shape::name() const>
```

- `p s` shows the hidden `_vptr.Shape = <vtable for Circle+16>`
- `x/6ag` from 16 bytes before the address point: `0` (offset to top), the type info `_ZTI6Circle`, then the four slots
- for the square, slot `[3]` is `Shape::name() const`: that is why it printed `shape`

---

## Two destructor slots

```sh
nm shapes_g | grep -E '_ZN6CircleD[01]Ev|_ZTV6Circle|_ZTI6Circle'
```

```output
000000000000161a W _ZN6CircleD0Ev
00000000000015ec W _ZN6CircleD1Ev
0000000000003d68 V _ZTI6Circle
0000000000003cf0 V _ZTV6Circle
```

- `D1` is the **complete object destructor** (destroys, frees nothing), `D0` the **deleting destructor** (destroys, then `operator delete`)
- `_ZTV` = vtable, `_ZTI` = type info; `V` means a weak object, emitted in every file that needs it
- gdb called slot 0 `D2` (base object destructor): GCC makes it the same address as `D1`

---

## What a virtual call compiles to

```cpp dispatch.cpp
// cpp12: what a virtual call compiles to, and when the compiler can skip it.
#include "shapes.h"

double call_shape(const Shape& s)   { return s.area(); }   // dynamic type unknown
double call_circle(const Circle& c) { return c.area(); }   // could be a subclass of Circle
double call_disk(const Disk& d)     { return d.area(); }   // Disk is final
double call_local()                 { Circle c(9, 1.0); return c.area(); }  // type known
double call_qualified(const Circle& c) { return c.Circle::area(); }        // no dispatch
```

```sh
g++ -std=c++20 -O2 -fcf-protection=none -fno-asynchronous-unwind-tables -c dispatch.cpp -o dispatch.o
objdump -d -C --no-show-raw-insn -M att dispatch.o | grep -v '^$' | sed -n '/<call_/,$p'
```

```output
0000000000000000 <call_shape(Shape const&)>:
   0:	mov    (%rdi),%rax
   3:	jmp    *0x10(%rax)
   6:	cs nopw 0x0(%rax,%rax,1)
0000000000000050 <call_disk(Disk const&)>:
  50:	movsd  0x10(%rdi),%xmm1
  55:	movsd  0x0(%rip),%xmm0        # 5d <call_disk(Disk const&)+0xd>
  5d:	mulsd  %xmm1,%xmm0
  61:	mulsd  %xmm1,%xmm0
  65:	ret
  66:	cs nopw 0x0(%rax,%rax,1)
0000000000000070 <call_local()>:
  70:	movsd  0x0(%rip),%xmm0        # 78 <call_local()+0x8>
  78:	ret
  79:	nopl   0x0(%rax)
0000000000000080 <call_qualified(Circle const&)>:
  80:	movsd  0x10(%rdi),%xmm1
  85:	movsd  0x0(%rip),%xmm0        # 8d <call_qualified(Circle const&)+0xd>
  8d:	mulsd  %xmm1,%xmm0
  91:	mulsd  %xmm1,%xmm0
  95:	ret
```

(trimmed: `call_circle` is on the next slide, and the out-of-line `Circle::area` copy is left out.)

- `call_shape`: load the vptr from `(%rdi)`, jump through slot `0x10(%rax)` (`area`, a tail call)
- `call_disk`: `Disk` is `final`, so `area` is inlined: no vptr load at all
- `call_local`: the type is known, everything folds to one constant (pi)
- `call_qualified`: `c.Circle::area()` never dispatches

---

## Speculative devirtualization

`Circle` is not final, so GCC guesses: compare the slot with `Circle::area` and inline it if equal.

```sh
objdump -dr -C --no-show-raw-insn dispatch.o | sed -n '/<call_circle/,/<call_disk/p'   # with relocations
g++ -std=c++20 -O2 -fdump-ipa-devirt -c dispatch.cpp -o /dev/null
grep -E 'Speculatively|devirtualiz' dispatch.cpp.*devirt* | head -10 || true
g++ -O2 -Q --help=optimizers | grep devirt
```

```output
0000000000000010 <call_circle(Circle const&)>:
  10:	mov    (%rdi),%rax
  13:	lea    0x0(%rip),%rdx        # 1a <call_circle(Circle const&)+0xa>
			16: R_X86_64_PC32	Circle::area() const-0x4
  1a:	mov    0x10(%rax),%rax
  1e:	cmp    %rdx,%rax
  21:	jne    40 <call_circle(Circle const&)+0x30>
  23:	movsd  0x10(%rdi),%xmm1
  28:	movsd  0x0(%rip),%xmm0        # 30 <call_circle(Circle const&)+0x20>
			2c: R_X86_64_PC32	.LC0-0x4
  30:	mulsd  %xmm1,%xmm0
  34:	mulsd  %xmm1,%xmm0
  38:	ret
  39:	nopl   0x0(%rax)
  40:	jmp    *%rax
  42:	data16 cs nopw 0x0(%rax,%rax,1)
  4d:	nopl   (%rax)

0000000000000050 <call_disk(Disk const&)>:
2 polymorphic calls, 0 devirtualized, 1 speculatively devirtualized, 0 cold
  -fdevirtualize              		[enabled]
  -fdevirtualize-speculatively 		[enabled]
```

- the relocation at `16:` shows the `lea` loads the address of `Circle::area`; `cmp` then checks the slot against it
- equal: the inlined body (`mulsd` twice); not equal: `jmp *%rax`, the normal virtual call
- the dump counts it: **1 speculatively devirtualized**; both flags are on at `-O2`

---

## Clang does not guess here

```sh
clang++ --version | head -1
clang++ -std=c++20 -O2 -fcf-protection=none -c dispatch.cpp -o dispatch_clang.o
objdump -d -C --no-show-raw-insn -M att dispatch_clang.o | grep -v '^$' | sed -n '/<call_shape/,/<call_disk/p'
```

```output
Ubuntu clang version 18.1.3 (1ubuntu1)
0000000000000000 <call_shape(Shape const&)>:
   0:	mov    (%rdi),%rax
   3:	jmp    *0x10(%rax)
   6:	cs nopw 0x0(%rax,%rax,1)
0000000000000010 <call_circle(Circle const&)>:
  10:	mov    (%rdi),%rax
  13:	jmp    *0x10(%rax)
  16:	cs nopw 0x0(%rax,%rax,1)
0000000000000020 <call_disk(Disk const&)>:
```

- `call_shape` is the same two instructions as with g++: both follow the Itanium C++ ABI
- `call_circle` is a plain virtual call: no speculation

---

## Virtual calls in constructors and destructors

```cpp ctor.cpp
// cpp12: virtual calls during construction and destruction use the class
// being constructed, because each constructor stores its own vptr.
#include <cstdio>

struct Base {
    Base() {
        std::printf("Base():     who() = %s\n", who());
#ifdef PURE
        helper();                            // hides the pure call from the compiler
#endif
    }
    virtual ~Base() { std::printf("~Base():    who() = %s\n", who()); }
    virtual const char* who() const { return "Base"; }
#ifdef PURE
    void helper() const { std::printf("calling area()...\n"); area(); }
    virtual double area() const = 0;
#endif
};

struct Derived : Base {
    Derived()  { std::printf("Derived():  who() = %s\n", who()); }
    ~Derived() { std::printf("~Derived(): who() = %s\n", who()); }
    const char* who() const override { return "Derived"; }
#ifdef PURE
    double area() const override { return 1; }
#endif
};

int main() {
    Derived d;
    std::printf("main:       who() = %s\n", static_cast<Base&>(d).who());
}
```

```sh
$CXX ctor.cpp -o ctor && ./ctor
$CXX -DPURE ctor.cpp -o ctor_pure && ./ctor_pure; echo "exit status $?"
```

```output
Base():     who() = Base
Derived():  who() = Derived
main:       who() = Derived
~Derived(): who() = Derived
~Base():    who() = Base
pure virtual method called
terminate called without an active exception
Aborted (core dumped)
exit status 134
```

- each constructor stores **its own** class's vptr first, so inside `Base()` the object is a `Base`
- destructors restore it on the way out: `~Base()` sees `Base` again
- with `-DPURE`, `Base()` reaches the `__cxa_pure_virtual` slot and the program aborts

In a terminal, `ctor_pure` first prints its `Base():` and `calling area()...` lines; this run wrote stdout to a file, and `abort` threw away those still-buffered lines.

---

## Multiple inheritance: two vptrs

```cpp multi.cpp
// cpp12: multiple inheritance gives an object two vptrs and needs thunks.
#include <cstdio>

struct Drawable { virtual void draw() const; long d = 1; };
struct Named    { virtual const char* label() const; long n = 2; };

struct Icon : Drawable, Named {
    void draw() const override;
    const char* label() const override;
    long i = 3;
};

void Drawable::draw() const {}
const char* Named::label() const { return "named"; }
void Icon::draw() const { std::printf("Icon::draw\n"); }
const char* Icon::label() const { return "icon"; }

int main() {
    Icon ic;
    const Drawable* pd = &ic;
    const Named* pn = &ic;
    std::printf("sizeof(Icon) = %zu\n", sizeof(Icon));
    std::printf("&ic = %p\n(Drawable*)&ic = %p\n(Named*)&ic = %p\n", (void*)&ic, (void*)pd, (void*)pn);
    pd->draw();
    std::printf("pn->label() = %s\n", pn->label());
}
```

```sh
$CXX multi.cpp -o multi && ./multi
```

```output
sizeof(Icon) = 40
&ic = 0x7ffc848db2a0
(Drawable*)&ic = 0x7ffc848db2a0
(Named*)&ic = 0x7ffc848db2b0
Icon::draw
pn->label() = icon
```

- 40 bytes = two vptrs (one per base with virtual functions) + three `long`s
- the `Named*` is **16 bytes higher** than the `Icon*`: it points at the `Named` subobject

---

## The second vtable and the thunk

```sh
g++ -std=c++20 -O2 -fdump-lang-class -c multi.cpp -o /dev/null
sed -n '/^Vtable for Icon/,/^$/p' multi.cpp.001l.class
nm -C multi | grep -i thunk
```

```output
Vtable for Icon
Icon::_ZTV4Icon: 7 entries
0     (int (*)(...))0
8     (int (*)(...))(& _ZTI4Icon)
16    (int (*)(...))Icon::draw
24    (int (*)(...))Icon::label
32    (int (*)(...))-16
40    (int (*)(...))(& _ZTI4Icon)
48    (int (*)(...))Icon::_ZThn16_NK4Icon5labelEv
0000000000001280 T non-virtual thunk to Icon::label() const
```

- one symbol, two tables: the second (for `Named`) has **offset to top -16**
- its `label` slot is a **thunk**: it subtracts 16 from `this`, then jumps to `Icon::label`

---

## The cost: a benchmark

About one million shapes, half circles, half squares; area summed 50 times. **Sorted** puts all circles first, **mixed** keeps a random order. A tag plus `switch` is the non-virtual comparison.

```cpp bench.cpp
// cpp12: the cost of a virtual call depends mostly on the branch predictor.
// Sums area() over 1M shapes, 50 times. Same total work in every row.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <memory>
#include <random>
#include <vector>
#include "shapes.h"

// a non-virtual alternative: a tag and a switch
struct Tagged { enum Kind { C, S } kind; double v; };
__attribute__((noinline)) double tagged_area(const Tagged& t) {
    switch (t.kind) { case Tagged::C: return 3.14159 * t.v * t.v; default: return t.v * t.v; }
}

template <class F> void run(const char* label, F f) {
    auto t0 = std::chrono::steady_clock::now();
    double sum = 0;
    for (int rep = 0; rep < 50; ++rep) sum += f();
    auto ns = std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - t0).count();
    std::printf("%-30s %5.2f ns/call  (sum %.0f)\n", label, ns / (50.0 * (1 << 20)), sum);
}

int main() {
    const int N = 1 << 20;
    std::vector<std::unique_ptr<Shape>> owned;
    std::vector<Tagged> tags;
    std::mt19937 rng(42);
    for (int i = 0; i < N; ++i) {
        bool circle = rng() & 1;
        if (circle) owned.push_back(std::make_unique<Circle>(i, 1.0));
        else        owned.push_back(std::make_unique<Square>(i, 1.0));
        tags.push_back({circle ? Tagged::C : Tagged::S, 1.0});
    }
    std::vector<const Shape*> mixed, sorted;
    for (auto& p : owned) mixed.push_back(p.get());
    sorted = mixed;   // all circles first, then all squares: the target is predictable
    std::stable_partition(sorted.begin(), sorted.end(),
                          [](const Shape* s) { return dynamic_cast<const Circle*>(s) != nullptr; });
    std::vector<Tagged> tsorted = tags;
    std::stable_partition(tsorted.begin(), tsorted.end(), [](const Tagged& t) { return t.kind == Tagged::C; });

    run("virtual, types sorted", [&] { double s = 0; for (auto* p : sorted) s += p->area(); return s; });
    run("virtual, types mixed", [&] { double s = 0; for (auto* p : mixed) s += p->area(); return s; });
    run("switch,  types sorted", [&] { double s = 0; for (auto& t : tsorted) s += tagged_area(t); return s; });
    run("switch,  types mixed", [&] { double s = 0; for (auto& t : tags) s += tagged_area(t); return s; });
}
```

---

## The cost depends on branch prediction

```sh
$CXX bench.cpp -o bench && ./bench && ./bench
$CXX -fdump-ipa-devirt -c bench.cpp -o /dev/null && grep -E 'polymorphic calls' bench.cpp.*devirt*
```

```output
virtual, types sorted           3.00 ns/call  (sum 108558696)
virtual, types mixed            4.75 ns/call  (sum 108558696)
switch,  types sorted           1.59 ns/call  (sum 108558696)
switch,  types mixed            3.74 ns/call  (sum 108558696)
+ ./bench
virtual, types sorted           2.91 ns/call  (sum 108558696)
virtual, types mixed            4.69 ns/call  (sum 108558696)
switch,  types sorted           1.62 ns/call  (sum 108558696)
switch,  types mixed            3.66 ns/call  (sum 108558696)
5 polymorphic calls, 0 devirtualized, 0 speculatively devirtualized, 0 cold
```

- virtual: about **3 ns** sorted vs **4.7 ns** mixed; switch: about **1.6** vs **3.7**
- mixing types costs about 2 ns per call in **both** versions: that is branch misprediction
- the virtual loop also chases a pointer per heap object, so this is not only the call
- no devirtualization in the hot loops (`0 speculatively devirtualized`); numbers vary per machine

---

## Cheat sheet

- a class with virtual functions gets one hidden **vptr** per object, at offset 0
- the vptr points into a per-class **vtable**: offset to top, type info, then one slot per virtual function
- a virtual call = load vptr, load slot, indirect branch; the cost is lost inlining and mispredictions
- `final`, a known type or a qualified call (`C::f()`) lets the compiler **devirtualize**
- g++ `-O2` also devirtualizes **speculatively** (compare slot, inline the guess)
- during construction and destruction, virtual calls go to the class being built
- multiple inheritance: one vptr per polymorphic base, plus **thunks** that adjust `this`
- delete through a base pointer needs a **virtual destructor**; write `override` on every override

Next: **cpp13**, undefined behaviour.
