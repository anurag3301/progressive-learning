// cpp16: members of a class template are instantiated only when used.
// NoPlus has no operator+, so Box<NoPlus>::twice() cannot compile, but nobody
// calls it unless -DCALL_TWICE is given.
template <typename T>
struct Box {
    T value;
    T get() const { return value; }
    void twice() { value = value + value; }
};

struct NoPlus { int n; };

int main() {
    Box<NoPlus> b{{5}};
#ifdef CALL_TWICE
    b.twice();
#endif
    return b.get().n == 5 ? 0 : 1;
}
