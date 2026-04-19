# 01 — Jobs Reference

All jobs are defined as tox environments in `pyproject.toml` under `[tool.tox.*]`.
The remote GitHub Actions workflows invoke tox to keep CI and local execution identical.

---

## 1. Style / Lint Job (`tox -e style`)

**Purpose:** Run every pre-commit hook against every tracked file.

**Dependency group:** `pre-commit` (`pre-commit`, `pre-commit-uv`)

**tox config:**
```toml
[tool.tox.env.style]
description = "run all pre-commit hooks on all files"
dependency_groups = ["pre-commit"]
skip_install = true
commands = [["pre-commit", "run", "--all-files"]]
```

**Pre-commit hooks (from `.pre-commit-config.yaml`):**

| Hook ID                  | Source Repo                        | Version           | What It Does                                      |
|--------------------------|------------------------------------|-------------------|---------------------------------------------------|
| `ruff-check`             | `astral-sh/ruff-pre-commit`        | frozen v0.15.9    | Lint: bugbear, pyflakes, pycodestyle, isort, pyupgrade — auto-fix enabled |
| `ruff-format`            | `astral-sh/ruff-pre-commit`        | frozen v0.15.9    | Format: Black-compatible formatter                |
| `uv-lock`                | `astral-sh/uv-pre-commit`          | frozen 0.11.3     | Verifies `uv.lock` is up to date with `pyproject.toml` |
| `codespell`              | `codespell-project/codespell`      | frozen v2.4.2     | Spell-checks source; `--write-changes` auto-fixes |
| `check-merge-conflict`   | `pre-commit/pre-commit-hooks`      | frozen v6.0.0     | Detects unresolved merge conflict markers         |
| `debug-statements`       | `pre-commit/pre-commit-hooks`      | frozen v6.0.0     | Rejects accidental `pdb`/`breakpoint()` calls     |
| `fix-byte-order-marker`  | `pre-commit/pre-commit-hooks`      | frozen v6.0.0     | Removes UTF-8 BOM from files                      |
| `trailing-whitespace`    | `pre-commit/pre-commit-hooks`      | frozen v6.0.0     | Removes trailing whitespace                       |
| `end-of-file-fixer`      | `pre-commit/pre-commit-hooks`      | frozen v6.0.0     | Ensures every file ends with a newline            |

**All revisions are frozen SHA pins** — no floating version tags, so hook behavior is
deterministic across all machines and CI runs.

---

## 2. Test Matrix

### Matrix Dimensions

| Axis           | Values                                                     |
|----------------|------------------------------------------------------------|
| Python version | 3.10, 3.11, 3.12, 3.13, 3.14, 3.14t (free-threaded), PyPy 3.11 |
| OS             | Linux (ubuntu-latest), Windows (windows-latest), macOS (macos-latest) |

Not every combination runs on every OS — typically PyPy and 3.14t are Linux-only.

### Base tox env (`env_run_base`)

```toml
[tool.tox.env_run_base]
description = "pytest on latest dependency versions"
runner = "uv-venv-lock-runner"       # uses uv to create the venv
package = "wheel"                    # build Flask as a wheel before testing
wheel_build_env = ".pkg"             # shared build environment
constrain_package_deps = true        # pin deps to uv.lock
use_frozen_constraints = true        # enforce exact lockfile pins
dependency_groups = ["tests"]        # installs: asgiref, greenlet, pytest, python-dotenv
env_tmp_dir = "{toxworkdir}/tmp/{envname}"
commands = [["pytest", "-v", "--tb=short", "--basetemp={env_tmp_dir}", ...]]
```

### Step-by-Step Breakdown of a Test Job

1. **uv creates a virtualenv** for the specific Python version.
2. **Flask is built as a wheel** using flit_core (shared `.pkg` env — built once, reused).
3. **Test dependencies installed** from the `tests` dependency group:
   - `asgiref` (async support)
   - `greenlet` (gevent compatibility)
   - `pytest`
   - `python-dotenv`
4. **pytest runs** with:
   - `-v` (verbose output)
   - `--tb=short` (short tracebacks — CI-friendly)
   - `--basetemp={env_tmp_dir}` (temp files isolated per env)
   - `testpaths = ["tests"]` from `[tool.pytest.ini_options]`
   - `filterwarnings = ["error"]` — **all warnings are promoted to errors**
5. **Exit code** propagates: non-zero fails the job.

### Special Test Envs

#### `tests-min` — Minimum dependency versions
```
base_python = ["3.14"]
```
Explicitly pins every Flask dependency to its declared minimum:
- blinker==1.9.0, click==8.1.3, itsdangerous==2.2.0
- jinja2==3.1.2, markupsafe==2.1.1, werkzeug==3.1.0

Purpose: Verify Flask does not accidentally require features beyond its stated minimums.

#### `tests-dev` — Development dependency versions
```
base_python = ["3.10"]
```
Installs the `main` branch of every Pallets dependency from GitHub tarballs.

Purpose: Early detection of breaking changes in upcoming dependency releases.

---

## 3. Typing Job (`tox -e typing`)

**Purpose:** Static type checking with both mypy and pyright.

**Dependency group:** `typing`
  - `asgiref`, `cryptography`, `mypy`, `pyright`, `pytest`, `python-dotenv`
  - `types-contextvars`, `types-dataclasses` (stub packages)

**Commands (run sequentially):**
```
mypy
pyright
```

### mypy Configuration

```toml
[tool.mypy]
python_version = "3.10"
files = ["src", "tests/type_check"]
show_error_codes = true
pretty = true
strict = true                     # enables all strict flags
```

Overrides (ignore missing stubs for third-party packages):
```toml
[[tool.mypy.overrides]]
module = ["asgiref.*", "dotenv.*", "cryptography.*", "importlib_metadata"]
ignore_missing_imports = true
```

### pyright Configuration

```toml
[tool.pyright]
pythonVersion = "3.10"
include = ["src", "tests/type_check"]
typeCheckingMode = "basic"        # less strict than mypy's --strict
```

**Both checkers target `src/` and `tests/type_check/`.** Regular test files in `tests/`
are not type-checked.

---

## 4. Docs Job (`tox -e docs`)

```toml
[tool.tox.env.docs]
commands = [["sphinx-build", "-E", "-W", "-b", "dirhtml", "docs", "docs/_build/dirhtml"]]
```

- `-E` — rebuild from scratch (no cached environment)
- `-W` — warnings as errors
- `-b dirhtml` — generates a directory-based HTML site

This job is not part of the PR merge gate in most Pallets projects, but runs on push to
main to catch doc regressions.

---

## 5. Maintenance / Update Jobs

| tox env            | Command                                           | Purpose                              |
|--------------------|---------------------------------------------------|--------------------------------------|
| `update-actions`   | `gha-update`                                      | Bump GitHub Actions to latest SHA pins |
| `update-pre_commit`| `pre-commit autoupdate --freeze -j4`              | Bump pre-commit hooks to latest SHA pins |
| `update-requirements` | `uv lock -U`                                   | Regenerate `uv.lock` with latest versions |

These are run manually or on a maintenance schedule, never on PR commits.
