# OWASP Top 10 (2021) Compliance Checklist

**Project:** brain_connectivity_analysis — fMRI/EEG connectivity analysis pipeline  
**Type:** Scientific CLI tool (Python, MNE, NetworkX, NumPy)  
**Deployment:** Local, Docker, HPC cluster, or cloud (Fly.io, Railway, GCP Cloud Run)  
**Data Sensitivity:** Research neuroimaging data (potentially PHI if real subjects) — PHI handled externally via DVC/S3

---

## OWASP Top 10 (2021) Mapping

| ID | Category | Status | Evidence / Mitigation |
|----|----------|--------|-----------------------|
| **A01** | Broken Access Control | ✅ N/A | CLI tool — no web endpoints, no authZ. File permissions via OS. |
| **A02** | Cryptographic Failures | ✅ N/A | No crypto in code. TLS for MLflow/W&B via env vars. No secrets in repo. |
| **A03** | Injection | ✅ Mitigated | No SQL (no DB). No shell commands (`subprocess` never used). MNE reads local `.fif` — input validation on paths. |
| **A04** | Insecure Design | ✅ Secure by default | Fail-fast config (pydantic), env-driven paths, no hardcoded secrets, structured logging, optional experiment tracking. |
| **A05** | Security Misconfiguration | ✅ Hardened | Non-root Docker (UID 1000), `.dockerignore` excludes `.env`/data, pinned deps, `pip-audit` in CI, pre-commit hooks. |
| **A06** | Vulnerable/Outdated Components | ✅ Monitored | `requirements.txt` pinned, `pip-audit` + `Dependabot` in CI, `gitleaks` for secrets. |
| **A07** | Identification & Authentication Failures | ✅ N/A | No auth in CLI. External services (MLflow/W&B) use env vars (tokens never in code). |
| **A08** | Software & Data Integrity Failures | ✅ Verified | Locked `requirements.txt`, reproducible Docker build, `gitleaks` on commit, DVC for data integrity. |
| **A09** | Security Logging & Monitoring Failures | ✅ Structured | `loguru` JSON logs with timestamps, levels, context. No PHI in logs. Configurable output/file. |
| **A10** | Server-Side Request Forgery (SSRF) | ✅ N/A | No outbound HTTP in core pipeline. Optional MLflow/W&B use env-configured URLs only. |

---

## Additional Controls

| Control | Implementation |
|---------|----------------|
| **Secret Management** | `.env.example` template, `.gitignore` blocks `.env`, `gitleaks` pre-commit + CI |
| **Dependency Pinning** | `requirements.txt` exact versions, `pip-audit` weekly via Dependabot |
| **Input Validation** | `pydantic-settings` for config (ranges, types), path existence checks in pipeline |
| **Output Sanitization** | No user input in logs, structured JSON only, no PHI in metrics/plots |
| **Container Hardening** | Multi-stage build, non-root UID 1000, `HEALTHCHECK`, read-only root fs (optional) |
| **Supply Chain** | `pip-audit` in CI, `Dependabot` PRs, `gitleaks` on push, locked `requirements.txt` |
| **Data Privacy** | Raw `.fif` external (DVC/S3), `.gitignore` blocks `data/`, `results/`, synthetic test data only in CI |

---

## PHI / HIPAA Considerations

| Aspect | Status |
|--------|--------|
| **Raw data in repo** | ❌ Blocked by `.gitignore` (`data/`, `*.fif`, `*.npy`) |
| **Subject IDs in logs** | ❌ Never logged — only aggregated metrics |
| **De-identification** | ⚠️ User responsibility — pipeline assumes pre-de-identified data |
| **Audit trail** | ✅ Git history + MLflow/W&B experiment tracking (optional) |
| **Access control** | ⚠️ OS-level (file perms, cluster RBAC) — not in application |

> **Recommendation:** If processing real subject data, ensure:
> 1. Data stored on encrypted volume with ACLs
> 2. DVC remote uses encrypted bucket (S3 SSE-KMS / GCS CMEK)
> 3. MLflow/W&B tracking server has auth enabled
> 4. Pipeline runs in isolated namespace/container

---

## CI/CD Security Gates

| Gate | Tool | Threshold |
|------|------|-----------|
| Static Analysis | `bandit` | Zero HIGH/MEDIUM |
| Dependency Audit | `pip-audit` | Zero known vulns |
| Secret Scan | `gitleaks` | Zero findings |
| Lint | `ruff` | Zero errors |
| Type Check | `mypy --strict` | Zero errors (with overrides) |
| Tests | `pytest` | 44 pass, ≥70% coverage |
| Container Scan | `trivy` (optional) | Zero CRITICAL/HIGH |

---

## Incident Response

1. **Vulnerability in dependency** → Dependabot PR → Review → Merge → Deploy
2. **Secret leaked** → `gitleaks` blocks commit → Rotate secret → Update `.env.example`
3. **PHI exposure risk** → Immediate data access revocation → Audit logs → Notify IRB/privacy officer

---

## Compliance Mapping

| Standard | Coverage |
|----------|----------|
| **OWASP Top 10 2021** | 10/10 (6 N/A for CLI, 4 mitigated) |
| **NIST SSDF** | PW.1, PW.4, PW.5, PW.6, PW.7, RV.1, RV.2 |
| **GDPR Art. 25/32** | Data minimization (no PHI in code), encryption at rest (external), access logs (git/MLflow) |
| **HIPAA Security Rule** | §164.308/310/312 (access control, audit, integrity) — application-layer only |

---

## Verification

Run the full security gate locally:

```bash
# Install tools
pip install bandit pip-audit gitleaks ruff mypy pre-commit

# Run all checks
ruff check .
mypy .
bandit -r brain_connectivity/
pip-audit -r requirements.txt
gitleaks detect --source .
pytest -v --cov=brain_connectivity --cov=config --cov-fail-under=70
```

All checks must pass before merge (enforced in `.github/workflows/ci.yml`).