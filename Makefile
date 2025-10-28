.PHONY: help install test lint format clean build publish dev

help:  ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	poetry install

dev:  ## Install dependencies including dev tools
	poetry install --with dev
	poetry run pre-commit install

test:  ## Run tests
	poetry run pytest --cov=aicsg --cov-report=term-missing --cov-report=html

test-verbose:  ## Run tests with verbose output
	poetry run pytest -vv --cov=aicsg --cov-report=term-missing

test-fast:  ## Run tests without coverage
	poetry run pytest -v

lint:  ## Run all linters
	poetry run black --check aicsg tests
	poetry run ruff check aicsg tests
	poetry run mypy aicsg

format:  ## Format code with black
	poetry run black aicsg tests

fix:  ## Auto-fix linting issues
	poetry run black aicsg tests
	poetry run ruff check --fix aicsg tests

typecheck:  ## Run type checking with mypy
	poetry run mypy aicsg

clean:  ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete

build:  ## Build distribution packages
	poetry build

publish:  ## Publish to PyPI
	poetry publish

publish-test:  ## Publish to Test PyPI
	poetry publish -r testpypi

docs:  ## Generate documentation
	@echo "Documentation generation coming soon..."

run-example:  ## Run example scan
	poetry run aicsg scan examples/

check:  ## Run all checks (lint + test)
	make lint
	make test

pre-commit:  ## Run pre-commit hooks on all files
	poetry run pre-commit run --all-files

update:  ## Update dependencies
	poetry update

lock:  ## Update lock file
	poetry lock

shell:  ## Start poetry shell
	poetry shell

version:  ## Show version
	poetry run aicsg --version

scan-self:  ## Scan this project with aicsg
	poetry run aicsg scan aicsg/ --format terminal --severity medium
