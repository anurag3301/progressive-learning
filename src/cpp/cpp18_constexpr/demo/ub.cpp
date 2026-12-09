// cpp18 demo: undefined behaviour is an error during constant evaluation.
#include <climits>

constexpr int next(int x) { return x + 1; }
constexpr int third(const int* p) { return p[3]; }

int main() {
    constexpr int a = next(INT_MAX);         // signed overflow
    constexpr int arr[3] = {1, 2, 3};
    constexpr int b = third(arr);            // reads past the end
    return a + b;
}
