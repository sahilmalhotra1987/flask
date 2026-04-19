# Your First Task: End-to-End Walkthrough

This guide walks you through making a real, safe change — from finding a task to getting it merged.

---

## Step 1: Find a Task

Good first tasks for newcomers:
- Documentation typo fixes in `docs/*.rst` or `src/flask/*.py` docstrings
- Adding a missing test case to an existing test file in `tests/`
- Fixing a labeled GitHub issue tagged `good first issue` or `docs`

Go to: https://github.com/pallets/flask/issues?q=is%3Aopen+label%3A%22good+first+issue%22

**Rule:** Before writing any code, open (or find) a GitHub issue describing the problem. PRs without a linked issue may be closed without review (except for typo/doc fixes).

---

## Step 2: Find the Right File

Use this map to locate where to make your change:

| Change type | File(s) to edit |
|-------------|-----------------|
| Route handling / request dispatch | `src/flask/app.py` |
| Context (request, g, session proxies) | `src/flask/ctx.py`, `src/flask/globals.py` |
| Blueprint behavior | `src/flask/blueprints.py`, `src/flask/sansio/blueprints.py` |
| CLI commands (`flask run`, `flask shell`) | `src/flask/cli.py` |
| Template rendering | `src/flask/templating.py` |
| Session handling | `src/flask/sessions.py` |
| JSON support | `src/flask/json/` |
| Public API surface (what `from flask import X` exposes) | `src/flask/__init__.py` |
| Docs | `docs/*.rst` |
| Tests | `tests/test_<area>.py` |

---

## Step 3: Test the Baseline First

Before changing anything, confirm tests pass on the unmodified code:

```bash
cd flask
uv run pytest --tb=short
```

Note the coverage percentage. You will need to maintain or improve it.

---

## Step 4: Make Your Change

Example: add a missing assertion to a test in `tests/test_basic.py`.

```bash
# Open the file and make your edit
# (use your editor of choice)
```

After editing, run just that test file to get fast feedback:

```bash
uv run pytest tests/test_basic.py -v
```

Then run the full suite to confirm nothing else broke:

```bash
uv run pytest --tb=short
```

---

## Step 5: Create a Branch

Branch naming convention: `<type>/<short-description>`

```bash
# Examples of correct branch names:
git checkout -b fix/session-cookie-samesite
git checkout -b docs/update-quickstart-example
git checkout -b feat/add-stream-with-context

# Never commit directly to main or stable
```

---

## Step 6: Commit Your Change

Flask uses Conventional Commits format: `type(scope): short description`

```bash
git add src/flask/sessions.py tests/test_basic.py
git commit -m "fix(sessions): set SameSite=Lax by default for new sessions"
```

Common types: `fix`, `feat`, `docs`, `test`, `refactor`, `chore`

The commit body (optional but encouraged) should explain **why**, not what:

```
fix(sessions): set SameSite=Lax by default for new sessions

Browsers block cookies without SameSite in cross-site contexts.
Lax is a safer default without breaking normal same-site flows.

fixes #1234
```

---

## Step 7: Run Pre-commit Quality Checks

```bash
# Run ruff linter + formatter
uv run ruff check src/ tests/
uv run ruff format src/ tests/

# Run type checkers
uv run mypy
uv run pyright

# Run all pre-commit hooks at once (if installed)
uv run pre-commit run --all-files
```

Fix all reported issues before opening the PR.

---

## Step 8: Open the Pull Request

```bash
git push origin fix/session-cookie-samesite
```

Then open a PR on GitHub at https://github.com/pallets/flask/compare

**PR description must include:**
- What changed (1-2 sentences)
- Why it changed (link to the issue: `fixes #1234`)
- How to test it manually
- A `CHANGES.rst` entry summarizing the change

**CHANGES.rst entry format** (add to the top of the Unreleased section):

```rst
- Describe what changed, linking to the relevant issue. :issue:`1234`
```

---

## Step 9: Code Review Process

- A Pallets maintainer will review the PR
- Expect requests for changes — iterate on the same branch
- CI must pass: pytest across Python 3.10-3.14, mypy, pyright, ruff
- Once approved, a maintainer merges (contributors do not self-merge)
- Response time varies; ping the Discord (#pallets channel) if no response after 2 weeks
