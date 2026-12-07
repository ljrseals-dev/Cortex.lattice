# Native compiler configuration

CORTEX-LATTICE's native component is a C++17 CMake target. The current
`lattice-core` source is a placeholder; compiling it does not mean the native
conversion/runtime implementation is complete.

## Supported compiler families

- GCC (GNU)
- Clang (LLVM)
- AppleClang (Xcode toolchain)
- MSVC (Visual Studio)
- IntelLLVM (Intel oneAPI DPC++/C++ compiler using LLVM-compatible options)

CMake selects warning and sanitizer options by compiler ID. Warnings are errors
by default. MSVC uses `/W4 /WX` and AddressSanitizer; GNU, Clang, AppleClang,
and IntelLLVM use `-Wall -Wextra -Wpedantic -Werror` and
`-fsanitize=address,undefined`.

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

macOS with AppleClang (Xcode Command Line Tools):

```sh
make clean
make native CXX=clang++
```

Windows with MSVC from a Visual Studio Developer Command Prompt:

```powershell
cmake -S native -B native/build -DCMAKE_CXX_COMPILER=cl
cmake --build native/build --config Release --parallel
```

Intel oneAPI:

```sh
make clean
make native CXX=icx
```

Or configure directly:

```sh
cmake -S native -B native/build -DCMAKE_CXX_COMPILER=clang++
cmake --build native/build --parallel
```

CMake caches compiler selection in each build directory. Use a separate build
directory or remove the old one before switching compilers.

## Full LLVM toolchain

The `native-llvm` Make target explicitly selects the LLVM compiler and
supporting binary utilities:

- `clang++`: C++ compiler
- `ld.lld`: linker, selected through Clang's `-fuse-ld=lld` option
- `llvm-ar`: static archive tool
- `llvm-ranlib`: archive index tool
- `llvm-strip`: symbol stripping utility

Install the LLVM toolchain using your operating system's trusted package
manager or the official LLVM distribution. On Debian/Ubuntu, the package set
can be installed with:

```sh
sudo apt-get update
sudo apt-get install --yes clang lld llvm cmake make
```

Then build:

```sh
make native-llvm
```

The tool names can be overridden when an installation uses versioned names or
non-default paths:

```sh
make native-llvm LLVM_CXX=clang++-18 LLVM_LINKER=ld.lld-18 \
  LLVM_AR=llvm-ar-18 LLVM_RANLIB=llvm-ranlib-18 LLVM_STRIP=llvm-strip-18
```

The target uses a separate `native/build-llvm` directory so it does not reuse
a CMake cache configured for another compiler. It does not install LLVM or
download tools automatically.

## Sanitizers

`make sanitize` enables AddressSanitizer and UndefinedBehaviorSanitizer for
GNU/Clang-family compilers. MSVC enables its supported AddressSanitizer mode;
MSVC does not provide the same UndefinedBehaviorSanitizer coverage.

## CI coverage

The native CI matrix builds with GCC on Linux, Clang on Linux, AppleClang on
macOS, and MSVC on Windows. A dedicated Linux step also builds the full LLVM
toolchain target (Clang, LLD, and LLVM archive utilities). IntelLLVM is
configured as a supported compiler family but is not currently hosted in the
CI matrix because a oneAPI compiler installation and licensing/runtime setup
are not provisioned by this project. The Python lint, type-check, and test job
remains separate.

## Scope

This configuration does not install compilers on an operator's host or
download toolchains. Install the required toolchain through its official
installer or trusted package manager. Compiler configuration does not imply
that the native runtime implementation is complete.
