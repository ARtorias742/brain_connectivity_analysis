# Brain Connectivity Analysis — Makefile
# Usage: make <target>

.PHONY: help install test lint format type-check security build docker clean

help:
	@echo "Brain Connectivity Analysis - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  install        Install production dependencies"
	@echo "  install-dev    Install development dependencies"
	@echo "  pre-commit     Install pre-commit hooks"
	@echo ""
	@echo "Quality:"
	@echo "  lint           Run ruff linter"
	@echo "  format         Run ruff formatter"
	@echo "  type-check     Run mypy type checker"
	@echo "  security       Run security scans (bandit, pip-audit, gitleaks)"
	@echo "  check-all      Run all quality checks"
	@echo ""
	@echo "Testing:"
	@echo "  test           Run pytest with coverage"
	@echo "  test-smoke     Run synthetic data pipeline test"
	@echo "  test-cov       Run tests with coverage report"
	@echo ""
	@echo "Build:"
	@echo "  build          Build wheel and sdist"
	@echo "  docker         Build Docker image"
	@echo "  docker-test    Test Docker container"
	@echo ""
	@echo "Maintenance:"
	@echo "  clean          Remove build artifacts and cache"
	@echo "  update-deps    Update dependencies to latest compatible versions"

# ─── Setup ────────────────────────────────────────────────────────────────
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt
	pre-commit install

pre-commit:
	pre-commit install

# ─── Quality ──────────────────────────────────────────────────────────────
lint:
	ruff check .

format:
	ruff format .

type-check:
	mypy .

security:
	bandit -r . -x tests,.venv,build,dist
	pip-audit -r requirements.txt
	gitleaks detect --source . --verbose

check-all: lint type-check security test

# ─── Testing ──────────────────────────────────────────────────────────────
test:
	python -m pytest -v --cov=brain_connectivity --cov=config --cov-report=term-missing

test-smoke:
	python tests/generate_synthetic_data.py
	python -m brain_connectivity run --subjects-file tests/synthetic_subjects.json --dry-run

test-cov:
	python -m pytest -v --cov=brain_connectivity --cov=config --cov-report=xml --cov-report=term-missing --cov-fail-under=60

# ─── Build ────────────────────────────────────────────────────────────────
build:
	python -m build

docker:
	docker build -t brain-connectivity .

docker-test:
	docker run --rm brain-connectivity --help

# ─── Maintenance ──────────────────────────────────────────────────────────
clean:
	rm -rf build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage coverage.xml bandit-report.json pip-audit-report.json
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

update-deps:
	pip install --upgrade pip
	pip install --upgrade -r requirements.txt -r requirements-dev.txt
	pip freeze > requirements.txt