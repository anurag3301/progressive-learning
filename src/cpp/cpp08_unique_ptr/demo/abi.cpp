// Is unique_ptr free? Compare what the caller does with a raw pointer and with a
// unique_ptr passed by value. take_* are defined in another file, so the call stays.
#include <memory>

void take_raw(int* p);
void take_up(std::unique_ptr<int> p);

void call_raw(int* p) { take_raw(p); }
void call_up(std::unique_ptr<int> p) { take_up(std::move(p)); }
