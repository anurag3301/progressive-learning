// Using an object after its lifetime ended: a pointer into a vector that grew.
#include <cstdio>
#include <vector>

int main() {
    std::vector<int> v = {1, 2, 3};
    int* first = &v[0];
    v.push_back(4);                    // may reallocate: first now dangles
    std::printf("*first = %d\n", *first);
}
