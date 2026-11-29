#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>

int main(void) {
    const char msg[] = "via syscall()\n";
    syscall(SYS_write, 1, msg, sizeof msg - 1);           /* generic glibc helper */

    const char msg2[] = "via raw asm\n";
    long ret;
    __asm__ volatile ("syscall"                           /* x86-64 only */
                      : "=a"(ret)
                      : "a"(1L), "D"(1L), "S"(msg2), "d"(sizeof msg2 - 1)
                      : "rcx", "r11", "memory");

    int fd = open("/nope", O_RDONLY);                     /* libc wrapper */
    printf("open() = %d, errno = %d (%s)\n", fd, errno, strerror(errno));

    long raw = syscall(SYS_open, "/nope", O_RDONLY);
    printf("syscall(SYS_open) = %ld\n", raw);

    __asm__ volatile ("syscall" : "=a"(ret)
                      : "a"(2L), "D"("/nope"), "S"(0L)
                      : "rcx", "r11", "memory");
    printf("raw open = %ld (that is -ENOENT, ENOENT = %d)\n", ret, ENOENT);
    return 0;
}
