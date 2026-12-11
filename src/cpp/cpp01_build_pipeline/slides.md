<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cpp file.cpp   source file (the word after the language is the file name)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

A Linux shell with g++ and binutils (`nm`, `objdump`, `c++filt`) plus the `file` tool. These outputs are from Ubuntu 24.04 on x86-64:

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Put the three files from the next slide in one empty folder and run every command from there.

---

## The example: one header, two source files

```cpp greet.h
#pragma once

void greet(const char* name);
```

```cpp greet.cpp
#include "greet.h"
#include <cstdio>

void greet(const char* name) {
    std::printf("Hello, %s!\n", name);
}
```

```cpp main.cpp
#include "greet.h"

int main() {
    greet("systems");
    return 0;
}
```

`main.cpp` only sees the **declaration** of `greet`, never its body. The whole build is designed around that split.

---

## g++ is a driver

`-###` prints the programs g++ would run, without running them:

```sh
g++ -### -c greet.cpp 2>&1 | grep -E '^ ' | cut -c1-110
```

```output
 /usr/libexec/gcc/x86_64-linux-gnu/13/cc1plus -quiet -imultiarch x86_64-linux-gnu -D_GNU_SOURCE greet.cpp -qui
 as --64 -o greet.o /tmp/ccTcjthb.s
```

- `cc1plus` is the real C++ compiler (preprocessor built in); it writes assembly to a temp `.s` file
- `as` is the assembler, which turns that into `greet.o`
- linking (not shown here, because of `-c`) is done by `collect2`, which calls the linker `ld`

---

## Stage 1: preprocess

```sh
g++ -E main.cpp
```

```output
# 0 "main.cpp"
# 0 "<built-in>"
# 0 "<command-line>"
# 1 "/usr/include/stdc-predef.h" 1 3 4
# 0 "<command-line>" 2
# 1 "main.cpp"
# 1 "greet.h" 1
       

void greet(const char* name);
# 2 "main.cpp" 2

int main() {
    greet("systems");
    return 0;
}
```

- the `#include` line is replaced by the text of `greet.h`: include is copy and paste
- `# 1 "greet.h" 1` lines are **line markers**, so errors still point at the right file and line
- the result is one **translation unit**; the compiler sees only this, never the other files

---

## One include can be huge

```sh
echo '#include <iostream>' | g++ -E -x c++ - | wc -l
```

```output
36581
```

Every `.cpp` that includes `<iostream>` makes the compiler read about 36,000 lines. A big reason large C++ projects build slowly.

---

## Stage 2: compile to assembly

```sh
g++ -S -O2 greet.cpp -o - | grep -v '^\s*\.\(cfi\|file\|ident\|section\|size\|type\|p2align\|globl\)' | head -30
```

```output
	.text
.LC0:
	.string	"Hello, %s!\n"
	.text
_Z5greetPKc:
.LFB32:
	endbr64
	movq	%rdi, %rdx
	leaq	.LC0(%rip), %rsi
	movl	$2, %edi
	xorl	%eax, %eax
	jmp	__printf_chk@PLT
.LFE32:
```

(trimmed: the `.note.gnu.property` block after `.LFE32:` is left out.)

- the format string became the label `.LC0`
- with `-O2`, Ubuntu's default fortify setting turns `printf` into the checked `__printf_chk`, reached by a tail `jmp`
- the function's label is not `greet` but `_Z5greetPKc`: a **mangled** name

---

## Stage 3: object files and symbols

```sh
g++ -c main.cpp greet.cpp
file greet.o
nm greet.o
nm main.o
nm -C main.o
echo _Z5greetPKc | c++filt
```

```output
greet.o: ELF 64-bit LSB relocatable, x86-64, version 1 (SYSV), not stripped
0000000000000000 T _Z5greetPKc
                 U printf
                 U _Z5greetPKc
0000000000000000 T main
                 U greet(char const*)
0000000000000000 T main
greet(char const*)
```

- **relocatable**: addresses in a `.o` are not final yet
- `T` = defined in `.text` (code), `U` = undefined, needed from elsewhere
- `greet.o` defines greet and needs `printf`; `main.o` defines `main` and needs greet
- `_Z5greetPKc` encodes the parameter type (`PKc` = pointer to const char) so overloads get different symbols; `-C` / `c++filt` demangle it

---

## A call to an unknown address

```sh
g++ -c main.cpp
objdump -dr --no-show-raw-insn main.o | sed -n '/<main>:/,$p'
objdump -d main.o | grep call
```

```output
0000000000000000 <main>:
   0:	endbr64
   4:	push   %rbp
   5:	mov    %rsp,%rbp
   8:	lea    0x0(%rip),%rax        # f <main+0xf>
			b: R_X86_64_PC32	.rodata-0x4
   f:	mov    %rax,%rdi
  12:	call   17 <main+0x17>
			13: R_X86_64_PLT32	_Z5greetPKc-0x4
  17:	mov    $0x0,%eax
  1c:	pop    %rbp
  1d:	ret
  12:	e8 00 00 00 00       	call   17 <main+0x17>
```

- the call is `e8` plus **four zero bytes**: a placeholder
- the **relocation** below it says: patch the bytes at offset `13` with the address of `_Z5greetPKc`
- the string `"systems"` gets a relocation too (`.rodata`)

---

## Stage 4: link and run

```sh
g++ main.o greet.o -o hello
./hello
nm -C hello | grep -E ' (T|U) ' | head -20
```

```output
Hello, systems!
0000000000001167 T greet(char const*)
                 U __libc_start_main@GLIBC_2.34
0000000000001198 T _fini
0000000000001000 T _init
0000000000001060 T _start
0000000000001149 T main
                 U printf@GLIBC_2.2.5
```

- `greet` and `main` now have real addresses, and the call in `main` is patched
- `_start`, `_init`, `_fini` came from objects you never wrote
- `printf` and `__libc_start_main` are still `U`: they come from the shared C library at run time

---

## What the linker adds

```sh
g++ -### main.o greet.o -o hello 2>&1 | grep collect2 | tr ' ' '\n' | grep -E 'crt[^/]*\.o|^main.o|^greet.o|^-l|as-needed' | sed 's#.*/##'
```

```output
--as-needed
Scrt1.o
crti.o
crtbeginS.o
main.o
greet.o
-lm
-lgcc_s
-lgcc
-lc
-lgcc_s
-lgcc
crtendS.o
crtn.o
```

- `Scrt1.o` provides `_start`, which calls libc's start routine, which calls `main`
- `crti`/`crtbegin` and `crtend`/`crtn` wrap your objects with init/fini code
- libraries: libm, libgcc, libc; `--as-needed` means a library is only kept if something actually uses it

---

## Link errors come from ld, not the compiler

Leave out `greet.cpp`:

```sh
g++ main.cpp -o broken
```

```output
/usr/bin/ld: /tmp/ccJfrL9s.o: in function `main':
main.cpp:(.text+0x13): undefined reference to `greet(char const*)'
collect2: error: ld returned 1 exit status
```

Or define `greet` twice:

```cpp greet2.cpp
// A second, conflicting definition of greet, to trigger the ODR link error.
#include "greet.h"
#include <cstdio>

void greet(const char* name) {
    std::printf("Hi, %s!\n", name);
}
```

```sh
g++ main.cpp greet.cpp greet2.cpp -o dup
```

```output
/usr/bin/ld: /tmp/ccUgQNpZ.o: in function `greet(char const*)':
greet2.cpp:(.text+0x0): multiple definition of `greet(char const*)'; /tmp/ccMdc0Io.o:greet.cpp:(.text+0x0): first defined here
collect2: error: ld returned 1 exit status
```

- each file compiled fine on its own; only the linker sees all of them
- `+0x13` is the same offset as the relocation in `main.o`
- two definitions break the **one definition rule** (ODR)

---

## The rest happens at load time

```sh
ldd hello
```

```output
	linux-vdso.so.1 (0x0000795b60788000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x0000795b60400000)
	/lib64/ld-linux-x86-64.so.2 (0x0000795b6078a000)
```

- `libc.so.6` is loaded when the program starts, by the dynamic loader `ld-linux-x86-64.so.2`, which fills in `printf`
- no `libstdc++`: the program never used the C++ library, and `--as-needed` dropped it
- the addresses change on every run (ASLR)

---

## Cheat sheet

- `g++` is a **driver**: `cc1plus` (preprocess + compile), `as` (assemble), `collect2`/`ld` (link); see it with `-###`
- `-E` preprocess only, `-S` stop at assembly, `-c` stop at object files
- `#include` is textual copy-paste; one `.cpp` after preprocessing = one **translation unit**
- the compiler sees one translation unit at a time; a declaration is a promise checked by the linker
- C++ names are **mangled** to encode parameter types; `nm -C` / `c++filt` demangle, `extern "C"` turns it off
- `.o` files are relocatable: `T` defined, `U` undefined, calls are placeholders plus **relocations**
- the linker resolves symbols, patches relocations and adds startup code (`Scrt1.o`, `crti.o`, ...)
- "undefined reference" / "multiple definition" are **linker** errors
- shared libraries (`ldd`) are finished by the dynamic loader at run time

Next: **cpp02**, object lifetime and storage duration.
