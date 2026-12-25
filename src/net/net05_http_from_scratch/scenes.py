"""net05 scenes. Code excerpts are read from demo/http.h and demo/server.cpp (comment
spacing condensed); terminal panels are paragraphs of demo/out.txt (real run on a small
VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3, Python 3.12, loopback only)."""
import re
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, TransformFromCopy, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, cells, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, g++ 13.3, loopback)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def lines(c, a, b=None):
    return VGroup(*c.lines[a:(a + 1 if b is None else b)])


def rise(m):
    return FadeIn(m, shift=UP * 0.2)


FILES = {n: Path("demo", n).read_text(encoding="utf-8").splitlines() for n in ("http.h", "server.cpp")}


def cpp(name, a, b, size=18):
    body = [re.sub(r"(\S)\s{3,}//", r"\1  //", l) for l in FILES[name][a - 1:b]]
    return code(body, size, head=f"demo/{name}, lines {a}-{b} (comment spacing condensed)")


PARAS = [p.split("\n") for p in Path("demo/out.txt").read_text(encoding="utf-8").strip("\n").split("\n\n")]


def out(cmd, nth=0, server=False):
    """The nth paragraph of out.txt that runs `cmd` (without the server line above it)."""
    for p in PARAS:
        for i, l in enumerate(p):
            if l == "$ " + cmd:
                if nth == 0:
                    return p if server else p[i:]
                nth -= 1
    raise KeyError(cmd)


def raw(case, nth=0):
    return out(f"python3 raw.py 8080 {case}", nth)


def tpanel(ls, size=18, head=ENV):
    return term(ls, size, head=head)


class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  NETWORKING  ·  05", 20, BLUE, weight="BOLD")
        big = T("HTTP from scratch", 60, weight="BOLD")
        sub = T("no library, just bytes", 28, DIM)
        card = VGroup(kick, big, sub).arrange(DOWN, buff=0.25)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("the hard part: where does one message end?", RED, 22).next_to(bar, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, c, 19) for s, c in (("parser", BLUE), ("keep-alive", BLUE), ("pipelining", BLUE),
                    ("chunked bodies", BLUE), ("broken requests", RED))]).arrange(RIGHT, buff=0.25).next_to(t1, DOWN, buff=0.3)
        env = T("small VPS  ·  Ubuntu 24.04  ·  kernel 6.8  ·  g++ 13  ·  all output is real", 20, GREEN).next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, FadeIn(sub))
        self.L(2, rise(t1))
        self.L(3, LaggedStart(*[rise(c) for c in t2], lag_ratio=0.3, run_time=1.8))
        self.L(4, rise(env))


class RequestShape(Sec):
    SID = "request"

    def body(self):
        t = title("A request, byte for byte")

        def row(parts):
            return VGroup(*[T(s, 30, c, mono=True) for s, c in parts]).arrange(RIGHT, buff=0.28, aligned_edge=DOWN)
        l1 = row([("GET", GREEN), ("/hello", BLUE), ("HTTP/1.1", PURPLE), ("\\r\\n", DIM)])
        l2 = row([("Host:", YELLOW), ("localhost", FG), ("\\r\\n", DIM)])
        l3 = row([("\\r\\n", DIM)])
        VGroup(l1, l2, l3).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        n1 = T("request line: method, target, version", 22, GREEN)
        n2 = T("headers: name, colon, value", 22, YELLOW)
        n3 = T("empty line: end of the head", 22, RED)
        for n, l in ((n1, l1), (n2, l2), (n3, l3)):
            n.next_to(l, RIGHT, buff=0.7).set_x(l1.get_right()[0] + 0.7 + n.width / 2)
        crlf = chip("\\r\\n = carriage return, line feed: 2 bytes after every line", DIM, 20)
        host = chip("Host: required in HTTP/1.1, exactly once (many sites, one IP address)", YELLOW, 20)
        fit(VGroup(VGroup(l1, l2, l3, n1, n2, n3), crlf, host).arrange(DOWN, buff=0.55))
        self.add(t)
        self.L(0, LaggedStart(rise(l1), rise(l2), rise(l3), lag_ratio=0.4, run_time=1.8))
        self.L(1, FadeIn(n1), LaggedStart(*[Indicate(x) for x in l1[:3]], lag_ratio=0.5, run_time=2))
        self.L(2, FadeIn(n2), Indicate(l2[0]))
        self.L(3, rise(crlf), [Indicate(l[-1]) for l in (l1, l2, l3)])
        self.L(4, FadeIn(n3), Create(hl(l3, RED)))
        self.L(5, rise(host))


class ResponseShape(Sec):
    SID = "response"

    def body(self):
        t = title("The response")
        tm = tpanel(raw("get"), 20)
        cl = VGroup(*[chip(s, c, 19) for s, c in (("2xx success", GREEN), ("3xx redirect", BLUE),
                    ("4xx client's mistake", YELLOW), ("5xx server failed", RED))]).arrange(RIGHT, buff=0.3)
        fit(VGroup(tm, cl).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, rise(tm))
        b = hl(tm.lines[2], YELLOW)
        self.L(1, Create(b))
        self.L(2, LaggedStart(*[rise(c) for c in cl], lag_ratio=0.5, run_time=4))
        self.L(3, swap(b, hl(lines(tm, 4, 6), BLUE)))
        self.L(4, swap(b, hl(lines(tm, 6, 8), GREEN)))
        self.L(5, swap(b, hl(tm.lines[8], PURPLE)), Indicate(tm.lines[5]))


class Framing(Sec):
    SID = "framing"

    def body(self):
        t = title("A read is not a request")
        s = T("the TCP stream", 20, DIM)
        a = box("request 1", 4.6, 0.8, BLUE, size=22)
        b = box("request 2", 3.8, 0.8, PURPLE, size=22)
        st = VGroup(a, b).arrange(RIGHT, buff=0)
        top = VGroup(s, st).arrange(DOWN, buff=0.12)

        def reads(ws, lab):
            g = VGroup(*[box(f"read {i + 1}", w, 0.6, DIM, size=18) for i, w in enumerate(ws)]).arrange(RIGHT, buff=0.08)
            return VGroup(g, T(lab, 20, YELLOW)).arrange(RIGHT, buff=0.4)
        r1 = reads((1.9, 1.3, 1.3), "one request, three reads")
        r2 = reads((8.4,), "two requests, one read")
        rs = VGroup(top, r1, r2).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        ans = VGroup(box("NeedMore", 3.9, 1.05, YELLOW, size=24, sub="keep the bytes, wait"),
                     box("Done", 3.9, 1.05, GREEN, size=24, sub="one request, used N bytes"),
                     box("Error", 3.9, 1.05, RED, size=24, sub="never valid: answer with a status")).arrange(RIGHT, buff=0.35)
        buf = chip("collect bytes in a buffer, find the boundaries yourself: framing", BLUE, 21)
        fit(VGroup(rs, buf, ans).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(s), LaggedStart(rise(a), rise(b), lag_ratio=0.4, run_time=1.2))
        self.L(1, rise(r1), rise(r2))
        self.L(2, rise(buf))
        self.L(3, rise(ans[0]))
        self.L(4, rise(ans[1]))
        self.L(5, rise(ans[2]))


class ParseLine(Sec):
    SID = "parse_line"

    def body(self):
        t = title("Parsing the request line")
        c = fit(cpp("http.h", 83, 104, 18))
        self.add(t)
        self.L(0, rise(c), Create(b := hl(c.lines[0], BLUE)))
        self.L(1, swap(b, hl(lines(c, 2, 4), YELLOW)))
        self.L(2, swap(b, hl(lines(c, 3, 5), RED)))
        self.L(3, swap(b, hl(lines(c, 9, 15), GREEN)))
        self.L(4, swap(b, hl(c.lines[15], GREEN)))
        self.L(5, swap(b, hl(c.lines[18], PURPLE)))


class ParseHeaders(Sec):
    SID = "parse_headers"

    def body(self):
        t = title("Parsing the headers")
        c = cpp("http.h", 106, 118, 19)
        bad = VGroup(*[T(s, 21, RED, mono=True) for s in ("Host : localhost", "X-A: 1\\r\\n  2")])
        labs = VGroup(T("space before the colon", 18, DIM), T("folded line", 18, DIM))
        cols = VGroup(*[VGroup(x, l).arrange(DOWN, buff=0.1) for x, l in zip(bad, labs)]).arrange(RIGHT, buff=1.5)
        fit(VGroup(c, cols).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, rise(c), Create(b := hl(lines(c, 4, 7), YELLOW)))
        self.L(1, swap(b, hl(c.lines[5], RED)), rise(cols[0]))
        self.L(2, Indicate(bad[0], color=YELLOW))
        self.L(3, rise(cols[1]))
        self.L(4, swap(b, hl(c.lines[7], RED)))
        self.L(5, swap(b, hl(lines(c, 11, 13), GREEN)))


class BodyLen(Sec):
    SID = "body_len"

    def body(self):
        t = title("Where does the body end?")
        c = cpp("http.h", 124, 136, 19)
        two = VGroup(chip("Content-Length: 11", BLUE, 20), chip("Transfer-Encoding: chunked", PURPLE, 20),
                     chip("both: refuse", RED, 20)).arrange(RIGHT, buff=0.35)
        fit(VGroup(two, c).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, rise(c), Create(b := hl(c.lines[0], YELLOW)))
        self.L(1, rise(two[0]), rise(two[1]))
        self.L(2, swap(b, hl(c.lines[1], YELLOW)))
        self.L(3, rise(two[2]), swap(b, hl(lines(c, 2, 4), RED)))
        self.L(4, swap(b, hl(c.lines[8], BLUE)))
        self.L(5, swap(b, hl(lines(c, 9, 11), GREEN)))


class Smuggling(Sec):
    SID = "smuggling"

    def body(self):
        t = title("Request smuggling")
        u = VGroup(box("attacker", 2.2, 0.8, RED, size=22), box("other user", 2.2, 0.8, GREEN, size=22)).arrange(DOWN, buff=0.5)
        px = box("proxy", 2.8, 1.2, BLUE, size=24, sub="believes Content-Length")
        sv = box("server", 2.8, 1.2, PURPLE, size=24, sub="believes chunked")
        net = VGroup(u, px, sv).arrange(RIGHT, buff=1.6)
        req = VGroup(box("head: Content-Length AND chunked", 5.0, 0.7, RED, size=18), box("0\\r\\n\\r\\n", 1.5, 0.7, RED, size=18),
                     box("GET /admin ...", 2.6, 0.7, RED, size=18), box("other user's request", 3.2, 0.7, GREEN, size=18)).arrange(RIGHT, buff=0)
        lab1 = T("proxy: one attacker request", 18, BLUE)
        lab2 = T("server: request ends at the 0 chunk; the rest starts the next one", 18, PURPLE)
        fix = chip("RFC 9112 6.1: reject it, or use Transfer-Encoding alone. Close the connection either way", GREEN, 19)
        labs = VGroup(lab1, lab2).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        fit(VGroup(net, req, labs, fix).arrange(DOWN, buff=0.35))
        ars = VGroup(arrow(u[0], px, how="right"), arrow(u[1], px, how="right"), arrow(px, sv, how="right"))
        one = T("one shared connection", 15, DIM).next_to(ars[2], UP, buff=0.1)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(FadeIn(u), FadeIn(px), FadeIn(sv), lag_ratio=0.3, run_time=1.5), [GrowArrow(a) for a in ars] + [FadeIn(one)])
        self.L(2, LaggedStart(*[rise(x) for x in req[:3]], lag_ratio=0.3, run_time=1.5), FadeIn(lab1))
        self.L(3, FadeIn(lab2), rise(req[3]))
        self.L(4, Create(hl(VGroup(req[2], req[3]), YELLOW)))
        self.L(5, rise(fix))


class Chunked(Sec):
    SID = "chunked"

    def body(self):
        t = title("Chunked bodies")
        tm = tpanel(raw("chunked"), 17)
        c = cpp("http.h", 66, 81, 17)
        g = fit(VGroup(tm, c).arrange(RIGHT, buff=0.35, aligned_edge=UP))
        sizes = VGroup(cells(["6", *"hello", "_"], w=0.55, h=0.5, color=BLUE, size=18),
                       cells(["5", *"world"], w=0.55, h=0.5, color=PURPLE, size=18),
                       cells(["0"], w=0.55, h=0.5, color=RED, size=18)).arrange(RIGHT, buff=0.3)
        sizes.next_to(g, DOWN, buff=0.35).set_x(0)
        fit(VGroup(g, sizes))
        self.add(t)
        self.L(0, rise(tm), Create(b := hl(tm.lines[1], YELLOW)))
        self.L(1, swap(b, hl(lines(tm, 2, 4), YELLOW)))
        self.L(2, LaggedStart(*[rise(x) for x in sizes], lag_ratio=0.6, run_time=3))
        self.L(3, FadeIn(c), swap(b, hl(lines(c, 4, 13), GREEN)))
        self.L(4, swap(b, hl(lines(tm, 8, 11), GREEN)))


class Process(Sec):
    SID = "process"

    def body(self):
        t = title("From buffer to answers")
        c = cpp("server.cpp", 110, 127, 18)
        inb = box("in", 2.6, 0.9, BLUE, size=24, sub="not parsed yet")
        pr = box("process", 2.6, 0.9, YELLOW, size=24, sub="parse + handle")
        ob = box("out", 2.6, 0.9, GREEN, size=24, sub="not sent yet")
        col = VGroup(inb, pr, ob).arrange(DOWN, buff=0.75)
        fit(VGroup(c, col).arrange(RIGHT, buff=0.4))
        a1, a2 = arrow(inb, pr, how="down"), arrow(pr, ob, how="down")
        self.add(t)
        self.L(0, rise(c))
        self.L(1, FadeIn(inb), FadeIn(ob))
        self.L(2, FadeIn(pr), [GrowArrow(a1), GrowArrow(a2)], Create(b := hl(c.lines[2], YELLOW)))
        self.L(3, swap(b, hl(c.lines[6], BLUE)))
        self.L(4, swap(b, hl(lines(c, 7, 11), RED)))
        self.L(5, swap(b, hl(c.lines[15], GREEN)))


class RunSplit(Sec):
    SID = "run_split"

    def body(self):
        t = title("Three pieces, or two at once")
        a = tpanel(raw("split"), 18)
        b = tpanel(raw("pipeline"), 18)
        fit(a)
        fit(b)
        self.add(t)
        self.L(0, rise(a))
        h = hl(lines(a, 1, 4), YELLOW)
        self.L(1, Create(h), swap(h, hl(a.lines[4], GREEN)))
        h2 = hl(b.lines[1], YELLOW)
        self.L(2, [FadeOut(a), FadeOut(h), FadeIn(b)], Create(h2))
        self.L(3, swap(h2, VGroup(hl(b.lines[2], GREEN), hl(b.lines[7], GREEN))))
        self.L(4, swap(h2, VGroup(hl(b.lines[5], PURPLE), hl(b.lines[7], PURPLE))))


class Naive(Sec):
    SID = "naive"

    def body(self):
        t = title("The naive server: one read = one request")
        a = tpanel(raw("split", 1), 18, head=ENV + "  ./server 8080 naive")
        p = tpanel(raw("pipeline", 1), 18, head=ENV + "  ./server 8080 naive")
        ok = chip("simple request: 200 OK, so a quick test passes", GREEN, 20)
        late = chip("fails later: slow connections, large cookies", RED, 20)
        fit(VGroup(ok, a, p, late).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, rise(ok))
        self.L(2, rise(a), Create(b := hl(lines(a, 4, 6), RED)))
        self.L(3, Indicate(a.lines[5], color=RED))
        self.L(4, rise(p), swap(b, hl(lines(p, 6, 9), RED)))
        self.L(5, FadeOut(b), rise(late))


class KeepAlive(Sec):
    SID = "keepalive"

    def body(self):
        t = title("Keep-alive")
        a = tpanel(raw("close"), 17)
        d = VGroup(box("HTTP/1.1", 3.6, 0.9, GREEN, size=22, sub="open unless Connection: close"),
                   box("HTTP/1.0", 3.6, 0.9, YELLOW, size=22, sub="closed unless keep-alive")).arrange(DOWN, buff=0.35)
        r = VGroup(a, d).arrange(RIGHT, buff=0.5)
        bn = tpanel(out("./bench 8080 2000"), 18)
        real = chip("a real network adds a round trip per connection, and TLS 1.3 one more", PURPLE, 19)
        fit(VGroup(r, bn, real).arrange(DOWN, buff=0.25))
        reveal(bn, 1)
        self.add(t)
        self.L(0, rise(d[0]))
        self.L(1, rise(a), Create(b := hl(a.lines[6], YELLOW)))
        self.L(2, rise(d[1]))
        self.L(3, FadeOut(b), rise(bn))
        self.L(4, show(bn, 1, 3), Create(hl(lines(bn, 1, 3), GREEN)))
        self.L(5, rise(real))


class TimeWait(Sec):
    SID = "timewait"

    def body(self):
        t = title("What short connections leave behind")
        a = chip("first try: 10000 requests, and the benchmark hung", RED, 22)
        row = VGroup(box("client closes", 3.4, 1.1, BLUE, size=22, sub="connection goes to TIME_WAIT"),
                     box("firewall table", 3.4, 1.1, YELLOW, size=22, sub="nf_conntrack_max = 5632 here"),
                     box("connect() waits", 3.4, 1.1, RED, size=22, sub="table full: SYN dropped (likely)")).arrange(RIGHT, buff=0.9)
        k = chip("keep-alive: 2000 requests, 1 connection, 1 table entry", GREEN, 22)
        fit(VGroup(a, row, k).arrange(DOWN, buff=0.7))
        a1, a2 = arrow(row[0], row[1], how="right"), arrow(row[1], row[2], how="right")
        self.add(t)
        self.L(0, rise(a))
        self.L(1, rise(row[0]))
        self.L(2, GrowArrow(a1), rise(row[1]))
        self.L(3, GrowArrow(a2), rise(row[2]))
        self.L(4, rise(k))


class Errors(Sec):
    SID = "errors"

    def body(self):
        t = title("Twelve bad requests")
        tm = fit(tpanel(raw("errors"), 21))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        self.L(1, show(tm, 1, 5), Create(b := hl(lines(tm, 1, 5), RED)))
        self.L(2, show(tm, 5, 9), swap(b, VGroup(hl(tm.lines[6], YELLOW), hl(tm.lines[8], YELLOW))))
        self.L(3, show(tm, 9, 11), swap(b, VGroup(hl(tm.lines[7], RED), hl(lines(tm, 9, 11), RED))))
        self.L(4, show(tm, 11, 13), swap(b, hl(lines(tm, 11, 13), PURPLE)))
        self.L(5, swap(b, hl(lines(tm, 11, 13), GREEN)))


class Traversal(Sec):
    SID = "traversal"

    def body(self):
        t = title("Path traversal")
        c = cpp("server.cpp", 72, 87, 17)
        tm = tpanel(raw("files"), 17)
        k = chip("decode once, then check, then open", GREEN, 20)
        lim = chip("still open: symbolic links. openat2 + RESOLVE_BENEATH", YELLOW, 18)
        bottom = VGroup(tm, VGroup(k, lim).arrange(DOWN, buff=0.25)).arrange(RIGHT, buff=0.35)
        fit(VGroup(c, bottom).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, rise(tm))
        self.L(1, Create(b := hl(tm.lines[3], RED)))
        self.L(2, rise(c), swap(b, hl(lines(c, 11, 13), YELLOW)))
        self.L(3, swap(b, hl(tm.lines[4], RED)))
        self.L(4, rise(k), swap(b, hl(tm.lines[2], GREEN)))
        self.L(5, rise(lim))


class Slowloris(Sec):
    SID = "slowloris"

    def body(self):
        t = title("The client that never finishes")
        drip = VGroup(*[box("X-Drip: 1", 1.6, 0.6, RED, size=16) for _ in range(6)]).arrange(RIGHT, buff=0.35)
        cap = T("one line every 0.5 s, never the empty line", 20, DIM)
        no = chip("idle timeout: never idle, never fires", RED, 20)
        c = cpp("server.cpp", 215, 219, 18)
        tm = tpanel(out("python3 raw.py 8080 slow", server=True), 18)
        fit(VGroup(VGroup(drip, cap).arrange(DOWN, buff=0.15), no, c, tm).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(x, shift=RIGHT * 0.3) for x in drip], lag_ratio=0.8, run_time=3), FadeIn(cap))
        self.L(1, 0.3)
        self.L(2, rise(no))
        self.L(3, rise(c), Create(b := hl(c.lines[2], GREEN)))
        self.L(4, rise(tm), swap(b, hl(tm.lines[2], YELLOW)))
        self.L(5, FadeOut(b))


class StdClient(Sec):
    SID = "std_client"

    def body(self):
        t = title("An independent client")
        tm = tpanel(out("python3 std_client.py 8080"), 18, head="demo/std_client.py uses Python 3.12's http.client  (small VPS)")
        cu = chip("on your machine:  curl -v http://127.0.0.1:8080/hello", BLUE, 21)
        fit(VGroup(tm, cu).arrange(DOWN, buff=0.5))
        reveal(tm, 1)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(tm))
        self.L(2, show(tm, 1, 4))
        self.L(3, Create(b := hl(tm.lines[2], YELLOW)))
        self.L(4, show(tm, 4, 7), swap(b, hl(lines(tm, 4, 7), GREEN)))
        self.L(5, FadeOut(b), rise(cu))


class Missing(Sec):
    SID = "missing"

    def body(self):
        t = title("What is missing")
        its = [("TLS", RED, "everything is readable on the wire"),
               ("Expect: 100-continue, compression, ranges, caching", YELLOW, "useful parts of HTTP we skipped"),
               ("file reads block the loop", YELLOW, "small files only; see net09 for sendfile"),
               ("parsing restarts at byte 0", YELLOW, "fine with an 8 KiB limit"),
               ("production: a proven library, and fuzz your own parser", GREEN, "see tools05")]
        g = VGroup(*[box(a, 9.5, 0.85, c, size=22, sub=s) for a, c, s in its]).arrange(DOWN, buff=0.18)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for k in range(5):
            self.L(k + 1, rise(g[k]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        its = [("one read is not one request: NeedMore, Done or Error", BLUE),
               ("head: first empty line.  body: Content-Length or chunked, never both", BLUE),
               ("any doubt about the framing: 400, and close", RED),
               ("limit the head, the body and the time", YELLOW),
               ("decode a path, then check it", YELLOW),
               ("next: net10, io_uring for networking", GREEN)]
        g = VGroup(*[chip(s, c, 23) for s, c in its]).arrange(DOWN, buff=0.25)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for k in range(6):
            self.L(k + 1, rise(g[k]))
