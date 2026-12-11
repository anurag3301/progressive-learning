# Video plan 01 (112 videos)

This is the first slice of [SCOPE.md](SCOPE.md).

- **A queue, not a calendar.** The order below is the plan; no video is tied to a date.
  The course page lays the queue out from each viewer's progress: from today, two
  unfinished videos per day, weekends included. Fall behind or race ahead and the dates move with you.
- **Pace:** 2 videos a day, 7 days a week (14 a week), each 10 to 15 minutes. Weeks 1-5
  were planned Monday to Friday; from Week 5 Wednesday every week runs Monday to Sunday.
- **Weeks 1-5 (Tuesday):** two slots a day.
  - **A:** C++ Monday to Thursday. From Week 3, Friday's A slot is **data structures and
    algorithms** (`dsa`, implemented in Rust, animated from real traces).
  - **B:** Mon Linux, Tue architecture and OS, Wed Rust, Thu crypto and security,
    Fri tooling or networking (alternating).
- **C++ paused (decided 2026-12-11):** after 20 C++ videos the other tracks had 2 to 5
  each. From Week 5 Wednesday to Week 8 there is no C++: each day pairs the two
  tracks furthest from 10 videos, until every track has 10 (Linux, architecture, Rust,
  crypto, DSA, tools and networking). Within a track the order is kept, except that
  `linux07_epoll` comes before the epoll server `net04` and what builds on it.
- **C++ resumes in Week 9** with the remaining C++ videos, two a day.
- **Ids:** each id is the `python video.py <id>` target, under `src/<track>/<id>/`.
- **Tracking:** a box is ticked when its mp4 is rendered (watching is tracked per viewer
  on the course page).

Per-track totals for this plan: C++ 42, Linux 10, architecture 10, Rust 10, crypto 10,
data structures & algorithms 10, tools 10, networking 10.

---

## Week 1: how a C++ program comes to exist
**Mon**
- [x] `cpp01_build_pipeline`: **From source to executable.** Preprocess, compile, assemble, link. What a translation unit is. Demo: `g++ -E/-S/-c`, `nm`, and a link error on purpose.
- [x] `linux01_syscalls`: **What a syscall really is.** The user/kernel boundary, libc wrappers, `errno`. Demo: `strace` on hello-world, then calling `syscall(SYS_write, ...)` directly.

**Tue**
- [x] `cpp02_object_lifetime`: **Object lifetime and storage duration.** Automatic, static, thread and dynamic storage. When constructors and destructors run. Demo: a type that logs its ctor/dtor, placed in each storage class.
- [x] `arch01_cpu_execution`: **How a CPU runs your code.** Fetch, decode, execute; pipelines; branch prediction. Demo: the sorted-vs-unsorted array branch benchmark.

**Wed**
- [x] `cpp03_value_categories`: **lvalues, prvalues, xvalues.** Why they exist and how they decide overload resolution. Demo: overloads on `T&`, `const T&` and `T&&`.
- [x] `rust01_why_rust`: **Rust ownership for C++ programmers.** Move by default, drop as RAII, the borrow checker's main rule. Demo: the same file-handle example in C++ and in Rust.

**Thu**
- [x] `cpp04_references_const`: **References and const correctness.** Reference binding rules, dangling references, const member functions, `mutable`. Demo: a dangling reference that ASan catches.
- [x] `crypto01_security_goals`: **What crypto actually protects.** Confidentiality, integrity, authenticity; threat models; Kerckhoffs's principle. Demo: tampering with an "encrypted" file that has no integrity check.

**Fri**
- [x] `cpp05_raii_rule_of_five`: **RAII and the rule of 0/3/5.** What the compiler generates, when to write your own special members, and why most types should write none. Demo: an fd wrapper written three ways.
- [x] `tools01_gdb_essentials`: **GDB essentials.** Breakpoints, `bt`, `frame`, watchpoints, inspecting STL types, core dumps. Demo: debug a crash from a core file.

## Week 2: move semantics and owning types
**Mon**
- [x] `cpp06_move_semantics`: **Copy vs move.** Move constructors and assignment, moved-from state, why `noexcept` changes `std::vector` growth. Demo: count copies and moves during `vector` reallocation.
- [x] `linux02_file_descriptors`: **File descriptors.** The per-process fd table, open file descriptions, `dup`, `O_CLOEXEC`, partial reads and writes. Demo: two fds sharing one file offset.

**Tue**
- [x] `cpp07_perfect_forwarding`: **Forwarding references and `std::forward`.** Reference collapsing and `emplace_back`. Demo: a `make_logged<T>(args...)` factory.
- [ ] `arch02_caches`: **Caches and the memory hierarchy.** Cache lines, associativity, latency numbers. Demo: row-major vs column-major traversal, timed.

**Wed**
- [ ] `cpp08_unique_ptr`: **`std::unique_ptr` inside out.** Ownership transfer, custom deleters, empty-base optimisation, `sizeof` tricks. Demo: read libstdc++'s `unique_ptr` and wrap `FILE*`.
- [ ] `rust02_borrowing`: **Borrowing and lifetimes.** `&` vs `&mut`, aliasing XOR mutability, and lifetimes as the compiler sees them. Demo: the classic iterator-invalidation bug, which Rust rejects.

**Thu**
- [ ] `cpp09_shared_ptr`: **`shared_ptr` and `weak_ptr`.** The control block, atomic refcounts, `make_shared`, cycles. Demo: a cycle leak, fixed with `weak_ptr`.
- [ ] `crypto02_hash_functions`: **Hash functions.** Preimage, second preimage and collision resistance; how SHA-256 is built (Merkle-Damgård); length extension. Demo: `sha256sum`, then the avalanche effect.

**Fri**
- [ ] `cpp10_owning_types`: **Writing your own owning type.** A move-only `UniqueFd` with `release()`/`reset()` and a strong exception guarantee. Demo: use it around `open`/`pipe`.
- [ ] `net01_sockets_basics`: **Networking from a programmer's view.** Layers, IP and ports, and the sockets API (`socket`/`bind`/`listen`/`accept`/`connect`). Demo: a minimal TCP echo server and client.

## Week 3: memory and layout
**Mon**
- [ ] `cpp11_layout_alignment`: **Object layout.** `sizeof`, `alignof`, padding, member order, trivially copyable types. Demo: shrink a struct by reordering its members; check with `pahole`.
- [ ] `linux03_processes`: **Processes.** `fork`, `exec`, `wait`, zombies and orphans, copy-on-write. Demo: a tiny shell that runs one command.

**Tue**
- [ ] `cpp12_vtables`: **Virtual functions under the hood.** vptr and vtable, the cost of a virtual call, devirtualisation, `final`. Demo: Compiler Explorer output, and a vtable dump in GDB.
- [ ] `arch03_virtual_memory`: **Virtual memory.** Page tables, the TLB, page faults, what RSS and VSZ mean. Demo: `/proc/self/maps` and touching pages to watch RSS grow.

**Wed**
- [x] `cpp13_undefined_behaviour`: **Undefined behaviour.** What it is, why optimisers exploit it, common UB (signed overflow, out-of-bounds access, lifetime). Demo: a signed-overflow loop that `-O2` turns infinite; UBSan catches it.
- [x] `rust03_enums_match`: **Enums and pattern matching.** Algebraic types vs `std::variant`, exhaustive `match`, `Option`. Demo: a small protocol state machine in both languages.

**Thu**
- [x] `cpp14_new_delete_allocators`: **`new`, `delete` and allocators.** `operator new`, placement new, alignment, the allocator interface. Demo: count allocations by replacing global `operator new`.
- [x] `crypto03_symmetric_ciphers`: **Symmetric encryption.** AES as a block cipher; ECB, CBC and CTR modes; why ECB leaks. Demo: the ECB penguin built from a bitmap with OpenSSL.

**Fri**
- [x] `dsa01_complexity`: **Complexity and real cost.** Big-O and what it hides (constants, caches, allocation); measuring with `std::time::Instant`. Demo (Rust): linear vs binary search vs `HashSet` lookups as n grows, the measured curves animated.
- [x] `tools02_perf_flamegraphs`: **perf and flame graphs.** Sampling, `perf stat`/`record`/`report`, building a flame graph. Demo: profile a slow program and fix its hotspot.

## Week 4: containers and templates
**Mon**
- [x] `cpp15_vector_internals`: **`std::vector` internals.** Size vs capacity, the growth factor, iterator invalidation rules, `reserve`. Demo: print addresses as the vector grows.
- [x] `linux04_signals`: **Signals.** Delivery, masks, `sigaction`, async-signal-safety, `signalfd`. Demo: clean shutdown on SIGTERM, done right.

**Tue**
- [x] `cpp16_templates_basics`: **Templates.** Function and class templates, instantiation, specialisation, two-phase lookup. Demo: look at the instantiated symbols with `nm -C`.
- [x] `arch04_scheduler`: **How Linux schedules threads.** Runqueues, CFS to EEVDF, nice values, context switches. Demo: `chrt`, `taskset` and `perf sched`.

**Wed**
- [x] `cpp17_type_deduction`: **Type deduction.** Template argument deduction, `auto`, `decltype`, `decltype(auto)`. Demo: reveal deduced types with a deliberate compile error.
- [x] `rust04_error_handling`: **Error handling in Rust.** `Result`, the `?` operator, custom errors, `thiserror` and `anyhow`. Demo: a config-file parser.

**Thu**
- [x] `cpp18_constexpr`: **Compile-time computation.** `constexpr`, `consteval`, `constinit`, `if constexpr`. Demo: a CRC table generated at compile time.
- [x] `crypto04_mac_aead`: **MACs and authenticated encryption.** HMAC, encrypt-then-MAC, AES-GCM and ChaCha20-Poly1305, nonce reuse. Demo: libsodium `crypto_aead`, then a tampered ciphertext failing to decrypt.

**Fri**
- [x] `dsa02_dynamic_arrays`: **Dynamic arrays and amortized growth.** How `Vec` grows, amortized O(1) push, what a reallocation costs. Demo (Rust): trace every reallocation of a real `Vec` and replay it as an animation.
- [x] `net02_tcp_in_depth`: **TCP in depth.** The three-way handshake, sequence numbers, flow and congestion control, TIME_WAIT. Demo: capture the echo server with tcpdump or Wireshark.

## Week 5: generic code and errors
**Mon**
- [x] `cpp19_concepts`: **Concepts.** `requires` clauses, standard concepts, much better error messages. Demo: constrain a generic `checksum()` and compare the error messages.
- [x] `linux05_pipes_ipc`: **Pipes, FIFOs and an IPC overview.** Pipe buffers, `SIGPIPE`, a tour of IPC options. Demo: `ls | wc` built by hand.

**Tue**
- [x] `cpp20_variadic_templates`: **Variadic templates and fold expressions.** Parameter packs, `sizeof...`, folds. Demo: a type-safe `log(fmt, args...)`.
- [x] `arch05_linux_boot`: **How a Linux system boots.** Boot ROM, bootloader, kernel, initramfs, init/systemd. Demo: annotated boot logs (builds on my BSP work).

**Wed**
- [ ] `dsa03_linked_lists`: **Linked lists, and why Rust makes them hard.** A singly linked list with `Option<Box<Node>>`; push, pop and reverse with the pointer rewiring animated; against `Vec` on a real benchmark. Demo (Rust).
- [ ] `tools03_valgrind_memory`: **Memory debugging.** Valgrind memcheck and massif vs ASan, and what each one catches. Demo: find a leak and an invalid read.

**Thu**
- [ ] `net03_udp_dns_wireshark`: **UDP, DNS and Wireshark.** Datagrams, message boundaries, a DNS query on the wire. Demo: send a raw DNS query over UDP and decode the reply.
- [ ] `dsa04_stacks_queues`: **Stacks, queues and ring buffers.** LIFO, FIFO, and a ring buffer with head and tail indices (the idea behind `VecDeque`). Demo (Rust): a ring buffer whose wrap-around is replayed step by step.

**Fri**
- [ ] `tools04_tracing`: **Tracing.** strace, ltrace, ftrace, and a first look at eBPF/bpftrace. Demo: trace every `openat` on the system with bpftrace.
- [ ] `net06_ip_routing`: **IP, routing and the MTU.** Addresses and prefixes, the routing table, neighbours (ARP), MTU and fragmentation, path MTU discovery. Demo: `ip route get`, `ip neigh`, and `ping -M do` to find the path MTU.

**Sat**
- [ ] `dsa05_hash_tables`: **Hash tables.** Hash functions, buckets, open addressing with linear probing, load factor and resizing; what Rust's `HashMap` does. Demo (Rust): a probing table that traces every insert and probe, animated.
- [ ] `tools05_fuzzing`: **Fuzzing.** Coverage-guided fuzzing with libFuzzer, finding a real bug in a small parser. Demo: fuzz until it crashes, then minimize the input.

**Sun**
- [ ] `net07_udp_multicast`: **UDP broadcast and multicast.** Group addresses, `IP_ADD_MEMBERSHIP`, TTL and loopback, what IGMP does. Demo: one sender and two receivers on one host.
- [ ] `rust05_traits_generics`: **Traits and generics.** Traits vs concepts, static vs dynamic dispatch (`dyn`). Demo: one trait with both dispatch styles; compare the assembly.

## Week 6: catching the other tracks up (C++ paused)
**Mon**
- [ ] `crypto05_randomness`: **Randomness.** CSPRNGs, `getrandom()`, `/dev/urandom`, why `rand()` is not crypto. Demo: predict `std::mt19937` output from its state.
- [ ] `dsa06_sorting_basics`: **Sorting I: insertion sort and merge sort.** Loop invariants, stability, O(n^2) vs O(n log n). Demo (Rust): both sorts emit compare/swap traces, animated side by side.

**Tue**
- [ ] `tools06_git_internals`: **Git internals.** Blobs, trees, commits and refs; the index; packfiles. Demo: build a commit by hand with `hash-object`, `mktree` and `commit-tree`, then inspect `.git/objects`.
- [ ] `net08_socket_tuning`: **Socket options that matter.** Buffer sizes, Nagle and `TCP_NODELAY`, `SO_REUSEADDR` vs `SO_REUSEPORT`, keepalive, the main sysctls. Demo: small-write latency with and without `TCP_NODELAY`.

**Wed**
- [ ] `rust06_smart_pointers`: **Rust smart pointers.** `Box`, `Rc`, `Arc`, `RefCell`, interior mutability. Demo: a tree with parent links via `Weak`.
- [ ] `crypto06_public_key`: **Public-key cryptography.** Diffie-Hellman, RSA intuition, elliptic curves at a high level. Demo: an X25519 key exchange with libsodium.

**Thu**
- [ ] `linux07_epoll`: **I/O multiplexing.** `select`, `poll`, `epoll`, level vs edge triggering. Demo: one thread serving many pipes.
- [ ] `arch06_elf`: **The ELF format.** Header, sections vs segments, symbols, relocations. Demo: `readelf` and `objdump` on our own binary.

**Fri**
- [ ] `dsa07_quicksort_heapsort`: **Sorting II: quicksort, heapsort and the standard library.** Partitioning, bad pivots, the introsort idea, `sort` vs `sort_unstable` (check which algorithms the installed Rust uses). Demo (Rust): partition steps replayed from a real trace, plus a benchmark.
- [ ] `tools07_cmake`: **CMake done right.** Targets and usage requirements (`PUBLIC`/`PRIVATE`/`INTERFACE`), out-of-source builds, `find_package`, presets. Demo: turn a variable-soup CMakeLists into a target-based one and show what each target propagates.

**Sat**
- [ ] `net09_zero_copy`: **Zero-copy I/O.** `read`/`write` copies vs `sendfile`, `splice` and `MSG_ZEROCOPY`, and where the copies really go. Demo: serve a large file three ways, timed and straced.
- [ ] `rust07_send_sync`: **Fearless concurrency.** `Send` and `Sync`, `Mutex` and `Arc`, channels, scoped threads. Demo: the C++ racy counter in Rust, which won't compile until fixed.

**Sun**
- [ ] `crypto07_signatures_pki`: **Signatures and certificates.** Ed25519 signatures, X.509, chains of trust, CAs. Demo: build a tiny CA with OpenSSL and verify a chain.
- [ ] `linux06_mmap`: **`mmap` and shared memory.** File-backed vs anonymous mappings, `MAP_SHARED`, `shm_open`. Demo: two processes sharing a counter.

## Week 7: catching the other tracks up (C++ paused)
**Mon**
- [ ] `arch07_linking_loading`: **Linking and loading.** Static vs dynamic linking, `ld.so`, PLT and GOT, lazy binding, `LD_PRELOAD`. Demo: intercept `malloc` with `LD_PRELOAD`.
- [ ] `dsa08_binary_heaps`: **Binary heaps and priority queues.** An array-backed heap, sift up and down, heapify in O(n), `BinaryHeap`. Demo (Rust): sift operations replayed from a trace; top-k with a heap.

**Tue**
- [ ] `tools08_static_analysis`: **Warnings and static analysis.** Which warning flags matter, `-Werror` policy, clang-tidy checks, `-fanalyzer`. Demo: one small buggy file, and what each tool finds (and misses).
- [ ] `net04_epoll_tcp_server`: **A non-blocking TCP server.** epoll plus non-blocking sockets plus our `UniqueFd`; handling partial writes. Demo: load-test it with many clients.

**Wed**
- [ ] `rust08_unsafe_ffi`: **unsafe Rust and FFI.** What `unsafe` permits, calling C from Rust and Rust from C++ (`cxx`). Demo: call our C++ fd library from Rust.
- [ ] `crypto08_tls13`: **The TLS 1.3 handshake.** ClientHello to Finished, key schedule, forward secrecy. Demo: `openssl s_client -msg` against a local server, annotated.

**Thu**
- [ ] `linux08_unix_sockets`: **Unix domain sockets.** Stream vs datagram, abstract namespace, passing fds with `SCM_RIGHTS`. Demo: hand an open file to another process.
- [ ] `arch08_calling_conventions`: **Calling conventions and the stack.** System V AMD64 vs AAPCS64, prologue and epilogue, the red zone. Demo: step through a call in GDB at the instruction level.

**Fri**
- [ ] `dsa09_binary_search_trees`: **Binary search trees.** Insert, search and delete (the two-children case), in-order traversal, and how a sorted insert order degrades a BST into a list. Demo (Rust): every comparison and pointer change traced and replayed; balanced vs sorted insert depth.
- [ ] `tools09_reading_assembly`: **Reading compiler output.** x86-64 basics for C/C++ programmers: registers, calls, loads and stores, what `-O0` vs `-O2` changes. Demo: `objdump -d` and `gcc -S` on three small functions, read line by line.

**Sat**
- [ ] `net05_http_from_scratch`: **HTTP from scratch.** Request and response format, keep-alive, parsing pitfalls. Demo: a minimal HTTP server on top of the epoll server, tested with curl.
- [ ] `rust09_iterators_closures`: **Iterators and closures.** Adaptors, laziness, `Fn`/`FnMut`/`FnOnce`, zero-cost abstraction. Demo: an iterator chain vs a manual loop, compared in the generated assembly.

**Sun**
- [ ] `crypto09_password_hashing`: **Password hashing.** Why plain hashes fail, salts, slow KDFs (PBKDF2, scrypt, Argon2). Demo: a dictionary attack on unsalted SHA-256 vs the cost of a slow KDF.
- [ ] `linux09_timers_eventfd`: **timerfd, eventfd and signalfd.** Timers, wakeups and signals as file descriptors, all in one event loop. Demo: an epoll loop driven by all three.

## Week 8: catching the other tracks up (C++ paused)
**Mon**
- [ ] `arch09_simd_basics`: **SIMD basics.** Vector registers, auto-vectorization and why it fails. Demo: one loop with and without vectorization, timed, with the generated instructions.
- [ ] `dsa10_avl_trees`: **Self-balancing trees: AVL.** Balance factors, the four rotation cases, O(log n) height; where red-black trees and `BTreeMap` fit. Demo (Rust): rotations replayed from a real trace while inserting 1..15.

**Tue**
- [ ] `tools10_reproducible_builds`: **Reproducible builds.** Why two builds of the same source differ (timestamps, paths, build ids, ordering), `SOURCE_DATE_EPOCH`, `-ffile-prefix-map`. Demo: build twice, find every difference, then make the checksums match.
- [ ] `net10_io_uring_networking`: **io_uring for networking.** Submission and completion rings, accept/recv/send as requests, compared with epoll. Demo: an io_uring echo server (liburing if installed, else the raw syscalls), checked against the epoll server.

**Wed**
- [ ] `rust10_async_basics`: **async Rust basics.** Futures, `poll`, wakers, executors; why async is not threads. Demo: a tiny hand-written executor running two futures.
- [ ] `crypto10_secure_boot`: **Secure boot chains.** Signed bootloader, kernel and rootfs; the chain of trust from boot ROM to userspace (i.MX HAB, U-Boot verified boot). Demo: sign and verify a FIT image.

**Thu**
- [ ] `linux10_inotify_locking`: **inotify and file locking.** Watching files for changes; `flock` vs `fcntl` locks and their surprises. Demo: two processes contending for one lock.
- [ ] `arch10_cache_coherence`: **Cache coherence (MESI).** How cores agree on memory, and cache-line ping-pong. Demo: false sharing measured and explained with MESI states.

## Week 9: C++ resumes, every track at 10
**Mon**
- [ ] `cpp21_exceptions`: **How exceptions work.** Throwing, unwinding tables (the zero-cost model), exception safety guarantees. Demo: `readelf --debug-dump=frames` and the cost of a throw.
- [ ] `cpp22_error_codes_expected`: **Errors without exceptions.** `std::error_code`, `std::expected` (C++23), when to use which. Demo: refactor the fd wrapper to return `expected`.

**Tue**
- [ ] `cpp23_optional_variant`: **`optional`, `variant` and `visit`.** Sum types in C++, the overload pattern, costs. Demo: the protocol state machine from rust03, rewritten in C++.
- [ ] `cpp24_views_span_string_view`: **Non-owning views.** `string_view` and `span`, lifetime pitfalls. Demo: a dangling `string_view` that ASan catches.

**Wed**
- [ ] `cpp25_lambdas`: **Lambdas under the hood.** Closure types, captures by value and by reference, `mutable`, generic lambdas. Demo: the compiler-generated class in C++ Insights.
- [ ] `cpp26_threads`: **Threads in C++.** `std::thread`, join vs detach, `jthread` and `stop_token`. Demo: a worker pool that can be cancelled.

**Thu**
- [ ] `cpp27_memory_model`: **Data races and the C++ memory model.** Happens-before, sequenced-before, why races are UB. Demo: TSan on a racy counter.
- [ ] `cpp28_mutexes`: **Mutexes and locking.** `mutex`, `lock_guard`, `scoped_lock`, `shared_mutex`, deadlock and lock ordering. Demo: cause a deadlock, then fix it with `scoped_lock`.

**Fri**
- [ ] `cpp29_condition_variables`: **Condition variables.** Waiting correctly, spurious wakeups, a producer-consumer queue. Demo: a bounded blocking queue.
- [ ] `cpp30_atomics`: **`std::atomic` and memory orders.** Relaxed, acquire/release, seq_cst; how they map to x86 and ARM. Demo: a message-passing flag, plus Compiler Explorer output for both ISAs.

**Sat**
- [ ] `cpp31_spsc_ring_buffer`: **A lock-free SPSC ring buffer.** Head and tail indices, acquire/release, power-of-two masks. Demo: build it, then stress-test it with TSan.
- [ ] `cpp32_futures_async`: **Futures, promises and `std::async`.** Launch policies, the blocking-destructor trap, their limits. Demo: a parallel file checksum.

**Sun**
- [ ] `cpp33_cache_friendly`: **Cache-friendly C++.** Array of structs vs struct of arrays, false sharing, `hardware_destructive_interference_size`. Demo: a false-sharing benchmark, before and after padding.
- [ ] `cpp34_benchmarking`: **Measuring performance.** Google Benchmark, `DoNotOptimize`, variance, CPU frequency pitfalls. Demo: benchmark a `map` vs `unordered_map` vs sorted `vector` lookup.

## Week 10: C++ continued
**Mon**
- [ ] `cpp35_optimizer`: **What the optimiser does.** Inlining, LTO, PGO, `-O2` vs `-O3`, reading the generated assembly. Demo: PGO on a branchy program.
- [ ] `cpp36_odr_static_init`: **The ODR and static initialisation.** `inline` variables, the static init order fiasco, function-local statics. Demo: reproduce the fiasco across two TUs, then fix it.

**Tue**
- [ ] `cpp37_shared_libs_abi`: **Shared libraries and ABI.** Symbol visibility, sonames, ABI breaks, pimpl. Demo: break the ABI by adding a member, then fix it with pimpl.
- [ ] `cpp38_modules`: **C++20 modules vs headers.** What modules fix, how GCC and Clang support them today, CMake support. Demo: convert a small library to a module.

**Wed**
- [ ] `cpp39_sanitizers`: **Sanitizers in practice.** ASan, UBSan, TSan and MSan: how they work (shadow memory) and their cost. Demo: one buggy program, four sanitizers.
- [ ] `cpp40_codebase_hygiene`: **A healthy C++ codebase.** Warning flags, clang-tidy, clang-format, CMake targets, CI. Capstone: set up a template repo for the next plan.

**Thu**
- [ ] `cpp41_ranges_views`: **Ranges and views (C++20).** Lazy pipelines with `views::filter`/`transform`, dangling protection, cost. Demo: a view pipeline vs a hand-written loop, compared in the generated code.
- [ ] `cpp42_coroutines_intro`: **Coroutines, a first look (C++20).** `co_await`, `co_yield`, the coroutine frame and where it is allocated. Demo: a small generator and what the compiler builds for it.


## After week 10
Write `PLAN-02` from the "Months 3-4" row in [SCOPE.md](SCOPE.md) (it continues the DSA
track: trees, tries, graphs, dynamic programming, union-find). Adjust by what felt weak.
