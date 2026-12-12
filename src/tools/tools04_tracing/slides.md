<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       source file (the word after the language is its path relative to demo/)
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

Linux with `gcc`, `strace` and `ltrace` (`sudo apt install strace ltrace`); `bpftrace` and `trace-cmd` for the kernel part, which needs root. These outputs are from Ubuntu 24.04 on a small VPS (2 vCPU Xeon E5-2680 v4), run as a **normal user**.

```sh
strace -V | head -1; ltrace -V | head -1; bpftrace --version; uname -r
```

```output
strace -- version 6.8
ltrace version 0.7.3.
bpftrace v0.20.2
6.8.0-31-generic
```

---

## The program: app.c

It looks for its config (`/etc/demoapp.conf`, then `app.conf`) and counts the lines, either with one `read(2)` per byte (`slow`) or with buffered `fgetc` (`fast`). `loop N` times N `getppid` syscalls; `wait` sleeps 2 s first.

```c app.c
// tools04: a small program to trace. It looks for its config file, reads it,
// and counts the lines. Modes:
//   slow       read(2) one byte at a time (a performance bug strace makes obvious)
//   fast       the same with stdio: fgetc on a buffered FILE*
//   loop N     N getppid syscalls, timed (for tracer overhead)
//   wait       sleep, then open the config (a process to attach to)
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static const char *paths[] = {"/etc/demoapp.conf", "app.conf"};

static int open_config(void) {
    for (int i = 0; i < 2; i++) {
        int fd = open(paths[i], O_RDONLY);
        if (fd >= 0) {
            printf("config: %s\n", paths[i]);
            return fd;
        }
    }
    return -1;
}

static long count_slow(int fd) {
    long lines = 0;
    char c;
    while (read(fd, &c, 1) == 1)       // one syscall per byte
        if (c == '\n')
            lines++;
    return lines;
}

static long count_fast(int fd) {
    FILE *f = fdopen(fd, "r");         // stdio reads 4096 bytes at a time
    long lines = 0;
    int c;
    while ((c = fgetc(f)) != EOF)
        if (c == '\n')
            lines++;
    fclose(f);
    return lines;
}

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "fast";
    if (strcmp(mode, "loop") == 0) {
        long n = argc > 2 ? atol(argv[2]) : 100000;
        double best = 1e9;
        for (int run = 0; run < 3; run++) {    // best of 3
            double t = now();
            for (long i = 0; i < n; i++)
                syscall(SYS_getppid);
            double d = (now() - t) / n;
            if (d < best)
                best = d;
        }
        printf("%ld getppid calls, best of 3: %.0f ns each\n", n, best * 1e9);
        return 0;
    }
    if (strcmp(mode, "wait") == 0)
        sleep(2);
    int fd = open_config();
    if (fd < 0) {
        perror("no config");
        return 1;
    }
    long lines = strcmp(mode, "slow") == 0 ? count_slow(fd) : count_fast(fd);
    printf("%ld lines\n", lines);
    return 0;
}
```

---

## Build it and make a config

```sh
i=1; while [ $i -le 200 ]; do printf 'option_%03d = on\n' $i; i=$((i+1)); done > app.conf
gcc -O2 -Wall app.c -o app
./app slow
```

```output
config: app.conf
200 lines
```

- 200 lines of 16 bytes: 3200 bytes

---

## strace -c: count the syscalls

```sh
strace -c ./app slow
```

```output
config: app.conf
200 lines
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 97.68    0.036970          11      3202           read
  0.84    0.000317         317         1           execve
  0.43    0.000164          20         8           mmap
  0.27    0.000104          26         4         1 openat
  0.13    0.000050          16         3           mprotect
  0.12    0.000046          15         3           brk
  0.09    0.000035          35         1           munmap
  0.09    0.000034          34         1           write
  0.07    0.000027           9         3           fstat
  0.06    0.000022          11         2           close
  0.05    0.000019           9         2           pread64
  0.03    0.000013          13         1         1 access
  0.03    0.000011          11         1           set_tid_address
  0.02    0.000008           8         1           prlimit64
  0.02    0.000008           8         1           getrandom
  0.02    0.000007           7         1           arch_prctl
  0.02    0.000007           7         1           set_robust_list
  0.02    0.000007           7         1           rseq
------ ----------- ----------- --------- --------- ----------------
100.00    0.037849          11      3237         2 total
```

- **3202 reads**: one per byte, plus end of file, plus the loader reading libc
- everything else is process startup (`execve`, `mmap`, `mprotect`, ...)

---

## Every call, with arguments

```sh
strace -e trace=openat,read ./app slow 2>&1 | head -12
```

```output
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
read(3, "\177ELF\2\1\1\3\0\0\0\0\0\0\0\0\3\0>\0\1\0\0\0\220\243\2\0\0\0\0\0"..., 832) = 832
openat(AT_FDCWD, "/etc/demoapp.conf", O_RDONLY) = -1 ENOENT (No such file or directory)
openat(AT_FDCWD, "app.conf", O_RDONLY)  = 3
read(3, "o", 1)                         = 1
read(3, "p", 1)                         = 1
read(3, "t", 1)                         = 1
read(3, "i", 1)                         = 1
read(3, "o", 1)                         = 1
read(3, "n", 1)                         = 1
read(3, "_", 1)                         = 1
```

- the failed `/etc/demoapp.conf` (`ENOENT`), then `app.conf` as fd 3
- then the bug: `read(3, "o", 1)`, one line per byte

---

## The fix: stdio buffering

```sh
strace -c -e trace=read ./app fast
strace -T -y -e trace=read ./app fast
```

```output
config: app.conf
200 lines
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
100.00    0.000035          11         3           read
------ ----------- ----------- --------- --------- ----------------
100.00    0.000035          11         3           total
```

```output
read(3</usr/lib/x86_64-linux-gnu/libc.so.6>, "\177ELF\2\1\1\3\0\0\0\0\0\0\0\0\3\0>\0\1\0\0\0\220\243\2\0\0\0\0\0"..., 832) = 832 <0.000045>
read(3</home/anurag/progressive-learning/src/tools/tools04_tracing/demo/app.conf>, "option_001 = on\noption_002 = on\n"..., 4096) = 3200 <0.000036>
read(3</home/anurag/progressive-learning/src/tools/tools04_tracing/demo/app.conf>, "", 4096) = 0 <0.000094>
config: app.conf
200 lines
+++ exited with 0 +++
```

- 3 reads instead of 3202: stdio asks for 4096 bytes at once
- `-T` adds the time spent in each call `<...>`, `-y` the path behind each fd

---

## Failed calls and stack traces

```sh
strace -Z ./app fast
strace -k -e trace=openat ./app fast 2>&1 | tail -9
```

```output
access("/etc/ld.so.preload", R_OK)      = -1 ENOENT (No such file or directory)
openat(AT_FDCWD, "/etc/demoapp.conf", O_RDONLY) = -1 ENOENT (No such file or directory)
config: app.conf
200 lines
+++ exited with 0 +++
```

```output
openat(AT_FDCWD, "app.conf", O_RDONLY)  = 3
 > /usr/lib/x86_64-linux-gnu/libc.so.6(__open64+0x55) [0x11b405]
 > /home/anurag/progressive-learning/src/tools/tools04_tracing/demo/app(main+0x8c) [0x128c]
 > /usr/lib/x86_64-linux-gnu/libc.so.6(__libc_init_first+0x8a) [0x2a1ca]
 > /usr/lib/x86_64-linux-gnu/libc.so.6(__libc_start_main+0x8b) [0x2a28b]
 > /home/anurag/progressive-learning/src/tools/tools04_tracing/demo/app(_start+0x25) [0x14a5]
config: app.conf
200 lines
+++ exited with 0 +++
```

- `-Z` prints only calls that failed
- `-k`: the `openat` came from `open`, called from `main`: `open_config` was inlined at `-O2`

---

## Following a process tree

```sh
strace -f -e trace=execve,openat -o tree.txt sh -c 'cat app.conf | wc -l'; grep -E 'execve|app.conf' tree.txt
```

```output
200
643274 execve("/usr/bin/sh", ["sh", "-c", "cat app.conf | wc -l"], 0x7ffcd4970e08 /* 42 vars */) = 0
643275 execve("/usr/bin/cat", ["cat", "app.conf"], 0x5eff0beafce8 /* 42 vars */) = 0
643276 execve("/usr/bin/wc", ["wc", "-l"], 0x5eff0beafd18 /* 42 vars */) = 0
643275 openat(AT_FDCWD, "app.conf", O_RDONLY) = 3
```

- `-f` follows children; each line starts with its pid
- only `cat` opened `app.conf`; `wc` read it from the pipe

---

## ltrace: library calls

```sh
ltrace -c ./app fast
ltrace -e fdopen+fgetc ./app fast 2>&1 | head -4
```

```output
config: app.conf
200 lines
% time     seconds  usecs/call     calls      function
------ ----------- ----------- --------- --------------------
 99.71    0.573619         179      3201 fgetc
  0.13    0.000728         364         2 __printf_chk
  0.05    0.000309         103         3 strcmp
  0.05    0.000282         282         1 fclose
  0.05    0.000259         129         2 open
  0.02    0.000118         118         1 fdopen
------ ----------- ----------- --------- --------------------
100.00    0.575315                  3210 total
```

```output
app->fdopen(3, 0x61444a85b040, 0, 115)           = 0x61444b6012b0
app->fgetc(0x61444b6012b0)                       = 'o'
app->fgetc(0x61444b6012b0)                       = 'p'
app->fgetc(0x61444b6012b0)                       = 't'
```

- the fast version still calls `fgetc` 3201 times, but in user space
- `__printf_chk` is the fortified `printf` (Ubuntu builds with `_FORTIFY_SOURCE`)
- `ltrace -S` adds system calls to the same trace

---

## What tracing costs

```sh
./app loop 200000
strace -o /dev/null -e trace=openat ./app loop 20000
strace -o /dev/null --seccomp-bpf -e trace=openat ./app loop 20000
strace -f -o /dev/null --seccomp-bpf -e trace=openat ./app loop 200000
ltrace -o /dev/null ./app loop 2000
```

```output
200000 getppid calls, best of 3: 583 ns each
20000 getppid calls, best of 3: 61257 ns each
strace: --seccomp-bpf cannot be used without -f/--follow-forks, disabling
20000 getppid calls, best of 3: 87252 ns each
200000 getppid calls, best of 3: 609 ns each
2000 getppid calls, best of 3: 497189 ns each
```

- measured on a small VPS; numbers vary from run to run, the gaps do not
- ptrace stops at every syscall even when `-e trace=` filters the output: about 100x here
- `--seccomp-bpf` (only together with `-f`) lets a kernel filter stop just the traced calls: native speed
- ltrace traps on every library call: about 1000x

---

## Attaching, and what needs root

```sh
./app wait & sleep 0.3; strace -p $!; wait
cat /proc/sys/kernel/yama/ptrace_scope
ls /sys/kernel/tracing
cat /proc/sys/kernel/unprivileged_bpf_disabled
```

```output
strace: attach: ptrace(PTRACE_SEIZE, 643319): Operation not permitted
config: app.conf
200 lines
```

```output
1
ls: cannot open directory '/sys/kernel/tracing': Permission denied
2
```

- Yama `ptrace_scope` 1: ptrace only your own descendants, so `strace -p` on a sibling fails
- tracefs (ftrace) belongs to root; unprivileged BPF is disabled (2)

---

## ftrace and bpftrace (as root)

Not run on the VPS (no root). The ftrace files and the bpftrace one-liners are from docs.kernel.org/trace/ftrace.html and the bpftrace v0.20.2 tutorial. As a normal user, bpftrace refuses:

```sh
bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf("%s %s\n", comm, str(args.filename)); }'
```

```output
ERROR: bpftrace currently only supports running as the root user.
```

As root, try:

```sh
cd /sys/kernel/tracing
cat available_tracers
echo function_graph > current_tracer
echo do_sys_openat2 > set_graph_function
echo 1 > tracing_on
cat trace_pipe
echo nop > current_tracer
bpftrace -e 'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); }'
```

---

## Cheat sheet

- `strace -c ./prog`: count syscalls; find the call that dominates
- `strace -f -e trace=openat,execve -o t.txt ./prog`: who opens and runs what, across children
- `-Z` failed calls only, `-T` time per call, `-y` paths for fds, `-k` stack per call
- strace and ltrace use ptrace: never time a program under them
- `strace -f --seccomp-bpf -e trace=...`: the kernel stops only the traced calls
- `ltrace -c ./prog`: count library calls; `-S` adds syscalls
- `strace -p` needs to be the parent, or root / `CAP_SYS_PTRACE` (Yama `ptrace_scope`)
- kernel and whole-system questions: ftrace (`/sys/kernel/tracing`) or bpftrace, as root

Next: **tools05**, fuzzing with libFuzzer.
