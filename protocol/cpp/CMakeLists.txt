add_library(black_shore_protocol
    src/protocol.cpp
)

add_library(BlackShore::Protocol ALIAS black_shore_protocol)

target_include_directories(black_shore_protocol
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(black_shore_protocol PUBLIC cxx_std_17)

if(MSVC)
    target_compile_options(black_shore_protocol PRIVATE /W4 /permissive-)
else()
    target_compile_options(black_shore_protocol PRIVATE -Wall -Wextra -Wpedantic)
endif()

if(BLACK_SHORE_BUILD_TESTS)
    add_executable(black_shore_protocol_tests
        tests/test_protocol.cpp
    )
    target_link_libraries(black_shore_protocol_tests PRIVATE BlackShore::Protocol)
    target_compile_features(black_shore_protocol_tests PRIVATE cxx_std_17)
    if(MSVC)
        target_compile_options(black_shore_protocol_tests PRIVATE /W4 /permissive-)
    else()
        target_compile_options(black_shore_protocol_tests PRIVATE -Wall -Wextra -Wpedantic)
    endif()
    add_test(
        NAME black_shore_protocol_tests
        COMMAND black_shore_protocol_tests ${PROJECT_SOURCE_DIR}
    )
endif()
