# 03 — Failure Diagnosis and Fix Guide

---

## Quick-Reference Failure Table

| Symptom                                          | Cause                                              | Fix                                              |
|--------------------------------------------------|----------------------------------------------------|--------------------------------------------------|
| `ruff check` reports lint errors                 | Code violates B/E/F/I/UP/W rules                  | `uv run ruff check --fix .` then review diff     |
| `ruff format` reports formatting diff            | Code not formatted to ruff's Black-compatible style | `uv run ruff format .`                          |
| `pre-commit` fails on `uv-lock`                  | `uv.lock` out of sync with `pyproject.toml`        | `uv lock` then `git add uv.lock`                 |
| `codespell` reports misspelling                  | Typo in source or comments                         | Fix the word, or add to `ignore-words-list`      |
| `check-merge-conflict` fails                     | `<<<<<<< HEAD` marker left in a file               | Resolve the merge conflict properly              |
| `debug-statements` fails                         | `import pdb` or `breakpoint()` left in code        | Remove the debug call                            |
| `trailing-whitespace` fails                      | Trailing spaces in a file                          | pre-commit auto-fixes on re-run                  |
| `end-of-file-fixer` fails                        | File doesn't end with a newline                    | pre-commit auto-fixes on re-run                  |
| pytest: `DeprecationWarning` raised              | `filterwarnings = ["error"]` is active             | Fix the warning source or add explicit filter    |
| pytest: import error on Flask                    | Flask not installed in test env                    | `uv sync` to reinstall                           |
| mypy: `error: Function is missing a type annotation` | Missing type hint, `strict = true` is set       | Add type annotations to the function            |
| mypy: `error: Module has no attribute`           | Incorrect attribute access or missing stub         | Check attribute name; add stub or ignore override |
| pyright: type error not caught by mypy           | pyright uses different inference rules             | Review pyright output; fix or suppress with `# type: ignore` |
| CI passes, local fails (or vice versa)           | Local Python version differs from matrix target    | Test with `tox -e py3.10` to match CI            |
| CI fails on Windows only                         | Path separator, line ending, or OS API difference  | Check `os.path` vs `/`, `\r\n` handling          |
| `uv sync --locked` fails                         | Lockfile pins incompatible with your Python        | Run `uv lock` to regenerate, then re-sync        |

---

## ruff Failures

### Lint (`ruff check`)

ruff is configured with `fix = true` in `pyproject.toml`, so it auto-applies safe fixes.

**To fix locally:**
```bash
# Auto-fix everything fixable
uv run ruff check --fix .

# See what rules are triggering
uv run ruff check .

# Fix a single file
uv run ruff check --fix src/flask/app.py
```

**Common rule violations:**

| Rule Code | Rule Name           | Example Violation                          | Fix                              |
|-----------|---------------------|--------------------------------------------|----------------------------------|
| `F401`    | unused-import       | `import os` never used                     | Remove the import                |
| `I001`    | unsorted-imports    | Imports not in isort order                 | `ruff check --fix` handles this  |
| `UP006`   | non-pep585-annotation | `List[str]` instead of `list[str]`       | Use lowercase built-in types     |
| `UP007`   | non-pep604-union    | `Optional[str]` instead of `str \| None`  | Use `X \| Y` union syntax        |
| `B006`    | mutable-argument-default | `def f(x=[]):`                        | Use `None` as default instead    |
| `E501`    | line-too-long       | Line exceeds configured length limit       | Break the line                   |

**isort specifics** (`force-single-line = true`):
Each import must be on its own line — no `from x import a, b, c`. ruff will auto-fix this.

### Format (`ruff format`)

ruff format is a Black-compatible formatter. It reformats:
- Line length (88 chars default)
- String quote style (double quotes)
- Trailing commas in function signatures

```bash
# Apply formatting
uv run ruff format .

# Check without modifying (like CI does with --check flag)
uv run ruff format --check .
```

---

## mypy Failures

mypy runs with `strict = true`, which enables all strict flags. The most common failures:

### Missing return type annotation
```
error: Function is missing a return type annotation
```
Fix: Add `-> ReturnType:` to the function signature. Use `-> None` for functions that
return nothing.

### Missing parameter type annotation
```
error: Function is missing a type annotation for one or more arguments
```
Fix: Annotate every parameter. Use `Any` from `typing` only as a last resort.

### Incompatible types in assignment
```
error: Incompatible types in assignment (expression has type "X", variable has type "Y")
```
Fix: Ensure the assigned value matches the declared type. Use a union type if needed.

### Attribute access on potentially None value
```
error: Item "None" of "Optional[X]" has no attribute "y"
```
Fix: Guard with `if x is not None:` before accessing the attribute.

**Running mypy locally:**
```bash
uv run mypy
# or via tox (matches CI exactly):
tox -e typing
```

**Suppressing a false positive (use sparingly):**
```python
result = some_call()  # type: ignore[return-value]
```
Always use the specific error code in brackets, not a bare `# type: ignore`.

---

## pyright Failures

pyright uses `typeCheckingMode = "basic"` — less strict than mypy. Errors here are
usually legitimate type bugs that mypy missed due to different inference.

```bash
uv run pyright
```

Common pattern: pyright is stricter about `TypeVar` bounds and `Protocol` implementation.
If pyright catches something mypy doesn't, treat it as a real bug unless you can
demonstrate it's a false positive.

---

## pytest Failures

### Running with more debug information

```bash
# Stop at first failure with full traceback
uv run pytest -x --tb=long

# Stop at first failure, drop into pdb on error
uv run pytest -x --pdb

# Run a specific test file
uv run pytest tests/test_basic.py -v

# Run tests matching a name pattern
uv run pytest -k "test_app" -v

# Show all warnings (disable the error promotion temporarily)
uv run pytest -W default
```

### `filterwarnings = ["error"]` causing unexpected failures

Every warning becomes an error. If you add code that emits a `DeprecationWarning`:
1. Find the warning source in the traceback.
2. Fix it (update to the non-deprecated API), OR
3. Add a targeted filter in `pyproject.toml`:
   ```toml
   [tool.pytest.ini_options]
   filterwarnings = [
       "error",
       "ignore::DeprecationWarning:specific_package",
   ]
   ```

### Coverage (not enforced in CI gate, but available locally)

```bash
uv run pytest --cov=flask --cov-report=term-missing
```

Coverage config in `pyproject.toml`:
```toml
[tool.coverage.run]
branch = true
source = ["flask", "tests"]

[tool.coverage.report]
exclude_also = [
    "if t.TYPE_CHECKING",
    "raise NotImplementedError",
    ": \\.{3}",      # ellipsis (abstract body)
]
```

---

## uv.lock Drift

**Symptom:** The `uv-lock` pre-commit hook fails, or CI shows a lock file mismatch.

**Cause:** `pyproject.toml` was modified (new dependency, changed version constraint)
without regenerating `uv.lock`.

**Fix:**
```bash
# Regenerate lock file
uv lock

# Or via the maintenance tox env
tox -e update-requirements

# Then stage and commit
git add uv.lock
git commit -m "chore: update uv.lock"
```

**To add a new dependency and update the lock in one step:**
```bash
uv add some-package          # adds to pyproject.toml AND updates uv.lock
```

**To upgrade all dependencies:**
```bash
uv lock -U                   # -U = upgrade all to latest allowed versions
```

---

## Pre-commit Auto-Fix Loop

Some pre-commit hooks (ruff-check, ruff-format, codespell, trailing-whitespace,
end-of-file-fixer) automatically modify files. When this happens, the hook exits with
a non-zero code even though it fixed the problem.

**The pattern:**
1. You run `git commit`.
2. pre-commit runs and modifies files (fixes whitespace, formats code, etc.).
3. The commit is **rejected** (the hook failed because it had to change something).
4. The modified files are now in your working directory, **unstaged**.
5. You must `git add` the fixed files and commit again.

**Handling the loop correctly:**
```bash
# Step 1: Commit fails — pre-commit fixed some files
git commit -m "my change"
# FAILED: ruff-format modified app.py

# Step 2: Stage the auto-fixed files
git add src/flask/app.py    # or: git add -u (stages all modified tracked files)

# Step 3: Commit again — should pass now
git commit -m "my change"
```

**Why this design exists:** pre-commit writes fixes but doesn't stage them for you,
preserving your ability to review the changes before committing.

**Running pre-commit manually to pre-fix before committing:**
```bash
# Run all hooks on all files (same as tox -e style)
uv run pre-commit run --all-files

# Run a specific hook only
uv run pre-commit run ruff-format --all-files
uv run pre-commit run trailing-whitespace --all-files
```

---

## Local vs CI Discrepancies

These are the most common "it passes locally, fails in CI" situations:

| Scenario                              | Why it Diverges                                                  | Resolution                                         |
|---------------------------------------|------------------------------------------------------------------|----------------------------------------------------|
| Warning on a specific Python version | New deprecation in 3.11/3.12 you don't have locally             | `tox -e py3.12` to replicate                       |
| Windows path separator failure        | `os.sep` is `\\` on Windows                                     | `tox -e py3.10` won't catch this; check manually  |
| PyPy performance / behavior diff      | PyPy has slightly different runtime behavior for some C exts    | Rare; look at PyPy-specific CI logs                |
| `tests-min` failure                   | Code uses an API not available in the declared minimum version  | Pin usage to the minimum API surface               |
| `tests-dev` failure                   | Upstream Pallets dependency broke something                     | File issue upstream; add `pytest.mark.xfail` if known |
