// cpp16: a template defined in a header, included by two translation units.
#pragma once

template <typename T>
T max_of(T a, T b) {
    return a < b ? b : a;
}
