<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```cmake path     a file from demo/ (must match it exactly)
  ```sh             commands to type (run them in demo/)
  ```output         what they printed (real, from demo/out.txt, a small VPS)
-->

## What you need

**cmake** (3.21 or newer for the presets; these outputs are from 3.28.3), **g++** and **make**, on Ubuntu 24.04 (a small VPS). `demo/run.sh` runs every command on this page in order and deletes the build directories at the end.

- Run everything from `demo/`. The compile lines print absolute paths, so the commands pipe them through `sed` to print `.` for the current directory.

```sh
cmake --version
g++ --version | head -1
g++ -dM -E -x c++ /dev/null | grep __cplusplus
```

```output
$ cmake --version
cmake version 3.28.3

CMake suite maintained and supported by Kitware (kitware.com/cmake).
$ g++ --version | head -1
g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
$ g++ -dM -E -x c++ /dev/null | grep __cplusplus
#define __cplusplus 201703L
```

---

## The library: public header

fdsum computes Adler-32. This is the header users include.

```cpp lib/include/fdsum/fdsum.h
// fdsum: a tiny checksum library (the public header, what users include)
#pragma once
#include <cstdint>
#include <string_view>

namespace fdsum {
// Adler-32 of a byte string (RFC 1950, section 8.2)
std::uint32_t adler32(std::string_view data);
}
```

---

## The library: private header and source

`detail.h` is for the library's own source only.

```cpp lib/src/detail.h
// private header: only the library's own sources may include it
#pragma once
#include <cstdint>

namespace fdsum::detail {
inline constexpr std::uint32_t MOD_ADLER = 65521; // largest prime below 2^16
}
```

```cpp lib/src/fdsum.cpp
#include "fdsum/fdsum.h"
#include "detail.h"

namespace fdsum {
std::uint32_t adler32(std::string_view data) {
    std::uint32_t a = 1, b = 0;
    for (unsigned char c : data) {
        a = (a + c) % detail::MOD_ADLER;
        b = (b + a) % detail::MOD_ADLER;
    }
#ifdef FDSUM_TRACE
    // a PRIVATE definition: set for this library's sources only
#endif
    return (b << 16) | a;
}
}
```

---

## The app

It prints a warning line if the library's private macro `FDSUM_TRACE` reaches it.

```cpp app/main.cpp
#include <cstdio>
#include <fdsum/fdsum.h>

int main(int argc, char** argv) {
    const char* s = argc > 1 ? argv[1] : "Wikipedia";
    std::printf("adler32(\"%s\") = %08x\n", s, fdsum::adler32(s));
#ifdef FDSUM_TRACE
    std::puts("FDSUM_TRACE leaked into the app");
#endif
}
```

---

## Style 1: variable soup

Global flags, include directories and definitions: every target gets all of them.

```cmake soup/CMakeLists.txt
# The "variable soup" style: everything is global, set by directory-wide commands
# and variables, so every target gets every flag, path and definition.
cmake_minimum_required(VERSION 3.16)
project(fdsum_soup CXX)

set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++17 -Wall -Wextra")
include_directories(../lib/include ../lib/src)   # the private dir too, for everyone
add_definitions(-DFDSUM_TRACE)                    # meant for the library only

add_library(fdsum STATIC ../lib/src/fdsum.cpp)
add_executable(app ../app/main.cpp)
target_link_libraries(app fdsum)
```

---

## Variable soup: what each target is compiled with

- Both compile lines are identical: the app gets the private include directory and the private macro.
- The app prints the leak.

```sh
cmake -S soup -B build-soup > /dev/null && cmake --build build-soup --verbose | grep -E -- '-o .*(fdsum|main)\.cpp\.o' | sed -e 's/ -MD.*//' -e "s|$PWD|.|g"
./build-soup/app
```

```output
$ cmake -S soup -B build-soup > /dev/null && cmake --build build-soup --verbose | grep -E -- '-o .*(fdsum|main)\.cpp\.o' | sed -e 's/ -MD.*//' -e "s|$PWD|.|g"
/usr/bin/c++ -DFDSUM_TRACE -I./soup/../lib/include -I./soup/../lib/src -std=c++17 -Wall -Wextra
/usr/bin/c++ -DFDSUM_TRACE -I./soup/../lib/include -I./soup/../lib/src -std=c++17 -Wall -Wextra
$ ./build-soup/app
adler32("Wikipedia") = 11e60398
FDSUM_TRACE leaked into the app
```

---

## Style 2: targets

Each setting is attached to a target, as PRIVATE, PUBLIC or INTERFACE. `peek` is built only on request.

```cmake CMakeLists.txt
# The target-based style: each target states what it needs (PRIVATE), what its
# users need (INTERFACE) or both (PUBLIC), and CMake propagates it along the links.
cmake_minimum_required(VERSION 3.16)
project(fdsum VERSION 1.0 LANGUAGES CXX)

add_library(fdsum STATIC lib/src/fdsum.cpp)
add_library(fdsum::fdsum ALIAS fdsum)
target_compile_features(fdsum PUBLIC cxx_std_17)
target_include_directories(fdsum
    PUBLIC  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/lib/include>
            $<INSTALL_INTERFACE:include>
    PRIVATE lib/src)
target_compile_definitions(fdsum PRIVATE FDSUM_TRACE)
target_compile_options(fdsum PRIVATE -Wall -Wextra)

add_executable(app app/main.cpp)
target_link_libraries(app PRIVATE fdsum::fdsum)

# built only on request: shows that PRIVATE include dirs do not reach users
add_executable(peek EXCLUDE_FROM_ALL app/peek.cpp)
target_link_libraries(peek PRIVATE fdsum::fdsum)

# install the library with a CMake package, so others can find_package(fdsum)
include(GNUInstallDirs)
install(TARGETS fdsum EXPORT fdsumTargets)
install(DIRECTORY lib/include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(EXPORT fdsumTargets NAMESPACE fdsum:: FILE fdsumConfig.cmake
        DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/fdsum)
```

---

## Targets: what each target is compiled with

- The library keeps the macro, both include paths and the warnings.
- The app gets exactly one thing, the PUBLIC include directory, through `target_link_libraries`.
- No `-std=` flag: G++ 13 defaults to C++17 (see `__cplusplus` on the first slide), so CMake may omit it.

```sh
cmake -S . -B build > /dev/null && cmake --build build --verbose | grep -E -- '-o .*(fdsum|main)\.cpp\.o' | sed -e 's/ -MD.*//' -e "s|$PWD|.|g"
./build/app
grep -E 'CXX_(FLAGS|DEFINES|INCLUDES)' build/CMakeFiles/fdsum.dir/flags.make build/CMakeFiles/app.dir/flags.make | sed "s|$PWD|.|g"
```

```output
$ cmake -S . -B build > /dev/null && cmake --build build --verbose | grep -E -- '-o .*(fdsum|main)\.cpp\.o' | sed -e 's/ -MD.*//' -e "s|$PWD|.|g"
/usr/bin/c++ -DFDSUM_TRACE -I./lib/include -I./lib/src -Wall -Wextra
/usr/bin/c++  -I./lib/include 
$ ./build/app
adler32("Wikipedia") = 11e60398
$ grep -E 'CXX_(FLAGS|DEFINES|INCLUDES)' build/CMakeFiles/fdsum.dir/flags.make build/CMakeFiles/app.dir/flags.make | sed "s|$PWD|.|g"
build/CMakeFiles/fdsum.dir/flags.make:CXX_DEFINES = -DFDSUM_TRACE
build/CMakeFiles/fdsum.dir/flags.make:CXX_INCLUDES = -I./lib/include -I./lib/src
build/CMakeFiles/fdsum.dir/flags.make:CXX_FLAGS = -Wall -Wextra
build/CMakeFiles/app.dir/flags.make:CXX_DEFINES = 
build/CMakeFiles/app.dir/flags.make:CXX_INCLUDES = -I./lib/include
build/CMakeFiles/app.dir/flags.make:CXX_FLAGS = 
```

---

## PRIVATE really is private

An app that tries to include the library's private header:

```cpp app/peek.cpp
// peek.cpp: an app that tries to use the library's private header.
// It links fdsum like app does, but lib/src is PRIVATE to fdsum, so this fails.
#include <cstdio>
#include "detail.h"

int main() { std::printf("%u\n", fdsum::detail::MOD_ADLER); }
```

```sh
cmake --build build --target peek 2>&1 | grep -E 'error|Error' | sed "s|$PWD|.|g"
```

```output
$ cmake --build build --target peek 2>&1 | grep -E 'error|Error' | sed "s|$PWD|.|g"
./app/peek.cpp:4:10: fatal error: detail.h: No such file or directory
gmake[3]: *** [CMakeFiles/peek.dir/build.make:76: CMakeFiles/peek.dir/app/peek.cpp.o] Error 1
gmake[2]: *** [CMakeFiles/Makefile2:138: CMakeFiles/peek.dir/all] Error 2
gmake[1]: *** [CMakeFiles/Makefile2:145: CMakeFiles/peek.dir/rule] Error 2
gmake: *** [Makefile:195: peek] Error 2
```

---

## Out-of-source builds

Everything generated lives in the build directories; the sources stay clean.

```sh
find . -name CMakeCache.txt | sort
ls build
```

```output
$ find . -name CMakeCache.txt | sort
./build/CMakeCache.txt
./build-soup/CMakeCache.txt
$ ls build
app
CMakeCache.txt
CMakeFiles
cmake_install.cmake
libfdsum.a
Makefile
```

---

## Install and export

- `install(EXPORT ...)` writes `fdsumConfig.cmake`, which recreates the target as an IMPORTED library.
- Only the usage requirements travel: the C++17 feature and the include directory. `detail.h` is not installed.

```sh
cmake --install build --prefix $PWD/inst > /dev/null && find inst -type f | sort
grep -E 'add_library|INTERFACE_' inst/lib/cmake/fdsum/fdsumConfig.cmake
```

```output
$ cmake --install build --prefix $PWD/inst > /dev/null && find inst -type f | sort
inst/include/fdsum/fdsum.h
inst/lib/cmake/fdsum/fdsumConfig.cmake
inst/lib/cmake/fdsum/fdsumConfig-noconfig.cmake
inst/lib/libfdsum.a
$ grep -E 'add_library|INTERFACE_' inst/lib/cmake/fdsum/fdsumConfig.cmake
add_library(fdsum::fdsum STATIC IMPORTED)
  INTERFACE_COMPILE_FEATURES "cxx_std_17"
  INTERFACE_INCLUDE_DIRECTORIES "${_IMPORT_PREFIX}/include"
```

---

## find_package from another project

One line to find the package, one line to link it.

```cmake consumer/CMakeLists.txt
# A separate project that uses the installed library: one line to find it,
# one line to link it; include paths and the C++ standard come with the target.
cmake_minimum_required(VERSION 3.16)
project(consumer CXX)
find_package(fdsum CONFIG REQUIRED)
add_executable(consumer ../app/main.cpp)
target_link_libraries(consumer PRIVATE fdsum::fdsum)
```

```sh
cmake -S consumer -B build-consumer -DCMAKE_PREFIX_PATH=$PWD/inst > /dev/null && cmake --build build-consumer > /dev/null && ./build-consumer/consumer
```

```output
$ cmake -S consumer -B build-consumer -DCMAKE_PREFIX_PATH=$PWD/inst > /dev/null && cmake --build build-consumer > /dev/null && ./build-consumer/consumer
adler32("Wikipedia") = 11e60398
```

---

## Presets

Named configurations, checked into the source tree.

```json CMakePresets.json
{
  "version": 3,
  "configurePresets": [
    {
      "name": "debug",
      "binaryDir": "${sourceDir}/build/debug",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Debug" }
    },
    {
      "name": "release",
      "binaryDir": "${sourceDir}/build/release",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Release" }
    }
  ],
  "buildPresets": [
    { "name": "debug", "configurePreset": "debug" },
    { "name": "release", "configurePreset": "release" }
  ]
}
```

```sh
cmake --list-presets
cmake --preset release > /dev/null && cmake --build --preset release > /dev/null && ./build/release/app hello
```

```output
$ cmake --list-presets
Available configure presets:

  "debug"
  "release"
$ cmake --preset release > /dev/null && cmake --build --preset release > /dev/null && ./build/release/app hello
adler32("hello") = 062c0215
```

---

## Build types change the flags

- Release adds `-O3 -DNDEBUG`, Debug adds `-g`.
- The first build had no build type: its fdsum `CXX_FLAGS` were only `-Wall -Wextra` (no optimisation, no debug info).

```sh
grep CXX_FLAGS build/release/CMakeFiles/fdsum.dir/flags.make
cmake --preset debug > /dev/null && cmake --build --preset debug > /dev/null && grep CXX_FLAGS build/debug/CMakeFiles/fdsum.dir/flags.make
```

```output
$ grep CXX_FLAGS build/release/CMakeFiles/fdsum.dir/flags.make
CXX_FLAGS = -O3 -DNDEBUG -Wall -Wextra
$ cmake --preset debug > /dev/null && cmake --build --preset debug > /dev/null && grep CXX_FLAGS build/debug/CMakeFiles/fdsum.dir/flags.make
CXX_FLAGS = -g -Wall -Wextra
```

---

## Cheat sheet

- Configure with `cmake -S . -B build`, build with `cmake --build build`; never configure inside the source tree.
- Use `target_*` commands, not `include_directories`, `add_definitions` or `CMAKE_CXX_FLAGS`.
- **PRIVATE**: only for building me. **INTERFACE**: only for my users. **PUBLIC**: both.
- If a public header needs it, it is PUBLIC; if only `.cpp` files need it, PRIVATE.
- Ask for the standard with `target_compile_features(t PUBLIC cxx_std_17)`.
- Link targets with `::` names (`fdsum::fdsum`): a typo is a configure error.
- Wrap include paths in `$<BUILD_INTERFACE:...>` / `$<INSTALL_INTERFACE:...>` before exporting.
- `install(EXPORT)` + `find_package(... CONFIG)` + `CMAKE_PREFIX_PATH` to reuse a library.
- Always set a build type, or use presets.

Next: **tools08_static_analysis**, warnings and static analysis.
