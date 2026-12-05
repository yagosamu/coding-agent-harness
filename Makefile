.DEFAULT_GOAL := help

install: ## Create the venv and install git hooks
	uv sync
	uv run pre-commit install --hook-type pre-commit --hook-type pre-push

fmt: ## Format and auto-fix lint
	uv run ruff format
	uv run ruff check --fix

check: ## Format check, lint, unit tests (what the hooks run)
	uv run ruff format --check
	uv run ruff check
	uv run pytest tests/unit -q

test: ## Full test suite
	uv run pytest

ci: ## Lockfile check, format check, lint, full test suite
	uv lock --check
	uv run ruff format --check
	uv run ruff check
	uv run pytest

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*## "}{printf "  %-10s %s\n",$$1,$$2}'

.PHONY: install fmt check test ci help
