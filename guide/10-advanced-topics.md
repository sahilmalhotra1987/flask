# Advanced Topics

## Advanced Feature Inventory

| Feature | File | When to use |
|---|---|---|
| Subclassing Flask | `src/flask/app.py` | Override dispatch, response class, or request class |
| Custom SessionInterface | `src/flask/sessions.py` | Server-side sessions, Redis, database sessions |
| Custom JSON Provider | `src/flask/json/provider.py` | Custom serialization (datetime, Decimal, custom types) |
| MethodView / View classes | `src/flask/views.py` | REST APIs with per-method logic |
| Signals | `src/flask/signals.py` | Extension development, debugging, metrics |
| `copy_current_request_context` | `src/flask/ctx.py` | Background threads that need request data |
| `stream_with_context` | `src/flask/helpers.py` | Streaming responses that need context |
| Host matching | `src/flask/sansio/app.py` | Multi-tenant apps on different domains |
| Nested blueprints | `src/flask/sansio/blueprints.py` | Complex URL hierarchies |
| Free-threaded Python (3.14t) | CI matrix | No GIL — Flask tests pass on 3.14t |

---

## Deep Dive 1: Subclassing Flask

```python
# Override the request class:
from flask import Flask, Request

class CustomRequest(Request):
    @property
    def user_agent_string(self):
        return self.headers.get("User-Agent", "")

class CustomApp(Flask):
    request_class = CustomRequest

    def dispatch_request(self, ctx):
        # Add custom logic before dispatch
        return super().dispatch_request(ctx)

app = CustomApp(__name__)
```

### Subclassing rules (from app.py __init_subclass__)

```
If you override these methods, the signature MUST include ctx: AppContext
as the second parameter (after self):

  handle_http_exception(self, ctx, e)
  handle_user_exception(self, ctx, e)
  handle_exception(self, ctx, e)
  log_exception(self, ctx, exc_info)
  dispatch_request(self, ctx)
  full_dispatch_request(self, ctx)
  finalize_request(self, ctx, rv, from_error_handler)
  make_default_options_response(self, ctx)
  preprocess_request(self, ctx)
  process_response(self, ctx, response)
  do_teardown_request(self, ctx, exc)
  do_teardown_appcontext(self, ctx, exc)

Missing ctx → DeprecationWarning in Flask 3.x
Not supported → AssertionError in Flask 4.0
```

---

## Deep Dive 2: Custom Session Interface

```python
from flask.sessions import SessionInterface, SessionMixin
from collections.abc import MutableMapping

class RedisSession(MutableMapping, SessionMixin):
    def __init__(self, initial_data, sid):
        self._data = dict(initial_data)
        self.sid = sid
    # ... implement MutableMapping methods

class RedisSessionInterface(SessionInterface):
    def open_session(self, app, request):
        sid = request.cookies.get(app.config["SESSION_COOKIE_NAME"])
        if sid:
            data = redis.hgetall(f"session:{sid}")
            return RedisSession(data, sid)
        return RedisSession({}, generate_new_sid())

    def save_session(self, app, session, response):
        if session.modified:
            redis.hmset(f"session:{session.sid}", dict(session))
            redis.expire(f"session:{session.sid}", 3600)
        response.set_cookie(
            app.config["SESSION_COOKIE_NAME"],
            session.sid,
            httponly=True,
            samesite="Lax"
        )

app.session_interface = RedisSessionInterface()
```

### SessionInterface methods to implement

| Method | Required | Purpose |
|---|---|---|
| `open_session(app, request)` | YES | Load session from request |
| `save_session(app, session, response)` | YES | Write session to response |
| `is_null_session(obj)` | no | Detect null session |
| `make_null_session(app)` | no | Return empty session when cookie invalid |

---

## Composition Patterns: Blueprint Nesting

```python
# Flask 2.0+ supports nested blueprints:
from flask import Blueprint

api_v1 = Blueprint("api_v1", __name__)
users = Blueprint("users", __name__)

@users.route("/")
def list_users():
    return jsonify([])

api_v1.register_blueprint(users, url_prefix="/users")
app.register_blueprint(api_v1, url_prefix="/api/v1")

# Result:
# GET /api/v1/users/ → endpoint "api_v1.users.list_users"
# url_for("api_v1.users.list_users") → "/api/v1/users/"
```

---

## Platform / Environment Differences

| Context | Behavior |
|---|---|
| Werkzeug dev server (flask run) | Single process; auto-reloader forks; not for production |
| Gunicorn sync workers | Multiple processes; each has own url_map copy |
| Gunicorn gevent workers | ContextVar works correctly (gevent patches contextvars) |
| Gunicorn gthread workers | ContextVar per thread; correct |
| Hypercorn / uvicorn (ASGI) | Full async; async views run without thread overhead |
| Free-threaded Python (3.14t) | GIL disabled; Flask passes CI with no changes needed |
| Docker containers | FLASK_ENV_FILE, FLASK_DEBUG via env vars |

---

## Reading the Git History

```bash
# See all major commits
cd flask/
git log --oneline -30

# Find commits explaining a design decision
git log --oneline --grep="context" --grep="merge" --all-match

# See why AppContext was merged with RequestContext (Flask 3.2)
git log --oneline --grep="RequestContext" --grep="merge" --all-match

# Full diff of a key file over time
git log --follow -p -- src/flask/ctx.py | head -200

# See what changed in recent minor release
git log --oneline stable..main

# Find commits that added a new hook type
git log --oneline --grep="before_request\|after_request\|teardown"

# Who last changed a specific line
git blame src/flask/globals.py
```

### Key design changes visible in git history

| What to search for | What you find |
|---|---|
| "RequestContext" merge | Flask 3.2: RequestContext merged into AppContext |
| "ContextVar" | Switch from thread-locals to contextvars (Flask 2.0) |
| "sansio" | Protocol-agnostic split (Flask 2.0) |
| "async" | Async view support addition (Flask 2.0) |
| "ensure_sync" | How async wrapping was implemented |

**What to read next:** [11-reference-card.md](11-reference-card.md) — zero prose quick-reference: all APIs, config keys, and commands in tables
