#include "tracer.h"

int main() {
    Tracer* p = new Tracer("leaked");
    Tracer* q = new Tracer("freed");
    delete q;
    (void)p;   // forgot delete p
}
