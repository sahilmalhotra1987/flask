# GitHub Copilot — Flask Contribution Instructions

You are contributing to **pallets/flask** (v3.2.0.dev) — the Flask *framework source*, not an app built with Flask. Every change must pass mypy strict + pyright + ruff + pytest across Python 3.10–3.14 and PyPy 3.11 on Linux/Windows/macOS.

**Goal:** understand deeply → change correctly → ship with zero breakage.

---

## STEP 1 — Read this prompt router before doing anything else

When a prompt arrives, identify which phases apply and execute them in order.

| Prompt is about... | Apply |
|--------------------|-------|
| First time contributing / new to repo | Phase 1 → Phase 2 → Phase 3 |
| Understanding a file/feature before changing it | Phase 1 (partial) → Phase 2 only |
| Writing code / implementing a feature / fixing a bug | Phase 1 (partial) → Phase 2 → Phase 3 → Phase 4 |
| "Check my code" / "review this" | Phase 4 only |
| Opening / preparing a PR | Phase 5 |
| Post-merge documentation | Phase 6 |
| Style / naming / pattern questions | Critical Code Rules section |
| Urgent small change (skip orientation) | Minimum Viable Workflow (bottom of this file) |
| "Run the full workflow" / "do everything" | Phase 1 → 2 → 3 → 4 → 5 |

**Always apply Critical Code Rules** (Section 8) regardless of which phase is active.

**Key Principle:** Phases are sequential and mandatory. Never skip a phase to "save time" — zero-breakage requires all gates.

**CI Enforcement:** The Phase 2, 3, 4, and 5 gate checklists in `.github/pull_request_template.md` are verified by GitHub Actions on every PR. Unchecked boxes block the merge. When completing each phase, copy its gate checklist into the PR body and check every item before opening the PR.

---

## FORBIDDEN SHORTCUTS — These are never acceptable substitutes

> These shortcuts look reasonable but break the zero-breakage guarantee. They are explicitly banned.

| Shortcut | Why it's banned | Required instead |
|----------|----------------|------------------|
| Using the `Read` tool on a file instead of `/developer-workflow file-explainer` | Read gives you the code — the skill also surfaces callers, fragility signals, and extension patterns you would otherwise miss | Always run the skill first; you may Read afterward |
| Skipping `tech-debt-report/01-hotspots.md` because the file "seems fine" | You cannot know fragility without checking — this file exists precisely so you don't guess | Read it for every coding task, no exceptions |
| Writing the implementation first, then tests | Inverts the intent of Phase 3; the test-generator shapes the design | Tests stubs MUST exist before implementation code |
| Running only the new test file instead of the full suite | New tests passing does not mean existing tests still pass | Always run `python -m pytest --cov` (full suite with coverage) |
| Skipping Phase 4 skills because "it's a small change" | Size is not a quality signal; the gate exists for every change | ALL 5 Phase 4 steps required before any commit |
| Skipping the coverage baseline capture before writing code | Without a baseline you cannot prove coverage did not drop | Run `pytest --cov` before Phase 3 and record the % |
| Running `pytest` without `--cov` in Phase 4 | Tests passing ≠ coverage maintained; CI will fail if coverage drops | Always use `pytest --cov` and compare to the Phase 2 baseline |
| Opening a PR without verifying the PR body covers What/Why/How to test/Blast radius | Maintainers will close PRs that lack context | Phase 5 gate requires all four sections in the PR description |

---

## Phase 1 — Deep Orientation (REQUIRED first-time only; optional for repeat contributors)

**Run these skills BEFORE touching any code for the first time or before major refactors.**

### Phase 1 Full Workflow (for comprehensive onboarding)

Run in this exact order:

| Order | Skill | Command | What You Get | Why This Order |
|-------|-------|---------|--------------|----------------|
| 1 | `repo-explainer` | `/repo-explainer` | 13-file guide: contribution paths, conventions, how to run tests, PR flow | Fills foundational gaps — specifically *how to contribute* |
| 2 | `developer-workflow:dev-onboarder` | `/developer-workflow dev-onboarder` | First-week setup, architecture mental model, naming conventions, gotchas | Turns raw knowledge into actionable steps |
| 3 | `codebase-style-extractor` | `/codebase-style-extractor` | `BACKEND-STYLE-GUIDE.md` + `FRONTEND-STYLE-GUIDE.md` | **Seamless-merge guarantee** — generate before writing code |
| 4 | `developer-workflow:git-historian` | `/developer-workflow git-historian` | Timeline of decisions, ownership map, churn hotspots | Avoid repeating past mistakes |
| 5 | `developer-workflow:tech-debt-mapper` | `/developer-workflow tech-debt-mapper` | Debt scores, fragile hotspots, TODO/FIXME map, 90-day plan | Know what's broken so you don't make it worse |
| 6 | `developer-workflow:ci-explainer` | `/developer-workflow ci-explainer` | ASCII pipeline, job reference, failure modes | Understand CI gates before opening PR |
| 7 | `developer-workflow:dependency-auditor` | `/developer-workflow dependency-auditor` | Health score, outdated packages, CVEs, upgrade order | Flask's dep tree (Werkzeug, Jinja2) has version coupling |

**After Phase 1,** all orientation outputs will be in the repo. Subsequent changes only need Phase 2 → 5.

### Phase 1 Documentation Outputs

These files already exist and don't need skill regeneration unless outdated:

| What you need | Where to find it |
|---------------|------------------|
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

## Phase 1 — Orientation (COMPLETE — do not re-run)

All orientation work is done. Outputs are in the repo:

| What you need | Where to find it |
|---------------|------------------|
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

## Phase 2 — Per-Feature Understanding (REQUIRED before each change)

**STOP. Do not open any source file or write any code until every applicable step below is complete.**

### Run these skills BEFORE editing any file:

| Skill | When to Run | Command | What You Get |
|-------|-------------|---------|--------------|
| `developer-workflow:file-explainer` | Before editing **any** file | On the target file | Functions, params, callers, fragility signals, how to extend |
| `developer-workflow:feature-explainer` | Before touching a feature end-to-end | On the feature | Full trace: entry point → state → DB, data model, test coverage |
| `developer-workflow:schema-explainer` | Before any DB/model changes | On the schema | ER diagram, constraints, migration history |
| `developer-workflow:performance-analyzer` | If touching hot paths | On the module | Top 5 bottlenecks, N+1s, blocking I/O |

### Manual checks REQUIRED:

**STEP 1 — Pre-Coding: Understand Before Touching**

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

**ALL 5 steps are required. "Small change" is not an exemption. Do not commit after step 1 alone.**

Run in this exact order:

1. `/simplify` — Reuse of existing Flask utilities, over-engineering, quality
2. `/developer-workflow code-reviewer` — structured review: critical issues, warnings, suggestions
3. `/developer-workflow security-auditor` — Flask-specific: XSS, CSRF, injection, exposed secrets
4. `/contribution-readiness-checker` — runs the **full** pytest suite (`python -m pytest`, not just the new test file), coverage, ruff, mypy, secrets scan, no new TODO/FIXME. Running only new tests is a forbidden shortcut.
5. `/developer-workflow commit-message-writer` — Conventional Commits: `type(scope): subject`

**Do not commit until all 5 pass. No exceptions for any reason.**

After completing all 5 steps, check all Phase 4 boxes in the PR body — CI will verify them.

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
from __future__ import annotations   # required in every .py file
```

### Rule 2: Type annotations — full, X | None style, never Optional[X]

```python
# CORRECT
def has_level_handler(logger: logging.Logger) -> bool: ...
def open_resource(self, resource: str, encoding: str | None = None) -> t.IO[t.AnyStr]: ...
static_folder: str | os.PathLike[str] | None = "static"

# WRONG — never suggest these
def foo(x: Optional[str] = None): ...     # use x: str | None
def foo(x):                               # missing annotation
def foo(x: str):                          # missing return type
```

Class-level annotations:
```python
response_class: type[Response]
test_client_class: type[FlaskClient] | None = None
json_provider_class: type[JSONProvider] = DefaultJSONProvider
```

Use `TYPE_CHECKING` guard for imports that would cause circular dependencies:
```python
if t.TYPE_CHECKING:  # pragma: no cover
    from .testing import FlaskClient
```

### Rule 3: Imports — one name per line, stdlib → third-party → local

```python
from __future__ import annotations

import os                            # Group 1: stdlib, one per line
import sys
import typing as t                   # t is the standard alias for typing
import collections.abc as cabc      # cabc is the standard alias
from datetime import timedelta

import click                         # Group 2: third-party, one per line
from werkzeug.exceptions import HTTPException
from werkzeug.routing import BuildError

from . import cli                    # Group 3: local relative, one per line
from .globals import current_app
from .helpers import get_debug_flag
```

**Never suggest:**
- `from werkzeug.exceptions import HTTPException, BadRequest` (two names on one line)
- `import flask` inside source files (use relative imports)
- `from typing import Optional` (use `X | None`)
- `import typing` without aliasing as `t`

### Rule 4: Docstrings — reStructuredText format

```python
def create_logger(app: App) -> logging.Logger:
    """Get the Flask app's logger and configure it if needed.

    The logger name will be the same as
    :attr:`app.import_name <flask.Flask.name>`.

    :param app: The Flask application instance.
    :return: A configured :class:`logging.Logger`.

    .. versionadded:: 0.11
    """
```

Class docstring with `:param:` blocks:
```python
class App(Scaffold):
    """The Flask application object.

    :param import_name: The name of the application package.
    :param static_url_path: URL prefix for static files.

    .. versionchanged:: 2.0
        Description of what changed.
    """
```

Instance attribute documentation uses `#:` above the attribute:
```python
#: The class used for the Jinja environment.
#:
#: .. versionadded:: 0.11
jinja_environment = Environment
```

Short one-liners are fine for properties:
```python
@cached_property
def name(self) -> str:
    """The name of the application, derived from :attr:`import_name`."""
```

### Rule 5: NEVER emit DeprecationWarning

`filterwarnings = ["error"]` in pyproject.toml makes every warning a test failure. Do not:
- Call deprecated APIs
- Use patterns marked with `.. deprecated::` in docstrings
- Add new code that emits any warning

### Rule 6: Tests — plain assert, function-scoped fixtures, parametrize

```python
# Fixture style — function-scoped (default), session only for env setup
@pytest.fixture
def app():
    app = Flask("flask_test", root_path=os.path.dirname(__file__))
    app.config.update(TESTING=True, SECRET_KEY="test key")
    return app

@pytest.fixture
def client(app):
    return app.test_client()   # always test_client(), never app.run()

# Test functions — plain assert (never unittest.assertEqual etc.)
def test_something(app, client):
    response = client.get("/path")
    assert response.status_code == 200
    assert response.get_json() == {"key": "value"}

# Parametrize style
@pytest.mark.parametrize(
    ("username", "password", "message"),
    (
        ("", "", b"Username is required."),
        ("a", "", b"Password is required."),
    ),
)
def test_register_validate_input(client, username, password, message):
    response = client.post("/auth/register", data={"username": username, "password": password})
    assert message in response.data

# Exception testing
with pytest.raises(TypeError) as exc_info:
    app.register_error_handler(SomeException(), None)
assert "is an instance, not a class" in str(exc_info.value)

# App context in tests
def test_with_context(app):
    with app.app_context():
        result = function_that_needs_context()
        assert result == expected

# Request context in tests
def test_with_request(app):
    with app.test_request_context("/path", method="POST"):
        result = function_using_request()
```

### Rule 7: Error handling — specific exceptions, descriptive messages

```python
# Specific exception types (never bare except or except Exception)
try:
    return self.__dict__[name]
except KeyError:
    raise AttributeError(name) from None

# Custom exceptions — inherit from both domain type and Python built-in
class UnexpectedUnicodeError(AssertionError, UnicodeError):
    """Raised where better error reporting for unexpected data is needed."""

# abort() in view functions (not raise HTTPException directly)
@bp.route("/admin")
def admin():
    flask.abort(403)

# Error handler decorator
@app.errorhandler(403)
def forbidden(e):
    return "forbidden", 403
```

### Rule 8: Flask-specific patterns

**Blueprint — always named `bp`, defined at module level:**
```python
from flask import Blueprint
bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.route("/register", methods=("GET", "POST"))
def register():
    ...
```

**App factory — always `create_app()`, blueprints imported and registered inside:**
```python
def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(SECRET_KEY="dev")

    from . import auth, blog
    db.init_app(app)                    # init_app pattern
    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)
    return app
```

**`g` object — per-request storage, set in `before_app_request`:**
```python
@bp.before_app_request
def load_logged_in_user():
    user_id = session.get("user_id")
    g.user = None if user_id is None else get_db().execute(...).fetchone()
```

**`current_app` vs `app`:**
- Inside request/app context: always `current_app` (the proxy)
- In factory or tests: use direct `app` reference

**Config access:**
```python
self.config["SERVER_NAME"]             # dict-style in source
self.config.get("SERVER_NAME")         # with default
app.config.from_mapping(KEY="value")   # in factory
```

### Rule 9: Naming conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Variables, functions, parameters | `snake_case` | `url_prefix`, `get_debug_flag` |
| Classes | `PascalCase` | `BlueprintSetupState`, `ConfigAttribute` |
| Private attributes | `_single_underscore` | `self._got_first_request`, `_sentinel` |
| Module-level private | `_single_underscore` | `_cv_app`, `_sentinel` |
| Constants / config keys | `UPPER_SNAKE_CASE` | `SECRET_KEY`, `SERVER_NAME` |
| TypeVar | `T_` prefix | `T_after_request`, `T_route` |
| Test functions | `test_<what_is_tested>` | `test_method_route`, `test_error_handler_no_match` |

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

---

## Minimum Viable Workflow (urgent small changes only)

**Skip orientation, focus on the essential gates. STILL REQUIRED: Phase 2 → 4 → 5.**

```
Before change:   /codebase-style-extractor → /developer-workflow file-explainer
While coding:    /developer-workflow test-generator
After coding:    /simplify → /developer-workflow security-auditor → /contribution-readiness-checker → /developer-workflow commit-message-writer
Before PR:       /change-impact-analyzer → /developer-workflow pr-explainer → /review
```

**Do not use this workflow unless:**
- You have contributed to this repo multiple times before
- The change is truly small (single file, single concern)
- You have 30+ minutes to still run all Phase 4 gates

**When in doubt, run the full Phase 1 → 6 workflow.**

---

## Custom Skills Created for This Repo

These skills extend the standard developer-workflow with Flask-specific expertise and analysis.

| Skill | Purpose | How to Invoke |
|-------|---------|--------------|
| `codebase-style-extractor` | Extracts granular backend + frontend style guides from the codebase | `/codebase-style-extractor` |
| `contribution-readiness-checker` | Zero-breakage gate before any PR: tests, coverage, linting, secrets | `/contribution-readiness-checker` |
| `change-impact-analyzer` | Traces blast radius of changed files across the codebase | `/change-impact-analyzer` |
| `flask-internals-expert` | Flask-specific deep-dive: contexts, blueprints, testing patterns | `/flask-internals-expert` |

See `ZERO-BREAKAGE-MANUAL.md` for the hands-on checklist.
