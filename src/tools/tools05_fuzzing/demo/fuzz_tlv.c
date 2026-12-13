// fuzz_tlv.c: the libFuzzer harness. libFuzzer calls this function with every
// input it generates; any crash or sanitizer report counts as a finding.
#include "tlv.h"

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    struct tlv_info info;
    tlv_parse(data, size, &info);
    return 0; // values other than 0 and -1 are reserved
}
