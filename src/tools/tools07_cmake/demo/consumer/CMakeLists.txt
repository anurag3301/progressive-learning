# A separate project that uses the installed library: one line to find it,
# one line to link it; include paths and the C++ standard come with the target.
cmake_minimum_required(VERSION 3.16)
project(consumer CXX)
find_package(fdsum CONFIG REQUIRED)
add_executable(consumer ../app/main.cpp)
target_link_libraries(consumer PRIVATE fdsum::fdsum)
