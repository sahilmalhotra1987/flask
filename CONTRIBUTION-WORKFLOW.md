# Comprehensive Skill Workflow: Contributing to Flask Repo (Zero Breakage)

## Context
This repo is Flask (Python). It uses pytest + pytest-cov for testing and has a rich `guide/` directory. Goal: understand deeply → change correctly → ship with zero breakage.

Already completed: `folder-explainer` (code mechanics) and `folder-professor` (business concepts).

---

## PHASE 1 — Deep Orientation (Run BEFORE touching any code)

Run in this exact order.

| Order | Skill | Command | What You Get | Why This Order |
|-------|-------|---------|--------------|----------------|
| 1 | `repo-explainer` | `/repo-explainer` | 13-file guide: contribution paths, conventions, how to run tests, PR flow | Fills gaps folder-explainer doesn't cover — specifically *how to contribute* |
| 2 | `developer-workflow:dev-onboarder` | `/developer-workflow dev-onboarder` | First-week setup guide, architecture mental model, naming conventions, gotchas | Turns raw knowledge into actionable onboarding steps |
| 3 | `codebase-style-extractor` | `/codebase-style-extractor` | `BACKEND-STYLE-GUIDE.md` + `FRONTEND-STYLE-GUIDE.md`: naming, patterns, imports, error handling, test style, Jinja2 conventions | **Seamless-merge guarantee** — run before writing a single line of code |
| 4 | `developer-workflow:git-historian` | `/developer-workflow git-historian` | Timeline of key decisions, ownership map, churn hotspots | Know WHAT changed and WHY — avoids repeating past mistakes |
| 5 | `developer-workflow:tech-debt-mapper` | `/developer-workflow tech-debt-mapper` | Debt score, fragile hotspots, TODO/FIXME map, 90-day plan | Know what's already broken/fragile so you don't make it worse |
| 6 | `developer-workflow:ci-explainer` | `/developer-workflow ci-explainer` | ASCII pipeline diagram, job reference, failure modes | Understand what will run against your PR before you open it |
| 7 | `developer-workflow:dependency-auditor` | `/developer-workflow dependency-auditor` | Health score, outdated packages, CVEs, upgrade order | Flask's dep tree (Werkzeug, Jinja2) has version coupling |

---

## PHASE 2 — Per-Feature Understanding (Run BEFORE each specific change)

| Skill | When to Run | What You Get |
|-------|-------------|--------------|
| `developer-workflow:file-explainer` | Before editing any file | Functions, params, return types, how to extend/test |
| `developer-workflow:feature-explainer` | Before touching a feature | Full trace: UI→state→API→service→DB, data model, test coverage |
| `developer-workflow:schema-explainer` | Before any DB/model changes | ER diagram, constraints, migration history |
| `developer-workflow:performance-analyzer` | If touching hot paths | Top 5 bottlenecks, N+1s, blocking calls |

---

## PHASE 3 — Writing Code (Run WHILE coding)

| Order | Skill | What It Does |
|-------|-------|--------------|
| 1 | `developer-workflow:test-generator` | Write tests FIRST: happy path, error cases, edge cases, mocked boundaries |
| 2 | `developer-workflow:mock-generator` | Generates full mocks, stubs, spy patterns for external dependencies |
| 3 | `developer-workflow:adr-writer` | Records significant architectural decisions (Context, Decision, Consequences) |

---

## PHASE 4 — Pre-Commit Quality Gates (ALL required — zero-breakage firewall)

| Order | Skill | What It Checks |
|-------|-------|----------------|
| 1 | `simplify` | `/simplify` — Reuse of existing Flask utilities, over-engineering, quality |
| 2 | `developer-workflow:code-reviewer` | Critical issues, warnings, suggestions, verdict |
| 3 | `developer-workflow:security-auditor` | Flask-specific: XSS, CSRF, injection, exposed secrets, vulnerable deps |
| 4 | `contribution-readiness-checker` | `/contribution-readiness-checker` — Zero-breakage gate: tests, coverage, linting, secrets scan |
| 5 | `developer-workflow:commit-message-writer` | Conventional Commits format (type(scope): subject + WHY body) |

---

## PHASE 5 — Pre-PR Submission

| Order | Skill | What It Does |
|-------|-------|--------------|
| 1 | `change-impact-analyzer` | `/change-impact-analyzer` — Blast radius: all callers, dependent modules, affected tests |
| 2 | `developer-workflow:pr-explainer` | Blast radius assessment, risk analysis, test coverage gaps, review checklist |
| 3 | `review` | `/review` — Simulates full maintainer PR review pass |
| 4 | `security-review` | `/security-review` — Final security scan of pending changes |
| 5 | `developer-workflow:changelog-writer` | CHANGELOG entry for releases or notable changes |

---

## PHASE 6 — Post-Merge / Release

| Skill | When | What It Does |
|-------|------|--------------|
| `developer-workflow:runbook-generator` | After adding a new feature | Operational runbook: startup/shutdown, health checks, failure modes |
| `developer-workflow:api-doc-generator` | After adding/modifying routes | API reference docs with curl examples and error codes |
| `developer-workflow:openapi-generator` | After any route changes | OpenAPI 3.1 spec generated from actual route code |
| `developer-workflow:env-doc-generator` | After adding env vars | `.env.example` + `ENV_VARS.md` with all variables documented |

---

## Minimum Viable Workflow (urgent small changes only)

```
Before change:   repo-explainer → codebase-style-extractor → file-explainer (specific file)
While coding:    test-generator
After coding:    simplify → security-auditor → contribution-readiness-checker → commit-message-writer
Before PR:       change-impact-analyzer → pr-explainer → review
```

---

## Custom Skills Created for This Repo

| Skill | Location | Purpose |
|-------|----------|---------|
| `codebase-style-extractor` | `~/.claude/skills/codebase-style-extractor/` | Extracts granular backend + frontend style guides from the codebase |
| `contribution-readiness-checker` | `~/.claude/skills/contribution-readiness-checker/` | Zero-breakage gate before any PR |
| `change-impact-analyzer` | `~/.claude/skills/change-impact-analyzer/` | Traces blast radius of changed files across the codebase |
| `flask-internals-expert` | `~/.claude/skills/flask-internals-expert/` | Flask-specific deep-dive: contexts, blueprints, testing patterns |

See `ZERO-BREAKAGE-MANUAL.md` for the hands-on checklist.
