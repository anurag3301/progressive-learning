<!-- Code slides for the course page. Output blocks are copied from demo/out.txt. -->

## What you need

An x86-64 Linux machine with `gcc`, `binutils` (for `objdump`) and `valgrind`. Everything here ran on a small VPS with Ubuntu 24.04.

- `-fcf-protection=none` removes the `endbr64` markers, `-fno-asynchronous-unwind-tables` removes the `.cfi` lines. Both only make the listings shorter to read.

```sh
sudo apt install gcc binutils valgrind
```

```output
$ gcc --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

---

## The compiler's own text: gcc -S

- Lines that start with a dot are directives, not instructions.
- With the two options and `-masm=intel`, only the code and a few directives are left.

```c mix.c
int mix(int a, int b) {
    return a * 5 + b - 3;
}
```

```sh
gcc -O2 -S mix.c -o - | head -n 24
gcc -O2 -S -masm=intel -fno-asynchronous-unwind-tables -fcf-protection=none mix.c -o -
```

```output
$ gcc -O2 -S mix.c -o - | head -n 24
	.file	"mix.c"
	.text
	.p2align 4
	.globl	mix
	.type	mix, @function
mix:
.LFB0:
	.cfi_startproc
	endbr64
	leal	(%rdi,%rdi,4), %eax
	leal	-3(%rax,%rsi), %eax
	ret
	.cfi_endproc
.LFE0:
	.size	mix, .-mix
	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
	.section	.note.gnu.property,"a"
	.align 8
	.long	1f - 0f
	.long	4f - 1f
	.long	5
0:
	.string	"GNU"

$ gcc -O2 -S -masm=intel -fno-asynchronous-unwind-tables -fcf-protection=none mix.c -o -
	.file	"mix.c"
	.intel_syntax noprefix
	.text
	.p2align 4
	.globl	mix
	.type	mix, @function
mix:
	lea	eax, [rdi+rdi*4]
	lea	eax, -3[rax+rsi]
	ret
	.size	mix, .-mix
	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
```

---

## objdump: AT&T and Intel syntax

- Same bytes, two notations. AT&T: source first, `%` signs. Intel: destination first.

```sh
gcc -O2 -fcf-protection=none -c mix.c -o mix.o
objdump -d mix.o | tail -n +7
objdump -d -M intel mix.o | tail -n +7
```

```output
$ objdump -d mix.o | tail -n +7
0000000000000000 <mix>:
   0:	8d 04 bf             	lea    (%rdi,%rdi,4),%eax
   3:	8d 44 30 fd          	lea    -0x3(%rax,%rsi,1),%eax
   7:	c3                   	ret

$ objdump -d -M intel mix.o | tail -n +7
0000000000000000 <mix>:
   0:	8d 04 bf             	lea    eax,[rdi+rdi*4]
   3:	8d 44 30 fd          	lea    eax,[rax+rsi*1-0x3]
   7:	c3                   	ret
```

---

## Three functions

An expression, a decision and a loop.

```c three.c
/* Three small functions to read in assembly. */

/* 1. arithmetic only */
int mix(int a, int b) {
    return a * 5 + b - 3;
}

/* 2. a decision */
int clamp(int x, int hi) {
    if (x > hi)
        return hi;
    return x;
}

/* 3. a loop over memory */
long sum(const int *a, long n) {
    long s = 0;
    for (long i = 0; i < n; i++)
        s += a[i];
    return s;
}
```

---

## At -O0

- Every variable lives in memory, at `[rbp-...]`.
- `a * 5` is `a << 2` plus `a`.
- The loop in `sum` (from `58` to the `jl`) is 11 instructions.

```sh
gcc -O0 -fcf-protection=none -c three.c -o three0.o
objdump -d -M intel --no-show-raw-insn three0.o | tail -n +7
```

```output
$ objdump -d -M intel --no-show-raw-insn three0.o | tail -n +7
0000000000000000 <mix>:
   0:	push   rbp
   1:	mov    rbp,rsp
   4:	mov    DWORD PTR [rbp-0x4],edi
   7:	mov    DWORD PTR [rbp-0x8],esi
   a:	mov    edx,DWORD PTR [rbp-0x4]
   d:	mov    eax,edx
   f:	shl    eax,0x2
  12:	add    edx,eax
  14:	mov    eax,DWORD PTR [rbp-0x8]
  17:	add    eax,edx
  19:	sub    eax,0x3
  1c:	pop    rbp
  1d:	ret

000000000000001e <clamp>:
  1e:	push   rbp
  1f:	mov    rbp,rsp
  22:	mov    DWORD PTR [rbp-0x4],edi
  25:	mov    DWORD PTR [rbp-0x8],esi
  28:	mov    eax,DWORD PTR [rbp-0x4]
  2b:	cmp    eax,DWORD PTR [rbp-0x8]
  2e:	jle    35 <clamp+0x17>
  30:	mov    eax,DWORD PTR [rbp-0x8]
  33:	jmp    38 <clamp+0x1a>
  35:	mov    eax,DWORD PTR [rbp-0x4]
  38:	pop    rbp
  39:	ret

000000000000003a <sum>:
  3a:	push   rbp
  3b:	mov    rbp,rsp
  3e:	mov    QWORD PTR [rbp-0x18],rdi
  42:	mov    QWORD PTR [rbp-0x20],rsi
  46:	mov    QWORD PTR [rbp-0x10],0x0
  4e:	mov    QWORD PTR [rbp-0x8],0x0
  56:	jmp    78 <sum+0x3e>
  58:	mov    rax,QWORD PTR [rbp-0x8]
  5c:	lea    rdx,[rax*4+0x0]
  64:	mov    rax,QWORD PTR [rbp-0x18]
  68:	add    rax,rdx
  6b:	mov    eax,DWORD PTR [rax]
  6d:	cdqe
  6f:	add    QWORD PTR [rbp-0x10],rax
  73:	add    QWORD PTR [rbp-0x8],0x1
  78:	mov    rax,QWORD PTR [rbp-0x8]
  7c:	cmp    rax,QWORD PTR [rbp-0x20]
  80:	jl     58 <sum+0x1e>
  82:	mov    rax,QWORD PTR [rbp-0x10]
  86:	pop    rbp
  87:	ret
```

---

## At -O2

- `mix` is two `lea` instructions: `lea` is used as arithmetic.
- `clamp` has no branch: `cmovle` is a conditional move.
- The loop in `sum` is 5 instructions, and the index became a pointer.
- `nop` after `ret` is padding.

```sh
gcc -O2 -fcf-protection=none -c three.c -o three2.o
objdump -d -M intel --no-show-raw-insn three2.o | tail -n +7
```

```output
$ objdump -d -M intel --no-show-raw-insn three2.o | tail -n +7
0000000000000000 <mix>:
   0:	lea    eax,[rdi+rdi*4]
   3:	lea    eax,[rax+rsi*1-0x3]
   7:	ret
   8:	nop    DWORD PTR [rax+rax*1+0x0]

0000000000000010 <clamp>:
  10:	cmp    edi,esi
  12:	mov    eax,esi
  14:	cmovle eax,edi
  17:	ret
  18:	nop    DWORD PTR [rax+rax*1+0x0]

0000000000000020 <sum>:
  20:	test   rsi,rsi
  23:	jle    40 <sum+0x20>
  25:	lea    rcx,[rdi+rsi*4]
  29:	xor    eax,eax
  2b:	nop    DWORD PTR [rax+rax*1+0x0]
  30:	movsxd rdx,DWORD PTR [rdi]
  33:	add    rdi,0x4
  37:	add    rax,rdx
  3a:	cmp    rdi,rcx
  3d:	jne    30 <sum+0x10>
  3f:	ret
  40:	xor    eax,eax
  42:	ret
```

---

## How many instructions run?

- `--toggle-collect=sum` counts only inside `sum`: 11 and 5 per element, plus a few around the loop.
- The number between `==` is the process id.

```c bench.c
/* Runs sum() from three.c over 1000 ints, REPS times. */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

long sum(const int *a, long n);

int main(int argc, char **argv) {
    static int a[1000];
    long reps = argc > 1 ? atol(argv[1]) : 1, total = 0;
    for (int i = 0; i < 1000; i++)
        a[i] = i;
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    for (long r = 0; r < reps; r++) {
        a[0] = (int)r;                 /* a new input every time */
        total += sum(a, 1000);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double ns = (t1.tv_sec - t0.tv_sec) * 1e9 + (t1.tv_nsec - t0.tv_nsec);
    printf("total %ld, %.2f ns per element\n", total, ns / (1000.0 * reps));
    return 0;
}
```

```sh
gcc -O0 bench.c three0.o -o bench0
gcc -O0 bench.c three2.o -o bench2
valgrind --tool=callgrind --callgrind-out-file=cg0 --toggle-collect=sum ./bench0 2>&1 | grep Collected
valgrind --tool=callgrind --callgrind-out-file=cg2 --toggle-collect=sum ./bench2 2>&1 | grep Collected
```

```output
$ valgrind --tool=callgrind --callgrind-out-file=cg0 --toggle-collect=sum ./bench0 2>&1 | grep Collected
==927271== Collected : 11013

$ valgrind --tool=callgrind --callgrind-out-file=cg2 --toggle-collect=sum ./bench2 2>&1 | grep Collected
==927274== Collected : 5006
```

---

## And how long do they take?

Measured on a small VPS; the numbers vary between runs.

- About half the instructions, but several times faster: counting instructions is not timing.

```sh
./bench0 300000; ./bench0 300000
./bench2 300000; ./bench2 300000
```

```output
$ ./bench0 300000; ./bench0 300000
total 194849850000, 3.62 ns per element
total 194849850000, 3.46 ns per element

$ ./bench2 300000; ./bench2 300000
total 194849850000, 0.54 ns per element
total 194849850000, 0.61 ns per element
```

---

## Patterns

- `shl rsi,0x4` and `+0x8`: an array of 16-byte structs, member at offset 8.
- `movsx`: signed. `movzx`: unsigned.
- `xor`, `test`, `sete`: the value of `x == 0`.
- `imul` by `0xcccccccd` and `shr` by 35: division by 10.
- `jmp` at the end: a tail call. The `R_X86_64_PLT32` line is a relocation for the linker.

```c patterns.c
/* Code shapes worth recognising at a glance (compiled with -O2). */
struct item { int id; char tag; double price; };      /* 16 bytes */

double   price_of(const struct item *p, long i) { return p[i].price; }
int      from_signed(const signed char *s)      { return s[1]; }
int      from_unsigned(const unsigned char *u)  { return u[1]; }
int      is_zero(int x)                         { return x == 0; }
unsigned div10(unsigned x)                      { return x / 10; }

int next(int x);
int tail(int x) { return next(x + 1); }
```

```sh
gcc -O2 -fcf-protection=none -c patterns.c -o patterns.o
objdump -dr -M intel --no-show-raw-insn patterns.o | tail -n +7
```

```output
$ objdump -dr -M intel --no-show-raw-insn patterns.o | tail -n +7
0000000000000000 <price_of>:
   0:	shl    rsi,0x4
   4:	movsd  xmm0,QWORD PTR [rsi+rdi*1+0x8]
   a:	ret
   b:	nop    DWORD PTR [rax+rax*1+0x0]

0000000000000010 <from_signed>:
  10:	movsx  eax,BYTE PTR [rdi+0x1]
  14:	ret
  15:	data16 cs nop WORD PTR [rax+rax*1+0x0]

0000000000000020 <from_unsigned>:
  20:	movzx  eax,BYTE PTR [rdi+0x1]
  24:	ret
  25:	data16 cs nop WORD PTR [rax+rax*1+0x0]

0000000000000030 <is_zero>:
  30:	xor    eax,eax
  32:	test   edi,edi
  34:	sete   al
  37:	ret
  38:	nop    DWORD PTR [rax+rax*1+0x0]

0000000000000040 <div10>:
  40:	mov    eax,edi
  42:	mov    edx,0xcccccccd
  47:	imul   rax,rdx
  4b:	shr    rax,0x23
  4f:	ret

0000000000000050 <tail>:
  50:	add    edi,0x1
  53:	jmp    58 <tail+0x8>
			54: R_X86_64_PLT32	next-0x4
```

---

## What disappears

- `triangle` became the constant `0x13ba`, which is 5050.
- The delay loop in `busy` is gone: time is not part of what a program does.

```c gone.c
/* What -O2 deletes: a loop whose result it can compute, and a wasted one. */
int triangle(void) {
    int s = 0;
    for (int i = 1; i <= 100; i++)
        s += i;
    return s;
}

int busy(int x) {
    for (int i = 0; i < 1000000; i++)
        ;                      /* a "delay loop" */
    return x;
}
```

```sh
gcc -O2 -fcf-protection=none -c gone.c -o gone.o
objdump -d -M intel --no-show-raw-insn gone.o | tail -n +7
```

```output
$ objdump -d -M intel --no-show-raw-insn gone.o | tail -n +7
0000000000000000 <triangle>:
   0:	mov    eax,0x13ba
   5:	ret
   6:	cs nop WORD PTR [rax+rax*1+0x0]

0000000000000010 <busy>:
  10:	mov    eax,edi
  12:	ret
```

---

## Loaded twice: aliasing

- In `bump`, `x` might point at `*step`, so `*step` must be loaded again after the store.
- `restrict` promises that they do not overlap. Break the promise and the behaviour is undefined.
- A local copy (`int s = *step;`) has no such risk.

```c alias.c
/* Why does the compiler load *step twice? Because x might point at it. */
void bump(int *x, int *y, const int *step) {
    *x += *step;
    *y += *step;
}

/* restrict: a promise that these pointers do not overlap */
void bump_r(int *restrict x, int *restrict y, const int *restrict step) {
    *x += *step;
    *y += *step;
}
```

```sh
gcc -O2 -fcf-protection=none -c alias.c -o alias.o
objdump -d -M intel --no-show-raw-insn alias.o | tail -n +7
```

```output
$ objdump -d -M intel --no-show-raw-insn alias.o | tail -n +7
0000000000000000 <bump>:
   0:	mov    eax,DWORD PTR [rdx]
   2:	add    DWORD PTR [rdi],eax
   4:	mov    eax,DWORD PTR [rdx]
   6:	add    DWORD PTR [rsi],eax
   8:	ret
   9:	nop    DWORD PTR [rax+0x0]

0000000000000010 <bump_r>:
  10:	mov    eax,DWORD PTR [rdx]
  12:	add    DWORD PTR [rdi],eax
  14:	add    DWORD PTR [rsi],eax
  16:	ret
```

---

## Source and assembly together

- `-S` needs `-g`. With optimisation the mapping is only approximate: here the first source lines belong to `mix`.

```sh
gcc -g -O1 -fcf-protection=none -c three.c -o three1g.o
objdump -S -M intel --no-show-raw-insn --disassemble=clamp three1g.o | tail -n +7
```

```output
$ objdump -S -M intel --no-show-raw-insn --disassemble=clamp three1g.o | tail -n +7
0000000000000008 <clamp>:
    return a * 5 + b - 3;
}

/* 2. a decision */
int clamp(int x, int hi) {
    if (x > hi)
   8:	cmp    edi,esi
   a:	mov    eax,esi
   c:	cmovle eax,edi
        return hi;
    return x;
}
   f:	ret
```

---

## Cheat sheet

- `objdump -d -M intel file`, plus `--disassemble=NAME` for one function, `-S` for source lines, `-r` for relocations.
- `rax` 64 bits, `eax` 32, `ax` 16, `al` 8. Writing `eax` clears the upper half.
- `[base + index*scale + constant]` is memory, except in `lea`, which only computes the address.
- `cmp`/`test` set flags; `jcc`, `cmovcc` and `setcc` read them.
- `jl`/`jg` are signed, `jb`/`ja` are unsigned.
- A backward jump is a loop. `xor eax,eax` is zero.
- Magic constant plus right shift: division by a constant.
- Read the optimised build, and measure time with a benchmark or a profiler.

Next: **tools10**, reproducible builds
