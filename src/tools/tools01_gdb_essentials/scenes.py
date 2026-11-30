"""tools01 scenes. Terminal text is copied from real runs of demo/run.sh on a
small VPS (Ubuntu 24.04, g++ 13.3, gdb 15.1). GDB sessions ran with -batch and
are shown with (gdb) prompts added; the Thread debugging / libthread_db lines
and repeated headers are left out (panels say "shortened"). Addresses differ
per run (ASLR)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge,
    Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip,
    code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, g++ 13.3, gdb 15.1)"
GDB = "gdb session from demo/run.sh  (-batch, prompts added)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, then place it
    under the title, centred."""
    if g.width > w:
        g.scale_to_fit_width(w)
    top = (t.get_bottom()[1] - buff) if t is not None else 3.3
    if g.height > top - bottom:
        g.scale_to_fit_height(top - bottom)
    g.move_to([0, top - g.height / 2, 0])
    return g


def reveal(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  01", 20, BLUE, weight="BOLD")
        big = T("GDB essentials", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3).shift(UP * 1.7)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.5)], GrowFromEdge(bar, LEFT))
        dozen = T("not every command: the dozen that solve most bugs", 26, DIM).next_to(bar, DOWN, buff=0.45)
        self.L(1, FadeIn(dozen, shift=UP * 0.2))
        topics = VGroup(*[chip(s, PURPLE, 20) for s in (
            "break + step", "bt + frame", "print STL types", "watchpoints")]).arrange(RIGHT, buff=0.25)
        topics.next_to(dozen, DOWN, buff=0.4)
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in topics], lag_ratio=0.25, run_time=1.4))
        core = chip("post-mortem: debug a crash from its core file", YELLOW, 24).next_to(topics, DOWN, buff=0.35)
        self.L(3, FadeIn(core, shift=UP * 0.2))
        env = T("small VPS  ·  Ubuntu 24.04  ·  g++ 13.3  ·  gdb 15.1  ·  all output is real", 20, GREEN)
        env.next_to(core, DOWN, buff=0.4)
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- program
TYPES_SRC = ["struct Order {",
             "    std::string customer;",
             "    std::vector<int> items;",
             "    const char* note;",
             "};",
             "struct Stats {",
             "    int by_size[4];  // how many orders had 0, 1, 2, 3 items",
             "    int orders;      // how many orders we counted",
             "};",
             "Stats g_stats;",
             "void count(const Order& o) {",
             "    g_stats.orders++;",
             "    std::size_t n = o.items.size();",
             "    g_stats.by_size[n]++;",
             "}",
             "std::size_t note_length(const Order& o) {",
             "    return std::strlen(o.note);",
             "}"]
MAIN_SRC = ["int main() {",
            "    std::vector<Order> orders = {",
            '        {"ada",   {3, 1},       "leave at door"},',
            '        {"linus", {7, 7, 2, 9}, "ring twice"},',
            '        {"grace", {5},          nullptr},',
            "    };",
            "    std::map<std::string, int> spent;",
            "    for (const Order& o : orders) {",
            "        count(o);",
            "        for (int p : o.items) spent[o.customer] += p;",
            "    }",
            '    std::printf("orders counted: %d (expected %zu)\\n", ...);',
            "    for (const Order& o : orders)",
            '        std::printf("%s: note has %zu chars\\n", ..., note_length(o));',
            "}"]


class Program(Sec):
    SID = "program"

    def body(self):
        t = title("The running example: orders.cpp")
        c = fit(code(TYPES_SRC, 18, head="demo/orders.cpp lines 10-30 (excerpt, bug comments removed)"), t, buff=0.2)
        m = fit(code(MAIN_SRC, 18, head="demo/orders.cpp lines 32-46 (printf arguments shortened)"), t, buff=0.2)
        self.add(t)
        b = hl(VGroup(*c.lines[0:5]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[5:10]))))
        self.L(2, swap(b, hl(VGroup(*c.lines[10:15]))))
        self.L(3, swap(b, hl(VGroup(*c.lines[15:18]))))
        b2 = hl(VGroup(*m.lines[1:5]))
        self.L(4, [FadeOut(c), FadeOut(b), FadeIn(m)], Create(b2))
        q = chip("two bugs: find them with GDB", RED, 22)
        q.move_to(m.get_corner(UP + RIGHT) + LEFT * (q.width / 2 + 0.3) + DOWN * 0.9)
        self.L(5, FadeOut(b2), FadeIn(q, shift=LEFT * 0.2))


# ---------------------------------------------------------------- symptoms
SYM_OUT = ["$ g++ -g -O0 -Wall orders.cpp -o orders",
           "$ ulimit -c unlimited",
           '$ stdbuf -oL ./orders; echo "exit status $?"',
           "orders counted: 4 (expected 3)",
           "ada: note has 13 chars",
           "linus: note has 10 chars",
           "Segmentation fault (core dumped)",
           "exit status 139"]


class Symptoms(Sec):
    SID = "symptoms"

    def body(self):
        t = title("Two symptoms")
        tm = term(SYM_OUT, 22, head=ENV)
        sig = T("139 = 128 + 11      SIGSEGV = signal 11", 26, YELLOW, mono=True)
        buf = chip("stdbuf -oL: line-buffered stdout, so output survives the crash", BLUE, 20)
        g = fit(VGroup(tm, sig, buf).arrange(DOWN, buff=0.4), t)
        reveal(tm, 3)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[3], RED)
        self.L(1, show(tm, 3, 4), Create(b))
        self.L(2, show(tm, 4, 7), swap(b, hl(tm.lines[6], RED)))
        self.L(3, show(tm, 7, 8), swap(b, hl(VGroup(*tm.lines[6:8]), RED)))
        self.L(4, FadeIn(sig, shift=UP * 0.2))
        self.L(5, swap(b, hl(tm.lines[2], BLUE)), FadeIn(buf, shift=UP * 0.2))


# ---------------------------------------------------------------- build
class Build(Sec):
    SID = "build"

    def body(self):
        t = title("Build for debugging")
        src = box("orders.cpp", 2.6, 0.9, BLUE, size=22)
        cc = box("g++ -g -O0", 2.6, 0.9, YELLOW, size=22)
        exe = VGroup(box(".text  (machine code)", 4.4, 0.7, GREEN, size=20),
                     box(".debug_info  .debug_line ...", 4.4, 0.7, PURPLE, size=20)).arrange(DOWN, buff=0)
        exl = T("orders (ELF executable)", 18, DIM).next_to(exe, UP, buff=0.1)
        row = VGroup(src, cc, VGroup(exl, exe)).arrange(RIGHT, buff=0.9)
        tm = term(["$ readelf -S --wide orders | grep -o '\\.debug_[a-z_]*' | tr '\\n' ' '",
                   ".debug_aranges .debug_info .debug_abbrev .debug_line .debug_str",
                   ".debug_line_str .debug_rnglists       # (one line, wrapped here)"], 18, head=ENV)
        note = chip("-g adds sections, it does not change the code", GREEN, 20)
        opt = VGroup(chip("-O0: every variable in memory", BLUE, 20),
                     chip("-Og: optimise, but keep debugging usable", YELLOW, 20)).arrange(RIGHT, buff=0.3)
        g = fit(VGroup(row, tm, note, opt).arrange(DOWN, buff=0.35), t)
        a1, a2 = arrow(src, cc), arrow(cc, exe)
        self.add(t)
        self.L(0, FadeIn(src), GrowArrow(a1), FadeIn(cc))
        self.L(1, GrowArrow(a2), FadeIn(exl), FadeIn(exe[0]), FadeIn(exe[1]))
        self.L(2, FadeIn(tm, shift=UP * 0.2), Indicate(exe[1], color=PURPLE))
        self.L(3, FadeIn(note, shift=UP * 0.2))
        self.L(4, FadeIn(opt[0], shift=UP * 0.2))
        self.L(5, FadeIn(opt[1], shift=UP * 0.2))


# ---------------------------------------------------------------- where is the core
CW_OUT = ["$ ulimit -c",
          "0",
          "$ cat /proc/sys/kernel/core_pattern",
          "|/usr/share/apport/apport -p%p -s%s -c%c -d%d -P%P -u%u -g%g -- %E",
          "$ ls -t /var/lib/apport/coredump | head -1      # name shortened",
          "core._home_..._demo_orders.1000.cc052b1c-...-18d72c7f243b.94934.148630324",
          '$ cp "$(ls -t /var/lib/apport/coredump/core.*orders* | head -1)" core',
          "$ ls -l core",
          "-r-------- 1 anurag anurag 565248 Dec  1 04:06 core"]


class CoreWhere(Sec):
    SID = "core_where"

    def body(self):
        t = title("Where did the core go?")
        tm = term(CW_OUT, 18, head=ENV)
        k = box("kernel", 1.8, 0.8, BLUE, size=22)
        p = box("apport", 1.8, 0.8, YELLOW, size=22, sub="reads core on stdin")
        f = box("/var/lib/apport/coredump/", 4.2, 0.8, GREEN, size=20)
        flow = VGroup(k, p, f).arrange(RIGHT, buff=0.9)
        sd = T("systemd-coredump systems: coredumpctl", 18, DIM)
        g = fit(VGroup(tm, flow, sd).arrange(DOWN, buff=0.35), t)
        a1, a2 = arrow(k, p), arrow(p, f)
        pipe = T("| pipe", 18, YELLOW).next_to(a1, UP, buff=0.05)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[0:2]), RED)
        self.L(1, show(tm, 0, 2), Create(b))
        self.L(2, show(tm, 2, 4), swap(b, hl(tm.lines[2])))
        self.L(3, swap(b, hl(tm.lines[3], YELLOW)), FadeIn(k), GrowArrow(a1), [FadeIn(pipe), FadeIn(p)])
        self.L(4, show(tm, 4, 6), GrowArrow(a2), FadeIn(f), swap(b, hl(tm.lines[5], GREEN)))
        self.L(5, show(tm, 6, 9), FadeIn(sd), swap(b, hl(VGroup(*tm.lines[6:9]), GREEN)))


# ---------------------------------------------------------------- open the core
CO_OUT = ["$ file core                # cut at 120 characters by run.sh, wrapped",
          "core: ELF 64-bit LSB core file, x86-64, version 1 (SYSV),",
          "      SVR4-style, from './orders', real uid: 1000, ...",
          "$ gdb -q ./orders core     # thread-debugging lines omitted",
          "[New LWP 94934]",
          "Core was generated by `./orders'.",
          "Program terminated with signal SIGSEGV, Segmentation fault.",
          "#0  __strlen_avx2_rtm () at ../sysdeps/x86_64/multiarch/strlen-avx2.S:76",
          "warning: 76  ../sysdeps/x86_64/multiarch/strlen-avx2.S: No such file or directory"]


class CoreOpen(Sec):
    SID = "core_open"

    def body(self):
        t = title("Open the core: gdb program core")
        tm = term(CO_OUT, 18, head=ENV)
        snap = chip("memory + registers at the moment of death", BLUE, 20)
        g = fit(VGroup(tm, snap).arrange(DOWN, buff=0.35), t)
        reveal(tm, 3)
        self.add(t)
        b = hl(VGroup(*tm.lines[1:3]))
        self.L(0, FadeIn(tm), Create(b))
        self.L(1, FadeIn(snap, shift=UP * 0.2))
        self.L(2, show(tm, 3, 4), swap(b, hl(tm.lines[3])))
        self.L(3, show(tm, 4, 7), swap(b, hl(tm.lines[6], RED)))
        self.L(4, show(tm, 7, 8), swap(b, hl(tm.lines[7], YELLOW)))
        self.L(5, show(tm, 8, 9), swap(b, hl(tm.lines[8], DIM)))


# ---------------------------------------------------------------- bt
BT_OUT = ["(gdb) bt",
          "#0  __strlen_avx2_rtm () at ../sysdeps/x86_64/multiarch/strlen-avx2.S:76",
          "#1  0x000062f4beb9b56e in note_length (o=...) at orders.cpp:29",
          "#2  0x000062f4beb9ba61 in main () at orders.cpp:45",
          "(gdb) p $_siginfo._sifields._sigfault.si_addr",
          "$1 = (void *) 0x0"]


class Bt(Sec):
    SID = "bt"

    def body(self):
        t = title("bt: the backtrace")
        tm = term(BT_OUT, 19, head=GDB)
        st = VGroup(box("#0  strlen  (glibc)", 4.2, 0.7, RED, size=20),
                    box("#1  note_length  :29", 4.2, 0.7, YELLOW, size=20),
                    box("#2  main  :45", 4.2, 0.7, BLUE, size=20)).arrange(DOWN, buff=0.08)
        sl = T("call stack, innermost on top", 18, DIM).next_to(st, UP, buff=0.1)
        ret = chip("hex = return address in that frame", PURPLE, 20)
        side = VGroup(VGroup(sl, st), ret).arrange(RIGHT, buff=0.6)
        g = fit(VGroup(tm, side).arrange(DOWN, buff=0.4), t)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 4), FadeIn(sl), LaggedStart(*[FadeIn(x, shift=DOWN * 0.2) for x in st], lag_ratio=0.3, run_time=1.2))
        b = hl(tm.lines[1], RED)
        self.L(2, Create(b), swap(b, hl(VGroup(*tm.lines[1:4]), YELLOW)))
        self.L(3, Indicate(st, color=YELLOW))
        b2 = VGroup(hl(tm.lines[2], PURPLE, buff=0.03))
        self.L(4, FadeOut(b), Create(b2), FadeIn(ret, shift=LEFT * 0.2))
        self.L(5, FadeOut(b2), show(tm, 4, 6), Create(hl(tm.lines[5], RED)))


# ---------------------------------------------------------------- frame
FR_OUT = ["(gdb) frame 1",
          "#1  0x000062f4beb9b56e in note_length (o=...) at orders.cpp:29",
          "29      return std::strlen(o.note);         // bug 2: note can be null",
          "(gdb) info args                            # long line wrapped",
          'o = @0x62f4bf671390: {customer = "grace",',
          "    items = std::vector of length 1, capacity 1 = {5}, note = 0x0}",
          "(gdb) up",
          "#2  0x000062f4beb9ba61 in main () at orders.cpp:45",
          '45          std::printf("%s: note has %zu chars\\n", ...   # shortened']


class Frame(Sec):
    SID = "frame"

    def body(self):
        t = title("frame, up, down: walk the stack")
        tm = term(FR_OUT, 19, head=GDB)
        bug = chip("bug 2: strlen(nullptr) is undefined behaviour", RED, 22)
        g = fit(VGroup(tm, bug).arrange(DOWN, buff=0.35), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[0:3]))
        self.L(1, show(tm, 0, 3), Create(b))
        self.L(2, show(tm, 3, 4), swap(b, hl(tm.lines[3])))
        self.L(3, show(tm, 4, 6), swap(b, hl(VGroup(*tm.lines[4:6]), YELLOW)))
        self.L(4, FadeIn(bug, shift=UP * 0.2), swap(b, hl(tm.lines[5], RED)))
        self.L(5, show(tm, 6, 9), swap(b, hl(VGroup(*tm.lines[6:9]), BLUE)))


# ---------------------------------------------------------------- STL
STL_OUT = ["(gdb) p orders[2].customer",
           '$4 = "grace"',
           "(gdb) p orders[0]                          # long line wrapped",
           '$5 = {customer = "ada", items = std::vector of length 2, capacity 2 = {3, 1},',
           '  note = 0x62f4beba0008 "leave at door"}',
           "(gdb) p spent",
           '$6 = std::map with 3 elements = {["ada"] = 4, ["grace"] = 5, ["linus"] = 25}',
           "(gdb) p orders.size()",
           "$7 = 3",
           "(gdb) p spent.size()",
           "$8 = 3"]


class Stl(Sec):
    SID = "stl"

    def body(self):
        t = title("Printing standard library types")
        tm = term(STL_OUT, 19, head=GDB + "  (frame 2, main)")
        xm = chip("xmethods: Python reimplements size() etc., no code runs", PURPLE, 20)
        g = fit(VGroup(tm, xm).arrange(DOWN, buff=0.35), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[0:2]))
        self.L(1, show(tm, 0, 2), Create(b))
        self.L(2, show(tm, 2, 5), swap(b, hl(VGroup(*tm.lines[3:5]), GREEN)))
        self.L(3, show(tm, 5, 7), swap(b, hl(tm.lines[6], GREEN)))
        self.L(4, show(tm, 7, 11), swap(b, hl(VGroup(*tm.lines[7:11]), YELLOW)))
        self.L(5, FadeIn(xm, shift=UP * 0.2))


# ---------------------------------------------------------------- raw
RAW_OUT = ["(gdb) p /r spent        # shortened: template arguments cut, wrapped",
           "$1 = {_M_t = {_M_impl = {<std::allocator<std::_Rb_tree_node<...>>> = {...},",
           "  <std::_Rb_tree_key_compare<std::less<std::__cxx11::basic_string<...>>>> = {...},",
           "  <std::_Rb_tree_header> = {_M_header = {_M_color = std::_S_red,",
           "    _M_parent = 0x62f4bf6714e0, _M_left = 0x62f4bf671440,",
           "    _M_right = 0x62f4bf671490}, _M_node_count = 3}, <No data fields>}}}",
           "(gdb) p sizeof(spent)",
           "$2 = 48"]


class Raw(Sec):
    SID = "raw"

    def body(self):
        t = title("Pretty printers, and print /r")
        al = term(["$ ls /usr/share/gdb/auto-load/usr/lib/x86_64-linux-gnu/ | grep stdc",
                   "libstdc++.so.6.0.33-gdb.py"], 18, head=ENV)
        tm = term(RAW_OUT, 18, head=GDB)
        chk = chip("raw internals by default? the printers did not load", YELLOW, 20)
        g = fit(VGroup(al, tm, chk).arrange(DOWN, buff=0.3), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, 0.3)
        b = hl(al.lines[1], GREEN)
        self.L(1, FadeIn(al), Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 1), swap(b, hl(tm.lines[0])))
        self.L(3, show(tm, 1, 6), swap(b, hl(VGroup(*tm.lines[3:6]), PURPLE)))
        self.L(4, show(tm, 6, 8), swap(b, hl(tm.lines[7], BLUE)))
        self.L(5, FadeOut(b), FadeIn(chk, shift=UP * 0.2))


# ---------------------------------------------------------------- breakpoints
BP_OUT = ["(gdb) break count",
          "Breakpoint 1 at 0x24f9: file orders.cpp, line 23.",
          "(gdb) run",
          "Breakpoint 1, count (o=...) at orders.cpp:23",
          "23      g_stats.orders++;",
          "(gdb) bt",
          "#0  count (o=...) at orders.cpp:23",
          "#1  0x00005555555568fa in main () at orders.cpp:40",
          "(gdb) p o.customer",
          '$1 = "ada"',
          "(gdb) p o.items",
          "$2 = std::vector of length 2, capacity 2 = {3, 1}"]


class Breakpoints(Sec):
    SID = "breakpoints"

    def body(self):
        t = title("Breakpoints: stop at a place in the code")
        tm = term(BP_OUT, 18, head="$ gdb -q ./orders      " + GDB)
        forms = VGroup(*[chip(s, BLUE, 20) for s in ("break count", "break orders.cpp:25", "break *0x5555555564f9")])
        forms.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        row = VGroup(tm, forms).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        g = fit(row, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[0:2]))
        self.L(1, show(tm, 0, 2), Create(b))
        self.L(2, show(tm, 2, 5), swap(b, hl(VGroup(*tm.lines[3:5]), YELLOW)))
        self.L(3, show(tm, 5, 8), swap(b, hl(tm.lines[7])))
        self.L(4, show(tm, 8, 12), swap(b, hl(VGroup(*tm.lines[8:12]), GREEN)))
        self.L(5, FadeOut(b), LaggedStart(*[FadeIn(f, shift=LEFT * 0.2) for f in forms], lag_ratio=0.3, run_time=1.2))


# ---------------------------------------------------------------- stepping
ST_OUT = ["(gdb) next",
          "24      std::size_t n = o.items.size();",
          "(gdb) next",
          "25      g_stats.by_size[n]++;               // bug 1: n can be 4",
          "(gdb) p n",
          "$3 = 2",
          "(gdb) finish                                # batch output",
          "main () at orders.cpp:41",
          "41          for (int p : o.items) spent[o.customer] += p;",
          "(gdb) info breakpoints                      # address column cut",
          "Num     Type           Disp Enb  What",
          "1       breakpoint     keep y    in count(Order const&) at orders.cpp:23",
          "        breakpoint already hit 1 time"]


class Stepping(Sec):
    SID = "stepping"

    def body(self):
        t = title("next, step, finish, continue")
        tm = term(ST_OUT, 18, head=GDB)
        cmds = VGroup(*[VGroup(T(a, 22, YELLOW, mono=True), T(d, 18, DIM)).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
                        for a, d in (("next", "run this line,\ncalls included"),
                                     ("step", "go into the call"),
                                     ("finish", "run to return"),
                                     ("continue", "run to next stop"))]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        row = VGroup(tm, cmds).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        g = fit(row, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[0:2]))
        self.L(1, show(tm, 0, 2), Create(b), FadeIn(cmds[0]))
        self.L(2, FadeIn(cmds[1], shift=LEFT * 0.2))
        self.L(3, show(tm, 2, 6), swap(b, hl(VGroup(*tm.lines[4:6]), GREEN)))
        self.L(4, show(tm, 6, 9), swap(b, hl(VGroup(*tm.lines[6:9]))), FadeIn(cmds[2]))
        self.L(5, show(tm, 9, 13), swap(b, hl(VGroup(*tm.lines[9:13]))), FadeIn(cmds[3]))


# ---------------------------------------------------------------- conditional
CB_OUT = ["(gdb) delete",
          "(gdb) break orders.cpp:25 if n == 4",
          "Breakpoint 2 at 0x55555555651c: file orders.cpp, line 25.",
          "(gdb) continue",
          "Breakpoint 2, count (o=...) at orders.cpp:25",
          "25      g_stats.by_size[n]++;               // bug 1: n can be 4",
          "(gdb) p n",
          "$4 = 4",
          "(gdb) p o.customer",
          '$5 = "linus"']


class Conditional(Sec):
    SID = "conditional"

    def body(self):
        t = title("Conditional breakpoints")
        tm = term(CB_OUT, 19, head=GDB)
        arr = cells(["[0]", "[1]", "[2]", "[3]"], w=0.9, h=0.6, color=BLUE, size=18)
        past = cells(["[4]"], w=0.9, h=0.6, color=RED, size=18).next_to(arr, RIGHT, buff=0)
        al = T("int by_size[4];", 20, FG, mono=True)
        bug = T("bug 1: index 4 is one past the end", 22, RED)
        pic = VGroup(al, VGroup(arr, past), bug).arrange(RIGHT, buff=0.4)
        cost = chip("evaluated by GDB at every hit: slower program, no effort for you", DIM, 18)
        g = fit(VGroup(tm, pic, cost).arrange(DOWN, buff=0.35), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(tm.lines[1], YELLOW)
        self.L(1, show(tm, 0, 3), Create(b))
        self.L(2, show(tm, 3, 8), swap(b, hl(VGroup(*tm.lines[6:8]), YELLOW)))
        self.L(3, show(tm, 8, 10), swap(b, hl(tm.lines[9])))
        self.L(4, FadeOut(b), FadeIn(al), FadeIn(arr), [FadeIn(past), FadeIn(bug)])
        self.L(5, FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- watchpoint idea
class WatchIdea(Sec):
    SID = "watch_idea"

    def body(self):
        t = title("Watchpoints: stop when data changes")
        q = T("g_stats.orders is wrong. Who wrote it?", 28, YELLOW)
        bp = chip("breakpoint: a place in the code", BLUE, 22)
        wp = chip("watchpoint: a piece of data", GREEN, 22)
        kinds = VGroup(bp, wp).arrange(RIGHT, buff=0.5)
        regs = VGroup(*[box(f"DR{i}", 1.3, 0.6, PURPLE, size=20) for i in range(4)]).arrange(RIGHT, buff=0.12)
        cpu = VGroup(T("CPU debug registers (x86)", 18, DIM), regs).arrange(DOWN, buff=0.1)
        mem = box("&g_stats.orders", 3.4, 0.8, GREEN, size=20, sub="4 bytes")
        pic = VGroup(cpu, mem).arrange(RIGHT, buff=1.4)
        flow = T("write hits address -> debug exception -> kernel -> GDB: old vs new", 20, FG)
        sw = chip("too big for the registers? software watchpoint: single-steps, very slow", RED, 18)
        g = fit(VGroup(q, kinds, pic, flow, sw).arrange(DOWN, buff=0.32), t)
        a = arrow(regs[0], mem, color=GREEN)
        self.add(t)
        self.L(0, FadeIn(q, shift=UP * 0.2))
        self.L(1, FadeIn(bp), FadeIn(wp))
        self.L(2, FadeIn(cpu), FadeIn(mem), GrowArrow(a))
        self.L(3, Indicate(regs, color=PURPLE))
        self.L(4, FadeIn(flow, shift=UP * 0.2))
        self.L(5, FadeIn(sw, shift=UP * 0.2))


# ---------------------------------------------------------------- watchpoint run
WA = ["(gdb) break main",
      "(gdb) run",
      "Breakpoint 1, main () at orders.cpp:32",
      "(gdb) watch g_stats.orders",
      "Hardware watchpoint 2: g_stats.orders",
      "(gdb) continue",
      "Old value = 0",
      "New value = 1",
      "count (o=...) at orders.cpp:24"]
WB = ["(gdb) continue",
      "Old value = 1",
      "New value = 2",
      "count (o=...) at orders.cpp:24",
      "(gdb) continue",
      "Old value = 2",
      "New value = 3",
      "count (o=...) at orders.cpp:26",
      "26      }"]


class WatchRun(Sec):
    SID = "watch_run"

    def body(self):
        t = title("watch g_stats.orders")
        a = term(WA, 19, head=GDB + " (shortened)")
        b_ = term(WB, 19, head="(continued)")
        row = VGroup(a, b_).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        src = code(["23      g_stats.orders++;",
                    "24      std::size_t n = o.items.size();",
                    "25      g_stats.by_size[n]++;",
                    "26  }"], 18, head="demo/orders.cpp, count()  (line numbers added)", language="text")
        g = fit(VGroup(row, src).arrange(DOWN, buff=0.3), t)
        reveal(a, 0)
        reveal(b_, 0)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b_), show(a, 0, 5))
        h = hl(VGroup(*a.lines[6:9]), GREEN)
        self.L(1, show(a, 5, 9), Create(h), FadeIn(src))
        hs = hl(src.lines[1], YELLOW)
        self.L(2, swap(h, hl(a.lines[8], YELLOW)), Create(hs))
        self.L(3, show(b_, 0, 4), swap(h, hl(VGroup(*b_.lines[1:4]), GREEN)))
        self.L(4, show(b_, 4, 9), swap(h, hl(VGroup(*b_.lines[5:9]), RED)), swap(hs, hl(src.lines[3], RED)))
        self.L(5, swap(hs, hl(src.lines[2], RED)), Indicate(src.lines[2], color=RED))


# ---------------------------------------------------------------- watch memory
WM_OUT = ["(gdb) p n",
          "$1 = 4",
          "(gdb) p &g_stats.by_size[n]",
          "$2 = (int *) 0x55555555f040 <g_stats+16>",
          "(gdb) p &g_stats.orders",
          "$3 = (int *) 0x55555555f040 <g_stats+16>",
          "(gdb) x/5dw &g_stats",
          "0x55555555f030 <g_stats>:     0   0   1   0",
          "0x55555555f040 <g_stats+16>:  3"]


class WatchMem(Sec):
    SID = "watch_mem"

    def body(self):
        t = title("One past the end is the next field")
        tm = term(WM_OUT, 19, head=GDB + "  (stopped at line 26)")
        vals = cells(["0", "0", "1", "0"], w=1.0, h=0.7, color=BLUE, size=22)
        orders = cells(["3"], w=1.4, h=0.7, color=RED, size=22).next_to(vals, RIGHT, buff=0)
        lab = VGroup(*[T(f"by_size[{i}]", 14, DIM, mono=True).next_to(vals[i], UP, buff=0.08) for i in range(4)])
        lo = T("orders", 14, RED, mono=True).next_to(orders, UP, buff=0.08)
        offs = VGroup(*[T(f"+{4 * i}", 14, DIM, mono=True).next_to(vals[i], DOWN, buff=0.08) for i in range(4)],
                      T("+16", 14, RED, mono=True).next_to(orders, DOWN, buff=0.08))
        mem = VGroup(vals, orders, lab, lo, offs)
        ub = chip("undefined behaviour: this is what g++ -O0 happened to do", YELLOW, 20)
        g = fit(VGroup(tm, mem, ub).arrange(DOWN, buff=0.35), t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(VGroup(*tm.lines[2:4]))
        self.L(1, show(tm, 0, 4), Create(b))
        self.L(2, show(tm, 4, 6), swap(b, VGroup(hl(tm.lines[3], RED), hl(tm.lines[5], RED))))
        self.L(3, show(tm, 6, 9), swap(b, hl(VGroup(*tm.lines[7:9]), YELLOW)), FadeIn(mem))
        self.L(4, FadeOut(b), Indicate(orders, color=RED))
        self.L(5, FadeIn(ub, shift=UP * 0.2))


# ---------------------------------------------------------------- optimized
O2_OUT = ["$ g++ -g -O2 -Wall orders.cpp -o orders_o2 && gdb -q ./orders_o2",
          "(gdb) break count",
          "Breakpoint 1 at 0x16b1: count. (2 locations)",
          "(gdb) run",
          "Breakpoint 1.1, count (o=...) at orders.cpp:24",
          "(gdb) info args                          # shortened",
          'o = @0x55555556c310: {customer = "ada", items = std::vector of length 2, ...',
          "(gdb) p n",
          "$1 = <optimized out>"]
NG_OUT = ["$ g++ -O0 orders.cpp -o orders_nog && gdb -q ./orders_nog",
          "(gdb) break count",
          "Breakpoint 1 at 0x24f1",
          "(gdb) run",
          "Breakpoint 1, 0x00005555555564f1 in count(Order const&) ()",
          "(gdb) p o",
          'No symbol "o" in current context.']


class Optimized(Sec):
    SID = "optimized"

    def body(self):
        t = title("Optimized builds, and builds without -g")
        a = term(O2_OUT, 18, head=GDB)
        b_ = term(NG_OUT, 18, head=GDB)
        tip = chip("debug: -g -Og (or -O0)    release: -g, then split the debug info off", GREEN, 20)
        g = fit(VGroup(a, b_, tip).arrange(DOWN, buff=0.25), t)
        reveal(a, 0)
        reveal(b_, 0)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b_))
        h = hl(a.lines[2], YELLOW)
        self.L(1, show(a, 0, 5), Create(h))
        self.L(2, show(a, 5, 9), swap(h, hl(a.lines[8], RED)))
        self.L(3, show(b_, 0, 7), swap(h, VGroup(hl(b_.lines[4], RED), hl(b_.lines[6], RED))))
        self.L(4, FadeOut(h), FadeIn(tip, shift=UP * 0.2))
        self.L(5, Indicate(tip, color=GREEN))


# ---------------------------------------------------------------- attach
AT_OUT = ["$ cat /proc/sys/kernel/yama/ptrace_scope",
          "1",
          "$ sleep 30 &",
          "$ gdb -q -batch -p 95049                     # shortened",
          "Could not attach to process.  If your uid matches the uid of the target",
          "process, check the setting of /proc/sys/kernel/yama/ptrace_scope, or try",
          "again as the root user.  For more details, see /etc/sysctl.d/10-ptrace.conf"]


class Attach(Sec):
    SID = "attach"

    def body(self):
        t = title("Attaching: gdb -p PID")
        tm = term(AT_OUT, 18, head=ENV)
        sh = box("sh", 1.6, 0.7, BLUE, size=22)
        sl = box("sleep", 1.8, 0.7, GREEN, size=22)
        gd = box("gdb", 1.8, 0.7, YELLOW, size=22)
        kids = VGroup(gd, sl).arrange(RIGHT, buff=2.2)
        tree = VGroup(sh, kids).arrange(DOWN, buff=0.7)
        rule = T("ptrace_scope = 1: only trace your own descendants", 20, FG)
        fixes = chip("start it under gdb  ·  sudo  ·  setcap cap_sys_ptrace on gdb", GREEN, 18)
        right = VGroup(tree, rule).arrange(DOWN, buff=0.3)
        g = fit(VGroup(tm, right, fixes).arrange(DOWN, buff=0.3), t)
        e1, e2 = arrow(sh, gd, how="down"), arrow(sh, sl, how="down")
        no = arrow(gd, sl, color=RED)
        x = T("x", 28, RED, weight="BOLD").next_to(no, UP, buff=0.05)
        reveal(tm, 2)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 2, 4))
        b = hl(VGroup(*tm.lines[4:7]), RED)
        self.L(1, show(tm, 4, 7), Create(b))
        self.L(2, swap(b, hl(VGroup(*tm.lines[0:2]), YELLOW)), FadeIn(rule))
        self.L(3, FadeOut(b), FadeIn(sh), [GrowArrow(e1), GrowArrow(e2)], [FadeIn(gd), FadeIn(sl), GrowArrow(no), FadeIn(x)])
        self.L(4, FadeIn(fixes, shift=UP * 0.2))


# ---------------------------------------------------------------- workflow
class Workflow(Sec):
    SID = "workflow"

    def body(self):
        t = title("The workflow")
        build = chip("build: -g  (and -Og or -O0)", BLUE, 22)
        crash = VGroup(T("it crashed", 24, RED, weight="BOLD"),
                       T("find the core (ulimit -c, core_pattern)\ngdb ./prog core\nbt\nframe N  /  up  /  down\np var    p /r var", 20, FG, mono=True)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        wrong = VGroup(T("it does the wrong thing", 24, YELLOW, weight="BOLD"),
                       T("gdb ./prog\nbreak f   break file:line\nrun   next   step\nfinish   continue", 20, FG, mono=True)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        cols = VGroup(crash, wrong).arrange(RIGHT, buff=1.2, aligned_edge=UP)
        special = VGroup(chip("needs one input: break ... if cond", PURPLE, 18),
                         chip("value goes wrong: watch expr", GREEN, 18)).arrange(RIGHT, buff=0.3)
        short = T("short forms:  b  c  n  s  p  bt        tui enable  (or Ctrl-X A)", 20, DIM, mono=True)
        g = fit(VGroup(build, cols, special, short).arrange(DOWN, buff=0.35), t)
        self.add(t)
        self.L(0, FadeIn(build, shift=UP * 0.2))
        self.L(1, FadeIn(crash, shift=UP * 0.2))
        self.L(2, FadeIn(wrong, shift=UP * 0.2))
        self.L(3, LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in special], lag_ratio=0.4, run_time=1.2))
        self.L(4, FadeIn(short, shift=UP * 0.2))
        self.L(5, Indicate(short, color=YELLOW))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("-g", "debug info, same code; optimisation hides variables", YELLOW),
                ("core file", "snapshot of a dead process: ulimit -c, core_pattern", RED),
                ("bt / frame", "the call stack, and each function's variables", BLUE),
                ("pretty printers", "readable vector, string, map;  p /r for raw", PURPLE),
                ("watch", "debug registers stop on the exact write", GREEN)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 3.0, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  tools02: perf and flame graphs", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4), t, buff=0.35)
        self.add(t)
        for i in range(5):
            self.L(i, FadeIn(g[i], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
