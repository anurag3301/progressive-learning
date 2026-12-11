## What you need

A Linux shell with `gcc` and `strace`. These outputs are from **gcc 13.3** and **strace 6.8** on Ubuntu 24.04 under WSL 2:

```sh
uname -r
gcc --version | head -1
```

```output
6.18.33.2-microsoft-standard-WSL2
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Put the `.c` files from the next slides in one folder. Two programs are run with stdin from `/dev/null` and output through `| cat`, so fds 0 to 2 look the same everywhere.

---

## The lowest free slot

```c fdtable.c
// fdtable.c: an fd is the lowest free index in this process's fd table.
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void) {
    int a = open("a.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int b = open("b.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    printf("a.txt -> fd %d, b.txt -> fd %d\n", a, b);
    close(a);
    int c = open("c.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    printf("closed %d, c.txt -> fd %d (the lowest free slot)\n", a, c);
    fflush(stdout);
    char cmd[160];
    snprintf(cmd, sizeof cmd, "ls -l /proc/%d/fd | awk 'NR>1{print $9,$10,$11}' | sed 's|/.*/demo/|./|'", (int)getpid());
    return system(cmd);
}
```

```sh
gcc -O2 -Wall -Wno-unused-result fdtable.c -o fdtable && ./fdtable </dev/null 2>&1 | cat
```

```output
a.txt -> fd 3, b.txt -> fd 4
closed 3, c.txt -> fd 3 (the lowest free slot)
0 -> /dev/null
1 -> pipe:[32355]
2 -> pipe:[32355]
3 -> /tmp/sl_linux02_file_descriptors/c.txt
4 -> /tmp/sl_linux02_file_descriptors/b.txt
7 -> /dev/ptmx
```

- `a.txt` and `b.txt` get 3 and 4; after `close(3)`, `c.txt` gets **3 again**
- `/proc/<pid>/fd` shows each slot as a link to what it refers to: a device, a pipe, a file
- `7 -> /dev/ptmx` was inherited from the WSL launcher; on a normal Linux box it is not there

---

## Who shares a file offset?

```c offsets.c
// offsets.c: two fds sharing one file offset (dup, fork) vs two fds with their
// own offsets (two opens), and O_APPEND.
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void show(const char* path) {
    char buf[64] = {0};
    int fd = open(path, O_RDONLY);
    ssize_t n = read(fd, buf, sizeof buf - 1);
    close(fd);
    printf("  %s contains \"%.*s\"\n", path, (int)n, buf);
}

static long pos(int fd) { return (long)lseek(fd, 0, SEEK_CUR); }

int main(void) {
    // 1. open twice: two open file descriptions, two offsets
    int a = open("two.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int b = open("two.txt", O_WRONLY);
    write(a, "AAAA", 4);
    write(b, "BB", 2);
    printf("open twice: fd %d at offset %ld, fd %d at offset %ld\n", a, pos(a), b, pos(b));
    show("two.txt");

    // 2. dup: one open file description, one shared offset
    int c = open("dup.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int d = dup(c);
    write(c, "AAAA", 4);
    write(d, "BB", 2);
    printf("dup:        fd %d at offset %ld, fd %d at offset %ld\n", c, pos(c), d, pos(d));
    show("dup.txt");

    // 3. fork: the child's fd table points at the same descriptions
    int e = open("fork.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fork() == 0) {
        write(e, "child ", 6);
        _exit(0);
    }
    wait(NULL);
    write(e, "parent", 6);
    printf("fork:       parent's fd %d is at offset %ld after the child wrote\n", e, pos(e));
    show("fork.txt");

    // 4. O_APPEND: separate descriptions, but every write goes to the end
    int f = open("log.txt", O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0644);
    int g = open("log.txt", O_WRONLY | O_APPEND);
    write(f, "AAAA", 4);
    write(g, "BB", 2);
    printf("O_APPEND:   fd %d at offset %ld, fd %d at offset %ld\n", f, pos(f), g, pos(g));
    show("log.txt");

    // what the kernel reports for one fd
    char path[64], info[256] = {0};
    snprintf(path, sizeof path, "/proc/self/fdinfo/%d", d);
    int fi = open(path, O_RDONLY);
    ssize_t n = read(fi, info, sizeof info - 1);
    printf("/proc/self/fdinfo/%d:\n%.*s", d, (int)n, info);
    return 0;
}
```

---

## Run it

```sh
gcc -O2 -Wall -Wno-unused-result offsets.c -o offsets && ./offsets
```

```output
open twice: fd 3 at offset 4, fd 4 at offset 2
  two.txt contains "BBAA"
dup:        fd 5 at offset 6, fd 6 at offset 6
  dup.txt contains "AAAABB"
fork:       parent's fd 8 is at offset 12 after the child wrote
  fork.txt contains "child parent"
O_APPEND:   fd 9 at offset 4, fd 10 at offset 6
  log.txt contains "AAAABB"
/proc/self/fdinfo/6:
pos:	6
flags:	0100001
mnt_id:	82
ino:	18124
```

- **two opens**: two open file descriptions, two offsets; `BB` overwrote the start of `AAAA`
- **dup**: one description, one offset (6 for both), so the writes follow each other
- **fork**: the child's write moved the **parent's** offset to 12
- **O_APPEND**: separate offsets, but every write goes to the end first, so nothing is lost
- `fdinfo` shows the shared `pos` and the flags in octal: `01` is `O_WRONLY`, `0100000` is `O_LARGEFILE`

---

## Shell redirection, seen from the kernel

```sh
strace -f -e trace=openat,fcntl,dup2,close,write sh -c 'echo hi > out.txt' 2>&1 | tail -n +5
```

```output
openat(AT_FDCWD, "out.txt", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 3
fcntl(1, F_DUPFD, 10)                   = 10
close(1)                                = 0
fcntl(10, F_SETFD, FD_CLOEXEC)          = 0
dup2(3, 1)                              = 1
close(3)                                = 0
write(1, "hi\n", 3)                     = 3
dup2(10, 1)                             = 1
close(10)                               = 0
+++ exited with 0 +++
```

(`tail -n +5` drops the dynamic loader's first four lines.)

- the shell opens the file (fd 3), saves stdout as fd 10 (close-on-exec), then `dup2(3, 1)`
- `echo` just writes to fd 1, which is now the file; it never knew
- `dup2(10, 1)` puts the old stdout back

---

## Close-on-exec belongs to the slot

```c cloexec.c
// cloexec.c: which fds survive execve? Only those without close-on-exec.
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>

int main(void) {
    int keep = open("keep.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int gone = open("gone.txt", O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644);
    int d = dup(gone);                       // dup() clears close-on-exec on the copy
    printf("keep=%d  gone=%d (O_CLOEXEC)  dup(gone)=%d\n", keep, gone, d);
    printf("FD_CLOEXEC: keep=%d gone=%d dup=%d\n", fcntl(keep, F_GETFD) & FD_CLOEXEC,
           fcntl(gone, F_GETFD) & FD_CLOEXEC, fcntl(d, F_GETFD) & FD_CLOEXEC);
    fflush(stdout);
    // ls inherits our fd table, minus every fd marked close-on-exec
    execlp("sh", "sh", "-c", "ls -l /proc/$$/fd | awk 'NR>1{print $9,$10,$11}' | sed 's|/.*/demo/|./|'", (char*)NULL);
    perror("execlp");
    return 1;
}
```

```sh
gcc -O2 -Wall -Wno-unused-result cloexec.c -o cloexec && ./cloexec </dev/null 2>&1 | cat
```

```output
keep=3  gone=4 (O_CLOEXEC)  dup(gone)=5
FD_CLOEXEC: keep=0 gone=1 dup=0
0 -> /dev/null
1 -> pipe:[32358]
2 -> pipe:[32358]
3 -> /tmp/sl_linux02_file_descriptors/keep.txt
5 -> /tmp/sl_linux02_file_descriptors/gone.txt
7 -> /dev/ptmx
```

- after `exec`, 3 and 5 are still open; **4 is gone**
- 4 and 5 point to the same open file, but only 4's slot had the bit; `dup` gives a new slot with the bit cleared
- set it atomically: `O_CLOEXEC`, `pipe2`, `SOCK_CLOEXEC`, `accept4`, `dup3`, `F_DUPFD_CLOEXEC`

---

## Short reads and short writes

```c partial.c
// partial.c: read and write may transfer fewer bytes than you asked for.
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

// keep calling write() until everything is written (or a real error)
static ssize_t write_all(int fd, const char* p, size_t len) {
    size_t done = 0;
    while (done < len) {
        ssize_t n = write(fd, p + done, len - done);
        if (n < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        done += (size_t)n;
    }
    return (ssize_t)done;
}

static char big[100000];

int main(void) {
    int p[2];
    pipe(p);

    // a short read: 10 bytes are in the pipe, we ask for 4096
    write(p[1], "0123456789", 10);
    char buf[4096];
    ssize_t n = read(p[0], buf, sizeof buf);
    printf("read(4096) from a pipe holding 10 bytes -> %zd\n", n);

    // a short write: a non-blocking pipe holds 64 KiB by default
    printf("pipe capacity (F_GETPIPE_SZ): %d\n", fcntl(p[1], F_GETPIPE_SZ));
    fcntl(p[1], F_SETFL, fcntl(p[1], F_GETFL) | O_NONBLOCK);
    memset(big, 'x', sizeof big);
    n = write(p[1], big, sizeof big);
    printf("write(100000) to an empty non-blocking pipe -> %zd\n", n);
    n = write(p[1], big, sizeof big);
    printf("write again while it is full -> %zd, errno=%d (%s)\n", n, errno, strerror(errno));

    // write_all() with a reader: blocking again, loop until all is written
    fcntl(p[1], F_SETFL, fcntl(p[1], F_GETFL) & ~O_NONBLOCK);
    int q[2];
    pipe(q);
    fflush(stdout);                          // else the child inherits our buffered output
    if (fork() == 0) {                       // child: read until EOF
        close(q[1]);
        long total = 0;
        while ((n = read(q[0], buf, sizeof buf)) > 0) total += n;
        printf("reader got %ld bytes in total\n", total);
        return 0;
    }
    close(q[0]);
    n = write_all(q[1], big, sizeof big);
    printf("write_all(100000) -> %zd\n", n);
    close(q[1]);
    return 0;
}
```

---

## Run it

```sh
gcc -O2 -Wall -Wno-unused-result partial.c -o partial && ./partial
```

```output
read(4096) from a pipe holding 10 bytes -> 10
pipe capacity (F_GETPIPE_SZ): 65536
write(100000) to an empty non-blocking pipe -> 65536
write again while it is full -> -1, errno=11 (Resource temporarily unavailable)
write_all(100000) -> 100000
reader got 100000 bytes in total
```

- `read` returns what is there (10 bytes), it does not wait for 4096
- the non-blocking `write` stopped at the pipe's 64 KiB and reported **no error**; 34464 bytes were simply not written
- the next write fails with `EAGAIN` (11)
- `write_all` loops until done, and the reader gets every byte

---

## Forget close() and the table fills up

```c leak.c
// leak.c: forget close() and the fd table fills up (EMFILE).
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>

int main(void) {
    struct rlimit rl;
    getrlimit(RLIMIT_NOFILE, &rl);
    printf("RLIMIT_NOFILE: soft %llu, hard %llu\n",
           (unsigned long long)rl.rlim_cur, (unsigned long long)rl.rlim_max);
    int opened = 0, fd;
    while ((fd = open("/dev/null", O_RDONLY)) >= 0)   // never closed: a leak
        opened++;
    printf("opened %d fds, last open failed: errno=%d (%s)\n", opened, errno, strerror(errno));
    return 0;
}
```

```sh
gcc -O2 -Wall leak.c -o leak
ulimit -n
(ulimit -n 1024; ./leak)
```

```output
10240
RLIMIT_NOFILE: soft 1024, hard 1024
opened 1020 fds, last open failed: errno=24 (Too many open files)
```

- the subshell lowers the limit to the common default of 1024
- 1020 = 1024 minus fds 0, 1, 2 and the inherited fd 7 from WSL (1021 on a normal box)
- then `open` fails with **`EMFILE`** (24)

---

## Cheat sheet

- an fd is an **index into the process's fd table**; `open` returns the lowest free one
- each slot points to an **open file description** (offset + status flags), which points to the **inode**
- `dup` and `fork` share a description, so they **share the offset**; a second `open` does not
- `O_APPEND` moves to the end atomically on every write: use it for shared logs
- close-on-exec is a bit **on the slot**; set it atomically with `O_CLOEXEC` and friends
- `read`/`write` may do **less** than you asked: check the return value and loop
- close every fd exactly once, on every path; in C++, let an RAII type do it

Next: **linux03**, processes.
