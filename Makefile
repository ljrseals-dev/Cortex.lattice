.PHONY: install lint typecheck test build native sanitize clean help

PYTHON ?= python3
PIP ?= pip

help:
	@echo "CORTEX-LATTICE targets:"
	@echo "  make install     - editable install with [dev]"
	@echo "  make lint        - ruff check"
	@echo "  make typecheck   - mypy --strict"
	@echo "  make test        - pytest"
	@echo "  make build       - python -m build"
	@echo "  make native      - build lattice-core (CMake)"
	@echo "  make sanitize    - ASan/UBSan debug native build"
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
	mkdir -p native/build
	cd native/build && cmake .. -DCMAKE_BUILD_TYPE=Release && cmake --build .

sanitize:
	mkdir -p native/build-sanitize
	cd native/build-sanitize && \
		cmake .. -DCMAKE_BUILD_TYPE=Debug \
		-DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" \
		-DCMAKE_C_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" && \
		cmake --build .

clean:
	rm -rf build dist *.egg-info src/*.egg-info native/build native/build-sanitize .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
