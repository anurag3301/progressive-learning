/* registry.c: the list of codecs. assert() stores __FILE__ in the program. */
#include <assert.h>
#include "registry.h"

static const char *names[8];
static int count;

void register_codec(const char *name) {
    assert(count < 8);
    names[count++] = name;
}
int codec_count(void) { return count; }
const char *codec_name(int i) {
    assert(i >= 0 && i < count);
    return names[i];
}
