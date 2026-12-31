// tools11: the few names we need. Real projects get these from libbpf's bpf_helpers.h.
#pragma once
#include <linux/bpf.h>

#define SEC(name) __attribute__((section(name), used))

// kernel functions a BPF program may call, by number (enum bpf_func_id in linux/bpf.h)
static void *(*bpf_map_lookup_elem)(void *map, const void *key) =
    (void *)BPF_FUNC_map_lookup_elem;
static long (*bpf_map_update_elem)(void *map, const void *key, const void *value, __u64 flags) =
    (void *)BPF_FUNC_map_update_elem;
static __u64 (*bpf_get_current_pid_tgid)(void) = (void *)BPF_FUNC_get_current_pid_tgid;
