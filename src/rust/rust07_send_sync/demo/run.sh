#!/bin/sh
# Reproduces every command shown in rust07 (Send, Sync and fearless concurrency).
# Run on a small VPS (Ubuntu 24.04, kernel 6.8, g++ 13.3, rustc 1.75, 2 vCPU).
# Some rustc commands fail on purpose: that is the point of the video.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
r "rustc --version"
r "g++ --version | head -1"
r g++ -std=c++20 -O0 -Wall -Wextra -pthread racy.cpp -o racy
r "./racy; ./racy; ./racy"
r g++ -std=c++20 -O2 -Wall -Wextra -pthread racy.cpp -o racy2
r "./racy2; ./racy2; ./racy2"
r "g++ -std=c++20 -O2 -pthread -S -o - racy.cpp | grep -E 'addq.*1000000'"
r g++ -std=c++20 -O1 -g -fsanitize=thread -pthread racy.cpp -o racy_tsan
r "./racy_tsan 2>&1 | head -3"
r "setarch -R ./racy_tsan 2>&1 | head -24"
r rustc --edition 2021 racy.rs
r rustc --edition 2021 scoped.rs
r rustc --edition 2021 cell.rs
r rustc --edition 2021 rc.rs
r rustc --edition 2021 guard.rs
r rustc --edition 2021 traits.rs
r ./traits
r rustc --edition 2021 -O fixed.rs
r ./fixed
r ./fixed
r ./fixed 10000000
r rustc --edition 2021 poison.rs
r ./poison
rm -f racy racy2 racy_tsan scoped cell rc guard traits fixed poison
