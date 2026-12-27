// uring.h: the smallest useful io_uring wrapper, on the raw syscalls (net10).
// Real programs should use liburing; this shows what it does.
#pragma once
#include <linux/io_uring.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <cstring>

template <class T> T load(T* p) { return __atomic_load_n(p, __ATOMIC_ACQUIRE); }
template <class T> void store(T* p, T v) { __atomic_store_n(p, v, __ATOMIC_RELEASE); }

struct Ring {
    int fd;
    unsigned entries, sq_mask, cq_mask, tail = 0;       // tail: filled, maybe not published
    unsigned *sq_head, *sq_tail, *sq_array, *cq_head, *cq_tail;
    io_uring_sqe* sqes;
    io_uring_cqe* cqes;
    long enters = 0;                                    // how many io_uring_enter calls

    explicit Ring(unsigned n, unsigned flags = 0) {
        io_uring_params p{};
        p.flags = flags;
        fd = syscall(SYS_io_uring_setup, n, &p);
        if (fd < 0) { perror("io_uring_setup"); exit(1); }
        entries = p.sq_entries;
        size_t sq = p.sq_off.array + p.sq_entries * sizeof(unsigned);
        size_t cq = p.cq_off.cqes + p.cq_entries * sizeof(io_uring_cqe);
        char* r = (char*)map(sq > cq ? sq : cq, IORING_OFF_SQ_RING);   // both rings, one mapping
        sqes = (io_uring_sqe*)map(p.sq_entries * sizeof(io_uring_sqe), IORING_OFF_SQES);
        sq_head = (unsigned*)(r + p.sq_off.head);
        sq_tail = (unsigned*)(r + p.sq_off.tail);
        sq_mask = *(unsigned*)(r + p.sq_off.ring_mask);
        sq_array = (unsigned*)(r + p.sq_off.array);
        cq_head = (unsigned*)(r + p.cq_off.head);
        cq_tail = (unsigned*)(r + p.cq_off.tail);
        cq_mask = *(unsigned*)(r + p.cq_off.ring_mask);
        cqes = (io_uring_cqe*)(r + p.cq_off.cqes);
    }

    // The next free request. Fill it; nothing happens before enter().
    io_uring_sqe* get(int op, int file, const void* addr, unsigned len, __u64 user_data) {
        if (tail - load(sq_head) == entries) enter(0);  // queue full: hand it over first
        io_uring_sqe* s = &sqes[tail & sq_mask];
        memset(s, 0, sizeof *s);
        s->opcode = op;
        s->fd = file;
        s->addr = (__u64)addr;
        s->len = len;
        s->user_data = user_data;
        sq_array[tail & sq_mask] = tail & sq_mask;
        tail++;
        return s;
    }

    // One syscall: submit everything that is filled, and wait for `want` completions.
    int enter(unsigned want) {
        store(sq_tail, tail);                           // publish the requests
        for (;;) {
            unsigned n = tail - load(sq_head);
            enters++;
            int r = syscall(SYS_io_uring_enter, fd, n, want, want ? IORING_ENTER_GETEVENTS : 0, nullptr, 0);
            if (r >= 0) return r;
            if (errno != EINTR) { perror("io_uring_enter"); exit(1); }
        }
    }

    // Call f for every completion that is ready. No syscall.
    template <class F> int drain(F f) {
        unsigned h = *cq_head, t = load(cq_tail);
        int n = t - h;
        for (; h != t; h++) {
            io_uring_cqe c = cqes[h & cq_mask];
            store(cq_head, h + 1);                      // the slot is free again
            f(c);
        }
        return n;
    }

private:
    void* map(size_t len, off_t off) {
        void* p = mmap(nullptr, len, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_POPULATE, fd, off);
        if (p == MAP_FAILED) { perror("mmap"); exit(1); }
        return p;
    }
};
