.PHONY: install lint test run

install:
	uv sync

lint:
	uv run ruff check
	uv run ruff format --check


test:
	uv run pytest


run:
	uv run python -m engineer_3