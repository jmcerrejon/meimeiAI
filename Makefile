
.PHONY: help setup run run-safe-res build-macos test ruff ruff-fix clean clean-env reset-env

help:
	@echo "Available targets:"
	@echo "  make setup                 - Install dependencies with uv sync"
	@echo "  make run INPUT=path        - Run the app on an image or directory"
	@echo "  make run-safe-res          - Run safe recursive preview on res/"
	@echo "  make build-macos           - Build a standalone macOS executable with PyInstaller"
	@echo "  make test                  - Run pytest"
	@echo "  make ruff                  - Run ruff check"
	@echo "  make ruff-fix              - Run ruff check --fix"
	@echo "  make clean                 - Clean caches and artifacts"
	@echo "  make clean-env             - Remove .venv"
	@echo "  make reset-env             - Recreate environment (clean-env + setup)"

setup:
	uv sync

run:
	@test -n "$(INPUT)" || (echo "Usage: make run INPUT=/path/to/image-or-directory [ARGS='--safe --recursive']" && exit 1)
	uv run meimeiai "$(INPUT)" $(ARGS)

run-safe-res:
	uv run meimeiai res --safe --recursive

build-macos:
	uv run pyinstaller --onefile --name meimeiai --paths src run_meimeiai.py

test:
	uv run pytest

ruff:
	uv run ruff check .

ruff-fix:
	uv run ruff check . --fix

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache .mypy_cache htmlcov
	rm -rf build dist
	rm -f .coverage meimeiai.spec

clean-env:
	rm -rf .venv

reset-env: clean-env setup
