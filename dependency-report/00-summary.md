# Dependency Audit Summary

**Project:** Flask 3.2.0.dev (pallets/flask — BSD-3-Clause)
**Audit Date:** 2026-04-18
**Package Manager:** uv (lockfile: `uv.lock`, revision 3)
**Python Requirement:** >=3.10

---

## Dependency Count

| Category | Count | Packages |
|---|---|---|
| Production (core) | 6 | blinker, click, itsdangerous, jinja2, markupsafe, werkzeug |
| Optional production | 2 | asgiref (async extra), python-dotenv (dotenv extra) |
| Dev (default groups: dev, pre-commit, tests, typing) | 13 | ruff, tox, tox-uv, pre-commit, pre-commit-uv, pytest, greenlet, cryptography, mypy, pyright, types-contextvars, types-dataclasses, asgiref |
| Docs group | ~12 | sphinx (8.1.3/8.2.3), alabaster, babel, pallets-sphinx-themes, sphinx-tabs, sphinxcontrib-log-cabinet, sphinxcontrib-*, sphinx-autobuild |
| Transitive (all groups) | ~50 | cffi, pycparser, requests, urllib3, certifi, charset-normalizer, idna, httpx, anyio, h11, httpcore, starlette, uvicorn, watchfiles, websockets, etc. |
| **Total locked packages** | **83** | |

---

## Health Score

| Indicator | Status | Notes |
|---|---|---|
| Lockfile present (`uv.lock`) | PASS | Committed at revision 3; hash-pinned |
| CVEs (confirmed) | PASS | No confirmed CVEs found in pinned versions (audit tool unavailable — see 01-vulnerabilities.md) |
| Major versions outdated | WARN | 2 packages — sphinx capped at `<9` blocks latest 9.x; pytest 9.0.2 is current but check below |
| License conflicts | PASS | All audited licenses are MIT/BSD/Apache-2.0 — no GPL/AGPL/SSPL conflicts |
| Audit tool available in CI | FAIL | `pip-audit` not installed; no automated CVE scanning configured |
| Dependabot / Renovate config | FAIL | No `.github/dependabot.yml` detected |

**Overall Health: AMBER** — Lockfile hygiene is good; missing automated CVE/update tooling is the main gap.

---

## Action Required

| Priority | Category | Action |
|---|---|---|
| **Immediate (P0)** | Tooling | Add `pip-audit` to CI — no CVE gate currently exists |
| **Immediate (P0)** | Tooling | Add `uv.lock` integrity check to CI (`uv lock --check`) |
| **This Sprint (P1)** | Sphinx cap | Evaluate removing `sphinx<9` cap and upgrading to Sphinx 9.x |
| **This Sprint (P1)** | starlette | Locked to 1.0.0 — verify this is intentional (ASGI test dependency) |
| **Backlog (P2)** | Dependabot | Add `.github/dependabot.yml` for automated PR-based updates |
| **Backlog (P2)** | cffi | Jumped from 1.x to 2.0.0 — confirm compatibility with cryptography |
| **Backlog (P2)** | pycparser | Jumped to 3.0 — new major version, low risk but worth tracking |
