// sampler.c: a tiny sampling profiler, loaded with LD_PRELOAD (tools02).
// The same idea as `perf record -g`, done in user space: a timer interrupts the
// program 1000 times per CPU second (SIGPROF), and each interrupt records the call
// stack. At exit it writes one line per sample, root first: "main;parse;...".
// Teaching code: backtrace() is not formally async-signal-safe (we call it once at
// start so libgcc is loaded before the first signal), and the symbols need -rdynamic.
#define _GNU_SOURCE
#include <execinfo.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>

#define MAXS 50000
#define DEPTH 48

static void *stacks[MAXS][DEPTH];
static int depths[MAXS];
static volatile int nsamp;

static void on_prof(int sig) {
    (void)sig;
    int i = nsamp;
    if (i >= MAXS) return;
    depths[i] = backtrace(stacks[i], DEPTH);
    nsamp = i + 1;
}

__attribute__((constructor)) static void start(void) {
    void *warm[2];
    backtrace(warm, 2);                         // load the unwinder now, not in the handler
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_prof;
    sa.sa_flags = SA_RESTART;
    sigaction(SIGPROF, &sa, NULL);
    struct itimerval it = {{0, 1000}, {0, 1000}};  // every 1 ms of CPU time
    setitimer(ITIMER_PROF, &it, NULL);
}

static void name_of(const char *sym, char *out, size_t n) {
    // "./logstats(_Z5parseRKNSt7__cxx11...+0x2a) [0x...]" -> "_Z5parseRK..."
    const char *l = strchr(sym, '('), *r = l ? strpbrk(l, "+)") : NULL;
    if (l && r && r > l + 1) {
        snprintf(out, n, "%.*s", (int)(r - l - 1), l + 1);
    } else {                                    // no symbol: use the object's name
        const char *s = strrchr(sym, '/');
        s = s ? s + 1 : sym;
        const char *e = strchr(s, '(');
        snprintf(out, n, "[%.*s]", e ? (int)(e - s) : (int)strlen(s), s);
    }
}

__attribute__((destructor)) static void stop(void) {
    struct itimerval off = {{0, 0}, {0, 0}};
    setitimer(ITIMER_PROF, &off, NULL);
    const char *path = getenv("SAMPLER_OUT");
    FILE *f = fopen(path ? path : "samples.txt", "w");
    if (!f) return;
    for (int i = 0; i < nsamp; ++i) {
        char **syms = backtrace_symbols(stacks[i], depths[i]);
        char line[4096] = "", name[512];
        int started = 0;
        // frame 0 is on_prof, frame 1 the kernel's signal trampoline: skip them.
        // Walk outermost first, and start the stack at main.
        for (int k = depths[i] - 1; k >= 2; --k) {
            name_of(syms[k], name, sizeof name);
            if (!started && strcmp(name, "main") != 0) continue;
            started = 1;
            if (line[0]) strncat(line, ";", sizeof line - strlen(line) - 1);
            strncat(line, name, sizeof line - strlen(line) - 1);
        }
        if (started) fprintf(f, "%s\n", line);
        free(syms);
    }
    fclose(f);
    fprintf(stderr, "sampler: %d samples\n", nsamp);
}
