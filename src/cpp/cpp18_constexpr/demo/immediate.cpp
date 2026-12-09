// cpp18 demo: consteval functions must run at compile time.
constexpr int sq_cx(int x) { return x * x; }
consteval int sq_ce(int x) { return x * x; }

int main(int argc, char**) {
    int a = sq_cx(argc);             // fine: constexpr can run at run time
    int b = sq_ce(7);                // fine: 49 is computed by the compiler
    int c = sq_ce(argc);             // error: argc is not a constant
    return a + b + c;
}
