<!--
Slides for the course page: code you can copy and run, with its real output.
Outputs are from demo/run.sh run under WSL 2 (Ubuntu 24.04); see demo/out.txt.
-->

## What you need

A Linux shell with `gcc`, `strace` and `script` (from util-linux). These outputs are from **gcc 13.3** and **strace 6.8** on Ubuntu 24.04 under WSL 2:

```output
6.18.33.2-microsoft-standard-WSL2
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

Put the `.c` files from the next slides in one folder and build them all:

```sh
for p in basic eof lswc capacity atomic sigpipe buffering fifo; do
    gcc -O2 -Wall -Wno-unused-result $p.c -o $p || exit 1
done
```

PIDs, inode numbers, counts and timings differ on every run.

---

## One pipe, one process

```c basic.c
// linux05: one pipe inside one process. What pipe() returns and what the fds are.
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

int main(void) {
    int fd[2];
    if (pipe(fd) == -1) { perror("pipe"); return 1; }
    printf("pipe() gave read end fd[0]=%d, write end fd[1]=%d\n", fd[0], fd[1]);

    char link[64], path[64];
    for (int i = 0; i < 2; i++) {
        snprintf(path, sizeof path, "/proc/self/fd/%d", fd[i]);
        ssize_t n = readlink(path, link, sizeof link - 1);
        link[n] = '\0';
        printf("%s -> %s\n", path, link);
    }
    struct stat st;
    fstat(fd[0], &st);
    printf("S_ISFIFO(fd[0]) = %d\n", S_ISFIFO(st.st_mode));

    ssize_t w = write(fd[1], "hello", 5);
    printf("write(fd[1], \"hello\", 5) = %zd\n", w);
    char buf[16];
    ssize_t r = read(fd[0], buf, sizeof buf);
    printf("read(fd[0], buf, 16) = %zd: \"%.*s\"\n", r, (int)r, buf);

    // writing to the read end fails: a pipe is one-way
    w = write(fd[0], "x", 1);
    printf("write(fd[0], \"x\", 1) = %zd (%s)\n", w, w < 0 ? strerror(errno) : "ok");
    return 0;
}
```

---

## Run it

```sh
./basic
```

```output
pipe() gave read end fd[0]=3, write end fd[1]=4
/proc/self/fd/3 -> pipe:[9930]
/proc/self/fd/4 -> pipe:[9930]
S_ISFIFO(fd[0]) = 1
write(fd[1], "hello", 5) = 5
read(fd[0], buf, 16) = 5: "hello"
write(fd[0], "x", 1) = -1 (Bad file descriptor)
```

- `fd[0]` is the **read** end, `fd[1]` the **write** end: the lowest free numbers after 0, 1, 2
- both links name the **same** pipe inode (`pipe:[9930]`), and `fstat` calls it a FIFO
- writing into the read end fails with `EBADF`: a pipe is **one-way**

---

## EOF needs every write end closed

```c eof.c
// linux05: parent writes, child reads until EOF.
// ./eof        child closes its copy of the write end: sees EOF, exits.
// ./eof leak   child forgets: read() never returns 0, the child hangs.
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char** argv) {
    int leak = argc > 1 && strcmp(argv[1], "leak") == 0;
    int fd[2];
    pipe(fd);
    pid_t pid = fork();
    if (pid == 0) {                       // child: the reader
        if (!leak)
            close(fd[1]);                 // drop our copy of the write end
        char buf[64];
        ssize_t n, total = 0;
        while ((n = read(fd[0], buf, sizeof buf)) > 0) {
            printf("child: read %zd bytes\n", n);
            fflush(stdout);
            total += n;
        }
        printf("child: read returned %zd -> EOF after %zd bytes\n", n, total);
        fflush(stdout);                   // _exit() does not flush stdio
        _exit(0);
    }
    close(fd[0]);                         // parent: the writer
    write(fd[1], "first line\n", 11);
    write(fd[1], "second line\n", 12);
    close(fd[1]);
    printf("parent: wrote 23 bytes and closed its write end\n");
    fflush(stdout);
    int st;
    waitpid(pid, &st, 0);
    printf("parent: child exited\n");
    return 0;
}
```

---

## Run it, then forget the close

```sh
./eof
timeout 3 ./eof leak; echo "exit status $? (124 = killed by timeout)"
```

```output
parent: wrote 23 bytes and closed its write end
child: read 23 bytes
child: read returned 0 -> EOF after 23 bytes
parent: child exited
parent: wrote 23 bytes and closed its write end
child: read 23 bytes
exit status 124 (124 = killed by timeout)
```

- first run: the child read 23 bytes, then `read` returned **0** (EOF) and it exited
- `leak`: the child still holds a write end itself, so `read` blocks forever; `timeout` killed it (**124**)
- the order of parent and child lines can differ from run to run

---

## ls /etc | wc -l, built by hand

```c lswc.c
// linux05: the shell pipeline  ls /etc | wc -l  built by hand.
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int fd[2];
    if (pipe(fd) == -1) { perror("pipe"); exit(1); }

    pid_t left = fork();
    if (left == 0) {                      // child 1: ls, stdout -> pipe
        dup2(fd[1], STDOUT_FILENO);
        close(fd[0]);
        close(fd[1]);
        execlp("ls", "ls", "/etc", (char*)NULL);
        perror("execlp ls");
        _exit(127);
    }

    pid_t right = fork();
    if (right == 0) {                     // child 2: wc, stdin <- pipe
        dup2(fd[0], STDIN_FILENO);
        close(fd[0]);
        close(fd[1]);
        execlp("wc", "wc", "-l", (char*)NULL);
        perror("execlp wc");
        _exit(127);
    }

    close(fd[0]);                         // the parent must close both ends,
    close(fd[1]);                         // or wc never sees EOF
    int st;
    waitpid(left, &st, 0);
    printf("ls exited with %d\n", WEXITSTATUS(st));
    waitpid(right, &st, 0);
    printf("wc exited with %d\n", WEXITSTATUS(st));
    return 0;
}
```

---

## Same answer as the shell

```sh
ls /etc | wc -l
./lswc
```

```output
192
192
ls exited with 0
wc exited with 0
```

The number of entries in `/etc` depends on the machine; what matters is that both lines agree.

---

## What the three processes really called

`-ff` writes one trace file per process. The loop drops `execlp`'s failed PATH lookups (`ENOENT`) and shortens the environment pointer.

```sh
strace -ff -o tr -e trace=pipe2,dup2,execve,wait4 -e signal=none ./lswc > /dev/null
for f in tr.*; do
    echo "== pid ${f#tr.}"
    grep -v 'ENOENT\|exited with' $f | sed 's/, 0x7ff[0-9a-f]* \/\* [0-9]* vars \*\//, envp/'
done
rm -f tr.*
```

```output
== pid 1237
execve("./lswc", ["./lswc"], envp) = 0
pipe2([3, 4], 0)                        = 0
wait4(1238, [{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 1238
wait4(1239, [{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 1239
== pid 1238
dup2(4, 1)                              = 1
execve("/usr/bin/ls", ["ls", "/etc"], envp) = 0
== pid 1239
dup2(3, 0)                              = 0
execve("/usr/bin/wc", ["wc", "-l"], envp) = 0
```

- the parent makes **one** pipe (glibc's `pipe()` is the `pipe2` syscall), then only waits
- child 1: `dup2(4, 1)` makes the write end its stdout, then becomes `ls`
- child 2: `dup2(3, 0)` makes the read end its stdin, then becomes `wc`
- that is all a shell does for a pipeline (plus job control)

---

## How much a pipe holds

```c capacity.c
// linux05: how much a pipe holds before write() would block.
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static long fill(int wfd) {              // write 1 byte at a time until EAGAIN
    long total = 0;
    while (write(wfd, "x", 1) == 1)
        total++;
    printf("  write -> %s after %ld bytes\n", strerror(errno), total);
    return total;
}

int main(void) {
    int fd[2];
    pipe2(fd, O_NONBLOCK);
    printf("PIPE_BUF = %d\n", PIPE_BUF);
    printf("F_GETPIPE_SZ = %d\n", fcntl(fd[1], F_GETPIPE_SZ));
    fill(fd[1]);

    char buf[4096];
    ssize_t r = read(fd[0], buf, 1);
    ssize_t w = write(fd[1], "y", 1);
    printf("read %zd byte, then write 1 byte: %zd\n", r, w);
    r = read(fd[0], buf, sizeof buf);
    w = write(fd[1], "z", 1);
    printf("read %zd bytes, then write 1 byte: %zd\n", r, w);

    int p[2];
    pipe2(p, O_NONBLOCK);
    int got = fcntl(p[1], F_SETPIPE_SZ, 1000000);
    printf("F_SETPIPE_SZ(1000000) -> %d\n", got);
    fill(p[1]);
    got = fcntl(p[1], F_SETPIPE_SZ, 2 * 1024 * 1024);
    printf("F_SETPIPE_SZ(2 MiB) -> %d (%s)\n", got, got < 0 ? strerror(errno) : "ok");
    return 0;
}
```

---

## Capacity is counted in pages

```sh
./capacity
cat /proc/sys/fs/pipe-max-size
```

```output
PIPE_BUF = 4096
F_GETPIPE_SZ = 65536
  write -> Resource temporarily unavailable after 65536 bytes
read 1 byte, then write 1 byte: -1
read 4096 bytes, then write 1 byte: 1
F_SETPIPE_SZ(1000000) -> 1048576
  write -> Resource temporarily unavailable after 1048576 bytes
F_SETPIPE_SZ(2 MiB) -> -1 (Operation not permitted)
1048576
```

- default capacity **65536** bytes (16 pages of 4 KiB); a full non-blocking pipe gives `EAGAIN`
- reading 1 byte frees no room; reading a whole page (4096 bytes) does
- `F_SETPIPE_SZ` rounds 1000000 up to **1048576**; above `pipe-max-size` an unprivileged process gets `EPERM`

---

## PIPE_BUF in the headers

```sh
grep -n 'define PIPE_BUF' /usr/include/linux/limits.h
```

```output
14:#define PIPE_BUF        4096	/* # bytes in atomic write to a pipe */
```

The video also greps the kernel's `pipe_fs_i.h` (16-slot ring of `struct pipe_buffer`, one page each). That needs the `linux-headers-$(uname -r)` package, which WSL 2 does not have, so its output is left out here:

```sh
H=/usr/src/linux-headers-$(uname -r)/include/linux/pipe_fs_i.h
grep -n 'PIPE_DEF_BUFFERS' $H | head -3
grep -n -A8 '^struct pipe_buffer {' $H
grep -n -A12 '^struct pipe_inode_info {' $H
```

---

## Two writers, one pipe

```c atomic.c
// linux05: two writers share one pipe. Are their records kept whole?
// ./atomic N   each writer sends 200 records of N bytes ('A' or 'B');
// the reader checks every N-byte record in the stream for mixed letters.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

enum { RECORDS = 200 };

static void writer(int wfd, char c, size_t n) {
    char* rec = malloc(n);
    memset(rec, c, n);
    for (int i = 0; i < RECORDS; i++)
        if (write(wfd, rec, n) != (ssize_t)n) { perror("write"); _exit(1); }
    _exit(0);
}

int main(int argc, char** argv) {
    size_t n = strtoul(argv[1], NULL, 0);
    int fd[2];
    pipe(fd);
    if (fork() == 0) { close(fd[0]); writer(fd[1], 'A', n); }
    if (fork() == 0) { close(fd[0]); writer(fd[1], 'B', n); }
    close(fd[1]);

    size_t total = 2 * RECORDS * n, got = 0;
    char* all = malloc(total);
    ssize_t r;
    while ((r = read(fd[0], all + got, total - got)) > 0)
        got += r;
    while (wait(NULL) > 0) {}

    int mixed = 0;
    for (size_t off = 0; off + n <= got; off += n)
        if (memchr(all + off, all[off] == 'A' ? 'B' : 'A', n))
            mixed++;
    printf("record %6zu bytes: %zu bytes read, %3d of %d records mixed\n",
           n, got, mixed, 2 * RECORDS);
    return 0;
}
```

---

## Only writes up to PIPE_BUF are atomic

```sh
for n in 512 4096 4097 65536 100000; do ./atomic $n; done
for i in 1 2 3; do ./atomic 4097; done
```

```output
record    512 bytes: 204800 bytes read,   0 of 400 records mixed
record   4096 bytes: 1638400 bytes read,   0 of 400 records mixed
record   4097 bytes: 1638800 bytes read,   3 of 400 records mixed
record  65536 bytes: 26214400 bytes read,   0 of 400 records mixed
record 100000 bytes: 40000000 bytes read,  87 of 400 records mixed
record   4097 bytes: 1638800 bytes read,   2 of 400 records mixed
record   4097 bytes: 1638800 bytes read,   2 of 400 records mixed
record   4097 bytes: 1638800 bytes read,   3 of 400 records mixed
```

- 512 and 4096 bytes: **never** mixed, as POSIX promises for writes of at most `PIPE_BUF`
- 4097 bytes, one over the limit: a few mixed records in every run here
- 65536 had none in this run, but nothing guarantees it; 100000-byte records got mixed
- the counts change from run to run

---

## SIGPIPE: writing with no reader

```c sigpipe.c
// linux05: writing to a pipe whose read end is closed.
// ./sigpipe         default action: SIGPIPE kills us
// ./sigpipe ignore  SIGPIPE ignored: write() fails with EPIPE instead
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char** argv) {
    if (argc > 1 && strcmp(argv[1], "ignore") == 0)
        signal(SIGPIPE, SIG_IGN);
    int fd[2];
    pipe(fd);
    close(fd[0]);                         // no reader left
    fprintf(stderr, "writing to a pipe with no reader...\n");
    ssize_t n = write(fd[1], "x", 1);
    fprintf(stderr, "write returned %zd, errno %d (%s)\n", n, errno, strerror(errno));
    return 0;
}
```

---

## Killed, or EPIPE

```sh
./sigpipe; echo "exit status $?"
./sigpipe ignore; echo "exit status $?"
bash -c 'yes | head -2; echo "PIPESTATUS: ${PIPESTATUS[*]}"'
bash -c 'kill -l 13'
```

```output
writing to a pipe with no reader...
exit status 141
writing to a pipe with no reader...
write returned -1, errno 32 (Broken pipe)
exit status 0
y
y
PIPESTATUS: 141 0
PIPE
```

- default: `SIGPIPE` kills the writer before its next line; status **141** = 128 + 13
- with `SIG_IGN`, `write` returns -1 with **EPIPE** (32) instead
- `yes | head -2`: `yes` dies of SIGPIPE (141) once `head` exits; that is how pipelines stop early

---

## stdio buffering in a pipe

```c buffering.c
// linux05: stdio buffering changes when stdout is a pipe.
#include <stdio.h>
#include <unistd.h>

int main(void) {
    printf("1. printf to stdout\n");
    fprintf(stderr, "2. fprintf to stderr\n");
    printf("3. printf to stdout\n");
    fprintf(stderr, "4. fprintf to stderr (stdout is %s)\n",
            isatty(STDOUT_FILENO) ? "a terminal" : "not a terminal");
    return 0;
}
```

`script` runs the program on a pseudo-terminal, so its stdout is a terminal; `tr` removes the terminal's carriage returns.

```sh
script -qc ./buffering /dev/null | tr -d '\r'
./buffering | cat
./buffering 2>&1 | cat
```

---

## Terminal vs pipe

```output
1. printf to stdout
2. fprintf to stderr
3. printf to stdout
4. fprintf to stderr (stdout is a terminal)
2. fprintf to stderr
4. fprintf to stderr (stdout is not a terminal)
1. printf to stdout
3. printf to stdout
2. fprintf to stderr
4. fprintf to stderr (stdout is not a terminal)
1. printf to stdout
3. printf to stdout
```

- on a terminal stdout is **line buffered**: 1, 2, 3, 4
- into a pipe stdout is **fully buffered**: stderr's 2 and 4 come first, 1 and 3 only at exit
- `2>&1` into the same pipe does not help; use `fflush`, `setvbuf` or `stdbuf`

---

## Named pipes (FIFOs)

```c fifo.c
// linux05: opening a FIFO. open() waits for the other side.
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

int main(void) {
    unlink("myfifo");
    mkfifo("myfifo", 0600);

    // non-blocking open for writing with no reader: fails at once
    int w = open("myfifo", O_WRONLY | O_NONBLOCK);
    printf("open(O_WRONLY|O_NONBLOCK), no reader: %d (%s)\n", w, strerror(errno));

    if (fork() == 0) {                    // the writer arrives one second later
        sleep(1);
        int fd = open("myfifo", O_WRONLY);
        write(fd, "hello through a FIFO\n", 21);
        _exit(0);
    }
    double t0 = now();
    int r = open("myfifo", O_RDONLY);     // blocks until a writer opens
    printf("open(O_RDONLY) returned fd %d after %.2f s\n", r, now() - t0);
    char buf[64];
    ssize_t n = read(r, buf, sizeof buf);
    printf("read %zd bytes: %.*s", n, (int)n, buf);
    n = read(r, buf, sizeof buf);
    printf("read again: %zd (the writer exited: EOF)\n", n);
    unlink("myfifo");
    return 0;
}
```

---

## open() waits for the other side

```sh
mkfifo myfifo; ls -l myfifo | cut -c1-10; stat -c '%F' myfifo; rm myfifo
./fifo
```

```output
prw-r--r--
fifo
open(O_WRONLY|O_NONBLOCK), no reader: -1 (No such device or address)
open(O_RDONLY) returned fd 3 after 1.00 s
read 21 bytes: hello through a FIFO
read again: 0 (the writer exited: EOF)
```

- the file type is `p`; the name is only a meeting point, the data never touches the disk
- a non-blocking open for writing with no reader fails with **ENXIO**
- the blocking `open(O_RDONLY)` returned after **1.00 s**, when the writer arrived; then data, then EOF

---

## Throughput

Two `dd` processes push 2 GiB through a pipe in 64 KiB blocks, three times:

```sh
for i in 1 2 3; do dd if=/dev/zero bs=64k count=32768 2>/dev/null | dd of=/dev/null bs=64k 2>&1 | tail -1; done
```

```output
2147483648 bytes (2.1 GB, 2.0 GiB) copied, 0.683891 s, 3.1 GB/s
2147483648 bytes (2.1 GB, 2.0 GiB) copied, 0.573979 s, 3.7 GB/s
2147483648 bytes (2.1 GB, 2.0 GiB) copied, 0.573275 s, 3.7 GB/s
```

Measured under WSL 2 on a desktop PC (`run.sh` labels this section "small VPS", where the video measured it; that machine was several times slower). Every byte is copied twice: writer to kernel, kernel to reader.

---

## Cheat sheet

- `pipe(fd)`: `fd[0]` reads, `fd[1]` writes; one-way, a **byte stream** with no message boundaries
- `fork` shares both ends; each side must **close** the end it does not use
- `read` returns 0 only when the pipe is empty **and every write end is closed**
- a shell pipeline is `pipe` + `fork` + `dup2` onto 0/1 + `exec`, then the parent closes both ends
- default capacity 64 KiB (16 pages); a full pipe blocks the writer (`EAGAIN` if non-blocking)
- writes of at most `PIPE_BUF` (4096) bytes are atomic; larger ones can interleave
- no reader: `SIGPIPE` (exit 141), or `EPIPE` if the signal is ignored
- stdout into a pipe is fully buffered: `fflush` or `stdbuf` when order matters
- a FIFO is a pipe with a name; `open` blocks until both sides are there

Next: **linux06_mmap**, mmap and shared memory.
