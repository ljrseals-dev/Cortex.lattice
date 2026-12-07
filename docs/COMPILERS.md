# Native compiler configuration

CORTEX-LATTICE's native component is a C++17 CMake target. The current
`lattice-core` source is a placeholder; compiling it does not mean the native
conversion/runtime implementation is complete.

## Supported compiler families

- GCC (recommended baseline on Linux)
- Clang
- AppleClang
- MSVC

CMake detects the compiler. Strict warnings are enabled and warnings are errors
by default. MSVC uses `/W4 /WX`; GCC and Clang use
`-Wall -Wextra -Wpedantic -Werror`.

## Select a compiler

Linux with GCC:

```sh
make clean
make native CXX=g++
```

Linux with Clang:

```sh
make clean
make native CXX=clang++
```

Or configure directly:

```sh
cmake -S native -B native/build -DCMAKE_CXX_COMPILER=clang++
cmake --build native/build --parallel
```

CMake caches compiler selection in each build directory. Run `make clean`
before switching compilers.

## CI coverage

The native CI job configures and builds with both GCC and Clang. Python lint,
type-check, and tests remain in a separate job.

## Scope

This configuration does not install compilers on the operator's host and does
not download toolchains. Install GCC/Clang or Visual Studio Build Tools using
the host's trusted package manager or toolchain installer.
