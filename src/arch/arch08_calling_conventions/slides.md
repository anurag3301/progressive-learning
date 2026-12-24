<!-- Code slides for the course page. Output blocks are copied from demo/out.txt. -->

## What you need

An x86-64 Linux machine. Everything here ran on a small VPS with Ubuntu 24.04.

- `gcc` 13.3, `objdump` and `gdb` 15 for the x86-64 part.
- `clang` 18 and `llvm-objdump-18` for the AArch64 part. Clang can generate ARM code on any machine; we only disassemble it, we do not run it.
- `-fcf-protection=none` removes the `endbr64` markers from the listings.

```sh
sudo apt install gcc gdb clang llvm
```

```output
$ gcc --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0

$ clang --version | head -1
Ubuntu clang version 18.1.3 (1ubuntu1)
```

---

## Arguments on x86-64: the code

Eight integers, a mix of integer and floating point, and a caller.

```c args.c
/* Eight integer arguments: x86-64 has six argument registers, AArch64 has eight. */
__attribute__((noinline))
long sum8(long a, long b, long c, long d, long e, long f, long g, long h) {
    return a + b + c + d + e + f + g + h;
}

__attribute__((noinline))
double scale(long n, double x, double y) {   /* integer and floating point */
    return n * x + y;
}

long caller(void) {
    return sum8(1, 2, 3, 4, 5, 6, 7, 8) + 1;
}
```

```sh
gcc -O2 -fcf-protection=none -c args.c -o args.o
objdump -d --no-show-raw-insn -M intel args.o | tail -n +7
```

---

## Arguments on x86-64: the output

- `caller` puts 1 to 6 in `edi esi edx ecx r8d r9d` and pushes 8, then 7.
- `sum8` finds argument 7 at `[rsp+0x8]`, because the return address is at `[rsp]`.
- `scale` gets `n` in `rdi`, `x` in `xmm0` and `y` in `xmm1`: the two kinds are counted separately.

```output
$ objdump -d --no-show-raw-insn -M intel args.o | tail -n +7
0000000000000000 <sum8>:
   0:	add    rdi,rsi
   3:	add    rdi,rdx
   6:	add    rdi,rcx
   9:	add    rdi,r8
   c:	lea    rax,[rdi+r9*1]
  10:	add    rax,QWORD PTR [rsp+0x8]
  15:	add    rax,QWORD PTR [rsp+0x10]
  1a:	ret
  1b:	nop    DWORD PTR [rax+rax*1+0x0]

0000000000000020 <scale>:
  20:	movapd xmm2,xmm0
  24:	pxor   xmm0,xmm0
  28:	cvtsi2sd xmm0,rdi
  2d:	mulsd  xmm0,xmm2
  31:	addsd  xmm0,xmm1
  35:	ret
  36:	cs nop WORD PTR [rax+rax*1+0x0]

0000000000000040 <caller>:
  40:	push   0x8
  42:	mov    r9d,0x6
  48:	mov    r8d,0x5
  4e:	mov    ecx,0x4
  53:	push   0x7
  55:	mov    edx,0x3
  5a:	mov    esi,0x2
  5f:	mov    edi,0x1
  64:	call   69 <caller+0x29>
  69:	pop    rdx
  6a:	pop    rcx
  6b:	add    rax,0x1
  6f:	ret
```

---

## The same file on AArch64

- Eight argument registers, `x0` to `x7` (`w0` to `w7` are the low halves): no stack arguments.
- `bl` puts the return address in `x30`. `caller` saves `x29` and `x30` because it makes a call; `sum8` is a leaf and does not.
- `bl 0x54` is a placeholder: the linker fills in the target.

```sh
clang --target=aarch64-linux-gnu -O2 -c args.c -o args.arm.o
llvm-objdump-18 -d --no-show-raw-insn args.arm.o | tail -n +6
```

```output
$ llvm-objdump-18 -d --no-show-raw-insn args.arm.o | tail -n +6
0000000000000000 <sum8>:
       0:      	add	x8, x2, x3
       4:      	add	x9, x1, x0
       8:      	add	x10, x4, x5
       c:      	add	x8, x9, x8
      10:      	add	x9, x10, x6
      14:      	add	x8, x8, x9
      18:      	add	x0, x8, x7
      1c:      	ret

0000000000000020 <scale>:
      20:      	scvtf	d2, x0
      24:      	fmadd	d0, d2, d0, d1
      28:      	ret

000000000000002c <caller>:
      2c:      	stp	x29, x30, [sp, #-0x10]!
      30:      	mov	x29, sp
      34:      	mov	w0, #0x1                // =1
      38:      	mov	w1, #0x2                // =2
      3c:      	mov	w2, #0x3                // =3
      40:      	mov	w3, #0x4                // =4
      44:      	mov	w4, #0x5                // =5
      48:      	mov	w5, #0x6                // =6
      4c:      	mov	w6, #0x7                // =7
      50:      	mov	w7, #0x8                // =8
      54:      	bl	0x54 <caller+0x28>
      58:      	add	x0, x0, #0x1
      5c:      	ldp	x29, x30, [sp], #0x10
      60:      	ret
```

---

## Returning structs

- 16 bytes: two registers (`rax` and `rdx`, or `x0` and `x1`).
- 32 bytes: the caller passes a hidden pointer, in `rdi` on x86-64 and in `x8` on AArch64.

```c structs.c
/* How structs come back: in registers up to 16 bytes, through memory above that. */
struct pair { long x, y; };        /* 16 bytes */
struct big  { long v[4]; };        /* 32 bytes */

struct pair make_pair(long a, long b) {
    return (struct pair){a, b};
}

struct big make_big(long a) {
    return (struct big){{a, a, a, a}};
}
```

```sh
gcc -O2 -fcf-protection=none -c structs.c -o structs.o
objdump -d --no-show-raw-insn -M intel structs.o | tail -n +7
clang --target=aarch64-linux-gnu -O2 -c structs.c -o structs.arm.o
llvm-objdump-18 -d --no-show-raw-insn structs.arm.o | tail -n +6
```

```output
$ objdump -d --no-show-raw-insn -M intel structs.o | tail -n +7
0000000000000000 <make_pair>:
   0:	mov    rax,rdi
   3:	mov    rdx,rsi
   6:	ret
   7:	nop    WORD PTR [rax+rax*1+0x0]

0000000000000010 <make_big>:
  10:	movq   xmm0,rsi
  15:	mov    rax,rdi
  18:	punpcklqdq xmm0,xmm0
  1c:	movups XMMWORD PTR [rdi],xmm0
  1f:	movups XMMWORD PTR [rdi+0x10],xmm0
  23:	ret

$ llvm-objdump-18 -d --no-show-raw-insn structs.arm.o | tail -n +6
0000000000000000 <make_pair>:
       0:      	ret

0000000000000004 <make_big>:
       4:      	stp	x0, x0, [x8]
       8:      	stp	x0, x0, [x8, #0x10]
       c:      	ret
```

---

## Step through a call: the files

The GDB script steps to the `call`, into the function, to the `ret`, and back.

```c step.c
/* A call to step through in GDB, one instruction at a time. */
#include <stdio.h>

__attribute__((noinline))
long add3(long a, long b, long c) {
    long t = a + b;
    return t + c;
}

int main(void) {
    long r = add3(10, 20, 30);
    printf("%ld\n", r);
    return 0;
}
```

```txt step.gdb
set pagination off
set confirm off
set disassembly-flavor intel
set style enabled off
set debuginfod enabled off
break *main
run > /dev/null
echo --- step to the call instruction (opcode e8)\n
while *(unsigned char *)$pc != 0xe8
  stepi
end
x/2i $pc
printf "rdi=%ld rsi=%ld rdx=%ld\n", $rdi, $rsi, $rdx
printf "rsp=%p\n", $rsp
echo --- stepi: the call\n
stepi
x/i $pc
printf "rsp=%p\n", $rsp
x/a $rsp
echo --- stepi 3: endbr64, push rbp, mov rbp,rsp\n
stepi 3
x/i $pc
printf "rsp=%p rbp=%p\n", $rsp, $rbp
x/2a $rbp
echo --- step to the ret (opcode c3)\n
while *(unsigned char *)$pc != 0xc3
  stepi
end
x/i $pc
printf "rax=%ld rsp=%p\n", $rax, $rsp
x/a $rsp
echo --- stepi: the ret\n
stepi
x/i $pc
printf "rax=%ld rsp=%p\n", $rax, $rsp
kill
```

```sh
gcc -g -O0 step.c -o step
gdb -q -batch -x step.gdb ./step
```

---

## Step through a call: the output

(trimmed: the source lines GDB prints after every step are left out)

- `call` moves `rsp` down by 8 and stores the return address, `main+32`, there.
- After the prologue, `rbp` points at main's saved `rbp`; the return address is 8 bytes above.
- After `ret`, `rsp` is back where it was before the call, and the result is in `rax`.

```output
$ gdb -q -batch -x step.gdb ./step
Breakpoint 1 at 0x1179: file step.c, line 10.

Breakpoint 1, main () at step.c:10
--- step to the call instruction (opcode e8)
=> 0x555555555194 <main+27>:	call   0x555555555149 <add3>
   0x555555555199 <main+32>:	mov    QWORD PTR [rbp-0x8],rax
rdi=10 rsi=20 rdx=30
rsp=0x7fffffffe3c0
--- stepi: the call
add3 (a=0, b=0, c=0) at step.c:5
=> 0x555555555149 <add3>:	endbr64
rsp=0x7fffffffe3b8
0x7fffffffe3b8:	0x555555555199 <main+32>
--- stepi 3: endbr64, push rbp, mov rbp,rsp
=> 0x555555555151 <add3+8>:	mov    QWORD PTR [rbp-0x18],rdi
rsp=0x7fffffffe3b0 rbp=0x7fffffffe3b0
0x7fffffffe3b0:	0x7fffffffe3d0	0x555555555199 <main+32>
--- step to the ret (opcode c3)
=> 0x555555555178 <add3+47>:	ret
rax=60 rsp=0x7fffffffe3b8
0x7fffffffe3b8:	0x555555555199 <main+32>
--- stepi: the ret
=> 0x555555555199 <main+32>:	mov    QWORD PTR [rbp-0x8],rax
rax=60 rsp=0x7fffffffe3c0
[Inferior 1 (process 926275) killed]
```

---

## A backtrace by hand

Every frame starts with the caller's saved `rbp` and the return address, so the frames form a linked list.

- Match each return address with the symbol table: `inner`, `middle`, `main`.
- Stack addresses change from run to run. It needs `-fno-omit-frame-pointer`.

```c walk.c
/* Walk the chain of saved frame pointers by hand: this is a backtrace. */
#include <stdio.h>

struct frame {
    struct frame *up;      /* [rbp]     the caller's saved rbp */
    void *ret;             /* [rbp + 8] the return address     */
};

__attribute__((noinline)) void walk(void) {
    struct frame *f = __builtin_frame_address(0);
    for (int i = 0; i < 3; i++) {      /* walk, inner, middle */
        printf("#%d  frame %p  returns to %p\n", i, (void *)f, f->ret);
        f = f->up;
    }
}
__attribute__((noinline)) void inner(void)  { walk();  puts("inner done"); }
__attribute__((noinline)) void middle(void) { inner(); puts("middle done"); }

int main(void) {
    middle();
    return 0;
}
```

```sh
gcc -O1 -fno-omit-frame-pointer -no-pie walk.c -o walk
./walk
nm -n walk | grep -E ' T (main|middle|inner|walk)$'
```

```output
$ ./walk
#0  frame 0x7fffa6d0deb0  returns to 0x4011b8
#1  frame 0x7fffa6d0dec0  returns to 0x4011d3
#2  frame 0x7fffa6d0ded0  returns to 0x4011ee
inner done
middle done

$ nm -n walk | grep -E ' T (main|middle|inner|walk)$'
0000000000401156 T walk
00000000004011ab T inner
00000000004011c6 T middle
00000000004011e1 T main
```

---

## The red zone

- `leaf` writes below `rsp` without moving it: the System V ABI reserves 128 bytes there.
- With `-mno-red-zone` (used by the kernel) the `sub` and `add` come back.

```c redzone.c
/* leaf() calls nobody, so it may use the 128 bytes below rsp without moving rsp. */
long leaf(long a, long b) {
    volatile long x = a;       /* volatile: force real stack slots */
    volatile long y = b;
    return x * y;
}
```

```sh
gcc -O2 -fcf-protection=none -c redzone.c -o redzone.o
objdump -d --no-show-raw-insn -M intel redzone.o | tail -n +7
gcc -O2 -fcf-protection=none -mno-red-zone -c redzone.c -o noredzone.o
objdump -d --no-show-raw-insn -M intel noredzone.o | tail -n +7
```

```output
$ objdump -d --no-show-raw-insn -M intel redzone.o | tail -n +7
0000000000000000 <leaf>:
   0:	mov    QWORD PTR [rsp-0x10],rdi
   5:	mov    QWORD PTR [rsp-0x8],rsi
   a:	mov    rax,QWORD PTR [rsp-0x10]
   f:	mov    rdx,QWORD PTR [rsp-0x8]
  14:	imul   rax,rdx
  18:	ret

$ objdump -d --no-show-raw-insn -M intel noredzone.o | tail -n +7
0000000000000000 <leaf>:
   0:	sub    rsp,0x10
   4:	mov    QWORD PTR [rsp],rdi
   8:	mov    QWORD PTR [rsp+0x8],rsi
   d:	mov    rax,QWORD PTR [rsp]
  11:	mov    rdx,QWORD PTR [rsp+0x8]
  16:	add    rsp,0x10
  1a:	imul   rax,rdx
  1e:	ret
```

---

## Breaking the callee-saved promise: the code

`bad_twice` uses `rbx` without restoring it.

```asm clobber.S
# Two functions in assembly. Both use rbx; only the second one gives it back.
    .intel_syntax noprefix
    .text
    .globl bad_twice, good_twice
bad_twice:                  # long bad_twice(long x)
    mov  rbx, rdi           # rbx belongs to the caller: broken promise
    lea  rax, [rbx + rbx]
    ret
good_twice:
    push rbx                # save the caller's value
    mov  rbx, rdi
    lea  rax, [rbx + rbx]
    pop  rbx                # restore it
    ret
    .section .note.GNU-stack,"",@progbits
```

```c clobber_main.c
#include <stdio.h>
#include <stdlib.h>

long bad_twice(long x);
long good_twice(long x);

__attribute__((noinline))
long total(long (*fn)(long), long start) {
    long r = fn(7);
    return start + r;           /* start must survive the call */
}

int main(void) {
    long start = atol("1000");
    printf("good: 1000 + 2*7 = %ld\n", total(good_twice, start));
    printf("bad:  1000 + 2*7 = %ld\n", total(bad_twice, start));
    return 0;
}
```

---

## Breaking the callee-saved promise: the run

- GCC keeps `start` in `rbx`, because `rbx` must survive the call.
- The bad version returns 7 + 14 = 21: `start` was overwritten. No crash, no warning.

```sh
gcc -O2 -fcf-protection=none clobber_main.c clobber.S -o clobber
objdump -d --no-show-raw-insn -M intel --disassemble=total clobber | grep '^ '
./clobber
```

```output
$ objdump -d --no-show-raw-insn -M intel --disassemble=total clobber | grep '^ '
    11c0:	push   rbx
    11c1:	mov    rax,rdi
    11c4:	mov    rbx,rsi
    11c7:	mov    edi,0x7
    11cc:	call   rax
    11ce:	add    rax,rbx
    11d1:	pop    rbx
    11d2:	ret

$ ./clobber
good: 1000 + 2*7 = 1014
bad:  1000 + 2*7 = 21
```

---

## A misaligned stack: the code

At every `call`, `rsp` must be a multiple of 16.

```asm align.S
# Calls show() with rsp aligned, or 8 bytes off.
    .intel_syntax noprefix
    .text
    .globl call_aligned, call_misaligned
call_aligned:
    sub  rsp, 8             # on entry rsp is 16n + 8; now a multiple of 16
    call show
    add  rsp, 8
    ret
call_misaligned:
    call show               # rsp is still 16n + 8: against the ABI
    ret
    .section .note.GNU-stack,"",@progbits
```

```c align_main.c
#include <emmintrin.h>
#include <stdint.h>
#include <stdio.h>

void call_aligned(void);
void call_misaligned(void);

void show(void) {
    volatile __m128i v = _mm_set1_epi32(42);   /* a 16-byte local */
    printf("  address of v ends in 0x%x\n", (unsigned)((uintptr_t)&v & 15));
}

int main(void) {
    setbuf(stdout, NULL);
    puts("aligned call:");
    call_aligned();
    puts("misaligned call:");
    call_misaligned();
    return 0;
}
```

---

## A misaligned stack: the crash

- `movaps` requires a 16-byte aligned address, and `rsp - 0x18` ends in 8 here.
- A crash on `movaps` with a valid-looking pointer: check the stack alignment first.

```sh
gcc -O2 align_main.c align.S -o align
./align
gdb -q -batch -ex 'set disassembly-flavor intel' -ex run -ex 'x/i $pc' -ex 'p $rsp' ./align 2>&1 | tail -n 5
```

```output
$ ./align
aligned call:
  address of v ends in 0x0
misaligned call:
Segmentation fault (core dumped)

$ gdb -q -batch -ex 'set disassembly-flavor intel' -ex run -ex 'x/i $pc' -ex 'p $rsp' ./align 2>&1 | tail -n 5

Program received signal SIGSEGV, Segmentation fault.
0x00005555555551bc in show ()
=> 0x5555555551bc <show+28>:	movaps XMMWORD PTR [rsp-0x18],xmm0
$1 = (void *) 0x7fffffffe3c0
```

---

## Variadic calls

`al` tells `printf` how many vector registers carry arguments (an upper bound).

- `ints`: `xor eax,eax`, none. `doubles`: `mov eax,0x2`, two.

```c variadic.c
int printf(const char *, ...);

void ints(long n)      { printf("%ld\n", n); }
void doubles(double x) { printf("%f %f\n", x, x); }
```

```sh
gcc -O2 -fcf-protection=none -c variadic.c -o variadic.o
objdump -dr --no-show-raw-insn -M intel variadic.o | tail -n +7
```

```output
$ objdump -dr --no-show-raw-insn -M intel variadic.o | tail -n +7
0000000000000000 <ints>:
   0:	mov    rsi,rdi
   3:	xor    eax,eax
   5:	lea    rdi,[rip+0x0]        # c <ints+0xc>
			8: R_X86_64_PC32	.LC0-0x4
   c:	jmp    11 <ints+0x11>
			d: R_X86_64_PLT32	printf-0x4
  11:	data16 cs nop WORD PTR [rax+rax*1+0x0]
  1c:	nop    DWORD PTR [rax+0x0]

0000000000000020 <doubles>:
  20:	movapd xmm1,xmm0
  24:	lea    rdi,[rip+0x0]        # 2b <doubles+0xb>
			27: R_X86_64_PC32	.LC1-0x4
  2b:	mov    eax,0x2
  30:	jmp    35 <doubles+0x15>
			31: R_X86_64_PLT32	printf-0x4
```

---

## Cheat sheet

- x86-64 Linux arguments: `rdi rsi rdx rcx r8 r9`, `xmm0` to `xmm7`, then the stack. Result: `rax` (and `rdx`), `xmm0`.
- AArch64 arguments: `x0` to `x7`, `v0` to `v7`, then the stack. Result: `x0`, `d0`.
- Callee-saved: `rbx rbp r12-r15` on x86-64; `x19-x29` and the low 64 bits of `v8-v15` on AArch64.
- Return address: pushed by `call` on x86-64; in `x30` after `bl` on AArch64.
- Large structs come back through a hidden pointer: `rdi`, or `x8`.
- `rsp` is a multiple of 16 at every `call`; leaf functions own 128 bytes below `rsp`.
- Linux system calls use `r10` instead of `rcx` for argument 4.
- Windows x64: `rcx rdx r8 r9` plus a shadow store, and `rdi`/`rsi` are callee-saved.

Next: **arch09**, SIMD basics
