<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```c file.c       a file from demo/ (must match it exactly)
  ```sh             commands to type (run them in demo/)
  ```output         what they printed (real, from demo/out.txt, a small VPS)
-->

## What you need

**gcc** and **strace** on Linux. These outputs are from a small VPS: Ubuntu 24.04, kernel 6.8, glibc 2.39, 2 vCPUs. `demo/run.sh` runs every command on this page and deletes the binaries and data files at the end.

- No extra library is needed for `shm_open` with this glibc (older ones needed `-lrt`).

```sh
uname -r && gcc --version | head -1 && ldd --version | head -1 && nproc
```

```output
$ uname -r && gcc --version | head -1 && ldd --version | head -1 && nproc
6.8.0-31-generic
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
ldd (Ubuntu GLIBC 2.39-0ubuntu8.12) 2.39
2
```

---

## Four kinds of mapping

File or anonymous, shared or private; each one is looked up in `/proc/self/maps`.

```c kinds.c
// kinds.c: the four kinds of mapping, and how /proc/self/maps shows each one.
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static void show(const char *what, void *p) {
    char line[512];
    FILE *f = fopen("/proc/self/maps", "r");
    unsigned long lo, hi;
    while (fgets(line, sizeof line, f))
        if (sscanf(line, "%lx-%lx", &lo, &hi) == 2 && (unsigned long)p >= lo && (unsigned long)p < hi)
            printf("%-15s %s", what, line);
    fclose(f);
}

int main(void) {
    long pg = sysconf(_SC_PAGE_SIZE);
    int fd = open("data.txt", O_RDWR | O_CREAT | O_TRUNC, 0644);
    write(fd, "hello, mmap\n", 12);

    void *fs = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    void *fp = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_PRIVATE, fd, 0);
    void *as = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    void *ap = mmap(NULL, pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    close(fd);                       // the mappings stay valid after close

    printf("page size: %ld bytes\n", pg);
    show("file shared", fs);
    show("file private", fp);
    show("anon shared", as);
    show("anon private", ap);
    printf("anon private starts as zeros: %d %d\n", ((char *)ap)[0], ((char *)ap)[pg - 1]);
    printf("file shared reads the file: %.11s\n", (char *)fs);
    return 0;
}
```

---

## Four kinds of mapping: the output

- The 4th permission letter: `s` shared, `p` private.
- Shared anonymous memory shows up as `/dev/zero (deleted)`: a hidden tmpfs file.
- Private anonymous memory has no file (device `00:00`, inode 0) and starts as zeros.

```sh
gcc -O2 -Wall -Wno-unused-result kinds.c -o kinds && ./kinds | sed "s|$PWD|.|"
```

```output
$ gcc -O2 -Wall -Wno-unused-result kinds.c -o kinds && ./kinds | sed "s|$PWD|.|"
page size: 4096 bytes
file shared     720112801000-720112802000 rw-s 00000000 08:01 681589                     ./data.txt
file private    720112800000-720112801000 rw-p 00000000 08:01 681589                     ./data.txt
anon shared     7201127ff000-720112800000 rw-s 00000000 00:01 16375                      /dev/zero (deleted)
anon private    7201127fe000-7201127ff000 rw-p 00000000 00:00 0 
anon private starts as zeros: 0 0
file shared reads the file: hello, mmap
```

---

## Writing a file through memory

One file, mapped private and shared.

```c sharedfile.c
// sharedfile.c: MAP_SHARED writes reach the file; MAP_PRIVATE writes do not (copy-on-write).
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static void file_says(const char *when) {
    char buf[64] = {0};
    int fd = open("data.txt", O_RDONLY);
    read(fd, buf, sizeof buf - 1);
    close(fd);
    printf("%-28s file: %s", when, buf);
}

int main(void) {
    int fd = open("data.txt", O_RDWR | O_CREAT | O_TRUNC, 0644);
    write(fd, "hello, page cache\n", 18);
    char *priv = mmap(NULL, 18, PROT_READ | PROT_WRITE, MAP_PRIVATE, fd, 0);
    char *shr = mmap(NULL, 18, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    file_says("start:");

    memcpy(priv, "PRIVATE", 7);          // the first write copies the page for us alone
    file_says("after write via MAP_PRIVATE:");
    printf("%-28s map:  %.18s", "", priv);

    memcpy(shr, "HELLO", 5);             // a store into the page cache page itself
    file_says("after write via MAP_SHARED:");

    pwrite(fd, "PAGE", 4, 7);            // write() goes to the same page cache page
    printf("%-28s map:  %.18s", "after pwrite() to the file:", shr);

    msync(shr, 18, MS_SYNC);             // only needed to force the data to the disk now
    munmap(priv, 18);
    munmap(shr, 18);
    close(fd);
    return 0;
}
```

---

## Writing a file through memory: the output

- The write through `MAP_PRIVATE` never reaches the file (copy-on-write).
- The write through `MAP_SHARED` is in the file, with no `write()` call.
- `pwrite()` to the file shows up in the shared mapping at once: one page cache page.

```sh
gcc -O2 -Wall -Wno-unused-result sharedfile.c -o sharedfile && ./sharedfile && cat data.txt
```

```output
$ gcc -O2 -Wall -Wno-unused-result sharedfile.c -o sharedfile && ./sharedfile && cat data.txt
start:                       file: hello, page cache
after write via MAP_PRIVATE: file: hello, page cache
                             map:  PRIVATEpage cache
after write via MAP_SHARED:  file: HELLO, page cache
after pwrite() to the file:  map:  HELLO, PAGE cache
HELLO, PAGE cache
```

---

## SIGBUS past the end of a file

Two pages mapped over a 100-byte file.

- The rest of page 0 reads as zeros; page 1 has no file behind it, so touching it raises SIGBUS.

```c sigbus.c
// sigbus.c: map two pages of a 100-byte file. The rest of page 0 reads as zeros;
// touching page 1, which has no file behind it, raises SIGBUS.
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static void on_bus(int sig) {
    (void)sig;
    const char m[] = "SIGBUS: page 1 lies beyond the end of the file\n";
    write(1, m, sizeof m - 1);
    _exit(1);
}

int main(void) {
    long pg = sysconf(_SC_PAGE_SIZE);
    int fd = open("small.bin", O_RDWR | O_CREAT | O_TRUNC, 0644);
    char hundred[100];
    memset(hundred, 'x', sizeof hundred);
    write(fd, hundred, sizeof hundred);

    char *p = mmap(NULL, 2 * pg, PROT_READ, MAP_SHARED, fd, 0);  // mmap itself succeeds
    printf("mmap of %ld bytes over a 100-byte file: %s\n", 2 * pg, p == MAP_FAILED ? "failed" : "ok");
    printf("p[99] = '%c', p[100] = %d, p[%ld] = %d\n", p[99], p[100], pg - 1, p[pg - 1]);
    fflush(stdout);
    signal(SIGBUS, on_bus);
    printf("p[%ld] = %d\n", pg, p[pg]);                          // never printed
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result sigbus.c -o sigbus && ./sigbus; echo "exit status $?"
```

```output
$ gcc -O2 -Wall -Wno-unused-result sigbus.c -o sigbus && ./sigbus; echo "exit status $?"
mmap of 8192 bytes over a 100-byte file: ok
p[99] = 'x', p[100] = 0, p[4095] = 0
SIGBUS: page 1 lies beyond the end of the file
exit status 1
```

---

## A counter in POSIX shared memory

`init`, `add MODE N`, `show`, `reset`, `unlink`.

```c counter.c
// counter.c: a counter in POSIX shared memory, shared by separate processes.
//   ./counter init               create /pl_counter (shm_open + ftruncate)
//   ./counter add MODE N         add 1, N times; MODE = plain | atomic | mutex
//   ./counter show               print the counter
//   ./counter unlink             remove the name (shm_unlink)
#include <fcntl.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

#define NAME "/pl_counter"

struct shared {
    atomic_long n;
    pthread_mutex_t lock;            // must be PTHREAD_PROCESS_SHARED
};

static struct shared *attach(int flags) {
    int fd = shm_open(NAME, flags, 0600);
    if (fd < 0) { perror("shm_open"); exit(1); }
    if (flags & O_CREAT)
        ftruncate(fd, sizeof(struct shared));      // a new object has size 0
    struct shared *s = mmap(NULL, sizeof *s, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (s == MAP_FAILED) { perror("mmap"); exit(1); }
    close(fd);
    return s;
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    if (!strcmp(argv[1], "init")) {
        struct shared *s = attach(O_CREAT | O_RDWR);
        pthread_mutexattr_t a;
        pthread_mutexattr_init(&a);
        pthread_mutexattr_setpshared(&a, PTHREAD_PROCESS_SHARED);
        pthread_mutex_init(&s->lock, &a);
        printf("created %s, %zu bytes\n", NAME, sizeof *s);
    } else if (!strcmp(argv[1], "add") && argc == 4) {
        struct shared *s = attach(O_RDWR);
        long n = atol(argv[3]);
        struct timespec t0, t1;
        clock_gettime(CLOCK_MONOTONIC, &t0);
        for (long i = 0; i < n; i++) {
            if (!strcmp(argv[2], "plain")) {           // load, add, store: not atomic
                long v = atomic_load_explicit(&s->n, memory_order_relaxed);
                atomic_store_explicit(&s->n, v + 1, memory_order_relaxed);
            } else if (!strcmp(argv[2], "atomic")) {   // one lock add instruction
                atomic_fetch_add_explicit(&s->n, 1, memory_order_relaxed);
            } else {                                   // a futex-based lock
                pthread_mutex_lock(&s->lock);
                s->n = s->n + 1;
                pthread_mutex_unlock(&s->lock);
            }
        }
        clock_gettime(CLOCK_MONOTONIC, &t1);
        printf("pid %d: %s x %ld in %.0f ms\n", getpid(), argv[2], n,
               (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6);
    } else if (!strcmp(argv[1], "show")) {
        printf("counter = %ld\n", atomic_load(&attach(O_RDWR)->n));
    } else if (!strcmp(argv[1], "reset")) {
        atomic_store(&attach(O_RDWR)->n, 0);
    } else if (!strcmp(argv[1], "unlink")) {
        shm_unlink(NAME);
    }
    return 0;
}
```

---

## The object in /dev/shm

- `shm_open` is an `openat` in `/dev/shm`; glibc adds `O_NOFOLLOW|O_CLOEXEC`.
- 48 bytes: an 8-byte counter and a 40-byte mutex.

```sh
gcc -O2 -Wall -Wno-unused-result counter.c -o counter && ./counter init && ls -l /dev/shm/pl_counter
strace -e trace=openat,ftruncate,mmap ./counter show 2>&1 | grep -E 'shm|MAP_SHARED|counter ='
```

```output
$ gcc -O2 -Wall -Wno-unused-result counter.c -o counter && ./counter init && ls -l /dev/shm/pl_counter
created /pl_counter, 48 bytes
-rw------- 1 anurag anurag 48 Dec 20 04:20 /dev/shm/pl_counter
$ strace -e trace=openat,ftruncate,mmap ./counter show 2>&1 | grep -E 'shm|MAP_SHARED|counter ='
openat(AT_FDCWD, "/dev/shm/pl_counter", O_RDWR|O_NOFOLLOW|O_CLOEXEC) = 3
mmap(NULL, 48, PROT_READ|PROT_WRITE, MAP_SHARED, 3, 0) = 0x76c67ae2e000
counter = 0
```

---

## Two processes, no lock

`plain` mode does a load and a store, as two steps.

- Updates are lost only when both processes run at once. The exact count changes every run.

```sh
./counter add plain 1000000 & ./counter add plain 1000000 & wait; ./counter show
./counter reset; ./counter add plain 1000000; ./counter show
```

```output
$ ./counter add plain 1000000 & ./counter add plain 1000000 & wait; ./counter show
pid 816477: plain x 1000000 in 8 ms
pid 816478: plain x 1000000 in 8 ms
counter = 1134137
$ ./counter reset; ./counter add plain 1000000; ./counter show
pid 816492: plain x 1000000 in 5 ms
counter = 1000000
```

---

## Atomic add and a process-shared mutex

- Both give exactly 2,000,000. Timings measured on a small VPS (2 vCPUs); expect different numbers.
- The atomic version compiles to `lock addq` on x86-64; the mutex must be created with `PTHREAD_PROCESS_SHARED`.

```sh
./counter reset; ./counter add atomic 1000000 & ./counter add atomic 1000000 & wait; ./counter show
./counter reset; ./counter add mutex 1000000 & ./counter add mutex 1000000 & wait; ./counter show
```

```output
$ ./counter reset; ./counter add atomic 1000000 & ./counter add atomic 1000000 & wait; ./counter show
pid 816483: atomic x 1000000 in 65 ms
pid 816482: atomic x 1000000 in 68 ms
counter = 2000000
$ ./counter reset; ./counter add mutex 1000000 & ./counter add mutex 1000000 & wait; ./counter show
pid 816488: mutex x 1000000 in 218 ms
pid 816487: mutex x 1000000 in 222 ms
counter = 2000000
```

---

## Removing the name

Without `shm_unlink` the object stays in RAM until reboot.

```sh
./counter unlink; ls /dev/shm/pl_counter
```

```output
$ ./counter unlink; ls /dev/shm/pl_counter
ls: cannot access '/dev/shm/pl_counter': No such file or directory
```

---

## malloc uses mmap for big blocks

64 KiB comes from the heap (`brk`), 1 MiB gets its own mapping.

- 1052672 = 1 MiB + one page. `free` of the big block is an immediate `munmap`. Default threshold: 128 KiB (`mallopt(3)`).

```c bigalloc.c
// bigalloc.c: glibc malloc serves big requests (>= 128 KiB by default) with mmap.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    write(2, "--- main starts\n", 16);   // a marker in strace's output (stderr)
    char *small = malloc(64 * 1024);     // from the heap (brk)
    char *big = malloc(1024 * 1024);     // its own mmap
    memset(small, 1, 64 * 1024);
    memset(big, 1, 1024 * 1024);
    fprintf(stderr, "small = %p, big = %p\n", (void *)small, (void *)big);
    free(big);                           // munmap: back to the kernel at once
    free(small);                         // stays in the heap for reuse
    write(2, "--- main ends\n", 14);
    return 0;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result bigalloc.c -o bigalloc && strace -e trace=brk,mmap,munmap ./bigalloc 2>&1 | sed -n '/main starts/,/main ends/p'
```

```output
$ gcc -O2 -Wall -Wno-unused-result bigalloc.c -o bigalloc && strace -e trace=brk,mmap,munmap ./bigalloc 2>&1 | sed -n '/main starts/,/main ends/p'
--- main starts
brk(NULL)                               = 0x5ccffbe8b000
brk(0x5ccffbeac000)                     = 0x5ccffbeac000
mmap(NULL, 1052672, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0) = 0x7d0892644000
small = 0x5ccffbe8b2a0, big = 0x7d0892644010
munmap(0x7d0892644000, 1052672)         = 0
--- main ends
```

---

## Cheat sheet

- `mmap(NULL, len, prot, flags, fd, off)`; check for `MAP_FAILED`, not `NULL`.
- `off` must be a multiple of the page size (`sysconf(_SC_PAGE_SIZE)`).
- **MAP_SHARED**: stores reach the one copy (and the file). **MAP_PRIVATE**: copy-on-write.
- `MAP_ANONYMOUS` with `fd = -1`: zero-filled memory; shared + anonymous survives `fork`.
- The fd can be closed right after `mmap`; `munmap` or exit removes the mapping.
- `msync(MS_SYNC)` is for durability; other processes see stores at once.
- Touching a page past the end of the file: **SIGBUS**.
- `shm_open` + `ftruncate` + `mmap(MAP_SHARED)`; `shm_unlink` when done.
- Shared memory has no synchronisation: atomics, or a `PTHREAD_PROCESS_SHARED` mutex.

Next: **linux08_unix_sockets**, Unix domain sockets and passing fds.
