# Video plan 02 (92 videos): every track to 20

Follows [PLAN-01](PLAN-01-months-1-2.md). Decided 2026-12-28: 10 videos per track was only a
start, so Linux, architecture, Rust, crypto, DSA, tools and networking each go from 10 to 20,
and the 22 C++ videos left over from PLAN-01 are mixed in, about every third video.

- **Calm pace first.** Each line below is a menu, not a checklist. Pick the 3-4 things worth
  remembering and explain those slowly; leave the rest out or put it in the code slides.
  Rules: the tutorial-video skill, "Calm pace".
- **A queue, not a calendar.** Follow it top to bottom, two videos to a day, as in PLAN-01.
- **Demos run on the VPS as a normal user:** no root, no unprivileged namespaces, no eBPF
  loading, no installs. Where a topic needs more, show what can be seen without it and say
  so on screen; never invent output.
- **Optional side topics:** see the list at the end of this file.
- **Tracking:** a box is ticked when its mp4 is rendered.

Totals after this plan: C++ 42, every other track 20.

---

## Week 9: every track to 20
**Mon**
- [x] `cpp21_exceptions`: **How exceptions work.** Throwing, unwinding tables (the zero-cost model), exception safety guarantees. Demo: `readelf --debug-dump=frames` and the cost of a throw.
- [x] `linux11_threads_futex`: **Threads under the hood.** What a thread is to the kernel: `clone`, a shared address space, its own stack; how a mutex sleeps with `futex`. Demo: strace a two-thread program and find `clone3` and `futex`.

**Tue**
- [x] `rust11_lifetimes_in_apis`: **Lifetimes in real APIs.** Structs that borrow, elision, when to own instead. Demo: a small parser that returns slices of its input, then an owned version.
- [x] `cpp22_error_codes_expected`: **Errors without exceptions.** `std::error_code`, `std::expected` (C++23), when to use which. Demo: refactor the fd wrapper to return `expected`.

**Wed**
- [x] `crypto11_constant_time`: **Timing leaks.** How the time a comparison takes can give away a secret; constant-time code. Demo: time an early-exit compare against a constant-time one on our own function.
- [x] `dsa11_red_black_trees`: **Red-black trees.** Balance with one colour bit, the rules, recolour or rotate; compared with AVL. Demo: (Rust) inserts replayed from a real trace.

**Thu**
- [x] `cpp23_optional_variant`: **`optional`, `variant` and `visit`.** Sum types in C++, the overload pattern, costs. Demo: the protocol state machine from rust03, rewritten in C++.
- [x] `arch11_huge_pages`: **The TLB and huge pages.** Why address translation costs time, and what bigger pages change. Demo: the same memory walk with and without `madvise(MADV_HUGEPAGE)`, timed.

**Fri**
- [x] `tools11_ebpf`: **eBPF: small programs in the kernel.** What runs where, the verifier, maps, and what people build with it. Demo: compile a small BPF program with clang and read its bytecode; loading needs root and is only explained.
- [ ] `cpp24_views_span_string_view`: **Non-owning views.** `string_view` and `span`, lifetime pitfalls. Demo: a dangling `string_view` that ASan catches.

**Sat**
- [x] `net11_ethernet_vlan`: **Ethernet and VLANs.** Frames, MAC addresses, switches, and one cable carrying several networks. Demo: decode a hand-made frame byte by byte, with and without a VLAN tag.
- [x] `linux12_durable_files`: **Is my file really saved?.** The page cache, why `write` returns early, `fsync`, and the write-then-rename pattern. Demo: time `write` with and without `fsync`, then replace a file atomically.

**Sun**
- [ ] `cpp25_lambdas`: **Lambdas under the hood.** Closure types, captures by value and by reference, `mutable`, generic lambdas. Demo: the compiler-generated class in C++ Insights.
- [ ] `rust12_cargo_modules`: **Modules, crates and Cargo.** How a project is laid out, visibility, workspaces, features. Demo: split one file into a library, a binary and a workspace, offline.

## Week 10: every track to 20
**Mon**
- [ ] `crypto12_key_storage`: **Where do keys live?.** Keys in files, environment and memory; encrypting a key with a passphrase; wiping. Demo: create an encrypted private key with OpenSSL and open it with the right and the wrong passphrase.
- [ ] `cpp26_threads`: **Threads in C++.** `std::thread`, join vs detach, `jthread` and `stop_token`. Demo: a worker pool that can be cancelled.

**Tue**
- [ ] `dsa12_b_trees`: **B-trees.** Wide nodes for disks and caches, splitting a full node, why databases and `BTreeMap` use them. Demo: (Rust) inserts and splits replayed from a real trace.
- [ ] `arch12_out_of_order`: **Out-of-order execution.** The CPU runs what is ready; dependency chains decide the speed. Demo: sum an array with one and with four accumulators.

**Wed**
- [ ] `cpp27_memory_model`: **Data races and the C++ memory model.** Happens-before, sequenced-before, why races are UB. Demo: TSan on a racy counter.
- [ ] `tools12_git_bisect`: **Finding the bad commit.** `git bisect`, automatic bisecting with a test script, commits that make it easy. Demo: a small repo with a hidden bug, found in a few steps.

**Thu**
- [ ] `net12_congestion_control`: **How TCP shares the network.** Slow start, backing off, CUBIC and BBR as two ideas. Demo: watch the congestion window of a local transfer with `ss -ti`.
- [ ] `cpp28_mutexes`: **Mutexes and locking.** `mutex`, `lock_guard`, `scoped_lock`, `shared_mutex`, deadlock and lock ordering. Demo: cause a deadlock, then fix it with `scoped_lock`.

**Fri**
- [ ] `linux13_proc_sys`: **Reading the system through /proc and /sys.** Files that are not files, and what a process tells you about itself. Demo: a tiny `ps` that only reads `/proc`.
- [ ] `rust13_testing`: **Testing in Rust.** Unit, integration and doc tests, and testing many random inputs with a small hand-written generator. Demo: find a real bug in a small function with random inputs.

**Sat**
- [ ] `cpp29_condition_variables`: **Condition variables.** Waiting correctly, spurious wakeups, a producer-consumer queue. Demo: a bounded blocking queue.
- [ ] `crypto13_key_derivation`: **One secret, many keys.** Why keys are not reused, HKDF extract and expand, labels. Demo: derive two keys with OpenSSL and check a test vector from RFC 5869.

**Sun**
- [ ] `dsa13_tries`: **Tries.** Storing words by their letters, prefix search, the radix tree idea. Demo: (Rust) autocomplete on a small word list, animated.
- [ ] `cpp30_atomics`: **`std::atomic` and memory orders.** Relaxed, acquire/release, seq_cst; how they map to x86 and ARM. Demo: a message-passing flag, plus Compiler Explorer output for both ISAs.

## Week 11: every track to 20
**Mon**
- [ ] `arch13_memory_ordering`: **Memory ordering in hardware.** Store buffers, x86 against ARM, what a fence does. Demo: a two-thread store-buffer test that sees the surprising result.
- [ ] `tools13_debug_info`: **What debug info really is.** DWARF, build ids, separate symbol files, debugging a stripped binary. Demo: strip a program, then give its symbols back to GDB.

**Tue**
- [ ] `cpp31_spsc_ring_buffer`: **A lock-free SPSC ring buffer.** Head and tail indices, acquire/release, power-of-two masks. Demo: build it, then stress-test it with TSan.
- [ ] `net13_nat_firewalls`: **NAT and firewalls.** Why your address is not your address, connection tracking, what a firewall decides. Demo: a toy NAT table in user space, following two connections.

**Wed**
- [ ] `linux14_daemons_systemd`: **Services the systemd way.** What a daemon needs today, unit files, readiness with `sd_notify`, restarts. Demo: a small service that sends its own ready message, received by a test socket.
- [ ] `cpp32_futures_async`: **Futures, promises and `std::async`.** Launch policies, the blocking-destructor trap, their limits. Demo: a parallel file checksum.

**Thu**
- [ ] `rust14_strings_collections`: **Strings and collections.** `String` and `&str`, UTF-8, choosing `Vec`, `HashMap` or `BTreeMap`, the entry API. Demo: count words in a text file, step by step.
- [ ] `crypto14_merkle_trees`: **Merkle trees.** One hash that protects a whole disk or log, and short proofs; dm-verity. Demo: build a small tree, change one block, and find it.

**Fri**
- [ ] `cpp33_cache_friendly`: **Cache-friendly C++.** Array of structs vs struct of arrays, false sharing, `hardware_destructive_interference_size`. Demo: a false-sharing benchmark, before and after padding.
- [ ] `dsa14_graphs_bfs_dfs`: **Graphs: BFS and DFS.** How to store a graph, a queue or a stack, what each order is good for. Demo: (Rust) both searches on the same maze, side by side.

**Sat**
- [ ] `arch14_atomic_instructions`: **How atomic instructions work.** `lock`, compare-and-swap, ARM's exclusive pairs, and their cost when cores compete. Demo: one counter, one thread against two.
- [ ] `cpp34_benchmarking`: **Measuring performance.** Google Benchmark, `DoNotOptimize`, variance, CPU frequency pitfalls. Demo: benchmark a `map` vs `unordered_map` vs sorted `vector` lookup.

**Sun**
- [ ] `tools14_coverage`: **Code coverage.** What coverage tells you, and what it does not. Demo: `gcov` on a small parser, then the missing test.
- [ ] `net14_ipv6`: **IPv6 without fear.** Address types, no NAT by design, dual-stack servers. Demo: one server socket that answers both IPv4 and IPv6 on localhost.

## Week 12: every track to 20
**Mon**
- [ ] `cpp35_optimizer`: **What the optimiser does.** Inlining, LTO, PGO, `-O2` vs `-O3`, reading the generated assembly. Demo: PGO on a branchy program.
- [ ] `linux15_capabilities`: **Capabilities: root in pieces.** Why root is too much, the capability sets, giving a program only what it needs. Demo: decode `CapEff` from `/proc/self/status`, and watch a bind to a low port be refused.

**Tue**
- [ ] `rust15_macros`: **Macros without fear.** What a macro is, `macro_rules!`, and what `println!` and derive do for you. Demo: write a tiny `hashmap!` macro and look at its expansion.
- [ ] `cpp36_odr_static_init`: **The ODR and static initialisation.** `inline` variables, the static init order fiasco, function-local statics. Demo: reproduce the fiasco across two TUs, then fix it.

**Wed**
- [ ] `crypto15_mutual_tls`: **Mutual TLS.** When the client also shows a certificate, and what the server checks. Demo: a local OpenSSL server that accepts one client and refuses another.
- [ ] `dsa15_topological_sort`: **Topological sort.** Putting tasks in an order that respects dependencies, and finding cycles. Demo: (Rust) order the targets of a small build.

**Thu**
- [ ] `cpp37_shared_libs_abi`: **Shared libraries and ABI.** Symbol visibility, sonames, ABI breaks, pimpl. Demo: break the ABI by adding a member, then fix it with pimpl.
- [ ] `arch15_interrupts`: **Interrupts.** How hardware gets the CPU's attention, the short and the long half of the work. Demo: watch `/proc/interrupts` and `/proc/softirqs` change under load.

**Fri**
- [ ] `tools15_binary_size`: **Where do the bytes go?.** Sections, map files, unused code, the flags that help. Demo: shrink a small C++ program step by step and check every step.
- [ ] `cpp38_modules`: **C++20 modules vs headers.** What modules fix, how GCC and Clang support them today, CMake support. Demo: convert a small library to a module.

**Sat**
- [ ] `net15_message_framing`: **Messages on top of TCP.** TCP is a stream: length prefixes, varints, versioning. Demo: a naive protocol that breaks when messages stick together, then a fixed one.
- [ ] `linux16_namespaces`: **Namespaces: what a container sees.** Each namespace hides one part of the system; how they combine into a container. Demo: compare `/proc/*/ns` links, and explain the error when a normal user calls `unshare`.

**Sun**
- [ ] `cpp39_sanitizers`: **Sanitizers in practice.** ASan, UBSan, TSan and MSan: how they work (shadow memory) and their cost. Demo: one buggy program, four sanitizers.
- [ ] `rust16_atomics_locks`: **Atomics: build a spinlock.** `AtomicBool`, acquire and release, a guard type, and why you use `Mutex` anyway. Demo: a spinlock from scratch against `std::sync::Mutex`.

## Week 13: every track to 20
**Mon**
- [ ] `crypto16_stack_overflow`: **Stack overflows and canaries.** What an overflow overwrites, and how a canary notices it. Demo: our own tiny program, with and without the stack protector.
- [ ] `cpp40_codebase_hygiene`: **A healthy C++ codebase.** Warning flags, clang-tidy, clang-format, CMake targets, CI. Capstone: set up a template repo for the next plan.

**Tue**
- [ ] `dsa16_dijkstra`: **Shortest paths with Dijkstra.** Always settle the closest node, and why a heap helps. Demo: (Rust) a small road map, step by step from a real trace.
- [ ] `arch16_context_switch`: **What a context switch costs.** What is saved and restored, and the hidden cost of cold caches. Demo: two processes passing one byte back and forth, timed.

**Wed**
- [ ] `cpp41_ranges_views`: **Ranges and views (C++20).** Lazy pipelines with `views::filter`/`transform`, dangling protection, cost. Demo: a view pipeline vs a hand-written loop, compared in the generated code.
- [ ] `tools16_gdb_advanced`: **GDB beyond the basics.** Conditional breakpoints, commands, a small Python helper, reverse debugging as an idea. Demo: catch the one bad call out of thousands.

**Thu**
- [ ] `net16_timeouts_retries`: **Timeouts and retries.** Deadlines, backoff, jitter, and how retries make an outage worse. Demo: simulate clients retrying together, then with jitter.
- [ ] `cpp42_coroutines_intro`: **Coroutines, a first look (C++20).** `co_await`, `co_yield`, the coroutine frame and where it is allocated. Demo: a small generator and what the compiler builds for it.

**Fri**
- [ ] `linux17_cgroups`: **cgroups: limits for processes.** Memory and CPU limits, the cgroup v2 tree, what happens at the limit. Demo: run a program with a 50 MB limit through `systemd-run --user --scope` and watch it be killed.
- [ ] `rust17_async_in_depth`: **Async in depth.** Why futures are pinned, running two at once, and what cancelling means. Demo: extend the rust10 executor with a join and a timeout.

**Sat**
- [ ] `crypto17_aslr_nx_cfi`: **ASLR, NX and control-flow protection.** Three defences and what each one takes away from an attacker. Demo: watch addresses move between runs, and read the protections of a binary with `readelf`.
- [ ] `dsa17_union_find`: **Union-find.** Who is connected to whom, path compression, union by size. Demo: (Rust) merge groups and watch the trees flatten.

**Sun**
- [ ] `arch17_numa`: **NUMA: memory that is far away.** Several memory controllers, local and remote access, first touch. Demo: read the topology with `lscpu` and `numactl`, and say honestly what one node can show.
- [ ] `tools17_cross_compiling`: **Cross-compiling.** Host and target, the sysroot, and what Yocto prepares for you. Demo: compile one function for ARM64 with clang and compare it with x86.

## Week 14: every track to 20
**Mon**
- [ ] `net17_http2`: **HTTP/2.** One connection, many streams, binary frames, and what is still blocked. Demo: read the frames of a tiny hand-built HTTP/2 exchange.
- [ ] `linux18_seccomp`: **seccomp: fewer syscalls, fewer problems.** A process gives up syscalls it does not need; strict mode and filters. Demo: a small filter that blocks one syscall.

**Tue**
- [ ] `rust18_async_runtime`: **What a runtime like Tokio does.** Tasks, a run queue, worker threads, blocking work; the idea of work stealing. Demo: a std-only executor with a run queue and two workers, compared with Tokio's docs.
- [ ] `crypto18_tpm`: **What a TPM is for.** Measured boot, PCRs and sealing, next to the secure boot of crypto10. Demo: replay the PCR extend operation with SHA-256 and see one changed step change the result.

**Wed**
- [ ] `dsa18_dynamic_programming`: **Dynamic programming.** Overlapping subproblems, a table instead of recursion. Demo: (Rust) edit distance, with the table filling in from a real trace.
- [ ] `arch18_kernel_memory`: **How the kernel manages memory.** Pages, the buddy allocator, slabs, reclaim and the OOM killer. Demo: read `/proc/meminfo` and `/proc/buddyinfo` before and after using memory.

**Thu**
- [ ] `tools18_latency`: **Measuring latency honestly.** Averages hide pain: percentiles, histograms, warm-up. Demo: the same service with and without rare pauses, average against p99.
- [ ] `net18_quic`: **QUIC and HTTP/3.** Why move to UDP, streams that do not block each other, faster starts. Demo: a small model of one lost packet over TCP and over QUIC, labelled as a model.

**Fri**
- [ ] `linux19_io_uring_files`: **io_uring for files.** The two rings, one syscall for many reads, when it helps (the networking side was net10). Demo: read a file with the raw io_uring syscalls and count the syscalls against `read`.
- [ ] `rust19_no_std`: **Rust without an operating system.** `core`, `alloc` and `std`, the panic handler, what embedded Rust looks like. Demo: build a tiny `no_std` program for the host and look at its size.

**Sat**
- [ ] `crypto19_trustzone_hsm`: **Secure worlds: TrustZone and HSMs.** Keeping a key where the main system cannot read it, and only asking for signatures. Demo: a two-process model of that boundary, clearly labelled as a simulation.
- [ ] `dsa19_string_search`: **Searching text.** The naive search, and how KMP avoids going back. Demo: (Rust) both searches on the same text, counting comparisons.

**Sun**
- [ ] `arch19_floating_point`: **Floating point.** Sign, exponent and fraction; why 0.1 + 0.2 is not 0.3; adding in a better order. Demo: take a `double` apart bit by bit.
- [ ] `tools19_deadlocks`: **Debugging a program that hangs.** Is it waiting or spinning? Thread backtraces, lock order, Helgrind. Demo: attach GDB to a deadlocked program and find both locks.

## Week 15: every track to 20
**Mon**
- [ ] `net19_packet_path`: **A packet's way through Linux.** From the network card to your `recv`: rings, softirqs, socket buffers, drops. Demo: watch `/proc/net/softnet_stat` and socket queues under load.
- [ ] `linux20_realtime`: **Real-time scheduling.** Latency versus throughput, `SCHED_FIFO`, priority inversion, why `mlock` matters. Demo: measure how late a 1 ms timer wakes up, idle and under load.

**Tue**
- [ ] `rust20_rust_in_linux`: **Rust in the Linux kernel.** Why the kernel accepts Rust, and how safe wrappers sit on top of C. Demo: a safe wrapper around a small C-style API, the same pattern in user space.
- [ ] `crypto20_secure_updates`: **Secure software updates.** Signed updates, stopping rollbacks, A/B slots. Demo: sign an update manifest, then have a small updater refuse a changed one and an old one.

**Wed**
- [ ] `dsa20_lru_cache`: **An LRU cache.** A hash map and a linked list working together for O(1) get and put. Demo: (Rust) a small cache whose hits, misses and evictions are replayed.
- [ ] `arch20_spectre`: **Speculation and Spectre.** How a wrong guess leaves traces in the cache, and what the fixes cost; the idea only, no exploit. Demo: time a cached and an uncached read, and read the kernel's list of mitigations.

**Thu**
- [ ] `tools20_shell_scripts`: **Shell scripts that do not bite.** Quoting, `set -euo pipefail` and its limits, cleaning up with `trap`. Demo: break a short script with one odd file name, then fix it.
- [ ] `net20_load_balancing`: **Load balancing.** Layer 4 and layer 7, round robin, consistent hashing when a server goes away. Demo: count how many keys move with modulo and with consistent hashing.

## After this plan
Write `PLAN-03` from the "Months 5-6" row and the uncovered items in [SCOPE.md](SCOPE.md).
Show it to the user before making videos from it.

---

## Optional side topics
Cut from the older videos when they were rewritten at the calm pace (2026-12-29). Bring one up
only if it helps that video's story; otherwise leave it out, or give it a line in the slides.
Never add one just to be complete.

- `net11_ethernet_vlan`: network layers, each one wrapped inside the next
- `crypto13_key_derivation`: post-quantum key exchange, combined with X25519 (ML-KEM)
- `crypto14_merkle_trees`: certificate transparency logs
- `crypto15_mutual_tls`: certificate revocation, and why short lifetimes help
- `net18_quic`: 0-RTT, and why it can be replayed
- `net19_packet_path`: the listen backlog
- `cpp33_cache_friendly`: locality in space and in time; when changed cache lines are written back
- `crypto20_secure_updates`: reproducible builds as a defence against hidden backdoors
