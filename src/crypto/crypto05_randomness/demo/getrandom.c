// getrandom.c: a 256-bit key from the kernel CSPRNG, the right way.
#include <stdio.h>
#include <sys/random.h>

int main(void) {
    unsigned char key[32];
    // flags 0: the urandom source; blocks only until the pool is initialized at boot.
    // Requests of up to 256 bytes are never partial once it is.
    ssize_t n = getrandom(key, sizeof key, 0);
    if (n != (ssize_t)sizeof key) {
        perror("getrandom");
        return 1;
    }
    printf("got %zd bytes: ", n);
    for (int i = 0; i < 32; i++)
        printf("%02x", key[i]);
    printf("\n");
    return 0;
}
