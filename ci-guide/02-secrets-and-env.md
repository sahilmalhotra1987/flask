# 02 — Secrets and Environment Variables

## Overview

Flask's CI pipeline is intentionally minimal in its secrets requirements. The test suite
has no network calls or external service dependencies, so most jobs need no secrets at all.
Secrets only appear at the publish stage.

---

## Secrets Required by CI

| Secret Name   | Used By                  | Description                                             |
|---------------|--------------------------|---------------------------------------------------------|
| `PYPI_TOKEN`  | Publish workflow (tag push) | API token for uploading to PyPI via `twine` or `uv publish` |

No other secrets are used by the standard test/lint/typing pipeline.

---

## Environment Variables from `pyproject.toml` Tool Configs

### pytest (`[tool.pytest.ini_options]`)

| Setting            | Value        | Effect                                              |
|--------------------|--------------|-----------------------------------------------------|
| `testpaths`        | `["tests"]`  | pytest only looks in the `tests/` directory         |
| `filterwarnings`   | `["error"]`  | Every Python warning is turned into a test failure  |

No env vars are required to invoke pytest. The `filterwarnings = ["error"]` setting is
the most common source of surprise failures — code that emits `DeprecationWarning` will
fail even if it produces correct output.

### mypy (`[tool.mypy]`)

No special env vars. mypy reads its config directly from `pyproject.toml`.

Key settings that affect behavior:
- `python_version = "3.10"` — type-checks as if targeting Python 3.10, even when run on 3.12+
- `strict = true` — implies `--disallow-untyped-defs`, `--no-implicit-optional`, etc.

### pyright (`[tool.pyright]`)

No special env vars. pyright reads its config from `pyproject.toml`.

- `typeCheckingMode = "basic"` — less strict than mypy; will not catch all mypy errors

### ruff (`[tool.ruff]`)

No env vars. Key config:
```toml
[tool.ruff]
src = ["src"]       # tells ruff which directories are first-party imports (for isort)
fix = true          # auto-applies safe fixes
show-fixes = true   # reports what was fixed
output-format = "full"

[tool.ruff.lint]
select = ["B", "E", "F", "I", "UP", "W"]
# B = flake8-bugbear, E/W = pycodestyle, F = pyflakes, I = isort, UP = pyupgrade

[tool.ruff.lint.isort]
force-single-line = true    # each import on its own line
order-by-type = false       # don't separate TYPE_CHECKING imports by type
```

### codespell (`[tool.codespell]`)

```toml
[tool.codespell]
ignore-words-list = "te"
```

`"te"` is explicitly ignored because it appears in some template or variable names.

---

## Local Development Environment Setup

### What you need installed locally

```
# Python 3.10 or later
# uv (package manager)
pip install uv        # or: curl -LsSf https://astral.sh/uv/install.sh | sh

# Install all dependency groups (dev + pre-commit + tests + typing)
uv sync

# Install pre-commit hooks into .git/hooks/
uv run pre-commit install
```

The `[tool.uv]` section sets the default groups:
```toml
[tool.uv]
default-groups = ["dev", "pre-commit", "tests", "typing"]
```

So `uv sync` installs everything needed for development, testing, type-checking, and
pre-commit in one command.

### Environment variables needed locally

None are required to run tests, lint, or type checks. The Flask test suite does not
read environment variables for its operation (python-dotenv is a test dependency because
Flask itself supports it, not because the tests require a `.env` file).

---

## uv.lock Integrity Check

The `uv-lock` pre-commit hook (from `astral-sh/uv-pre-commit`) runs `uv lock --check`
on every commit. This verifies that `uv.lock` is consistent with the dependency
declarations in `pyproject.toml`.

**What "consistent" means:**
- Every package listed in `[project.dependencies]` and `[dependency-groups]` has a
  corresponding entry in `uv.lock`.
- No entries in `uv.lock` are orphaned (dependency was removed from `pyproject.toml`).
- No version constraint in `pyproject.toml` is violated by a pinned version in `uv.lock`.

**When the check fails:**
- You added or removed a dependency in `pyproject.toml` but did not run `uv lock`.
- You edited `uv.lock` manually (do not do this).
- A dependency's own `pyproject.toml` changed on PyPI after `uv.lock` was generated.

**How to fix:**
```bash
uv lock        # regenerate uv.lock to match pyproject.toml
git add uv.lock
git commit -m "chore: update uv.lock"
```

---

## CI vs Local Env Var Comparison

| Variable / Secret    | Local Dev     | CI (PR jobs) | CI (Publish) |
|----------------------|---------------|--------------|--------------|
| `PYPI_TOKEN`         | Not needed    | Not needed   | Required     |
| Python version       | Any >=3.10    | Matrix: 3.10–3.14, PyPy 3.11 | N/A |
| OS                   | Your machine  | Linux + Windows + macOS | ubuntu-latest |
| `uv.lock` respected  | Yes (`uv sync`) | Yes (`use_frozen_constraints = true`) | Yes |
