## What you need

A Linux shell with gcc, and `strace` for the last step. These outputs are from **Ubuntu 24.04**, kernel 6.8, gcc 13.3, on an **ext4** disk.

- work in a folder on a real disk. In `/tmp` you may be in memory, and then `fsync` costs nothing
- put every file from the next slides in one folder

```sh
gcc -O2 -Wall -Wextra timing.c -o timing
gcc -O2 -Wall -Wextra dirty.c -o dirty
gcc -O2 -Wall -Wextra save.c -o save
```

---

## How much is still waiting?

```c dirty.c
// linux12: write 40 MB and ask the kernel how much is still waiting for the disk.
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static void show(const char *when) {
    char line[200];
    FILE *f = fopen("/proc/meminfo", "r");
    while (f && fgets(line, sizeof line, f))
        if (strncmp(line, "Dirty:", 6) == 0) printf("%-13s %s", when, line);
    if (f) fclose(f);
}

int main(void) {
    static char mb[1 << 20];
    memset(mb, 'x', sizeof mb);
    int fd = open("big.bin", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open"); return 1; }

    show("before");
    for (int i = 0; i < 40; i++)
        if (write(fd, mb, sizeof mb) != sizeof mb) perror("write");
    show("after write");
    if (fsync(fd) != 0) perror("fsync");
    show("after fsync");
    close(fd);
}
```

```sh
./dirty
```

```output
before        Dirty:               264 kB
after write   Dirty:             36848 kB
after fsync   Dirty:               112 kB
```

- `Dirty` counts everything on the machine that's in memory but not on the disk yet
- `write` was finished, and still most of our 40 MB were waiting. The kernel had already started to carry some of it over
- other programs write too, so it's never exactly zero

---

## What does waiting cost?

```c timing.c
// linux12: save 200 small notes, with and without waiting for the disk.
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

static double save_notes(int wait_for_disk) {
    char note[100];
    memset(note, 'x', sizeof note);
    int fd = open("notes.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open"); return -1; }
    double start = now_ms();
    for (int i = 0; i < 200; i++) {
        if (write(fd, note, sizeof note) != sizeof note) perror("write");
        if (wait_for_disk && fsync(fd) != 0) perror("fsync");
    }
    double ms = now_ms() - start;
    close(fd);
    return ms;
}

int main(void) {
    double a = save_notes(0);
    double b = save_notes(1);
    printf("write only:     %8.3f ms per note\n", a / 200);
    printf("write + fsync:  %8.3f ms per note\n", b / 200);
}
```

```sh
./timing
```

```output
write only:        0.001 ms per note
write + fsync:     1.162 ms per note
```

- measured on a small VPS. Three runs gave about 1.2 ms for each `fsync`
- your numbers will differ a lot: it depends on the disk
- if you have many small writes, do them all, and then call `fsync` once

---

## Two ways to save

```c save.c
// linux12: two ways to save a settings file. With "crash", the program dies in the middle.
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void check(int ok, const char *what) {
    if (!ok) { perror(what); exit(1); }
}

static void write_all(int fd, const char *text) {
    size_t n = strlen(text);
    check(write(fd, text, n) == (ssize_t)n, "write");
}

static void maybe_crash(int crash) {
    if (crash) { printf("crash!\n"); fflush(stdout); _exit(1); }
}

static void save_naive(const char *text, int crash) {
    int fd = open("settings.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);   // old text: gone
    check(fd >= 0, "open");
    maybe_crash(crash);
    write_all(fd, text);
    close(fd);
}

static void save_safely(const char *text, int crash) {
    int fd = open("settings.tmp", O_WRONLY | O_CREAT | O_TRUNC, 0644);   // 1. a new file
    check(fd >= 0, "open");
    write_all(fd, text);
    check(fsync(fd) == 0, "fsync");                                      // 2. wait for the disk
    close(fd);
    maybe_crash(crash);
    check(rename("settings.tmp", "settings.txt") == 0, "rename");        // 3. swap the names

    int dir = open(".", O_RDONLY | O_DIRECTORY);                         // 4. save the new name
    check(dir >= 0, "open dir");
    check(fsync(dir) == 0, "fsync dir");
    close(dir);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: save naive|safe TEXT [crash]\n"); return 2; }
    char text[200];
    snprintf(text, sizeof text, "%s\n", argv[2]);
    int crash = argc > 3;
    if (strcmp(argv[1], "naive") == 0) save_naive(text, crash);
    else save_safely(text, crash);
}
```

- `save_naive` empties the old file first, and then writes
- `save_safely` writes a new file, waits for the disk, and then swaps the names
- with a third argument, the program quits at the worst moment

---

## The simple way, and a crash

```sh
./save naive volume=5
cat settings.txt
./save naive volume=7 crash
wc -c settings.txt
```

```output
volume=5
```

```output
crash!
```

```output
0 settings.txt
```

- `O_TRUNC` threw the old text away, and the new text never came
- this is only our program quitting, not a real power cut. A power cut can do even more harm

---

## The safe way, and the same crash

```sh
./save safe volume=5
cat settings.txt
./save safe volume=7 crash
cat settings.txt
./save safe volume=7
cat settings.txt
```

```output
volume=5
```

```output
crash!
```

```output
volume=5
```

```output
volume=7
```

- after the crash, the old file is still complete
- `settings.tmp` is left over, and the next save writes over it
- both names must be on the same filesystem, or `rename` refuses

---

## The steps, seen by strace

```sh
strace -e trace=openat,write,fsync,rename ./save safe volume=8 2>&1 | grep -A9 settings.tmp
```

```output
openat(AT_FDCWD, "settings.tmp", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3
write(3, "volume=8\n", 9)               = 9
fsync(3)                                = 0
rename("settings.tmp", "settings.txt")  = 0
openat(AT_FDCWD, ".", O_RDONLY|O_DIRECTORY) = 3
fsync(3)                                = 0
```

- the first `fsync` is for the text, the second one is for the name
- some filesystems help you if you forget the first one, but don't count on it

---

## Cheat sheet

- `write` puts data into the page cache, in memory. The disk comes later
- a crash of your program loses nothing that was written. A power cut can
- `fsync(fd)` waits until the disk has the file. Check what it returns
- `grep Dirty /proc/meminfo` shows how much is waiting
- replace a file: write a new one, `fsync`, `rename`, then `fsync` the directory
- `rename` swaps in one move: others see the old file, or the new one
- don't `fsync` after every small write, collect them first
- to read more: `man 2 fsync` and `man 2 rename`

Next: **linux13_proc_sys**, files that aren't files
