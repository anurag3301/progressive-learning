// cpp20: where the ... goes decides what is repeated.
#include <cstdio>

int sq(int x) { return x * x; }
template <class... Ts> int count(Ts...) { return sizeof...(Ts); }
template <class... Ts> int add(Ts... xs) { return (0 + ... + xs); }

int say(int x) { std::printf("%d ", x); return x; }
template <class... Ts> void consume(Ts...) {}

template <class... Ts>
void order(Ts... xs) {
    std::printf("function arguments: ");
    consume(say(xs)...);                       // order unspecified
    std::printf("\ncomma fold:         ");
    (say(xs), ...);                            // left to right, guaranteed
    std::printf("\nbraced init list:   ");
    int seq[] = {say(xs)...};                  // left to right, guaranteed
    std::printf("\n");
    (void)seq;
}

template <class... Ts>
void demo(Ts... xs) {
    std::printf("add(sq(xs)...)   = %d   // add(sq(1), sq(2), sq(3))\n", add(sq(xs)...));
    std::printf("add(xs * 10 ...) = %d   // add(1*10, 2*10, 3*10)\n", add(xs * 10 ...));
    std::printf("count(xs..., xs...) = %d\n", count(xs..., xs...));
    int arr[] = {xs...};                       // expand into an initializer list
    std::printf("arr has %zu elements, last %d\n", sizeof arr / sizeof arr[0], arr[2]);
}

int main() {
    demo(1, 2, 3);
    order(1, 2, 3);
}
