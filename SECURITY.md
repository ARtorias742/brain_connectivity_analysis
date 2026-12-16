# Security Policy

## 🔒 Supported Versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅ Yes    |

Only the latest minor release receives security updates.

## 🛡️ Reporting a Vulnerability

**Do not file a public issue** for security vulnerabilities.

Instead, email: **security@artorias.dev** (or use GitHub's private vulnerability reporting)

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We will acknowledge within 48 hours and provide a timeline for fix.

## 🔍 Security Measures in This Repo

### Supply Chain
- All dependencies pinned in `requirements.txt`
- `pip-audit` runs in CI on every PR
- `Dependabot` alerts enabled for automated PRs
- `gitleaks` scans for secrets on every commit

### Code Quality
- `bandit` static analysis in CI
- `ruff` with security rules (C4, S)
- `mypy --strict` for type safety
- Pre-commit hooks prevent common issues

### Runtime
- Docker runs as non-root user (UID 1000)
- No hardcoded secrets (uses `.env` + `.env.example`)
- Input validation via `pydantic` settings
- Structured logging (no sensitive data in logs)

### Data Privacy
- **No subject data in repo** — raw fMRI/EEG external (DVC/S3)
- If you use real data: ensure HIPAA/GDPR compliance
- Synthetic test data only in CI
- No PHI/PII in code, config, or logs

## 🚫 Known Limitations

- MNE-Python reads local `.fif` files — ensure file permissions are correct
- No authentication/authorization in pipeline (single-user research tool)
- MLflow/W&B tracking optional — credentials via env vars only

## 📋 Security Checklist for Contributors

- [ ] No secrets in code, config, or test data
- [ ] `gitleaks detect` passes locally
- [ ] `bandit -r .` shows no new HIGH/MEDIUM issues
- [ ] Dependencies updated via `pip-audit` fix
- [ ] Input validation on all user-facing functions
- [ ] Logs redact sensitive values (paths OK, tokens not)

## 📞 Contact

Security team: **security@artorias.dev**
PGP key: Available on request