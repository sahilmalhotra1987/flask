# Zero-Breakage Manual

A hands-on checklist for contributing to this Flask repo without introducing regressions.
Run these checks manually — no skill needed. They complement the automated skill workflow.

---

## Before You Write a Single Line

- [ ] Read `CONTRIBUTION-WORKFLOW.md` and know which Phase you're in
- [ ] Run `pytest --cov` and note the current baseline coverage %
- [ ] Read the relevant `guide/` markdown for the area you'll touch:
  - Core internals → `guide/02-core-architecture.md`
  - System mechanics → `guide/03-system-mechanics.md`
  - Key mechanisms → `guide/06-key-mechanisms.md`
  - Advanced patterns → `guide/08-advanced-workflow.md`
- [ ] Run `/codebase-style-extractor` if you haven't yet (generates `BACKEND-STYLE-GUIDE.md`)
- [ ] Check `uv.lock` is not modified (never hand-edit it)

---

## While Coding

- [ ] Follow `BACKEND-STYLE-GUIDE.md` for every naming decision, import order, and pattern
- [ ] Follow `FRONTEND-STYLE-GUIDE.md` for any Jinja2/static file changes
- [ ] Write tests alongside code — don't defer. Run `/developer-workflow test-generator`
- [ ] Keep changes small and focused. One PR = one logical change
- [ ] If touching Flask internals: verify request context is always pushed/popped correctly
- [ ] If adding a route: register it in the correct Blueprint, not directly on `app`
- [ ] Never use `app.run()` in tests — always use `app.test_client()`
- [ ] If you must add a dependency: `uv add <package>` — never edit `uv.lock` manually

---

## Pre-Commit Checklist (MUST pass all before committing)

```bash
# 1. Run full test suite — not just your changed file
pytest --cov

# 2. Check coverage didn't drop (compare to your baseline noted above)
pytest --cov --cov-report=term-missing

# 3. Check for linting issues (if ruff/flake8 configured)
ruff check .    # or: flake8 .

# 4. Check for type errors (if mypy configured)
mypy flask/

# 5. Confirm no secrets or credentials in changed files
git diff --staged | grep -i -E "(password|secret|token|key|api_key)" || echo "Clean"
```

- [ ] All tests pass
- [ ] Coverage is >= baseline (no regression)
- [ ] No linting errors
- [ ] No hardcoded secrets in diff
- [ ] No new TODO/FIXME added (use GitHub issues instead)
- [ ] Commit message follows Conventional Commits: `type(scope): subject`

---

## Pre-PR Checklist

- [ ] Run `/change-impact-analyzer` — know your blast radius before opening PR
- [ ] Run `/developer-workflow pr-explainer` — generates structured PR review checklist
- [ ] Run `/review` — simulates a maintainer review pass
- [ ] Run `/security-review` — final security scan
- [ ] PR description includes: What changed, Why, How to test, Blast radius
- [ ] If you added a new route: update API docs (`/developer-workflow api-doc-generator`)
- [ ] If you added env vars: update `.env.example` (`/developer-workflow env-doc-generator`)
- [ ] If this is a release: generate CHANGELOG entry (`/developer-workflow changelog-writer`)

---

## Flask-Specific Gotchas (memorize these)

| Gotcha | What Goes Wrong | How to Avoid |
|--------|----------------|--------------|
| Accessing `request` outside context | `RuntimeError: Working outside of request context` | Always use `app.test_request_context()` in tests |
| Accessing `g` outside app context | `RuntimeError: Working outside of application context` | Push app context in tests: `with app.app_context():` |
| Circular imports in blueprints | `ImportError` at startup | Import blueprints inside `create_app()`, never at module level |
| `url_for` without app context | `RuntimeError` | Always call inside request context or push app context first |
| Modifying `app.config` after first request | Config changes silently ignored | Set all config before `app.run()` or first test request |
| `before_request` teardown order | Teardown runs even on error | Use `teardown_request` not `after_request` for cleanup |
| `uv.lock` drift | Reproducible builds break | Always use `uv add/remove`, never edit lock file manually |

---

## Quick Reference: Test Patterns

```python
# Basic test client setup
def test_something(app, client):
    response = client.get('/endpoint')
    assert response.status_code == 200

# Testing with app context
def test_with_context(app):
    with app.app_context():
        result = some_function_that_needs_context()
        assert result == expected

# Testing with request context
def test_with_request_context(app):
    with app.test_request_context('/path', method='POST', json={'key': 'val'}):
        result = some_function_using_request()

# Parametrized tests
@pytest.mark.parametrize("input,expected", [
    ("valid", 200),
    ("invalid", 400),
])
def test_endpoint(client, input, expected):
    response = client.post('/endpoint', json={'data': input})
    assert response.status_code == expected
```

---

## Emergency: "Tests Were Passing, Now They're Failing"

1. `git stash` → run tests → confirm they pass on clean state
2. `git stash pop` → `git diff` → identify exact change that broke tests
3. Check: did you change a fixture, conftest.py, or shared utility?
4. Check: is a test importing from the module you changed?
5. Run: `pytest -x --tb=long` for full traceback on first failure
6. If coverage dropped: `pytest --cov --cov-report=html` → open `htmlcov/index.html`

---

*Generated by Claude Code. Update this file if you discover new gotchas.*
