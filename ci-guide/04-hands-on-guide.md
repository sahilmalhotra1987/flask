# 04 — Hands-On Guide

Practical recipes for common developer tasks.

---

## 1. Run the Full Local CI Equivalent Before Pushing

This is the minimum you should run before opening a PR. It replicates what every CI job
will do.

```bash
# Step 1: Ensure your environment is up to date
uv sync

# Step 2: Run lint + format + uv-lock check (the "style" CI job)
tox -e style
# Equivalent to: uv run pre-commit run --all-files

# Step 3: Run tests on your local Python (fast local check)
tox -e py3.12      # replace with your installed version: py3.10, py3.11, py3.13

# Step 4: Run type checking (mypy + pyright)
tox -e typing

# Optional Step 5: Run against minimum dependency versions
tox -e tests-min
```

**To run everything in parallel (requires tox >= 4 and multiple cores):**
```bash
tox --parallel auto -e style,py3.12,typing
```

**Fastest "is it broken?" check before committing:**
```bash
uv run pre-commit run --all-files && uv run pytest -x --tb=short
```

---

## 2. How to Skip Pre-commit for Emergency Pushes (and Why You Shouldn't)

### How to skip

```bash
# Skip all hooks for one commit
git commit --no-verify -m "emergency fix"

# Skip only specific hooks using SKIP env var
SKIP=ruff-format git commit -m "wip: formatted manually"
```

### Why you shouldn't

Skipping pre-commit means:
1. **The CI style job will fail** — ruff, codespell, and trailing-whitespace all run
   in CI too. If they'd have failed locally, they'll fail in CI and block the merge.
2. **Reviewers see noise** — auto-fixable formatting issues pollute the diff.
3. **uv-lock check skipped** — if your lock is out of sync, the next developer who
   runs `uv sync --locked` will get an error.

**The correct alternative for emergency situations:**
```bash
# Fix all auto-fixable issues in one shot, then commit
uv run pre-commit run --all-files
git add -u                    # stage any files pre-commit modified
git commit -m "emergency fix"
```

This takes ~15 seconds and avoids a broken CI pipeline.

---

## 3. How to Add a New pytest Marker

Flask's `pyproject.toml` does not currently define custom markers — the test suite uses
pytest's built-in marks only (`@pytest.mark.skip`, `@pytest.mark.parametrize`, etc.).

If you need to add a custom marker (e.g., `@pytest.mark.slow`):

**Step 1: Register the marker in `pyproject.toml`**
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
filterwarnings = ["error"]
markers = [
    "slow: marks tests as slow (deselect with '-m \"not slow\"')",
]
```

**Step 2: Apply the marker to tests**
```python
import pytest

@pytest.mark.slow
def test_something_expensive():
    ...
```

**Step 3: Use the marker to filter test runs**
```bash
# Run only slow tests
uv run pytest -m slow

# Skip slow tests
uv run pytest -m "not slow"
```

**Why registration is required:** Without `markers = [...]`, pytest emits a
`PytestUnknownMarkWarning`. Since `filterwarnings = ["error"]` is active, this warning
becomes an error and your test run fails immediately.

---

## 4. How to Update a Dependency and Regenerate `uv.lock`

### Adding a new dependency

```bash
# Add to [project.dependencies] (runtime dep)
uv add some-package

# Add to a dependency group (dev/test/typing dep)
uv add --group tests some-test-tool

# Add with a version constraint
uv add "werkzeug>=3.2.0"
```

`uv add` automatically:
- Updates `pyproject.toml`
- Regenerates `uv.lock`
- Re-syncs your virtualenv

### Removing a dependency

```bash
uv remove some-package
# Also updates pyproject.toml and uv.lock automatically
```

### Upgrading an existing dependency to a newer version

```bash
# Upgrade one package
uv lock --upgrade-package werkzeug

# Upgrade all packages within their constraints
uv lock -U

# Or use the tox maintenance env
tox -e update-requirements
```

### Editing `pyproject.toml` manually (e.g., changing a version constraint)

If you edit `pyproject.toml` by hand:
```bash
# After editing pyproject.toml manually:
uv lock           # regenerate lock to reflect new constraints
uv sync           # reinstall in your virtualenv
```

### Verifying the lock is consistent before committing

```bash
uv sync --locked  # installs exactly what's in uv.lock; fails if lock is stale
```

### Committing the lockfile

Always commit `uv.lock` alongside `pyproject.toml` changes:
```bash
git add pyproject.toml uv.lock
git commit -m "chore: bump werkzeug to >=3.2.0"
```

---

## 5. How to Reproduce a CI Failure Locally

### Match the exact Python version

CI runs a matrix of Python 3.10 through 3.14, PyPy 3.11, on Linux/Windows/macOS.
Use tox to invoke the same environment:

```bash
# Run exactly as CI does on Python 3.10
tox -e py3.10

# Run on PyPy (requires PyPy 3.11 installed and on PATH)
tox -e pypy3.11

# Run minimum-version dependency test
tox -e tests-min

# Run with dev-branch dependencies
tox -e tests-dev
```

### Match the exact pytest flags

tox passes these flags by default (from `env_run_base`):
```
pytest -v --tb=short --basetemp={toxworkdir}/tmp/{envname}
```

To run directly (without tox) with the same flags:
```bash
uv run pytest -v --tb=short
```

### Get more information from a failing test

```bash
# Full traceback (CI uses --tb=short; go longer locally)
uv run pytest --tb=long tests/test_basic.py::test_something

# Show all print() output
uv run pytest -s tests/test_basic.py::test_something

# Stop at first failure and open pdb
uv run pytest -x --pdb

# Re-run only last-failed tests
uv run pytest --lf

# Re-run failing tests, then all tests
uv run pytest --ff
```

### Reproduce a CI typing failure

```bash
# Run both mypy and pyright as CI does
tox -e typing

# Run mypy alone with verbose output
uv run mypy --show-error-context src/flask/app.py

# Run pyright alone
uv run pyright src/flask/app.py
```

### Reproduce a CI lint failure

```bash
# Run all pre-commit hooks (same as CI style job)
tox -e style

# Run ruff only (faster for iteration)
uv run ruff check .
uv run ruff format --check .
```

### Reproduce a Windows-specific failure

If you're on Linux/macOS and a test fails only on Windows CI:
1. Check the failure for path separator issues (`/` vs `\\`).
2. Check for `os.linesep` or `\r\n` handling.
3. Use `pathlib.Path` instead of string concatenation for all paths.
4. If available, run in a Windows environment or WSL2 with Windows Python.

### Use tox to match the full frozen-constraint environment

tox with `use_frozen_constraints = true` installs exactly the versions in `uv.lock`.
If you're running tests directly with `uv run pytest`, you may have slightly different
transitive dependency versions. Use `uv sync --locked` first to ensure your active
environment matches the lockfile exactly:

```bash
uv sync --locked
uv run pytest -v
```
