#!/bin/sh
# Reproduces every command shown in rust11. Run on a small VPS (Ubuntu 24.04, rustc 1.75).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'rustc --version'

echo '--- 1. a parser that copies nothing'
r 'rustc -O --edition 2021 borrowed.rs && ./borrowed'

echo '--- 2. the text goes away too early'
r 'rustc --edition 2021 dropped_bad.rs'

echo '--- 3. two inputs, one answer'
r 'rustc --edition 2021 which_bad.rs'
r 'rustc -O --edition 2021 which.rs && ./which'

echo '--- 4. tied to the wrong thing'
r 'rustc --edition 2021 reader_bad.rs'
r 'rustc -O --edition 2021 reader.rs && ./reader'

echo '--- 5. owning instead'
r 'rustc -O --edition 2021 owned.rs && ./owned'

echo '--- 6. what the copies cost'
r 'rustc -O --edition 2021 cost.rs && ./cost'

rm -f borrowed which reader owned cost
