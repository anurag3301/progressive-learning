#include "tracer.h"

Tracer& instance() {
    static Tracer t("singleton");
    return t;
}
