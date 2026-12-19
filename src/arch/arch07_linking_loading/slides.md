<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       a file from demo/ (must match it exactly)
  ```sh             commands to type (run them in demo/)
  ```output         what they printed (real, from demo/out.txt, a small VPS)
-->

## What you need

**gcc** (with the static libc, `libc6-dev`), **binutils**, **strace** and **gdb**. These outputs are from a small VPS: Ubuntu 24.04, gcc 13.3, binutils 2.42, glibc 2.39, gdb 15.1. `demo/run.sh` runs everything below and deletes the binaries at the end.

- Run the commands from `demo/`. Addresses differ on every machine and run.

```sh
gcc --version | head -1 && ld --version | head -1 && ldd --version | head -1
```

```output
$ gcc --version | head -1 && ld --version | head -1 && ldd --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
GNU ld (GNU Binutils for Ubuntu) 2.42
ldd (Ubuntu GLIBC 2.39-0ubuntu8.12) 2.39
```

---

## Static vs dynamic: size and type

The same program linked two ways.

```c hello.c
// hello.c: the smallest program that needs libc.
#include <stdio.h>

int main(void) {
    puts("hello, loader");
    return 0;
}
```

```sh
gcc -O2 hello.c -o hello_dyn && gcc -O2 -static hello.c -o hello_static && ls -l hello_dyn hello_static | awk '{print $5, $9}'
file hello_dyn hello_static | sed 's/, BuildID[^,]*//'
```

```output
$ gcc -O2 hello.c -o hello_dyn && gcc -O2 -static hello.c -o hello_static && ls -l hello_dyn hello_static | awk '{print $5, $9}'
15960 hello_dyn
785336 hello_static
$ file hello_dyn hello_static | sed 's/, BuildID[^,]*//'
hello_dyn:    ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0, not stripped
hello_static: ELF 64-bit LSB executable, x86-64, version 1 (GNU/Linux), statically linked, for GNU/Linux 3.2.0, not stripped
```

---

## Static vs dynamic: dependencies and startup

- The dynamic binary needs the vDSO, libc and the loader; the static one needs nothing.
- The loader's work shows in strace: it opens `/etc/ld.so.cache`, then libc, and maps libc's segments.

```sh
ldd hello_dyn hello_static
strace ./hello_dyn 2>&1 | wc -l; strace ./hello_static 2>&1 | wc -l
strace ./hello_dyn 2>&1 | grep -E 'execve|openat|mmap.*3, 0' | cut -c1-90
```

```output
$ ldd hello_dyn hello_static
hello_dyn:
	linux-vdso.so.1 (0x00007ffc49fe4000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007683cf600000)
	/lib64/ld-linux-x86-64.so.2 (0x00007683cf9e1000)
hello_static:
	not a dynamic executable
$ strace ./hello_dyn 2>&1 | wc -l; strace ./hello_static 2>&1 | wc -l
37
19
$ strace ./hello_dyn 2>&1 | grep -E 'execve|openat|mmap.*3, 0' | cut -c1-90
execve("./hello_dyn", ["./hello_dyn"], 0x7ffc627235f0 /* 42 vars */) = 0
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
mmap(NULL, 32364, PROT_READ, MAP_PRIVATE, 3, 0) = 0x7300fa100000
openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
mmap(NULL, 2174352, PROT_READ, MAP_PRIVATE|MAP_DENYWRITE, 3, 0) = 0x7300f9e00000
mmap(0x7300f9e28000, 1609728, PROT_READ|PROT_EXEC, MAP_PRIVATE|MAP_FIXED|MAP_DENYWRITE, 3,
mmap(0x7300f9fb1000, 323584, PROT_READ, MAP_PRIVATE|MAP_FIXED|MAP_DENYWRITE, 3, 0x1b1000) 
mmap(0x7300fa000000, 24576, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_FIXED|MAP_DENYWRITE, 3, 
```

---

## A shared library

`-fPIC -shared` plus a soname. The symlink `libgreet.so` is only for the linker's `-lgreet`.

```c greet.h
// greet.h: the interface of our shared library, libgreet.so.1
#pragma once

void greet(const char *who);
```

```c greet.c
// greet.c: a tiny shared library. Built with -fPIC -shared into libgreet.so.1.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "greet.h"

void greet(const char *who) {
    char *msg = malloc(strlen(who) + 8);     // one malloc, so the spy has something to see
    strcpy(msg, "hello, ");
    strcat(msg, who);
    puts(msg);
    free(msg);
}
```

```sh
gcc -O2 -fPIC -shared -Wl,-soname,libgreet.so.1 greet.c -o libgreet.so.1 && ln -sf libgreet.so.1 libgreet.so && ls libgreet*
```

```output
$ gcc -O2 -fPIC -shared -Wl,-soname,libgreet.so.1 greet.c -o libgreet.so.1 && ln -sf libgreet.so.1 libgreet.so && ls libgreet*
libgreet.so
libgreet.so.1
```

---

## Linked fine, fails to start

`-L.` helps the linker only; the loader does not search the current directory.

```c app.c
// app.c: uses libgreet.so.1, which the dynamic loader must find at run time.
#include "greet.h"

int main(void) {
    greet("shared library");
    return 0;
}
```

```sh
gcc -O2 app.c -L. -lgreet -o app && ./app
LD_LIBRARY_PATH=. ./app
```

```output
$ gcc -O2 app.c -L. -lgreet -o app && ./app
./app: error while loading shared libraries: libgreet.so.1: cannot open shared object file: No such file or directory
$ LD_LIBRARY_PATH=. ./app
hello, shared library
```

---

## RUNPATH and the loader's search

- `$ORIGIN` is the executable's directory. The program records `NEEDED` sonames and a `RUNPATH`.
- `BIND_NOW` is on by default with Ubuntu's gcc.
- `LD_DEBUG=libs` shows every file the loader tries, and the order of the initialisers.

```sh
gcc -O2 app.c -L. -lgreet -Wl,-rpath,'$ORIGIN' -o app && readelf -d app | grep -E 'NEEDED|RUNPATH|FLAGS' && ./app
LD_DEBUG=libs ./app 2>&1 | grep -E 'find library|trying file|calling init' | sed -e 's/^ *[0-9]*: *//' -e "s|$PWD|.|g"
```

```output
$ gcc -O2 app.c -L. -lgreet -Wl,-rpath,'$ORIGIN' -o app && readelf -d app | grep -E 'NEEDED|RUNPATH|FLAGS' && ./app
 0x0000000000000001 (NEEDED)             Shared library: [libgreet.so.1]
 0x0000000000000001 (NEEDED)             Shared library: [libc.so.6]
 0x000000000000001d (RUNPATH)            Library runpath: [$ORIGIN]
 0x000000000000001e (FLAGS)              BIND_NOW
 0x000000006ffffffb (FLAGS_1)            Flags: NOW PIE
hello, shared library
$ LD_DEBUG=libs ./app 2>&1 | grep -E 'find library|trying file|calling init' | sed -e 's/^ *[0-9]*: *//' -e "s|$PWD|.|g"
	find library=libgreet.so.1 [0]; searching
	  trying file=./glibc-hwcaps/x86-64-v3/libgreet.so.1
	  trying file=./glibc-hwcaps/x86-64-v2/libgreet.so.1
	  trying file=./libgreet.so.1
	find library=libc.so.6 [0]; searching
	  trying file=./libc.so.6
	  trying file=/lib/x86_64-linux-gnu/libc.so.6
	calling init: /lib64/ld-linux-x86-64.so.2
	calling init: /lib/x86_64-linux-gnu/libc.so.6
	calling init: ./libgreet.so.1
```

---

## PLT and GOT

- The call goes to the `puts@plt` stub, which jumps through the GOT slot at 0x4000.
- `R_X86_64_JUMP_SLOT` is the relocation the loader resolves into that slot.

```c lazy.c
// lazy.c: watch puts' GOT entry before and after the first call (see run.sh, gdb).
#include <stdio.h>

__attribute__((noinline)) void after(void) {
    __asm__ volatile("");                    // a place for a breakpoint after puts
}

int main(void) {
    puts("first call");
    after();
    puts("second call");
    return 0;
}
```

```sh
gcc -O1 lazy.c -o now && readelf -d now | grep FLAGS
gcc -O1 -Wl,-z,lazy lazy.c -o lazy && readelf -d lazy | grep FLAGS
objdump -d --no-show-raw-insn -j .plt.sec lazy | grep -A3 '<puts@plt>:'
objdump -R lazy | grep -E 'OFFSET|JUMP_SLOT'
```

```output
$ gcc -O1 lazy.c -o now && readelf -d now | grep FLAGS
 0x000000000000001e (FLAGS)              BIND_NOW
 0x000000006ffffffb (FLAGS_1)            Flags: NOW PIE
$ gcc -O1 -Wl,-z,lazy lazy.c -o lazy && readelf -d lazy | grep FLAGS
 0x000000006ffffffb (FLAGS_1)            Flags: PIE
$ objdump -d --no-show-raw-insn -j .plt.sec lazy | grep -A3 '<puts@plt>:'
0000000000001050 <puts@plt>:
    1050:	endbr64
    1054:	jmp    *0x2fa6(%rip)        # 4000 <puts@GLIBC_2.2.5>
    105a:	nopw   0x0(%rax,%rax,1)
$ objdump -R lazy | grep -E 'OFFSET|JUMP_SLOT'
OFFSET           TYPE              VALUE
0000000000004000 R_X86_64_JUMP_SLOT  puts@GLIBC_2.2.5
```

---

## Lazy binding in GDB

- With `-z lazy` the slot first points back into the program's `.plt` (the resolver path), and into libc after the first call.
- With the default `BIND_NOW` it already points into libc when `main` starts.

```sh
gdb -q -batch -ex 'break main' -ex run -ex "x/a &'puts@got.plt'" -ex 'break after' -ex continue -ex "x/a &'puts@got.plt'" ./lazy 2>&1 | grep got.plt
gdb -q -batch -ex 'break main' -ex run -ex "x/a &'puts@got.plt'" ./now 2>&1 | grep got.plt
```

```output
$ gdb -q -batch -ex 'break main' -ex run -ex "x/a &'puts@got.plt'" -ex 'break after' -ex continue -ex "x/a &'puts@got.plt'" ./lazy 2>&1 | grep got.plt
0x555555558000 <puts@got.plt>:	0x555555555030
0x555555558000 <puts@got.plt>:	0x7ffff7c87cc0 <__GI__IO_puts>
$ gdb -q -batch -ex 'break main' -ex run -ex "x/a &'puts@got.plt'" ./now 2>&1 | grep got.plt
0x555555557fd0 <puts@got.plt>:	0x7ffff7c87cc0 <__GI__IO_puts>
```

---

## An LD_PRELOAD malloc spy

`dlsym(RTLD_NEXT, "malloc")` finds libc's malloc behind ours.

```c mallocspy.c
// mallocspy.c: an LD_PRELOAD library that counts malloc and free calls in any
// dynamically linked program. Build: gcc -O2 -fPIC -shared mallocspy.c -o mallocspy.so
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void *(*real_malloc)(size_t);
static void (*real_free)(void *);
static unsigned long n_malloc, n_free, n_bytes;
static int verbose = -1;

static char boot[4096];                      // used only if dlsym itself calls malloc
static size_t boot_used;
static int in_dlsym;

static int out_fd = 2;

__attribute__((constructor)) static void start(void) {
    out_fd = dup(2);                         // a private copy: some programs close stderr at exit
}

static void say(const char *s) {             // no stdio, no malloc
    ssize_t r = write(out_fd, s, strlen(s));
    (void)r;
}

void *malloc(size_t size) {
    if (!real_malloc) {
        if (in_dlsym) {                      // re-entered from dlsym: serve from boot[]
            void *p = boot + boot_used;
            boot_used += (size + 15) & ~(size_t)15;
            return p;
        }
        in_dlsym = 1;
        real_malloc = (void *(*)(size_t))dlsym(RTLD_NEXT, "malloc");   // the next malloc: libc's
        in_dlsym = 0;
    }
    void *p = real_malloc(size);
    n_malloc++;
    n_bytes += size;
    if (verbose < 0)
        verbose = getenv("SPY_VERBOSE") != NULL;
    if (verbose) {
        char b[96];
        snprintf(b, sizeof b, "[spy] malloc(%zu) = %p\n", size, p);
        say(b);
    }
    return p;
}

void free(void *p) {
    if (!p || ((char *)p >= boot && (char *)p < boot + sizeof boot))
        return;
    if (!real_free)
        real_free = (void (*)(void *))dlsym(RTLD_NEXT, "free");
    n_free++;
    real_free(p);
}

__attribute__((destructor)) static void report(void) {
    char b[128];
    snprintf(b, sizeof b, "[spy] %lu malloc calls, %lu bytes, %lu frees\n", n_malloc, n_bytes, n_free);
    say(b);
}
```

---

## The spy at work

- 22 bytes is greet's message, 4096 bytes is stdout's buffer.
- The report comes first because piped stdout is flushed after the library destructors run.

```sh
gcc -O2 -Wall -fPIC -shared mallocspy.c -o mallocspy.so
LD_PRELOAD=./mallocspy.so ./app
SPY_VERBOSE=1 LD_PRELOAD=./mallocspy.so ./app
LD_PRELOAD=./mallocspy.so ls / > /dev/null
```

```output
$ LD_PRELOAD=./mallocspy.so ./app
[spy] 2 malloc calls, 4118 bytes, 1 frees
hello, shared library
$ SPY_VERBOSE=1 LD_PRELOAD=./mallocspy.so ./app
[spy] malloc(22) = 0x55fcf47392a0
[spy] malloc(4096) = 0x55fcf47392c0
[spy] 2 malloc calls, 4118 bytes, 1 frees
hello, shared library
$ LD_PRELOAD=./mallocspy.so ls / > /dev/null
[spy] 69 malloc calls, 42984 bytes, 10 frees
```

---

## Who binds to whom, and where it stops

- Calls to malloc from libc, the program and libgreet all bind to the spy; the spy's own lookup binds to libc.
- A static binary has no loader, so `LD_PRELOAD` has no effect.

```sh
LD_DEBUG=bindings LD_PRELOAD=./mallocspy.so ./app 2>&1 | grep -E "symbol \`(malloc|greet)'" | sed -e 's/^ *[0-9]*: *//' -e "s|$PWD|.|g"
LD_PRELOAD=./mallocspy.so ./hello_static
```

```output
$ LD_DEBUG=bindings LD_PRELOAD=./mallocspy.so ./app 2>&1 | grep -E "symbol \`(malloc|greet)'" | sed -e 's/^ *[0-9]*: *//' -e "s|$PWD|.|g"
	binding file /lib/x86_64-linux-gnu/libc.so.6 [0] to ./mallocspy.so [0]: normal symbol `malloc' [GLIBC_2.2.5]
	binding file ./app [0] to ./libgreet.so.1 [0]: normal symbol `greet'
	binding file ./app [0] to ./mallocspy.so [0]: normal symbol `malloc' [GLIBC_2.2.5]
	binding file ./libgreet.so.1 [0] to ./mallocspy.so [0]: normal symbol `malloc' [GLIBC_2.2.5]
	binding file ./mallocspy.so [0] to /lib/x86_64-linux-gnu/libc.so.6 [0]: normal symbol `malloc'
$ LD_PRELOAD=./mallocspy.so ./hello_static
hello, loader
```

---

## Cheat sheet

- `gcc -static`: library code copied in; no loader, no `LD_PRELOAD`.
- `-fPIC -shared -Wl,-soname,libX.so.1` makes a shared library; programs record the soname as `NEEDED`.
- `-Wl,-rpath,'$ORIGIN'`: look next to the executable (written as `RUNPATH`).
- Loader search: RPATH (no RUNPATH), `LD_LIBRARY_PATH`, RUNPATH, `/etc/ld.so.cache`, default dirs.
- `LD_DEBUG=libs` (search), `LD_DEBUG=bindings` (who resolves to whom).
- Calls into libraries: PLT stub, then an indirect jump through a GOT slot.
- `-z lazy`: resolve on first call; `-z now` + `-z relro`: resolve at start, GOT read-only.
- `LD_PRELOAD` + `dlsym(RTLD_NEXT, ...)` wraps any dynamically linked function.

Next: **arch08_calling_conventions**, calling conventions and the stack.
