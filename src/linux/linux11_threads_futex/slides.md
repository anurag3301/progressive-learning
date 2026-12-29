## What you need

A Linux shell with **gcc** and **strace**. These outputs are from gcc 13.3, strace 6.8 and kernel 6.8 on a small Ubuntu 24.04 VPS with 2 CPUs.

```sh
gcc --version | head -1; uname -r; nproc
```

```output
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
6.8.0-31-generic
2
```

Process ids and addresses are different on every run.

---

## Two threads, one process

```c two.c
// linux11: two threads in one process. What is shared, and what is not?
#define _GNU_SOURCE
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

int shared = 0;

void *worker(void *arg) {
    int mine = 0;
    shared = 42;
    printf("worker: pid %d  tid %d  &shared %p  &mine %p\n",
           getpid(), gettid(), (void *)&shared, (void *)&mine);
    return arg;
}

int main(void) {
    int mine = 0;
    pthread_t t;
    printf("main:   pid %d  tid %d  &shared %p  &mine %p\n",
           getpid(), gettid(), (void *)&shared, (void *)&mine);
    pthread_create(&t, NULL, worker, NULL);
    pthread_join(t, NULL);
    printf("main:   shared is now %d\n", shared);
}
```

```sh
gcc -O2 -Wall -Wextra two.c -o two
./two
```

```output
main:   pid 1029185  tid 1029185  &shared 0x5f10dc73b014  &mine 0x7ffc79cf854c
worker: pid 1029185  tid 1029186  &shared 0x5f10dc73b014  &mine 0x76b2d37ffea4
main:   shared is now 42
```

- the **pid** is the same, the **tid** is not: two threads in one process
- `shared` has one address, so there's only one of it
- `mine` is in two different places: each thread has its own stack
- main sees the 42 that the worker wrote

---

## The same idea with fork

```c forked.c
// linux11: the same idea with fork. The child changes its own copy.
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int shared = 0;

int main(void) {
    if (fork() == 0) {
        shared = 42;
        _exit(0);
    }
    wait(NULL);
    printf("parent: shared is now %d\n", shared);
}
```

```sh
gcc -O2 -Wall -Wextra forked.c -o forked
./forked
```

```output
parent: shared is now 0
```

- the child got its own copy of the memory, so the parent still sees 0

---

## What the kernel is asked for

```sh
strace -f -e trace=mmap,mprotect,clone3 ./two 2>&1 | tail -n 14
```

```output
mmap(NULL, 8392704, PROT_NONE, MAP_PRIVATE|MAP_ANONYMOUS|MAP_STACK, -1, 0) = 0x796e30c00000
mprotect(0x796e30c01000, 8388608, PROT_READ|PROT_WRITE) = 0
clone3({flags=CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|CLONE_THREAD|CLONE_SYSVSEM|CLONE_SETTLS|CLONE_PARENT_SETTID|CLONE_CHILD_CLEARTID, child_tid=0x796e31400990, parent_tid=0x796e31400990, exit_signal=0, stack=0x796e30c00000, stack_size=0x7fff80, tls=0x796e314006c0} => {parent_tid=[1029202]}, 88) = 1029202
strace: Process 1029202 attached
[pid 1029202] +++ exited with 0 +++
main:   pid 1029201  tid 1029201  &shared 0x56cf648d7014  &mine 0x7ffdf679987c
worker: pid 1029201  tid 1029202  &shared 0x56cf648d7014  &mine 0x796e313ffea4
main:   shared is now 42
+++ exited with 0 +++
```

(trimmed: the first lines are about loading libc)

- `mmap(... MAP_STACK ...)` is the new stack: 8 MB plus one 4 KB page
- `mprotect` opens the 8 MB for use. The first page stays closed, so running off the end of the stack crashes instead of overwriting something
- `clone3` makes the thread. `CLONE_VM` shares the memory, `CLONE_FILES` the open files, and `CLONE_THREAD` keeps the same pid
- `strace -f` follows new threads too

---

## A lock nobody fights over

```c quiet.c
// linux11: lock and unlock a mutex a million times. Nobody else wants it.
#include <pthread.h>
#include <stdio.h>

pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;

int main(void) {
    long n = 0;
    for (int i = 0; i < 1000000; i++) {
        pthread_mutex_lock(&m);
        n++;
        pthread_mutex_unlock(&m);
    }
    printf("locked %ld times\n", n);
}
```

```sh
gcc -O2 -Wall -Wextra quiet.c -o quiet
./quiet
```

```output
locked 1000000 times
```

```sh
strace -f -e trace=futex ./quiet
```

```output
locked 1000000 times
+++ exited with 0 +++
```

- a million locks, and not one `futex` call
- a free lock is taken with one atomic instruction, in user space

---

## A lock somebody has to wait for

```c wait.c
// linux11: main holds the lock for one second, and the worker has to wait.
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;

void *worker(void *arg) {
    pthread_mutex_lock(&m);
    puts("worker: got the lock");
    pthread_mutex_unlock(&m);
    return arg;
}

int main(void) {
    pthread_t t;
    pthread_mutex_lock(&m);
    pthread_create(&t, NULL, worker, NULL);
    sleep(1);
    puts("main: giving the lock back");
    pthread_mutex_unlock(&m);
    pthread_join(t, NULL);
}
```

```sh
gcc -O2 -Wall -Wextra wait.c -o wait
strace -f -r -e trace=futex,write,clock_nanosleep ./wait
```

```output
     0.000000 clock_nanosleep(CLOCK_REALTIME, 0, {tv_sec=1, tv_nsec=0}, strace: Process 1029227 attached
 <unfinished ...>
[pid 1029227]      0.003292 futex(0x58f3582fd040, FUTEX_WAIT_PRIVATE, 2, NULL <unfinished ...>
[pid 1029226]      0.997112 <... clock_nanosleep resumed>0x7ffd1546ace0) = 0
[pid 1029226]      0.000287 futex(0x58f3582fd040, FUTEX_WAKE_PRIVATE, 1) = 1
[pid 1029226]      0.000214 futex(0x70d8da400990, FUTEX_WAIT_BITSET|FUTEX_CLOCK_REALTIME, 1029227, NULL, FUTEX_BITSET_MATCH_ANY <unfinished ...>
[pid 1029227]      0.000599 <... futex resumed>) = 0
[pid 1029227]      0.000072 futex(0x58f3582fd040, FUTEX_WAKE_PRIVATE, 1) = 0
[pid 1029226]      0.000903 <... futex resumed>) = 0
[pid 1029227]      0.000028 +++ exited with 0 +++
     0.000042 write(1, "main: giving the lock back\nworke"..., 48main: giving the lock back
worker: got the lock
) = 48
     0.000926 +++ exited with 0 +++
```

- `FUTEX_WAIT_PRIVATE, 2`: go to sleep, but only if the number is still 2
- about a second later, `FUTEX_WAKE_PRIVATE, 1`: wake one waiter. The `= 1` says that one was woken
- the futex call with `WAIT_BITSET` is `pthread_join`: main waits for the thread to end
- the texts appear at the end, because `puts` keeps them in a buffer when the output isn't a terminal

---

## Our own mutex

For learning. In real programs, use `pthread_mutex_t`.

```c mini.c
// linux11: our own mutex: one int and the futex syscall. For learning, not for work.
// 0 = free, 1 = taken, 2 = taken and somebody may be sleeping
// (the idea comes from Ulrich Drepper's paper "Futexes Are Tricky")
#include <linux/futex.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>

atomic_int door = 0;
long count = 0;
int use_lock = 1;

void lock(void) {
    int seen = 0;
    if (atomic_compare_exchange_strong(&door, &seen, 1))
        return;
    while (atomic_exchange(&door, 2) != 0)
        syscall(SYS_futex, &door, FUTEX_WAIT_PRIVATE, 2, NULL);
}

void unlock(void) {
    if (atomic_exchange(&door, 0) == 2)
        syscall(SYS_futex, &door, FUTEX_WAKE_PRIVATE, 1);
}

void *worker(void *arg) {
    for (int i = 0; i < 1000000; i++) {
        if (use_lock) lock();
        *(volatile long *)&count += 1;
        if (use_lock) unlock();
    }
    return arg;
}

int main(int argc, char **argv) {
    use_lock = !(argc > 1 && strcmp(argv[1], "nolock") == 0);
    pthread_t a, b;
    pthread_create(&a, NULL, worker, NULL);
    pthread_create(&b, NULL, worker, NULL);
    pthread_join(a, NULL);
    pthread_join(b, NULL);
    printf("%s: count = %ld\n", use_lock ? "with our lock" : "without a lock", count);
}
```

---

## Does it work?

```sh
gcc -O2 -Wall -Wextra mini.c -o mini
./mini nolock; ./mini nolock; ./mini nolock
```

```output
without a lock: count = 1115263
without a lock: count = 1163231
without a lock: count = 1146942
```

```sh
./mini; ./mini; ./mini
```

```output
with our lock: count = 2000000
with our lock: count = 2000000
with our lock: count = 2000000
```

- without a lock, a lot of the additions get lost, and it's a different number each time
- that's a data race: officially undefined behaviour. The `volatile` only keeps the compiler from merging the loop into one addition
- with the lock, it's always 2000000

---

## Cheat sheet

- a thread shares the memory and the open files, but has its own stack
- the kernel makes one with `clone3`, and the flags say what to share
- a mutex is a number in memory
- free lock: one atomic instruction, no kernel
- taken lock: `FUTEX_WAIT` to sleep, `FUTEX_WAKE` to wake somebody
- `FUTEX_WAIT` checks the number again before sleeping, so no wake-up gets lost
- `strace -f -e trace=futex ./program` shows how often threads really wait

Next: **linux12_durable_files**, is my file really saved?
