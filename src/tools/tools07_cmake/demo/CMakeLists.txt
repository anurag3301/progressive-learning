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
