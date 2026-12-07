.PHONY: install lint typecheck test build native native-llvm sanitize clean help

PYTHON ?= python3
PIP ?= pip
CXX = c++
LLVM_CXX ?= clang++
LLVM_LINKER ?= ld.lld
LLVM_AR ?= llvm-ar
LLVM_RANLIB ?= llvm-ranlib
LLVM_STRIP ?= llvm-strip

help:
	@echo "CORTEX-LATTICE targets:"
	@echo "  make install       - editable install with [dev]"
	@echo "  make lint          - ruff check"
	@echo "  make typecheck     - mypy --strict"
	@echo "  make test          - pytest"
	@echo "  make build         - python -m build"
	@echo "  make native        - build lattice-core with CXX (default: c++)"
	@echo "  make native-llvm   - build with Clang, LLD, and LLVM binutils"
	@echo "  make sanitize      - sanitizer build supported by selected compiler"
	@echo "  make clean         - remove build artifacts"

install:
	$(PIP) install -e ".[dev]"

lint:
	ruff check src tests

typecheck:
	mypy --strict src/cortex_lattice

test:
	pytest

build:
	$(PYTHON) -m build

native:
	cmake -S native -B native/build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER="$(CXX)"
	cmake --build native/build --config Release --parallel

native-llvm:
	cmake -S native -B native/build-llvm -DCMAKE_BUILD_TYPE=Release \
		-DCMAKE_CXX_COMPILER="$(LLVM_CXX)" \
		-DCMAKE_LINKER="$(LLVM_LINKER)" \
		-DCMAKE_AR="$(LLVM_AR)" \
		-DCMAKE_RANLIB="$(LLVM_RANLIB)" \
		-DCMAKE_STRIP="$(LLVM_STRIP)" \
		-DCMAKE_EXE_LINKER_FLAGS="-fuse-ld=lld" \
		-DCMAKE_SHARED_LINKER_FLAGS="-fuse-ld=lld"
	cmake --build native/build-llvm --config Release --parallel

sanitize:
	cmake -S native -B native/build-sanitize -DCMAKE_BUILD_TYPE=Debug \
		-DCMAKE_CXX_COMPILER="$(CXX)" -DLATTICE_ENABLE_SANITIZERS=ON
	cmake --build native/build-sanitize --config Debug --parallel

clean:
	rm -rf build dist *.egg-info src/*.egg-info native/build native/build-llvm native/build-sanitize .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
