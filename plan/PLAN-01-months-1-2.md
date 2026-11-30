# Video plan 01: months 1-2 (80 videos)

This is the first slice of [SCOPE.md](SCOPE.md).

- **Pace:** 2 videos per working day, 5 days a week, 8 weeks, each 10 to 15 minutes.
- **Two slots a day:**
  - **A** is always C++.
  - **B** depends on the weekday: Mon Linux, Tue architecture and OS, Wed Rust,
    Thu crypto and security, Fri tooling (weeks 1, 3, 5, 7) or networking (weeks 2, 4, 6, 8).
- **Dates are a guide, the order is the plan.** If you skip a day, carry on with the
  first unchecked day. Holidays (25 Dec, 1 Jan) just push everything back a day.
- **Ids:** each id is the `python video.py <id>` target, under `src/<track>/<id>/`.
- **Tracking:** tick the box when the mp4 is rendered and watched.

Per-track totals for this plan: C++ 40, Linux 8, architecture 8, Rust 8, crypto 8,
tools 4, networking 4.

---

## Week 1 (30 Nov - 4 Dec): how a C++ program comes to exist
**Mon (2026-11-30)**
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
- [ ] `crypto01_security_goals`: **What crypto actually protects.** Confidentiality, integrity, authenticity; threat models; Kerckhoffs's principle. Demo: tampering with an "encrypted" file that has no integrity check.

**Fri**
- [x] `cpp05_raii_rule_of_five`: **RAII and the rule of 0/3/5.** What the compiler generates, when to write your own special members, and why most types should write none. Demo: an fd wrapper written three ways.
- [ ] `tools01_gdb_essentials`: **GDB essentials.** Breakpoints, `bt`, `frame`, watchpoints, inspecting STL types, core dumps. Demo: debug a crash from a core file.

## Week 2 (7-11 Dec): move semantics and owning types
**Mon**
- [x] `cpp06_move_semantics`: **Copy vs move.** Move constructors and assignment, moved-from state, why `noexcept` changes `std::vector` growth. Demo: count copies and moves during `vector` reallocation.
- [ ] `linux02_file_descriptors`: **File descriptors.** The per-process fd table, open file descriptions, `dup`, `O_CLOEXEC`, partial reads and writes. Demo: two fds sharing one file offset.

**Tue**
- [ ] `cpp07_perfect_forwarding`: **Forwarding references and `std::forward`.** Reference collapsing and `emplace_back`. Demo: a `make_logged<T>(args...)` factory.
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

## Week 3 (14-18 Dec): memory and layout
**Mon**
- [ ] `cpp11_layout_alignment`: **Object layout.** `sizeof`, `alignof`, padding, member order, trivially copyable types. Demo: shrink a struct by reordering its members; check with `pahole`.
- [ ] `linux03_processes`: **Processes.** `fork`, `exec`, `wait`, zombies and orphans, copy-on-write. Demo: a tiny shell that runs one command.

**Tue**
- [ ] `cpp12_vtables`: **Virtual functions under the hood.** vptr and vtable, the cost of a virtual call, devirtualisation, `final`. Demo: Compiler Explorer output, and a vtable dump in GDB.
- [ ] `arch03_virtual_memory`: **Virtual memory.** Page tables, the TLB, page faults, what RSS and VSZ mean. Demo: `/proc/self/maps` and touching pages to watch RSS grow.

**Wed**
- [ ] `cpp13_undefined_behaviour`: **Undefined behaviour.** What it is, why optimisers exploit it, common UB (signed overflow, out-of-bounds access, lifetime). Demo: a signed-overflow loop that `-O2` turns infinite; UBSan catches it.
- [ ] `rust03_enums_match`: **Enums and pattern matching.** Algebraic types vs `std::variant`, exhaustive `match`, `Option`. Demo: a small protocol state machine in both languages.

**Thu**
- [ ] `cpp14_new_delete_allocators`: **`new`, `delete` and allocators.** `operator new`, placement new, alignment, the allocator interface. Demo: count allocations by replacing global `operator new`.
- [ ] `crypto03_symmetric_ciphers`: **Symmetric encryption.** AES as a block cipher; ECB, CBC and CTR modes; why ECB leaks. Demo: the ECB penguin built from a bitmap with OpenSSL.

**Fri**
- [ ] `cpp15_vector_internals`: **`std::vector` internals.** Size vs capacity, the growth factor, iterator invalidation rules, `reserve`. Demo: print addresses as the vector grows.
- [ ] `tools02_perf_flamegraphs`: **perf and flame graphs.** Sampling, `perf stat`/`record`/`report`, building a flame graph. Demo: profile a slow program and fix its hotspot.

## Week 4 (21-25 Dec): templates and generic code
**Mon**
- [ ] `cpp16_templates_basics`: **Templates.** Function and class templates, instantiation, specialisation, two-phase lookup. Demo: look at the instantiated symbols with `nm -C`.
- [ ] `linux04_signals`: **Signals.** Delivery, masks, `sigaction`, async-signal-safety, `signalfd`. Demo: clean shutdown on SIGTERM, done right.

**Tue**
- [ ] `cpp17_type_deduction`: **Type deduction.** Template argument deduction, `auto`, `decltype`, `decltype(auto)`. Demo: reveal deduced types with a deliberate compile error.
- [ ] `arch04_scheduler`: **How Linux schedules threads.** Runqueues, CFS to EEVDF, nice values, context switches. Demo: `chrt`, `taskset` and `perf sched`.

**Wed**
- [ ] `cpp18_constexpr`: **Compile-time computation.** `constexpr`, `consteval`, `constinit`, `if constexpr`. Demo: a CRC table generated at compile time.
- [ ] `rust04_error_handling`: **Error handling in Rust.** `Result`, the `?` operator, custom errors, `thiserror` and `anyhow`. Demo: a config-file parser.

**Thu**
- [ ] `cpp19_concepts`: **Concepts.** `requires` clauses, standard concepts, much better error messages. Demo: constrain a generic `checksum()` and compare the error messages.
- [ ] `crypto04_mac_aead`: **MACs and authenticated encryption.** HMAC, encrypt-then-MAC, AES-GCM and ChaCha20-Poly1305, nonce reuse. Demo: libsodium `crypto_aead`, then a tampered ciphertext failing to decrypt.

**Fri**
- [ ] `cpp20_variadic_templates`: **Variadic templates and fold expressions.** Parameter packs, `sizeof...`, folds. Demo: a type-safe `log(fmt, args...)`.
- [ ] `net02_tcp_in_depth`: **TCP in depth.** The three-way handshake, sequence numbers, flow and congestion control, TIME_WAIT. Demo: capture the echo server with tcpdump or Wireshark.

## Week 5 (28 Dec - 1 Jan): errors, vocabulary types, lambdas
**Mon**
- [ ] `cpp21_exceptions`: **How exceptions work.** Throwing, unwinding tables (the zero-cost model), exception safety guarantees. Demo: `readelf --debug-dump=frames` and the cost of a throw.
- [ ] `linux05_pipes_ipc`: **Pipes, FIFOs and an IPC overview.** Pipe buffers, `SIGPIPE`, a tour of IPC options. Demo: `ls | wc` built by hand.

**Tue**
- [ ] `cpp22_error_codes_expected`: **Errors without exceptions.** `std::error_code`, `std::expected` (C++23), when to use which. Demo: refactor the fd wrapper to return `expected`.
- [ ] `arch05_linux_boot`: **How a Linux system boots.** Boot ROM, bootloader, kernel, initramfs, init/systemd. Demo: annotated boot logs (builds on my BSP work).

**Wed**
- [ ] `cpp23_optional_variant`: **`optional`, `variant` and `visit`.** Sum types in C++, the overload pattern, costs. Demo: the protocol state machine from rust03, rewritten in C++.
- [ ] `rust05_traits_generics`: **Traits and generics.** Traits vs concepts, static vs dynamic dispatch (`dyn`). Demo: one trait with both dispatch styles; compare the assembly.

**Thu**
- [ ] `cpp24_views_span_string_view`: **Non-owning views.** `string_view` and `span`, lifetime pitfalls. Demo: a dangling `string_view` that ASan catches.
- [ ] `crypto05_randomness`: **Randomness.** CSPRNGs, `getrandom()`, `/dev/urandom`, why `rand()` is not crypto. Demo: predict `std::mt19937` output from its state.

**Fri**
- [ ] `cpp25_lambdas`: **Lambdas under the hood.** Closure types, captures by value and by reference, `mutable`, generic lambdas. Demo: the compiler-generated class in C++ Insights.
- [ ] `tools03_valgrind_memory`: **Memory debugging.** Valgrind memcheck and massif vs ASan, and what each one catches. Demo: find a leak and an invalid read.

## Week 6 (4-8 Jan): concurrency, part 1
**Mon**
- [ ] `cpp26_threads`: **Threads in C++.** `std::thread`, join vs detach, `jthread` and `stop_token`. Demo: a worker pool that can be cancelled.
- [ ] `linux06_mmap`: **`mmap` and shared memory.** File-backed vs anonymous mappings, `MAP_SHARED`, `shm_open`. Demo: two processes sharing a counter.

**Tue**
- [ ] `cpp27_memory_model`: **Data races and the C++ memory model.** Happens-before, sequenced-before, why races are UB. Demo: TSan on a racy counter.
- [ ] `arch06_elf`: **The ELF format.** Header, sections vs segments, symbols, relocations. Demo: `readelf` and `objdump` on our own binary.

**Wed**
- [ ] `cpp28_mutexes`: **Mutexes and locking.** `mutex`, `lock_guard`, `scoped_lock`, `shared_mutex`, deadlock and lock ordering. Demo: cause a deadlock, then fix it with `scoped_lock`.
- [ ] `rust06_smart_pointers`: **Rust smart pointers.** `Box`, `Rc`, `Arc`, `RefCell`, interior mutability. Demo: a tree with parent links via `Weak`.

**Thu**
- [ ] `cpp29_condition_variables`: **Condition variables.** Waiting correctly, spurious wakeups, a producer-consumer queue. Demo: a bounded blocking queue.
- [ ] `crypto06_public_key`: **Public-key cryptography.** Diffie-Hellman, RSA intuition, elliptic curves at a high level. Demo: an X25519 key exchange with libsodium.

**Fri**
- [ ] `cpp30_atomics`: **`std::atomic` and memory orders.** Relaxed, acquire/release, seq_cst; how they map to x86 and ARM. Demo: a message-passing flag, plus Compiler Explorer output for both ISAs.
- [ ] `net03_udp_dns_wireshark`: **UDP, DNS and Wireshark.** Datagrams, message boundaries, a DNS query on the wire. Demo: send a raw DNS query over UDP and decode the reply.

## Week 7 (11-15 Jan): concurrency, part 2, and performance
**Mon**
- [ ] `cpp31_spsc_ring_buffer`: **A lock-free SPSC ring buffer.** Head and tail indices, acquire/release, power-of-two masks. Demo: build it, then stress-test it with TSan.
- [ ] `linux07_epoll`: **I/O multiplexing.** `select`, `poll`, `epoll`, level vs edge triggering. Demo: one thread serving many pipes.

**Tue**
- [ ] `cpp32_futures_async`: **Futures, promises and `std::async`.** Launch policies, the blocking-destructor trap, their limits. Demo: a parallel file checksum.
- [ ] `arch07_linking_loading`: **Linking and loading.** Static vs dynamic linking, `ld.so`, PLT and GOT, lazy binding, `LD_PRELOAD`. Demo: intercept `malloc` with `LD_PRELOAD`.

**Wed**
- [ ] `cpp33_cache_friendly`: **Cache-friendly C++.** Array of structs vs struct of arrays, false sharing, `hardware_destructive_interference_size`. Demo: a false-sharing benchmark, before and after padding.
- [ ] `rust07_send_sync`: **Fearless concurrency.** `Send` and `Sync`, `Mutex` and `Arc`, channels, scoped threads. Demo: the C++ racy counter in Rust, which won't compile until fixed.

**Thu**
- [ ] `cpp34_benchmarking`: **Measuring performance.** Google Benchmark, `DoNotOptimize`, variance, CPU frequency pitfalls. Demo: benchmark a `map` vs `unordered_map` vs sorted `vector` lookup.
- [ ] `crypto07_signatures_pki`: **Signatures and certificates.** Ed25519 signatures, X.509, chains of trust, CAs. Demo: build a tiny CA with OpenSSL and verify a chain.

**Fri**
- [ ] `cpp35_optimizer`: **What the optimiser does.** Inlining, LTO, PGO, `-O2` vs `-O3`, reading the generated assembly. Demo: PGO on a branchy program.
- [ ] `tools04_tracing`: **Tracing.** strace, ltrace, ftrace, and a first look at eBPF/bpftrace. Demo: trace every `openat` on the system with bpftrace.

## Week 8 (18-22 Jan): linking, ABI and large codebases
**Mon**
- [ ] `cpp36_odr_static_init`: **The ODR and static initialisation.** `inline` variables, the static init order fiasco, function-local statics. Demo: reproduce the fiasco across two TUs, then fix it.
- [ ] `linux08_unix_sockets`: **Unix domain sockets.** Stream vs datagram, abstract namespace, passing fds with `SCM_RIGHTS`. Demo: hand an open file to another process.

**Tue**
- [ ] `cpp37_shared_libs_abi`: **Shared libraries and ABI.** Symbol visibility, sonames, ABI breaks, pimpl. Demo: break the ABI by adding a member, then fix it with pimpl.
- [ ] `arch08_calling_conventions`: **Calling conventions and the stack.** System V AMD64 vs AAPCS64, prologue and epilogue, the red zone. Demo: step through a call in GDB at the instruction level.

**Wed**
- [ ] `cpp38_modules`: **C++20 modules vs headers.** What modules fix, how GCC and Clang support them today, CMake support. Demo: convert a small library to a module.
- [ ] `rust08_unsafe_ffi`: **unsafe Rust and FFI.** What `unsafe` permits, calling C from Rust and Rust from C++ (`cxx`). Demo: call our C++ fd library from Rust.

**Thu**
- [ ] `cpp39_sanitizers`: **Sanitizers in practice.** ASan, UBSan, TSan and MSan: how they work (shadow memory) and their cost. Demo: one buggy program, four sanitizers.
- [ ] `crypto08_tls13`: **The TLS 1.3 handshake.** ClientHello to Finished, key schedule, forward secrecy. Demo: `openssl s_client -msg` against a local server, annotated.

**Fri**
- [ ] `cpp40_codebase_hygiene`: **A healthy C++ codebase.** Warning flags, clang-tidy, clang-format, CMake targets, CI. Capstone: set up a template repo for the next plan.
- [ ] `net04_epoll_tcp_server`: **A non-blocking TCP server.** epoll plus non-blocking sockets plus our `UniqueFd`; handling partial writes. Demo: load-test it with many clients.

---

## After week 8
Write `PLAN-02-months-3-4.md` from the "Months 3-4" row in [SCOPE.md](SCOPE.md).
Adjust it by what felt weak in this block.
