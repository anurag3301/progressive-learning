<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```sh             commands to type
  ```output         what they printed (real, from demo/out.txt)
-->

## What you need

Only **git** (these outputs are from git 2.43.0 on Ubuntu 24.04, on a small VPS) and **python3** for one helper. Fix the names and dates first, so every hash you get matches the ones below.

```sh
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME="Ada" GIT_AUTHOR_EMAIL="ada@example.com"
export GIT_COMMITTER_NAME="Ada" GIT_COMMITTER_EMAIL="ada@example.com"
export GIT_AUTHOR_DATE="2026-12-16T09:00:00+05:30" GIT_COMMITTER_DATE="2026-12-16T09:00:00+05:30"
git --version
```

```output
git version 2.43.0
```

- `GIT_CONFIG_GLOBAL=/dev/null` keeps your own `~/.gitconfig` out of the experiment.
- `demo/run.sh` runs every command of this page in order, in a throwaway `repo/`.

---

## A helper to read loose objects

Loose objects are zlib-compressed files; this prints one as stored (save it next to `repo/`).

```python inflate.py
# inflate.py: print a loose git object as stored on disk (zlib-inflated, raw bytes).
import sys
import zlib

raw = open(sys.argv[1], "rb").read()
data = zlib.decompress(raw)
print(len(raw), "bytes on disk, starts with", raw[:2].hex())
print(data)
```

---

## A blob, hashed by hand

```sh
git init -q -b main repo && ls repo/.git
cd repo
echo 'hello' | git hash-object -w --stdin
printf 'blob 6\0hello\n' | sha1sum
```

```output
$ git init -q -b main repo && ls repo/.git
branches
config
description
HEAD
hooks
info
objects
refs

$ echo 'hello' | git hash-object -w --stdin
ce013625030ba8dba906f756967f9e9ca394464a

$ printf 'blob 6\0hello\n' | sha1sum
ce013625030ba8dba906f756967f9e9ca394464a  -
```

- The object name is the SHA-1 of a header (`blob`, a space, the length in decimal, a zero byte) followed by the content.
- So plain `sha1sum` on those bytes gives the same 40 hex digits.

---

## The loose object on disk

```sh
find .git/objects -type f
python3 ../inflate.py .git/objects/ce/013625030ba8dba906f756967f9e9ca394464a
git cat-file -t ce0136
git cat-file -p ce0136
```

```output
$ find .git/objects -type f
.git/objects/ce/013625030ba8dba906f756967f9e9ca394464a

$ python3 ../inflate.py .git/objects/ce/013625030ba8dba906f756967f9e9ca394464a
21 bytes on disk, starts with 7801
b'blob 6\x00hello\n'

$ git cat-file -t ce0136
blob

$ git cat-file -p ce0136
hello
```

- Two hex digits make the directory, the other 38 the file name.
- `78 01` is a zlib header; inside is exactly the header plus content that was hashed.
- Any unique prefix of a hash (`ce0136`) works as a name.

---

## The index

```sh
git update-index --add --cacheinfo 100644,ce013625030ba8dba906f756967f9e9ca394464a,hello.txt
git ls-files --stage
xxd .git/index | head -2
```

```output
$ git update-index --add --cacheinfo 100644,ce013625030ba8dba906f756967f9e9ca394464a,hello.txt

$ git ls-files --stage
100644 ce013625030ba8dba906f756967f9e9ca394464a 0	hello.txt

$ xxd .git/index | head -2
00000000: 4449 5243 0000 0002 0000 0001 0000 0000  DIRC............
00000010: 0000 0000 0000 0000 0000 0000 0000 0000  ................
```

- An index entry is mode, blob hash, stage number (non-zero only during a merge conflict) and path.
- The file starts with `DIRC`, the version (2) and the entry count (1). The stat fields are zero because `--cacheinfo` gives no file to stat.

---

## Trees

```sh
git write-tree
git cat-file -p aaa96c
printf '100644 blob ce013625030ba8dba906f756967f9e9ca394464a\thello.txt\n' | git mktree
```

```output
$ git write-tree
aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7

$ git cat-file -p aaa96c
100644 blob ce013625030ba8dba906f756967f9e9ca394464a	hello.txt

$ printf '100644 blob ce013625030ba8dba906f756967f9e9ca394464a\thello.txt\n' | git mktree
aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7
```

- `write-tree` builds the tree from the index; `mktree` builds it from text. Same entries, same hash.
- Git records only a few modes: 100644 file, 100755 executable, 120000 symlink, 040000 tree, 160000 submodule.

---

## A subdirectory is another tree

```sh
printf '040000 tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7\tdocs\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\thello.txt\n' | git mktree
git ls-tree -r -t 584d64
```

```output
$ printf '040000 tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7\tdocs\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\thello.txt\n' | git mktree
584d640801fb7c5e44c40f7de1496904ff4f5c83

$ git ls-tree -r -t 584d64
040000 tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7	docs
100644 blob ce013625030ba8dba906f756967f9e9ca394464a	docs/hello.txt
100644 blob ce013625030ba8dba906f756967f9e9ca394464a	hello.txt
```

- Both paths point at the same blob: identical content is stored once.
- No commit uses this tree, so `git gc --prune=now` deletes it later.

---

## A commit, by hand

```sh
echo 'first commit, by hand' | git commit-tree aaa96c
git cat-file -p 0e705a
git cat-file commit 0e705a | wc -c
git cat-file commit 0e705a | git hash-object -t commit --stdin
```

```output
$ echo 'first commit, by hand' | git commit-tree aaa96c
0e705af80dfa2c640c1a52394ac230f56335d0a3

$ git cat-file -p 0e705a
tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7
author Ada <ada@example.com> 1797391800 +0530
committer Ada <ada@example.com> 1797391800 +0530

first commit, by hand

$ git cat-file commit 0e705a | wc -c
164

$ git cat-file commit 0e705a | git hash-object -t commit --stdin
0e705af80dfa2c640c1a52394ac230f56335d0a3
```

- A commit is plain text: tree, parents (none here: a root commit), author, committer, a blank line, the message.
- The timestamps are Unix seconds plus a time zone. Your hash only matches because the dates are fixed.

---

## Refs: a branch is a file

```sh
git log --oneline main
git update-ref refs/heads/main 0e705a
cat .git/HEAD .git/refs/heads/main
git log --oneline
```

```output
$ git log --oneline main
fatal: ambiguous argument 'main': unknown revision or path not in the working tree.
Use '--' to separate paths from revisions, like this:
'git <command> [<revision>...] -- [<file>...]'

$ git update-ref refs/heads/main 0e705a

$ cat .git/HEAD .git/refs/heads/main
ref: refs/heads/main
0e705af80dfa2c640c1a52394ac230f56335d0a3
```
```output
$ git log --oneline
0e705af first commit, by hand
```

- Until a ref points at it, the commit exists but nothing finds it.
- `HEAD` is a symbolic ref to a branch; the branch file holds one hash and a newline.

---

## A second commit, with a parent

```sh
echo 'bye' | git hash-object -w --stdin
printf '100644 blob b023018cabc396e7692c70bbf5784a93d3f738ab\tbye.txt\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\thello.txt\n' | git mktree
echo 'add bye.txt' | git commit-tree 02671c -p main
git cat-file -p e0f762
git update-ref refs/heads/main e0f762
git log --oneline
git cat-file -p main^{tree}
```

```output
$ echo 'bye' | git hash-object -w --stdin
b023018cabc396e7692c70bbf5784a93d3f738ab

$ printf '100644 blob b023018cabc396e7692c70bbf5784a93d3f738ab\tbye.txt\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\thello.txt\n' | git mktree
02671cb81375cd06bc56f0c4f94064afe5324bbc

$ echo 'add bye.txt' | git commit-tree 02671c -p main
e0f762018f42b99e36fe2d750b39d4a5cbe7208a

$ git cat-file -p e0f762
tree 02671cb81375cd06bc56f0c4f94064afe5324bbc
parent 0e705af80dfa2c640c1a52394ac230f56335d0a3
author Ada <ada@example.com> 1797391800 +0530
committer Ada <ada@example.com> 1797391800 +0530

add bye.txt

$ git update-ref refs/heads/main e0f762
```
```output
$ git log --oneline
e0f7620 add bye.txt
0e705af first commit, by hand
```
```output
$ git cat-file -p main^{tree}
100644 blob b023018cabc396e7692c70bbf5784a93d3f738ab	bye.txt
100644 blob ce013625030ba8dba906f756967f9e9ca394464a	hello.txt
```

- The new tree reuses the old `hello` blob; only `bye` is new.
- `-p main` adds the parent line. Change any old byte and every later hash changes (a Merkle tree).

---

## The porcelain makes the same tree

```sh
git checkout -q main -- . && ls
echo 'hello' > hello.txt && git add hello.txt && git write-tree
```

```output
$ git checkout -q main -- . && ls
bye.txt
hello.txt

$ echo 'hello' > hello.txt && git add hello.txt && git write-tree
02671cb81375cd06bc56f0c4f94064afe5324bbc
```

- `02671c` is the tree we wrote by hand with `mktree`.
- Roughly: `git add` = `hash-object -w` + `update-index`; `git commit` = `write-tree` + `commit-tree -p HEAD` + `update-ref` (plus hooks, the editor and the reflog).

---

## Loose objects, then a pack

```sh
seq 1 2000 > numbers.txt && git add numbers.txt && git commit -q -m 'numbers' && git rev-parse --short HEAD
sed -i 's/^1000$/one thousand/' numbers.txt && git commit -q -am 'edit one line' && git rev-parse --short HEAD
git count-objects -v
du -sh .git/objects
git gc -q --prune=now && git count-objects -v
```

```output
$ seq 1 2000 > numbers.txt && git add numbers.txt && git commit -q -m 'numbers' && git rev-parse --short HEAD
bca5103

$ sed -i 's/^1000$/one thousand/' numbers.txt && git commit -q -am 'edit one line' && git rev-parse --short HEAD
e2c7fb7
```
```output
$ git count-objects -v
count: 13
size: 52
in-pack: 0
packs: 0
size-pack: 0
prune-packable: 0
garbage: 0
size-garbage: 0
```
```output
$ du -sh .git/objects
116K	.git/objects

$ git gc -q --prune=now && git count-objects -v
count: 0
size: 0
in-pack: 12
packs: 1
size-pack: 6
prune-packable: 0
garbage: 0
size-garbage: 0
```

- 13 loose objects (52 KiB) become one pack of 12 objects (6 KiB); the unused `docs` tree was pruned.
- Without `--prune=now`, recent unreachable objects are kept (in 2.43, in a separate cruft pack).

---

## Deltas inside the pack

```sh
ls .git/objects/pack
git verify-pack -v .git/objects/pack/pack-*.idx | grep blob
git verify-pack -s .git/objects/pack/pack-*.idx
```

```output
$ ls .git/objects/pack
pack-2d6d57c66ac996b066a4cd53c28a9e0ca6868e03.idx
pack-2d6d57c66ac996b066a4cd53c28a9e0ca6868e03.pack
pack-2d6d57c66ac996b066a4cd53c28a9e0ca6868e03.rev

$ git verify-pack -v .git/objects/pack/pack-*.idx | grep blob
b023018cabc396e7692c70bbf5784a93d3f738ab blob   4 13 559
ce013625030ba8dba906f756967f9e9ca394464a blob   6 15 572
dbd76b1c15c7f2996384aad22a122e845315cbd9 blob   8901 4235 587
7972c09aa90a9b3d8519064681f2cca009f8777c blob   17 29 5032 1 dbd76b1c15c7f2996384aad22a122e845315cbd9

$ git verify-pack -s .git/objects/pack/pack-*.idx
non delta: 9 objects
chain length = 1: 3 objects
```

- Columns: hash, type, size, size in pack, offset; deltas add depth and base hash.
- The edited file (8901 bytes) is stored whole; the original is a 17-byte delta against it. The newer version is kept whole.
- `.idx` maps hashes to offsets, `.rev` maps offsets back to positions in the index.

---

## Cheat sheet

- Object name = SHA-1 of `<type> <length>\0<content>`; `git hash-object` computes it.
- `git cat-file -t / -p <hash>`: type and content of any object.
- `git update-index --add --cacheinfo`, `git ls-files --stage`: the index by hand.
- `git write-tree`, `git mktree`, `git ls-tree -r -t`: trees.
- `git commit-tree <tree> -p <parent>` and `git update-ref refs/heads/<b> <hash>`: a commit and a branch.
- `git reflog`, `git fsck --lost-found`: find commits no branch points at.
- `git count-objects -v`, `git gc`, `git verify-pack -v`: loose objects, packs and deltas.

Next: **tools07_cmake**, CMake done right.
