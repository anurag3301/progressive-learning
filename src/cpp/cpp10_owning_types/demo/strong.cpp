// strong.cpp: basic vs strong exception guarantee for "reopen the log file".
#include "unique_fd.h"
#include <cstdio>
#include <string>

class Log {
public:
    explicit Log(std::string p)
        : fd_(open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND)), path_(std::move(p)) {}

    void reopen_basic(const std::string& p) {    // basic guarantee only
        fd_.reset();                             // old file closed first
        path_ = p;
        fd_ = open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND);   // may throw
    }
    void reopen_strong(const std::string& p) {   // strong guarantee
        UniqueFd nf = open_fd(p.c_str(), O_WRONLY | O_CREAT | O_APPEND);  // may throw
        std::string np = p;                                               // may throw
        fd_ = std::move(nf);                     // commit: noexcept from here on
        path_ = std::move(np);
    }
    void show(const char* when) const {
        std::printf("%-22s fd=%d path=%s\n", when, fd_.get(), path_.c_str());
    }

private:
    UniqueFd fd_;
    std::string path_;
};

int main() {
    Log a("app.log");
    a.show("start:");
    try { a.reopen_basic("/no/such/dir/app.log"); }
    catch (const std::exception& e) { std::printf("  threw: %s\n", e.what()); }
    a.show("after reopen_basic:");

    Log b("app.log");
    b.show("start:");
    try { b.reopen_strong("/no/such/dir/app.log"); }
    catch (const std::exception& e) { std::printf("  threw: %s\n", e.what()); }
    b.show("after reopen_strong:");
    b.reopen_strong("app2.log");
    b.show("reopen_strong ok:");
}
