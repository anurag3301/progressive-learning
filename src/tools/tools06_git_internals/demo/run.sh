#!/bin/sh
# Reproduces every command shown in tools06 (Git internals). Run on a small VPS
# (Ubuntu 24.04, git 2.43). It builds a repository by hand in ./repo, with fixed
# names and dates so every hash below is the same on any machine, then deletes it.
# Global and system git config are ignored so nothing local changes the result.
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME="Ada" GIT_AUTHOR_EMAIL="ada@example.com"
export GIT_COMMITTER_NAME="Ada" GIT_COMMITTER_EMAIL="ada@example.com"
export GIT_AUTHOR_DATE="2026-12-16T09:00:00+05:30" GIT_COMMITTER_DATE="2026-12-16T09:00:00+05:30"
r() { printf "%s\n" "$ $*"; sh -c "$*" 2>&1; echo; }
rm -rf repo
r "git --version"
r "git init -q -b main repo && ls repo/.git"
cd repo

# 1. a blob: content plus a header, hashed with SHA-1, stored zlib-compressed
r "echo 'hello' | git hash-object -w --stdin"
r "printf 'blob 6\\0hello\\n' | sha1sum"
r "find .git/objects -type f"
r "python3 ../inflate.py .git/objects/ce/013625030ba8dba906f756967f9e9ca394464a"
r "git cat-file -t ce0136"
r "git cat-file -p ce0136"

# 2. the index (staging area), then a tree written from it
r "git update-index --add --cacheinfo 100644,ce013625030ba8dba906f756967f9e9ca394464a,hello.txt"
r "git ls-files --stage"
r "xxd .git/index | head -2"
r "git write-tree"
r "git cat-file -p aaa96c"

# 3. a tree made directly with mktree (a subdirectory is just another tree)
r "printf '100644 blob ce013625030ba8dba906f756967f9e9ca394464a\\thello.txt\\n' | git mktree"
r "printf '040000 tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7\\tdocs\\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\\thello.txt\\n' | git mktree"
r "git ls-tree -r -t 584d64"

# 4. a commit: tree + parents + author + message; then a ref points at it
r "echo 'first commit, by hand' | git commit-tree aaa96c"
r "git cat-file -p 0e705a"
r "git cat-file commit 0e705a | wc -c"
r "git cat-file commit 0e705a | git hash-object -t commit --stdin"
r "git log --oneline main"
r "git update-ref refs/heads/main 0e705a"
r "cat .git/HEAD .git/refs/heads/main"
r "git log --oneline"

# 5. a second commit with a parent, reusing the unchanged blob
r "echo 'bye' | git hash-object -w --stdin"
r "printf '100644 blob b023018cabc396e7692c70bbf5784a93d3f738ab\\tbye.txt\\n100644 blob ce013625030ba8dba906f756967f9e9ca394464a\\thello.txt\\n' | git mktree"
r "echo 'add bye.txt' | git commit-tree 02671c -p main"
r "git cat-file -p e0f762"
r "git update-ref refs/heads/main e0f762"
r "git log --oneline"
r "git cat-file -p main^{tree}"
r "git count-objects -v"

# 6. the porcelain does the same: git add + git commit give the same tree hash
r "git checkout -q main -- . && ls"
r "echo 'hello' > hello.txt && git add hello.txt && git write-tree"

# 7. packfiles: a big file changed by one line, then gc packs and deltifies it
r "seq 1 2000 > numbers.txt && git add numbers.txt && git commit -q -m 'numbers' && git rev-parse --short HEAD"
r "sed -i 's/^1000\$/one thousand/' numbers.txt && git commit -q -am 'edit one line' && git rev-parse --short HEAD"
r "git count-objects -v"
r "du -sh .git/objects"
r "git gc -q --prune=now && git count-objects -v"
r "ls .git/objects/pack"
r "git verify-pack -v .git/objects/pack/pack-*.idx | grep blob"
r "git verify-pack -s .git/objects/pack/pack-*.idx"
cd ..
rm -rf repo
