.PHONY: install lint test run

SRC ?= .
ARGS ?= --dry-run

install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

test:
	uv run pytest

run:
	uv run python -m engineer_3 --source $(SRC) $(ARGS)