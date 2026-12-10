// cpp20: a unary fold over + has no value for an empty pack. Does not compile.
template <class... Ts> auto sum(Ts... xs) { return (xs + ...); }

int main() { return sum(); }
