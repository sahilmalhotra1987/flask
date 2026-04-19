# Patterns Catalog

Eight structural patterns that repeat across Flask applications and within the Flask source itself.

---

## Pattern 1: Decorator Registration

**Problem:** View functions need to be associated with URL rules and stored in a registry.

```
@app.route("/path", methods=["GET"])
def view():
    ...
    ↓
  route() is a decorator factory that calls add_url_rule()
  add_url_rule() stores in app.view_functions and app.url_map
  No mutation of view function — it registers a side effect
```

**Real source signal (sansio/scaffold.py):**
```python
def route(self, rule: str, **options: t.Any) -> t.Callable[[T_route], T_route]:
    def decorator(f: T_route) -> T_route:
        ...
        self.add_url_rule(rule, endpoint, f, **options)
        return f
    return decorator
```

**When to use:** Always — this is how Flask apps define routes.
**When NOT to use:** Do not call `add_url_rule` inside a view function; registration must happen at startup.

---

## Pattern 2: Context Proxy

**Problem:** View functions need access to per-request objects (`request`, `session`, `g`) but are called as plain functions without arguments.

```
globals.py:
  _cv_app: ContextVar[AppContext] = ContextVar("flask.app_ctx")
  request = LocalProxy(_cv_app, unbound_message=...)
  g       = LocalProxy(_cv_app, "g", unbound_message=...)

In view:
  from flask import request        ← module-level import is safe
  def view():
      return request.method        ← LocalProxy → _cv_app.get() → ctx._request.method
```

**Real source signal (globals.py):**
```python
_cv_app: ContextVar[AppContext] = ContextVar("flask.app_ctx")
request: RequestProxy = LocalProxy(_cv_app, unbound_message=_no_req_msg)
g: _AppCtxGlobalsProxy = LocalProxy(_cv_app, "g", unbound_message=_no_app_msg)
```

**When to use:** Import and use `request`, `g`, `session`, `current_app` anywhere inside a view or hook.
**When NOT to use:** Never access these proxies at module import time (outside of views/hooks) — they raise RuntimeError.

---

## Pattern 3: Blueprint Namespacing

**Problem:** Large apps need modular route organization without name collisions.

```
Blueprint("auth", __name__, url_prefix="/auth")
  → all routes prefixed with /auth
  → all endpoints prefixed with "auth."
  → before_request hooks scoped to auth routes only
  → template folder isolated: auth/templates/

app.register_blueprint(auth_bp)
  → BlueprintSetupState merges all deferred registrations
```

**Real source signal (blueprints.py):**
```python
class Blueprint(SansioBlueprint):
    def __init__(self, name: str, import_name: str, ...):
        super().__init__(name, import_name, ...)
        self.cli = AppGroup()
        self.cli.name = self.name
```

**When to use:** Any feature area with 3+ routes; separate concerns (auth, api, admin).
**When NOT to use:** Tiny apps with <5 routes total — overhead is not worth it.

---

## Pattern 4: App Factory

**Problem:** Modules importing `app` at the top level create circular imports and make testing hard.

```
# ANTI-PATTERN: module-level app
app = Flask(__name__)
db.init_app(app)  ← runs at import time

# PATTERN: factory function
def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(config or "config.DevelopmentConfig")
    db.init_app(app)
    from .auth import auth_bp
    app.register_blueprint(auth_bp)
    return app

# Usage:
flask --app "myapp:create_app" run
# Testing:
app = create_app({"TESTING": True, "SECRET_KEY": "test"})
```

**When to use:** Any app with extensions (SQLAlchemy, Login, etc.) or multiple environments.
**When NOT to use:** Single-file scripts with no extensions.

---

## Pattern 5: Error Handler Registration

**Problem:** Need custom responses for HTTP error codes or specific exception classes.

```
@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(ValueError)
def handle_value_error(e):
    return {"error": str(e)}, 400

# Blueprint-scoped:
@auth_bp.errorhandler(403)
def auth_forbidden(e):
    return redirect(url_for("auth.login"))
```

**Real source signal (app.py):**
```python
handler = self._find_error_handler(e, ctx.request.blueprints)
if handler is None:
    return e
return self.ensure_sync(handler)(e)
```

**When to use:** Any production app — always register at minimum a 404 and 500 handler.
**When NOT to use:** Do not raise exceptions for normal control flow; use `abort()` for HTTP errors.

---

## Pattern 6: Signal Subscription

**Problem:** Need to observe Flask lifecycle events (request started, template rendered) without modifying Flask internals.

```
from flask.signals import request_started, template_rendered

@request_started.connect_via(app)
def log_request(sender, **kwargs):
    print(f"Request to {request.path}")

@template_rendered.connect_via(app)
def log_template(sender, template, context, **kwargs):
    print(f"Rendering {template.name}")
```

**Real source signal (signals.py):**
```python
_signals = Namespace()
request_started = _signals.signal("request-started")
request_finished = _signals.signal("request-finished")
template_rendered = _signals.signal("template-rendered")
got_request_exception = _signals.signal("got-request-exception")
appcontext_pushed = _signals.signal("appcontext-pushed")
appcontext_popped = _signals.signal("appcontext-popped")
message_flashed = _signals.signal("message-flashed")
```

**When to use:** Extensions and testing (assert signals fired); logging and monitoring.
**When NOT to use:** Not a replacement for before/after_request hooks which can modify the response.

---

## Pattern 7: Class-Based View

**Problem:** Need to share logic across multiple HTTP methods, or apply decorators cleanly.

```python
from flask.views import MethodView

class ItemAPI(MethodView):
    decorators = [login_required]      # applied to all methods

    def get(self, item_id):
        return jsonify(get_item(item_id))

    def put(self, item_id):
        data = request.get_json()
        return jsonify(update_item(item_id, data))

    def delete(self, item_id):
        delete_item(item_id)
        return "", 204

app.add_url_rule(
    "/items/<int:item_id>",
    view_func=ItemAPI.as_view("item_api")
)
```

**Real source signal (views.py):**
```python
class View:
    init_every_request: t.ClassVar[bool] = True
    decorators: t.ClassVar[list[t.Callable[..., t.Any]]] = []
    methods: t.ClassVar[t.Collection[str] | None] = None
```

**When to use:** REST resource endpoints with multiple HTTP methods; when applying the same decorators to GET/POST/PUT/DELETE.
**When NOT to use:** Simple routes with one method — function views are cleaner.

---

## Pattern 8: Teardown / Resource Cleanup

**Problem:** Need to release resources (DB connections, file handles) at request end, even if an exception occurred.

```python
@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()
    # exc is the exception if one occurred (or None)
    # do NOT re-raise — teardown must not fail silently

@app.teardown_request
def close_cache(exc):
    cache_conn = g.pop("cache", None)
    if cache_conn:
        cache_conn.close()
```

**Real source signal (ctx.py):**
```python
# AppContext.pop() calls:
do_teardown_request()
do_teardown_appcontext()
```

**When to use:** Any resource acquired during request (DB conn, file handle, external API session).
**When NOT to use:** Business logic — teardown runs even on errors; keep it to cleanup only.

---

## Pattern Comparison Matrix

| Pattern | Scope | Runs | Modifies Response | Cost |
|---|---|---|---|---|
| Decorator Registration | Startup | Once | N/A | Zero at runtime |
| Context Proxy | Per-request | On access | No | One ContextVar lookup |
| Blueprint Namespacing | Startup | Once | N/A | Route prefix string ops |
| App Factory | Startup | Once per creation | N/A | Function call overhead |
| Error Handler | Per-error | On exception | Yes | Handler lookup |
| Signal Subscription | Per-event | On signal send | No | Blinker dispatch |
| Class-Based View | Per-request | On route match | Yes | One method dispatch |
| Teardown | Per-request | Always | No | Teardown list traversal |

---

## Signal Phrase Reference

| If you see this... | The pattern is... |
|---|---|
| `@app.route(...)` | Decorator Registration |
| `@bp.route(...)` | Decorator Registration + Blueprint Namespacing |
| `from flask import request` | Context Proxy |
| `g.something = value` | Context Proxy (g namespace) |
| `Blueprint("name", __name__)` | Blueprint Namespacing |
| `def create_app():` | App Factory |
| `@app.errorhandler(404)` | Error Handler Registration |
| `request_started.connect_via(app)` | Signal Subscription |
| `class XView(MethodView):` | Class-Based View |
| `@app.teardown_appcontext` | Teardown / Resource Cleanup |

**What to read next:** [05b-real-world-examples.md](05b-real-world-examples.md) — 5 end-to-end worked examples tying patterns together
