# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Production-grade infrastructure (Phase 1 baseline)
  - Validated configuration with `pydantic-settings` (`config.py`, `config.yaml`, `.env.example`)
  - Comprehensive `.gitignore` for data, results, venv, cache
  - Linting/formatting with `ruff` + pre-commit hooks
  - Type checking with `mypy --strict`
  - Security scanning: `bandit`, `pip-audit`, `gitleaks`
  - GitHub Actions CI pipeline (lint, type, security, test, build, docker)
  - Multi-stage Dockerfile (non-root, healthcheck, pinned base)
  - GPL-3.0 license, CONTRIBUTING.md, SECURITY.md
  - Project structure: `pyproject.toml`, optional dependencies (dvc, tracking)
- Comprehensive test suite (44 tests, 78% coverage)
  - Unit tests for config, connectivity, graph analysis, pipeline
  - Synthetic data generator for smoke tests
  - Mock-based tests for MNE/IO isolation
- Benchmark suite (`benchmarks/bench.py`)
- Documentation: README, BENCHMARKS.md, OWASP.md, CONTRIBUTING.md, SECURITY.md

### Changed
- Refactored `main.py` → CLI package (`brain_connectivity.cli`) with `click`
- Extracted pipeline logic to `brain_connectivity.pipeline` for testability
- Added type hints to all modules (`scripts/*.py`, `config.py`)
- Configuration-driven paths and parameters (no hardcoded values)

### Fixed
- Removed hardcoded subject lists and paths
- Added input validation on all pipeline parameters
- Fixed missing imports and unused variables

## [0.1.0] — 2026-12-16

### Added
- Initial neuroimaging connectivity analysis pipeline
- fMRI preprocessing (band-pass filter, ICA artifact removal)
- Functional connectivity computation (correlation matrix)
- Graph theory analysis (clustering, degree/betweenness centrality)
- Visualization (connectivity heatmap, network graph)
- Core dependencies: MNE, NetworkX, NumPy, SciPy, Matplotlib, Seaborn
- Basic README with project description

### Known Issues
- No tests
- No CI/CD
- Hardcoded paths and parameters
- No configuration management
- No type hints
- No linting/formatting
- No security scanning
- No containerization
- No license

---

## Release Template

## [X.Y.Z] — YYYY-MM-DD

### Added
- New features

### Changed
- Changes in existing functionality

### Deprecated
- Soon-to-be removed features

### Removed
- Removed features

### Fixed
- Bug fixes

### Security
- Vulnerability fixes