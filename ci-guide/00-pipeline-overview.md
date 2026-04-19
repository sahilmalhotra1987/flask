# 00 — CI/CD Pipeline Overview

## Note on Workflow Files

The full GitHub Actions workflow YAML files live on GitHub, not in this local copy of the
Flask source. You can browse them at:

  https://github.com/pallets/flask/tree/main/.github/workflows

Everything documented here is reconstructed from `pyproject.toml`, `.pre-commit-config.yaml`,
and the tox configuration — all of which are the ground truth that the remote workflows invoke.

---

## Trigger Table

| Event              | Target Branch(es) | What Runs                                      |
|--------------------|-------------------|------------------------------------------------|
| `push`             | `main`            | Lint, full test matrix, typing, docs           |
| `pull_request`     | `main`            | Lint, full test matrix, typing                 |
| `push` (tag)       | `v*`              | Full matrix + package build + PyPI publish     |
| Manual / schedule  | any               | Dependency update jobs (`gha-update`, `uv lock`)|

---

## Full Pipeline ASCII Diagram

```
Push / Pull Request
        |
        v
 +------+------+
 |  pre-commit  |   (ruff-check, ruff-format, uv-lock,
 |   / style    |    codespell, check-merge-conflict,
 |   tox env    |    debug-statements, trailing-whitespace,
 +------+-------+    end-of-file-fixer, fix-byte-order-marker)
        |
   PASS |  FAIL --> block merge, report lint errors
        |
        v
 +------+------------------------------------------+
 |              Test Matrix (parallel)              |
 |                                                  |
 |  Python 3.10  |  Python 3.11  |  Python 3.12    |
 |  Python 3.13  |  Python 3.14  |  Python 3.14t   |
 |  PyPy 3.11    |               |                  |
 |                                                  |
 |  x  Linux (ubuntu-latest)                        |
 |  x  Windows (windows-latest)                     |
 |  x  macOS   (macos-latest)                       |
 +------+-------------------------------------------+
        |
   ALL PASS |  ANY FAIL --> block merge
        |
        v
 +------+--------+
 |  Typing Jobs  |
 |  (parallel)   |
 |               |
 |  mypy         |  -- strict mode, Python 3.10 target
 |  pyright      |  -- basic mode, Python 3.10 target
 +------+---------+
        |
   PASS |  FAIL --> block merge, report type errors
        |
        v
 +------+--------+
 |  Merge to     |
 |  main allowed |
 +---------------+

Additional special tox envs (not in standard PR pipeline):
  tests-min  — pytest against minimum pinned dependency versions (Python 3.14)
  tests-dev  — pytest against git-main of all Pallets deps   (Python 3.10)
  docs       — sphinx-build with -W (warnings-as-errors)
```

---

## Jobs Summary Table

| Job / tox env  | Purpose                                         | Estimated Duration | Runs On                    |
|----------------|-------------------------------------------------|--------------------|----------------------------|
| `style`        | All pre-commit hooks on every file              | ~1 min             | ubuntu-latest (single)     |
| `py3.10`       | pytest, latest deps                             | ~2–3 min           | Linux, Windows, macOS      |
| `py3.11`       | pytest, latest deps                             | ~2–3 min           | Linux, Windows, macOS      |
| `py3.12`       | pytest, latest deps                             | ~2–3 min           | Linux, Windows, macOS      |
| `py3.13`       | pytest, latest deps                             | ~2–3 min           | Linux, Windows, macOS      |
| `py3.14`       | pytest, latest deps                             | ~2–3 min           | Linux, Windows, macOS      |
| `py3.14t`      | pytest, free-threaded Python 3.14               | ~3–4 min           | Linux                      |
| `pypy3.11`     | pytest, latest deps on PyPy                     | ~3–5 min           | Linux                      |
| `tests-min`    | pytest against minimum dependency versions      | ~3 min             | Linux                      |
| `tests-dev`    | pytest against Pallets git-main deps            | ~3 min             | Linux                      |
| `typing`       | mypy (strict) + pyright (basic)                 | ~2 min             | ubuntu-latest (single)     |
| `docs`         | sphinx-build with -W -E                         | ~2 min             | ubuntu-latest (single)     |

---

## Branch Rules: PR vs Main Behavior

### Pull Requests
- All jobs in the table above must pass (green) before merge is permitted.
- The `style` / lint job runs first; if it fails, test jobs may still run in parallel
  (depends on the workflow's `needs:` graph — typically lint + tests are parallel, typing
  waits for tests to finish).
- No publish step; no tag creation.

### Pushes to `main`
- Same jobs run as for PRs.
- If tests pass and a new version tag is pushed (`v3.x.x`), the publish workflow
  builds the wheel/sdist and uploads to PyPI using a stored `PYPI_TOKEN` secret.

### Dependency Update Jobs (maintenance, not in PR gate)
- `update-actions` — runs `gha-update` to bump GitHub Actions pins.
- `update-pre_commit` — runs `pre-commit autoupdate --freeze -j4`.
- `update-requirements` — runs `uv lock -U` to regenerate `uv.lock`.

These are triggered manually or on a schedule, not on every PR.
