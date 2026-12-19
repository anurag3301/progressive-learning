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
