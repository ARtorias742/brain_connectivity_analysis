# Production Audit — brain_connectivity_analysis

**Repo:** `ARtorias742/brain_connectivity_analysis`  
**Branch:** `main`  
**Scan date:** 2026-12-16  
**Scanner version:** Git-Repo-Caretaker 1.2.0  

---

## 🎯 Detected Project Type(s)

| Type | Primary | Evidence |
|------|---------|----------|
| **AI/ML (training/research)** | ✅ | `mne`, `networkx`, `scipy`, `sklearn`-style pipeline, `main.py` training loop, neuroimaging data |
| **Big Data / Data Engineering** | ✅ | Multi-stage pipeline (preprocess → connectivity → graph → metrics → viz), fMRI/EEG datasets, parquet/CSV labels |
| **Data Science / Analysis** | | Notebooks absent but analysis scripts present; could benefit from Module F |

**Primary classification:** **AI/ML (neuroimaging) + Big Data pipeline**  
→ Applies **Module C (AI/ML)** + **Module E (Big Data)** + Universal Baseline

---

## 📊 Baseline Run (Clean Environment)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

| Step | Command | Result | Notes |
|------|---------|--------|-------|
| Install deps | `pip install -r requirements.txt` | ✅ | All resolve (pinned versions) |
| Lint | `ruff check .` | ❌ N/A | No ruff config; no lint step |
| Type-check | `mypy .` | ❌ N/A | No mypy config; no type hints |
| Tests | `pytest` | ❌ N/A | **No tests exist** |
| Run pipeline | `python main.py` | ❌ FAILS | Missing `data/raw/*.fif`, `data/labels/parcellation_labels.csv` |

**Conclusion:** Pipeline cannot run end-to-end without external data (expected for neuroimaging). No automated verification exists.

---

## 🔴 Findings — P0 (Security, Data Loss, Broken)

| ID | Title | Path | Impact | Suggested Fix | Effort |
|----|-------|------|--------|---------------|--------|
| **no-gitignore** | No `.gitignore` — data/, results/, `__pycache__`, `.venv` will be committed | — | Large binary data (fMRI `.fif`, `.npy`) pollutes git history; secrets risk | Add comprehensive `.gitignore` covering data, results, venv, cache, IDE | S |
| **no-env-example** | No `.env.example` — config via hardcoded paths | `main.py:10-15` | Paths hardcoded; cannot configure for different environments (cluster vs local) | Extract config to `config.yaml` + `pydantic-settings`; add `.env.example` | M |
| **no-lockfile** | No lockfile (`requirements.txt` only) | `requirements.txt` | Transitive deps unpinned → supply-chain risk, non-reproducible builds | Generate `requirements.lock` via `pip-tools` or `pip freeze`; add `pip-audit` to CI | S |
| **no-ci** | No CI/CD pipeline | — | No automated quality gates; broken code merges silently | Add `.github/workflows/ci.yml` (lint, type, test, build, audit) | M |
| **no-tests** | **Zero tests** (unit/integration/smoke) | — | No correctness guarantee; refactors break silently | Add `pytest` suite: unit tests for each module, smoke test with synthetic data | L |

---

## 🟠 Findings — P1 (Reliability, Correctness, Major Quality)

| ID | Title | Path | Impact | Suggested Fix | Effort |
|----|-------|------|--------|---------------|--------|
| **hardcoded-paths** | Hardcoded data/results paths, subject lists, threshold | `main.py:10-25` | Cannot run on different machines/clusters; no reproducibility | Config-driven paths via `config.yaml` + env overrides; CLI args for subject lists | M |
| **no-typing** | No type hints on public functions | `scripts/*.py` | Hard to maintain; no static analysis; IDE support limited | Add type hints; enable `mypy --strict` in CI | M |
| **no-config-validation** | Magic constants (threshold=0.3, ICA n_components=20, filter 0.01-0.1Hz) | `scripts/preprocess.py`, `graph_analysis.py` | Silent wrong results if params invalid; no validation | Pydantic `Settings` with ranges; fail-fast on bad config | S |
| **no-data-versioning** | Raw data (`.fif`, labels CSV) not versioned | `data/` (not tracked) | Cannot reproduce exact analysis; no dataset card | Add DVC for `data/raw/`, `data/labels/`; create `dataset_card.md` | L |
| **no-experiment-tracking** | No MLflow/W&B; metrics saved as raw `.npy` | `main.py:55` | Cannot compare runs; no lineage | Add MLflow tracking (params, metrics, artifacts, git commit) | M |
| **no-reproducibility** | Random seeds set (42) but not comprehensive | `preprocess.py:15` | CUDA, numpy, python hash seed not controlled | Set `PYTHONHASHSEED`, `torch.manual_seed`, `np.random.seed`, document hardware | M |
| **no-pipeline-modularity** | All logic in `main.py`; not importable as modules | `main.py` | Cannot unit-test steps independently; notebooks would be better for exploration | Refactor `main.py` → `pipeline.py` with CLI entry point (`click`/`argparse`) | M |
| **no-dockerfile** | No containerization | — | Cannot deploy to cluster/cloud reproducibly | Multi-stage `Dockerfile` (non-root, healthcheck, pinned base digest) | M |
| **no-observability** | No structured logs, no `/health`, no metrics | — | Cannot monitor pipeline runs in production | `loguru` + structured JSON logs; CLI progress bars; optional Prometheus pushgateway | S |
| **no-docs** | Only minimal `README.md` | `README.md` | New users cannot run from clean clone; no architecture diagram | Full README (quickstart, config, architecture, test, deploy, contribute) | M |

---

## 🟡 Findings — P2 (Polish)

| ID | Title | Path | Impact | Suggested Fix | Effort |
|----|-------|------|--------|---------------|--------|
| **no-license** | No `LICENSE` file | — | Legal ambiguity; cannot be used by others | Add GPL-3.0 (as requested) | S |
| **no-contributing** | No `CONTRIBUTING.md` | — | No contribution guidelines | Add standard contributing guide | S |
| **no-security-md** | No `SECURITY.md` | — | No vulnerability reporting process | Add security policy | S |
| **no-changelog** | No `CHANGELOG.md` | — | No release history | Add Keep a Changelog format | S |
| **no-pre-commit** | No pre-commit hooks | — | Lint/formatting not enforced locally | Add `.pre-commit-config.yaml` (ruff, mypy, codespell) | S |
| **no-codespell** | Typos possible in docs/comments | — | Minor quality | Add `codespell` to pre-commit | S |
| **viz-output-hardcoded** | Plot output paths hardcoded | `visualize.py` | Cannot redirect outputs | Config-driven output dir | S |

---

## 📋 Assumptions

1. **Goal:** Reproducible neuroimaging analysis pipeline for research → production (publication-grade, cluster-deployable).
2. **Data:** Raw fMRI/EEG (`.fif`) and parcellation labels are external (DVC/S3), not in git.
3. **Scale:** Single-subject to cohort (10s–100s subjects); runs on CPU cluster (no GPU required).
4. **Compliance:** No PII/health data in repo (raw data external); but if real subject data used, HIPAA/GDPR applies.
5. **No paid dependencies:** All tools (MNE, NetworkX, scikit-learn) are open-source.

---

## ❓ Questions for User (if interactive)

1. **Target environment:** Local only, SLURM cluster, Kubernetes, or cloud (AWS Batch/GCP Vertex)?
2. **Experiment tracking:** MLflow (self-hosted), Weights & Biases, or none?
3. **Data versioning:** DVC + S3/GCS, or Git LFS, or none?
4. **Orchestration:** Bare Python CLI, or Airflow/Prefect/Dagster DAGs?
5. **Add-ons wanted:** None (baseline only) per current scope.

---

## 🎯 Recommended Phase Plan

| Phase | Focus | Est. Effort |
|-------|-------|-------------|
| **1. Universal Baseline** | `.gitignore`, `.env.example`, config validation, lint (ruff), type-check (mypy), pre-commit, CI, lockfile, Dockerfile, GPL-3.0 license, docs | ~4–6 hrs |
| **2. Module C (AI/ML)** | Reproducibility (seeds, config), data versioning (DVC), experiment tracking (MLflow), pipeline modularity (CLI), smoke test with synthetic data, dataset/model cards | ~6–8 hrs |
| **3. Module E (Big Data)** | Idempotent pipeline stages, data contracts (schema validation), lineage, backfill support | ~3–4 hrs |
| **4. Release Readiness** | Benchmarks, final audit, README with "Did X improved Y by doing Z" stats | ~1–2 hrs |

**Total estimate:** ~14–20 hours for full production grade.

---

## 📈 Readiness Score (Current)

| Category | Score | Weight | Weighted |
|----------|-------|--------|----------|
| Security (secrets, deps) | 60/100 | 0.20 | 12 |
| Configuration | 20/100 | 0.15 | 3 |
| Code Quality (lint, types) | 10/100 | 0.15 | 1.5 |
| Testing | 0/100 | 0.20 | 0 |
| CI/CD | 0/100 | 0.10 | 0 |
| Observability | 0/100 | 0.05 | 0 |
| Documentation | 30/100 | 0.10 | 3 |
| Domain (AI/ML + Data) | 15/100 | 0.05 | 0.75 |
| **TOTAL** | — | **1.00** | **20.25/100** |

**Grade: F** — Not production ready. Critical gaps in testing, CI, config, reproducibility.

---

## 🚀 Next Steps (Auto-apply if approved)

1. Create branch `prod/baseline`
2. Apply Universal Baseline (Phase 1)
3. Run `ruff`, `mypy`, `pytest` — iterate until green
4. Apply Module C + E (Phase 2)
5. Benchmark before/after → update README
6. Open PR with full changelog

**Ready to proceed?** Say "yes" and I'll start with Phase 1.