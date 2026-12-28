<!-- Code slides for linux10: files from demo/, output from demo/out.txt (small VPS). -->

---

## What you need

**gcc** and the `flock` command (package `util-linux`, installed almost everywhere). No root.

```sh
gcc --version | head -1
gcc -O2 -Wall -Wno-unused-result counter.c -o counter
gcc -O2 -Wall -Wno-unused-result turns.c -o turns
gcc -O2 -Wall -Wno-unused-result surprise.c -o surprise
gcc -O2 -Wall -Wno-unused-result watch.c -o watch
```

```output
$ gcc --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
```

- `bash run.sh` in `demo/` runs everything on these slides. Measured on a small VPS with kernel 6.8.

---

## The counter: counter.c

Read a number, add one, write it back. With a third argument it takes a lock around all three steps.

```c counter.c
/* counter.c: add 1 to the number in a file, many times.
   ./counter FILE TIMES [lock] */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/file.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int fd = open(argv[1], O_RDWR);
    if (fd < 0) { perror(argv[1]); return 1; }
    int times = atoi(argv[2]), use_lock = argc > 3;
    char buf[16] = "";

    for (int i = 0; i < times; i++) {
        if (use_lock) flock(fd, LOCK_EX);

        pread(fd, buf, 9, 0);                     /* read the number */
        int n = atoi(buf) + 1;                    /* add one         */
        snprintf(buf, sizeof buf, "%08d\n", n);
        pwrite(fd, buf, 9, 0);                    /* write it back   */

        if (use_lock) flock(fd, LOCK_UN);
    }
    return 0;
}
```

- `flock` waits until the lock is free. `LOCK_NB` would return at once instead.
- Error checks are left out to keep it short. Real code must check `flock`, `pread` and `pwrite`.

---

## Without the lock

```sh
echo 00000000 > count
./counter count 100000 & ./counter count 100000 & wait
cat count
```

```output
$ echo 00000000 > count

$ ./counter count 100000 & ./counter count 100000 & wait

$ cat count
00140320
```

- Expected: 200000. The missing additions were overwritten by the other process.
- The number is different on every run.

---

## With the lock

```sh
echo 00000000 > count
./counter count 100000 lock & ./counter count 100000 lock & wait
cat count
```

```output
$ echo 00000000 > count

$ ./counter count 100000 lock & ./counter count 100000 lock & wait

$ cat count
00200000
```

---

## Watching the wait: turns.c

A holds the lock for a second while B wants it. With `kill`, A dies while it holds the lock.

```c turns.c
/* turns.c: A holds the lock for one second, B has to wait.
   ./turns        A unlocks normally
   ./turns kill   A is killed while it holds the lock */
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <sys/file.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static struct timespec t0;
static void say(const char *who, const char *what) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    long ms = (t.tv_sec - t0.tv_sec) * 1000 + (t.tv_nsec - t0.tv_nsec) / 1000000;
    printf("%5ld ms  %s: %s\n", ms, who, what);
    fflush(stdout);
}

int main(int argc, char **argv) {
    (void)argv;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    pid_t a = fork();
    if (a == 0) {                                 /* process A */
        int fd = open("door", O_RDWR | O_CREAT, 0644);
        flock(fd, LOCK_EX);
        say("A", "I have the lock");
        sleep(argc > 1 ? 60 : 1);
        say("A", "done, unlocking");
        flock(fd, LOCK_UN);
        _exit(0);
    }
    pid_t b = fork();
    if (b == 0) {                                 /* process B */
        usleep(200000);
        int fd = open("door", O_RDWR | O_CREAT, 0644);
        say("B", "I want the lock");
        flock(fd, LOCK_EX);
        say("B", "I have the lock");
        _exit(0);
    }
    if (argc > 1) {
        sleep(1);
        say("kill", "A dies without unlocking");
        kill(a, SIGKILL);
    }
    while (wait(NULL) > 0) {}
    unlink("door");
    return 0;
}
```

---

## Taking turns, and dying with the lock

```sh
./turns
./turns kill
```

```output
$ ./turns
    0 ms  A: I have the lock
  200 ms  B: I want the lock
 1000 ms  A: done, unlocking
 1000 ms  B: I have the lock

$ ./turns kill
    0 ms  A: I have the lock
  200 ms  B: I want the lock
 1000 ms  kill: A dies without unlocking
 1000 ms  B: I have the lock
```

- B is asleep inside `flock()`. It uses no CPU time.
- The kernel releases the lock when the last descriptor of A's open file is closed, and death closes them all.
- So a crash can't leave the lock behind. It can still leave **half-written data** behind.

---

## A lock is a promise

The `flock` command takes the same lock from a shell script.

```sh
flock count sleep 1 & sleep 0.3; echo hello > count; cat count; wait
flock count sleep 1 & sleep 0.3; flock --nonblock count echo mine || echo 'busy'; wait
```

```output
$ flock count sleep 1 & sleep 0.3; echo hello > count; cat count; wait
hello

$ flock count sleep 1 & sleep 0.3; flock --nonblock count echo mine || echo 'busy'; wait
busy
```

- The first writer never asked, so nothing stopped it. These locks are **advisory**.
- `flock --nonblock` is a handy way to stop a cron job from running twice.

---

## The vanishing lock: surprise.c

```c surprise.c
/* surprise.c: closing ANY descriptor of a file drops an fcntl lock.
   ./surprise fcntl
   ./surprise flock */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/file.h>
#include <sys/wait.h>
#include <unistd.h>

static int old_style;                             /* 1 = fcntl, 0 = flock */

static int try_lock(int fd) {
    struct flock whole = { .l_type = F_WRLCK, .l_whence = SEEK_SET };
    return old_style ? fcntl(fd, F_SETLK, &whole) : flock(fd, LOCK_EX | LOCK_NB);
}

static void someone_else_tries(void) {            /* a second process */
    fflush(stdout);
    if (fork() == 0) {
        int fd = open("data", O_RDWR);
        puts(try_lock(fd) == 0 ? "  other process: got the lock!"
                               : "  other process: busy, go away");
        fflush(stdout);
        _exit(0);
    }
    wait(NULL);
}

static void innocent_helper(void) {               /* maybe in a library */
    int fd = open("data", O_RDONLY);
    close(fd);
}

int main(int argc, char **argv) {
    old_style = argc > 1 && strcmp(argv[1], "fcntl") == 0;
    int fd = open("data", O_RDWR | O_CREAT, 0644);

    puts(try_lock(fd) == 0 ? "I have the lock" : "no lock");
    someone_else_tries();
    puts("I call a helper that opens and closes the same file");
    innocent_helper();
    someone_else_tries();
    unlink("data");
    return 0;
}
```

---

## fcntl loses it, flock keeps it

```sh
./surprise fcntl
./surprise flock
```

```output
$ ./surprise fcntl
I have the lock
  other process: busy, go away
I call a helper that opens and closes the same file
  other process: got the lock!

$ ./surprise flock
I have the lock
  other process: busy, go away
I call a helper that opens and closes the same file
  other process: busy, go away
```

- Traditional `fcntl` locks belong to the **process**. Closing **any** descriptor of that file drops them.
- `flock` locks belong to the **open file description**.
- Need to lock only part of a file? `F_OFD_SETLK` has byte ranges, but behaves like `flock` here.

---

## Waiting for a change: watch.c

```c watch.c
/* watch.c: sleep until something happens to PATH, then say what.
   ./watch PATH      (a file or a directory; stop it with a signal) */
#include <stdio.h>
#include <sys/inotify.h>
#include <unistd.h>

int main(int argc, char **argv) {
    (void)argc;
    setvbuf(stdout, NULL, _IOLBF, 0);
    int fd = inotify_init1(IN_CLOEXEC);
    if (inotify_add_watch(fd, argv[1], IN_CLOSE_WRITE | IN_MOVED_TO | IN_DELETE_SELF) < 0) {
        perror(argv[1]);
        return 1;
    }

    _Alignas(struct inotify_event) char buf[4096];
    for (;;) {
        ssize_t n = read(fd, buf, sizeof buf);    /* sleeps here */
        for (char *p = buf; p < buf + n; ) {
            struct inotify_event *e = (void *)p;
            const char *name = e->len ? e->name : argv[1];
            if (e->mask & IN_CLOSE_WRITE) printf("  [watch] %s was written\n", name);
            if (e->mask & IN_MOVED_TO)    printf("  [watch] %s was replaced\n", name);
            if (e->mask & IN_DELETE_SELF) printf("  [watch] %s is gone\n", name);
            if (e->mask & IN_IGNORED)     printf("  [watch] this watch is over\n");
            p += sizeof *e + e->len;
        }
    }
}
```

- `read` sleeps until there is at least one event, and can return several at once.
- `IN_CLOSE_WRITE` fires when a writer closes the file, so you don't read it half way through.

---

## Watching one file

```sh
./watch conf/app.conf &
echo color=red > conf/app.conf
echo color=green > conf/new; mv conf/new conf/app.conf
echo color=black > conf/app.conf
cat conf/app.conf
```

```output
$ ./watch conf/app.conf &
$ echo color=red > conf/app.conf
  [watch] conf/app.conf was written
$ echo color=green > conf/new; mv conf/new conf/app.conf
  [watch] conf/app.conf is gone
  [watch] this watch is over
$ echo color=black > conf/app.conf
$ cat conf/app.conf
color=black
```

- The last change is never reported: the watch was on the **old file** (its inode), not on the name.

---

## Watching the directory

```sh
./watch conf &
echo color=red > conf/app.conf
echo color=green > conf/new; mv conf/new conf/app.conf
echo color=black > conf/app.conf
```

```output
$ ./watch conf &
$ echo color=red > conf/app.conf
  [watch] app.conf was written
$ echo color=green > conf/new; mv conf/new conf/app.conf
  [watch] new was written
  [watch] app.conf was replaced
$ echo color=black > conf/app.conf
  [watch] app.conf was written
```

- Filter the events by name, and reload when `app.conf` shows up.

---

## Cheat sheet

- Put the lock around **read, change and write**, not just the write.
- `flock(fd, LOCK_EX)` waits, `LOCK_EX | LOCK_NB` gives up at once, `LOCK_UN` releases.
- `LOCK_SH` is a shared lock: many readers, no writer.
- Locks are advisory: every program has to ask.
- The kernel frees the lock when its owner dies.
- Avoid plain `fcntl` locks in programs with libraries you don't control.
- Watch the **directory**, not the file.
- inotify's queue is limited. On `IN_Q_OVERFLOW`, events were lost: look at the files again.
- `inotifywait` (package `inotify-tools`) does the same from a shell script.

Next: **linux11_threads_futex**, what a thread is to the kernel.
