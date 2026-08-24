cmake_minimum_required(VERSION 3.20)

project(black_shore LANGUAGES CXX)

option(BLACK_SHORE_BUILD_TESTS "Build host protocol tests" ON)

if(BLACK_SHORE_BUILD_TESTS)
    include(CTest)
endif()

add_subdirectory(protocol/cpp)
