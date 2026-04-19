# Claude Code — Flask Contribution Workflow

You are contributing to **pallets/flask** (v3.2.0.dev). This is the Flask *framework source*, not an app built with Flask. Every change must pass mypy strict + pyright + ruff + pytest across Python 3.10–3.14 and PyPy 3.11 on Linux/Windows/macOS.

---

## STEP 1 — Read this prompt router before doing anything else

When a prompt arrives, identify which phases apply and execute them in order.

| Prompt is about... | Apply |
|--------------------|-------|
| Understanding a file/feature before changing it | Phase 2 only |
| Writing code / implementing a feature / fixing a bug | Phase 2 → Phase 3 → Phase 4 |
| "Check my code" / "review this" | Phase 4 only |
| Opening / preparing a PR | Phase 5 |
| Post-merge documentation | Phase 6 |
| Style / naming / pattern questions | Critical Code Rules section |
| "Run the full workflow" / "do everything" | Phase 2 → 3 → 4 → 5 |

**Always apply Critical Code Rules** (Section 8) regardless of which phase is active.

---

## FORBIDDEN SHORTCUTS — These are never acceptable substitutes

> These shortcuts look reasonable but break the zero-breakage guarantee. They are explicitly banned.

| Shortcut | Why it's banned | Required instead |
|----------|----------------|-----------------|
| Using the `Read` tool on a file instead of `/developer-workflow file-explainer` | Read gives you the code — the skill also surfaces callers, fragility signals, and extension patterns you would otherwise miss | Always run the skill first; you may Read afterward |
| Skipping `tech-debt-report/01-hotspots.md` because the file "seems fine" | You cannot know fragility without checking — this file exists precisely so you don't guess | Read it for every coding task, no exceptions |
| Writing the implementation first, then tests | Inverts the intent of Phase 3; the test-generator shapes the design | Tests stubs MUST exist before implementation code |
| Running only the new test file instead of the full suite | New tests passing does not mean existing tests still pass | Always run `python -m pytest --cov` (full suite with coverage) |
| Skipping Phase 4 skills because "it's a small change" | Size is not a quality signal; the gate exists for every change | ALL 4 Phase 4 steps required before any commit |
| Skipping the coverage baseline capture before writing code | Without a baseline you cannot prove coverage did not drop | Run `pytest --cov` before Phase 3 and record the % |
| Running `pytest` without `--cov` in Phase 4 | Tests passing ≠ coverage maintained; CI will fail if coverage drops | Always use `pytest --cov` and compare to the Phase 2 baseline |
| Opening a PR without verifying the PR body covers What/Why/How to test/Blast radius | Maintainers will close PRs that lack context | Phase 5 gate requires all four sections in the PR description |

---

## Phase 1 — Orientation (COMPLETE — do not re-run)

All orientation work is done. Outputs are in the repo:

| What you need | Where to find it |
|---------------|-----------------|
| Repo structure, concepts | `guide/` (13 files) |
| Setup commands, first task walkthrough | `onboarding/` (6 files) |
| Git history, ownership, churn hotspots | `git-history/` (5 files) |
| Fragile files ranked by debt score | `tech-debt-report/01-hotspots.md` |
| CI pipeline, what runs, how to fix failures | `ci-guide/` (5 files) |
| Dependency health, CVE status | `dependency-report/` (5 files) |
| All Python/Flask style rules with examples | `BACKEND-STYLE-GUIDE.md` |
| Jinja2/CSS/JS style rules | `FRONTEND-STYLE-GUIDE.md` |
| Hands-on pre-commit + PR checklist | `ZERO-BREAKAGE-MANUAL.md` |

---

## Phase 2 — Pre-Coding: Understand Before Touching

**STOP. Do not open any source file or write any code until every applicable step below is complete.**

1. **REQUIRED — no substitute:** Run `/developer-workflow file-explainer` on the target file. Do NOT use the `Read` tool as a replacement — the skill surfaces callers, fragility signals, and extension patterns that direct reading misses. You may Read the file afterward to verify, not instead.
2. If touching a feature end-to-end: run `/developer-workflow feature-explainer`
3. **REQUIRED — no exceptions:** Read `tech-debt-report/01-hotspots.md` and confirm whether the target file appears. Do not assume it is safe — check every time.
4. Read the relevant `guide/` section:
   - Core internals → `guide/02-core-architecture.md`
   - System mechanics → `guide/03-system-mechanics.md`
   - Key mechanisms → `guide/06-key-mechanisms.md`
5. Run `/flask-internals-expert` if the code touches `current_app`, `g`, `request`, `session`, or blueprints in any way — including read-only usage via proxies.
6. **REQUIRED — capture coverage baseline:** Run `python -m pytest --cov=flask --cov-report=term -q` and record the total coverage %. You MUST have this number before writing any code — it is the comparison target in Phase 4.
7. **REQUIRED — verify uv.lock is clean:** Run `git diff uv.lock` — output must be empty. If it is not, investigate before proceeding. Never hand-edit `uv.lock`.

**Phase 2 → Phase 3 gate. Confirm ALL before proceeding:**
- [ ] `/developer-workflow file-explainer` was run (not substituted with Read)
- [ ] `tech-debt-report/01-hotspots.md` was checked
- [ ] Relevant `guide/` section was read
- [ ] `/flask-internals-expert` run if context/blueprint touched
- [ ] Coverage baseline % captured from `pytest --cov` output
- [ ] `uv.lock` confirmed unmodified

**Do not proceed to Phase 3 until every checked box above is ticked.**

---

## Phase 3 — Writing Code

> ### ⚠️ MANDATORY BEFORE WRITING ANY CODE — READ THE STYLE GUIDES
>
> Do not write a single line of implementation until you have opened and read the relevant style guide sections:
>
> | What you are changing | Style guide to read first |
> |----------------------|--------------------------|
> | Any `.py` file | `BACKEND-STYLE-GUIDE.md` — imports, type annotations, docstrings, naming, test patterns, error handling, Flask-specific patterns |
> | Any `.html` / `.jinja2` / `.css` / `.js` file | `FRONTEND-STYLE-GUIDE.md` — Jinja2 blocks, variable naming, CSS conventions, JS patterns |
>
> These are not optional references. Every naming decision, import, type annotation, docstring, and test you write must conform to these guides. Code that violates them will be rejected at Phase 4. Reading them takes 5 minutes. Fixing violations after the fact takes much longer.

1. **STOP — tests before implementation, no exceptions:** Run `/developer-workflow test-generator`. Test stubs for the new function/branch MUST exist in the test file before you write a single line of implementation. Writing tests after the fact is banned (see FORBIDDEN SHORTCUTS).
2. Run `/developer-workflow mock-generator` if the code has external dependencies to isolate
3. Run `/developer-workflow adr-writer` if making a significant architectural decision
4. Write code following **all rules in Section 8** — no exceptions
5. Keep changes small and focused. **One PR = one logical change.** If you find yourself modifying unrelated files, stop and split.

**Flask-specific rules while coding (from ZERO-BREAKAGE-MANUAL.md):**
- Never use `app.run()` in tests — always `app.test_client()`
- If touching Flask internals: verify request context is always pushed/popped correctly
- If adding a route: register it in the correct Blueprint, not directly on `app`
- If you must add a dependency: `uv add <package>` — never edit `uv.lock` manually
- Never access `request`, `g`, `current_app`, or `session` outside a pushed context

**The rule for every file you create or modify:**
- Add `from __future__ import annotations` if not present
- Add/update type annotations
- Add/update docstring in reStructuredText format
- Ensure tests exist for every new function and branch

**Phase 3 → Phase 4 gate. Confirm ALL before proceeding:**
- [ ] `/developer-workflow test-generator` was run and test stubs existed before implementation
- [ ] All Section 8 rules applied to every modified file
- [ ] `from __future__ import annotations` present in every touched `.py` file
- [ ] Type annotations added/updated
- [ ] reStructuredText docstring with `.. versionadded::` or `.. versionchanged::` tag added
- [ ] `BACKEND-STYLE-GUIDE.md` rules followed for all naming/import decisions
- [ ] Change is scoped to one logical concern (no unrelated file edits bundled in)
- [ ] No `app.run()` used in any test — `test_client()` only

**Do not proceed to Phase 4 until every checked box above is ticked.**

---

## Phase 4 — Quality Gates (ALL required before committing)

**ALL 4 steps are required. "Small change" is not an exemption. Do not commit after step 1 alone.**

Run in this exact order:

1. `/contribution-readiness-checker` — runs the **full** pytest suite (`python -m pytest`, not just the new test file), coverage, ruff, mypy, secrets scan, no new TODO/FIXME. Running only new tests is a forbidden shortcut.
2. `/developer-workflow code-reviewer` — structured review: critical issues, warnings, suggestions
3. `/developer-workflow security-auditor` — Flask-specific: XSS, CSRF, injection, exposed secrets
4. `/developer-workflow commit-message-writer` — Conventional Commits: `type(scope): subject`

**Do not commit until all 4 pass. No exceptions for any reason.**

---

## Phase 5 — Pre-PR

Run in this exact order:

1. `/change-impact-analyzer` — blast radius: all callers, downstream imports, affected test files, score LOW/MEDIUM/HIGH
2. `/developer-workflow pr-explainer` — risk assessment, test coverage gaps, review checklist
3. `/review` — simulates a full maintainer review pass
4. `/security-review` — final security scan of pending diff
5. `/developer-workflow changelog-writer` if this is a notable change or release

**REQUIRED — Generate Phase Completion Report before opening the PR.**

Produce a table that records what was done and what was intentionally skipped in each phase. Include it in the PR body under the "Phase Completion Report" section. Use this format:

| Phase | Step | Status | Notes |
|-------|------|--------|-------|
| 2 | file-explainer on `X.py` | ✅ Completed | *what it surfaced* |
| 2 | hotspots.md checked | ✅ Completed | *on list / not on list* |
| 2 | flask-internals-expert | ⏭️ Skipped | *reason — e.g. no context/blueprint touch* |
| 2 | Coverage baseline | ✅ Completed | *e.g. 94.52%* |
| 3 | test-generator | ✅ Completed | *N stubs added to test_X.py* |
| 3 | BACKEND-STYLE-GUIDE read | ✅ Completed | |
| 3 | FRONTEND-STYLE-GUIDE read | ⏭️ Skipped | *no Jinja2/CSS/JS changes* |
| 4 | /simplify | ✅ Completed | *findings* |
| 4 | /contribution-readiness-checker | ✅ Completed | *coverage after: X%* |
| 5 | /change-impact-analyzer | ✅ Completed | *blast radius score* |

Skipped steps must have a reason. "N/A" is not a reason — explain why the step did not apply.

---

## Phase 6 — Post-Merge

Run only as needed after merging:

| Added/changed | Run |
|---------------|-----|
| New routes | `/developer-workflow api-doc-generator` + `/developer-workflow openapi-generator` |
| New env vars | `/developer-workflow env-doc-generator` |
| New service/feature | `/developer-workflow runbook-generator` |

---

## Section 8 — Critical Code Rules (apply to EVERY file, always)

These rules are non-negotiable. Every file you create or modify must follow them.

### Rule 1: `from __future__ import annotations` — top of every .py file

```python
from __future__ import annotations   # ← always first, even in test files
```

### Rule 2: Type annotations — full, X | None style, never Optional[X]

```python
# CORRECT
def open_resource(
    self, resource: str, mode: str = "rb", encoding: str | None = None
) -> t.IO[t.AnyStr]:

# WRONG — never write this
def open_resource(self, resource: str, mode: str = "rb", encoding: Optional[str] = None):
```

Class-level annotations required:
```python
response_class: type[Response]
test_client_class: type[FlaskClient] | None = None
```

Use `if t.TYPE_CHECKING:  # pragma: no cover` to avoid circular imports:
```python
if t.TYPE_CHECKING:  # pragma: no cover
    from .testing import FlaskClient
```

### Rule 3: Imports — one name per line, stdlib → third-party → local

```python
from __future__ import annotations

import os                          # stdlib — one per line
import sys
import typing as t                 # stdlib alias (t is the standard alias)
import collections.abc as cabc    # stdlib alias (cabc is the standard alias)
from datetime import timedelta

import click                       # third-party — one per line
from werkzeug.exceptions import HTTPException
from werkzeug.routing import BuildError

from . import cli                  # local — one per line
from .globals import current_app
from .helpers import get_debug_flag
```

**Never:** `from werkzeug.exceptions import HTTPException, BadRequest` (two on one line)
**Never:** `import flask` inside source files (use relative imports)

### Rule 4: Docstrings — reStructuredText format

```python
def create_logger(app: App) -> logging.Logger:
    """Get the Flask app's logger and configure it if needed.

    The logger name will be the same as
    :attr:`app.import_name <flask.Flask.name>`.

    When :attr:`~flask.Flask.debug` is enabled, set the logger level to
    :data:`logging.DEBUG` if it is not set.

    :param app: The Flask application instance.

    .. versionadded:: 0.11
    """
```

Instance attribute docs use `#:` above the attribute:
```python
#: The class of the object assigned to :attr:`aborter`.
#:
#: .. versionadded:: 2.2
aborter_class = Aborter
```

### Rule 5: NEVER emit DeprecationWarning

`pyproject.toml` sets `filterwarnings = ["error"]` — every warning becomes a test failure.
- Do not call deprecated APIs without a plan to remove them
- Do not add new deprecated code paths without a `.. deprecated::` docstring AND a removal plan

### Rule 6: Tests — plain assert, function-scoped fixtures, parametrize

```python
# CORRECT test pattern
@pytest.fixture
def app():
    app = Flask("flask_test", root_path=os.path.dirname(__file__))
    app.config.update(TESTING=True, SECRET_KEY="test key")
    return app

@pytest.fixture
def client(app):
    return app.test_client()   # ← always test_client(), never app.run()

def test_something(app, client):
    response = client.get("/path")
    assert response.status_code == 200   # ← plain assert, no unittest

@pytest.mark.parametrize("input,expected", [
    ("valid", 200),
    ("invalid", 400),
])
def test_endpoint(client, input, expected):
    assert client.get(f"/{input}").status_code == expected
```

### Rule 7: Error handling — specific exceptions, descriptive messages

```python
# Specific exception types (never bare except:)
try:
    return self.__dict__[name]
except KeyError:
    raise AttributeError(name) from None

# Custom exceptions inherit from both domain and built-in
class UnexpectedUnicodeError(AssertionError, UnicodeError):
    """Raised where better error reporting for unexpected data is needed."""

# abort() in view functions
@bp.route("/admin")
def admin():
    flask.abort(403)

# @errorhandler decorator
@app.errorhandler(403)
def forbidden(e):
    return "forbidden", 403
```

### Rule 8: No new `# type: ignore` suppressions

There are already 89 in this codebase. Do not add more. If mypy/pyright flags something, fix the actual type issue. If you must suppress, use a narrow code: `# type: ignore[return-value]`

### Rule 9: Commit format — Conventional Commits

```
feat(blueprints): add url_prefix validation on registration
fix(ctx): handle missing teardown callback gracefully
docs(app): clarify create_app factory pattern
test(logging): add parametrized level tests
refactor(cli): extract app-loading into shared helper
```

### Rule 10: uv.lock — never edit manually

```bash
uv add package       # add a dependency — updates uv.lock automatically
uv remove package    # remove a dependency
uv sync --locked     # install from lockfile exactly
```

---

## Section 9 — Fragile Files (read before touching)

These are the highest-debt files in the codebase. Extra care required.

| File | Why fragile | Rule before touching |
|------|-------------|---------------------|
| `generate_guide.py` | **One 2,925-line untested function** | MUST write tests first — no exceptions |
| `flask/src/flask/app.py` | 1,625 lines, 19 `type:ignore`, deprecated APIs still active | Run `/developer-workflow file-explainer` first |
| `flask/src/flask/sansio/app.py` | Highest git churn, 38-method god class, deprecated stubs checked on every request | Read `guide/02-core-architecture.md` first |
| `flask/src/flask/cli.py` | 4 overlapping app-loading functions, nesting depth 5 | Map all callers before changing |
| `flask/src/flask/sansio/scaffold.py` | 30-method base class with 5 mixed responsibilities | Check what inherits from it first |

If the file you're about to touch is on this list → run `/change-impact-analyzer` BEFORE writing code (not just before the PR).

---

## Section 10 — Key File Map

```
flask/src/flask/app.py              Flask application class (Flask + Flask.wsgi_app)
flask/src/flask/sansio/app.py       IO-free base class (shared with Quart)
flask/src/flask/ctx.py              AppContext + RequestContext lifecycle
flask/src/flask/blueprints.py       Blueprint + BlueprintSetupState
flask/src/flask/globals.py          request, g, current_app, session proxies
flask/src/flask/helpers.py          url_for, send_file, flash, get_flashed_messages
flask/src/flask/cli.py              flask run + flask shell CLI commands
flask/src/flask/config.py           Config dict + ConfigAttribute descriptor
flask/src/flask/testing.py          FlaskClient + FlaskCliRunner
flask/tests/conftest.py             Shared test fixtures (app, client, app_ctx)

guide/02-core-architecture.md       Core request flow + context architecture
guide/04-hands-on-guide.md          How to make and test a change end-to-end
BACKEND-STYLE-GUIDE.md              All Python/Flask style rules with real code examples
ZERO-BREAKAGE-MANUAL.md             Pre-commit + PR checklist
onboarding/04-gotchas.md            Top 10 Flask contribution gotchas
tech-debt-report/01-hotspots.md     Files ranked by debt score (fragility map)
ci-guide/03-failure-guide.md        CI failure symptoms → causes → fixes
```
