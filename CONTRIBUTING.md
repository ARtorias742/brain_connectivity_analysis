# Contributing to Brain Connectivity Analysis

Thank you for your interest in contributing! This document outlines the process for contributing to this neuroimaging analysis pipeline.

## 🤝 Ways to Contribute

- **Bug reports** — File an issue with reproduction steps
- **Feature requests** — Propose new analysis methods, visualizations, or metrics
- **Code contributions** — Fix bugs, add tests, improve performance
- **Documentation** — Improve README, add docstrings, write tutorials
- **Data/validation** — Share synthetic test data, validate against known datasets

## 🚀 Quick Start for Contributors

```bash
# 1. Fork and clone
git clone https://github.com/YOUR_FORK/brain_connectivity_analysis.git
cd brain_connectivity_analysis

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dev dependencies
pip install -r requirements-dev.txt
pre-commit install

# 4. Run tests to verify setup
pytest -v

# 5. Create a branch
git checkout -b feat/your-feature-name
```

## 📋 Development Standards

### Code Style
- **Formatter:** `ruff format` (line length 120, double quotes)
- **Linter:** `ruff check` (strict selection)
- **Types:** `mypy --strict` on all new code
- **Pre-commit:** All hooks must pass (`pre-commit run --all-files`)

### Testing
- **Unit tests:** One test file per module in `tests/`
- **Coverage target:** ≥70% (enforced in CI)
- **Smoke test:** Synthetic data pipeline must pass in CI
- **Run locally:** `pytest -v --cov=brain_connectivity --cov=config`

### Commits
Use [Conventional Commits](https://www.conventionalcommits.org/):
```
feat: add new graph metric (eigenvector centrality)
fix: handle NaN in connectivity matrix
docs: update README with Docker instructions
test: add synthetic data generator
refactor: extract pipeline class from main.py
```

### Pull Requests
1. **Title:** Conventional commit format
2. **Description:** What changed, why, and how to test
3. **Checks:** All CI status checks must pass
4. **Review:** At least one maintainer approval
5. **Squash:** Merge with squash to keep history clean

## 🧪 Adding Tests

```python
# tests/test_connectivity.py
import numpy as np
import pytest
from brain_connectivity.connectivity import compute_connectivity

def test_compute_connectivity_symmetric():
    """Correlation matrix should be symmetric."""
    rng = np.random.default_rng(42)
    data = rng.normal(size=(10, 100))
    class MockRaw:
        def get_data(self): return data
    conn = compute_connectivity(MockRaw(), labels=[f"ch{i}" for i in range(10)])
    assert np.allclose(conn, conn.T, atol=1e-10)

def test_compute_connectivity_no_nan():
    """Output should have no NaN values."""
    rng = np.random.default_rng(42)
    data = rng.normal(size=(5, 50))
    class MockRaw:
        def get_data(self): return data
    conn = compute_connectivity(MockRaw(), labels=[f"ch{i}" for i in range(5)])
    assert not np.any(np.isnan(conn))
```

## 📦 Adding Dependencies

1. Add to `requirements.txt` with pinned version
2. Run `pip-tools compile requirements.in` (if using pip-tools)
3. Update `requirements-dev.txt` if dev-only
4. Run `pip-audit` to check for vulnerabilities
5. Update `pyproject.toml` optional-dependencies if appropriate

## 🐳 Docker Changes

- Test locally: `docker build -t brain-connectivity . && docker run --rm brain-connectivity --help`
- Multi-stage builds preferred
- Non-root user required
- Healthcheck must pass

## 📚 Documentation

- Update `README.md` for user-facing changes
- Add docstrings to all public functions (Google style)
- Type hints required for all public APIs
- Architecture changes → update Mermaid diagram in README

## 🔒 Security

- Never commit secrets, API keys, or real subject data
- Run `gitleaks detect` before pushing
- Report vulnerabilities privately via [SECURITY.md](SECURITY.md)

## 🏷️ Releases

Maintainers only:
1. Update `CHANGELOG.md`
2. Bump version in `pyproject.toml`
3. Tag: `git tag v0.2.0 && git push origin v0.2.0`
4. GitHub Actions builds and publishes to PyPI (if configured)

## ❓ Questions?

Open a [Discussion](https://github.com/ARtorias742/brain_connectivity_analysis/discussions) or file an issue.