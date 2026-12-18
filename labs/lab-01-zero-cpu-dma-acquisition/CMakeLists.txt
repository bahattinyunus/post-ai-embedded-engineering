cmake_minimum_required(VERSION 3.20)
project(lab01_zero_cpu_dma C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

# Provide board-specific hal_platform.c when linking for an actual MCU target.
add_library(lab01_core OBJECT src/main.c)
target_compile_options(lab01_core PRIVATE
    -Wall -Wextra -Werror -Wconversion -Wshadow -ffunction-sections -fdata-sections
)
