"""crypto07 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, OpenSSL 3.0.13). Long command lines are cut
with " ..." and the panel head says so; output lines are whole."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, OpenSSL 3.0.13)"
CUT = ENV + "  (long commands cut with ...)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(c):
    k = OUT.index("$ " + c)
    res = []
    for l in OUT[k + 1:]:
        if l.startswith("$ ") or l.startswith("--- "):
            break
        res.append(l)
    while res and res[-1] == "":
        res.pop()
    return res


def cut(s, n=80):
    return s if len(s) <= n else s[:n - 4].rstrip() + " ..."


def cmd(c, n=80):
    return [cut("$ " + c, n)] + run(c)


def tm(lines, size=17, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


def reveal(t, upto=0):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def chips(items, color=BLUE, size=21, buff=0.2):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


def at(lines, s, start=0):
    return next(i for i in range(start, len(lines)) if s in lines[i])


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  CRYPTO  ·  07", 20, BLUE, weight="BOLD")
        big = T("Signatures and certificates", 54, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        t1 = chip("Ed25519 signatures: what they prove", YELLOW, 21)
        t2 = chip("whose public key is this?  X.509 certificates", PURPLE, 21)
        t3 = chip("a tiny CA with OpenSSL: root, intermediate, server", GREEN, 21)
        t4 = chip("three attacks, three precise errors", RED, 21)
        env = T("small VPS  ·  OpenSSL 3.0.13  ·  all output is real", 20, GREEN)
        fit(VGroup(card, bar, t1, t2, t3, t4, env).arrange(DOWN, buff=0.24), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT))
        self.L(1, up(t1))
        self.L(2, up(t2))
        self.L(3, up(t3))
        self.L(4, up(t4))
        self.L(5, up(env))


# ---------------------------------------------------------------- MAC vs signature
class Why(Sec):
    SID = "why"

    def body(self):
        t = title("MAC vs signature")
        mk = box("one shared key", 3.4, 0.8, YELLOW, size=22)
        mt = VGroup(box("create tag", 2.6, 0.7, YELLOW, size=20), box("check tag", 2.6, 0.7, YELLOW, size=20)).arrange(DOWN, buff=0.3)
        mac = VGroup(T("MAC (crypto04)", 24, YELLOW), mk, mt).arrange(DOWN, buff=0.35)
        sk = box("private key", 2.6, 0.8, RED, size=22)
        pk = box("public key", 2.6, 0.8, GREEN, size=22)
        ss = box("sign", 2.6, 0.7, RED, size=20)
        vv = box("verify (anyone)", 2.6, 0.7, GREEN, size=20)
        sig = VGroup(T("signature", 24, PURPLE), VGroup(VGroup(sk, ss).arrange(DOWN, buff=0.3),
                                                         VGroup(pk, vv).arrange(DOWN, buff=0.3)).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.35)
        row = VGroup(mac, sig).arrange(RIGHT, buff=1.6)
        bad = chip("anyone who can check can also forge", RED, 19)
        scale = chip("millions of browsers, every software update: one shared key cannot work", BLUE, 19)
        means = chip("valid = whoever holds this private key approved exactly these bytes", PURPLE, 19)
        notyet = chip("...but who holds the key? not answered yet", YELLOW, 19)
        g = fit(VGroup(row, bad, scale, means, notyet).arrange(DOWN, buff=0.2))
        self.add(t)
        self.L(0, FadeIn(mac))
        self.L(1, up(bad))
        self.L(2, up(scale))
        self.L(3, FadeIn(sig))
        self.L(4, up(means))
        self.L(5, up(notyet))


class SignVerify(Sec):
    SID = "sign_verify"

    def body(self):
        t = title("Three functions")
        c = code(["keygen()                     -> (private, public)",
                  "sign(private, message)       -> signature",
                  "verify(public, message, sig) -> yes / no"], 22, head="the interface (pseudocode)", language="text")
        n1 = chip("flip one bit of the message or the signature: verify says no", RED, 20)
        n2 = chip("existential unforgeability: no new valid signature without the private key,", PURPLE, 19)
        n3 = T("even after seeing many signed messages", 19, PURPLE)
        fit(VGroup(c, n1, VGroup(n2, n3).arrange(DOWN, buff=0.1)).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(c))
        self.L(1, Create(x := hl(VGroup(*c.lines[0:2]), YELLOW)))
        self.L(2, Transform(x, hl(c.lines[2], GREEN)))
        self.L(3, up(n1))
        self.L(4, up(n2), up(n3))


class Ed25519(Sec):
    SID = "ed25519"

    def body(self):
        t = title("Ed25519 (RFC 8032)")
        a = chip("same curve family as X25519 (crypto06)", BLUE, 20)
        sizes = VGroup(box("public key", 3.0, 0.9, GREEN, size=22, sub="32 bytes"),
                       box("signature", 3.0, 0.9, PURPLE, size=22, sub="64 bytes"),
                       box("fast", 3.0, 0.9, BLUE, size=22, sub="sign and verify")).arrange(RIGHT, buff=0.4)
        n = chip("nonce = hash(private key material, message): not random", YELLOW, 20)
        ec = chip("ECDSA: random nonce per signature; reuse one -> private key from two signatures", RED, 19)
        ps = chip("reportedly the PlayStation 3 signing key, 2010: the same nonce every time", RED, 19)
        det = chip("Ed25519: same message -> same signature; no RNG to get wrong", GREEN, 20)
        fit(VGroup(a, sizes, n, ec, ps, det).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, up(a))
        self.L(1, LaggedStart(*[up(s) for s in sizes], lag_ratio=0.3, run_time=1.2))
        self.L(2, up(n))
        self.L(3, up(ec))
        self.L(4, up(ps))
        self.L(5, up(det))


# ---------------------------------------------------------------- demo: sign
C_SIG = "wc -c < msg.sig; od -An -tx1 msg.sig | head -2"


class DemoSign(Sec):
    SID = "demo_sign"

    def body(self):
        t = title("Signing with OpenSSL")
        lines = (cmd("openssl genpkey -algorithm ed25519 -out alice.key")
                 + cmd("openssl pkey -in alice.key -pubout -out alice.pub")
                 + cmd("cat alice.pub")
                 + cmd("openssl pkey -in alice.pub -pubin -outform DER | wc -c")
                 + cmd("echo 'pay bob 10 euros' > msg.txt")
                 + cmd("openssl pkeyutl -sign -inkey alice.key -rawin -in msg.txt -out msg.sig")
                 + cmd(C_SIG))
        a = tm(lines, 18)
        fit(a)
        reveal(a, 0)
        self.add(t)
        self.add(a)
        self.L(0, show(a, 0, 1), Create(x := hl(a.lines[0], YELLOW)))
        self.L(1, show(a, 1, 6), Transform(x, hl(VGroup(*a.lines[2:6]), GREEN)))
        self.L(2, show(a, 6, 8), Transform(x, hl(a.lines[7], GREEN)))
        self.L(3, show(a, 8, 9), Transform(x, hl(a.lines[8], BLUE)))
        self.L(4, show(a, 9, 10), Transform(x, hl(a.lines[9], PURPLE)))
        self.L(5, show(a, 10, 14), Transform(x, hl(VGroup(*a.lines[11:14]), PURPLE)))


C_V = "openssl pkeyutl -verify -pubin -inkey alice.pub -rawin -in msg.txt -sigfile msg.sig"
C_TWICE = "openssl pkeyutl -sign -inkey alice.key -rawin -in msg.txt | cmp - msg.sig && echo same signature twice"


class DemoVerify(Sec):
    SID = "demo_verify"

    def body(self):
        t = title("Verifying, tampering, signing twice")
        k = [i for i, l in enumerate(OUT) if l == "$ " + C_V]
        v1 = [cut(OUT[k[0]], 84), OUT[k[0] + 1]]
        v2 = [cut(OUT[k[1]], 84), OUT[k[1] + 1]]
        lines = (v1 + ["$ echo 'pay bob 99 euros' > msg.txt"] + v2
                 + ["$ echo 'pay bob 10 euros' > msg.txt"] + cmd(C_TWICE, 84))
        a = tm(lines, 18, head=CUT)
        nx = chip("we can sign. Now the real problem.", YELLOW, 21)
        fit(VGroup(a, nx).arrange(DOWN, buff=0.4))
        reveal(a, 0)
        self.add(t, a)
        self.L(0, show(a, 0, 2), Create(x := hl(a.lines[1], GREEN)))
        self.L(1, show(a, 2, 4), Transform(x, hl(a.lines[2], YELLOW)))
        self.L(2, show(a, 4, 5), Transform(x, hl(a.lines[4], RED)))
        self.L(3, show(a, 5, 8), Transform(x, hl(a.lines[7], GREEN)))
        self.L(4, FadeOut(x), up(nx))


# ---------------------------------------------------------------- whose key
class KeyProblem(Sec):
    SID = "key_problem"

    def body(self):
        t = title("Whose key is it?")
        alice = box("Alice", 2.2, 0.8, BLUE, size=22)
        mal = box("Mallory", 2.4, 0.8, RED, size=22)
        bob = box("Bob", 2.2, 0.8, GREEN, size=22)
        row = VGroup(alice, mal, bob).arrange(RIGHT, buff=1.8)
        q = chip("a valid signature proves: someone with this private key signed", BLUE, 20)
        sv = chip("Mallory's signatures verify perfectly, with Mallory's key", RED, 20)
        need = chip("needed: a trusted statement \"this key belongs to this name\"", YELLOW, 20)
        cert = chip("a signed statement binding a name to a key = a certificate", GREEN, 21)
        fit(VGroup(q, row, sv, need, cert).arrange(DOWN, buff=0.45), top=2.4)
        row.shift(DOWN * 0.15)
        a1 = arrow(mal, alice, RED)
        l1 = T("\"I am Bob, here is my key\"", 17, RED).next_to(a1, UP, buff=0.1)
        self.add(t)
        self.L(0, up(q))
        self.L(1, FadeIn(row), GrowArrow(a1), FadeIn(l1))
        self.L(2, up(sv))
        self.L(3, up(need))
        self.L(4, up(cert))


class Certificate(Sec):
    SID = "certificate"

    def body(self):
        t = title("An X.509 certificate (RFC 5280)")
        rows = [("subject", "the name: for a server, its host name", BLUE),
                ("public key", "the subject's key", GREEN),
                ("issuer + validity", "who signed it; not before, not after", YELLOW),
                ("extensions", "what it may be used for", PURPLE),
                ("signature", "the issuer's signature over all of the above", RED)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 3.4, 0.75, c, size=21), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        fit(g)
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, up(g[i]))


# ---------------------------------------------------------------- x509 text
C_TXT = "openssl x509 -in leaf.crt -noout -text | grep -v -E '^ +[0-9a-f]{2}:'"
TXT = run(C_TXT)


class X509Text(Sec):
    SID = "x509_text"

    def body(self):
        t = title("Our server certificate")
        n = at(TXT, "X509v3 extensions")
        a = tm(["$ " + C_TXT] + TXT[:n] + ["    ... (extensions on a later slide)"], 17,
               head=ENV + "  (shortened: extensions and signature left out)")
        fit(a)
        o = 1
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[at(TXT, "Version") + o:at(TXT, "Signature Algorithm") + o + 1]), BLUE)))
        self.L(2, Transform(x, VGroup(hl(a.lines[at(TXT, "Issuer:") + o], YELLOW), hl(a.lines[at(TXT, "Subject:") + o], GREEN))))
        self.L(3, Transform(x, hl(VGroup(*a.lines[at(TXT, "Not Before") + o:at(TXT, "Not After") + o + 1]), YELLOW)))
        self.L(4, Transform(x, hl(VGroup(*a.lines[at(TXT, "Subject Public Key Info") + o:n + o]), GREEN)))
        self.L(5, Transform(x, hl(a.lines[-1], PURPLE)))


C_ASN = "openssl asn1parse -in leaf.crt | head -4; openssl asn1parse -in leaf.crt | tail -3"


class Asn1(Sec):
    SID = "asn1"

    def body(self):
        t = title("Inside: to-be-signed, algorithm, signature")
        a = tm(cmd(C_ASN, 84), 18)
        tbs = box("to be signed (294 bytes)", 4.6, 0.8, BLUE, size=20)
        alg = box("algorithm: ED25519", 3.6, 0.8, YELLOW, size=20)
        sg = box("signature (64 bytes)", 3.6, 0.8, RED, size=20)
        bx = VGroup(tbs, alg, sg).arrange(RIGHT, buff=0.2)
        cov = chip("the signature covers exactly the to-be-signed bytes", PURPLE, 20)
        fit(VGroup(a, bx, cov).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(tbs), Create(x := hl(a.lines[2], BLUE)))
        self.L(2, FadeIn(alg), Transform(x, hl(VGroup(*a.lines[5:7]), YELLOW)))
        self.L(3, FadeIn(sg), Transform(x, hl(a.lines[7], RED)))
        self.L(4, up(cov))


# ---------------------------------------------------------------- chains
class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("Chains of trust")
        root = box("Tiny Root CA", 3.4, 0.9, GREEN, size=22, sub="self-signed, in the trust store")
        inter = box("Tiny Intermediate CA", 3.8, 0.9, YELLOW, size=22, sub="signed by the root")
        leaf = box("server.test", 3.4, 0.9, BLUE, size=22, sub="signed by the intermediate")
        col = VGroup(root, inter, leaf).arrange(DOWN, buff=0.7).shift(LEFT * 3.2)
        fit(VGroup(col), top=2.4)
        col.shift(LEFT * 3.2)
        a1 = arrow(root, inter, DIM, how="down")
        a2 = arrow(inter, leaf, DIM, how="down")
        s1 = T("signs", 17, DIM).next_to(a1, RIGHT, buff=0.1)
        s2 = T("signs", 17, DIM).next_to(a2, RIGHT, buff=0.1)
        ts = term(["$ " + "awk '/BEGIN CERT/' /etc/ssl/certs/ca-certificates.crt | wc -l"]
                  + run("awk '/BEGIN CERT/' /etc/ssl/certs/ca-certificates.crt | wc -l"), 16, head=ENV)
        ts.scale_to_fit_width(6.2).move_to([3.4, 1.6, 0])
        off = chip("root key offline; replace a bad intermediate", YELLOW, 18).move_to([3.4, 0.2, 0])
        walk = chip("verify: walk up to a trusted root, a signature per step", GREEN, 18).move_to([3.4, -1.0, 0])
        self.add(t)
        self.L(0, FadeIn(leaf), FadeIn(inter))
        self.L(1, FadeIn(root))
        self.L(2, FadeIn(ts), Create(x := hl(ts.lines[1], GREEN)))
        self.L(3, GrowArrow(a1), FadeIn(s1), GrowArrow(a2), FadeIn(s2))
        self.L(4, up(off))
        self.L(5, up(walk), Indicate(leaf), Indicate(inter), Indicate(root))


# ---------------------------------------------------------------- building it
BUILD = ["openssl genpkey -algorithm ed25519 -out root.key",
         "openssl req -x509 -new -key root.key -subj '/CN=Tiny Root CA' -days 3650 -set_serial 1 -config ext.cnf -extensions v3_root -out root.crt",
         "openssl genpkey -algorithm ed25519 -out inter.key",
         "openssl req -new -key inter.key -subj '/CN=Tiny Intermediate CA' -out inter.csr",
         "openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key -set_serial 4097 -days 1825 -extfile ext.cnf -extensions v3_inter -out inter.crt",
         "openssl genpkey -algorithm ed25519 -out leaf.key",
         "openssl req -new -key leaf.key -subj '/CN=server.test' -out leaf.csr",
         "openssl x509 -req -in leaf.csr -CA inter.crt -CAkey inter.key -set_serial 8193 -days 90 -extfile ext.cnf -extensions v3_leaf -out leaf.crt"]


class BuildCa(Sec):
    SID = "build_ca"

    def body(self):
        t = title("Building the tiny CA")
        lines = []
        for c in BUILD:
            lines += cmd(c, 92)
        a = tm(lines, 17, head=CUT)
        fit(a)
        idx = [i for i, l in enumerate(lines) if l.startswith("$ ")]
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, Create(x := hl(VGroup(*a.lines[idx[0]:idx[2]]), GREEN)))
        self.L(2, Transform(x, hl(VGroup(*a.lines[idx[2]:idx[4]]), YELLOW)))
        self.L(3, Transform(x, hl(VGroup(*a.lines[idx[4]:idx[5]]), YELLOW)))
        self.L(4, Transform(x, hl(VGroup(*a.lines[idx[5]:]), BLUE)))
        self.L(5, Transform(x, VGroup(*[hl(a.lines[i], PURPLE, buff=0.03) for i in (idx[1], idx[4], idx[7])])))


# ---------------------------------------------------------------- extensions
CNF = Path("demo/ext.cnf").read_text(encoding="utf-8").splitlines()


class Extensions(Sec):
    SID = "extensions"

    def body(self):
        t = title("Extensions: the policy")
        cn = code(CNF[at(CNF, "[v3_inter]"):], 15, head="demo/ext.cnf (from [v3_inter])", language="ini")
        n = at(TXT, "X509v3 extensions")
        ex = tm(TXT[n:at(TXT, "DNS:server.test") + 1], 15, head="openssl x509 -text, leaf.crt (part)")
        g = fit(VGroup(cn, ex).arrange(RIGHT, buff=0.3, aligned_edge=UP))
        self.add(t)
        self.L(0, FadeIn(g))
        self.L(1, Create(x := VGroup(hl(cn.lines[1], YELLOW), hl(VGroup(*ex.lines[1:3]), YELLOW))))
        self.L(2, Transform(x, hl(cn.lines[1], RED)))
        self.L(3, Transform(x, VGroup(hl(cn.lines[2], BLUE), hl(VGroup(*ex.lines[3:5]), BLUE))))
        self.L(4, Transform(x, hl(VGroup(*ex.lines[5:7]), GREEN)))
        self.L(5, Transform(x, hl(VGroup(*ex.lines[7:9]), PURPLE)))


# ---------------------------------------------------------------- verify
V_OK = "openssl verify -CAfile root.crt -untrusted inter.crt leaf.crt"
V_CH = "openssl verify -CAfile root.crt -untrusted inter.crt -show_chain leaf.crt"
V_NO = "openssl verify -CAfile root.crt leaf.crt"


class VerifyOk(Sec):
    SID = "verify_ok"

    def body(self):
        t = title("openssl verify")
        a = tm(cmd(V_OK) + cmd(V_CH) + cmd(V_NO), 18)
        mis = chip("classic misconfiguration: the server sends no intermediate", RED, 20)
        fit(VGroup(a, mis).arrange(DOWN, buff=0.3))
        reveal(a, 1)
        self.add(t, a)
        self.L(0, Create(x := hl(a.lines[0], BLUE)))
        self.L(1, show(a, 1, 2), Transform(x, hl(a.lines[1], GREEN)))
        self.L(2, show(a, 2, 8), Transform(x, hl(VGroup(*a.lines[5:8]), GREEN)))
        self.L(3, show(a, 8, 12), Transform(x, hl(a.lines[10], RED)))
        self.L(4, Indicate(a.lines[10], color=RED))
        self.L(5, up(mis))


V_H1 = "openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname server.test leaf.crt"
V_H2 = "openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname bank.example leaf.crt"
V_T = "openssl verify -CAfile root.crt -untrusted inter.crt -attime $(date -d '+100 days' +%s) leaf.crt"


class Checks(Sec):
    SID = "checks"

    def body(self):
        t = title("The right name, at the right time")
        a = tm(cmd(V_H1, 84) + cmd(V_H2, 84) + cmd(V_T, 84), 18, head=CUT)
        sh = chip("90 days: a stolen key stays useful for a short time", YELLOW, 20)
        fit(VGroup(a, sh).arrange(DOWN, buff=0.3))
        reveal(a, 0)
        self.add(t, a)
        self.L(0, 0.3)
        self.L(1, show(a, 0, 2), Create(x := hl(a.lines[1], GREEN)))
        self.L(2, show(a, 2, 6), Transform(x, hl(a.lines[4], RED)))
        self.L(3, show(a, 6, 10), Transform(x, hl(a.lines[8], RED)))
        self.L(4, up(sh))


# ---------------------------------------------------------------- attacks
TAM = Path("demo/tamper.py").read_text(encoding="utf-8").splitlines()
A_T = "openssl verify -CAfile root.crt -untrusted inter.crt evil.crt"


class AttackTamper(Sec):
    SID = "attack_tamper"

    def body(self):
        t = title("Attack 1: edit the certificate")
        c = code(TAM[at(TAM, "der = bytearray"):at(TAM, "der[i +") + 1], 17, head="demo/tamper.py (excerpt)", language="python")
        a = tm(cmd("python3 tamper.py leaf.crt evil.crt") + cmd(A_T)[:4], 17, head=ENV + "  (shortened: OpenSSL's internal error line left out)")
        cov = chip("no editing: only a new signature makes a new certificate", GREEN, 20)
        fit(VGroup(c, a, cov).arrange(DOWN, buff=0.3))
        reveal(a, 0)
        self.add(t)
        self.L(0, FadeIn(c), FadeIn(a))
        self.L(1, show(a, 0, 2), Create(x := hl(a.lines[1], YELLOW)))
        self.L(2, show(a, 2, 6), Transform(x, hl(a.lines[4], RED)))
        self.L(3, Indicate(a.lines[3], color=RED))
        self.L(4, FadeOut(x), up(cov))


A_C1 = "openssl x509 -req -in bank.csr -CA leaf.crt -CAkey leaf.key -set_serial 666 -days 90 -extfile ext.cnf -extensions v3_leaf -out bank.crt"
A_C2 = "cat inter.crt leaf.crt > untrusted.pem && openssl verify -CAfile root.crt -untrusted untrusted.pem bank.crt"


class AttackCa(Sec):
    SID = "attack_ca"

    def body(self):
        t = title("Attack 2: a server acting as a CA")
        a = tm(cmd("openssl req -new -key leaf.key -subj '/CN=bank.example' -out bank.csr", 88) + cmd(A_C1, 88) + cmd(A_C2, 88), 17, head=CUT)
        fit(a)
        reveal(a, 0)
        self.add(t, a)
        self.L(0, show(a, 0, 1))
        self.L(1, show(a, 1, 4), Create(x := hl(VGroup(*a.lines[2:4]), YELLOW)))
        self.L(2, show(a, 4, 12), Transform(x, hl(a.lines[11], RED)))
        self.L(3, Transform(x, hl(VGroup(*a.lines[5:7]), RED)))
        self.L(4, Transform(x, hl(VGroup(*a.lines[7:9]), RED)))
        self.L(5, Transform(x, hl(VGroup(*a.lines[9:11]), RED)))


A_R1 = "openssl req -x509 -new -key mallory.key -subj '/CN=Tiny Root CA' -days 3650 -set_serial 1 -config ext.cnf -extensions v3_root -out fake_root.crt"
A_R2 = "openssl x509 -req -in leaf.csr -CA fake_root.crt -CAkey mallory.key -set_serial 7 -days 90 -extfile ext.cnf -extensions v3_leaf -out fake_leaf.crt"
A_R3 = "openssl verify -CAfile root.crt fake_leaf.crt"


class AttackRoot(Sec):
    SID = "attack_root"

    def body(self):
        t = title("Attack 3: a fake root with the same name")
        a = tm(cmd("openssl genpkey -algorithm ed25519 -out mallory.key", 88) + cmd(A_R1, 88) + cmd(A_R2, 88) + cmd(A_R3, 88), 17, head=CUT)
        nm = chip("names are labels; trust is the root's key in the trust store", GREEN, 20)
        ak = chip("likely: authority key id does not match the real root's key", BLUE, 19)
        fit(VGroup(a, nm, ak).arrange(DOWN, buff=0.25))
        reveal(a, 0)
        self.add(t, a)
        self.L(0, show(a, 0, 2), Create(x := hl(a.lines[1], RED)))
        self.L(1, show(a, 2, 5), Transform(x, hl(VGroup(*a.lines[3:5]), RED)))
        self.L(2, show(a, 5, 9), Transform(x, hl(a.lines[7], RED)))
        self.L(3, up(nm))
        self.L(4, up(ak))


class RealWorld(Sec):
    SID = "real_world"

    def body(self):
        t = title("In the real world")
        items = chips(["revocation: CRLs and OCSP; checking is patchy -> short lifetimes",
                       "Certificate Transparency: every public cert in append-only logs",
                       "lifetimes shrinking: 200 days from 2026, 47 days by 2029 (recalled)",
                       "mistakes: no intermediate, no host-name check, verification turned off",
                       "protect the private keys: the certificate is public, the key is the secret"], BLUE, 20)
        for ch, c in zip(items, (YELLOW, PURPLE, BLUE, RED, GREEN)):
            ch[0].set_stroke(c)
        fit(items, top=2.3)
        self.add(t)
        self.L(0, 0.3)
        for i in range(5):
            self.L(i + 1, up(items[i]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("signature", "only the key holder signs, anyone verifies; Ed25519: 32 B key, 64 B sig", YELLOW),
                ("certificate", "a signed statement: name <-> public key, validity, extensions", PURPLE),
                ("chain", "trusted root -> intermediate -> server; signature + constraints per link", GREEN),
                ("attacks", "tampered: error 7;  server as CA: 79, 25, 32;  fake root: 20", RED)]
        g = VGroup()
        for n, d, c in rows:
            r = VGroup(box(n, 2.6, 0.7, c, size=21), T(d, 20, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("Next in crypto  ·  crypto08: the TLS 1.3 handshake", BLUE, 21)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, 0.3)
        self.L(1, up(g[0]))
        self.L(2, up(g[1]))
        self.L(3, up(g[2]))
        self.L(4, up(g[3]))
        self.L(5, up(nx))
