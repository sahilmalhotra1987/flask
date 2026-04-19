# Reference Card ★

---

## Install and Run Commands

```bash
# Install
pip install flask
pip install "flask[async]"          # + async view support
pip install "flask[dotenv]"         # + .env file loading

# Development server
flask --app myapp run
flask --app myapp run --debug
flask --app myapp run --host 0.0.0.0 --port 8080

# Application factory
flask --app "myapp:create_app()" run

# Other CLI commands
flask --app myapp shell             # interactive shell with app context
flask --app myapp routes            # show all registered URL rules
flask --app myapp db init           # blueprint CLI command example

# Run tests
uv run pytest -v
uv run pytest tests/test_basic.py::test_name -v
coverage run -m pytest && coverage report

# Type checking
uv run tox -e typing

# Linting
uv run tox -e style
```

---

## Flask Application Config Keys

| Key | Default | Type | Purpose |
|---|---|---|---|
| `DEBUG` | `None` (off) | bool/None | Enables reloader + interactive debugger |
| `TESTING` | `False` | bool | Propagates exceptions; skips some checks |
| `SECRET_KEY` | `None` | str/bytes | Signs session cookies (required for sessions) |
| `SECRET_KEY_FALLBACKS` | `None` | list | Old keys accepted for verification |
| `PROPAGATE_EXCEPTIONS` | `None` | bool/None | Overrides debug/testing exception propagation |
| `SERVER_NAME` | `None` | str | `"host:port"` for URL generation outside requests |
| `APPLICATION_ROOT` | `"/"` | str | URL prefix for the app |
| `PREFERRED_URL_SCHEME` | `"http"` | str | Scheme used by `url_for` outside requests |
| `MAX_CONTENT_LENGTH` | `None` | int/None | Max request body bytes; 413 if exceeded |
| `MAX_FORM_MEMORY_SIZE` | `500_000` | int | Max bytes per non-file form field |
| `MAX_FORM_PARTS` | `1_000` | int | Max number of form fields |
| `SESSION_COOKIE_NAME` | `"session"` | str | Name of session cookie |
| `SESSION_COOKIE_SECURE` | `False` | bool | HTTPS-only cookie |
| `SESSION_COOKIE_HTTPONLY` | `True` | bool | JS cannot read cookie |
| `SESSION_COOKIE_SAMESITE` | `None` | str/None | `"Lax"`, `"Strict"`, `"None"` |
| `SESSION_COOKIE_DOMAIN` | `None` | str/None | Cookie domain |
| `SESSION_COOKIE_PATH` | `None` | str/None | Cookie path |
| `PERMANENT_SESSION_LIFETIME` | `31 days` | timedelta | Lifetime if `session.permanent = True` |
| `SESSION_REFRESH_EACH_REQUEST` | `True` | bool | Re-send cookie on each request |
| `TRUSTED_HOSTS` | `None` | list/None | Allowed Host header values |
| `SEND_FILE_MAX_AGE_DEFAULT` | `None` | int/None | Cache-Control max-age for static files |
| `MAX_COOKIE_SIZE` | `4093` | int | Warning threshold for cookie size |
| `TEMPLATES_AUTO_RELOAD` | `None` | bool/None | Auto-reload Jinja2 templates |
| `EXPLAIN_TEMPLATE_LOADING` | `False` | bool | Debug template search path |
| `TRAP_HTTP_EXCEPTIONS` | `False` | bool | Treat HTTP exceptions as regular exceptions |
| `TRAP_BAD_REQUEST_ERRORS` | `None` | bool/None | Show detailed 400 errors |
| `USE_X_SENDFILE` | `False` | bool | Use X-Sendfile header for static files |
| `PROVIDE_AUTOMATIC_OPTIONS` | `True` | bool | Auto-handle OPTIONS requests |

---

## Decorator Reference

| Decorator | Scope | Signature | Purpose |
|---|---|---|---|
| `@app.route(rule, methods=, endpoint=, strict_slashes=)` | App or Blueprint | `(func) → func` | Register URL rule |
| `@app.before_request` | App or Blueprint | `() → Response|None` | Pre-request hook |
| `@app.after_request` | App or Blueprint | `(response) → Response` | Post-request hook |
| `@app.teardown_request` | App or Blueprint | `(exception) → None` | After context pop |
| `@app.teardown_appcontext` | App only | `(exception) → None` | App context teardown |
| `@app.errorhandler(code_or_class)` | App or Blueprint | `(error) → Response` | Error handler |
| `@app.template_filter(name)` | App or Blueprint | `(value, ...) → str` | Jinja2 filter |
| `@app.template_global(name)` | App or Blueprint | `() → Any` | Jinja2 global |
| `@app.context_processor` | App or Blueprint | `() → dict` | Inject template vars |
| `@app.url_defaults` | App or Blueprint | `(endpoint, values)` | Modify URL build values |
| `@app.url_value_preprocessor` | App or Blueprint | `(endpoint, values)` | Preprocess URL values |
| `@app.shell_context_processor` | App only | `() → dict` | Inject vars into shell |
| `@app.cli.command(name)` | App or Blueprint | Click command | Register CLI command |

---

## Key Function Reference

| Function | Module | Signature | Returns |
|---|---|---|---|
| `url_for(endpoint, **values)` | `helpers` | `(str, **Any) → str` | URL string |
| `redirect(location, code=302)` | `helpers` | `(str, int) → Response` | Redirect Response |
| `abort(status, *args)` | `helpers` | `(int|Response)` | raises HTTPException |
| `make_response(*args)` | app | `(*args) → Response` | Response object |
| `render_template(name, **ctx)` | `templating` | `(str, **Any) → str` | Rendered HTML string |
| `render_template_string(src, **ctx)` | `templating` | `(str, **Any) → str` | Rendered string |
| `stream_template(name, **ctx)` | `templating` | `(str, **Any) → generator` | Streaming response |
| `jsonify(*args, **kwargs)` | `json` | `(*Any) → Response` | JSON Response |
| `flash(message, category)` | `helpers` | `(str, str)` | None; stores in session |
| `get_flashed_messages(...)` | `helpers` | `(...) → list[str]` | Flash messages |
| `send_file(path, ...)` | `helpers` | `(path, **opts) → Response` | File response |
| `send_from_directory(dir, path)` | `helpers` | `(str, str) → Response` | Safe file response |
| `stream_with_context(generator)` | `helpers` | `(iter) → iter` | Context-wrapped generator |

---

## File / Directory Role Table

| Path | Role |
|---|---|
| `src/flask/__init__.py` | Public API surface (all user imports) |
| `src/flask/app.py` | `Flask` class: WSGI entry, request dispatch |
| `src/flask/sansio/app.py` | `App` base: routing, hooks, config, templates |
| `src/flask/sansio/scaffold.py` | `Scaffold`: shared decorator registration |
| `src/flask/ctx.py` | `AppContext`, `_AppCtxGlobals` |
| `src/flask/globals.py` | `request`, `session`, `g`, `current_app` proxies |
| `src/flask/blueprints.py` | `Blueprint` (WSGI-aware) |
| `src/flask/cli.py` | `flask` CLI: `find_best_app`, `AppGroup` |
| `src/flask/config.py` | `Config` dict + `ConfigAttribute` |
| `src/flask/sessions.py` | Cookie session interface |
| `src/flask/signals.py` | 10 Blinker signals |
| `src/flask/templating.py` | Jinja2 integration |
| `src/flask/testing.py` | `FlaskClient`, `FlaskCliRunner` |
| `src/flask/views.py` | `View`, `MethodView` |
| `src/flask/wrappers.py` | `Request`, `Response` subclasses |
| `tests/conftest.py` | pytest fixtures |
| `examples/tutorial/` | Complete Flaskr blog example app |
| `pyproject.toml` | Package metadata, deps, tool config |

---

## Pattern Signal Table

| Pattern | Signal Phrase | Problem Solved |
|---|---|---|
| Decorator Registration | `@app.route(...)` | Bind URL → view function |
| Context-Local Proxy | `from flask import request, g, session` | Per-request state without parameter passing |
| Application Factory | `def create_app():` | Multiple configs; testability; circular import avoidance |
| Blueprint Namespacing | `Blueprint("name", __name__, url_prefix=...)` | Feature isolation; endpoint namespacing |
| ensure_sync Bridge | `async def view():` | Async I/O in WSGI context |
| Blinker Signals | `_signals.signal("name")` | Cross-cutting observers without coupling |
| Pluggable Class Attrs | `app.session_interface = MyInterface()` | Swappable backend components |
| Scaffold Inheritance | `class App(Scaffold):` | Shared registration code for app + blueprint |

---

## Anti-Pattern Table

| Anti-Pattern | Fix |
|---|---|
| `Flask("myapp")` with wrong name | Use `Flask(__name__)` |
| Mutable state on `app` object in views | Use `flask.g` for per-request data |
| `request` accessed outside request context | Wrap with `with app.test_request_context()` |
| `url_for("login")` in blueprint | Use `url_for("bp_name.login")` or `url_for(".login")` |
| `app.run()` in production | Use gunicorn or uwsgi |
| Missing `return response` in `after_request` | Always return the response object |
| Large session dict | Use server-side session backend |
| `SECRET_KEY` hardcoded in source | Use environment variable |
| `TEMPLATES_AUTO_RELOAD=True` in production | Set `None` or `False` |
| `async def` view without `flask[async]` | `pip install "flask[async]"` |
| Nested dict mutation without `session.modified=True` | Set `session.modified = True` manually |

---

## Quick Decision Tree: Where Does This Code Go?

```
New URL handler → @app.route() or @bp.route()
New feature group (3+ routes) → Blueprint
Shared pre-request logic → @app.before_request or @bp.before_request
Error response → @app.errorhandler(code)
Per-request storage → flask.g
User persistence across requests → flask.session
App-wide constant → app.config["KEY"]
Template variable → @app.context_processor or @app.template_global
Database cleanup → @app.teardown_appcontext
CLI command → @app.cli.command() or @bp.cli.command()
```

---

## Checklist: Correct Flask App

```
Setup:
[ ] Flask(__name__) used (not hardcoded module name)
[ ] SECRET_KEY set (not None) if sessions are used
[ ] Application factory pattern (create_app()) for non-trivial apps
[ ] Blueprints registered before first request
[ ] No circular imports (factory imports blueprints; blueprints don't import app at module level)

Routes:
[ ] Each endpoint name is unique (or Blueprint-namespaced)
[ ] URL variable types are declared (<int:id>, <uuid:uid>)
[ ] Methods list specified for POST/PUT/DELETE routes

Hooks:
[ ] after_request functions return the response object
[ ] teardown functions accept exception parameter (even if unused)

Production:
[ ] DEBUG=False (FLASK_DEBUG=0)
[ ] SECRET_KEY from environment variable, not hardcoded
[ ] SESSION_COOKIE_SECURE=True if served over HTTPS
[ ] WSGI server (gunicorn/uwsgi) used, not app.run()
[ ] MAX_CONTENT_LENGTH set to prevent large upload attacks

Testing:
[ ] TESTING=True set in test config
[ ] Test client used via app.test_client()
[ ] Session tested via client.session_transaction()
```

---

## Blinker Signals Reference

| Signal | Sender | Extra kwargs | When Fired |
|---|---|---|---|
| `request_started` | app | — | Before `before_request` hooks |
| `request_finished` | app | `response` | After `after_request` hooks |
| `request_tearing_down` | app | `exc` | During context teardown |
| `got_request_exception` | app | `exception` | On unhandled exception |
| `appcontext_pushed` | app | — | When AppContext pushed |
| `appcontext_popped` | app | — | When AppContext popped |
| `appcontext_tearing_down` | app | `exc` | During AppContext teardown |
| `template_rendered` | app | `template`, `context` | After template rendered |
| `before_render_template` | app | `template`, `context` | Before template rendered |
| `message_flashed` | app | `message`, `category` | When `flash()` called |
