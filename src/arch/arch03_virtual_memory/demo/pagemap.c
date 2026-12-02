// Ask the kernel which pages are really there: /proc/self/pagemap has one
// 64-bit entry per virtual page. Bit 63 = present; bits 0-54 = the physical frame
// number, which reads as 0 unless you have CAP_SYS_ADMIN (since Linux 4.2).
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <unistd.h>
#include <sys/mman.h>

int main(void) {
    char *p = mmap(NULL, 4 * 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    p[0] = 1;                       /* touch pages 0 and 2 only */
    p[2 * 4096] = 1;
    int fd = open("/proc/self/pagemap", O_RDONLY);
    for (int i = 0; i < 4; i++) {
        uint64_t e;
        uintptr_t va = (uintptr_t)(p + i * 4096);
        if (pread(fd, &e, 8, (va / 4096) * 8) != 8) return 1;   /* entry index = page number */
        printf("page %d  %lx  present %lu  pfn %lu\n", i, va, e >> 63, e & ((1ul << 55) - 1));
    }
    close(fd);
    return 0;
}
