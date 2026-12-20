#!/bin/sh
# clang-tidy on the same file (NOT run for the video: clang-tidy is not installed on
# the small VPS, and installing packages there is not allowed). On Ubuntu 24.04:
#   sudo apt install clang-tidy
# It reads .clang-tidy from this directory. Flags after -- are the compile flags.
clang-tidy buggy.c -- -Wall -Wextra
# In a CMake project, export compile_commands.json and point clang-tidy at it:
#   cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
#   clang-tidy -p build src/*.c
