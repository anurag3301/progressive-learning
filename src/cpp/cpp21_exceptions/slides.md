## What you need

A Linux shell with g++ (these outputs are from **g++ 13.3** on Ubuntu 24.04, x86-64) and binutils (`objdump`, `readelf`).

Put every file from the next slides in one folder.

```sh
g++ --version | head -1
```

```output
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

---

## A throw cleans every room on the way

Each `Room` prints when it's entered and when it's cleaned.

```cpp unwind.cpp
// cpp21: a throw walks back up the stack and cleans every room on the way.
#include <iostream>
#include <stdexcept>

struct Room {
    const char* name;
    Room(const char* n) : name(n) { std::cout << "enter " << name << '\n'; }
    ~Room() { std::cout << "clean " << name << '\n'; }
};

void read_file() {
    Room r("read_file");
    throw std::runtime_error("disk is gone");
    std::cout << "never printed\n";
}

void load_song() {
    Room r("load_song");
    read_file();
    std::cout << "never printed\n";
}

int main() {
    try {
        load_song();
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';
    }
    std::cout << "still running\n";
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra unwind.cpp -o unwind
./unwind
```

```output
enter load_song
enter read_file
clean read_file
clean load_song
caught: disk is gone
still running
```

- the lines after the throw never run
- `read_file` is cleaned first, then `load_song`: the walk goes from the inside out
- `load_song` has no error handling at all, and it's still cleaned
- this walk is called **stack unwinding**

---

## Nobody catches

```cpp uncaught.cpp
// cpp21: nobody catches. The search finds no handler, so nothing is cleaned.
#include <iostream>
#include <stdexcept>

struct Room {
    const char* name;
    Room(const char* n) : name(n) { std::cout << "enter " << name << std::endl; }
    ~Room() { std::cout << "clean " << name << std::endl; }
};

void load_song() {
    Room r("load_song");
    throw std::runtime_error("disk is gone");
}

int main() {
    load_song();
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra uncaught.cpp -o uncaught
./uncaught; echo "exit status $?"
```

```output
enter load_song
terminate called after throwing an instance of 'std::runtime_error'
  what():  disk is gone
Aborted (core dumped)
exit status 134
```

- there's **no** `clean load_song` line
- g++ follows the Itanium C++ ABI: first search for a handler, then clean. No handler found means `std::terminate`, and the cleaning never starts
- the C++ standard leaves it to the implementation whether the stack is unwound in this case, so don't rely on it
- 134 is 128 + 6: killed by SIGABRT

---

## The normal path, compiled as usual

```cpp tables.cpp
// cpp21: one function with something to clean up. Compiled, never run.
void open_door();
void close_door();
void work();          // may throw

struct Door {
    Door() { open_door(); }
    ~Door() { close_door(); }
};

void visit() {
    Door d;
    work();
}
```

```sh
g++ -std=c++20 -O2 -c tables.cpp -o with.o
objdump -dr --no-show-raw-insn with.o
```

```output

with.o:     file format elf64-x86-64


Disassembly of section .text:

0000000000000000 <_Z5visitv>:
   0:	endbr64
   4:	push   %rbx
   5:	call   a <_Z5visitv+0xa>
			6: R_X86_64_PLT32	_Z9open_doorv-0x4
   a:	call   f <_Z5visitv+0xf>
			b: R_X86_64_PLT32	_Z4workv-0x4
   f:	call   14 <_Z5visitv+0x14>
			10: R_X86_64_PLT32	_Z10close_doorv-0x4
  14:	pop    %rbx
  15:	ret
  16:	endbr64
  1a:	mov    %rax,%rbx
  1d:	jmp    22 <_Z5visitv+0x22>
			1e: R_X86_64_PC32	.text.unlikely-0x4

Disassembly of section .text.unlikely:

0000000000000000 <_Z5visitv.cold>:
   0:	call   5 <_Z5visitv.cold+0x5>
			1: R_X86_64_PLT32	_Z10close_doorv-0x4
   5:	mov    %rbx,%rdi
   8:	call   d <_Z5visitv.cold+0xd>
			9: R_X86_64_PLT32	_Unwind_Resume-0x4
```

- offsets 5, a and f are the normal path: `open_door`, `work`, `close_door`, with no check in between
- offset 16 is only reached by a throw. It jumps to `visit.cold`
- `visit.cold` closes the door, then calls `_Unwind_Resume`: keep going up

---

## The same function without exceptions

```sh
g++ -std=c++20 -O2 -fno-exceptions -c tables.cpp -o without.o
objdump -dr --no-show-raw-insn without.o
```

```output

without.o:     file format elf64-x86-64


Disassembly of section .text:

0000000000000000 <_Z5visitv>:
   0:	endbr64
   4:	sub    $0x8,%rsp
   8:	call   d <_Z5visitv+0xd>
			9: R_X86_64_PLT32	_Z9open_doorv-0x4
   d:	call   12 <_Z5visitv+0x12>
			e: R_X86_64_PLT32	_Z4workv-0x4
  12:	add    $0x8,%rsp
  16:	jmp    1b <_Z5visitv+0x1b>
			17: R_X86_64_PLT32	_Z10close_doorv-0x4
```

- the same three calls (the last one became a jump)
- so the normal path does no extra work for exceptions here. What you do pay is file size: the cold code and the tables

---

## Where the tables live

```sh
readelf -SW with.o | grep -E "except_table|eh_frame|text"
```

```output
  [ 2] .text             PROGBITS        0000000000000000 000050 000022 00  AX  0   0 16
  [ 3] .rela.text        RELA            0000000000000000 000300 000060 18   I 16   2  8
  [ 6] .text.unlikely    PROGBITS        0000000000000000 000072 00000d 00  AX  0   0  1
  [ 7] .rela.text.unlikely RELA            0000000000000000 000360 000030 18   I 16   6  8
  [ 8] .gcc_except_table PROGBITS        0000000000000000 00007f 000014 00   A  0   0  1
  [14] .eh_frame         PROGBITS        0000000000000000 0000f0 000060 00   A  0   0  8
  [15] .rela.eh_frame    RELA            0000000000000000 0003a8 000078 18   I 16  14  8
```

- `.eh_frame`: how to get from one function back to its caller
- `.gcc_except_table`: which cleaning code or catch belongs to which call
- `.text.unlikely`: the cold code

---

## Reading the map

```sh
readelf --debug-dump=frames-interp with.o
```

```output
Contents of the .eh_frame section:


00000000 000000000000001c 00000000 CIE "zPLR" cf=1 df=-8 ra=16
   LOC           CFA      ra    
0000000000000000 rsp+8    c-8   

00000020 000000000000001c 00000024 FDE cie=00000000 pc=0000000000000000..0000000000000022
   LOC           CFA      rbx   ra    
0000000000000000 rsp+8    u     c-8   
0000000000000005 rsp+16   c-16  c-8   
0000000000000015 rsp+8    c-16  c-8   
0000000000000016 rsp+16   c-16  c-8   

00000040 000000000000001c 00000044 FDE cie=00000000 pc=0000000000000000..000000000000000d
   LOC           CFA      rbx   ra    
0000000000000000 rsp+16   c-16  c-8   
```

- `LOC` is a place in the function, and each row counts until the next one
- the call to `work` returns to offset f, so the row at 5 is the one that counts
- `CFA` is where the caller's part of the stack begins: here `rsp+16`
- `ra` is the return address: 8 bytes below that point (`c-8`)
- `readelf --debug-dump=frames with.o` shows the same table in its raw form

---

## What it costs: the program

```cpp cost.cpp
// cpp21: what does an error cost, as a return value and as an exception?
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <vector>

struct Oops { int code; };
volatile int sink;

[[gnu::noipa]] int by_code(int depth, bool fail) {      // -1 means "failed"
    if (depth == 0) return fail ? -1 : 1;
    int r = by_code(depth - 1, fail);
    if (r < 0) return r;
    return r + 1;
}

[[gnu::noipa]] int by_throw(int depth, bool fail) {
    if (depth == 0) {
        if (fail) throw Oops{1};
        return 1;
    }
    return by_throw(depth - 1, fail) + 1;
}

template <class F>
double ns_per_call(int calls, F f) {                    // median of 9 rounds
    std::vector<double> t;
    for (int round = 0; round < 9; ++round) {
        auto a = std::chrono::steady_clock::now();
        for (int i = 0; i < calls; ++i) f();
        auto b = std::chrono::steady_clock::now();
        t.push_back(std::chrono::duration<double, std::nano>(b - a).count() / calls);
    }
    std::sort(t.begin(), t.end());
    return t[t.size() / 2];
}

int main() {
    for (int depth : {1, 10}) {
        auto code = [&](bool fail) { sink = by_code(depth, fail); };
        auto thrw = [&](bool fail) {
            try { sink = by_throw(depth, fail); } catch (const Oops& e) { sink = e.code; }
        };
        std::printf("%2d calls deep, all fine:  return code %7.1f ns   exception %7.1f ns\n", depth,
                    ns_per_call(1000000, [&] { code(false); }), ns_per_call(1000000, [&] { thrw(false); }));
        std::printf("%2d calls deep, it fails:  return code %7.1f ns   exception %7.1f ns\n", depth,
                    ns_per_call(1000000, [&] { code(true); }), ns_per_call(50000, [&] { thrw(true); }));
    }
}
```

---

## What it costs: the numbers

```sh
g++ -std=c++20 -O2 cost.cpp -o cost
./cost
```

```output
 1 calls deep, all fine:  return code     5.1 ns   exception     4.3 ns
 1 calls deep, it fails:  return code     3.8 ns   exception  2283.8 ns
10 calls deep, all fine:  return code    19.9 ns   exception    18.8 ns
10 calls deep, it fails:  return code    21.1 ns   exception  5534.5 ns
```

Measured on a small VPS (Xeon E5-2680 v4). Your numbers will differ, but the trend should be the same.

- when all is fine, both ways cost about the same
- when it fails, the throw takes **microseconds**, and more of them when it's deeper
- a return code costs the same, whether it fails or not

---

## An error in the middle

```cpp playlist.cpp
// cpp21: an error in the middle. What does the playlist look like afterwards?
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Songs = std::vector<std::string>;

std::string load(const std::string& name) {
    if (name == "broken") throw std::runtime_error("can't read broken");
    return name;
}

struct Playlist {
    Songs songs{"old one", "old two"};

    void replace_risky(const Songs& names) {
        songs.clear();
        for (const auto& n : names) songs.push_back(load(n));
    }

    void replace_safe(const Songs& names) {
        Songs fresh;
        for (const auto& n : names) fresh.push_back(load(n));
        songs.swap(fresh);
    }
};

void show(const char* label, const Playlist& p) {
    std::cout << label << ':';
    for (const auto& s : p.songs) std::cout << " [" << s << ']';
    std::cout << '\n';
}

int main() {
    const Songs names{"new one", "broken", "new three"};
    Playlist a, b;
    show("before", a);
    try { a.replace_risky(names); } catch (const std::exception& e) { std::cout << e.what() << '\n'; }
    show("risky ", a);
    try { b.replace_safe(names); } catch (const std::exception& e) { std::cout << e.what() << '\n'; }
    show("safe  ", b);
}
```

```sh
g++ -std=c++20 -O2 -Wall -Wextra playlist.cpp -o playlist
./playlist
```

```output
before: [old one] [old two]
can't read broken
risky : [new one]
can't read broken
safe  : [old one] [old two]
```

- `replace_risky` leaves a list that is neither old nor new. Nothing leaks: that's called the **basic guarantee**
- `replace_safe` works on `fresh` and swaps at the end. It works fully or changes nothing: the **strong guarantee**
- swapping two vectors only exchanges pointers here, and doesn't throw

---

## Cheat sheet

- `throw` walks up the calls and runs the destructors on the way
- first the search for a `catch`, then the cleaning
- no `catch` anywhere: `std::terminate`, and with g++ nothing is cleaned
- the way out is in `.eh_frame` and `.gcc_except_table`, written by the compiler
- the normal path does no extra work, a throw takes microseconds
- throw for rare errors, return a value for the ones you expect
- risky work on the side first, then swap
- put everything that needs cleaning in an object with a destructor

Next: **cpp22_error_codes_expected**, errors without exceptions
