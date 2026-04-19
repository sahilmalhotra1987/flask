# Flask Internals Guide
## pallets/flask v3.2.0.dev — Deep Reference for Contributors

---

## Table of Contents

1. [Context Architecture](#1-context-architecture)
2. [Application Factory Pattern](#2-application-factory-pattern)
3. [Blueprint Architecture](#3-blueprint-architecture)
4. [Extension Pattern — init_app](#4-extension-pattern--init_app)
5. [Request Lifecycle Hooks](#5-request-lifecycle-hooks)
6. [Flask Testing Idioms](#6-flask-testing-idioms)
7. [CLI — current_app and @with_appcontext](#7-cli--current_app-and-with_appcontext)
8. [Common Gotchas](#8-common-gotchas)
9. [Quick Reference Card](#9-quick-reference-card)

---

## 1. Context Architecture

### The Single ContextVar

All context state in Flask 3.2 lives in **one** `ContextVar`:

```python
# flask/src/flask/globals.py
_cv_app: ContextVar[AppContext] = ContextVar("flask.app_ctx")
```

There is no longer a separate `_cv_tokens` for request vs. app context. A single `AppContext` object holds both app state and (optionally) request state. This is the result of merging `RequestContext` into `AppContext` in Flask 3.2.

### The Four Public Proxies

All four public proxies are `werkzeug.local.LocalProxy` objects that delegate to attributes of the single `AppContext` stored in `_cv_app`:

| Proxy | Source in AppContext | Available when |
|-------|---------------------|----------------|
| `current_app` | `_cv_app.get().app` | App context is active |
| `g` | `_cv_app.get().g` | App context is active |
| `request` | `_cv_app.get().request` | Request context is active (ctx has `_request`) |
| `session` | `_cv_app.get().session` | Request context is active |

```python
# How the proxies are defined (globals.py)
current_app: FlaskProxy = LocalProxy(_cv_app, "app", unbound_message=_no_app_msg)
g: _AppCtxGlobalsProxy = LocalProxy(_cv_app, "g", unbound_message=_no_app_msg)
request: RequestProxy = LocalProxy(_cv_app, "request", unbound_message=_no_req_msg)
session: SessionMixinProxy = LocalProxy(_cv_app, "session", unbound_message=_no_req_msg)
```

The second argument to `LocalProxy` is the **attribute name** to look up on the object returned by `_cv_app`. If the `ContextVar` is not set, `LocalProxy` raises the error in `unbound_message`.

### AppContext Lifecycle

`AppContext` is a context manager that sets/resets `_cv_app`:

```python
# flask/src/flask/ctx.py — simplified push/pop
def push(self) -> None:
    self._push_count += 1
    if self._cv_token is not None:
        return  # already pushed — nested push, just increment count
    self._cv_token = _cv_app.set(self)   # <-- THIS is what makes the proxies work
    appcontext_pushed.send(self.app, ...)
    if self._request is not None:
        self._get_session()        # open session lazily on first push
        if self.url_adapter is not None:
            self.match_request()   # URL routing

def pop(self, exc=None) -> None:
    self._push_count -= 1
    if self._push_count > 0:
        return  # still nested — do nothing yet
    # run teardown_request (if request ctx), then teardown_appcontext
    if self._request is not None:
        self.app.do_teardown_request(self, exc)
        self._request.close()
    self.app.do_teardown_appcontext(self, exc)
    _cv_app.reset(self._cv_token)  # <-- restore previous ContextVar value
    self._cv_token = None
    appcontext_popped.send(self.app, ...)
```

Key insight: `_cv_token` is a `contextvars.Token` object returned by `ContextVar.set()`. Calling `_cv_app.reset(token)` restores whatever value the ContextVar had before the push — this is how nested contexts work correctly in threads and asyncio tasks.

### AppContext vs Request Context (Flask 3.2 change)

Before 3.2, there were two separate context objects. Now there is one:

- `AppContext(app)` — app-only context. Has `app` and `g`. No `request`/`session`.
- `AppContext.from_environ(app, environ)` — request context. Has `app`, `g`, `request`, and `session`.

The `has_request` property distinguishes them:
```python
@property
def has_request(self) -> bool:
    return self._request is not None
```

`RequestContext` is now a deprecated alias for `AppContext` (removed in Flask 4.0).

### _AppCtxGlobals (the `g` object)

`g` is an instance of `_AppCtxGlobals` created fresh for each `AppContext`:

```python
class _AppCtxGlobals:
    # Plain namespace — arbitrary attribute assignment
    def __getattr__(self, name):
        try:
            return self.__dict__[name]
        except KeyError:
            raise AttributeError(name) from None

    # dict-like helpers
    def get(self, name, default=None): ...
    def pop(self, name, default=_sentinel): ...
    def setdefault(self, name, default=None): ...
    def __contains__(self, item): return item in self.__dict__
    def __iter__(self): return iter(self.__dict__)
```

`g` resets at the start of each request (a new `AppContext` is created) and at the end of each CLI command invocation. It is **not** persistent across requests.

### Checking Context Availability

```python
from flask.ctx import has_app_context, has_request_context

# True if _cv_app is set to anything
has_app_context()     # -> current_app and g available

# True if _cv_app is set AND context has a request
has_request_context() # -> request and session also available
```

Both functions check `_cv_app.get(None)` to avoid raising an exception.

---

## 2. Application Factory Pattern

### The Pattern

The factory pattern defers app creation so the app can be configured differently for production, development, and testing without module-level side effects.

The canonical factory from the Flask tutorial (`flask/examples/tutorial/flaskr/__init__.py`):

```python
def create_app(test_config=None):
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    
    # 1. Default config
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "flaskr.sqlite"),
    )

    # 2. Override from instance config or test config
    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.update(test_config)

    # 3. Ensure folders exist
    os.makedirs(app.instance_path, exist_ok=True)

    # 4. Inline routes (simple apps)
    @app.route("/hello")
    def hello():
        return "Hello, World!"

    # 5. Register extensions
    from . import db
    db.init_app(app)

    # 6. Register blueprints
    from . import auth, blog
    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)

    return app
```

### How the CLI Discovers the Factory

`flask/src/flask/cli.py` — `find_best_app()` looks for factories in this order:

1. Module attribute named `app` or `application` that is a `Flask` instance.
2. The only `Flask` instance in the module's `__dict__`.
3. A callable named `create_app` or `make_app` — called with no arguments.

```python
# flask/src/flask/cli.py
for attr_name in ("create_app", "make_app"):
    app_factory = getattr(module, attr_name, None)
    if inspect.isfunction(app_factory):
        try:
            app = app_factory()
            if isinstance(app, Flask):
                return app
        except TypeError as e:
            if not _called_with_wrong_args(app_factory):
                raise
```

You can also call the factory with arguments via the CLI:
```
flask --app "mypackage:create_app('production')" run
```

---

## 3. Blueprint Architecture

### What a Blueprint Is

A `Blueprint` is a deferred registration mechanism. It collects route and hook definitions in a list of `deferred_functions` and replays them against the real `Flask` app when `app.register_blueprint(bp)` is called.

```
flask/src/flask/sansio/blueprints.py   — Blueprint base (IO-free)
flask/src/flask/blueprints.py          — Blueprint (WSGI layer, CLI group)
```

The class hierarchy:
```
Scaffold (sansio/scaffold.py)
  └── Blueprint (sansio/blueprints.py) — deferred_functions, register()
        └── Blueprint (blueprints.py)  — adds self.cli = AppGroup()
  └── App (sansio/app.py)
        └── Flask (app.py)
```

### Creating and Registering a Blueprint

```python
from flask import Blueprint

# name must not contain dots, import_name is usually __name__
auth = Blueprint("auth", __name__, url_prefix="/auth")

@auth.route("/login")
def login():
    ...

@auth.before_request
def check_auth():
    ...

# In create_app():
app.register_blueprint(auth)
# or with an override:
app.register_blueprint(auth, url_prefix="/v2/auth")
```

### How Registration Works Internally

`Blueprint.register(app, options)` in `sansio/blueprints.py`:

1. Validates the name is not already registered.
2. Creates a `BlueprintSetupState(blueprint, app, options, first_registration)`.
3. Calls every function in `blueprint.deferred_functions` with the state.
4. Recursively registers nested blueprints.

`BlueprintSetupState.add_url_rule()` prefixes the URL with `url_prefix` and prefixes the endpoint with `blueprint.name.`:

```python
self.app.add_url_rule(
    rule,
    f"{self.name_prefix}.{self.name}.{endpoint}".lstrip("."),
    view_func,
    ...
)
```

This is why `url_for("auth.login")` works — the endpoint is stored as `"auth.login"`.

### Nested Blueprints

```python
parent = Blueprint("parent", __name__, url_prefix="/parent")
child = Blueprint("child", __name__, url_prefix="/child")
parent.register_blueprint(child)

app.register_blueprint(parent)
# child routes are at /parent/child/...
# endpoints are "parent.child.viewname"
```

### Blueprint CLI Commands

Each `Blueprint` (WSGI layer) gets its own `AppGroup` assigned to `self.cli`:

```python
# blueprints.py
self.cli = AppGroup()
self.cli.name = self.name
```

Adding CLI commands to a blueprint:

```python
@auth.cli.command("create-admin")
def create_admin():
    ...
```

Available as `flask auth create-admin` after registration.

---

## 4. Extension Pattern — init_app

### The Pattern

Extensions are designed to work with or without the factory pattern. The standard idiom:

```python
class MyExtension:
    def __init__(self, app=None):
        self.app = app
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        # Store extension config defaults
        app.config.setdefault("MY_EXT_SETTING", "default")
        # Register teardown, signals, CLI commands, etc.
        app.teardown_appcontext(self._teardown)
        # Store the extension on app.extensions (keyed by package name)
        app.extensions["my_ext"] = self

    def _teardown(self, exc):
        ...
```

Usage with factory:
```python
my_ext = MyExtension()  # no app yet

def create_app():
    app = Flask(__name__)
    my_ext.init_app(app)  # bind to app
    return app
```

### The Tutorial Example (db.py)

The Flask tutorial shows the minimal form — a module with an `init_app()` function (not a class):

```python
# flask/examples/tutorial/flaskr/db.py
def init_app(app):
    app.teardown_appcontext(close_db)   # close DB on context pop
    app.cli.add_command(init_db_command) # register CLI command

# In create_app():
db.init_app(app)
```

### The Celery Example

`flask/examples/celery/src/task_app/__init__.py` shows how to push an app context inside a Celery worker task:

```python
def celery_init_app(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():   # push app ctx for each task
                return self.run(*args, **kwargs)

    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object(app.config["CELERY"])
    app.extensions["celery"] = celery_app  # store on app.extensions
    return celery_app
```

### app.extensions

`app.extensions` is a plain `dict[str, Any]` initialized in `sansio/app.py`:

```python
self.extensions: dict[str, t.Any] = {}
```

The convention is to key it by the extension package name, e.g., `"sqlalchemy"`, `"celery"`.

---

## 5. Request Lifecycle Hooks

### Complete Lifecycle (One HTTP Request)

```
WSGI server calls Flask.__call__(environ, start_response)
  └── Flask.wsgi_app(environ, start_response)
        1. ctx = AppContext.from_environ(app, environ)
        2. ctx.push()
              _cv_app.set(ctx)               # make proxies available
              appcontext_pushed signal
              open_session()                 # lazy — happens here
              match_request()               # URL routing
        3. Flask.full_dispatch_request(ctx)
              request_started signal
              4. Flask.preprocess_request(ctx)
                    url_value_preprocessors (app, then blueprints)
                    before_request_funcs (app key=None, then blueprint keys)
              5. Flask.dispatch_request(ctx)
                    view_functions[rule.endpoint](**view_args)
              6. Flask.finalize_request(ctx, rv)
                    make_response(rv)
                    7. Flask.process_response(ctx, response)
                          after_this_request callbacks
                          after_request_funcs (blueprint, then app) — REVERSED order
                          session_interface.save_session()
                    request_finished signal
        8. ctx.pop(error)
              Flask.do_teardown_request(ctx, exc)
                    teardown_request_funcs (blueprint, then app) — ALL called
                    request_tearing_down signal
              request.close()
              Flask.do_teardown_appcontext(ctx, exc)
                    teardown_appcontext_funcs — ALL called, REVERSED order
                    appcontext_tearing_down signal
              _cv_app.reset(token)           # clear ContextVar
              appcontext_popped signal
```

### Hook Registration

All hooks are registered via decorators on `Scaffold` (both `Flask` and `Blueprint` inherit `Scaffold`):

```python
@app.before_request
def load_user():
    if "user_id" in session:
        g.user = db.session.get(session["user_id"])
    # Returning None means "continue". Returning a value short-circuits dispatch.

@app.after_request
def add_header(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response  # must return response

@app.teardown_request
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()
    # Return value ignored. exc is the unhandled exception or None.

@app.teardown_appcontext
def shutdown_session(exc):
    db_session.remove()
```

### Blueprint-Scoped vs App-Wide

When a request hits a blueprint route, the hooks run in this order:

| Hook | Execution order |
|------|----------------|
| `before_request` | App (None key) first, then blueprint |
| `after_request` | Blueprint first, then app — and each list is **reversed** |
| `teardown_request` | Blueprint first, then app — all called regardless of exceptions |
| `teardown_appcontext` | App-level only — reversed order |

To register a blueprint hook that runs for every request (not just blueprint requests), use `before_app_request`, `after_app_request`, `teardown_app_request`.

### Storage Internals

Hooks are stored in dicts keyed by blueprint name (or `None` for app-level):

```python
self.before_request_funcs: dict[str | None, list[BeforeRequestCallable]] = {}
self.after_request_funcs: dict[str | None, list[AfterRequestCallable]] = {}
self.teardown_request_funcs: dict[str | None, list[TeardownCallable]] = {}
```

`None` key = applies to all requests. Blueprint name key = applies only when that blueprint handles the request.

### after_this_request

One-shot `after_request` registered inside a view function:

```python
from flask import after_this_request

@app.route("/")
def index():
    @after_this_request
    def add_header(response):
        response.headers["X-Foo"] = "Bar"
        return response
    return "Hello"
```

Stored in `ctx._after_request_functions` (on the `AppContext`), run first in `process_response`.

---

## 6. Flask Testing Idioms

### Standard Fixtures (conftest.py)

```python
# flask/tests/conftest.py

@pytest.fixture
def app():
    app = Flask("flask_test", root_path=os.path.dirname(__file__))
    app.config.update(
        TESTING=True,
        SECRET_KEY="test key",
    )
    return app

@pytest.fixture
def app_ctx(app):
    with app.app_context() as ctx:
        yield ctx            # ctx is AppContext — use current_app, g inside test

@pytest.fixture
def req_ctx(app):
    with app.test_request_context() as ctx:
        yield ctx            # ctx has request, session, current_app, g

@pytest.fixture
def client(app):
    return app.test_client()  # werkzeug Client, makes real HTTP-like requests
```

### The Leak Detector

The test suite uses an `autouse` fixture that fails if any context is still active after a test:

```python
@pytest.fixture(autouse=True)
def leak_detector():
    yield
    leaks = []
    while _app_ctx:          # truthy if ContextVar is set
        leaks.append(_app_ctx._get_current_object())
        _app_ctx.pop()
    assert not leaks
```

This catches tests that push a context but forget to pop it. If you see `assert not leaks` failing, your test is not cleaning up its context.

### Testing with the Test Client

```python
def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Welcome" in response.data

def test_json_endpoint(client):
    response = client.post("/api/data", json={"key": "value"})
    assert response.status_code == 201
    data = response.get_json()
    assert data["status"] == "created"

def test_redirect(client):
    response = client.get("/old-url")
    assert response.status_code == 302
    assert response.headers["Location"] == "/new-url"
```

### Testing with Request Context

```python
def test_url_for(app):
    with app.test_request_context("/"):
        # request, session, g, current_app all available
        url = url_for("index")
        assert url == "/"
```

### Testing with App Context Only

```python
def test_db_init(app):
    with app.app_context():
        # current_app and g available; request/session are NOT
        init_db()
        assert table_exists("users")
```

### Testing CLI Commands

```python
def test_init_db_command(app, runner):
    result = runner.invoke(args=["init-db"])
    assert "Initialized" in result.output

# runner fixture:
@pytest.fixture
def runner(app):
    return app.test_cli_runner()
```

### Environment Isolation

The conftest resets `FLASK_APP`, `FLASK_DEBUG`, `FLASK_RUN_FROM_CLI`, and `WERKZEUG_RUN_MAIN` before and after each test using `monkeypatch`. This prevents test-to-test contamination through environment variables.

---

## 7. CLI — current_app and @with_appcontext

### Why CLI Commands Need an App Context

CLI commands run outside the WSGI request cycle. There is no HTTP request pushing a context. The `flask` CLI must explicitly push an app context so that `current_app`, `g`, and extensions are available.

### with_appcontext Decorator

```python
# flask/src/flask/cli.py
def with_appcontext(f: F) -> F:
    @click.pass_context
    def decorator(ctx: click.Context, /, *args, **kwargs):
        if not current_app:                         # proxy is falsy when not set
            app = ctx.ensure_object(ScriptInfo).load_app()
            ctx.with_resource(app.app_context())    # push ctx, auto-pop on command exit

        return ctx.invoke(f, *args, **kwargs)

    return update_wrapper(decorator, f)
```

`ctx.with_resource(app.app_context())` uses Click's cleanup stack — the context manager's `__exit__` is called when the Click invocation ends, which pops the Flask app context.

**When you need @with_appcontext:**
- Standalone `@click.command` functions registered outside of `app.cli` or a blueprint's `.cli`.

**When you do NOT need @with_appcontext:**
- Commands registered on `app.cli` or `blueprint.cli` — the context is pushed automatically.
- Commands inside an `AppGroup` — `AppGroup.command()` wraps with `with_appcontext` by default.

### AppGroup

`AppGroup` is a `click.Group` that auto-wraps all subcommands with `with_appcontext`:

```python
class AppGroup(click.Group):
    def command(self, *args, **kwargs):
        wrap_for_ctx = kwargs.pop("with_appcontext", True)

        def decorator(f):
            if wrap_for_ctx:
                f = with_appcontext(f)
            return super(AppGroup, self).command(*args, **kwargs)(f)

        return decorator
```

You can opt out: `@app.cli.command(with_appcontext=False)`.

### FlaskGroup and ScriptInfo

`FlaskGroup` is the top-level Click group that powers the `flask` command. Its key behavior:

1. `make_context()` creates a `ScriptInfo` as the Click context object.
2. `get_command()` calls `ScriptInfo.load_app()` and pushes an app context before returning commands from `app.cli`.
3. Options `--app/-A`, `--debug/--no-debug`, `--env-file/-e` are processed eagerly via callbacks.

`ScriptInfo.load_app()` discovers the app in this order:
1. `self.create_app()` — if a factory was passed to `FlaskGroup`.
2. `FLASK_APP` env var or `--app` option: split on `:`, import module, call factory or get attribute.
3. Auto-discover `wsgi.py` or `app.py` in the current directory.

### Built-in Commands

| Command | Context | Uses |
|---------|---------|------|
| `flask run` | No app ctx during run (passed as WSGI app) | `@pass_script_info` |
| `flask shell` | `@with_appcontext` | `current_app.make_shell_context()` |
| `flask routes` | `@with_appcontext` | `current_app.url_map.iter_rules()` |

### Registering Custom Commands

```python
# On the app directly
@app.cli.command("seed-db")
def seed_db():
    # current_app is available — AppGroup wraps with with_appcontext
    db = get_db()
    ...

# On a blueprint
@bp.cli.command("list-users")
def list_users():
    users = User.query.all()
    ...

# With arguments
@app.cli.command("create-user")
@click.argument("username")
@click.option("--admin", is_flag=True)
def create_user(username, admin):
    ...
```

### Standalone Click Commands (outside app.cli)

If you register a command outside of `app.cli`, you must add `@with_appcontext` manually:

```python
import click
from flask.cli import with_appcontext

@click.command()
@with_appcontext
def my_command():
    click.echo(current_app.name)

app.cli.add_command(my_command)   # once added to app.cli, ctx is guaranteed anyway
```

For commands in a completely separate CLI tool, `with_appcontext` is essential.

### How the App Context Gets Into CLI in Detail

```
$ flask routes

FlaskGroup.make_context()
  -> creates ScriptInfo as ctx.obj

FlaskGroup.get_command(ctx, "routes")
  -> info = ctx.ensure_object(ScriptInfo)
  -> app = info.load_app()              # load Flask app
  -> ctx.with_resource(app.app_context())  # push app context
  -> return app.cli.get_command(ctx, "routes")
                                        # routes_command has @with_appcontext
                                        # but since current_app is now set,
                                        # with_appcontext is a no-op

routes_command runs:
  -> current_app.url_map.iter_rules()  # works because context is active
```

---

## 8. Common Gotchas

### Gotcha 1: Using Proxies Outside a Context

```python
# WRONG — raises RuntimeError: Working outside of application context.
from flask import current_app
print(current_app.name)

# CORRECT
with app.app_context():
    print(current_app.name)
```

The error message is the content of `_no_app_msg` in `globals.py`.

### Gotcha 2: g Is Not Persistent Across Requests

```python
# g is reset for EVERY request. This does NOT cache across requests.
@app.before_request
def load_user():
    g.user = User.query.get(session.get("user_id"))

# g also resets at the end of CLI commands.
```

Use the database, Redis, or another real cache for cross-request data.

### Gotcha 3: url_for Outside a Request Context

`url_for` requires an active request context (to know the host, scheme, etc.) or a `SERVER_NAME` configured and an active app context with a URL adapter:

```python
# WRONG — outside request context without SERVER_NAME:
with app.app_context():
    url = url_for("index")  # raises RuntimeError

# CORRECT for tests:
with app.test_request_context("/"):
    url = url_for("index")   # works

# CORRECT for app with SERVER_NAME configured:
app.config["SERVER_NAME"] = "example.com"
with app.app_context():
    url = url_for("index")  # works
```

### Gotcha 4: Circular Imports in the Factory Pattern

```python
# extensions.py
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()  # created without app

# models.py
from .extensions import db  # OK — db exists, just not bound

class User(db.Model): ...

# __init__.py (create_app)
from .extensions import db
from . import models  # import after db is defined
db.init_app(app)
```

Never import from the app factory module at the module level. Use local imports inside functions or use the `from . import` pattern inside `create_app`.

### Gotcha 5: Modifying a Blueprint After Registration

```python
bp = Blueprint("auth", __name__)

@bp.route("/login")
def login(): ...

app.register_blueprint(bp)  # registration happens here

@bp.route("/logout")  # WRONG — raises AssertionError
def logout(): ...
```

`Blueprint._check_setup_finished()` raises `AssertionError` if you call any `@setupmethod` after `_got_registered_once` is set. All routes and hooks must be defined before calling `register_blueprint`.

### Gotcha 6: Session Access and Vary Headers

Accessing `session` in a task (e.g., via `copy_current_request_context`) after the response has been sent will not set the `Vary: Cookie` header. Access `session` in the view before spawning background work:

```python
@app.route("/task")
def start_task():
    user_id = session.get("user_id")  # read session here
    # then pass user_id to the background task, not session itself
```

### Gotcha 7: Teardown Functions Must Not Raise

Teardown functions (`teardown_request`, `teardown_appcontext`) are all called even if earlier ones fail (Flask 3.2 uses `_CollectErrors` to collect errors). However, exceptions from teardown functions are re-raised after all teardowns complete. Keep teardown functions safe:

```python
@app.teardown_appcontext
def close_db(exc):
    try:
        db = g.pop("db", None)
        if db is not None:
            db.close()
    except Exception:
        app.logger.exception("Failed to close database connection")
```

### Gotcha 8: Blueprint Endpoint Naming

Endpoint names are prefixed with the blueprint name:

```python
# Blueprint named "auth", view function "login"
# Endpoint is "auth.login"
url_for("auth.login")     # correct
url_for("login")          # NameError — not found
```

Nested blueprints use dot notation: `"parent.child.viewname"`.

---

## 9. Quick Reference Card

### Context Availability Matrix

| Situation | `current_app` | `g` | `request` | `session` |
|-----------|:---:|:---:|:---:|:---:|
| Inside view function | YES | YES | YES | YES |
| `before_request` / `after_request` | YES | YES | YES | YES |
| `teardown_request` | YES | YES | YES | YES |
| `teardown_appcontext` | YES | YES | NO | NO |
| Inside `with app.app_context():` | YES | YES | NO | NO |
| Inside `with app.test_request_context():` | YES | YES | YES | YES |
| CLI command (via AppGroup / app.cli) | YES | YES | NO | NO |
| CLI command with `@with_appcontext` | YES | YES | NO | NO |
| Outside any context | NO | NO | NO | NO |

### Key File Locations

| What | File |
|------|------|
| All four proxies defined | `flask/src/flask/globals.py` |
| `AppContext` push/pop | `flask/src/flask/ctx.py` |
| `_AppCtxGlobals` (g) | `flask/src/flask/ctx.py` |
| Request lifecycle | `flask/src/flask/app.py` → `wsgi_app`, `full_dispatch_request` |
| Hook registration | `flask/src/flask/sansio/scaffold.py` |
| Blueprint registration | `flask/src/flask/sansio/blueprints.py` |
| `with_appcontext`, `FlaskGroup`, `ScriptInfo` | `flask/src/flask/cli.py` |
| Test fixtures | `flask/tests/conftest.py` |
| Tutorial factory example | `flask/examples/tutorial/flaskr/__init__.py` |

### The Five Lines That Make Everything Work

```python
# 1. The single ContextVar that backs all proxies
_cv_app: ContextVar[AppContext] = ContextVar("flask.app_ctx")

# 2. Push sets it
self._cv_token = _cv_app.set(self)

# 3. Pop resets it (restores previous value, enabling nesting)
_cv_app.reset(self._cv_token)

# 4. Proxies delegate attribute access to the stored AppContext
current_app = LocalProxy(_cv_app, "app")

# 5. with_appcontext ensures CLI commands have a context
ctx.with_resource(app.app_context())
```

### Common Patterns Cheat Sheet

```python
# Push app context manually (setup, scripts, tests)
with app.app_context():
    ...

# Push request context (unit-testing URL-dependent code)
with app.test_request_context("/path", method="POST", json={...}):
    ...

# HTTP test client (integration tests)
client = app.test_client()
response = client.get("/path")
assert response.status_code == 200

# CLI test runner
runner = app.test_cli_runner()
result = runner.invoke(args=["my-command", "--arg", "value"])
assert result.exit_code == 0

# Check context is active before using proxies
from flask.ctx import has_app_context, has_request_context
if has_app_context():
    current_app.logger.info(...)

# Register teardown that runs for every request
@app.teardown_appcontext
def close_db(exc):
    ...

# Per-request one-shot after_request
@app.route("/")
def index():
    @after_this_request
    def add_header(response):
        response.headers["X-Foo"] = "bar"
        return response
    return "Hello"

# Blueprint URL generation
url_for("blueprint_name.view_name", param=value)

# Background task with context copy
from flask.ctx import copy_current_request_context

@app.route("/async-task")
def start():
    @copy_current_request_context
    def task():
        # has access to request data from the parent
        data = request.json
        ...
    threading.Thread(target=task).start()
    return "started"
```

---

*Guide generated from reading pallets/flask v3.2.0.dev source at `flask/src/flask/` and `flask/tests/conftest.py`.*
