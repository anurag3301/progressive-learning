// cloexec.c: which fds survive execve? Only those without close-on-exec.
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>

int main(void) {
    int keep = open("keep.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int gone = open("gone.txt", O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644);
    int d = dup(gone);                       // dup() clears close-on-exec on the copy
    printf("keep=%d  gone=%d (O_CLOEXEC)  dup(gone)=%d\n", keep, gone, d);
    printf("FD_CLOEXEC: keep=%d gone=%d dup=%d\n", fcntl(keep, F_GETFD) & FD_CLOEXEC,
           fcntl(gone, F_GETFD) & FD_CLOEXEC, fcntl(d, F_GETFD) & FD_CLOEXEC);
    fflush(stdout);
    // ls inherits our fd table, minus every fd marked close-on-exec
    execlp("sh", "sh", "-c", "ls -l /proc/$$/fd | awk 'NR>1{print $9,$10,$11}' | sed 's|/.*/demo/|./|'", (char*)NULL);
    perror("execlp");
    return 1;
}
