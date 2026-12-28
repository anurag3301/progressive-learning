#!/bin/sh
# Reproduces every command shown in arch10. Needs two CPUs and an otherwise idle machine.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r "g++ --version | head -1"
r "grep -m1 'model name' /proc/cpuinfo; nproc"
r cat /sys/devices/system/cpu/cpu0/cache/index0/coherency_line_size
r g++ -std=c++20 -O2 -Wall -pthread share.cpp -o share
r ./share
r ./share read
r g++ -std=c++20 -O2 -Wall -pthread pingpong.cpp -o pingpong
r "./pingpong; ./pingpong; ./pingpong"
r g++ -std=c++20 -O2 -Wall -pthread stats.cpp -o stats
r ./stats
rm -f share pingpong stats
