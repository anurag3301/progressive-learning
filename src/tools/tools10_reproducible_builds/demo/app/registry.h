/* registry.h: codecs add themselves before main() runs. */
#pragma once
void register_codec(const char *name);
int codec_count(void);
const char *codec_name(int i);
#define CODEC(n) \
    __attribute__((constructor)) static void reg(void) { register_codec(n); }
