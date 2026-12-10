/* net02: TIME_WAIT stays with whoever closes first. Here the server closes
 * first, then tries to restart on the same port with and without SO_REUSEADDR. */
#include "common.h"

int main(int argc, char **argv) {
    (void)argv;
    setvbuf(stdout, NULL, _IOLBF, 0);
    int reuse = argc > 1;               /* any argument: set SO_REUSEADDR */
    int lfd = listener(0, 16, reuse);
    int PORT = port_of(lfd);
    int c = dial(PORT);
    int s = accept(lfd, NULL, NULL);
    close(s);                           /* server: active close -> TIME_WAIT */
    usleep(50000);
    printf("client: %s\n", state(c));
    close(c);                           /* client: passive close, LAST_ACK, gone */
    close(lfd);                         /* server "exits" */
    usleep(50000);
    ss("-tano state time-wait", PORT);

    printf("restart %s SO_REUSEADDR: ", reuse ? "with" : "without");
    fflush(stdout);
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (reuse) setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof reuse);
    struct sockaddr_in a = loop_addr(PORT);
    if (bind(fd, (struct sockaddr *)&a, sizeof a) < 0) perror("bind");
    else printf("bind ok\n");
    return 0;
}
