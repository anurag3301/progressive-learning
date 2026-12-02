"""arch03: Virtual memory. All output is real (demo/run.sh, run from a copy in /tmp/arch03 in
WSL2: Ubuntu 24.04, kernel 6.18 microsoft-standard-WSL2, gcc 13.3, AMD Ryzen 5 5600X).
WSL2 is a virtual machine, so timings say "measured in WSL2" and the TLB numbers are hedged.
Paging layout: Intel SDM vol. 3A ch. 4 (4-level paging) and the kernel's x86_64/mm.rst;
/proc formats: proc_pid_maps(5), docs admin-guide/mm/pagemap.rst; fault counters:
getrusage(2); THP: admin-guide/mm/transhuge.rst. Zen 3 TLB sizes (64 / 2048 entries) come
from AMD's family 19h optimization guide as quoted by secondary sources: hedged."""

SCENES = [
    ("intro", [
        "In the last video every pointer we chased was a virtual address, and translating it cost time. Today we open that box: virtual memory.",
        "We look at page tables, the TLB that caches them, and page faults, the trick that makes memory appear only when you touch it.",
        "And we answer a practical question: what do the VSZ and RSS columns in ps actually mean?",
        "All output is real, measured in WSL2 on an AMD Ryzen 5 5600X with Ubuntu 24.04. WSL2 is a virtual machine, which matters for timings.",
    ]),
    ("why", [
        "Two processes can use the very same address, and each one finds its own data there.",
        "That is because a program never sees physical memory. Every address it uses is virtual, and the hardware translates it on every access.",
        "Each process gets its own private map, with permissions. It cannot even name another process's memory, and kernel memory is off limits.",
        "And the map can point at nothing yet. The kernel fills it in lazily, when the program first touches a page.",
    ]),
    ("pages", [
        "Translating every byte separately would need an enormous map. So memory is cut into pages: 4 kibibytes on x86-64 Linux.",
        "Physical memory is cut the same way, into page frames. A frame is numbered by its physical address divided by 4096.",
        "The page table maps virtual pages to frames. The low 12 bits of an address, the offset inside the page, pass through unchanged.",
        "Neighbouring virtual pages can sit in frames that are far apart, or not exist at all. Only the page table knows.",
    ]),
    ("address48", [
        "A pointer on x86-64 is 64 bits wide, but this CPU uses only 48 of them. Slash proc slash cpuinfo says: 48 bits virtual.",
        "The top 16 bits must be copies of bit 47. Such addresses are called canonical; using any other address is a general protection fault.",
        "The lower half, up to hex 7fff ffff ffff, is user space: 128 tebibytes. The upper half, from hex ffff 8000 0000 0000, is the kernel's.",
        "CPUs with 5-level paging extend this to 57 bits. Ours has 4 levels, so we stay with 48.",
    ]),
    ("split", [
        "A flat table for 48 bits would need two to the 36 entries, about 69 billion per process, mostly empty.",
        "So the table is a tree with four levels. The low 12 bits of the address are the offset inside the page.",
        "Above that come four fields of 9 bits each. Each one is an index into one level of the tree.",
        "Intel calls the levels PML4, page directory pointer table, page directory, and page table. Linux calls them PGD, PUD, PMD and PTE.",
        "Why 9 bits? Each table is itself one 4 kibibyte page, holding 512 entries of 8 bytes. And 512 is two to the ninth.",
    ]),
    ("walk", [
        "Let's walk one real address: the heap pointer from our demo, hex 56cf b8f9 d2a0.",
        "The walk starts at the register CR3, which holds the physical address of this process's top table.",
        "Bits 47 to 39 give 173. Entry 173 of the PML4 points at a page directory pointer table.",
        "Bits 38 to 30 give 318, which selects the page directory. Bits 29 to 21 give 455, which selects the page table.",
        "Bits 20 to 12 give 413. That entry finally holds the physical frame number of our page.",
        "Add the offset, 672, and we have the physical address. That is four dependent memory loads before the real load can even start.",
    ]),
    ("pte", [
        "Every entry in every level has the same shape: a frame number plus flag bits.",
        "Bit 0 is present. If it is clear, the entry points at nothing, and any access raises a page fault.",
        "Bit 1 allows writes, and bit 2 allows user mode access. Kernel pages have it clear, so user code cannot reach them.",
        "The CPU sets bit 5, accessed, on use, and bit 6, dirty, on a write. The kernel reads them to decide what to evict or write back.",
        "Bit 63 is no execute. Data pages and the stack carry it, so injected bytes there cannot run as code.",
    ]),
    ("vaddr_run", [
        "Now real addresses. Our first demo decodes the address of a function, a global, a heap block, a libc function and a local variable.",
        "The code and the global share the first three indexes, 173, 318 and 364. So they sit in one 2 mebibyte region, under one page table.",
        "The heap is a little higher. It shares the same page directory, but needs its own page table.",
        "libc lives elsewhere, at PML4 index 240. And the stack sits at index 255, the very top of the user half.",
        "Run it again and every address changes. That is address space layout randomization, so never hard code these numbers.",
    ]),
    ("maps", [
        "The demo then prints its own map from slash proc slash self slash maps. Each line is one mapping: an address range with the same rules.",
        "The columns are the range, the permissions, with p for private, meaning copy on write, then the file offset, device, inode and path.",
        "Our program is five mappings: headers, code that is read and execute, read only data, a part made read only after startup, and writable data.",
        "Square brackets mark mappings with no file: the heap, the stack, and the vDSO, a small piece of kernel code mapped into every process.",
        "These are the ranges the kernel keeps for each process. When a page fault happens, this list decides whether the access was legal.",
    ]),
    ("tlb", [
        "Four extra loads for every memory access would make everything several times slower. So the CPU caches translations.",
        "That cache is the translation lookaside buffer, the TLB. It maps a virtual page number straight to a frame number and its flags.",
        "On a hit, translation is nearly free. On a miss, a hardware page walker reads the four levels, often from the normal data caches.",
        "TLBs are small: AMD lists 64 entries in this Zen 3 core's first level data TLB, and 2048 in the second. That covers 8 mebibytes.",
        "A context switch loads a new CR3. CPUs tag entries with an address space id, called PCID on x86, so a switch need not flush everything.",
    ]),
    ("fault", [
        "When the walk finds an entry that is not present, or the access breaks a permission, the CPU raises exception 14: a page fault.",
        "It stores the faulting address in register CR2, and an error code says whether it was a read or a write.",
        "The kernel looks the address up in the process's mappings. If no mapping covers it, or the permissions forbid it, the process gets SIGSEGV.",
        "If the access is legal, the kernel finds a frame, fills it, writes the page table entry, and returns. The CPU retries the instruction.",
        "A minor fault needs no input or output: a fresh zeroed page, or a file page already in memory.",
        "A major fault must first read the data from disk, or from swap. getrusage counts both kinds.",
    ]),
    ("touch_code", [
        "Our second demo shows demand paging. It maps 256 mebibytes of anonymous memory with mmap.",
        "It reads one byte from every page, then writes one byte to every page, writes again, and finally calls madvise with MADV_DONTNEED.",
        "After each step it prints VSZ and RSS from slash proc slash self slash status, and the new minor faults from getrusage.",
    ]),
    ("touch_run", [
        "Right after mmap, VSZ has grown by 258 mebibytes, 256 plus 2 for alignment. RSS has not moved, and there was no fault.",
        "mmap only created a mapping. No frame was allocated and no page table entry was written.",
        "Reading every page caused 65,536 minor faults, one per page. Yet RSS still did not grow.",
        "A read of untouched anonymous memory maps the kernel's shared zero page. Every read returns zeros from the same frame.",
        "Writing is different. Another 65,538 faults, and now RSS is 263,816 kibibytes. Each page got its own fresh frame.",
        "Writing a second time costs nothing: zero faults, and 0.7 milliseconds instead of 140. Measured in WSL2, that is about two microseconds per first touch.",
        "After MADV_DONTNEED, RSS drops back under 2 mebibytes, while VSZ stays. The mapping is still there, the memory is not.",
    ]),
    ("vsz_rss", [
        "So now the two columns. VSZ, the virtual size, is the total size of all mappings, used or not. RSS, the resident set size, is what is in RAM now.",
        "That is why a process can show gigabytes of VSZ and a few mebibytes of RSS. Reserving address space is cheap.",
        "From outside, slash usr slash bin slash time dash v prints the maximum RSS and the faults of a whole command.",
        "For our program: 263,648 kibibytes maximum resident, zero major faults and 131,147 minor faults, the two passes plus startup.",
        "One warning: shared library pages count in the RSS of every process that maps them. Summing RSS over processes counts them many times.",
    ]),
    ("pagemap", [
        "We can even ask which pages are present. Slash proc slash self slash pagemap has one 64-bit entry per virtual page.",
        "Our third demo maps four pages, writes to pages 0 and 2, and reads the four entries. Bit 63, present, is 1 for pages 0 and 2, and 0 for the others.",
        "The low 55 bits should be the frame number, but they read as zero. Since Linux 4.2 the kernel hides them unless you have CAP_SYS_ADMIN.",
        "The kernel documentation gives the reason: physical addresses help attacks such as Rowhammer.",
    ]),
    ("major", [
        "Now a major fault. The fourth demo writes a 16 mebibyte file, 4096 pages, syncs it, and drops it from the page cache with posix_fadvise.",
        "It maps the file and reads one byte per page. Cold, that gives 4096 major faults, one per page, because each page comes from disk.",
        "The second pass maps the same file again. Now the pages are cached: zero major faults, and only 256 minor ones.",
        "256 is 4096 divided by 16. Linux most likely maps up to 16 cached neighbours on each fault, a feature called fault around.",
        "One WSL2 detail: on the Windows drive under slash mnt slash c, every file fault counted as major. So the demo runs from slash tmp.",
    ]),
    ("huge", [
        "Back to translation cost. A page directory entry can set bit 7, the page size bit, and then it maps a whole 2 mebibyte page.",
        "The walk stops one level early, and the low 21 bits are all offset. One TLB entry now covers 512 times more memory.",
        "Linux does this with transparent huge pages. Here the setting is madvise: only regions marked with MADV_HUGEPAGE get them.",
        "With that hint, the demand paging test took 128 faults to read and 130 to write, instead of 65 thousand each.",
        "The first write pass took 50 milliseconds instead of 140, measured in WSL2. The price: memory comes in 2 mebibyte pieces, so sparse use wastes it.",
    ]),
    ("tlb_code", [
        "Finally, let's measure TLB reach. The last demo chases pointers through N pages in a random cycle, one load per page.",
        "Each node sits on a different cache line of its page. The cache footprint stays small, while every load needs a new translation.",
        "It runs once with 4 kibibyte pages and once with MADV_HUGEPAGE, and checks in smaps that huge pages were really used.",
    ]),
    ("tlb_run", [
        "Up to 64 pages, both columns take 0.89 nanoseconds per load. Everything hits the first level TLB and the L1 cache.",
        "At 128 pages, the 4 kibibyte column jumps to 2.45 nanoseconds, while huge pages stay at 0.89. That is the 64-entry first level TLB.",
        "From 1024 pages on, both columns slow down. The lines no longer fit in the 32 kibibyte L1 cache, so that part is cache misses.",
        "At 2048 pages, 4 kibibyte pages take 11.3 nanoseconds, huge pages 4.6. At 4096 pages it is 16.1 against 7.5.",
        "That is where we reach and pass the 2048 entries of the second level TLB. Most loads now need a page walk, and huge pages are twice as fast.",
        "One caveat: WSL2 is a virtual machine, so a TLB miss can walk both the guest's and the host's tables. Absolute numbers would be lower on bare metal.",
        "The positions of the steps are what we trust. In the last video, on bare metal, huge pages cut a 24 mebibyte chase from 151 to 59 nanoseconds.",
    ]),
    ("rules", [
        "So what does this mean for your code? Reserving memory is cheap, and touching it costs a fault per page.",
        "If you need memory ready before a time critical loop, touch it first, or map it with MAP_POPULATE.",
        "When you read RSS and VSZ, remember that VSZ is promises, RSS is what is resident, and shared pages count more than once.",
        "If a working set spans many megabytes in a random pattern, huge pages can halve the cost of every access. Measure before and after.",
    ]),
    ("recap", [
        "Let's recap. Every address a program uses is virtual, translated page by page, with 4 kibibyte pages on x86-64.",
        "The translation is a four level tree, starting at CR3: 48 address bits split into four 9-bit indexes and a 12-bit offset.",
        "The TLB caches translations. Its reach is small, and we saw the steps at 64 and 2048 pages.",
        "Page faults fill memory on demand: minor without disk, major with it. VSZ counts mappings, RSS counts what is resident.",
        "Next in this series: how Linux schedules threads onto these cores, arch 04.",
    ]),
]
