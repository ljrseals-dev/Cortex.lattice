.PHONY: install lint typecheck test build native sanitize clean help

PYTHON ?= python3
PIP ?= pip
CXX ?= c++

help:
	@echo "CORTEX-LATTICE targets:"
	@echo "  make install     - editable install with [dev]"
	@echo "  make lint        - ruff check"
	@echo "  make typecheck   - mypy --strict"
	@echo "  make test        - pytest"
	@echo "  make build       - python -m build"
	@echo "  make native      - build lattice-core with CXX (default: c++)"
	@echo "  make sanitize    - ASan/UBSan debug build with CXX"
	@echo "  make clean       - remove build artifacts"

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
	cmake --build native/build --parallel

sanitize:
	cmake -S native -B native/build-sanitize -DCMAKE_BUILD_TYPE=Debug \
		-DCMAKE_CXX_COMPILER="$(CXX)" \
		-DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"
	cmake --build native/build-sanitize --parallel

clean:
	rm -rf build dist *.egg-info src/*.egg-info native/build native/build-sanitize .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
