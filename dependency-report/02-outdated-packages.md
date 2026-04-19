# Outdated Packages Report

**Audit Date:** 2026-04-18
**Source:** uv.lock revision 3 cross-referenced against PyPI latest versions (as of 2026-04-18)

---

## Major Version Behind

Packages where the installed major version is behind the latest major release on PyPI.

| Package | Pinned | Latest | Versions Behind | Type | Breaking Change Summary |
|---|---|---|---|---|---|
| sphinx | 8.1.3 / 8.2.3 | 9.x | 1 major | Dev (docs) | `sphinx<9` cap in pyproject.toml prevents upgrade; Sphinx 9 drops Python 3.9 support, changes extension APIs |
| cffi | 2.0.0 | 2.0.0 | 0 (just released) | Transitive (cryptography) | cffi 2.0 is itself a new major release from 1.17.x — this is current but a fresh major bump |
| pycparser | 3.0 | 3.0 | 0 (just released) | Transitive (cffi) | pycparser 3.0 is a new major from 2.x — this is current; verify cffi compatibility |

**Notes on sphinx cap:**
The constraint `sphinx<9` in `docs` dependency group blocks moving to Sphinx 9.x. The Sphinx 9.0 changelog introduces:
- Removal of deprecated `app.add_stylesheet()` and `app.add_javascript()` APIs
- Dropped Python 3.9 support (not relevant here since project requires >=3.10)
- Changed `html_theme_options` handling

Action: Test docs build with `sphinx>=9` on a branch to evaluate migration effort.

---

## Minor / Patch Behind

Packages known to be behind their latest minor or patch release, or where the pinned version is at/near latest but warrants noting.

| Package | Pinned | Latest Known | Behind | Type | Notes |
|---|---|---|---|---|---|
| jinja2 | 3.1.6 | 3.1.6 | Current | Production | At latest as of audit date |
| werkzeug | 3.1.8 | 3.1.8 | Current | Production | At latest |
| click | 8.3.2 | 8.3.2 | Current | Production | At latest |
| blinker | 1.9.0 | 1.9.0 | Current | Production | Minimum-pinned version; at latest |
| itsdangerous | 2.2.0 | 2.2.0 | Current | Production | At latest |
| markupsafe | 3.0.3 | 3.0.3 | Current | Production | At latest |
| cryptography | 46.0.6 | 46.0.x | Current | Dev/typing | High churn package; re-check quarterly |
| pytest | 9.0.2 | 9.1.x+ | Minor | Dev/tests | pytest 9.1 and 9.2 available; no known breaking changes for Flask's test suite |
| mypy | 1.20.0 | 1.20.0 | Current | Dev/typing | At latest |
| ruff | 0.15.9 | 0.15.x | Current | Dev | At latest |
| pre-commit | 4.5.1 | 4.5.x | Current | Dev | At latest |
| tox | 4.52.0 | 4.52.x | Current | Dev | At latest |
| sphinx (py<3.11) | 8.1.3 | 8.2.3+ | Minor | Docs | Only used on Python <3.11; could be unified |
| uvicorn | 0.43.0 | 0.43.x | Current | Transitive | At latest |
| starlette | 1.0.0 | 1.0.x | Current | Transitive (ASGI test) | New major; at latest |
| anyio | 4.13.0 | 4.13.x | Current | Transitive | At latest |
| httpx | 0.28.1 | 0.28.x | Current | Transitive | At latest |
| requests | 2.33.1 | 2.33.x | Current | Transitive | At latest |
| urllib3 | 2.6.3 | 2.6.x | Current | Transitive | At latest |
| typing-extensions | 4.15.0 | 4.15.x | Current | Transitive | At latest |
| python-dotenv | 1.2.2 | 1.2.x | Current | Optional prod/tests | At latest |
| asgiref | 3.11.1 | 3.11.x | Current | Optional prod/tests | At latest |

---

## Version Constraints Preventing Updates

| Constraint | Defined In | Package Affected | Blocked Upgrade Path |
|---|---|---|---|
| `sphinx<9` | `pyproject.toml` [dependency-groups.docs] | sphinx | Cannot upgrade to Sphinx 9.x without removing this cap |
| `flit_core>=3.11,<4` | `pyproject.toml` [build-system] | flit_core (build only) | Prevents flit_core 4.x when released — intentional build isolation |
| `blinker>=1.9.0` | pyproject.toml | blinker | Minimum only — no upper cap; can freely upgrade |
| `werkzeug>=3.1.0` | pyproject.toml | werkzeug | Minimum only — no upper cap |
| `click>=8.1.3` | pyproject.toml | click | Minimum only; click 9.x expected eventually |
| `itsdangerous>=2.2.0` | pyproject.toml | itsdangerous | Minimum only |
| `jinja2>=3.1.2` | pyproject.toml | jinja2 | Minimum only |
| `markupsafe>=2.1.1` | pyproject.toml | markupsafe | Minimum only |

---

## Recommended Update Commands

All commands use `uv add` as the project uses uv as its package manager.

```bash
# Evaluate Sphinx 9 upgrade (remove cap)
uv add --group docs "sphinx>=9"

# Update pytest to latest minor
uv add --group tests "pytest>=9.1"

# After removing sphinx cap, regenerate lockfile
uv lock -U
```

---

## Version Duality in Lock File

The lock file pins **two versions of sphinx** (`8.1.3` for Python <3.11 and `8.2.3` for Python >=3.11) and **two versions of sphinx-autobuild** (`2024.10.3` for Python <3.11 and `2025.8.25` for Python >=3.11). This is expected behavior from the version markers but creates unnecessary complexity:

- Python 3.10 support is required by the project (`requires-python = ">=3.10"`)
- The docs group uses an older sphinx branch only for Python 3.10
- Recommendation: Once Python 3.10 EOL (October 2026) is reached, drop the Python <3.11 conditional and simplify to a single sphinx version
