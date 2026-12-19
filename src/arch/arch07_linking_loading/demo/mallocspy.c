// mallocspy.c: an LD_PRELOAD library that counts malloc and free calls in any
// dynamically linked program. Build: gcc -O2 -fPIC -shared mallocspy.c -o mallocspy.so
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void *(*real_malloc)(size_t);
static void (*real_free)(void *);
static unsigned long n_malloc, n_free, n_bytes;
static int verbose = -1;

static char boot[4096];                      // used only if dlsym itself calls malloc
static size_t boot_used;
static int in_dlsym;

static int out_fd = 2;

__attribute__((constructor)) static void start(void) {
    out_fd = dup(2);                         // a private copy: some programs close stderr at exit
}

static void say(const char *s) {             // no stdio, no malloc
    ssize_t r = write(out_fd, s, strlen(s));
    (void)r;
}

void *malloc(size_t size) {
    if (!real_malloc) {
        if (in_dlsym) {                      // re-entered from dlsym: serve from boot[]
            void *p = boot + boot_used;
            boot_used += (size + 15) & ~(size_t)15;
            return p;
        }
        in_dlsym = 1;
        real_malloc = (void *(*)(size_t))dlsym(RTLD_NEXT, "malloc");   // the next malloc: libc's
        in_dlsym = 0;
    }
    void *p = real_malloc(size);
    n_malloc++;
    n_bytes += size;
    if (verbose < 0)
        verbose = getenv("SPY_VERBOSE") != NULL;
    if (verbose) {
        char b[96];
        snprintf(b, sizeof b, "[spy] malloc(%zu) = %p\n", size, p);
        say(b);
    }
    return p;
}

void free(void *p) {
    if (!p || ((char *)p >= boot && (char *)p < boot + sizeof boot))
        return;
    if (!real_free)
        real_free = (void (*)(void *))dlsym(RTLD_NEXT, "free");
    n_free++;
    real_free(p);
}

__attribute__((destructor)) static void report(void) {
    char b[128];
    snprintf(b, sizeof b, "[spy] %lu malloc calls, %lu bytes, %lu frees\n", n_malloc, n_bytes, n_free);
    say(b);
}
