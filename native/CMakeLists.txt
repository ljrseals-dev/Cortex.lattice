cmake_minimum_required(VERSION 3.16)
project(lattice-core LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_compile_options(-Wall -Wextra -Werror)
# Placeholder: real sources land when ported from lineage
add_library(lattice-core STATIC placeholder.cpp)
