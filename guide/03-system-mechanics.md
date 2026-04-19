# System Mechanics: Request Lifecycle and Route Registration

## Entry Point Journey Map

### Path 1: HTTP Request via WSGI Server

```
Developer writes:
  @app.route("/users/<int:id>")
  def get_user(id):
      return {"id": id}

  ↓ registration

  app.url_map: Map([
      Rule("/users/<int:id>", endpoint="get_user", methods=["GET","HEAD","OPTIONS"])
  ])
  app.view_functions["get_user"] = get_user

Production request arrives:
  Gunicorn → environ dict → Flask.__call__(environ, start_response)
                               ↓
                           wsgi_app(environ, start_response)
                               ↓
                           AppContext.from_environ(app, environ)
                           ctx.push()
                               ↓
                           full_dispatch_request(ctx)
                               ↓
                           url_adapter.match() → ("get_user", {"id": 42})
                               ↓
                           view_functions["get_user"](id=42)
                               ↓
                           make_response({"id": 42})  → JSON Response
                               ↓
                           ctx.pop() → teardown
                               ↓
                           200 OK, {"id": 42}
```

### Path 2: CLI Command

```
Developer writes:
  @app.cli.command("seed-db")
  def seed_db():
      db.session.add(...)
      db.session.commit()

User runs:
  flask seed-db
       ↓
  cli.py: main() → Click group → dispatches "seed-db"
       ↓
  AppContext pushed (app context, NO request)
       ↓
  seed_db() runs → g and current_app available, request is NOT
       ↓
  AppContext popped
```

### Path 3: Test Client

```
client = app.test_client()
resp = client.get("/users/42")
       ↓
FlaskClient.open() → EnvironBuilder → environ dict
       ↓
app(environ, start_response)   [same WSGI path as production]
       ↓
with app.test_request_context():
    session available for inspection
       ↓
resp.status_code, resp.json, resp.headers
```

---

## Route Registration Flow

```
@app.route("/path", methods=["GET","POST"])
def view():
    ...
    ↓
    (equivalent to)
    ↓
app.add_url_rule("/path", endpoint="view", view_func=view, methods=["GET","POST"])
    ↓
werkzeug.routing.Rule("/path", endpoint="view", methods=["GET","POST","HEAD","OPTIONS"])
added to app.url_map
    ↓
app.view_functions["view"] = view

For Blueprints:
app.register_blueprint(bp, url_prefix="/api")
    ↓
BlueprintSetupState(app, bp, url_prefix="/api")
    ↓
for each deferred_function in bp.deferred_functions:
    deferred_function(state)
    ↓ (e.g., add_url_rule becomes:)
app.add_url_rule("/api" + rule.rule, endpoint="bp_name.view_name", ...)
```

---

## Hook Chain: before_request, after_request

```
before_request_funcs structure:
{
    None: [func1, func2],    ← app-level hooks
    "auth": [check_token],   ← blueprint-specific hooks
    "api":  [rate_limit],    ← only fires for routes in "api" blueprint
}

Execution order for request to Blueprint "auth":
  1. before_request_funcs[None]    (all app-level hooks, in registration order)
  2. before_request_funcs["auth"]  (blueprint hooks, in registration order)
  3. view function

after_request_funcs execution (REVERSED order):
  1. after_request_funcs["auth"]   (innermost first)
  2. after_request_funcs[None]
  (mirrors WSGI middleware wrapping convention)

Short-circuit rule:
  If any before_request function returns non-None → skip remaining hooks AND view
  after_request still runs on the short-circuit response
```

---

## Configuration/Registration Flow

```
HOW CONFIGURATION LOADS:

app = Flask(__name__)

Priority (highest to lowest):
  1. Direct assignment:    app.config["KEY"] = value
  2. from_mapping():       app.config.from_mapping({"KEY": value})
  3. from_object():        app.config.from_object("myapp.config.ProductionConfig")
  4. from_prefixed_env():  app.config.from_prefixed_env("FLASK_")
  5. from_pyfile():        app.config.from_pyfile("config.py")
  6. from_envvar():        app.config.from_envvar("MYAPP_SETTINGS")
  7. default_config:       Flask.default_config (ImmutableDict, lowest priority)

Only UPPERCASE keys are loaded from config objects and files.
Lowercase keys are silently ignored.

Environment variable shortcuts:
  FLASK_DEBUG=1         → app.debug = True
  FLASK_APP=myapp       → used by `flask run` to find app
  FLASK_ENV_FILE=.env   → dotenv file to load before starting
```

---

## Failure Modes Diagram

```
ROUTING FAILURES
  URL doesn't match any rule
  → werkzeug raises NotFound (404)
  → handle_http_exception() → @errorhandler(404) if registered

  URL matches but wrong method
  → werkzeug raises MethodNotAllowed (405)
  → handle_http_exception()

  URL rule matched but app.config["TRUSTED_HOSTS"] rejects host
  → BadRequest (400)

CONTEXT FAILURES
  Accessing `request` outside request context
  → RuntimeError: "Working outside of request context"
  Fix: wrap with app.test_request_context() or ensure inside view

  Accessing `current_app` outside app context
  → RuntimeError: "Working outside of application context"
  Fix: use `with app.app_context():`

SESSION FAILURES
  SECRET_KEY not set → session cookies cannot be signed
  → RuntimeError raised when session.save_session() called with no key
  Fix: app.config["SECRET_KEY"] = os.urandom(24) minimum

  Cookie size > MAX_COOKIE_SIZE (default 4093 bytes)
  → Warning logged; browser may reject cookie
  Fix: reduce session data; use server-side session store

VIEW FUNCTION FAILURES
  View returns None
  → TypeError from make_response
  Fix: always return a value (even "")

  Unhandled exception in view
  → 500 InternalServerError
  → In debug mode: Werkzeug interactive debugger shown
  → In production: error logged, 500 page returned
```

---

## Platform / Environment Matrix

| Behavior | DEBUG=True (dev) | DEBUG=False (prod) |
|---|---|---|
| Unhandled exceptions | Interactive debugger shown | Logged, 500 returned |
| Template reloading | Auto-reload on change | Cached until restart |
| PROPAGATE_EXCEPTIONS | True | False (unless TESTING=True) |
| `flask run` | Werkzeug dev server, reloader | Not for production use |
| Session errors | Show traceback | Silent 500 |
| `app.run()` in code | Werkzeug dev server starts | Warning: use `flask run` |

| Sync/Async | Behavior |
|---|---|
| `def view():` | Runs directly in WSGI thread |
| `async def view():` | `ensure_sync()` wraps via `asgiref.sync.async_to_sync` |
| Async requires | `pip install flask[async]` (adds asgiref) |

**What to read next:** [04-hands-on-guide.md](04-hands-on-guide.md) — step-by-step: create a Flask app, add routes, and test it
