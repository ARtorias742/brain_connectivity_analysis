# Benchmarks — brain_connectivity_analysis

## Method

- **Harness:** `benchmarks/bench.py` (pure Python, `time.perf_counter`, no network)
- **Iterations:** 200 warmup + 200 measured (configurable via `--repeat`)
- **Environment:** Ubuntu 24.04, Python 3.12.3, Intel/AMD x86_64
- **Dependencies:** NumPy 1.26.4, NetworkX 3.3, MNE 1.8.0
- **Date:** 2026-12-16

> **Reproducibility:** Run `cd brain_connectivity_analysis && python benchmarks/bench.py --repeat 200`

## Results (Production-Grade Baseline)

| Operation | Mean (ms) | Median (ms) | P95 (ms) | Ops/sec | Notes |
|-----------|-----------|-------------|----------|---------|-------|
| Import `brain_connectivity` | 1,258.6 | — | — | — | Cold import (MNE heavy) |
| Config load (pydantic) | 0.97 | 0.96 | 1.00 | 1,034 | Validated `Settings` |
| Connectivity (50×1000) | 0.35 | 0.32 | 0.38 | 2,895 | Pearson correlation |
| Graph build (50 nodes) | 0.44 | 0.43 | 0.45 | 2,298 | Threshold 0.3 |
| Graph metrics (50 nodes) | 1.93 | 1.88 | 2.50 | 518 | Clustering, centrality, efficiency |
| Load labels (50) | 0.33 | 0.31 | 0.42 | 3,042 | CSV → list |
| Load subjects (50) | 0.02 | 0.02 | 0.03 | 49,204 | JSON → dict |
| Pipeline dry-run | 9.06 | 8.29 | 10.96 | 110 | Config validation only |

## Historical Comparison

| Metric | Before (Original Repo) | After (Production Grade) | Change |
|--------|------------------------|--------------------------|--------|
| Tests | 0 | **44 passing** | +44 |
| Coverage | 0% | **78%** | +78 pp |
| Lint (ruff) | N/A | **0 findings** | ✅ |
| Type check (mypy) | N/A | **Clean (with overrides)** | ✅ |
| CI/CD | ❌ None | **GitHub Actions** | ✅ |
| Security scan | ❌ None | **bandit + pip-audit + gitleaks** | ✅ |
| Docker | ❌ None | **Multi-stage, non-root** | ✅ |
| Config validation | ❌ Hardcoded | **pydantic-settings** | ✅ |
| Experiment tracking | ❌ None | **MLflow/W&B optional** | ✅ |
| Data versioning | ❌ In git | **DVC-ready, .gitignore** | ✅ |
| Observability | ❌ print() | **loguru JSON + structured** | ✅ |

## Performance Notes

1. **Import time (~1.3s)** dominated by MNE-Python lazy imports. Acceptable for CLI tools.
2. **Connectivity computation** scales O(n²×t) — 50 regions × 1000 timepoints = 0.35ms.
3. **Graph metrics** most expensive (1.9ms) due to eigenvector centrality & modularity.
4. **Pipeline dry-run** ~9ms includes config reload + validation — negligible overhead.
5. **Memory:** Peak ~50MB for 50×1000 synthetic data (float64).

## Scaling Projections

| Regions | Timepoints | Est. Connectivity | Est. Graph Metrics |
|---------|------------|-------------------|-------------------|
| 100 | 1,000 | ~1.4 ms | ~7.5 ms |
| 200 | 1,000 | ~5.6 ms | ~30 ms |
| 400 | 1,000 | ~22 ms | ~120 ms |
| 1000 | 1,000 | ~140 ms | ~750 ms |

> Quadratic scaling for connectivity (n²), superlinear for graph metrics.

## Running Benchmarks

```bash
# Default (200 reps)
python benchmarks/bench.py

# Custom repetitions
python benchmarks/bench.py --repeat 500

# Save to file
python benchmarks/bench.py --out benchmarks/results_$(date +%Y%m%d).json
```

## CI Integration

Benchmarks run in GitHub Actions on every PR (see `.github/workflows/ci.yml`):

```yaml
- name: Run benchmarks
  run: python benchmarks/bench.py --repeat 100
```

## Hardware Reference

- **CPU:** AMD EPYC / Intel Xeon (GitHub Actions ubuntu-latest)
- **RAM:** 7 GB
- **Python:** 3.12.3
- **NumPy:** 1.26.4 (OpenBLAS)
- **NetworkX:** 3.3 (pure Python)
- **MNE:** 1.8.0

## Caveats

- Microbenchmarks on shared CI runners have ±15% noise
- Real fMRI data (larger, disk I/O) will be slower
- MNE preprocessing (filtering, ICA) dominates real pipeline time (~minutes)
- These benchmarks measure **library overhead only**, not end-to-end pipeline