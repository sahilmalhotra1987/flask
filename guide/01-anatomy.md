# Flask Application Anatomy

## The Three Core Units

Flask applications are built from three composable units: the **Flask app**, **Blueprints**, and **View functions**. All three share the `Scaffold` base class from `flask/src/flask/sansio/scaffold.py`.

---

## Structure Diagram: Flask App Object

```
Flask (flask/src/flask/app.py)
│
├── inherits → App (sansio/app.py)
│               └── inherits → Scaffold (sansio/scaffold.py)
│                               ├── import_name
│                               ├── root_path
│                               ├── template_folder
│                               ├── static_folder
│                               ├── view_functions: dict[str, Callable]
│                               ├── before_request_funcs: dict
│                               ├── after_request_funcs: dict
│                               ├── error_handler_spec: dict
│                               └── url_map: werkzeug.routing.Map
│
├── default_config (ImmutableDict, 25 keys, see §Config Keys below)
├── request_class = Request
├── response_class = Response
├── session_interface = SecureCookieSessionInterface()
│
└── runtime methods:
    ├── wsgi_app(environ, start_response)  ← WSGI entry
    ├── full_dispatch_request(ctx)         ← orchestrates request
    ├── dispatch_request(ctx)              ← calls view function
    ├── finalize_request(ctx, rv)          ← converts to Response
    ├── make_response(rv)                  ← coerces return value
    └── ensure_sync(func)                  ← wraps async views
```

---

## Structure Diagram: Blueprint

```
Blueprint (flask/src/flask/blueprints.py)
│
├── inherits → SansioBlueprint (sansio/blueprints.py)
│               └── inherits → Scaffold (sansio/scaffold.py)
│
├── name: str             ← used as endpoint prefix "name.view_func"
├── import_name: str
├── url_prefix: str | None
├── subdomain: str | None
├── url_defaults: dict | None
├── cli: AppGroup         ← blueprint-scoped CLI commands
│
└── registers into Flask via:
    app.register_blueprint(bp, url_prefix="/api")
    → BlueprintSetupState merges routes into app.url_map
```

---

## Structure Diagram: AppContext (per-request state)

```
AppContext (flask/src/flask/ctx.py)
│
├── app: Flask            ← the application
├── g: _AppCtxGlobals     ← plain namespace, reset per request
├── url_adapter: MapAdapter | None
├── _request: Request | None
├── _session: SessionMixin | None
├── _flashes: list[tuple[str,str]] | None
├── _after_request_functions: list[Callable]
│
├── properties:
│   ├── has_request → bool
│   ├── request → Request   (raises RuntimeError if no request)
│   └── session → SessionMixin (loaded on first access)
│
└── lifecycle:
    push()  → _cv_app.set(self)     [ContextVar push]
    pop()   → run teardown functions → _cv_app.reset(token)
```

---

## Field Reference Table: Flask() Constructor

| Parameter | Required | Default | Purpose |
|---|---|---|---|
| `import_name` | YES | — | Module/package name; used to locate resources |
| `static_url_path` | no | `"/static"` | URL path serving static files |
| `static_folder` | no | `"static"` | Filesystem folder for static files |
| `static_host` | no | `None` | Required when `host_matching=True` |
| `host_matching` | no | `False` | Enable host-based routing |
| `subdomain_matching` | no | `False` | Match subdomains relative to SERVER_NAME |
| `template_folder` | no | `"templates"` | Jinja2 template folder path |
| `instance_path` | no | `"instance/"` | Path for instance-specific config/data |
| `instance_relative_config` | no | `False` | Load config relative to instance_path |
| `root_path` | no | auto-detected | Override resource root detection |

---

## Field Reference Table: Blueprint() Constructor

| Parameter | Required | Default | Purpose |
|---|---|---|---|
| `name` | YES | — | Unique name; prefixes all endpoints (`name.view`) |
| `import_name` | YES | — | `__name__` of the module defining the blueprint |
| `url_prefix` | no | `None` | URL prefix for all blueprint routes |
| `subdomain` | no | `None` | Subdomain all blueprint routes are on |
| `url_defaults` | no | `None` | Default values injected into all view URLs |
| `template_folder` | no | `None` | Folder for blueprint-specific templates |
| `static_folder` | no | `None` | Folder for blueprint-specific static files |

---

## Valid Example: Minimal Flask App

```python
# save as app.py — from flask/README.md
from flask import Flask

app = Flask(__name__)

@app.route("/")
def hello():
    return "Hello, World!"
```

```bash
flask run
# * Running on http://127.0.0.1:5000/
```

---

## Valid Example: Blueprint with Prefix

```python
# auth/views.py
from flask import Blueprint

auth = Blueprint("auth", __name__, url_prefix="/auth")

@auth.route("/login")
def login():
    return "login page"

@auth.before_request
def check_token():
    pass  # runs before every auth.* route

# app.py
from flask import Flask
from auth.views import auth

app = Flask(__name__)
app.register_blueprint(auth)
# login accessible at /auth/login, endpoint "auth.login"
```

---

## Anti-Pattern Table

| Anti-pattern | What goes wrong | Fix |
|---|---|---|
| `app = Flask("myapp")` using a literal name | Resource lookup breaks unless `myapp` matches actual package | Use `Flask(__name__)` always |
| Creating `Flask` inside a request handler | A new app is created per request; contexts leak | Create app once at module level |
| Accessing `request` outside a request context | `RuntimeError: Working outside of request context` | Use `app.test_request_context()` in tests or CLI tasks |
| Registering blueprints after first request | `AssertionError` from `setupmethod` guard | Register all blueprints during app factory setup |
| Two blueprints with the same `name` | Second registration silently shadows the first | Use unique names; prefix with feature domain |
| `url_prefix` without leading slash | Routes silently do not match | Always start `url_prefix` with `"/"` |
| Storing mutable state on `g` across requests | `g` is reset each request; data is lost | Use a database, cache, or session for cross-request state |
| `app.run()` in production | Single-threaded dev server; no security hardening | Deploy with Gunicorn/uWSGI behind a reverse proxy |

---

## Decision Tree: Where Does This Code Go?

```
What are you adding?
│
├─ HTTP route handler?
│   └─ Use @app.route() or @blueprint.route()
│       ├─ Belongs to one feature area?  → Put in a Blueprint
│       └─ App-wide utility endpoint?    → Put directly on Flask app
│
├─ Runs before every request?
│   └─ Use @app.before_request() or @blueprint.before_request()
│       └─ Only for specific blueprint routes? → @blueprint.before_request()
│
├─ Runs after every request?
│   └─ Use @app.after_request()
│       └─ Only this one request?        → Use after_this_request()
│
├─ Handles a specific HTTP error code?
│   └─ Use @app.errorhandler(404)
│
├─ Shared per-request state?
│   └─ Use flask.g  (lives for one request only)
│
├─ Config value?
│   └─ Put in app.config  (UPPER_CASE keys only)
│
└─ Template helper / filter?
    └─ Use @app.template_filter() or @app.template_global()
```

**What to read next:** [02-core-architecture.md](02-core-architecture.md) — the internal data flow from WSGI call to response
