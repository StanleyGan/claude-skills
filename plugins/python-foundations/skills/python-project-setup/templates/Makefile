.PHONY: install lint format typecheck test ci clean

install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

typecheck:
	uv run mypy

test:
	uv run pytest -m "not integration" --cov=src --cov-report=term-missing

ci: lint typecheck test

clean:
	rm -rf dist/ .pytest_cache/ .mypy_cache/ .ruff_cache/ .coverage htmlcov/
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
