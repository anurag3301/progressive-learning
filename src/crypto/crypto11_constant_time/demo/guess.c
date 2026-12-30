// crypto11: find our own toy secret, letter by letter, only by looking at the clock.
// The slowest letter wins. Everything happens inside this one program.
#include "same.h"

static const char *secret = "opensesame";

static void attack(const char *name, compare same) {
    char guess[11] = "..........";
    int tries = 0;
    printf("%s\n", name);
    for (int pos = 0; pos < 10; pos++) {
        double slowest = 0;
        char pick = '?';
        for (char c = 'a'; c <= 'z'; c++) {
            guess[pos] = c;
            tries++;
            double t = measure(same, secret, guess, 10);
            if (same(secret, guess, 10)) { pick = c; break; }   // the door opened
            if (t > slowest) { slowest = t; pick = c; }
        }
        guess[pos] = pick;
        printf("  %s\n", guess);
    }
    printf("  %s after %d guesses\n", strcmp(guess, secret) ? "wrong" : "found", tries);
}

int main(void) {
    attack("early exit:", same_early);
    attack("steady:", same_steady);
}
