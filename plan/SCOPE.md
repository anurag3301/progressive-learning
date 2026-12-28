# What a systems programmer needs to know

The long-term map for this channel and for my own learning. It has no end date. The
[2-month video plan](PLAN-01-months-1-2.md) is the first slice of it, and later plans
take the next slices.

## Objective

Become an engineer who can take any piece of a Linux-based system (a C++ service, a
library, the kernel interface, the toolchain, the network, the crypto) and:

1. **Explain it from first principles.** Say what the machine actually does, not only
   what the API promises.
2. **Build it correctly.** Code that owns its resources, is safe under concurrency, and
   fails predictably.
3. **Debug and measure it.** Find the bug or the bottleneck with tools instead of
   guessing.
4. **Make sound trade-offs.** Know the costs of an abstraction, a lock, a copy or a
   syscall, and pick between them on purpose.

Making the videos is part of the method. If I can't explain a topic in 15 minutes with
real code, I don't understand it yet.

## Starting point (Nov 2026)

- **Strong:** embedded Linux (Yocto, U-Boot, device trees, BSP bring-up), C, bare-metal
  STM32 and FreeRTOS, Neovim and Arch tooling.
- **Daily work:** C++ systems programming on a Linux ECU.
- **To build:** deep modern C++, Linux userspace APIs in depth, concurrency and the
  memory model, Rust, applied cryptography, performance engineering, networking.

## The knowledge map

Each area has three levels:
- **Foundation:** I can use it correctly.
- **Working:** I can explain how it works and debug it.
- **Expert:** I can design with it, teach its edge cases, and read its implementation.

### 1. Modern C++ (main track)
- **Foundation:**
  - The build pipeline (translation units, linking).
  - Object lifetime and storage duration.
  - References and const.
  - RAII and the rule of 0/3/5.
  - Move semantics.
  - Smart pointers.
  - STL containers and algorithms.
  - Lambdas.
- **Working:**
  - Value categories and perfect forwarding.
  - Object layout and vtables.
  - Undefined behaviour.
  - Allocators.
  - Templates, deduction rules, constexpr and concepts.
  - Exceptions and how they unwind.
  - `optional`, `variant`, `expected`, `span` and `string_view`.
- **Expert:**
  - The memory model and atomics.
  - Lock-free structures.
  - ABI stability, symbol visibility and pimpl.
  - Static init order.
  - Modules.
  - Coroutines.
  - Compile-time programming.
  - Performance-aware design.
  - Reading libstdc++ and libc++ source.

### 2. Linux systems programming
- **Foundation:**
  - Syscalls.
  - File descriptors and I/O.
  - Processes (fork, exec, wait).
  - Signals.
  - Pipes.
  - Environment and limits.
- **Working:**
  - `mmap` and shared memory.
  - `poll` and `epoll`.
  - Unix sockets and fd passing.
  - Threads (pthreads).
  - timerfd, eventfd and signalfd.
  - inotify.
  - File locking.
  - Daemons and systemd units.
- **Expert:**
  - io_uring.
  - Namespaces and cgroups (containers from scratch).
  - seccomp.
  - Capabilities.
  - The `/proc` and `/sys` interfaces.
  - Real-time scheduling and `mlock`.
  - Writing robust, long-running services.

### 3. Computer architecture and OS internals
- **Foundation:**
  - How a CPU runs code.
  - Memory hierarchy and caches.
  - Virtual memory and page tables.
  - Stack versus heap.
  - Calling conventions.
- **Working:**
  - Pipelines and branch prediction.
  - TLB and page faults.
  - The scheduler.
  - ELF.
  - Linking and loading (`ld.so`, PLT and GOT).
  - Interrupts and the boot flow.
- **Expert:**
  - Cache coherence (MESI).
  - Memory ordering in hardware (x86-TSO versus ARM).
  - SIMD.
  - NUMA.
  - Kernel memory management.
  - Reading kernel source.

### 4. Rust
- **Foundation:**
  - Ownership and borrowing.
  - Structs, enums and `match`.
  - `Result` and `?`.
  - Traits and generics.
  - Cargo and crates.
- **Working:**
  - Lifetimes in APIs.
  - Smart pointers (`Box`, `Rc`, `Arc`, `RefCell`).
  - `Send` and `Sync`.
  - Iterators and closures.
  - Error-handling crates.
  - Testing.
- **Expert:**
  - `unsafe` and its invariants.
  - FFI with C and C++ (bindgen, cxx).
  - async (futures, tokio).
  - Embedded Rust (`no_std`, embassy).
  - Rust in the Linux kernel.

### 5. Cryptography and security
- **Foundation:**
  - Security goals (confidentiality, integrity, authenticity).
  - Threat models.
  - Hashes.
  - Symmetric ciphers and modes.
  - MACs and AEAD.
  - Randomness.
- **Working:**
  - Diffie-Hellman.
  - RSA and ECC intuition.
  - Signatures.
  - X.509 and PKI.
  - The TLS 1.3 handshake.
  - Using OpenSSL and libsodium correctly.
  - Key storage.
- **Expert:**
  - Secure boot chains (ties to my BSP work).
  - TPM, HSM and TrustZone.
  - Side channels and constant-time code.
  - Memory-safety bugs and exploit mitigations (ASLR, stack canaries, CFI).
  - Fuzzing.

### 6. Networking
- **Foundation:**
  - The layers (Ethernet, IP, TCP and UDP).
  - The sockets API.
  - DNS.
- **Working:**
  - TCP in depth (handshake, flow and congestion control, TIME_WAIT).
  - Non-blocking servers with epoll.
  - Wireshark and tcpdump.
  - UDP and multicast.
- **Expert:**
  - Kernel network stack tuning.
  - Zero-copy.
  - io_uring networking.
  - QUIC.
  - Automotive Ethernet basics (VLANs, TSN), without going into the BMW-specific stack.

### 7. Tooling, debugging and performance
- **Foundation:**
  - GDB.
  - Compiler warnings.
  - Sanitizers.
  - Valgrind.
  - strace.
  - Git.
- **Working:**
  - perf and flame graphs.
  - Core dumps.
  - ltrace.
  - ftrace.
  - Google Benchmark.
  - clang-tidy.
  - CMake done right.
- **Expert:**
  - eBPF and bpftrace.
  - PGO and LTO.
  - Reading assembly (Compiler Explorer).
  - Reproducible builds.
  - Cross toolchains (ties to Yocto).
  - Fuzzing (libFuzzer, AFL++).

### 8. Software design for systems
- Ownership-driven API design.
- Error-handling strategy.
- Testing (unit, property, fuzz).
- Logging and observability.
- Configuration.
- Versioning and ABI.
- Code review.
- Writing design docs.

### 9. Data structures and algorithms (systems flavour; track `dsa`, in Rust)
Every structure is implemented in Rust, and the videos animate the real algorithm: the Rust
demo prints a trace of every compare, swap, write and pointer move, and the scenes replay it.
- **Foundation:**
  - Complexity versus constant factors (caches, allocation).
  - Dynamic arrays and amortized growth.
  - Linked lists (and why ownership makes them hard).
  - Stacks, queues and ring buffers.
  - Hash tables (open addressing, probing, resizing).
  - Sorting: insertion, merge, quick, heap; stability.
  - Binary heaps and priority queues.
- **Working:**
  - Binary search trees, AVL and red-black trees.
  - B-trees (why databases and filesystems use them).
  - Tries and radix trees.
  - Graphs: BFS, DFS, topological sort, Dijkstra, union-find.
  - Dynamic programming.
  - String search (KMP, Rabin-Karp).
- **Expert:**
  - Allocators (arena, pool, slab).
  - Lock-free queues and their memory ordering.
  - Bloom filters and other probabilistic structures.
  - Cache-oblivious layouts, LRU caches, skip lists.

## Roadmap beyond the first two months

This is the rough order of later plans. It will be re-planned every two months from
what I learned.

| Block | Focus |
|---|---|
| Months 1-2 | C++ core and object model, move semantics, templates, concurrency basics. Linux APIs, architecture, Rust basics, crypto foundations, tooling. DSA foundations in Rust (arrays to heaps). |
| Months 3-4 | C++ coroutines, ranges, allocators and PMR. io_uring, namespaces and cgroups, seccomp. Rust lifetimes in depth and FFI. TLS and PKI in practice. perf and eBPF in depth. DSA: trees (BST, AVL, red-black, B-tree), tries, graphs, union-find. |
| Months 5-6 | Kernel modules and char drivers (from my BSP base), kernel memory and scheduling. Rust async and embedded Rust. Secure boot, TPM and TrustZone. Network stack internals. DSA: dynamic programming, string search, allocators. |
| Months 7-8 | Performance engineering: SIMD, cache coherence, lock-free structures. Fuzzing and exploit mitigations. Capstone: a small production-grade C++ service (epoll or io_uring, TLS, tests, fuzzing, perf report). |
| After that | Compilers and linkers in depth (an LLVM pass), distributed-systems basics, reading major codebases (systemd, the kernel, abseil, tokio). |

## Video format (applies to every plan)

- **Schedule:** 2 videos a day, 7 days a week (weekends too, from 2026-12-11), so 14 a week.
- **Length:** 10 to 15 minutes each, about 14-17 scenes and 1,300-1,600 spoken words.
  (cpp01 and linux01 came before this rule and are about 6 minutes.)
- **Pace (2026-12-28): calm, like a YouTube explainer, never a documentation readout.** Few
  ideas, short spoken sentences, real pauses. Details go in the code slides or are left out.
  The tutorial-video skill, "Calm pace", has the rules; `video.py lint` checks the numbers.
- **The plan is a queue, not a calendar.** The course page lays it out per viewer from
  today: two unfinished videos per day, weekends included; past days show what was finished then.
- **Order:** the plan files mix the tracks; follow them top to bottom.
- **Balance (2026-12-11):** no track should run far ahead of the others. When it does,
  pause it and give the days to the tracks furthest behind until they catch up. PLAN-01
  brings every other track to 10 videos; PLAN-02 brings them to 20 with C++ mixed in.
- **DSA videos** are implemented in Rust and animated from the implementation's own trace
  (see the tutorial-video skill, "DSA track").
- **Content of each video:**
  - One concept.
  - One running example used end to end.
  - Real code, compiled and run, with its output shown.
  - Each claim checked against a primary source (the standard or cppreference, man
    pages, kernel or libstdc++ source, RFCs).
  - A recap, and a pointer to the next video.
- **Naming:** each video id is `<track><NN>_<slug>`, for example `cpp01_build_pipeline`.
  It is unique and doubles as the `python video.py` target. Each track is a topic
  directory: `cpp`, `linux`, `arch`, `rust`, `crypto`, `dsa`, `tools`, `net`.

## Reference shelf (primary sources first)

- **C++:**
  - cppreference.com and the C++ standard drafts (eel.is/c++draft).
  - libstdc++ and libc++ source.
  - *Effective Modern C++* (Meyers).
  - *C++ Concurrency in Action* (Williams).
  - *C++ Templates: The Complete Guide* (Vandevoorde et al.).
- **Linux:**
  - man7.org man pages.
  - *The Linux Programming Interface* (Kerrisk).
  - Kernel source on elixir.bootlin.com.
- **Architecture and OS:**
  - *Computer Systems: A Programmer's Perspective* (Bryant and O'Hallaron).
  - *Operating Systems: Three Easy Pieces*.
  - *What Every Programmer Should Know About Memory* (Drepper).
  - *Linkers and Loaders* (Levine).
- **Rust:**
  - *The Rust Programming Language*.
  - *Rust for Rustaceans* (Gjengset).
  - The Rustonomicon.
- **Crypto:**
  - *Serious Cryptography* (Aumasson).
  - RFC 8446 (TLS 1.3).
  - The libsodium docs.
- **Performance:**
  - *Systems Performance* (Gregg).
  - Brendan Gregg's site.
  - Agner Fog's manuals.
- **Networking:**
  - *TCP/IP Illustrated, Vol. 1* (Stevens).
  - Beej's Guide to Network Programming.
- **Data structures and algorithms:**
  - *Introduction to Algorithms* (Cormen et al.).
  - *Algorithms* (Sedgewick and Wayne) and *The Algorithm Design Manual* (Skiena).
  - The Rust standard library source (`alloc::vec`, `alloc::collections`, `core::slice::sort`).
