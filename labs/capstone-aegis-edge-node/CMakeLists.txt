cmake_minimum_required(VERSION 3.20)
project(aegis_safety_shield C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

add_library(aegis_shield STATIC src/safety_shield.c)
target_include_directories(aegis_shield PUBLIC src)
target_compile_options(aegis_shield PRIVATE
    -Wall -Wextra -Werror -Wconversion -Wshadow -ffunction-sections -fdata-sections
)

enable_testing()
add_executable(test_safety_shield tests/test_safety_shield.c)
target_link_libraries(test_safety_shield PRIVATE aegis_shield m)
target_compile_options(test_safety_shield PRIVATE
    -Wall -Wextra -Werror -Wconversion -Wshadow
)
add_test(NAME safety_shield_unit COMMAND test_safety_shield)
