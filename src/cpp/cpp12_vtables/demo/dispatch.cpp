// cpp12: what a virtual call compiles to, and when the compiler can skip it.
#include "shapes.h"

double call_shape(const Shape& s)   { return s.area(); }   // dynamic type unknown
double call_circle(const Circle& c) { return c.area(); }   // could be a subclass of Circle
double call_disk(const Disk& d)     { return d.area(); }   // Disk is final
double call_local()                 { Circle c(9, 1.0); return c.area(); }  // type known
double call_qualified(const Circle& c) { return c.Circle::area(); }        // no dispatch
