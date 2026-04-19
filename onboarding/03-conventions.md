# Conventions

Everything you need to know about how code, commits, branches, and PRs are structured in this repo.

---

## File and Folder Naming

| Pattern | Example | Rule |
|---------|---------|------|
| Source modules | `src/flask/sessions.py` | snake_case, singular noun |
| Test files | `tests/test_sessions.py` | always prefixed with `test_` |
| Sansio base classes | `src/flask/sansio/app.py` | mirrors the main module name |
| Example apps | `examples/tutorial/` | lowercase, hyphen-separated dir name |
| Docs | `docs/sessions.rst` | matches module name, `.rst` extension |
| Type stubs | `src/flask/py.typed` | PEP 561 marker, no content |

The source layout follows PEP 517 `src/` convention: all importable code lives under `src/flask/`. Nothing in the repo root is importable.

---

## Commit Message Format

This repo follows **Conventional Commits**: `type(scope): subject`

Real examples from `git log`:

```
fix typo
all teardown callbacks are called despite errors (#5928)
remove unicode host test (#5962)
add zizmor to scan workflows (#5945)
document that headers must be set before streaming
update dev dependencies
reduce venv size
```

**Format rules:**
- Subject line: imperative mood, lowercase, no trailing period
- 72 characters max on the subject line
- Body: explain *why*, not *what* — the diff shows what
- Footer: `fixes #<issue>` to auto-close issues on merge

Types in use:
- `fix` — bug fix
- `feat` — new feature
- `docs` — documentation only
- `test` — adding or fixing tests
- `refactor` — code change that neither fixes a bug nor adds a feature
- `chore` — dependency updates, CI, tooling

---

## Branch Naming

```
fix/<short-description>       # bug fix
feat/<short-description>      # new feature
docs/<short-description>      # documentation change
test/<short-description>      # test additions/fixes
refactor/<short-description>  # internal refactor
```

Examples:
```
fix/teardown-error-propagation
docs/update-blueprint-quickstart
feat/add-samesite-cookie-default
```

Never use: `my-branch`, `patch-1`, `update`, `changes`

---

## Code Style

The linter and formatter is **ruff**. It enforces:

| Rule set | What it checks |
|----------|---------------|
| `B` (flake8-bugbear) | Common Python bugs and design issues |
| `E` / `W` (pycodestyle) | PEP 8 whitespace and style |
| `F` (pyflakes) | Undefined names, unused imports |
| `I` (isort) | Import ordering (one import per line, stdlib before third-party) |
| `UP` (pyupgrade) | Modern Python syntax (use `list[str]` not `List[str]`) |

Run style checks:

```bash
# Check for issues (ruff also auto-fixes many of them)
uv run ruff check src/ tests/

# Format code
uv run ruff format src/ tests/

# Run both via pre-commit (runs on staged files only)
uv run pre-commit run ruff-check
uv run pre-commit run ruff-format
```

**Import style** (enforced by isort via ruff):
```python
# One import per line
from flask import Flask
from flask import request

# NOT this:
from flask import Flask, request
```

**Type annotations:** All public functions must have full type annotations. Run `uv run mypy` and `uv run pyright` before committing.

**No `app.run()`** in source code. Use `flask run` CLI or `app.test_client()` in tests.

---

## PR Process

1. Open a GitHub issue first (except typos/docs)
2. Branch off `main`
3. One logical change per PR — no bundling unrelated fixes
4. PR description: what + why + `fixes #issue` + CHANGES.rst entry
5. CI must pass (tests on py3.10-3.14, mypy, pyright, ruff)
6. Maintainer reviews and merges — contributors do not self-merge
7. After merge, delete your branch

---

## CHANGES.rst Format

Every user-visible change gets an entry. Add to the top of the `Unreleased` section:

```rst
-   Fix session cookie not setting ``SameSite`` attribute correctly.
    :issue:`1234`
```

Internal refactors and test-only changes do not need a CHANGES entry.
