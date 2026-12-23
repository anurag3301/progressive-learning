// abstract.c: a socket in the abstract namespace. The name
// starts with a NUL byte: no file, gone when the socket closes.
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

int main(void) {
    struct sockaddr_un a = {.sun_family = AF_UNIX};
    const char *name = "pl-demo";
    memcpy(a.sun_path + 1, name, strlen(name));   // sun_path[0] = 0
    socklen_t len = offsetof(struct sockaddr_un, sun_path)
                    + 1 + strlen(name);           // no trailing NUL

    int s = socket(AF_UNIX, SOCK_STREAM, 0);
    if (bind(s, (struct sockaddr *)&a, len) < 0) {
        perror("bind");
        return 1;
    }
    listen(s, 8);
    puts("bound. in /proc/net/unix:");
    fflush(stdout);
    int rc = system("grep pl-demo /proc/net/unix | awk '{print $NF}'");
    rc = system("ls pl-demo 2>&1");
    close(s);
    puts("closed. in /proc/net/unix:");
    fflush(stdout);
    rc = system("grep -c pl-demo /proc/net/unix");
    return rc == -1;
}
