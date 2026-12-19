"""tools06 scenes. Every terminal panel is copied from demo/out.txt (the real run of
demo/run.sh on a small VPS: Ubuntu 24.04, git 2.43.0). Long command lines are cut at the
right edge and the panel head says so."""
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, hl, term, title, cells,
)

ENV = "bash  (small VPS: Ubuntu 24.04, git 2.43.0)"
CUTH = ENV + "  (shortened: long lines cut at the right)"
TOP, BOT = 2.55, -2.5
OUT = Path("demo/out.txt").read_text(encoding="utf-8").splitlines()


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def run(cmd, after=None):
    """Lines printed by `$ cmd` in demo/out.txt (up to the next blank line); with
    after=, the first occurrence that follows the command `after`."""
    k = OUT.index("$ " + cmd, OUT.index("$ " + after) if after else 0)
    res = []
    for i in range(k + 1, len(OUT)):
        l = OUT[i]
        if l.startswith("$ "):
            break
        if l == "" and (i + 1 == len(OUT) or OUT[i + 1].startswith("$ ")):
            break          # a blank line inside the output (commit message) is kept
        res.append(l)
    return res


def cut(l, n=80):
    l = l.replace("\t", "  ")
    return l if len(l) <= n else l[:n - 3] + "..."


def cmd(c, n=80, keep=None, after=None):
    """['$ c', output...] with long lines cut to n chars."""
    out = run(c, after)
    if keep is not None:
        out = out[:keep]
    return [cut("$ " + c, n)] + [cut(l, n) for l in out]


def tm(lines, size=18, head=ENV, **kw):
    return term(lines, size, head=head, **kw)


def reveal(t, upto=0):
    for ln in t.lines[upto:]:
        ln.set_opacity(0)


def show(t, a, b):
    return VGroup(*t.lines[a:b]).animate.set_opacity(1)


def chips(items, color=BLUE, size=21, buff=0.18):
    return VGroup(*[chip(s, color, size) for s in items]).arrange(DOWN, buff=buff)


def up(m):
    return FadeIn(m, shift=UP * 0.2)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  TOOLS  ·  06", 20, BLUE, weight="BOLD")
        big = T("Git internals", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("what git add and git commit write to disk", DIM, 20).next_to(bar, DOWN, buff=0.4)
        t1 = chip("a commit built by hand, with plumbing commands only", BLUE, 22).next_to(prev, DOWN, buff=0.3)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("hash a blob ourselves", "zlib objects", "tree", "commit", "ref")]).arrange(RIGHT, buff=0.2)
        t2.next_to(t1, DOWN, buff=0.2)
        t3 = VGroup(*[chip(s, PURPLE, 20) for s in ("git gc", "packfiles", "a 17-byte delta")]).arrange(RIGHT, buff=0.25)
        t3.next_to(t2, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  git 2.43  ·  every hash is real", 20, GREEN).next_to(t3, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, t1, t2, t3, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, up(t1))
        self.L(2, LaggedStart(*[up(c) for c in t2], lag_ratio=0.3, run_time=1.6))
        self.L(3, LaggedStart(*[up(c) for c in t3], lag_ratio=0.3, run_time=1.2))
        self.L(4, up(env))


# ---------------------------------------------------------------- the model
class Model(Sec):
    SID = "model"

    def body(self):
        t = title("The whole model")
        store = box("object store", 3.6, 1.0, BLUE, size=26, sub="key -> bytes")
        refs = box("refs", 3.6, 1.0, PURPLE, size=26, sub="name -> hash")
        two = VGroup(store, refs).arrange(RIGHT, buff=2.0)
        b = box("some bytes", 2.6, 0.8, FG, size=22)
        h = box("SHA-1", 1.8, 0.8, YELLOW, size=22)
        k = box("key: 40 hex digits", 3.4, 0.8, GREEN, size=22)
        row = VGroup(b, h, k).arrange(RIGHT, buff=0.8)
        same = chip("same content -> same key, on every machine", GREEN, 21)
        never = chip("never edited in place: a changed file is a new object", YELLOW, 21)
        ref = chip("refs/heads/main: a file holding one hash", PURPLE, 21)
        rest = chip("history, branches, merges: all built from these two", BLUE, 21)
        low = VGroup(same, never, ref, rest).arrange(DOWN, buff=0.15)
        fit(VGroup(two, row, low).arrange(DOWN, buff=0.4))
        a1, a2 = arrow(b, h), arrow(h, k)
        self.add(t)
        self.L(0, [FadeIn(store), FadeIn(refs)])
        self.L(1, FadeIn(b), GrowArrow(a1), FadeIn(h), GrowArrow(a2), FadeIn(k))
        self.L(2, up(same))
        self.L(3, up(never))
        self.L(4, up(ref), Indicate(refs, color=PURPLE))
        self.L(5, up(rest))


class Types(Sec):
    SID = "types"

    def body(self):
        t = title("Four kinds of object")
        bs = VGroup(box("blob", 2.9, 1.5, GREEN, size=28, sub="file contents\nno name, no mode"),
                    box("tree", 2.9, 1.5, YELLOW, size=28, sub="directory listing\nmode type hash name"),
                    box("commit", 2.9, 1.5, BLUE, size=28, sub="tree + parents\nauthor, message"),
                    box("tag", 2.9, 1.5, PURPLE, size=28, sub="annotated tag\nnames an object")).arrange(RIGHT, buff=0.3)
        note = chip("we build the first three by hand, in that order", GREEN, 22)
        fit(VGroup(bs, note).arrange(DOWN, buff=0.8), top=1.8)
        self.add(t)
        self.L(0, 0.2)
        for i in range(4):
            self.L(i + 1, up(bs[i]))
        self.L(5, up(note), Create(x := hl(VGroup(*bs[:3]), GREEN)))


# ---------------------------------------------------------------- blobs
C_INIT = "git init -q -b main repo && ls repo/.git"
C_HASH = "echo 'hello' | git hash-object -w --stdin"
C_SHA = "printf 'blob 6\\0hello\\n' | sha1sum"


class Blob(Sec):
    SID = "blob"

    def body(self):
        t = title("A blob, hashed by hand")
        init = tm(cmd(C_INIT), 16)
        hsh = tm(cmd(C_HASH), 18)
        hdr = VGroup(*[box(s, w, 0.7, c, size=20) for s, w, c in (
            ("blob", 1.1, YELLOW), ("space", 1.1, DIM), ("6", 0.6, YELLOW), ("\\0", 0.7, RED),
            ("hello", 1.2, GREEN), ("\\n", 0.7, GREEN))]).arrange(RIGHT, buff=0.04)
        hl_ = T("what Git hashes: header, then content", 18, DIM).next_to(hdr, UP, buff=0.12)
        sha = tm(cmd(C_SHA), 18)
        right = VGroup(hsh, VGroup(hl_, hdr), sha).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(VGroup(init, right).arrange(RIGHT, buff=0.5, aligned_edge=UP))
        reveal(hsh, 1)
        reveal(sha, 1)
        self.add(t)
        self.L(0, FadeIn(init))
        self.L(1, FadeIn(hsh))
        self.L(2, show(hsh, 1, 2), Create(x := hl(hsh.lines[1], GREEN)))
        self.L(3, FadeIn(hl_), FadeIn(hdr[:4], lag_ratio=0.2))
        self.L(4, LaggedStart(*[Indicate(c, color=YELLOW) for c in hdr], lag_ratio=0.3, run_time=2.0), FadeIn(hdr[4:]))
        self.L(5, FadeIn(sha), show(sha, 1, 2), Transform(x, hl(VGroup(hsh.lines[1], sha.lines[1]), GREEN)))


C_FIND = "find .git/objects -type f"
C_INF = "python3 ../inflate.py .git/objects/ce/013625030ba8dba906f756967f9e9ca394464a"
C_CT = "git cat-file -t ce0136"
C_CP = "git cat-file -p ce0136"


class Loose(Sec):
    SID = "loose"

    def body(self):
        t = title("A loose object on disk")
        f = tm(cmd(C_FIND), 18)
        path = VGroup(chip(".git/objects/", DIM, 22), chip("ce/", YELLOW, 22), chip("013625030ba8...464a", BLUE, 22)).arrange(RIGHT, buff=0.1)
        lab = VGroup(T("first 2 hex digits: a directory", 18, YELLOW), T("other 38: the file name", 18, BLUE)).arrange(RIGHT, buff=0.8)
        lab.next_to(path, DOWN, buff=0.12)
        z = chip("zlib-compressed: starts with bytes 78 01", PURPLE, 21)
        inf = tm(cmd(C_INF), 17, head=ENV)
        ct = tm(cmd(C_CT) + cmd(C_CP), 18)
        pre = chip("any unique prefix of a hash is a name: ce0136", GREEN, 21)
        g = VGroup(f, VGroup(path, lab), z, inf, VGroup(ct, pre).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.28)
        fit(g)
        self.add(t)
        self.L(0, FadeIn(f))
        self.L(1, FadeIn(path), FadeIn(lab))
        self.L(2, up(z))
        self.L(3, FadeIn(inf), Create(x := hl(inf.lines[2], GREEN)))
        self.L(4, FadeIn(ct), FadeOut(x))
        self.L(5, up(pre))


# ---------------------------------------------------------------- index
C_UI = "git update-index --add --cacheinfo 100644,ce013625030ba8dba906f756967f9e9ca394464a,hello.txt"
C_LS = "git ls-files --stage"
C_XXD = "xxd .git/index | head -2"


class Index(Sec):
    SID = "index"

    def body(self):
        t = title("The index (staging area)")
        idea = chip("a blob has no name: the index gives it a path", YELLOW, 22)
        ent = VGroup(box("path", 2.2, 0.7, FG, size=20), box("mode", 1.6, 0.7, PURPLE, size=20),
                     box("blob hash", 2.4, 0.7, GREEN, size=20)).arrange(RIGHT, buff=0.04)
        el = T(".git/index: one entry per path of the next commit", 18, DIM).next_to(ent, UP, buff=0.12)
        ui = tm(cmd(C_UI, 92), 16, head=CUTH)
        ls = tm(cmd(C_LS), 18)
        stg = chip("stage 0 normally; 1, 2, 3 = base, ours, theirs in a merge conflict", BLUE, 20)
        xx = tm(cmd(C_XXD), 18)
        g = VGroup(idea, VGroup(el, ent), ui, ls, stg, xx).arrange(DOWN, buff=0.25)
        fit(g)
        self.add(t)
        self.L(0, up(idea))
        self.L(1, FadeIn(el), FadeIn(ent))
        self.L(2, FadeIn(ui))
        self.L(3, FadeIn(ls), Create(x := hl(ls.lines[1], GREEN)))
        self.L(4, up(stg), FadeOut(x))
        lab = VGroup(T("D I R C", 18, YELLOW), T("version 2", 18, YELLOW), T("1 entry", 18, YELLOW)).arrange(RIGHT, buff=0.5)
        lab.next_to(xx, RIGHT, buff=0.3)
        if lab.get_right()[0] > 6.9:
            lab.next_to(xx, LEFT, buff=0.3)
        self.L(5, FadeIn(xx), Create(y := hl(xx.lines[1], YELLOW)), FadeIn(lab))


# ---------------------------------------------------------------- trees
C_WT = "git write-tree"
C_CPT = "git cat-file -p aaa96c"
C_MK1 = "printf '100644 blob ce013625030ba8dba906f756967f9e9ca394464a\\thello.txt\\n' | git mktree"


class Tree(Sec):
    SID = "tree"

    def body(self):
        t = title("A tree: names and modes")
        a = tm(cmd(C_WT) + cmd(C_CPT), 18)
        modes = VGroup(*[chip(s, c, 19) for s, c in (
            ("100644  file", GREEN), ("100755  executable", GREEN), ("120000  symlink", BLUE),
            ("040000  tree (directory)", YELLOW), ("160000  submodule", PURPLE))]).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        chm = chip("chmod +x is noticed; a change of owner is not", RED, 20)
        mk = tm(cmd(C_MK1, 92), 16, head=CUTH)
        left = VGroup(a, mk).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        right = VGroup(modes, chm).arrange(DOWN, buff=0.3)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        reveal(a, 2)
        reveal(mk, 1)
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 2), Create(x := hl(a.lines[1], GREEN)))
        self.L(1, show(a, 2, 4), Transform(x, hl(a.lines[3], YELLOW)))
        self.L(2, FadeOut(x), LaggedStart(*[up(m) for m in modes], lag_ratio=0.3, run_time=2.0))
        self.L(3, up(chm))
        self.L(4, FadeIn(mk))
        self.L(5, show(mk, 1, 2), Create(y := hl(VGroup(a.lines[1], mk.lines[1]), GREEN)))


C_MK2 = "printf '040000 tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7\\tdocs\\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\\thello.txt\\n' | git mktree"
C_LT = "git ls-tree -r -t 584d64"


class Nested(Sec):
    SID = "nested"

    def body(self):
        t = title("A subdirectory is another tree")
        mk = tm(cmd(C_MK2, 92), 16, head=CUTH)
        lt = tm(cmd(C_LT), 16)
        root = box("tree 584d64", 2.8, 0.8, YELLOW, size=20)
        docs = box("tree aaa96c", 2.8, 0.8, YELLOW, size=20, sub="docs/")
        blob = box("blob ce0136", 2.8, 0.8, GREEN, size=20, sub="hello")
        dia = VGroup(root, VGroup(docs, blob).arrange(RIGHT, buff=2.2)).arrange(DOWN, buff=0.6)
        shared = chip("unchanged directories are shared the same way", BLUE, 20)
        unused = chip("no commit uses this tree: gc will throw it away", RED, 20)
        notes = VGroup(shared, unused).arrange(DOWN, buff=0.15)
        lower = VGroup(dia, notes).arrange(RIGHT, buff=0.5)
        fit(VGroup(mk, lt, lower).arrange(DOWN, buff=0.3))
        a1, a2, a3 = arrow(root, docs), arrow(root, blob), arrow(docs, blob, how="right")
        l1 = T("docs", 16, DIM).next_to(a1, LEFT, buff=0.05)
        l2 = T("hello.txt", 16, DIM).next_to(a2, RIGHT, buff=0.05)
        l3 = T("hello.txt", 16, DIM).next_to(a3, UP, buff=0.05)
        self.add(t)
        self.L(0, FadeIn(root), FadeIn(docs), GrowArrow(a1), FadeIn(l1))
        self.L(1, FadeIn(mk))
        self.L(2, FadeIn(lt))
        self.L(3, Create(x := hl(VGroup(*lt.lines[2:4]), GREEN)), FadeIn(blob), [GrowArrow(a2), GrowArrow(a3), FadeIn(l2), FadeIn(l3)])
        self.L(4, up(shared))
        self.L(5, up(unused), FadeOut(x))


# ---------------------------------------------------------------- commits
C_CTREE = "echo 'first commit, by hand' | git commit-tree aaa96c"
C_CPC = "git cat-file -p 0e705a"
C_WC = "git cat-file commit 0e705a | wc -c"
C_HO = "git cat-file commit 0e705a | git hash-object -t commit --stdin"


class Commit(Sec):
    SID = "commit"

    def body(self):
        t = title("A commit, by hand")
        a = tm(cmd(C_CTREE) + cmd(C_CPC), 18)
        b = tm(cmd(C_WC) + cmd(C_HO), 18)
        unix = chip("1797391800 = Unix seconds;  +0530 = time zone", YELLOW, 20)
        root = chip("no parent line: a root commit", PURPLE, 20)
        g = VGroup(a, VGroup(unix, root).arrange(DOWN, buff=0.15), b).arrange(DOWN, buff=0.3)
        fit(g)
        reveal(a, 1)
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, show(a, 1, 2), Create(x := hl(a.lines[1], GREEN)))
        self.L(2, show(a, 2, len(a.lines)), Transform(x, hl(VGroup(*a.lines[3:]), BLUE)))
        self.L(3, Transform(x, hl(VGroup(*a.lines[4:6]), YELLOW)), up(unix))
        self.L(4, FadeOut(x), up(root))
        self.L(5, FadeIn(b), Create(y := hl(VGroup(b.lines[1], b.lines[3]), GREEN)))


# ---------------------------------------------------------------- refs
C_LOGM = "git log --oneline main"
C_UR1 = "git update-ref refs/heads/main 0e705a"
C_CAT = "cat .git/HEAD .git/refs/heads/main"
C_LOG = "git log --oneline"


class Refs(Sec):
    SID = "refs"

    def body(self):
        t = title("Refs: a branch is a file")
        a = tm(cmd(C_LOGM, 60, keep=1) + cmd(C_UR1, 60) + cmd(C_CAT, 60), 17, head=CUTH + ", 2 lines of hints left out")
        log = run(C_LOG)
        b = tm(["$ " + C_LOG, log[0]] if log else ["$ " + C_LOG], 17)
        left = VGroup(a, b).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        hd = box("HEAD", 2.6, 0.8, BLUE, size=22, sub="ref: refs/heads/main")
        mn = box("refs/heads/main", 3.2, 0.8, PURPLE, size=22, sub="41 bytes: hash + newline")
        cm = box("commit 0e705a", 2.8, 0.8, GREEN, size=22)
        dia = VGroup(hd, mn, cm).arrange(DOWN, buff=0.6)
        cheap = chip("a new branch = a new tiny file; nothing is copied", GREEN, 20)
        right = VGroup(dia, cheap).arrange(DOWN, buff=0.4)
        fit(VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP))
        reveal(a, 2)
        a1, a2 = arrow(hd, mn, how="down"), arrow(mn, cm, how="down")
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 2), Create(x := hl(a.lines[1], RED)))
        self.L(1, show(a, 2, 3), Transform(x, hl(a.lines[2], YELLOW)))
        self.L(2, show(a, 3, 5), Transform(x, hl(a.lines[4], BLUE)), FadeIn(hd), GrowArrow(a1), FadeIn(mn))
        self.L(3, show(a, 5, 6), Transform(x, hl(a.lines[5], PURPLE)), GrowArrow(a2), FadeIn(cm))
        self.L(4, FadeIn(b), Transform(x, hl(b.lines[-1], GREEN)))
        self.L(5, up(cheap))


# ---------------------------------------------------------------- second commit
C_BYE = "echo 'bye' | git hash-object -w --stdin"
C_MK3 = "printf '100644 blob b023018cabc396e7692c70bbf5784a93d3f738ab\\tbye.txt\\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\\thello.txt\\n' | git mktree"
C_CT2 = "echo 'add bye.txt' | git commit-tree 02671c -p main"
C_CP2 = "git cat-file -p e0f762"
C_UR2 = "git update-ref refs/heads/main e0f762"


class Second(Sec):
    SID = "second"

    def body(self):
        t = title("A second commit, with a parent")
        a = tm(cmd(C_BYE, 70) + cmd(C_MK3, 70) + cmd(C_CT2, 70), 16, head=CUTH)
        b = tm(cmd(C_CP2, 70), 16)
        c = tm(cmd(C_UR2, 70) + cmd(C_LOG, 70, after=C_UR2), 16)
        reuse = chip("hello.txt -> ce0136 again: only one new blob", GREEN, 20)
        g = VGroup(a, reuse, VGroup(b, c).arrange(RIGHT, buff=0.3, aligned_edge=UP)).arrange(DOWN, buff=0.25)
        fit(g)
        reveal(a, 0)
        self.add(t)
        self.L(0, FadeIn(a), show(a, 0, 2))
        self.L(1, show(a, 2, 4))
        self.L(2, up(reuse))
        self.L(3, show(a, 4, 6), Create(x := hl(a.lines[5], GREEN)))
        self.L(4, FadeIn(b), Transform(x, hl(b.lines[2], PURPLE)))
        self.L(5, FadeIn(c), Transform(x, hl(VGroup(*c.lines[2:4]), GREEN)))


# ---------------------------------------------------------------- the graph
class Dag(Sec):
    SID = "dag"

    def body(self):
        t = title("What we built")
        mn = box("main", 1.8, 0.8, PURPLE, size=22)
        c2 = box("commit e0f762", 2.8, 0.8, BLUE, size=20, sub="add bye.txt")
        c1 = box("commit 0e705a", 2.8, 0.8, BLUE, size=20, sub="first commit")
        t2 = box("tree 02671c", 2.4, 0.8, YELLOW, size=20)
        t1 = box("tree aaa96c", 2.4, 0.8, YELLOW, size=20)
        by = box("blob b02301", 2.4, 0.8, GREEN, size=20, sub="bye")
        he = box("blob ce0136", 2.4, 0.8, GREEN, size=20, sub="hello")
        mn.move_to([-5.6, 1.6, 0]); c2.move_to([-2.3, 1.6, 0]); c1.move_to([-2.3, -0.4, 0])
        t2.move_to([1.2, 1.6, 0]); t1.move_to([1.2, -0.4, 0]); by.move_to([4.9, 2.1, 0]); he.move_to([4.9, 0.6, 0])
        a0 = arrow(mn, c2, how="right")
        ap = arrow(c2, c1, how="down")
        lp = T("parent", 16, DIM).next_to(ap, LEFT, buff=0.08)
        at2, at1 = arrow(c2, t2, how="right"), arrow(c1, t1, how="right")
        ab, ah2, ah1 = arrow(t2, by, how="right"), arrow(t2, he, how="right"), arrow(t1, he, how="right")
        merk = chip("a Merkle tree: one commit hash vouches for all history behind it", PURPLE, 20).move_to([0, -1.55, 0])
        reb = chip("rebase or amend an old commit: every later commit gets a new hash", RED, 20).move_to([0, -2.15, 0])
        self.add(t)
        self.L(0, [FadeIn(c1), FadeIn(c2)])
        self.L(1, FadeIn(mn), GrowArrow(a0), [GrowArrow(ap), FadeIn(lp)])
        self.L(2, [FadeIn(t2), FadeIn(t1), GrowArrow(at2), GrowArrow(at1)], [FadeIn(by), FadeIn(he), GrowArrow(ab), GrowArrow(ah2), GrowArrow(ah1)], Indicate(he, color=GREEN))
        self.L(3, LaggedStart(*[x[0].animate.set_stroke(RED) for x in (he, t1, t2, c1, c2)], lag_ratio=0.6, run_time=3.0))
        self.L(4, up(merk))
        self.L(5, up(reb))


# ---------------------------------------------------------------- porcelain
C_CO = "git checkout -q main -- . && ls"
C_ADD = "echo 'hello' > hello.txt && git add hello.txt && git write-tree"


class Porcelain(Sec):
    SID = "porcelain"

    def body(self):
        t = title("Porcelain does the same steps")
        pl = chip("plumbing: hash-object, update-index, write-tree, commit-tree, update-ref", DIM, 20)
        a = tm(cmd(C_CO), 18)
        b = tm(cmd(C_ADD), 18)
        same = chip("= the tree we built with mktree", GREEN, 20)
        r1 = VGroup(chip("git add", BLUE, 22), T("~", 28, DIM), chip("hash-object -w  +  update-index", YELLOW, 21)).arrange(RIGHT, buff=0.25)
        r2 = VGroup(chip("git commit", BLUE, 22), T("~", 28, DIM), chip("write-tree  +  commit-tree -p HEAD  +  update-ref", YELLOW, 21)).arrange(RIGHT, buff=0.25)
        r2b = T("plus hooks, the editor and the reflog", 18, DIM)
        msg = chip("error messages speak this language: objects, trees, refs", PURPLE, 20)
        g = VGroup(pl, VGroup(a, VGroup(b, same).arrange(DOWN, buff=0.15)).arrange(RIGHT, buff=0.4, aligned_edge=UP),
                   r1, VGroup(r2, r2b).arrange(DOWN, buff=0.1), msg).arrange(DOWN, buff=0.3)
        fit(g)
        self.add(t)
        self.L(0, up(pl))
        self.L(1, FadeIn(a))
        self.L(2, FadeIn(b), Create(x := hl(b.lines[1], GREEN)), up(same))
        self.L(3, up(r1))
        self.L(4, up(r2), FadeIn(r2b))
        self.L(5, up(msg))


# ---------------------------------------------------------------- packing
C_SEQ = "seq 1 2000 > numbers.txt && git add numbers.txt && git commit -q -m 'numbers' && git rev-parse --short HEAD"
C_SED = "sed -i 's/^1000$/one thousand/' numbers.txt && git commit -q -am 'edit one line' && git rev-parse --short HEAD"
C_CNT = "git count-objects -v"
C_GC = "git gc -q --prune=now && git count-objects -v"


def count_before():
    k = OUT.index("$ " + C_SED)
    k = OUT.index("$ " + C_CNT, k)
    res = []
    for l in OUT[k + 1:]:
        if l == "":
            break
        res.append(l)
    return res


class Packs(Sec):
    SID = "packs"

    def body(self):
        t = title("git gc: from loose objects to a pack")
        why = chip("one zlib file per object is wasteful for big histories", YELLOW, 20)
        a = tm(cmd(C_SEQ, 66) + cmd(C_SED, 66) + ["$ " + C_CNT] + count_before()[:4], 15, head=CUTH + ", last 4 lines left out")
        full = chip("each version stored in full, though they differ by one line", RED, 19)
        b = tm(cmd(C_GC, 66, keep=5), 15, head=ENV + "  (last 3 lines left out)")
        pr = chip("12, not 13: the unused docs tree was pruned", GREEN, 19)
        auto = chip("git gc --auto: above 6700 loose objects or 50 packs", BLUE, 19)
        left = VGroup(a, full).arrange(DOWN, buff=0.2)
        right = VGroup(b, pr, auto).arrange(DOWN, buff=0.2)
        fit(VGroup(why, VGroup(left, right).arrange(RIGHT, buff=0.35, aligned_edge=UP)).arrange(DOWN, buff=0.3))
        reveal(a, 0)
        self.add(t)
        self.L(0, up(why))
        self.L(1, FadeIn(a), show(a, 0, 4))
        self.L(2, show(a, 4, len(a.lines)), Create(x := hl(VGroup(*a.lines[5:7]), YELLOW)))
        self.L(3, up(full))
        self.L(4, FadeIn(b), Transform(x, hl(VGroup(*b.lines[1:6]), GREEN)))
        self.L(5, up(pr))
        self.L(6, up(auto))


C_LSP = "ls .git/objects/pack"


class Packfiles(Sec):
    SID = "packfiles"

    def body(self):
        t = title("Inside the pack directory")
        a = tm(cmd(C_LSP), 18)
        files = VGroup(box(".pack", 2.0, 0.9, BLUE, size=24, sub="the objects, compressed"),
                       box(".idx", 2.0, 0.9, YELLOW, size=24, sub="sorted hash -> offset"),
                       box(".rev", 2.0, 0.9, PURPLE, size=24, sub="offset -> hash")).arrange(RIGHT, buff=0.3)
        for f in files:
            f[0].stretch_to_fit_width(3.6)
        files.arrange(RIGHT, buff=0.3)
        whole = box("stored whole", 3.0, 0.8, GREEN, size=22)
        delta = box("delta", 3.0, 0.8, RED, size=22, sub="rebuild from a base object")
        wd = VGroup(whole, T("or", 22, DIM), delta).arrange(RIGHT, buff=0.4)
        kinds = VGroup(chip("REF_DELTA: base named by hash", RED, 20), chip("OFS_DELTA: base at an earlier offset", RED, 20)).arrange(RIGHT, buff=0.3)
        fit(VGroup(a, files, wd, kinds).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(a))
        for i in range(3):
            self.L(i + 1, up(files[i]))
        self.L(4, up(wd))
        self.L(5, up(kinds))


C_VP = "git verify-pack -v .git/objects/pack/pack-*.idx | grep blob"
C_VS = "git verify-pack -s .git/objects/pack/pack-*.idx"


class Delta(Sec):
    SID = "delta"

    def body(self):
        t = title("A 17-byte delta")
        a = tm(cmd(C_VP, 100), 16)
        cols = T("hash  ·  type  ·  size  ·  size in pack  ·  offset  ·  [depth  ·  base]", 19, DIM)
        whole = chip("edited file: 8901 bytes, 4235 in the pack, stored whole", GREEN, 20)
        dl = chip("original: a 17-byte delta (29 in the pack) against the edited file", RED, 20)
        newer = chip("newer kept whole, older is the delta (Pro Git: recent versions are read most)", PURPLE, 19)
        s = tm(cmd(C_VS), 18)
        fit(VGroup(a, cols, whole, dl, newer, s).arrange(DOWN, buff=0.25))
        self.add(t)
        self.L(0, FadeIn(a))
        self.L(1, FadeIn(cols))
        self.L(2, Create(x := hl(a.lines[3], GREEN)), up(whole))
        self.L(3, Transform(x, hl(a.lines[4], RED)), up(dl))
        self.L(4, Indicate(dl, color=RED))
        self.L(5, up(newer))
        self.L(6, FadeOut(x), FadeIn(s))


# ---------------------------------------------------------------- SHA-1
class Hashing(Sec):
    SID = "hashing"

    def body(self):
        t = title("SHA-1, and what comes next")
        items = chips(["2017, SHAttered: two different PDFs with the same SHA-1",
                       "git 2.13+: hardened SHA-1, detects that attack and refuses the input",
                       "2018: SHA-256 picked as successor;  git init --object-format=sha256",
                       "SHA-1 is still the default: the formats do not mix easily with existing tools",
                       "either way: name = hash(type, space, length, zero byte, content)"], BLUE, 21)
        for c, col in zip(items, (RED, GREEN, YELLOW, DIM, PURPLE)):
            c[0].set_stroke(col)
        fit(items)
        self.add(t)
        self.L(0, 0.2)
        for i in range(5):
            self.L(i + 1, up(items[i]))


class Practical(Sec):
    SID = "practical"

    def body(self):
        t = title("What follows from the model")
        items = chips(["reset or bad rebase: only refs move; objects stay until gc prunes them",
                       "git reflog: where branches pointed;  git fsck --lost-found: unreachable objects",
                       "git add alone already wrote a blob",
                       "a big file committed once lives in every clone, until history is rewritten",
                       "snapshots are cheap: shared by hash, and packs delta-compress the rest"], BLUE, 20)
        for c, col in zip(items, (GREEN, GREEN, GREEN, RED, PURPLE)):
            c[0].set_stroke(col)
        fit(items)
        self.add(t)
        self.L(0, 0.2)
        for i in range(5):
            self.L(i + 1, up(items[i]))


class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = chips(["object store + refs;  name = SHA-1(type space length \\0 content)",
                       "blob: contents   tree: names and modes   commit: tree, parents, who, message",
                       "hash-object, update-index, write-tree, mktree, commit-tree, update-ref",
                       "a branch is a file with one hash; HEAD points at a branch",
                       "loose zlib objects -> git gc -> packfile with deltas, newest kept whole"], BLUE, 20)
        nxt = chip("next in tools: tools07, CMake done right", PURPLE, 22)
        fit(VGroup(items, nxt).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.2)
        for i in range(5):
            self.L(i + 1, up(items[i]))
        self.L(6, up(nxt))
