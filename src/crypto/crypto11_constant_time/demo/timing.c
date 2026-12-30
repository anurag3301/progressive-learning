// crypto11: how long does a compare take, when more and more letters are right?
#include "same.h"

int main(void) {
    const char *secret = "opensesame";
    const char *guess[] = {"xxxxxxxxxx", "opxxxxxxxx", "openxxxxxx",
                           "opensexxxx", "opensesaxx", "opensesame"};
    printf("%-12s %8s %8s\n", "guess", "early", "steady");
    for (int i = 0; i < 6; i++)
        printf("%-12s %5.1f ns %5.1f ns\n", guess[i],
               measure(same_early, secret, guess[i], 10),
               measure(same_steady, secret, guess[i], 10));
}
