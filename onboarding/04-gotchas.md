# Top 10 Gotchas for New Developers

Numbered in rough order of how often newcomers hit them.

---

**1. "Working outside of request context" error in tests**

What happens: `RuntimeError: Working outside of request context` when accessing `request`, `session`, or `g` in a test.

Why: Flask's context-local proxies (`request`, `g`, `session`) only exist inside an active request context. Outside one, they raise.

How to avoid/fix:
```python
# Wrong
def test_something(app):
    result = my_func_that_uses_request()  # crashes

# Right — push a request context
def test_something(app):
    with app.test_request_context('/'):
        result = my_func_that_uses_request()

# Or use the test client, which pushes the context for you
def test_something(client):
    response = client.get('/')
    assert response.status_code == 200
```

---

**2. "Working outside of application context" error**

What happens: `RuntimeError: Working outside of application context` when accessing `current_app`, `g`, or calling `url_for()` outside a request.

Why: App context is separate from request context. It must be pushed explicitly in non-request code (e.g., management scripts, standalone tests).

How to avoid/fix:
```python
# Wrong
with app.test_client() as c:
    url = url_for('index')   # no context here

# Right
with app.app_context():
    url = url_for('index')
```

---

**3. Circular imports when using Blueprints**

What happens: `ImportError: cannot import name 'bp' from partially initialized module` at startup.

Why: If you import a Blueprint at module level before `create_app()` has finished, the circular dependency breaks import resolution.

How to avoid/fix:
```python
# Wrong — importing bp at module level in app.py
from myapp.views import bp
app.register_blueprint(bp)

# Right — import inside create_app()
def create_app():
    app = Flask(__name__)
    from myapp.views import bp
    app.register_blueprint(bp)
    return app
```

---

**4. Editing `uv.lock` by hand**

What happens: Reproducible builds break; CI fails with lock file mismatch; colleagues get different dependency versions.

Why: `uv.lock` is machine-generated and content-addressed. Manual edits corrupt the hash checksums.

How to avoid/fix:
```bash
# Never hand-edit uv.lock
# To add a dependency:
uv add <package>

# To update all deps:
uv lock -U

# To sync from the existing lock:
uv sync --locked
```

---

**5. Using `app.run()` in tests**

What happens: The dev server starts and blocks the test process. Tests hang or the port conflicts.

Why: `app.run()` calls Werkzeug's blocking HTTP server — it is for interactive use, not automated testing.

How to avoid/fix:
```python
# Wrong
app.run()  # never in tests

# Right — always use test_client()
client = app.test_client()
response = client.get('/')
```

---

**6. `url_for` without an active context**

What happens: `RuntimeError: Attempted to generate a URL without the application context being pushed.`

Why: `url_for` needs to look up routes from the app's URL map, which requires the app context.

How to avoid/fix:
```python
# Wrong — outside any context
link = url_for('index')

# Right — inside a request (view function) or pushed context
with app.app_context():
    link = url_for('index', _external=True)
```

---

**7. Setting `app.config` after the first request**

What happens: Config values appear to change but Flask ignores them — some values are cached at first-request time.

Why: Flask reads `SECRET_KEY`, `SESSION_COOKIE_*`, and other config once. Late changes have no effect.

How to avoid/fix:
```python
# Wrong — modifying config inside a view or after app.run()
@app.route('/')
def index():
    app.config['SECRET_KEY'] = 'new'  # silently ignored

# Right — set all config before the first request
app = Flask(__name__)
app.config.from_object(Config)  # or app.config.update(...)
```

---

**8. Using `after_request` for cleanup that must run on errors**

What happens: The cleanup function is skipped when a view raises an exception, leaving resources (DB connections, files) open.

Why: `after_request` only runs when the view returns a response normally. It is skipped on unhandled exceptions.

How to avoid/fix:
```python
# Wrong for cleanup
@app.after_request
def close_db(response):
    db.close()   # not called if view raised
    return response

# Right for cleanup
@app.teardown_request
def close_db(exc):
    db.close()   # always called, even on error
```

---

**9. Pre-commit hooks failing on first `git commit`**

What happens: `git commit` runs, ruff or codespell reports errors, and the commit is aborted.

Why: Pre-commit hooks run against staged files and block the commit if they find issues. Some hooks (like `ruff-format`) auto-fix and re-stage, requiring you to re-run `git commit`.

How to avoid/fix:
```bash
# 1. Run hooks manually before committing to catch issues early
uv run pre-commit run --all-files

# 2. If hooks auto-fixed files, re-stage and re-commit
git add -u
git commit -m "your message"

# 3. To see exactly what changed
git diff
```

---

**10. Test isolation: shared state between tests via module-level Flask app**

What happens: A test that modifies `app.config` or registers a route causes later tests to behave differently or fail unexpectedly.

Why: If you create a Flask app at module level and share it across tests, state mutations persist between tests.

How to avoid/fix:
```python
# Wrong — module-level app shared across tests
app = Flask(__name__)

def test_a():
    app.config['TESTING'] = True   # leaks into test_b

# Right — use the app fixture from conftest.py
# conftest.py already creates a fresh app per test:
def test_a(app, client):
    response = client.get('/')   # fresh app every time
```

The project's `conftest.py` also includes a `leak_detector` fixture that fails any test leaving a pushed app context uncleaned — watch for that assertion in CI output.
