## What you need

An x86-64 Linux shell with `gcc` and `strace`. These outputs are from **gcc 13.3** and **strace 6.8** on Ubuntu 24.04 under WSL 2:

```sh
uname -r
```

```output
6.18.33.2-microsoft-standard-WSL2
```

Put the four `.c` files from the next slides in one folder and build them all:

```sh
gcc -O2 -o hello hello.c && gcc -O2 -o raw raw.c && gcc -O2 -o buffered buffered.c && gcc -O2 -o cost cost.c
```

---

## Hello, under strace

```c hello.c
#include <stdio.h>

int main(void) {
    printf("Hello, syscalls!\n");
    return 0;
}
```

```sh
./hello
strace ./hello
```

```output
Hello, syscalls!
execve("./hello", ["./hello"], 0x7ffdefa08a90 /* 22 vars */) = 0
brk(NULL)                               = 0x569272b17000
mmap(NULL, 8192, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0) = 0x71fe34347000
access("/etc/ld.so.preload", R_OK)      = -1 ENOENT (No such file or directory)
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
fstat(3, {st_mode=S_IFREG|0644, st_size=57144, ...}) = 0
mmap(NULL, 57144, PROT_READ, MAP_PRIVATE, 3, 0) = 0x71fe34339000
close(3)                                = 0
openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
read(3, "\177ELF\2\1\1\3\0\0\0\0\0\0\0\0\3\0>\0\1\0\0\0\220\243\2\0\0\0\0\0"..., 832) = 832
pread64(3, "\6\0\0\0\4\0\0\0@\0\0\0\0\0\0\0@\0\0\0\0\0\0\0@\0\0\0\0\0\0\0"..., 784, 64) = 784
fstat(3, {st_mode=S_IFREG|0755, st_size=2129424, ...}) = 0
pread64(3, "\6\0\0\0\4\0\0\0@\0\0\0\0\0\0\0@\0\0\0\0\0\0\0@\0\0\0\0\0\0\0"..., 784, 64) = 784
mmap(NULL, 2174352, PROT_READ, MAP_PRIVATE|MAP_DENYWRITE, 3, 0) = 0x71fe34000000
mmap(0x71fe34028000, 1609728, PROT_READ|PROT_EXEC, MAP_PRIVATE|MAP_FIXED|MAP_DENYWRITE, 3, 0x28000) = 0x71fe34028000
mmap(0x71fe341b1000, 323584, PROT_READ, MAP_PRIVATE|MAP_FIXED|MAP_DENYWRITE, 3, 0x1b1000) = 0x71fe341b1000
mmap(0x71fe34200000, 24576, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_FIXED|MAP_DENYWRITE, 3, 0x1ff000) = 0x71fe34200000
mmap(0x71fe34206000, 52624, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_FIXED|MAP_ANONYMOUS, -1, 0) = 0x71fe34206000
close(3)                                = 0
mmap(NULL, 12288, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0) = 0x71fe34336000
arch_prctl(ARCH_SET_FS, 0x71fe34336740) = 0
set_tid_address(0x71fe34336a10)         = 1159
set_robust_list(0x71fe34336a20, 24)     = 0
rseq(0x71fe34337060, 0x20, 0, 0x53053053) = 0
mprotect(0x71fe34200000, 16384, PROT_READ) = 0
mprotect(0x56925f0e5000, 4096, PROT_READ) = 0
mprotect(0x71fe34387000, 8192, PROT_READ) = 0
prlimit64(0, RLIMIT_STACK, NULL, {rlim_cur=8192*1024, rlim_max=RLIM64_INFINITY}) = 0
munmap(0x71fe34339000, 57144)           = 0
fstat(1, {st_mode=S_IFREG|0644, st_size=2257, ...}) = 0
getrandom("\x4a\xd9\xd9\xf0\xca\xca\xb4\xd1", 8, GRND_NONBLOCK) = 8
brk(NULL)                               = 0x569272b17000
brk(0x569272b38000)                     = 0x569272b38000
write(1, "Hello, syscalls!\n", 17Hello, syscalls!
)      = 17
exit_group(0)                           = ?
+++ exited with 0 +++
```

- `execve` loads the program, then the dynamic loader opens and `mmap`s `libc.so.6`
- `arch_prctl`, `set_robust_list`, `rseq`, `mprotect`: thread and security setup
- the one call we wrote is near the end: `write(1, ..., 17)`, then `exit_group(0)`
- the program's own text lands in the middle of strace's `write` line, because both went to the same place

---

## Count instead of print

```sh
strace -c ./hello
```

```output
Hello, syscalls!
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
  0.00    0.000000           0         1           read
  0.00    0.000000           0         1           write
  0.00    0.000000           0         2           close
  0.00    0.000000           0         3           fstat
  0.00    0.000000           0         8           mmap
  0.00    0.000000           0         3           mprotect
  0.00    0.000000           0         1           munmap
  0.00    0.000000           0         3           brk
  0.00    0.000000           0         2           pread64
  0.00    0.000000           0         1         1 access
  0.00    0.000000           0         1           execve
  0.00    0.000000           0         1           arch_prctl
  0.00    0.000000           0         1           set_tid_address
  0.00    0.000000           0         2           openat
  0.00    0.000000           0         1           set_robust_list
  0.00    0.000000           0         1           prlimit64
  0.00    0.000000           0         1           getrandom
  0.00    0.000000           0         1           rseq
------ ----------- ----------- --------- --------- ----------------
100.00    0.000000           0        34         1 total
```

- one line of output cost **34 syscalls**, almost all of them program startup
- the one error is `access("/etc/ld.so.preload")`: the file does not exist, which is normal
- the times are all zero in this run; on another run they will show a few microseconds each

---

## Calling the kernel without the wrapper

```c raw.c
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>

int main(void) {
    const char msg[] = "via syscall()\n";
    syscall(SYS_write, 1, msg, sizeof msg - 1);           /* generic glibc helper */

    const char msg2[] = "via raw asm\n";
    long ret;
    __asm__ volatile ("syscall"                           /* x86-64 only */
                      : "=a"(ret)
                      : "a"(1L), "D"(1L), "S"(msg2), "d"(sizeof msg2 - 1)
                      : "rcx", "r11", "memory");

    int fd = open("/nope", O_RDONLY);                     /* libc wrapper */
    printf("open() = %d, errno = %d (%s)\n", fd, errno, strerror(errno));

    long raw = syscall(SYS_open, "/nope", O_RDONLY);
    printf("syscall(SYS_open) = %ld\n", raw);

    __asm__ volatile ("syscall" : "=a"(ret)
                      : "a"(2L), "D"("/nope"), "S"(0L)
                      : "rcx", "r11", "memory");
    printf("raw open = %ld (that is -ENOENT, ENOENT = %d)\n", ret, ENOENT);
    return 0;
}
```

The asm loads the syscall number into `rax` (1 = write, 2 = open) and the arguments into `rdi`, `rsi`, `rdx`. `rcx` and `r11` are listed as clobbered because the `syscall` instruction overwrites them.

---

## Two ways to write, three ways to fail

```sh
./raw
strace -e trace=write,open,openat ./raw > /dev/null
```

```output
via syscall()
via raw asm
open() = -1, errno = 2 (No such file or directory)
syscall(SYS_open) = -1
raw open = -2 (that is -ENOENT, ENOENT = 2)
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
write(1, "via syscall()\n", 14)         = 14
write(1, "via raw asm\n", 12)           = 12
openat(AT_FDCWD, "/nope", O_RDONLY)     = -1 ENOENT (No such file or directory)
open("/nope", O_RDONLY)                 = -1 ENOENT (No such file or directory)
open("/nope", O_RDONLY)                 = -1 ENOENT (No such file or directory)
write(1, "open() = -1, errno = 2 (No such "..., 118) = 118
+++ exited with 0 +++
```

- both hand-made writes are ordinary `write` calls to the kernel
- the wrappers return **-1 and set `errno`**; the raw instruction returns the kernel's real answer, **-2** (`-ENOENT`)
- libc's `open()` actually called **`openat`**: the library may use a newer syscall
- `printf`'s three lines went out as **one** `write` of 118 bytes, because stdout was not a terminal

---

## Buffering: one write or three

```c buffered.c
#include <stdio.h>

int main(int argc, char **argv) {
    for (int i = 1; i <= 3; i++) {
        printf("line %d\n", i);
        if (argc > 1) fflush(stdout);                     /* ./buffered flush */
    }
    return 0;
}
```

```sh
strace -e trace=write ./buffered > out.txt
strace -e trace=write ./buffered flush > out.txt
```

```output
write(1, "line 1\nline 2\nline 3\n", 21) = 21
+++ exited with 0 +++
write(1, "line 1\n", 7)                 = 7
write(1, "line 2\n", 7)                 = 7
write(1, "line 3\n", 7)                 = 7
+++ exited with 0 +++
```

- stdout is a file here, so stdio collects all three lines and makes **one** syscall
- `fflush` after each line turns that into **three** syscalls

---

## What a syscall costs

```c cost.c
#define _GNU_SOURCE
#include <stdio.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1e9 + ts.tv_nsec;
}

__attribute__((noinline)) static long plain(long x) { return x + 1; }

int main(void) {
    enum { N = 1000000 };
    volatile long sink = 0;
    struct timespec ts;

    double t0 = now();
    for (int i = 0; i < N; i++) sink += plain(i);
    double t1 = now();
    for (int i = 0; i < N; i++) { clock_gettime(CLOCK_MONOTONIC, &ts); sink += ts.tv_nsec; }
    double t2 = now();
    for (int i = 0; i < N; i++) sink += syscall(SYS_getppid);
    double t3 = now();

    printf("function call        : %6.1f ns\n", (t1 - t0) / N);
    printf("clock_gettime (vDSO) : %6.1f ns\n", (t2 - t1) / N);
    printf("getppid (syscall)    : %6.1f ns\n", (t3 - t2) / N);
    return 0;
}
```

A million calls of each kind: a plain function, `clock_gettime`, and `getppid` (about the simplest syscall there is).

---

## Run it twice

```sh
./cost
./cost
```

```output
function call        :    1.4 ns
clock_gettime (vDSO) :   20.9 ns
getppid (syscall)    :  156.5 ns
function call        :    1.4 ns
clock_gettime (vDSO) :   21.4 ns
getppid (syscall)    :  160.3 ns
```

- a syscall is roughly **100x** a function call: the mode switch plus the mitigations on entry and exit
- these are WSL 2 numbers (Linux in a VM); measure on your own machine

---

## Never benchmark under strace, and meet the vDSO

```sh
strace -f -c -e trace=clock_gettime,getppid ./cost
```

```output
function call        :    1.4 ns
clock_gettime (vDSO) :   21.3 ns
getppid (syscall)    : 70923.4 ns
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
100.00   12.222320          12   1000000           getppid
------ ----------- ----------- --------- --------- ----------------
100.00   12.222320          12   1000000           total
```

- under tracing, `getppid` went from about 160 ns to about **71 microseconds**
- strace counted a million `getppid` calls and **zero** `clock_gettime`: it never entered the kernel
- `clock_gettime` runs in the **vDSO**, a small library the kernel maps into every process:

```sh
grep vdso /proc/self/maps
```

```output
7d0c41331000-7d0c41333000 r-xp 00000000 00:00 0                          [vdso]
```

---

## Cheat sheet

- user code cannot touch hardware; it asks the kernel through **system calls**
- x86-64: number in `rax`, arguments in `rdi rsi rdx r10 r8 r9`, then `syscall`; result back in `rax`
- the kernel returns `-errno`; libc wrappers turn that into **-1 + `errno`**: always check return values
- libc may use a different syscall than its name suggests (`open` -> `openat`)
- `strace` shows every call, `strace -c` counts them, `-e trace=` filters
- stdio buffers output when it is not a terminal: fewer `write`s, less overhead
- a syscall costs on the order of 100 ns, about 100x a function call; batch them
- `clock_gettime` and friends use the **vDSO** and never enter the kernel

Next: **linux02**, file descriptors.
