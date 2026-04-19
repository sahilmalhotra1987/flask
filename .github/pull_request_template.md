## PR: [Brief description of changes]

### What
Describe what changed and why.

### Why
Explain the business or technical reason for this change.

### How to Test
Step-by-step instructions to verify the change works correctly.

### Blast Radius
Assess impact scope (LOW/MEDIUM/HIGH) and list potentially affected areas.

---

## Phase 2 Gate — Pre-Coding Checklist
**Complete before writing any code. All items required.**

- [ ] `/developer-workflow file-explainer` run on target file(s) — not substituted with a direct read
- [ ] `tech-debt-report/01-hotspots.md` checked — target file hotspot status confirmed
- [ ] Relevant `guide/` section read (architecture/mechanics/key-mechanisms as applicable)
- [ ] `/flask-internals-expert` run — **required if change touches `current_app`, `g`, `request`, `session`, or blueprints**
- [ ] Coverage baseline captured: `python -m pytest --cov=flask --cov-report=term -q`
- [ ] `uv.lock` confirmed unmodified: `git diff uv.lock` output was empty

**Coverage Baseline %:** <!-- paste exact % here, e.g. 94.52% — CI will verify this is present -->

---

## Phase 3 Gate — Code Quality Checklist
**Confirm before moving to Phase 4. All items required.**

- [ ] `/developer-workflow test-generator` run — test stubs existed **before** any implementation code was written
- [ ] `from __future__ import annotations` present at the top of every modified `.py` file
- [ ] Type annotations added/updated — `X | None` style only, never `Optional[X]`
- [ ] reStructuredText docstring added with `.. versionadded::` or `.. versionchanged::` tag
- [ ] `BACKEND-STYLE-GUIDE.md` followed — imports one per line, stdlib → third-party → local
- [ ] Change is scoped to one logical concern — no unrelated files bundled
- [ ] No `app.run()` in any test — `app.test_client()` only

---

## Phase 4 Gate — Quality Gates Checklist
**All 5 steps required before committing. No exceptions.**

- [ ] `/simplify` — existing utilities reused, no over-engineering
- [ ] `/developer-workflow code-reviewer` — no critical issues remain
- [ ] `/developer-workflow security-auditor` — no XSS, CSRF, injection, or exposed secrets
- [ ] `/contribution-readiness-checker` — full `pytest --cov` suite passed, coverage maintained, ruff clean
- [ ] `/developer-workflow commit-message-writer` — commit follows `type(scope): subject` format

**Commit message:**
```
[paste your commit message here]
```

---

## Phase 5 Completion Checklist
**⚠️ REQUIRED — Copy the output from Phase 5 analysis skills below before opening this PR.**

### ✅ Step 1: Change Impact Analysis
Run: `/change-impact-analyzer`
- [ ] Executed — change-impact-analyzer results below:

```
[Paste /change-impact-analyzer output here]
```

### ✅ Step 2: PR Explainer
Run: `/developer-workflow pr-explainer`
- [ ] Executed — Risk assessment and coverage gaps reviewed

### ✅ Step 3: Code Review Simulation
Run: `/review`
- [ ] Executed — Full maintainer review pass completed

### ✅ Step 4: Security Review
Run: `/security-review`
- [ ] Executed — Security scan completed

### ✅ Step 5: Commit Message
Run: `/developer-workflow commit-message-writer`
- [ ] Commit follows Conventional Commits format: `type(scope): subject`

---

---

## Phase Completion Report
**Required — replace the template rows below with your actual results. CI will reject placeholder text.**

| Phase | Step | Status | Notes |
|-------|------|--------|-------|
| 2 | file-explainer on `[filename]` | ✅ / ⏭️ Skipped | |
| 2 | hotspots.md checked | ✅ / ⏭️ Skipped | |
| 2 | flask-internals-expert | ✅ / ⏭️ Skipped | |
| 2 | Coverage baseline | ✅ / ⏭️ Skipped | |
| 2 | uv.lock check | ✅ / ⏭️ Skipped | |
| 3 | test-generator (stubs before code) | ✅ / ⏭️ Skipped | |
| 3 | BACKEND-STYLE-GUIDE.md read | ✅ / ⏭️ Skipped | |
| 3 | FRONTEND-STYLE-GUIDE.md read | ✅ / ⏭️ Skipped | |
| 4 | /simplify | ✅ / ⏭️ Skipped | |
| 4 | /developer-workflow code-reviewer | ✅ / ⏭️ Skipped | |
| 4 | /developer-workflow security-auditor | ✅ / ⏭️ Skipped | |
| 4 | /contribution-readiness-checker | ✅ / ⏭️ Skipped | |
| 5 | /change-impact-analyzer | ✅ / ⏭️ Skipped | |
| 5 | /review | ✅ / ⏭️ Skipped | |
| 5 | /security-review | ✅ / ⏭️ Skipped | |

<!-- Skipped steps require a reason in the Notes column. "N/A" is not accepted. -->

---

## Contributor Reminder
See `CLAUDE.md` (Claude Code) or `.github/copilot-instructions.md` (Copilot Agent) for the full workflow.
CI enforces all phase checklists — unchecked boxes and missing/incomplete reports will block this PR.
