# Advanced Workflow: Testing, CI, and Development

## Testing Workflow

### Run the full test suite

```bash
cd flask/

# Install dev dependencies (uv):
uv sync --group dev --group tests

# Run all tests:
pytest tests/ -v

# Run specific test file:
pytest tests/test_basic.py -v

# Run specific test:
pytest tests/test_basic.py::test_request_dispatching -v

# Run with coverage:
pytest tests/ --cov=flask --cov-report=html
```

### Understand test structure

```
tests/
├── conftest.py              ← shared fixtures for all tests
│   ├── app fixture          ← Flask("flask_test", root_path=tests/)
│   ├── app_ctx fixture      ← pushed AppContext
│   ├── req_ctx fixture      ← pushed test_request_context
│   ├── client fixture       ← app.test_client()
│   └── leak_detector        ← ensures no context leaked after each test
│
├── test_basic.py            ← route dispatch, response types, redirects
├── test_appctx.py           ← AppContext push/pop, g, teardown
├── test_reqctx.py           ← request context, has_request_context()
├── test_blueprints.py       ← blueprint registration, namespacing, nesting
├── test_config.py           ← all config loading methods
├── test_cli.py              ← flask run, shell, routes commands
├── test_signals.py          ← signal firing + subscriber callbacks
├── test_templating.py       ← render_template, context processors
├── test_views.py            ← View.as_view(), MethodView dispatch
└── test_async.py            ← async view functions (requires asgiref)
```

### Add a new test

```python
# tests/test_basic.py — example pattern from existing tests
def test_my_new_feature(app, client):
    # 1. Configure app for this specific test
    @app.route("/new-endpoint")
    def new_endpoint():
        return "new feature"

    # 2. Make the request
    resp = client.get("/new-endpoint")

    # 3. Assert
    assert resp.status_code == 200
    assert resp.data == b"new feature"
```

---

## CI Pipeline

### GitHub Actions test matrix

```
.github/workflows/tests.yaml
│
├─ Trigger: PR or push to main/stable
│   (docs/** and README.md excluded)
│
├─ Jobs:
│   ├─ tests matrix:
│   │   ├─ Python 3.14          (ubuntu-latest)
│   │   ├─ Python 3.14t         (free-threaded Python)
│   │   ├─ Python 3.14 Windows  (windows-latest)
│   │   ├─ Python 3.14 Mac      (macos-latest)
│   │   ├─ Python 3.13
│   │   ├─ Python 3.12
│   │   ├─ Python 3.11
│   │   ├─ Python 3.10          (minimum supported)
│   │   ├─ PyPy 3.11
│   │   ├─ Minimum Versions     (pinned to minimum dep versions)
│   │   └─ Development Versions (git main of all deps)
│   │
│   └─ typing:
│       ├─ mypy (strict mode)
│       └─ pyright (basic mode)
│
└─ Command: uv run --locked --no-default-groups --group dev tox run
```

### Run the same checks locally

```bash
# Install tox + uv:
pip install tox tox-uv

# Run tests on current Python:
tox run

# Run tests on specific Python version:
tox run -e py3.12

# Run typing checks:
tox run -e typing

# Run style/linting:
tox run -e style      # runs pre-commit (ruff + codespell)

# Run docs build:
tox run -e docs
```

---

## Iterative Development Loop

```
┌──────────────────────────────────────────────────────────────────┐
│                   Flask Development Loop                         │
└──────────────────────────────────────────────────────────────────┘

   ┌─────────────────┐
   │   Write Code     │   Modify src/flask/*.py
   │   (feature/fix)  │
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │  Pre-commit     │   ruff (lint + format) + codespell
   │  Checks         │   git commit triggers hooks automatically
   └────────┬────────┘
            │ fail? fix and re-commit
            ▼
   ┌─────────────────┐
   │  Run Tests      │   pytest tests/ -v --tb=short
   │  Locally        │   or: tox run
   └────────┬────────┘
            │ fail? debug → fix → re-run
            ▼
   ┌─────────────────┐
   │  Type Check     │   mypy + pyright
   │  (optional)     │   tox run -e typing
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │  Open PR        │   GitHub Actions runs full matrix
   │                 │   3.10 through 3.14 + PyPy + typing
   └────────┬────────┘
            │ all green?
            ▼
   ┌─────────────────┐
   │  Merge          │   stable branch auto-publishes to PyPI
   └─────────────────┘     (publish.yaml triggered on tag)
```

---

## Tox Environment Reference

| Tox env | What it runs | Use case |
|---|---|---|
| `py3.14` | `pytest` on Python 3.14 (latest) | Default check |
| `py3.10` | `pytest` on Python 3.10 (minimum) | Compatibility check |
| `tests-min` | pytest with pinned minimum dep versions | Regression check |
| `tests-dev` | pytest with git main of all deps | Forward compatibility |
| `typing` | `mypy` + `pyright` | Type annotation correctness |
| `style` | `pre-commit run --all-files` | Linting + formatting |
| `docs` | `sphinx-build -W -b dirhtml` | Documentation build |
| `docs-auto` | `sphinx-autobuild` | Live docs preview |

---

## Optimization: Finding Performance Issues

```
1. Profile Flask itself (rarely needed — focus on your app code):

   python -m cProfile -o profile.out app.py
   python -m pstats profile.out
   # or
   pip install py-spy
   py-spy top --pid <flask-process-pid>

2. Identify slow routes:

   @app.after_request
   def add_timing_header(response):
       duration = time.time() - g.start_time
       response.headers["X-Duration"] = f"{duration:.3f}s"
       return response

3. Check session overhead:
   If MAX_COOKIE_SIZE warning in logs → session data too large
   → Move to server-side session (Flask-Session)

4. Check template rendering time:
   Use Flask-DebugToolbar in development:
   pip install flask-debugtoolbar
   app.config["DEBUG_TB_ENABLED"] = True

5. Reduce Werkzeug routing overhead:
   url_map with many rules → use werkzeug.routing.Map.update() once
   Avoid dynamic rule generation inside request handlers
```

**What to read next:** [09-domain-specifics.md](09-domain-specifics.md) — per-feature area deep dives: JSON API, sessions, templates, async
