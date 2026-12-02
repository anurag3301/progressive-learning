// cpp12: multiple inheritance gives an object two vptrs and needs thunks.
#include <cstdio>

struct Drawable { virtual void draw() const; long d = 1; };
struct Named    { virtual const char* label() const; long n = 2; };

struct Icon : Drawable, Named {
    void draw() const override;
    const char* label() const override;
    long i = 3;
};

void Drawable::draw() const {}
const char* Named::label() const { return "named"; }
void Icon::draw() const { std::printf("Icon::draw\n"); }
const char* Icon::label() const { return "icon"; }

int main() {
    Icon ic;
    const Drawable* pd = &ic;
    const Named* pn = &ic;
    std::printf("sizeof(Icon) = %zu\n", sizeof(Icon));
    std::printf("&ic = %p\n(Drawable*)&ic = %p\n(Named*)&ic = %p\n", (void*)&ic, (void*)pd, (void*)pn);
    pd->draw();
    std::printf("pn->label() = %s\n", pn->label());
}
