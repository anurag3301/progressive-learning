// tools11: count how many times each process opens a file. This one runs inside the kernel.
#include "helpers.h"

struct {                                        // the map: process -> count
    int (*type)[BPF_MAP_TYPE_HASH];
    int (*max_entries)[1024];
    __u32 *key;
    __u64 *value;
} opens SEC(".maps");

SEC("tracepoint/syscalls/sys_enter_openat")
int count_open(void *ctx) {
    __u32 pid = bpf_get_current_pid_tgid() >> 32;
    __u64 *n = bpf_map_lookup_elem(&opens, &pid);
#ifndef CARELESS
    if (!n) {                                   // not in the map yet
        __u64 one = 1;
        bpf_map_update_elem(&opens, &pid, &one, BPF_ANY);
        return 0;
    }
#endif
    __sync_fetch_and_add(n, 1);                 // one more
    return 0;
}

char _license[] SEC("license") = "GPL";
