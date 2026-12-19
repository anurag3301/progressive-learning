#!/bin/sh
# Reproduces every command shown in tools07 (CMake done right). Run on a small VPS
# (Ubuntu 24.04, cmake 3.28.3, g++ 13.3, GNU make). Builds go to build*/ and inst/,
# deleted at the end. Compile lines print absolute paths; the sed after them
# replaces this directory with "." so they fit on screen.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
rm -rf build build-soup inst build-consumer
r cmake --version
r "g++ --version | head -1"
r "g++ -dM -E -x c++ /dev/null | grep __cplusplus"

# 1. the variable soup: every flag, path and definition reaches every target
r "cmake -S soup -B build-soup > /dev/null && cmake --build build-soup --verbose | grep -E -- '-o .*(fdsum|main)\.cpp\.o' | sed -e 's/ -MD.*//' -e \"s|\$PWD|.|g\""
r ./build-soup/app

# 2. the same project with targets: PRIVATE stays private, PUBLIC propagates
r "cmake -S . -B build > /dev/null && cmake --build build --verbose | grep -E -- '-o .*(fdsum|main)\.cpp\.o' | sed -e 's/ -MD.*//' -e \"s|\$PWD|.|g\""
r ./build/app
r "grep -E 'CXX_(FLAGS|DEFINES|INCLUDES)' build/CMakeFiles/fdsum.dir/flags.make build/CMakeFiles/app.dir/flags.make | sed \"s|\$PWD|.|g\""

# 3. PRIVATE means private: an app that includes the library's private header
r "cmake --build build --target peek 2>&1 | grep -E 'error|Error' | sed \"s|\$PWD|.|g\""

# 4. out-of-source: generated files live in the build trees only
r "find . -name CMakeCache.txt | sort"
r "ls build"

# 5. install with an exported package, then find_package from another project
r "cmake --install build --prefix \$PWD/inst > /dev/null && find inst -type f | sort"
r "grep -E 'add_library|INTERFACE_' inst/lib/cmake/fdsum/fdsumConfig.cmake"
r "cmake -S consumer -B build-consumer -DCMAKE_PREFIX_PATH=\$PWD/inst > /dev/null && cmake --build build-consumer > /dev/null && ./build-consumer/consumer"

# 6. presets: named configurations instead of long command lines
r "cmake --list-presets"
r "cmake --preset release > /dev/null && cmake --build --preset release > /dev/null && ./build/release/app hello"
r "grep CXX_FLAGS build/release/CMakeFiles/fdsum.dir/flags.make"
r "cmake --preset debug > /dev/null && cmake --build --preset debug > /dev/null && grep CXX_FLAGS build/debug/CMakeFiles/fdsum.dir/flags.make"
rm -rf build build-soup inst build-consumer
