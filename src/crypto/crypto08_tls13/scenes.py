"""crypto08 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12). The trace panels are
the grep'd openssl -trace output; where lines are left out (record separators, the long hex
values) the head says "# shortened", and long values are quoted word for word in a wrapped box.
Diagrams (handshake flow, key schedule) are drawn from RFC 8446 sections 2 and 7.1."""
import textwrap
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, RoundedRectangle, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13)"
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


def full(prefix, nth=0):
    """The full command (without '$ ') of the nth command line starting with prefix."""
    return [l[2:] for l in OUT if l.startswith("$ " + prefix)][nth]


def run(c):
    k = OUT.index("$ " + c)
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ "):
            break
        res.append(l)
    while res and res[-1] == "":
        res.pop()
    return res


def cmd(c):
    return ["$ " + c] + run(c)


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


def file(name):
    return Path("demo/" + name).read_text(encoding="utf-8").rstrip("\n").splitlines()


def tm(lines, size=16, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def py(lines, size=17, head=None):
    return code(lines, size, head=head, language="python")


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def quote(text, head, width=64, size=17, color=YELLOW):
    """Output lines, word for word, wrapped into a box (with a small head)."""
    body = T("\n".join(w for l in text.split("\n") for w in textwrap.wrap(l, width)),
             size, FG, mono=True, line_spacing=0.9)
    h = T(head, 14, DIM, mono=True)
    inner = VGroup(h, body).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    r = RoundedRectangle(width=inner.width + 0.4, height=inner.height + 0.3, corner_radius=0.1,
                         color=color, fill_color=PANEL, fill_opacity=1, stroke_width=2)
    r.move_to(inner)
    return VGroup(r, inner)


def chips(items, color=BLUE, size=21, buff=0.2):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


C_T13 = full("grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=|_version")
T13 = run(C_T13)
CH_END = at(T13, "Received Record")
CH = T13[:CH_END]
SH_END = at(T13, "Received Record", CH_END + 1)
SH = T13[CH_END:SH_END]
REST = T13[SH_END:]
C_CLIENT = full("openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_3")
CLIENT = run(C_CLIENT)
C_CHK1 = "python3 tls13_check.py msg1.txt keys1.txt"
CHK1 = run(C_CHK1)
C_CHK2 = full("python3 tls13_check.py msg2.txt")


def drop(lines, *needles):
    return [l for l in lines if not any(n in l for n in needles)]


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  08", 20, BLUE, weight="BOLD")
        big = T("The TLS 1.3 handshake", 60, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("one handshake, message by message, on a local server", BLUE, 21)
        t2 = chip("the key schedule: one shared secret, a family of keys", PURPLE, 21)
        t3 = chip("checked: both Finished MACs recomputed in Python", GREEN, 21)
        t4 = chip("forward secrecy, TLS 1.2, and a wrong guess", YELLOW, 21)
        env = T("small VPS  ·  OpenSSL 3.0.13  ·  Python 3.12 stdlib  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, t1, t2, t3, t4, env).arrange(DOWN, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, up(t1))
        self.L(2, up(t2))
        self.L(3, up(t3))
        self.L(4, up(t4))
        self.L(5, up(env))


# ---------------------------------------------------------------- goals
class Goals(Sec):
    SID = "goals"

    def body(self):
        t = title("What the handshake must achieve")
        g = VGroup(box("same secret keys", 3.9, 1.1, BLUE, size=23, sub="over a network anyone can read"),
                   box("the real server", 3.9, 1.1, PURPLE, size=23, sub="not someone in the middle"),
                   box("protected bytes", 3.9, 1.1, GREEN, size=23, sub="confidential + tamper evident")
                   ).arrange(RIGHT, buff=0.3)
        lab = T("building blocks from this track", 22, DIM)
        b = VGroup(chip("X25519 key exchange  (crypto06)", BLUE, 21),
                   chip("Ed25519 signatures + certificates  (crypto07)", PURPLE, 21),
                   chip("AES-GCM authenticated encryption  (crypto04)", GREEN, 21)).arrange(DOWN, buff=0.2)
        wire = chip("TLS wires them together", YELLOW, 23)
        fit(VGroup(g, lab, b, wire).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, up(g[0]))
        self.L(1, up(g[1]))
        self.L(2, up(g[2]))
        self.L(3, FadeIn(lab), up(b[0]))
        self.L(4, up(b[1]))
        self.L(5, up(b[2]), up(wire))


# ---------------------------------------------------------------- setup
class Setup(Sec):
    SID = "setup"

    def body(self):
        t = title("A local server and client")
        cmds = code(["openssl req -x509 -newkey ed25519 -nodes \\",
                     "    -keyout key.pem -out cert.pem -days 1 -subj /CN=localhost",
                     "openssl s_server -accept 4433 -cert cert.pem -key key.pem \\",
                     "    -www -naccept 4 &",
                     "openssl s_client -connect 127.0.0.1:4433 -servername localhost \\",
                     "    -CAfile cert.pem -tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256 \\",
                     "    -trace -msgfile trace13.txt < /dev/null"], 17,
                    head="commands from demo/run.sh (wrapped here; output filtered with grep)", language="bash")
        o = tm(CLIENT, 17, head=ENV + "  # s_client output, grep'd")
        fit(VGroup(cmds, o).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(cmds), Create(x := hl(VGroup(*cmds.lines[0:2]), PURPLE)))
        self.L(1, Transform(x, hl(VGroup(*cmds.lines[2:4]), BLUE)))
        self.L(2, Transform(x, hl(VGroup(*cmds.lines[4:6]), GREEN)))
        self.L(3, Indicate(cmds.lines[5], color=YELLOW))
        self.L(4, FadeIn(o), Transform(x, hl(VGroup(*o.lines[1:]), GREEN)))
        self.L(5, Transform(x, hl(o.lines[1 + at(CLIENT, "has read")], YELLOW)))


# ---------------------------------------------------------------- flow
class Flow(Sec):
    SID = "flow"

    def body(self):
        t = title("TLS 1.3: one round trip")
        cl = box("client", 2.4, 0.7, BLUE, size=24).move_to([-4.6, 2.1, 0])
        sv = box("server", 2.4, 0.7, PURPLE, size=24).move_to([4.6, 2.1, 0])
        lc = Line(cl.get_bottom(), [-4.6, -2.3, 0], color=DIM, stroke_width=2)
        ls = Line(sv.get_bottom(), [4.6, -2.3, 0], color=DIM, stroke_width=2)

        def msg(y, s, right, color=FG):
            a, b = ([-4.5, y, 0], [4.5, y, 0]) if right else ([4.5, y, 0], [-4.5, y, 0])
            ar = Line(a, b, color=color, stroke_width=3).add_tip(tip_length=0.2)
            lab = T(s, 19, color, mono=True).next_to(ar, UP, buff=0.05)
            return VGroup(ar, lab)

        ch = msg(1.25, "ClientHello  + key_share", True, BLUE)
        sh = msg(0.55, "ServerHello  + key_share", False, PURPLE)
        enc = VGroup(*[msg(y, s, False, YELLOW) for y, s in (
            (0.0, "{EncryptedExtensions}"), (-0.45, "{Certificate}"), (-0.9, "{CertificateVerify}"),
            (-1.35, "{Finished}"))])
        cf = msg(-1.85, "{Finished}  then application data", True, GREEN)
        brace = VGroup(Line([-5.9, 1.3, 0], [-5.9, -1.9, 0], color=GREEN, stroke_width=4),
                       T("1 RTT", 22, GREEN).move_to([-6.45, -0.3, 0]))
        key = T("{ } = encrypted", 18, YELLOW).move_to([4.6, -2.35 + 0.0, 0]).shift(UP * 0.0)
        g = VGroup(cl, sv, lc, ls, ch, sh, enc, cf, brace)
        fit(g)
        key.next_to(sv, DOWN, buff=0.15).shift(LEFT * 1.6 + DOWN * 0.0)
        self.add(t)
        self.L(0, [FadeIn(cl), FadeIn(sv), Create(lc), Create(ls)])
        self.L(1, Create(ch[0]), FadeIn(ch[1]))
        self.L(2, Create(sh[0]), FadeIn(sh[1]))
        self.L(3, LaggedStart(*[FadeIn(m) for m in enc], lag_ratio=0.3, run_time=1.5), FadeIn(key))
        self.L(4, Create(cf[0]), FadeIn(cf[1]))
        self.L(5, FadeIn(brace))
        self.L(6, Indicate(ch[1], color=BLUE))


# ---------------------------------------------------------------- ClientHello
class ClientHello(Sec):
    SID = "client_hello"

    def body(self):
        t = title("ClientHello (in clear text)")
        lines = drop(CH, "session_id", "key_exchange:")
        p = tm(lines, 16, head="trace13.txt, grep'd  # shortened (session_id, key bytes)")
        kx = next(l for l in CH if "key_exchange:" in l).strip()
        q = quote(kx, "the key_share value, same trace", width=44)
        vis = chip("all of it visible to anyone on the path", RED, 20)
        right = VGroup(q, vis).arrange(DOWN, buff=0.3)
        fit(VGroup(p, right).arrange(RIGHT, buff=0.35, aligned_edge=UP))
        L = lambda s: p.lines[at(lines, s)]
        self.add(t)
        self.L(0, FadeIn(p), Create(x := hl(L("ClientHello, Length"), BLUE)))
        self.L(1, Transform(x, hl(VGroup(L("cipher_suites"), L("{0x13, 0x01}")), BLUE)))
        self.L(2, Transform(x, hl(VGroup(L("client_version"), L("supported_versions"), L("TLS 1.3 (772)")), YELLOW)))
        self.L(3, Transform(x, hl(VGroup(L("key_share"), L("NamedGroup")), GREEN)), up(q))
        self.L(4, Transform(x, hl(VGroup(L("signature_algorithms"), L("ed25519")), PURPLE)))
        self.L(5, Transform(x, hl(L("server_name"), RED)))
        self.L(6, FadeOut(x), up(vis))


# ---------------------------------------------------------------- ServerHello
class ServerHello(Sec):
    SID = "server_hello"

    def body(self):
        t = title("ServerHello: the other key share")
        lines = drop(SH, "session_id", "key_exchange:")
        p = tm(lines, 17, head="trace13.txt, grep'd  # shortened")
        kx = next(l for l in SH if "key_exchange:" in l).strip()
        q = quote(kx, "the server's key_share value", width=44)
        dh = VGroup(box("client private key + server share", 5.6, 0.7, BLUE, size=19),
                    T("=  same X25519 shared secret  =", 20, GREEN),
                    box("server private key + client share", 5.6, 0.7, PURPLE, size=19)).arrange(DOWN, buff=0.15)
        obs = chip("an observer sees both shares, cannot compute the secret", YELLOW, 19)
        enc = chip("from here on: everything is encrypted", GREEN, 21)
        right = VGroup(q, dh).arrange(DOWN, buff=0.3)
        top = VGroup(p, right).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(VGroup(top, obs, enc).arrange(DOWN, buff=0.25))
        L = lambda s: p.lines[at(lines, s)]
        self.add(t)
        self.L(0, FadeIn(p), Create(x := hl(VGroup(L("ServerHello, Length"), L("cipher_suite")), PURPLE)))
        self.L(1, Transform(x, hl(VGroup(L("supported_versions"), L("TLS 1.3 (772)")), YELLOW)))
        self.L(2, Transform(x, hl(VGroup(L("key_share"), L("NamedGroup")), GREEN)), up(q))
        self.L(3, FadeOut(x), LaggedStart(*[up(m) for m in dh], lag_ratio=0.4, run_time=1.5))
        self.L(4, up(obs))
        self.L(5, up(enc))


# ---------------------------------------------------------------- encrypted records
class Encrypted(Sec):
    SID = "encrypted"

    def body(self):
        t = title("Encrypted records in disguise")
        body = drop(REST, "Signature Algorithm")
        a_end = at(body, "CertificateVerify") - 3
        left = body[:a_end]
        right = body[a_end:at(body, "Finished") + 1]
        pl = tm(left, 16, head="trace13.txt, grep'd")
        pr = tm(right, 16, head="(continued)")
        top = VGroup(pl, pr).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        obs = chip("an observer sees encrypted records and their lengths, nothing more", YELLOW, 20)
        mb = chip("ChangeCipherSpec: only for old middleboxes (RFC 8446, D.4)", PURPLE, 20)
        sid = [l.strip() for l in T13 if "session_id" in l]
        q = quote("\n".join(sid), "session_id in ClientHello, then in ServerHello (same trace)", width=90, size=15)
        fit(VGroup(top, obs, q).arrange(DOWN, buff=0.25))
        mb.move_to(obs)

        def all_(panel, lines, s):
            return VGroup(*[panel.lines[i] for i, l in enumerate(lines) if s in l])

        self.add(t)
        self.L(0, FadeIn(top), Create(x := VGroup(hl(all_(pl, left, "ApplicationData"), YELLOW),
                                                  hl(all_(pr, right, "ApplicationData"), YELLOW))))
        self.L(1, Transform(x, VGroup(hl(all_(pl, left, "Inner Content"), GREEN),
                                      hl(all_(pr, right, "Inner Content"), GREEN))))
        self.L(2, up(obs))
        self.L(3, Transform(x, VGroup(hl(VGroup(*pl.lines[0:2]), PURPLE), hl(VGroup(*pl.lines[0:2]), PURPLE))))
        self.L(4, FadeOut(obs), up(mb))
        self.L(5, up(q))
        self.L(6, Transform(x, VGroup(hl(pl.lines[at(left, "EncryptedExtensions")], BLUE),
                                      hl(pl.lines[at(left, "EncryptedExtensions")], BLUE))))


# ---------------------------------------------------------------- Certificate + CertificateVerify
class CertVerify(Sec):
    SID = "cert_verify"

    def body(self):
        t = title("Certificate and CertificateVerify")
        a = at(REST, "Certificate, Length") - 3
        lines = REST[a:at(REST, "Signature Algorithm") + 1]
        p = tm(lines, 17, head="trace13.txt, grep'd")
        pub = chip("a certificate is public: anyone can send a copy", RED, 20)
        sig = box("signature  =  Ed25519_sign( key.pem,  hash(ClientHello ... Certificate) )", 9.8, 0.8, PURPLE, size=19)
        mitm = chip("the hash covers both key shares: no swapping in another key", YELLOW, 20)
        o = tm([CLIENT[at(CLIENT, "Peer signature")], CLIENT[at(CLIENT, "Verification")]], 17,
               head=ENV + "  # s_client output, two lines")
        left = VGroup(p, o).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(pub, mitm).arrange(DOWN, buff=0.3)
        top = VGroup(left, right).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        fit(VGroup(top, sig).arrange(DOWN, buff=0.35))
        L = lambda s: p.lines[at(lines, s)]
        self.add(t)
        self.L(0, FadeIn(p), Create(x := hl(L("Certificate, Length"), BLUE)))
        self.L(1, up(pub))
        self.L(2, Transform(x, hl(VGroup(L("CertificateVerify"), L("Signature Algorithm")), PURPLE)), up(sig))
        self.L(3, FadeIn(o), Create(y := hl(o.lines[0], PURPLE)))
        self.L(4, up(mitm))
        self.L(5, Transform(y, hl(o.lines[1], GREEN)))


# ---------------------------------------------------------------- Finished
class Finished(Sec):
    SID = "finished"

    def body(self):
        t = title("Finished: a MAC over the transcript")
        names = ["ClientHello", "ServerHello", "EncryptedExt.", "Certificate", "CertVerify"]
        row = VGroup(*[box(n, 2.3, 0.6, BLUE, size=17) for n in names]).arrange(RIGHT, buff=0.08)
        sfin = box("server Finished", 2.6, 0.6, GREEN, size=17)
        h = box("SHA-256( transcript )", 4.2, 0.7, DIM, size=20)
        mac = box("HMAC( finished_key,  hash )  =  32 bytes", 7.0, 0.7, GREEN, size=20,)
        fk = T("finished_key = HKDF-Expand-Label( server handshake secret, \"finished\", \"\", 32 )", 17, DIM, mono=True)
        bad = chip("one bit changed anywhere: different hash, Finished fails", RED, 20)
        cfin = chip("client Finished: same, over the transcript including the server's Finished", GREEN, 19)
        nxt = chip("then: switch to the application traffic keys", BLUE, 21)
        g = VGroup(row, h, mac, fk, bad, cfin).arrange(DOWN, buff=0.3)
        fit(g)
        nxt.move_to(bad)
        sfin.next_to(row, DOWN, buff=0.1).align_to(row, RIGHT)
        a1 = arrow(row, h, how="down")
        a2 = arrow(h, mac, how="down")
        self.add(t)
        self.L(0, LaggedStart(*[FadeIn(b) for b in row], lag_ratio=0.2, run_time=1.2))
        self.L(1, GrowArrow(a1), FadeIn(h), GrowArrow(a2), FadeIn(mac), FadeIn(fk))
        self.L(2, Indicate(row[3], color=RED), up(bad))
        self.L(3, up(cfin))
        self.L(4, FadeOut(bad), up(nxt))


# ---------------------------------------------------------------- key schedule
class Schedule(Sec):
    SID = "schedule"

    def body(self):
        t = title("The key schedule (RFC 8446, 7.1)")
        leg = VGroup(chip("Extract: input key material -> uniform secret", BLUE, 19),
                     chip("Expand: secret -> labelled keys", PURPLE, 19)).arrange(RIGHT, buff=0.3)

        def stage(inp, name, outs, col):
            i = box(inp, 3.4, 0.75, DIM, size=18)
            s = box(name, 3.2, 0.8, col, size=21)
            o = VGroup(*[box(x, 3.6, 0.55, PURPLE, size=16) for x in outs]).arrange(DOWN, buff=0.08) if outs else VGroup()
            r = VGroup(i, s, o).arrange(RIGHT, buff=0.9)
            return r

        r1 = stage("PSK, or zeros", "early secret", [], BLUE)
        r2 = stage("X25519 shared secret", "handshake secret",
                   ["c hs traffic  (hash CH..SH)", "s hs traffic  (hash CH..SH)"], YELLOW)
        r3 = stage("zeros", "master secret",
                   ["c ap traffic  (hash CH..sFin)", "s ap traffic  (hash CH..sFin)"], GREEN)
        rows = VGroup(r1, r2, r3).arrange(DOWN, buff=0.45)
        for r in (r1, r2, r3):           # line the secrets up in one column
            r[1].set_x(rows[1][1].get_x())
            r[0].next_to(r[1], LEFT, buff=0.9)
            if len(r[2]):
                r[2].next_to(r[1], RIGHT, buff=0.9)
        oneway = chip("every arrow is one way: a traffic secret does not reveal the ones above", RED, 19)
        g = VGroup(leg, rows, oneway).arrange(DOWN, buff=0.35)
        fit(g)
        ex = [arrow(r[0], r[1], how="right", color=BLUE) for r in (r1, r2, r3)]
        dn = [arrow(a[1], b[1], how="down", color=DIM) for a, b in ((r1, r2), (r2, r3))]
        xp = [VGroup(*[arrow(r[1], o, how="right", color=PURPLE) for o in r[2]]) for r in (r2, r3)]
        self.add(t)
        self.L(0, FadeIn(leg[0]), FadeIn(leg[1]))
        self.L(1, Indicate(leg[0], color=BLUE), Indicate(leg[1], color=PURPLE))
        self.L(2, FadeIn(r1[0]), GrowArrow(ex[0]), FadeIn(r1[1]))
        self.L(3, GrowArrow(dn[0]), FadeIn(r2[0]), GrowArrow(ex[1]), FadeIn(r2[1]))
        self.L(4, Create(xp[0]), FadeIn(r2[2]))
        self.L(5, GrowArrow(dn[1]), FadeIn(r3[0]), GrowArrow(ex[2]), FadeIn(r3[1]), Create(xp[1]), FadeIn(r3[2]))
        self.L(6, up(oneway))


# ---------------------------------------------------------------- HKDF-Expand-Label
CHK = file("tls13_check.py")


class ExpandLabel(Sec):
    SID = "expand_label"

    def body(self):
        t = title("HKDF-Expand-Label")
        lines = CHK[at(CHK, "def hkdf_expand"):at(CHK, "return hkdf_expand(secret, info, length)") + 1]
        c = py(lines, 17, head="demo/tls13_check.py (excerpt)")
        k = chip("key = Expand-Label(secret, \"key\", \"\", 16)    iv = Expand-Label(secret, \"iv\", \"\", 12)", BLUE, 18)
        n = chip("record nonce = iv XOR 64-bit record sequence number (RFC 8446, 5.3)", YELLOW, 19)
        r = chip("crypto04's nonce reuse problem: solved by the protocol", GREEN, 20)
        fit(VGroup(c, k, n, r).arrange(DOWN, buff=0.22))
        L = lambda s: c.lines[at(lines, s)]
        self.add(t)
        self.L(0, FadeIn(c), Create(x := hl(L("def expand_label"), YELLOW)))
        self.L(1, Transform(x, hl(VGroup(*c.lines[at(lines, "full = "):at(lines, "+ bytes([len(context)])") + 1]), YELLOW)))
        self.L(2, Transform(x, hl(VGroup(*c.lines[0:at(lines, "return out[:length]") + 1]), BLUE)))
        self.L(3, FadeOut(x), up(k))
        self.L(4, up(n))
        self.L(5, up(r))


# ---------------------------------------------------------------- key log
C_KEYS = "cut -c1-100 keys1.txt"


class Keylog(Sec):
    SID = "keylog"

    def body(self):
        t = title("The key log file")
        p = tm(cmd(C_KEYS), 16)
        ln = run(C_KEYS)
        cr = chip("the client random = the 32 random bytes in the ClientHello", BLUE, 20)
        ws = chip("Wireshark reads this format; browsers write it with SSLKEYLOGFILE (recalled)", PURPLE, 19)
        pk = chip("treat a key log like a private key", RED, 21)
        fit(VGroup(p, cr, ws, pk).arrange(DOWN, buff=0.22))
        P = lambda s: p.lines[1 + at(ln, s)]
        self.add(t)
        self.L(0, FadeIn(p))
        self.L(1, Create(x := hl(P("SERVER_HANDSHAKE"), YELLOW)))
        self.L(2, Transform(x, hl(VGroup(*p.lines[2:7]), YELLOW)))
        self.L(3, FadeOut(x), up(cr))
        self.L(4, up(ws))
        self.L(5, up(pk))


# ---------------------------------------------------------------- the checker
class CheckCode(Sec):
    SID = "check_code"

    def body(self):
        t = title("tls13_check.py: checking OpenSSL")
        imp = py(CHK[at(CHK, "import hashlib"):at(CHK, "import sys") + 1], 20, head="demo/tls13_check.py (imports)")
        rfc = chip("hkdf_expand: RFC 5869   ·   expand_label: RFC 8446, 7.1", BLUE, 20)
        g0 = fit(VGroup(imp, rfc).arrange(DOWN, buff=0.35))
        l1 = CHK[at(CHK, "def handshake_messages"):at(CHK, "return [(d, n, bytes(b))") + 1]
        c1 = py(l1, 17, head="demo/tls13_check.py (excerpt)")
        fit(c1)
        l2 = CHK[at(CHK, "names = [n for"):at(CHK, "'MATCH' if want") + 1]
        c2 = py(l2, 17, head="demo/tls13_check.py (excerpt)")
        fit(c2)
        L = lambda s: c2.lines[at(l2, s)]
        self.add(t)
        self.L(0, FadeIn(imp))
        self.L(1, up(rfc))
        self.L(2, FadeOut(g0), FadeIn(c1))
        self.L(3, FadeOut(c1), FadeIn(c2), Create(x := hl(L("fkey = expand_label"), YELLOW)))
        self.L(4, Transform(x, hl(VGroup(L("want = hmac"), L("got = msgs")), GREEN)))
        self.L(5, Transform(x, hl(VGroup(L("for who, secret"), L("transcript = ")), BLUE)))


class CheckRun(Sec):
    SID = "check_run"

    def body(self):
        t = title("The check, on a real connection")
        http = quote(run(full("printf 'GET / HTTP/1.0"))[0], "reply on this connection (s_client output, grep'd)", size=18, color=GREEN)
        k = at(CHK1, "client random (ClientHello)")
        p1 = tm(["$ " + C_CHK1] + CHK1[:k], 16)
        p2 = tm(CHK1[k:], 16, head="(same output, continued)")
        fit(VGroup(http, p1).arrange(DOWN, buff=0.25))
        msg = chip("a page of Python agrees with OpenSSL, byte for byte", GREEN, 21)
        fit(VGroup(p2, msg).arrange(DOWN, buff=0.35))
        rest = CHK1[k:]
        P = lambda s: p2.lines[at(rest, s)]
        self.add(t)
        self.L(0, FadeIn(http))
        self.L(1, FadeIn(p1), Create(x := hl(VGroup(*p1.lines[1:8]), BLUE)), Create(y := hl(VGroup(*p1.lines[8:10]), PURPLE)))
        self.L(2, FadeOut(VGroup(http, p1, x, y)), FadeIn(p2), Create(z := hl(VGroup(*p2.lines[0:2]), YELLOW)))
        self.L(3, Transform(z, hl(VGroup(P("handshake key"), P("handshake iv")), PURPLE)))
        self.L(4, Transform(z, hl(VGroup(P("server Finished"), P("client Finished")), GREEN)))
        self.L(5, up(msg))


# ---------------------------------------------------------------- forward secrecy
class ForwardSecrecy(Sec):
    SID = "forward_secrecy"

    def body(self):
        t = title("Forward secrecy")
        sel = [l for l in CHK1 if "share" in l or "Finished:" in l]
        a = tm(sel, 16, head="second connection: tls13_check.py msg1.txt keys1.txt  # shortened")
        b = tm(cmd(C_CHK2), 16, head=ENV + "  (third connection)")
        g1 = fit(VGroup(a, b).arrange(DOWN, buff=0.3))
        items = chips(["key.pem never encrypted anything: it only signed CertificateVerify",
                       "attacker: records traffic today, steals key.pem next year",
                       "then: can impersonate the server, cannot decrypt the recording",
                       "TLS 1.3: every full handshake is forward secret (RSA key transport removed)",
                       "RSA key transport: one stolen key decrypts every recorded session"], BLUE, 20)
        for ch, col in zip(items, (PURPLE, YELLOW, GREEN, GREEN, RED)):
            ch[0].set_stroke(col)
        fit(items)
        self.add(t)
        self.L(0, FadeIn(a), FadeIn(b))
        self.L(1, Create(x := VGroup(hl(VGroup(*a.lines[0:2]), YELLOW), hl(VGroup(*b.lines[3:5]), YELLOW),
                                     hl(VGroup(*a.lines[2:4]), GREEN), hl(VGroup(*b.lines[5:7]), GREEN))))
        self.L(2, FadeOut(VGroup(g1, x)), up(items[0]))
        self.L(3, up(items[1]))
        self.L(4, up(items[2]))
        self.L(5, up(items[3]))
        self.L(6, up(items[4]))


# ---------------------------------------------------------------- TLS 1.2
C_T12 = full("grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=' trace12.txt")


class Tls12(Sec):
    SID = "tls12"

    def body(self):
        t = title("The same server, TLS 1.2")
        o = tm(run(full("openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem -tls1_2")), 18,
               head=ENV + "  # s_client output, grep'd")
        fit(o)
        lines = drop(run(C_T12), "Record")
        k = at(lines, "ClientKeyExchange") - 1
        pl = tm(lines[:k], 16, head="trace12.txt, grep'd  # shortened (record lines)")
        pr = tm(lines[k:], 16, head="(continued)")
        top = VGroup(pl, pr).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        note = chip("TLS 1.3: guessed the group early (one round trip saved), encrypted more", GREEN, 19)
        fit(VGroup(top, note).arrange(DOWN, buff=0.3))
        L, R = (lambda s: pl.lines[at(lines[:k], s)]), (lambda s: pr.lines[at(lines[k:], s)])
        self.add(t)
        self.L(0, FadeIn(o), Create(x := hl(o.lines[1], YELLOW)))
        self.L(1, [FadeOut(o), FadeOut(x), FadeIn(top)], Create(y := hl(VGroup(*pl.lines[0:2]), BLUE)))
        self.L(2, Transform(y, hl(VGroup(*pl.lines[2:k]), PURPLE)))
        self.L(3, Transform(y, hl(VGroup(L("Certificate, Length"), pl.lines[at(lines[:k], "Certificate, Length") - 1]), RED)))
        self.L(4, Transform(y, hl(VGroup(*pr.lines[0:5]), BLUE)))
        self.L(5, Transform(y, hl(VGroup(*pr.lines[5:10]), PURPLE)))
        self.L(6, FadeOut(y), up(note))


# ---------------------------------------------------------------- HelloRetryRequest
C_HRR = "grep -E '^    [A-Za-z]+, Length=|key_share|NamedGroup' trace_hrr.txt"


class Hrr(Sec):
    SID = "hrr"

    def body(self):
        t = title("A wrong guess: HelloRetryRequest")
        lines = run(C_HRR)
        p = tm(lines, 16, head="trace_hrr.txt, grep'd")
        setup = chip("server: -groups P-256    client: -groups X25519:P-256", BLUE, 18)
        hrr = chip("HelloRetryRequest = a ServerHello with a fixed special random", YELLOW, 18)
        o = tm(run(full("openssl s_client -connect 127.0.0.1:4434")), 16, head=ENV + "  # s_client, grep'd")
        cost = chip("cost: one extra round trip", RED, 20)
        right = VGroup(setup, hrr, o, cost).arrange(DOWN, buff=0.3)
        fit(VGroup(p, right).arrange(RIGHT, buff=0.35, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(p), up(setup))
        self.L(1, Create(x := hl(VGroup(*p.lines[0:3]), BLUE)))
        self.L(2, Transform(x, hl(VGroup(*p.lines[3:6]), YELLOW)))
        self.L(3, up(hrr))
        self.L(4, Transform(x, hl(VGroup(*p.lines[6:12]), GREEN)))
        self.L(5, FadeIn(o), up(cost))


# ---------------------------------------------------------------- resumption
class Resumption(Sec):
    SID = "resumption"

    def body(self):
        t = title("Session tickets and 0-RTT")
        a = tm([l for l in CHK1 if "NewSessionTicket" in l], 18, head="tls13_check.py msg1.txt keys1.txt  # shortened")
        psk = [l for l in CH if "psk" in l]
        b = tm(psk, 18, head="trace13.txt, the ClientHello  # shortened")
        c1 = chip("ticket -> pre-shared key -> the early secret of the key schedule", BLUE, 20)
        c2 = chip("psk_dhe_ke: resume, but still do a fresh key exchange", GREEN, 20)
        c3 = chip("0-RTT: data in the client's very first flight", PURPLE, 20)
        c4 = chip("0-RTT data can be replayed: only for requests safe to repeat", RED, 20)
        fit(VGroup(a, c1, b, c2, c3, c4).arrange(DOWN, buff=0.22))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, up(c1))
        self.L(2, FadeIn(b), up(c2))
        self.L(3, up(c3))
        self.L(4, up(c4))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("hellos", "key shares in ClientHello and ServerHello; then all encrypted", BLUE),
                ("CertVerify", "signs the transcript;  Finished MACs it", PURPLE),
                ("HKDF", "one X25519 secret -> handshake and traffic keys; checked: MATCH", YELLOW),
                ("vs TLS 1.2", "fresh shares = forward secrecy; 1 RTT instead of 2", GREEN)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.5, 0.7, c, size=21), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next in crypto  ·  crypto09: password hashing", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        for i in range(4):
            self.L(i + 1, up(g[i]))
        self.L(5, up(nx))
