#!/bin/bash
# Reproduces every command shown in linux10. Run with: bash run.sh
r() { echo "\$ $*"; eval "$*" 2>&1; echo; }
clean() { rm -rf counter turns surprise watch count data door conf; }
clean

echo "--- two processes, one counter"
r gcc --version '|' head -1
for p in counter turns surprise watch; do
  r gcc -O2 -Wall -Wno-unused-result $p.c -o $p
done
echo
r "echo 00000000 > count"
r "./counter count 100000 & ./counter count 100000 & wait"
r cat count
r "echo 00000000 > count"
r "./counter count 100000 lock & ./counter count 100000 lock & wait"
r cat count

echo "--- waiting for a turn"
r ./turns
r ./turns kill

echo "--- a lock is only a promise"
r "flock count sleep 1 & sleep 0.3; echo hello > count; cat count; wait"
r "flock count sleep 1 & sleep 0.3; flock --nonblock count echo mine || echo 'busy'; wait"

echo "--- the surprise"
r ./surprise fcntl
r ./surprise flock

echo "--- watching one file"
mkdir conf
echo "color=blue" > conf/app.conf
echo "\$ ./watch conf/app.conf &"
./watch conf/app.conf & W=$!
sleep 0.3
step() { echo "\$ $*"; eval "$*"; sleep 0.3; }
step "echo color=red > conf/app.conf"
step "echo color=green > conf/new; mv conf/new conf/app.conf"
step "echo color=black > conf/app.conf"
step cat conf/app.conf
kill $W; wait $W 2>/dev/null
echo

echo "--- watching the directory"
echo "\$ ./watch conf &"
./watch conf & W=$!
sleep 0.3
step "echo color=red > conf/app.conf"
step "echo color=green > conf/new; mv conf/new conf/app.conf"
step "echo color=black > conf/app.conf"
kill $W; wait $W 2>/dev/null
clean
