# AppContext and Request Dispatch Pipeline — In Depth

## Mechanism Identification

The single most important mechanism in Flask is the **AppContext + ContextVar proxy system** (`flask/src/flask/ctx.py` + `flask/src/flask/globals.py`). Once you understand it, every Flask behavior clicks into place:

- Why `request` can be imported at module level and still be request-specific
- Why you get `RuntimeError: Working outside of application context`
- Why `g` is reset every request
- Why `copy_current_request_context` exists for background tasks
- Why async views work at all

---

## Detailed Flow Diagram

```
                        ContextVar Store
                        ┌──────────────────────────────┐
                        │ _cv_app: ContextVar[AppContext]│
                        │                              │
  Thread/Greenlet/Task  │  Each execution context has  │
  A: _cv_app → ctx_A    │  its OWN slot in this var    │
  B: _cv_app → ctx_B    │                              │
  C: _cv_app → None     │                              │
                        └──────────────────────────────┘

Per-request lifecycle:

wsgi_app(environ, start_response)
    │
    ├─ ctx = AppContext.from_environ(app, environ)
    │        ctx.app = app
    │        ctx.g   = _AppCtxGlobals()        ← fresh namespace
    │        ctx._request = Request(environ)   ← werkzeug Request
    │        ctx._session = None               ← loaded on first access
    │
    ├─ ctx.push()
    │     token = _cv_app.set(ctx)             ← pushes into ContextVar
    │     ctx._cv_token = token
    │     appcontext_pushed.send(app)
    │
    │     NOW:
    │       request  → LocalProxy → _cv_app.get() → ctx → ctx._request
    │       g        → LocalProxy → _cv_app.get() → ctx → ctx.g
    │       session  → LocalProxy → _cv_app.get() → ctx → ctx.session (lazy)
    │       current_app → LocalProxy → _cv_app.get() → ctx → ctx.app
    │
    ├─ full_dispatch_request(ctx)
    │     [request handled, response built]
    │
    └─ ctx.pop()
          _cv_app.reset(ctx._cv_token)         ← restores previous value
          do_teardown_request(ctx, exc)
          do_teardown_appcontext(ctx, exc)
          appcontext_popped.send(app)
```

---

## Session Lazy Load Detail

```
ctx._session = None initially

First access to `session` proxy:
  LocalProxy → _cv_app.get() → ctx.session property
  ctx.session:
    if self._session is None:
        self._session = app.session_interface.open_session(app, self.request)
        if self._session is None:
            self._session = app.session_interface.make_null_session(app)
    return self._session

open_session():
  cookie_value = request.cookies.get(app.config["SESSION_COOKIE_NAME"])
  if not cookie_value: return SecureCookieSession()  ← empty session
  try:
    data = itsdangerous.URLSafeTimedSerializer.loads(
        cookie_value,
        max_age=app.config["PERMANENT_SESSION_LIFETIME"],
        salt="cookie-session"
    )
    return SecureCookieSession(data)
  except BadSignature:
    return SecureCookieSession()  ← tampered/expired → fresh session
```

---

## Cost / Complexity Budget

| Operation | Cost | Notes |
|---|---|---|
| `ContextVar.get()` | ~50 ns | C-level in CPython; negligible |
| `LocalProxy.__getattr__` | ~100-150 ns | Two extra attribute lookups vs direct |
| `ctx.push()` | ~1 μs | ContextVar.set + signal send |
| `ctx.pop()` | ~2-5 μs | Signal send + teardown list traversal |
| `open_session()` | ~20-200 μs | itsdangerous HMAC verify (CPU-bound) |
| `save_session()` | ~20-200 μs | itsdangerous HMAC sign (CPU-bound) |
| Full request overhead (no view) | ~500 μs | Werkzeug routing + context + signals |

---

## Failure Modes and Debugging

### RuntimeError: "Working outside of application context"

```
Cause:  Accessing current_app, g outside of request or app context
Detect: RuntimeError with message "Working outside of application context"

Reproduction:
    from flask import g
    g.value = "test"  ← no app context → RuntimeError

Fix:
    # In tests:
    with app.app_context():
        g.value = "test"

    # In scripts:
    with app.app_context():
        do_background_work()
```

### RuntimeError: "Working outside of request context"

```
Cause:  Accessing request or session outside active request
Detect: RuntimeError with message "Working outside of request context"

Fix:
    # In tests:
    with app.test_request_context("/path"):
        process_request_data(request)

    # In background tasks inside a view:
    from flask import copy_current_request_context

    @copy_current_request_context
    def background_task():
        data = request.json  ← safe: has its own copy of the context
    thread = Thread(target=background_task)
    thread.start()
```

### Context leaked (test isolation failure)

```
Cause:  AppContext pushed but not popped (test exits without cleanup)
Detect: flask/tests/conftest.py "leak_detector" fixture:
    while _app_ctx:
        leaks.append(_app_ctx._get_current_object())
        _app_ctx.pop()
    assert not leaks

Fix:
    Always use context managers:
    with app.app_context():     ← push/pop guaranteed
        ...
    with app.test_request_context():
        ...
```

### Session tampering not detected

```
Cause:  SECRET_KEY is empty string or None
Detect: Session data appears to work but any value can be written
Test:   app.config["SECRET_KEY"] = ""  →  session silently accepts writes

Fix:
    app.config["SECRET_KEY"] = secrets.token_hex(32)  ← in production
    Rotate SECRET_KEY → all existing sessions invalidated
```

---

## Optimization / Tuning

### Reducing per-request overhead

```
1. Disable signal sending if not needed (extensions only):
   app.config["PROPAGATE_EXCEPTIONS"] = False  (prod default)

2. Reduce session overhead:
   If session unused: session_interface = NullSessionInterface()
   → no cookie parsing, no HMAC work

3. Static files:
   Serve via nginx/CDN instead of Flask (USE_X_SENDFILE=True for local)

4. Template caching:
   TEMPLATES_AUTO_RELOAD = False in production (default when DEBUG=False)
   Jinja2 caches compiled templates in memory

5. Avoid session for large data:
   Session cookie max ~4KB (MAX_COOKIE_SIZE = 4093)
   Use server-side session (Flask-Session extension) for larger payloads
```

### Async view optimization

```
# Install async support:
pip install flask[async]  # adds asgiref

# Flask async runs via:
ensure_sync(async_view) → asgiref.sync.async_to_sync(async_view)

# This runs the coroutine in a thread pool
# NOT true async I/O unless using ASGI server (Hypercorn, uvicorn)

# For true async performance:
# 1. Use an ASGI server (hypercorn --bind 0.0.0.0:5000 app:app)
# 2. Mark views async def
# 3. Use async database drivers (asyncpg, aiofiles)
```

**What to read next:** [07-bundled-resources.md](07-bundled-resources.md) — map of every directory and file role
