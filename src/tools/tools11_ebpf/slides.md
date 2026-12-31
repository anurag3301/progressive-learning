## What you need

A Linux machine with clang and LLVM, which can compile for the BPF target, and `bpftool`. Outputs are from Ubuntu 24.04, kernel 6.8, **clang 18.1.3**, bpftool 7.4.0.

- compiling and reading bytecode works as a normal user
- loading needs root (or special rights): those commands are marked, and they were **not run** here
- the `-I/usr/include/x86_64-linux-gnu` below is for Ubuntu on x86-64, where `asm/types.h` lives

---

## Bytecode for something tiny

```c tiny.c
// tools11: the smallest useful look at BPF bytecode. Return the bigger of two numbers.
long bigger(long a, long b) {
    if (a > b)
        return a;
    return b;
}
```

```sh
clang -O2 -target bpf -c tiny.c -o tiny.o
llvm-objdump-18 -d --no-show-raw-insn tiny.o
```

```output

tiny.o:	file format elf64-bpf

Disassembly of section .text:

0000000000000000 <bigger>:
       0:	r0 = r1
       1:	if r0 s> r2 goto +0x1 <LBB0_2>
       2:	r0 = r2

0000000000000018 <LBB0_2>:
       3:	exit
```

- `r1` and `r2` are the arguments, and `r0` is the result
- `s>` is a signed comparison
- `goto +0x1` skips one instruction

---

## A few names we need

```c helpers.h
// tools11: the few names we need. Real projects get these from libbpf's bpf_helpers.h.
#pragma once
#include <linux/bpf.h>

#define SEC(name) __attribute__((section(name), used))

// kernel functions a BPF program may call, by number (enum bpf_func_id in linux/bpf.h)
static void *(*bpf_map_lookup_elem)(void *map, const void *key) =
    (void *)BPF_FUNC_map_lookup_elem;
static long (*bpf_map_update_elem)(void *map, const void *key, const void *value, __u64 flags) =
    (void *)BPF_FUNC_map_update_elem;
static __u64 (*bpf_get_current_pid_tgid)(void) = (void *)BPF_FUNC_get_current_pid_tgid;
```

- a BPF program can't call just any kernel function. It calls **helpers**, and each has a number
- `SEC` puts something into a named section of the file: that's how the loader finds it
- with libbpf installed, include `bpf/bpf_helpers.h` instead of writing this yourself

---

## Count the opened files

```c count.c
// tools11: count how many times each process opens a file. This one runs inside the kernel.
#include "helpers.h"

struct {                                        // the map: process -> count
    int (*type)[BPF_MAP_TYPE_HASH];
    int (*max_entries)[1024];
    __u32 *key;
    __u64 *value;
} opens SEC(".maps");

SEC("tracepoint/syscalls/sys_enter_openat")
int count_open(void *ctx) {
    __u32 pid = bpf_get_current_pid_tgid() >> 32;
    __u64 *n = bpf_map_lookup_elem(&opens, &pid);
#ifndef CARELESS
    if (!n) {                                   // not in the map yet
        __u64 one = 1;
        bpf_map_update_elem(&opens, &pid, &one, BPF_ANY);
        return 0;
    }
#endif
    __sync_fetch_and_add(n, 1);                 // one more
    return 0;
}

char _license[] SEC("license") = "GPL";
```

- the section name says where to attach: the entry of the `openat` system call
- `bpf_get_current_pid_tgid() >> 32` is the process number
- the map lives in the kernel, so the counts are still there when the program is done
- `CARELESS` removes the check, for a later slide

---

## Its bytecode

```sh
clang -O2 -g -Wall -target bpf -I/usr/include/x86_64-linux-gnu -c count.c -o count.o
file count.o
llvm-objdump-18 -d -r --no-show-raw-insn count.o
```

```output
count.o: ELF 64-bit LSB relocatable, eBPF, version 1 (SYSV), with debug_info, not stripped
```

```output

count.o:	file format elf64-bpf

Disassembly of section tracepoint/syscalls/sys_enter_openat:

0000000000000000 <count_open>:
       0:	call 0xe
       1:	r0 >>= 0x20
       2:	*(u32 *)(r10 - 0x4) = r0
       3:	r2 = r10
       4:	r2 += -0x4
       5:	r1 = 0x0 ll
		0000000000000028:  R_BPF_64_64	opens
       7:	call 0x1
       8:	if r0 != 0x0 goto +0xb <LBB0_2>
       9:	r1 = 0x1
      10:	*(u64 *)(r10 - 0x10) = r1
      11:	r2 = r10
      12:	r2 += -0x4
      13:	r3 = r10
      14:	r3 += -0x10
      15:	r1 = 0x0 ll
		0000000000000078:  R_BPF_64_64	opens
      17:	r4 = 0x0
      18:	call 0x2
      19:	goto +0x2 <LBB0_3>

00000000000000a0 <LBB0_2>:
      20:	r1 = 0x1
      21:	lock *(u64 *)(r0 + 0x0) += r1

00000000000000b0 <LBB0_3>:
      22:	r0 = 0x0
      23:	exit
```

- `call 0xe`, `call 0x1` and `call 0x2` are the three helpers, by number
- `r10` points to the program's own small stack
- step 8 is our `if (!n)`
- `-g` matters: it also writes the type information (BTF) that describes the map

---

## The careless version

```sh
clang -O2 -g -Wall -DCARELESS -target bpf -I/usr/include/x86_64-linux-gnu -c count.c -o careless.o
llvm-objdump-18 -d -r --no-show-raw-insn careless.o
```

```output

careless.o:	file format elf64-bpf

Disassembly of section tracepoint/syscalls/sys_enter_openat:

0000000000000000 <count_open>:
       0:	call 0xe
       1:	r0 >>= 0x20
       2:	*(u32 *)(r10 - 0x4) = r0
       3:	r2 = r10
       4:	r2 += -0x4
       5:	r1 = 0x0 ll
		0000000000000028:  R_BPF_64_64	opens
       7:	call 0x1
       8:	r1 = 0x1
       9:	lock *(u64 *)(r0 + 0x0) += r1
      10:	r0 = 0x0
      11:	exit
```

- clang doesn't warn: this is fine C, as far as it can tell
- the lookup may return null, and step 9 writes through it anyway
- by the kernel's documentation, the verifier treats the result as "map value or null" until it has been compared with null, so it should refuse this. We couldn't load it here to show the message

---

## Loading needs permission

```sh
cat /proc/sys/kernel/unprivileged_bpf_disabled
bpftool prog load count.o /sys/fs/bpf/count
```

```output
2
```

```output
libbpf: Failed to bump RLIMIT_MEMLOCK (err = -1), you might need to do it explicitly!
libbpf: Error in bpf_object__probe_loading():Operation not permitted(1). Couldn't load trivial BPF program. Make sure your kernel supports BPF (CONFIG_BPF_SYSCALL=y) and/or that RLIMIT_MEMLOCK is set to big enough value.
libbpf: failed to load object 'count.o'
Error: failed to load object file
```

- as a normal user, that's as far as we get
- the hint about memory limits is a guess by the library: here we simply don't have the rights

---

## Try it as root

On your own machine. These commands were **not run** for this video, so check `man bpftool-prog` if one of them complains.

```sh
sudo bpftool prog load count.o /sys/fs/bpf/count autoattach
sudo bpftool map dump name opens
sudo rm /sys/fs/bpf/count
sudo bpftrace -e 'tracepoint:syscalls:sys_enter_openat { @[pid] = count(); }'
```

- the first line loads and attaches it, the second reads the notebook, the third removes it again
- the last line does nearly the same with bpftrace. Stop it with Ctrl-C to see the counts
- then load `careless.o` and read what the verifier says

---

## Cheat sheet

- eBPF: small programs that the kernel runs when something happens
- the way in: C, bytecode, verifier, machine code, attached to a hook
- the verifier follows every path, before the program runs
- check every map lookup for null
- maps carry data between the kernel and normal programs
- `clang -target bpf` compiles, `llvm-objdump -d` shows the bytecode
- for daily questions, start with bpftrace and ready-made tools

Next: **tools12_git_bisect**, finding the change that broke it
