# Coding Agent Strategy: Flask Repo — One File Per Agent

## Context

Phase 1 orientation is **complete**. All analysis outputs exist in the repo:
- `guide/` (13 files), `onboarding/` (6 files), `git-history/` (5 files)
- `tech-debt-report/` (6 files), `ci-guide/` (5 files), `dependency-report/` (5 files)
- `BACKEND-STYLE-GUIDE.md`, `FRONTEND-STYLE-GUIDE.md`, `CONTRIBUTION-WORKFLOW.md`, `ZERO-BREAKAGE-MANUAL.md`

**Problem:** Every new Claude Code or Copilot session starts cold — no awareness of phases, rules, or what's already been done. Without a persistent context file, the agent will write code that violates style rules, fails CI, or re-runs Phase 1 work.

**Solution:** One self-contained file per agent. Everything embedded. Agent reads the prompt and auto-decides which phases apply — no manual phase tracking needed.

---

## Strategy: One Self-Contained File Per Agent

| File | Agent | Location |
|------|-------|----------|
| `CLAUDE.md` | Claude Code | repo root (auto-loaded every session) |
| `.github/copilot-instructions.md` | GitHub Copilot | auto-loaded in Copilot Chat workspace |

**Key principle:** Both files contain ALL 6 phases. The agent reads the user's prompt and selects the relevant phase(s) to apply. No manual state tracking. No "which phase are we in?" — the agent infers it.

### Prompt → Phase Routing Logic (embedded in both files)

| If the prompt is about... | Apply these phases |
|---|---|
| Understanding a file/feature before changing it | Phase 2 (pre-coding understanding) |
| Writing code / implementing a feature | Phase 2 → Phase 3 → Phase 4 |
| Reviewing code I already wrote | Phase 4 gates only |
| Opening / preparing a PR | Phase 5 |
| Post-merge documentation | Phase 6 |
| Style / naming questions | Critical Code Rules section |
| "Run the full workflow" | Phase 2 → 3 → 4 → 5 in order |

---

## File 1: `CLAUDE.md` (repo root) ✅ Created

Claude Code reads this automatically. Can use `/skill` commands. Can reference linked files.

### Structure

**Section 1 — Prompt Router**
Decision logic in plain English + the routing table above. First thing Claude reads after getting a prompt.

**Section 2 — Phase 1 Status (COMPLETE — do not re-run)**
- What was completed, what outputs exist, where to find them
- "If asked about repo structure → read guide/. If asked about style → read BACKEND-STYLE-GUIDE.md."

**Section 3 — Phase 2: Pre-Coding (run BEFORE writing any code)**
Steps to run before touching a file:
1. `/developer-workflow file-explainer` on the target file
2. `/developer-workflow feature-explainer` if touching a feature
3. Check `tech-debt-report/01-hotspots.md` — is the target file a hotspot?
4. Read the relevant `guide/` section

**Section 4 — Phase 3: Writing Code**
1. `/developer-workflow test-generator` — write tests first
2. `/developer-workflow mock-generator` — if external dependencies involved
3. `/developer-workflow adr-writer` — for significant architectural decisions

**Section 5 — Phase 4: Quality Gates (ALL required before committing)**
1. `/contribution-readiness-checker` — tests, coverage, linting, secrets scan
2. `/developer-workflow code-reviewer` — structured review
3. `/developer-workflow security-auditor` — Flask-specific security
4. `/developer-workflow commit-message-writer` — Conventional Commits format

**Section 6 — Phase 5: Pre-PR**
1. `/change-impact-analyzer` — blast radius (all callers, affected tests)
2. `/developer-workflow pr-explainer` — risk assessment
3. `/review` — maintainer review simulation
4. `/security-review` — final security scan

**Section 7 — Phase 6: Post-Merge**
When to run: `api-doc-generator`, `runbook-generator`, `openapi-generator`, `env-doc-generator`

**Section 8 — Critical Code Rules (apply to EVERY file, no exceptions)**
From `BACKEND-STYLE-GUIDE.md` — condensed to the must-follow rules:
```
1. from __future__ import annotations — top of every .py file
2. Type hints: X | None (not Optional[X]) — full annotations required
3. Imports: one name per line (isort force-single-line = true)
4. Docstrings: reStructuredText — :param:, :meth:, .. versionadded::
5. NEVER emit DeprecationWarning — filterwarnings=error makes it a test failure
6. Tests: plain assert, function-scoped fixtures, pytest.mark.parametrize
7. Commit: Conventional Commits format — type(scope): subject
8. Never edit uv.lock manually — use uv add / uv remove
9. Never call app.run() in tests — use app.test_client()
10. No new # type: ignore — fix the type error instead
```

**Section 9 — Fragile Files (extra care required)**
From `tech-debt-report/01-hotspots.md`:
```
generate_guide.py        — 2,925-line untested function. NEVER touch without tests first.
src/flask/app.py         — 1,625 lines, 19 type:ignore suppressions, deprecated APIs
src/flask/sansio/app.py  — highest git churn, god class (38 methods), deprecated stubs
src/flask/cli.py         — 4 overlapping app-loading functions
```

**Section 10 — Key File Map**
```
flask/src/flask/app.py          — Flask application class
flask/src/flask/sansio/app.py   — IO-free base shared with Quart
flask/src/flask/ctx.py          — Request/App context lifecycle
flask/src/flask/blueprints.py   — Blueprint implementation
flask/tests/conftest.py         — Test fixtures and client setup
guide/                          — Full repo expert guide (13 files)
BACKEND-STYLE-GUIDE.md          — All Python/Flask style rules with real examples
ZERO-BREAKAGE-MANUAL.md         — Hands-on pre-commit/PR checklist
onboarding/04-gotchas.md        — Top 10 Flask contribution gotchas
tech-debt-report/01-hotspots.md — Files ranked by debt score
```

---

## File 2: `.github/copilot-instructions.md` ✅ Created

Copilot reads this for all Copilot Chat requests. **No `/skill` commands** (Copilot has no skills). Rules must be **fully inline** — Copilot cannot read linked files. Shorter than CLAUDE.md.

### Structure

**Section 1 — Prompt Router** (same routing table, natural language only)

**Section 2 — Phase Awareness** (brief — one paragraph per phase, no skill commands)
- Phase 2: "Before writing code, ask to understand the target file first"
- Phase 3: "Write tests alongside code, never after"
- Phase 4: "After code: run pytest, ruff, mypy before any commit"
- Phase 5: "Before PR: analyze what files your change affects"

**Section 3 — All Code Rules INLINE** (Copilot can't read linked files — everything is here)
Full rules from BACKEND-STYLE-GUIDE.md written out inline with real codebase examples:
naming conventions, import ordering, type annotations, docstrings, error handling, Flask patterns.

**Section 4 — Test Patterns INLINE**
```python
def test_name(app, client):           # function-scoped fixtures
    response = client.get('/path')
    assert response.status_code == 200 # plain assert, no unittest

@pytest.mark.parametrize("x,y", [...])  # parametrize style
```

**Section 5 — Fragile Files** (same list as CLAUDE.md)

**Section 6 — What Copilot Should NOT do**
- Don't suggest `Optional[X]` — use `X | None`
- Don't omit `from __future__ import annotations`
- Don't suggest `app.run()` in test files
- Don't suggest editing `uv.lock` directly
- Don't suggest two import names on one line

---

## Files Created

| File | Status | Path |
|------|--------|------|
| `CLAUDE.md` | ✅ Done | `CLAUDE.md` (repo root) |
| `copilot-instructions.md` | ✅ Done | `.github/copilot-instructions.md` |

---

## Verification

After creating both files:

1. **Claude Code test:** Open a new Claude Code session in the repo, type "I want to add a new helper function to flask/src/flask/helpers.py" — agent should automatically say "Let me first run file-explainer on helpers.py" (Phase 2 routing working)

2. **Copilot test:** Open `flask/src/flask/app.py` in VS Code, ask Copilot Chat "add a new method to the Flask class" — it should suggest code with `from __future__ import annotations`, proper type hints, and reStructuredText docstring style

3. **Rules test:** Ask either agent to write a new test — it should use `plain assert`, `function-scoped fixtures`, and `pytest.mark.parametrize` without being told

4. **Fragile file warning test:** Ask Claude Code to modify `generate_guide.py` — it should warn about the 2,925-line untested function before proceeding
