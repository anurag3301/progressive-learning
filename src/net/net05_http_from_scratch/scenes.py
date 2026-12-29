"""net05 scenes. Terminal panels are cut from demo/out.txt (real run on a small VPS: Ubuntu 24.04,
kernel 6.8, g++ 13.3, loopback); dropped lines are marked "shortened". Code panels are cut from
demo/http.h and demo/server.cpp and marked "simplified" where lines were left out."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Rectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8)"
SHORT = ENV + "  # shortened"
TOP, BOT = 2.55, -2.5
PARAS = [p.split("\n") for p in Path("demo/out.txt").read_text(encoding="utf-8").strip("\n").split("\n\n")]


def fit(g, top=TOP, bottom=BOT, w=13.0):
    """Scale g to fit between the title and the subtitle zone, centred there."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, (top + bottom) / 2, 0])
    return g


def raw(case, nth=0, drop=("< Date", "< Content-Type")):
    """The nth `raw.py 8080 <case>` run in demo/out.txt, without the header lines in `drop`."""
    cmd = f"$ python3 raw.py 8080 {case}"
    p = [p[p.index(cmd):] for p in PARAS if cmd in p][nth]
    return [l for l in p if not l.startswith(drop)]


def tm(lines, size=22, head=SHORT):
    return term(lines, size, head=head)


def up(m, **kw):
    return FadeIn(m, shift=UP * 0.2, **kw)


def stack(*ms, buff=0.3, **kw):
    return VGroup(*ms).arrange(DOWN, buff=buff, **kw)


def row(*ms, buff=0.5, **kw):
    return VGroup(*ms).arrange(RIGHT, buff=buff, **kw)


def hide(panel, start=1):
    for l in panel.lines[start:]:
        l.set_opacity(0)


def show(panel, a, b=None):
    return VGroup(*panel.lines[a:b or a + 1]).animate.set_opacity(1)


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  05", 20, BLUE, weight="BOLD")
        big = T("HTTP from scratch", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        r = row(box("browser", 3.0, 1.1, BLUE), box("server", 3.0, 1.1, GREEN), buff=4.0)
        n = chip("a slow connection breaks it", RED, 24)
        fit(stack(kick, big, bar, r, n, buff=0.5), top=3.3)
        mid = r.get_center()
        a1 = arrow(r[0], r[1], BLUE, how="right").shift(UP * 0.25)
        a2 = arrow(r[1], r[0], GREEN, how="right").shift(DOWN * 0.25)
        t1 = T("some text", 18, DIM).move_to(mid + UP * 0.5)
        t2 = T("some text", 18, DIM).move_to(mid + DOWN * 0.5)
        self.L(0, [FadeIn(r), FadeIn(kick)], [GrowArrow(a1), FadeIn(t1)])
        self.L(1, [GrowArrow(a2), FadeIn(t2)])
        self.L(2, Write(big, run_time=1.2))
        self.L(3)
        self.L(4, up(n))
        self.L(5, GrowFromEdge(bar, LEFT))


class RequestShape(Sec):
    SID = "request"

    def body(self):
        t = title("What the browser sends")
        ls = VGroup(row(T("GET", 34, GREEN, mono=True), T("/hello", 34, BLUE, mono=True), T("HTTP/1.1", 34, DIM, mono=True), buff=0.35),
                    row(T("Host:", 34, YELLOW, mono=True), T("localhost", 34, FG, mono=True), buff=0.35),
                    box("(empty line)", 4.0, 0.7, RED, size=22)).arrange(DOWN, buff=0.65, aligned_edge=LEFT)
        ns = VGroup(T("what we want", 24, GREEN), T("a header: name and value", 24, YELLOW), T("that's all, over", 24, RED))
        for l, n in zip(ls, ns):
            n.next_to(l, RIGHT, buff=0).set_x(ls.get_right()[0] + 0.9 + n.width / 2)
        fit(VGroup(ls, ns))
        self.add(t)
        self.L(0)
        self.L(1, up(ls[0]), FadeIn(ns[0]))
        self.L(2, up(ls[1]), FadeIn(ns[1]))
        self.L(3, Indicate(ls[1][1], color=YELLOW))
        self.L(4, FadeIn(ls[2]))
        self.L(5)
        self.L(6, FadeIn(ns[2]))
        self.L(7)


class ResponseShape(Sec):
    SID = "response"

    def body(self):
        t = title("What comes back")
        l = raw("get", drop=("< Date",))
        p = tm(l, 26)
        fit(p)
        hide(p, 2)
        i = {k: at(l, s) for k, s in (("st", "200"), ("ty", "Type"), ("len", "Length"), ("body", "hello\\n"), ("open", "still"))}
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, i["st"]))
        self.L(2, Create(h := hl(p.lines[i["st"]], GREEN)))
        self.L(3, FadeOut(h), show(p, i["ty"], i["body"]))
        self.L(4, show(p, i["body"]), Create(h2 := hl(p.lines[i["body"]], BLUE)))
        self.L(5, Create(h3 := hl(p.lines[i["len"]])))
        self.L(6)
        self.L(7)
        self.L(8, FadeOut(h2))
        self.L(9, show(p, i["open"]), Create(h4 := hl(p.lines[i["open"]], PURPLE)))
        self.L(10, FadeOut(h4), Indicate(h3, color=YELLOW))


def stream(ws, labels, colors, h=0.8):
    return row(*[box(s, w, h, c, size=22) for w, s, c in zip(ws, labels, colors)], buff=0)


class Stream(Sec):
    SID = "stream"

    def body(self):
        t = title("TCP is a hose, not a letterbox")
        msg = row(box("request 1", 3.6, 0.8, BLUE, size=22), box("request 2", 3.6, 0.8, PURPLE, size=22), buff=1.4)
        hose = Rectangle(width=11.0, height=1.0, color=DIM, stroke_width=3)
        a = row(*[box(s, w, 0.75, BLUE, size=20) for s, w in (("requ", 1.3), ("est", 1.1), ("1", 0.8))], buff=0.3)
        b = stream((3.0, 3.0), ("request 1", "request 2"), (BLUE, PURPLE), 0.75)
        la, lb = T("one request, three reads", 22, YELLOW), T("two requests, one read", 22, YELLOW)
        g = row(stack(a, la, buff=0.25), stack(b, lb, buff=0.25), buff=1.4)
        fit(stack(msg, hose, g, buff=0.65))
        hl_ = T("the TCP stream", 20, DIM).move_to(hose)
        dots = VGroup(*[Rectangle(width=0.16, height=0.5, color=BLUE, fill_color=BLUE, fill_opacity=0.7, stroke_width=0) for _ in range(12)])
        dots.arrange(RIGHT, buff=0.3).move_to(hose).align_to(hose, LEFT).shift(RIGHT * 0.3)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(msg))
        self.L(2, [Create(hose), FadeIn(hl_)])
        self.L(3)
        self.L(4, FadeOut(hl_), FadeIn(dots, run_time=0.4), dots.animate(run_time=1.4).align_to(hose, RIGHT).shift(LEFT * 0.3))
        self.L(5)
        self.L(6, LaggedStart(*[FadeIn(x) for x in a], lag_ratio=0.6, run_time=1.5), FadeIn(la))
        self.L(7, FadeIn(b), FadeIn(lb))
        self.L(8)


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("Naive: one read = one request")
        ok = chip("one piece: 200 OK", GREEN, 24)
        l = raw("split", 1)
        p = tm(l, 26, ENV + "   ./server 8080 naive")
        fit(stack(ok, p, buff=0.6))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2)
        self.L(3, up(ok))
        self.L(4, FadeIn(p), show(p, 1, 4))
        self.L(5, Create(h := hl(VGroup(*p.lines[1:3]))))
        self.L(6, FadeOut(h), show(p, 4))
        self.L(7, show(p, 5))
        self.L(8, Create(hl(p.lines[5], RED)))


class Swallowed(Sec):
    SID = "swallowed"

    def body(self):
        t = title("Naive: the second request disappears")
        q = row(box("GET /hello", 4.0, 0.9, BLUE, size=24), box("GET /files/note.txt", 4.6, 0.9, PURPLE, size=24), buff=0)
        l = raw("pipeline", 1)
        l = l[:1] + l[2:]              # the long request line is drawn as boxes above
        p = tm(l, 24, SHORT + "   ./server 8080 naive")
        fit(stack(q, p, buff=0.55))
        hide(p)
        x = T("never answered", 20, RED).next_to(q, DOWN, buff=0.1).set_x(q[1].get_x())
        self.add(t)
        self.L(0)
        self.L(1, up(q), FadeIn(p))
        self.L(2)
        self.L(3)
        self.L(4, show(p, 1, len(l) - 1))
        self.L(5, FadeIn(x))
        self.L(6, q[1].animate.set_opacity(0.3))
        self.L(7, show(p, len(l) - 1), Create(hl(p.lines[len(l) - 1], RED)))
        self.L(8)
        self.L(9)


class Answers(Sec):
    SID = "answers"

    def body(self):
        t = title("Is the letter complete?")
        pcs = row(*[box(s, w, 0.9, BLUE, size=22) for s, w in (("GET /hel", 2.4), ("lo ... loc", 2.4), ("alhost", 2.0))], buff=0.5)
        tb = Rectangle(width=9.0, height=1.5, color=DIM, stroke_width=2)
        tl = T("the table: a buffer", 19, DIM)
        ans = row(box("need more", 3.9, 1.1, YELLOW, size=25, sub="keep the pieces, wait", subsize=17),
                  box("done", 3.9, 1.1, GREEN, size=25, sub="take this one off the table", subsize=17),
                  box("error", 3.9, 1.1, RED, size=25, sub="say so, and stop", subsize=17), buff=0.35)
        fit(stack(tb, tl, ans, buff=0.45))
        pcs.move_to(tb)
        tl.next_to(tb, DOWN, buff=0.12)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(pcs[0]))
        self.L(2, [Create(tb), FadeIn(tl)], FadeIn(pcs[1]))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6, up(ans[0]))
        self.L(7, FadeIn(pcs[2]), up(ans[1]))
        self.L(8, up(ans[2]))
        self.L(9)
        self.L(10)


class Head(Sec):
    SID = "head"

    def body(self):
        t = title("Step one: find the empty line")
        c = code(['size_t end = in.find("\\r\\n\\r\\n");', "if (end == in.npos)", "    return in.size() > MAX_HEAD ? fail(431)", "                                : need_more();"],
                 25, head="demo/http.h, parse() (line breaks added)")
        full = Rectangle(width=9.0, height=0.6, color=DIM, stroke_width=2)
        lab = T("bytes on the table", 20, DIM)
        fit(stack(c, stack(full, lab, buff=0.15), buff=0.8))
        fill = Rectangle(width=8.9, height=0.5, color=BLUE, fill_color=BLUE, fill_opacity=0.5, stroke_width=0).move_to(full)
        lim = T("8 KB: stop", 20, RED).next_to(full, UP, buff=0.12).align_to(full, RIGHT)
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(h := hl(c.lines[0])))
        self.L(2, Transform(h, hl(c.lines[3], GREEN)))
        self.L(3, FadeOut(h))
        self.L(4, [FadeIn(full), FadeIn(lab)])
        self.L(5, GrowFromEdge(fill, LEFT, run_time=2.5))
        self.L(6, FadeIn(lim))
        self.L(7, Create(hl(c.lines[2], RED)))
        self.L(8)


class Process(Sec):
    SID = "process"

    def body(self):
        t = title("Around the parser")
        c = code(["while (!c.closing && !c.in.empty()) {", "    Request r;", "    Result res = parse(c.in, r);",
                  "    if (res.state == Result::NeedMore) return;", "    handle(c, r);", "    c.in.erase(0, res.used);", "}"],
                 25, head="demo/server.cpp, process() (simplified: error handling left out)")
        b = row(box("request 1", 3.6, 0.8, BLUE, size=22), box("start of request 2", 3.6, 0.8, PURPLE, size=22), buff=0)
        fit(stack(c, b, buff=0.6))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, FadeIn(b))
        self.L(2, Create(h := hl(c.lines[2], BLUE)))
        self.L(3, Transform(h, hl(c.lines[3], YELLOW)))
        self.L(4, Transform(h, hl(c.lines[4], BLUE)))
        self.L(5, Transform(h, hl(c.lines[5], GREEN)))
        self.L(6, FadeOut(b[0]))
        self.L(7, Indicate(b[1], color=PURPLE))


class Fixed(Sec):
    SID = "fixed"

    def body(self):
        t = title("The same tests, with a buffer")
        la, lb = raw("split"), raw("pipeline")
        lb = lb[:1] + lb[2:]
        pa, pb = fit(tm(la, 24)), fit(tm(lb, 24, SHORT + "   (request line left out)"))
        hide(pa, 4)
        hide(pb)
        i = at(lb, "hello")
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(pa))
        self.L(2, show(pa, 4, len(la)))
        self.L(3, FadeOut(pa), FadeIn(pb))
        self.L(4, show(pb, 1, i + 1), show(pb, i + 1, len(lb)))
        self.L(5)
        self.L(6)
        self.L(7, Create(h := hl(pb.lines[i], PURPLE)))
        self.L(8)
        self.L(9, Create(hl(pb.lines[2], GREEN)))


class Body(Sec):
    SID = "body"

    def body(self):
        t = title("Where does the body end?")
        q = box("a body can contain anything", 7.0, 0.8, BLUE, size=22)
        a = stack(chip("Content-Length: 11", GREEN, 24), T("hello world", 30, FG, mono=True), buff=0.35)
        ch = stack(*[row(T(n, 28, c, mono=True), T(s, 28, FG, mono=True), buff=0.6) for n, s, c in
                     (("6", "hello_", PURPLE), ("5", "world ", PURPLE), ("0", "(end)  ", RED))], buff=0.25, aligned_edge=LEFT)
        b = stack(chip("Transfer-Encoding: chunked", PURPLE, 24), ch, buff=0.35)
        fit(stack(q, row(a, b, buff=1.6, aligned_edge=UP), buff=0.7))
        self.add(t)
        self.L(0)
        self.L(1, up(q))
        self.L(2)
        self.L(3)
        self.L(4, up(a[0]))
        self.L(5, FadeIn(a[1]))
        self.L(6)
        self.L(7, up(b[0]))
        self.L(8, FadeIn(ch[0]), FadeIn(ch[1]))
        self.L(9, FadeIn(ch[2]))


class TwoEndings(Sec):
    SID = "two_endings"

    def body(self):
        t = title("What if a request uses both?")
        hd = row(chip("Content-Length", GREEN, 24), chip("chunked", PURPLE, 24), buff=0.8)
        us = stack(*[box("visitor", 2.2, 0.75, c, size=20) for c in (BLUE, DIM, DIM)], buff=0.25)
        px, sv = box("proxy", 2.6, 1.2, GREEN, size=26), box("server", 2.6, 1.2, PURPLE, size=26)
        net = row(us, px, sv, buff=2.2)
        fit(stack(hd, net, buff=0.8))
        ar = [arrow(u, px, how="right") for u in us]
        sh = arrow(px, sv, YELLOW, how="right")
        sl = T("shared", 19, YELLOW).next_to(sh, UP, buff=0.1)
        q = T("?", 44, RED, weight="BOLD").next_to(sh, DOWN, buff=0.15)
        self.add(t)
        self.L(0, FadeIn(hd))
        self.L(1)
        self.L(2)
        self.L(3)
        self.L(4)
        self.L(5, FadeIn(px), FadeIn(sv))
        self.L(6, [FadeIn(us)] + [GrowArrow(x) for x in ar])
        self.L(7, [GrowArrow(sh), FadeIn(sl)])
        self.L(8, FadeIn(q))


class Smuggling(Sec):
    SID = "smuggling"

    def body(self):
        t = title("Request smuggling")
        at_ = box("the attacker's request", 5.2, 0.9, RED, size=22)
        rest = box("left over", 2.4, 0.9, RED, size=22)
        ot = box("a stranger's request", 4.0, 0.9, BLUE, size=22)
        r = row(at_, rest, ot, buff=0)
        fix = chip("two possible endings: refuse, and hang up", GREEN, 25)
        lab_p = T("proxy believes Content-Length: ends here", 21, GREEN)
        lab_s = T("server believes chunked: ends here", 21, PURPLE)
        fit(VGroup(r))
        r.set_y(0.35)
        x1, x2 = rest.get_right()[0], at_.get_right()[0]
        m1 = Line([x1, 0.9, 0], [x1, 1.35, 0], color=GREEN, stroke_width=6)
        m2 = Line([x2, -0.2, 0], [x2, -0.65, 0], color=PURPLE, stroke_width=6)
        lab_p.next_to(m1, UP, buff=0.12)
        lab_s.next_to(m2, DOWN, buff=0.12)
        fix.move_to([0, -2.0, 0])
        self.add(t)
        self.L(0, [FadeIn(at_), FadeIn(rest)])
        self.L(1, [Create(m1), FadeIn(lab_p)])
        self.L(2)
        self.L(3, [Create(m2), FadeIn(lab_s)])
        self.L(4, Indicate(rest, color=YELLOW))
        self.L(5, FadeIn(ot))
        self.L(6, Create(hl(VGroup(rest, ot))))
        self.L(7)
        self.L(8, up(fix))
        self.L(9)


class Hostile(Sec):
    SID = "hostile"

    def body(self):
        t = title("Being rude to our server")
        e = raw("errors")
        pick = ["Content-Length and chunked", "two Content-Lengths", "Content-Length: -1", "9000-byte", "5000000"]
        p = fit(tm(e[:1] + [e[at(e, s)] for s in pick], 24))
        hide(p)
        cl = VGroup(*[l[-6:] for l in p.lines[1:]])
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, show(p, 1))
        self.L(2, show(p, 2, 4))
        self.L(3)
        self.L(4, show(p, 4))
        self.L(5, show(p, 5))
        self.L(6, Create(hl(cl, RED)))
        self.L(7)


class Slow(Sec):
    SID = "slow"

    def body(self):
        t = title("The guest who never finishes")
        d = row(*[box("header", 1.5, 0.7, RED, size=19) for _ in range(6)], buff=0.5)
        a = chip("silent for too long?   He never is.", RED, 24)
        b = chip("whole request in 3 seconds?   No: goodbye.", GREEN, 24)
        p = tm(raw("slow"), 21, ENV + "   ./server 8080 3")
        fit(stack(d, a, b, p, buff=0.5))
        hide(p)
        self.add(t)
        self.L(0)
        self.L(1)
        self.L(2, LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in d], lag_ratio=0.8, run_time=2.8))
        self.L(3)
        self.L(4)
        self.L(5)
        self.L(6)
        self.L(7, up(a))
        self.L(8)
        self.L(9)
        self.L(10, up(b))
        self.L(11, FadeIn(p), show(p, 1))


class KeepAlive(Sec):
    SID = "keepalive"

    def body(self):
        t = title("Why keep the line open?")
        k = 0.036

        def bar(us, c, s):
            r = Rectangle(width=us * k, height=0.75, color=c, fill_color=c, fill_opacity=0.45, stroke_width=0)
            return VGroup(T(s, 22, c), r).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        a, b = bar(137.9, GREEN, "one open connection"), bar(233.3, RED, "a new connection each time")
        g = stack(a, b, buff=0.45, aligned_edge=LEFT)
        n = T("per request, 2000 small requests, on one small VPS", 19, DIM)
        m = chip("a real network: one extra round trip per new connection", YELLOW, 23)
        fit(stack(g, n, m, buff=0.4))
        va = T("138 µs", 26, FG).next_to(a[1], RIGHT, buff=0.25)
        vb = T("233 µs", 26, FG).next_to(b[1], RIGHT, buff=0.25)
        self.add(t)
        self.L(0)
        self.L(1, FadeIn(b[0]))
        self.L(2)
        self.L(3, FadeIn(a[0]))
        self.L(4, FadeIn(n))
        self.L(5, GrowFromEdge(a[1], LEFT), FadeIn(va))
        self.L(6, GrowFromEdge(b[1], LEFT), FadeIn(vb))
        self.L(7)
        self.L(8, up(m))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("What to remember")
        g = stack(*[box(s, 10.5, 0.75, c, size=24) for s, c in (
            ("one read is not one request", BLUE),
            ("collect the bytes, and ask: is it complete?", BLUE),
            ("empty line ends the head, length ends the body", YELLOW),
            ("two possible endings: refuse", RED),
            ("put a limit on everything, also on time", GREEN))], buff=0.2)
        n = T("Next: net 10, io_uring for networking", 22, DIM)
        fit(stack(g, n, buff=0.35))
        self.add(t)
        self.L(0)
        for i in range(5):
            self.L(i + 1, up(g[i]))
        self.L(6)
        self.L(7)
        self.L(8, up(n))
        self.L(9)
