// tlv.h: a tiny parser for a made-up record format (see tlv.c).
#pragma once
#include <stddef.h>
#include <stdint.h>

struct tlv_info {
    char name[32];    // from a type 1 record
    unsigned avg;     // average of the numbers in a type 2 record
    int crc_ok;       // a type 3 record matched the byte sum of the records before it
    unsigned records; // number of records parsed
};

// 0 on success, a negative number for malformed input.
int tlv_parse(const uint8_t *data, size_t size, struct tlv_info *out);
