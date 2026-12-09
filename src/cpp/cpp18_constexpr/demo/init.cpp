// cpp18 demo: constinit requires constant initialization, but is not const.
int slow() { return 42; }                    // not constexpr
constexpr int fast() { return 42; }

constinit int counter = fast();              // OK: initialized at compile time
constinit int bad = slow();                  // error: needs a run-time call

int main() {
    ++counter;                               // OK: constinit does not mean const
    return counter;
}
