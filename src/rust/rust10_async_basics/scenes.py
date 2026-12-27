"""rust10 scenes. Terminal panels are copied from demo/out.txt (the real run of demo/run.sh on a
small VPS: Ubuntu 24.04, rustc 1.75); code panels are excerpts read from the demo files unless
the header says hand-written. Timelines are drawn from the real output of ./two."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def cmd(prefix):
    """The first command of demo/out.txt that starts with prefix, plus its output."""
    k = next(i for i, l in enumerate(OUT) if l.startswith("$ " + prefix))
    res = [OUT[k]]
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res[-1].strip() == "":
        res.pop()
    return res


def part(name, a, b, dedent=0):
    """Lines of a demo file from the first one containing a to the next one containing b."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    j = next(k for k in range(i, len(ls)) if b in ls[k])
    return [l[dedent:] for l in ls[i:j + 1]]


def item(name, a, dedent=0):
    """A whole block: from the line containing a to the closing brace at the same indent."""
    ls = Path("demo/" + name).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(ls) if a in l)
    ind = ls[i][:len(ls[i]) - len(ls[i].lstrip())]
    j = next(k for k in range(i + 1, len(ls)) if ls[k].startswith(ind + "}"))
    return [l[dedent:] for l in ls[i:j + 1]]


def rs(lines, name, size=18, note=" (excerpt)"):
    return code(lines, size, head=f"demo/{name}{note}", language="rust")


def tm(lines, size=18, head=ENV):
    return term(lines, size, head=head)


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def events(prefix):
    """[(ms, task, what)] from the output of ./two."""
    return [(int(m[1]), m[2], m[3]) for l in cmd(prefix) if (m := re.match(r"\s*(\d+) ms  ([AB]): (.*)", l))]


def timeline(prefix, busy=False, scale=0.0165):
    """Two lanes, A and B: one bar per wait, drawn from the real output."""
    ev = events(prefix)
    g = VGroup()
    for lane, (n, col) in enumerate((("A", BLUE), ("B", GREEN))):
        y = -lane * 0.75
        g.add(T(n, 24, col, weight="BOLD").move_to([-0.5, y, 0]))
        e = [x for x in ev if x[1] == n]
        for (a, _, what), (b, _, _) in zip(e, e[1:]):
            r = Rectangle(width=(b - a) * scale - 0.05, height=0.5, color=RED if busy else col,
                          fill_color=RED if busy else col, fill_opacity=0.65 if busy else 0.25, stroke_width=2)
            r.move_to([(a + b) / 2 * scale, y, 0])
            g.add(VGroup(r, T("blocks" if busy else "waits", 16, FG).move_to(r)))
    ax = Line([0, -1.2, 0], [500 * scale + 0.2, -1.2, 0], color=DIM, stroke_width=3)
    g.add(ax)
    for ms in range(0, 501, 100):
        g.add(T(f"{ms}", 15, DIM).move_to([ms * scale, -1.42, 0]))
    g.add(T("ms", 15, DIM).move_to([500 * scale + 0.55, -1.42, 0]))
    return g


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  10", 20, BLUE, weight="BOLD")
        big = T("async Rust basics", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        a = tm(cmd("./many tasks 100000"), 18)
        w = chip("for programs that mostly wait", GREEN, 21)
        l = row(box("the language", 4.2, 0.85, BLUE, size=21, sub="async, await, Future"), box("not included", 4.2, 0.85, RED, size=21, sub="the executor"), buff=0.5)
        n = chip("mini.rs: our own executor, fewer than 90 lines, std only", YELLOW, 21)
        env = T("small VPS  ·  rustc 1.75  ·  all output is real", 20, GREEN)
        tp = row(*[chip(s, PURPLE, 20) for s in ("Future", "poll", "Waker", "executor")], buff=0.3)
        fit(stack(kick, big, bar, a, w, l, n, tp, env, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT), FadeIn(a))
        self.L(1, up(w))
        self.L(2, up(l[0]), 1.5, up(l[1]))
        self.L(3, up(n))
        self.L(4, LaggedStart(*[up(x) for x in tp], lag_ratio=0.3, run_time=1.6))
        self.L(5, up(env))


class Why(Sec):
    SID = "why"

    def body(self):
        t = title("Many connections, mostly waiting")
        c = VGroup(*[Rectangle(width=0.32, height=0.32, color=DIM, fill_color=GREEN if i in (7, 23, 31) else DIM,
                               fill_opacity=0.8 if i in (7, 23, 31) else 0.15, stroke_width=1.5) for i in range(40)]).arrange_in_grid(rows=2, buff=0.12)
        cl = T("connections: green = has data right now", 17, DIM)
        g = VGroup(box("one thread each", 11.0, 0.85, BLUE, size=22, sub="simple code, but a stack and a context switch per connection"),
                   box("one thread + epoll", 11.0, 0.85, PURPLE, size=22, sub="cheap, but you write the state machine"),
                   box("async", 11.0, 0.85, GREEN, size=22, sub="you write the first, the compiler builds the second")).arrange(DOWN, buff=0.25)
        n = chip("waiting: async        calculating: threads", YELLOW, 22)
        fit(stack(c, cl, g, n, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(cl))
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3, up(g[2]))
        self.L(4, up(n))


# ---------------------------------------------------------------- lazy futures
class Lazy(Sec):
    SID = "lazy"

    def body(self):
        t = title("A future does nothing by itself")
        l = item("lazy.rs", "async fn launch")
        m = part("lazy.rs", "let mut fut = pin!", "nothing has run yet", 4) + ["// ..."] + part("lazy.rs", "let state = fut", "let state = fut", 8)
        left = stack(rs(l, "lazy.rs", 18), rs(m, "lazy.rs", 18), buff=0.3, aligned_edge=LEFT)
        o = tm(["$ ./lazy"] + cmd("rustc -O --edition 2021 lazy.rs")[1:], 19)
        fit(row(left, o, buff=0.4, aligned_edge=UP))
        for x in o.lines[1:]:
            x.set_opacity(0)

        def show(a, b):
            return VGroup(*o.lines[a:b]).animate.set_opacity(1)

        ol = ["$"] + cmd("rustc -O --edition 2021 lazy.rs")[1:]
        p2, p3 = at(ol, "poll number 2"), at(ol, "poll number 3")
        self.add(t)
        self.L(0, FadeIn(left[0]))
        self.L(1, FadeIn(left[1]), FadeIn(o), show(1, 2))
        self.L(2, Create(h := hl(left[1].lines[0])))
        self.L(3, Transform(h, hl(left[1].lines[3], GREEN)))
        self.L(4, FadeOut(h), show(2, p2), 1.8, show(p2, p3))
        self.L(5, show(p3, len(ol)))


class NoAwait(Sec):
    SID = "noawait"

    def body(self):
        t = title("The forgotten .await")
        c = rs(item("noawait.rs", "async fn save") + item("noawait.rs", "async fn handler"), "noawait.rs", 20)
        n = chip("JavaScript: starts at once        Rust: created and thrown away", YELLOW, 20)
        l = cmd("rustc --edition 2021 noawait.rs")
        o = tm([x for x in l if "warning emitted" not in x and x.strip()], 18, SHORT)
        fit(stack(c, n, o, buff=0.35))
        i = at(item("noawait.rs", "async fn save") + item("noawait.rs", "async fn handler"), "no .await")
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[i], RED)))
        self.L(1, FadeOut(h), up(n))
        self.L(2, FadeIn(o))
        self.L(3, Create(hl(o.lines[1])))


class Trait(Sec):
    SID = "trait"

    def body(self):
        t = title("The Future trait")
        d = code(["pub trait Future {", "    type Output;", "    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;", "}"],
                 17, head="std::future::Future (attributes left out)", language="rust")
        p = row(chip("Poll::Ready(value)", GREEN, 20), chip("Poll::Pending", YELLOW, 20), buff=0.6)
        l = part("lazy.rs", "struct Countdown", "struct Countdown") + item("lazy.rs", "impl Future for Countdown")
        c = rs(l, "lazy.rs", 17)
        n = chip(".await: poll the inner future; if it is Pending, return Pending too", BLUE, 20)
        fit(stack(d, p, c, n, buff=0.22))
        L = lambda s: c.lines[at(l, s)]
        self.add(t)
        self.L(0, FadeIn(d))
        self.L(1, up(p[0]), 1.0, up(p[1]))
        self.L(2, FadeIn(c))
        self.L(3, Create(h := hl(VGroup(*c.lines[at(l, "if self.0"):at(l, "if self.0") + 3]), GREEN)), 0.5, Transform(h, hl(VGroup(L("self.0 -= 1"), L("Poll::Pending")))))
        self.L(4, Transform(h, hl(L("wake_by_ref"), RED)))
        self.L(5, FadeOut(h), up(n))


class Contract(Sec):
    SID = "contract"

    def body(self):
        t = title("The contract")
        f = box("future", 3.6, 1.2, GREEN, size=25, sub="Pending: I will call the waker")
        e = box("executor", 3.6, 1.2, BLUE, size=25, sub="I poll again after the wake")
        r = row(e, f, buff=4.2)
        g = VGroup(box("the waker: clone it, store it, send it to another thread", 11.0, 0.65, PURPLE, size=21),
                   box("everybody waits: no processor time is used", 11.0, 0.65, GREEN, size=21),
                   box("contract broken: the task is never continued, and nobody tells you", 11.0, 0.65, RED, size=21)).arrange(DOWN, buff=0.22)
        fit(stack(r, g, buff=0.75))
        y = r.get_y()
        a, b = e.get_right()[0] + 0.15, f.get_left()[0] - 0.15
        p1 = Line([a, y + 0.3, 0], [b, y + 0.3, 0], color=BLUE, stroke_width=5).add_tip(tip_length=0.18, tip_width=0.18)
        p2 = Line([b, y - 0.3, 0], [a, y - 0.3, 0], color=GREEN, stroke_width=5).add_tip(tip_length=0.18, tip_width=0.18)
        l1 = T("poll(cx with waker)", 17, BLUE, mono=True).next_to(p1, UP, buff=0.1)
        l2 = T("waker.wake()", 17, GREEN, mono=True).next_to(p2, DOWN, buff=0.1)
        self.add(t)
        self.L(0, [FadeIn(e), FadeIn(f)], [Create(p2), FadeIn(l2)])
        self.L(1, [Create(p1), FadeIn(l1)], up(g[0]))
        self.L(2, Indicate(e, color=BLUE))
        self.L(3, up(g[1]))
        self.L(4, up(g[2]))


# ---------------------------------------------------------------- state machine
class State(Sec):
    SID = "state"

    def body(self):
        t = title("A function that can stop in the middle")
        a = code(["async fn session() {", "    let name = read_name().await;", "    let ok = check(&name).await;", "    answer(ok);", "}"],
                 19, head="example (hand-written)", language="rust")
        l = ["enum Session {", "    Start,", "    WaitName  { read: ReadName },", "    WaitCheck { name: String, check: Check },", "    Done,", "}"]
        b = code(l, 19, head="what the compiler builds (simplified, hand-written)", language="rust")
        top = row(a, b, buff=0.45)
        s = row(*[box(x, 2.3, 0.75, c, size=19) for x, c in (("Start", BLUE), ("WaitName", YELLOW), ("WaitCheck", YELLOW), ("Done", GREEN))], buff=0.9)
        n = chip("no stack per task: a waiting task is a value with a known size", GREEN, 20)
        p = chip("check may point to name, in the same value: it must not move.  Pin", PURPLE, 20)
        fit(stack(top, s, n, p, buff=0.42))
        ar = [arrow(s[i], s[i + 1]) for i in range(3)]
        self.add(t)
        self.L(0, FadeIn(a), Create(h := VGroup(hl(a.lines[1]), hl(a.lines[2]))))
        self.L(1, FadeOut(h), FadeIn(b))
        self.L(2, Create(k := hl(VGroup(*b.lines[2:4]))), LaggedStart(*[FadeIn(x) for x in s], *[GrowArrow(x) for x in ar], lag_ratio=0.3, run_time=3.0))
        self.L(3, FadeOut(k), up(n))
        self.L(4, up(p))


class Size(Sec):
    SID = "size"

    def body(self):
        t = title("What lives across an await?")
        l1, l2, l3 = item("size.rs", "async fn one"), item("size.rs", "async fn across"), item("size.rs", "async fn before")
        c = row(stack(rs(l1, "size.rs", 16), rs(l2, "size.rs", 16), buff=0.2, aligned_edge=LEFT), rs(l3, "size.rs", 16), buff=0.4)
        o = tm(["$ ./size"] + cmd("rustc -O --edition 2021 size.rs")[1:], 19)
        n = chip("large buffers: Box, Vec, or end them before the await", GREEN, 20)
        fit(stack(c, o, n, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(o), Create(h := hl(o.lines[1])))
        self.L(1, FadeIn(c[0][0]), Transform(h, hl(o.lines[2])))
        self.L(2, FadeIn(c[0][1]), Transform(h, hl(o.lines[3], RED)))
        self.L(3, FadeIn(c[1]), Transform(h, hl(o.lines[4], GREEN)))
        self.L(4, FadeOut(h), up(n))


# ---------------------------------------------------------------- our executor
class WakerScene(Sec):
    SID = "waker"

    def body(self):
        t = title("mini.rs, part 1: the waker")
        l = part("mini.rs", "type Queue", "type Queue") + item("mini.rs", "struct TaskWaker") + item("mini.rs", "impl Wake for TaskWaker")
        c = rs(l, "mini.rs", 19)
        q = VGroup(T("ready", 20, DIM), *[box(str(i), 0.8, 0.65, BLUE, size=21) for i in (4, 0, 7)]).arrange(RIGHT, buff=0.12)
        w = box("waker of task 2", 3.0, 0.65, PURPLE, size=20)
        two = box("2", 0.8, 0.65, PURPLE, size=21)
        pic = row(q, two, buff=0.12)
        r = row(pic, w, buff=1.2)
        n = chip("Arc + Mutex: a waker may be called from any thread", YELLOW, 20)
        fit(stack(c, r, n, buff=0.4))
        a = arrow(w, two)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[0])), FadeIn(q))
        self.L(2, Transform(h, hl(c.lines[at(l, "push_back")], PURPLE)), FadeIn(w), [GrowArrow(a), FadeIn(two)])
        self.L(3, Transform(h, hl(c.lines[at(l, "impl Wake")], GREEN)))
        self.L(4, FadeOut(h), up(n))


class ExecutorScene(Sec):
    SID = "executor"

    def body(self):
        t = title("mini.rs, part 2: the executor")
        l = item("mini.rs", "pub fn run", 4)
        c = rs(l, "mini.rs", 18)
        fit(c)
        L = lambda a, b=None: VGroup(*c.lines[at(l, a):at(l, b or a) + 1])
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(L("let next", "let Some(task)"))))
        self.L(1, Transform(h, hl(L("let waker"), PURPLE)), 1.0, Transform(h, hl(L("if task.as_mut", "self.tasks.remove"), GREEN)))
        self.L(2, Indicate(L("if task.as_mut"), color=YELLOW))
        self.L(3, Transform(h, hl(L("wait_for_timer"), BLUE)))
        self.L(4, Transform(h, hl(L("let next"), RED)))


class TimerScene(Sec):
    SID = "timer"

    def body(self):
        t = title("mini.rs, part 3: sleep and the reactor")
        l = part("mini.rs", "pub struct Sleep", "pub struct Sleep") + item("mini.rs", "impl Future for Sleep")
        m = item("mini.rs", "fn wait_for_timer")
        a, b = rs(l, "mini.rs", 17), rs(m, "mini.rs", 17)
        n = chip("reactor: here timers and a sleep, in Tokio epoll", GREEN, 20)
        fit(stack(a, b, n, buff=0.25))
        L = lambda x, ls, s, e=None: VGroup(*x.lines[at(ls, s):at(ls, e or s) + 1])
        self.add(t)
        self.L(0, FadeIn(a), Create(h := hl(a.lines[0])))
        self.L(1, Transform(h, hl(L(a, l, "if Instant::now", "Poll::Ready"), GREEN)))
        self.L(2, Transform(h, hl(L(a, l, "SERIAL", "TIMERS"), PURPLE)))
        self.L(3, FadeOut(h), FadeIn(b))
        self.L(4, Create(k := hl(L(b, m, "thread::sleep"), RED)))
        self.L(5, FadeOut(k), up(n))


# ---------------------------------------------------------------- runs
class Two(Sec):
    SID = "two"

    def body(self):
        t = title("Two tasks, one thread")
        l = item("two.rs", "async fn work")
        c = rs(l, "two.rs", 16)
        o = tm(["$ ./two"] + cmd("rustc -O --edition 2021 two.rs")[1:], 17)
        tl = timeline("rustc -O --edition 2021 two.rs")
        st = cmd("strace -f -e")
        assert not any("clone3(" in x for x in st) and sum("nanosleep(" in x for x in st) == 4
        s = tm(["$ strace -f -e trace=clone3,clock_nanosleep ./two"] + [x.split(", 0x")[0] + ", ...) = 0" for x in st[1:5]], 15, SHORT)
        top = row(c, o, buff=0.35)
        fit(stack(top, tl, buff=0.35))
        s.scale_to_fit_width(min(s.width, top.width)).move_to(top)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(o), FadeIn(tl))
        self.L(2, Create(h := hl(o.lines[6], GREEN)))
        self.L(3, Transform(h, hl(o.lines[7], BLUE)))
        self.L(4, [FadeOut(top), FadeOut(h), FadeIn(s)])


class Seq(Sec):
    SID = "seq"

    def body(self):
        t = title("await in sequence is not concurrent")
        c = rs(part("two.rs", 'Some("seq")', "}),", 8), "two.rs", 18)
        o = tm(cmd("./two seq"), 17)
        tl = timeline("./two seq")
        n = chip("several tasks, or a join that polls several futures", GREEN, 20)
        n2 = chip("two independent requests: not one after the other", YELLOW, 20)
        fit(stack(row(c, o, buff=0.4), tl, row(n, n2, buff=0.3), buff=0.32))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(o), FadeIn(tl))
        self.L(2, up(n))
        self.L(3, up(n2))


class Block(Sec):
    SID = "block"

    def body(self):
        t = title("Blocking stops everybody")
        l = item("two.rs", "async fn rude")
        c = rs(l, "two.rs", 15)
        o = tm(cmd("./two block"), 16)
        tl = timeline("./two block", busy=True)
        n = chip("tasks are cooperative: switching happens only at .await", YELLOW, 20)
        n2 = row(chip("big files, long loops: the same", RED, 19), chip("Tokio: spawn_blocking", GREEN, 19), buff=0.4)
        fit(stack(row(c, o, buff=0.3), tl, n, n2, buff=0.23))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[at(l, "thread::sleep")], RED)))
        self.L(1, FadeOut(h), FadeIn(o), FadeIn(tl))
        self.L(2, Create(k := hl(o.lines[-1])))
        self.L(3, FadeOut(k), up(n))
        self.L(4, up(n2[0]))
        self.L(5, up(n2[1]))


class Stuck(Sec):
    SID = "stuck"

    def body(self):
        t = title("Pending without a wake")
        c = rs(part("two.rs", "ex.spawn(std::future::poll_fn", "ex.spawn(std::future::poll_fn", 12), "two.rs", 18)
        o = tm(cmd("./two stuck"), 19)
        n = chip("a real runtime cannot know: the program just hangs", RED, 21)
        q = chip("every Pending: who will call the waker?", YELLOW, 21)
        fit(stack(c, o, n, q, buff=0.42))
        self.add(t)
        self.L(0, FadeIn(c), Create(h := hl(c.lines[0], RED)))
        self.L(1, FadeOut(h), FadeIn(o))
        self.L(2, Create(hl(o.lines[4], RED)))
        self.L(3, up(n))
        self.L(4, up(q))


class Cancel(Sec):
    SID = "cancel"

    def body(self):
        t = title("Dropping a future cancels it")
        l = item("cancel.rs", "async fn transfer")
        c = rs(l, "cancel.rs", 18)
        o = tm(["$ ./cancel"] + cmd("rustc -O --edition 2021 cancel.rs")[1:], 18)
        n = chip("timeouts, select: at every await, what if we never come back?", YELLOW, 20)
        fit(stack(c, o, n, buff=0.35))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(c), Create(h := hl(c.lines[at(l, "pending")])))
        self.L(2, FadeIn(o), Transform(h, hl(o.lines[3], GREEN)))
        self.L(3, Transform(h, hl(c.lines[at(l, "given to B")], RED)))
        self.L(4, FadeOut(h), up(n))


class Send(Sec):
    SID = "send"

    def body(self):
        t = title("future cannot be sent between threads")
        l = item("notsend.rs", "spawn_anywhere(async", 4)
        c = rs(l, "notsend.rs", 17)
        e = cmd("rustc --edition 2021 notsend.rs")
        i, j = at(e, "note: future is not"), at(e, "await occurs here")
        o = tm([e[0], e[1]] + e[i:j + 1], 15, SHORT)
        n = chip("Arc instead of Rc, or end the value before the await", GREEN, 20)
        n2 = chip("the same Send check as for threads: no data races", BLUE, 20)
        fit(stack(c, o, row(n, n2, buff=0.4), buff=0.32))
        ol = [e[0], e[1]] + e[i:j + 1]
        self.add(t)
        self.L(0, FadeIn(o), Create(h := hl(o.lines[1], RED)))
        self.L(1, FadeOut(h), FadeIn(c))
        self.L(2, Create(k := hl(c.lines[at(l, "Rc::new")], RED)))
        self.L(3, Transform(k, VGroup(hl(o.lines[at(ol, "has type")]), hl(o.lines[at(ol, "await occurs")]))), up(n))
        self.L(4, FadeOut(k), up(n2))


class Many(Sec):
    SID = "many"

    def body(self):
        t = title("Tasks and threads", "each one waits one second, measured on a small VPS")
        rows = []
        for p in ("./many tasks 300", "./many threads 300", "./many tasks 100000"):
            m = re.match(r"(\d+) (\w+): ([\d.]+) s, (\d+) thread\(s\), memory \d+ kB -> peak (\d+) kB", cmd(p)[1])
            rows.append((f"{int(m[1]):,} {m[2]}", m[3] + " s", m[4], f"{int(m[5]):,} kB"))
        assert rows[1][2] == "301"
        xs = [-4.4, -0.9, 1.6, 4.4]
        tab = VGroup(VGroup(*[T(h, 21, DIM).move_to([x, 0, 0]) for h, x in zip(("", "time", "threads", "peak memory"), xs) if h]))
        for i, r in enumerate(rows):
            col = RED if "threads" in r[0] else GREEN
            tab.add(VGroup(*[T(v, 25, col if k == 0 else FG, mono=k > 0).move_to([xs[k], -0.72 * (i + 1), 0]) for k, v in enumerate(r)]))
        a = chip("about 200 bytes per task", GREEN, 21)
        b = chip("1000 threads: refused by the system here", RED, 21)
        c = chip("300 connections: threads are fine, and simpler", YELLOW, 21)
        fit(stack(tab, a, b, c, buff=0.32), top=2.0)
        self.add(t)
        self.L(0, FadeIn(tab[0]), FadeIn(tab[1][:2]), FadeIn(tab[2][:2]))
        self.L(1, FadeIn(tab[1][2:]), 0.8, FadeIn(tab[2][2:]))
        self.L(2, FadeIn(tab[3]), 3.0, up(a))
        self.L(3, up(b))
        self.L(4, up(c))


class Real(Sec):
    SID = "real"

    def body(self):
        t = title("Real runtimes")
        s = box("std: Future, Context, Waker, Poll", 11.0, 0.8, BLUE, size=22, sub="only the interface")
        o = row(box("mini.rs", 3.4, 0.9, YELLOW, size=22, sub="queue, wakers, timers"),
                box("Tokio", 3.6, 0.9, GREEN, size=22, sub="threads, sockets, channels"),
                box("embedded", 3.4, 0.9, PURPLE, size=22, sub="no operating system"), buff=0.3)
        m = code(["#[tokio::main]", "async fn main() {", "    let a = tokio::spawn(work(\"A\"));", "    let b = tokio::spawn(work(\"B\"));",
                  "    a.await.unwrap();", "    b.await.unwrap();", "}"], 17, head="example (hand-written, needs the tokio crate)", language="rust")
        n = chip("libraries are often tied to one runtime", RED, 20)
        fit(stack(m, o, s, n, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(m), FadeIn(o[1]))
        self.L(1, Indicate(o[1], color=GREEN), FadeIn(o[0]))
        self.L(2, up(s), 2.0, FadeIn(o[2]))
        self.L(3, up(n))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        g = VGroup(box("a future does nothing until it is polled", 11.5, 0.7, BLUE, size=22),
                   box("Ready, or Pending + a promise to call the waker", 11.5, 0.7, PURPLE, size=22),
                   box("executor: polls from a queue    reactor: calls the wakers", 11.5, 0.7, GREEN, size=22),
                   box("three mistakes", 11.5, 0.85, RED, size=22, sub="await in sequence;  blocking calls;  forgetting that drop means cancel"))
        a = chip("ten Rust videos: from ownership to an executor", YELLOW, 21)
        nx = chip("try it: add a join function to mini.rs", BLUE, 21)
        fit(stack(*g, a, nx, buff=0.27))
        self.add(t)
        for k in range(4):
            self.L(k, up(g[k]))
        self.L(4, up(a))
        self.L(5, up(nx))
