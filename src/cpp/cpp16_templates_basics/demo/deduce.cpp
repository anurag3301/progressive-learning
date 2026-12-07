// cpp16: deduction must agree. This file does not compile on purpose.
template <typename T>
T max_of(T a, T b) { return a < b ? b : a; }

int main() {
    return max_of(1, 2.5) > 0;             // T = int or double?
}
