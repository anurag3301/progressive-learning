"""arch08: Calling conventions and the stack. All output is real (demo/run.sh on a small
VPS: Ubuntu 24.04, x86-64, gcc 13.3, clang 18.1 as AArch64 cross compiler, gdb 15;
captured in demo/out.txt). The AArch64 code was compiled and disassembled, not run.
Sources: System V x86-64 psABI, low-level-sys-info.tex (red zone: "The 128-byte area beyond
the location pointed to by RSP is considered to be reserved"; at function entry "the value
of (RSP + 8) is a multiple of 16"; RBP, RBX, r12-r15 "belong" to the calling function; al =
"number of vector registers used", an upper bound; aggregates over two eightbytes go in
memory, return address of the storage in RDI, given back in RAX). Microsoft Learn, x64
calling convention (RCX, RDX, R8, R9, shadow store for four register parameters).
AAPCS64 (register roles, SP mod 16 = 0, low 64 bits of v8-v15 callee-saved) was read only in
part, through a summary. From memory: the kernel builds with -mno-red-zone; Apple's arm64
ABI has a 128-byte red zone; Windows x64 has none; Ubuntu 24.04 packages are built with
frame pointers."""

SCENES = [
    ("intro", [
        "Last time in the architecture track, the loader connected our calls to functions in other files. Today we look at the call itself.",
        "When one function calls another, both sides must agree on where the arguments go, where the result comes back, and which registers survive.",
        "That agreement is the calling convention. No hardware enforces it. It is a contract between compilers.",
        "We will read it for two machines: System V on x86-64, which Linux uses, and AAPCS64, the one for 64 bit ARM.",
        "Then we step through a real call in GDB, one instruction at a time, walk the stack by hand, and break the contract twice to see what happens.",
        "Everything runs on a small VPS with Ubuntu 24.04. The ARM code is compiled here with clang and disassembled, but not executed.",
    ]),
    ("why", [
        "Why do we need a contract at all? Because the two sides are compiled separately.",
        "Your program calls printf. printf was compiled by somebody else, maybe years ago, maybe by another compiler.",
        "The compiler sees only the declaration. From that alone, it must emit a call that works.",
        "So the rules are written down in a document, the ABI, the application binary interface.",
        "It is also why Rust, Go or Python can call a C library: they follow the C convention at the border.",
        "Inside one file, the compiler may do what it likes. It can inline the call, or change the convention of a static function nobody else can see.",
    ]),
    ("args_regs", [
        "First question: where do arguments go? In registers, as long as there are enough.",
        "On x86-64 Linux, the first six integer or pointer arguments go in rdi, rsi, rdx, rcx, r8 and r9, in that order.",
        "On 64 bit ARM there are eight: x0 to x7. The low halves are called w0 to w7.",
        "Floating point arguments have their own registers: xmm0 to xmm7 on x86, and v0 to v7 on ARM.",
        "The result comes back in rax on x86, or in x0 on ARM. A double comes back in xmm0, or in d0.",
        "Everything that does not fit in registers goes on the stack.",
    ]),
    ("args_x86", [
        "Here is a caller that passes eight integers, the numbers 1 to 8, compiled with GCC at O2.",
        "Six of them are plain moves. 1 goes to edi, 2 to esi, and so on up to 6 in r9d.",
        "It writes edi, not rdi, because writing the 32 bit half clears the upper half, and the instruction is shorter.",
        "Arguments seven and eight are pushed, the last one first, so that seven ends up at the lower address.",
        "On the other side, sum8 adds the six registers, then reads rsp plus 8 and rsp plus 16.",
        "Why plus 8? Because at the top of the stack, at rsp itself, sits the return address.",
        "After the call, the caller removes its two arguments. Here with two pops into registers it does not need.",
    ]),
    ("args_arm", [
        "The same C file, compiled for 64 bit ARM.",
        "Eight arguments, eight registers: w0 to w7. Nothing goes on the stack.",
        "sum8 is only register arithmetic. It does not touch memory at all.",
        "Look at the two instructions around the call. The first one stores x29 and x30 on the stack. The last one loads them back.",
        "x29 is the frame pointer. x30 is the link register, and it is the big difference between the two machines.",
        "The branch target printed here is a placeholder. This is an object file, and the linker fills in the real one.",
    ]),
    ("link_register", [
        "On x86, the call instruction pushes the return address on the stack. ret pops it back.",
        "On ARM, the call is named b l, branch with link. It puts the return address in a register, x30, and does not touch memory.",
        "ret then simply jumps to x30.",
        "A leaf function, one that calls nobody, never has to save it. That is why sum8 had no stack code at all.",
        "But a function that makes a call of its own would overwrite x30. So it must save it first. That is what the store pair instruction in caller is for.",
        "So on both machines the return address of a nested call ends up in stack memory, and a buffer overflow can reach it.",
    ]),
    ("mixed", [
        "What if a function mixes integers and doubles? scale takes a long, then two doubles.",
        "The two kinds are counted separately. n is the first integer, so it goes in rdi. x is the first double, so it goes in xmm0, and y goes in xmm1.",
        "The code converts rdi to a double, multiplies, adds, and leaves the result in xmm0.",
        "ARM does the same with x0, d0 and d1, and fuses the multiply and the add into one instruction.",
        "This is useful in a debugger. If you want the third argument of a function, count only the arguments of the same kind.",
    ]),
    ("variadic", [
        "Variadic functions like printf need one extra rule on x86-64.",
        "printf cannot know from its own code how many vector registers the caller used. So the caller tells it, in al, the low byte of rax.",
        "Here ints passes no doubles, so it clears eax. doubles passes two of them, and it sets eax to 2.",
        "The specification says the number is only an upper bound, between 0 and 8.",
        "Now you know why there is so often an xor eax, eax right before a call to printf.",
        "Forget it in handwritten assembly, and printf may read a random count. That bug tends to work on your machine first.",
    ]),
    ("structs", [
        "What about structs? The size decides.",
        "A struct of two longs is 16 bytes. On x86 it comes back in two registers, rax and rdx.",
        "On ARM the same function is a single ret. a and b arrive in x0 and x1, and that is exactly where the result belongs.",
        "Our second struct is 32 bytes, too large for registers. So the caller reserves the space, and passes a hidden pointer to it.",
        "On x86, the hidden pointer takes rdi, the first argument slot, and it pushes a into rsi. The function also returns that pointer in rax.",
        "ARM uses a separate register for it, x8, so the ordinary arguments do not move.",
        "In C++ there is one more twist. A type with a non trivial copy constructor or destructor always goes through memory, whatever its size.",
    ]),
    ("saved", [
        "Second question: which registers survive a call?",
        "Some belong to the callee. It may overwrite them freely. These are the caller saved, or volatile, registers. All the argument registers are in this group.",
        "The others belong to the caller. A function that wants to use one must put the old value back. These are the callee saved registers.",
        "On x86-64 Linux those are rbx, rbp, and r12 to r15, plus the stack pointer itself. No vector register is preserved.",
        "On ARM they are x19 to x28, the frame pointer x29, and the low 64 bits of v8 to v15.",
        "So a compiler keeps a value that must live across a call in a callee saved register, and a short lived one in a volatile register.",
    ]),
    ("clobber", [
        "Let's break that promise. total calls a function through a pointer, and needs the value start after the call.",
        "GCC puts start in rbx, because rbx survives calls. It pushes the old rbx first, and pops it at the end. total keeps its own promise too.",
        "Now two functions in assembly, which both double their argument. Both use rbx as scratch space.",
        "good twice saves rbx and restores it. bad twice does not.",
        "The good one gives 1014, which is correct. The bad one gives 21.",
        "That is 7 plus 14: start was replaced by the 7 that bad twice left in rbx.",
        "No crash, no warning, just a wrong number, in a function that is itself correct. This is why ABI bugs are so hard to find.",
    ]),
    ("stack_frame", [
        "Now the stack. It grows down, towards lower addresses, and rsp points at the lowest used byte.",
        "Each active function call owns one part of it, its stack frame.",
        "The classic prologue is two instructions: push rbp, then move rsp to rbp. Now rbp marks the frame, and does not move while the function runs.",
        "Local variables sit below rbp. At rbp is the caller's saved rbp. At rbp plus 8 is the return address.",
        "Stack arguments, if there are any, start at rbp plus 16.",
        "The epilogue undoes it: restore rsp, pop rbp, and return.",
    ]),
    ("gdb_call", [
        "Let's watch it happen. This program calls add3 with 10, 20 and 30, compiled without optimisation.",
        "GDB stops on the call instruction. The arguments are already in place: rdi, rsi and rdx hold 10, 20 and 30.",
        "rsp ends in 3 c 0. A multiple of 16, and that is not an accident.",
        "Step one instruction. We are now in add3, and rsp has moved down by 8, to 3 b 8.",
        "The 8 bytes there are the return address: main plus 32, the instruction right after the call.",
        "So call is just a push and a jump.",
    ]),
    ("gdb_frame", [
        "Three more instructions. endbr64 is a marker for a hardware protection against hijacked jumps, and does nothing here. Then comes the prologue.",
        "Now rsp and rbp are equal, both ending in 3 b 0.",
        "The two words at rbp are the saved rbp of main, and above it the same return address as before.",
        "Next, step until the ret. rax holds 60, the result.",
        "The pop has moved rsp back to 3 b 8, and it points at the return address again. It must, or ret would jump to garbage.",
        "One more step. We are at main plus 32, and rsp is back at 3 c 0, exactly where it was before the call.",
    ]),
    ("walk", [
        "Those saved rbp values form a linked list. Each frame points to the frame of its caller.",
        "So we can write a backtrace in a few lines of C. The struct is what lies in memory at rbp: a pointer up, and a return address.",
        "main calls middle, middle calls inner, and inner calls walk. The program prints three frames, 16 bytes apart.",
        "Compare the return addresses with the symbol table. 4011b8 lies inside inner, 4011d3 inside middle, and 4011ee inside main.",
        "Profilers use exactly this trick, because it is fast. But it only works if everybody keeps the frame pointer.",
        "At O2, GCC normally omits it and uses rbp as a general register. Then debuggers rely on unwind tables in the binary instead.",
        "As far as I know, Ubuntu 24.04 builds its own packages with frame pointers again, for the sake of profiling.",
    ]),
    ("red_zone", [
        "Look at this leaf function. It stores two locals on the stack, but it never moves rsp.",
        "It writes to rsp minus 16 and rsp minus 8, below the stack pointer, in memory that looks unused.",
        "That is allowed. The ABI reserves the 128 bytes below rsp for the current function. This area is called the red zone.",
        "Signal handlers must respect it: when the kernel delivers a signal, it skips those 128 bytes before it builds the handler's frame.",
        "It saves two instructions in small functions. With the option mno red zone, the sub and the add come back.",
        "The Linux kernel is built with that option. A hardware interrupt on the same stack pushes its data right at rsp, and would overwrite the red zone.",
        "Not every ABI has one. Windows on x64 does not, and neither does the standard ARM document, as far as I know, although Apple adds one.",
    ]),
    ("align", [
        "One rule left, and it is the one people trip over: alignment.",
        "At every call instruction, rsp must be a multiple of 16. call pushes 8 bytes, so a function always starts at a multiple of 16, plus 8.",
        "The compiler relies on that to place 16 byte variables without checking.",
        "Our assembly calls the same function twice. The first time it adjusts rsp by 8 before the call. The second time it forgets.",
        "The first call works, and the address of the variable ends in 0. The second one is a segmentation fault.",
        "GDB shows the instruction: movaps, an aligned vector store, to rsp minus hex 18. That address ends in 8, not in 0.",
        "So if a program crashes on a movaps, with a pointer that looks perfectly valid, check the stack alignment first.",
        "On ARM the rule is stricter: the hardware can check the stack pointer on every access through it, and Linux programs run with that check on.",
    ]),
    ("windows", [
        "A last comparison, because one processor can have more than one convention.",
        "64 bit Windows runs on the same x86-64 chips, but it passes only four arguments in registers: rcx, rdx, r8 and r9.",
        "There, the caller also reserves stack space for those four, called the shadow store, so that the callee can save them.",
        "And rdi and rsi, volatile on Linux, are callee saved on Windows.",
        "So an assembly function written for Linux reads the wrong registers on Windows. The instruction set is the same. The contract is not.",
        "System calls are another small variation. On Linux, the fourth argument moves from rcx to r10, because the syscall instruction overwrites rcx.",
    ]),
    ("recap", [
        "To recap. A calling convention is a contract, and nothing but the two sides enforces it.",
        "Arguments go in registers first: six integers on x86-64 Linux, eight on ARM. Results come back in rax, or in x0.",
        "Callee saved registers must be restored. Break that, and an innocent function computes a wrong result.",
        "x86 pushes the return address. ARM keeps it in x30, and functions that make calls save it.",
        "The saved frame pointers form a list you can walk. Leaf functions may use the red zone, and rsp is a multiple of 16 at every call.",
        "Next in the architecture track: SIMD basics. One instruction that works on several values at once, and why the compiler sometimes refuses to use it.",
        "The code, the GDB script and all the output are on the course page. Thanks for watching.",
    ]),
]
