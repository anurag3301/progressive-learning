// tlv.c: a tiny parser for a made-up record format, with two real bugs.
// Input: the magic "TLV1", then records of: type (1 byte), len (1 byte), value.
//   type 1: name    len bytes of text, at most 31
//   type 2: numbers len/2 little-endian u16 values; we keep their average
//   type 3: crc     4 bytes, little-endian: the byte sum of the earlier values
//   other types are skipped
// Build with -DFIX1 and/or -DFIX2 to get the fixed versions.
#include <string.h>

#include "tlv.h"

static uint32_t add_bytes(uint32_t sum, const uint8_t *p, size_t n) {
    for (size_t i = 0; i < n; i++)
        sum += p[i];
    return sum;
}

int tlv_parse(const uint8_t *data, size_t size, struct tlv_info *out) {
    memset(out, 0, sizeof *out);
    if (size < 4 || memcmp(data, "TLV1", 4) != 0)
        return -1;
    const uint8_t *p = data + 4, *end = data + size;
    uint32_t sum = 0;
    while (p < end) {
        if (end - p < 2)
            return -2; // a record needs type and len
        uint8_t type = p[0], len = p[1];
        p += 2;
        switch (type) {
        case 1: // name
            if (len > end - p || len > 31)
                return -3;
            memcpy(out->name, p, len);
            out->name[len] = '\0';
            break;
        case 2: { // numbers: their average
            if (len > end - p)
                return -3;
            unsigned n = len / 2, total = 0;
            for (unsigned i = 0; i < n; i++)
                total += p[2 * i] | p[2 * i + 1] << 8;
#ifdef FIX2
            out->avg = n ? total / n : 0;
#else
            out->avg = total / n; // BUG 2: n is 0 when len < 2
#endif
            break;
        }
        case 3: { // crc: always 4 bytes, len is ignored
#ifdef FIX1
            if (end - p < 4)
                return -3;
#else
            if (end - p < 2) // BUG 1: reads 4 bytes, checks for 2
                return -3;
#endif
            uint32_t crc = p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24;
            out->crc_ok = (crc == sum);
            p += 4;
            out->records++;
            continue;
        }
        default: // unknown type: skip it
            if (len > end - p)
                return -3;
        }
        sum = add_bytes(sum, p, len);
        p += len;
        out->records++;
    }
    return 0;
}
