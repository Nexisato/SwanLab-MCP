.PHONY: format lint test sync-skills

format:
	-uvx isort . --skip-gitignore
	-uvx ruff format . --quiet

lint:
	uv run ruff check .

test:
	uv run pytest

sync-skills:
	uv run python scripts/sync_skills.py
