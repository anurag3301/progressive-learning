// test_tlv.c: hand-written unit tests. They all pass, with both bugs still in tlv.c.
#include <stdio.h>
#include <string.h>

#include "tlv.h"

#define INPUT(s) (const uint8_t *)(s), sizeof(s) - 1

static int failed;

static void check(const char *what, int cond) {
    printf("%-34s %s\n", what, cond ? "ok" : "FAIL");
    failed += !cond;
}

int main(void) {
    struct tlv_info i;
    check("name record", tlv_parse(INPUT("TLV1\x01\x03" "bob"), &i) == 0 && strcmp(i.name, "bob") == 0);
    check("average of 10 and 20", tlv_parse(INPUT("TLV1\x02\x04\x0a\x00\x14\x00"), &i) == 0 && i.avg == 15);
    check("name + matching crc", tlv_parse(INPUT("TLV1\x01\x02" "hi" "\x03\x04\xd1\x00\x00\x00"), &i) == 0 && i.crc_ok);
    check("bad magic is rejected", tlv_parse(INPUT("TLV2"), &i) == -1);
    check("name longer than 31 is rejected", tlv_parse(INPUT("TLV1\x01\x20" "0123456789abcdef0123456789abcdef"), &i) == -3);
    check("truncated record is rejected", tlv_parse(INPUT("TLV1\x01\x09" "abc"), &i) == -3);
    printf("%d failed\n", failed);
    return failed != 0;
}
