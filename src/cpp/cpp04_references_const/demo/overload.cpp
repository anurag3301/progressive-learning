#include <cstdio>

class Buffer {
    int data[4] = {10, 20, 30, 40};
public:
    int& operator[](int i) {
        std::puts("non-const operator[]");
        return data[i];
    }
    const int& operator[](int i) const {
        std::puts("const operator[]");
        return data[i];
    }
};

void print(const Buffer& b) { std::printf("b[1] = %d\n", b[1]); }

int main() {
    Buffer b;
    b[1] = 99;          // picks the non-const overload
    print(b);           // inside print, b is const
}
