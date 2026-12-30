// cpp21: one function with something to clean up. Compiled, never run.
void open_door();
void close_door();
void work();          // may throw

struct Door {
    Door() { open_door(); }
    ~Door() { close_door(); }
};

void visit() {
    Door d;
    work();
}
