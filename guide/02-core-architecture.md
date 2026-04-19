# Core Architecture: AppContext and the WSGI Call Chain

## Three-Level Processing: Eager / Request-Time / Lazy

```
═══════════════════════════════════════════════════════════════════
LEVEL 1 — EAGER (at app creation)
  Flask(__name__)
  │  url_map = werkzeug.routing.Map()        ← route index built
  │  config loaded → default_config merged
  │  Jinja2 Environment created (lazy via cached_property)
  │  @app.route decorators execute           ← view_functions dict filled
  │  app.register_blueprint(bp)             ← blueprint routes merged
  └─ app is now a valid WSGI callable

═══════════════════════════════════════════════════════════════════
LEVEL 2 — REQUEST-TIME (per HTTP request)
  WSGI server → app(environ, start_response)
  │
  ├─ wsgi_app(environ, start_response)       [app.py: Flask.wsgi_app]
  │   AppContext.from_environ(app, environ)  ← creates Request, url_adapter
  │   ctx.push()                            ← _cv_app ContextVar set
  │   full_dispatch_request(ctx)
  │   │  request_started.send(app)          ← blinker signal
  │   │  preprocess_request(ctx)            ← before_request hooks
  │   │  dispatch_request(ctx)              ← matches endpoint, calls view
  │   │  finalize_request(ctx, rv)          ← make_response + after_request
  │   │  request_finished.send(app)         ← blinker signal
  │   └─ ctx.pop()                          ← teardown + ContextVar reset
  └─ Response yielded to WSGI server

═══════════════════════════════════════════════════════════════════
LEVEL 3 — LAZY (on first access within request)
  session: loaded from cookie on first access (itsdangerous decrypt)
  g:       _AppCtxGlobals() created fresh each AppContext push
  Jinja2:  templates located on first render_template() call
  url_adapter: bound to request environ in AppContext.__init__
```

---

## Key Design Decision Table

| Decision | What was chosen | Why |
|---|---|---|
| **Merged app+request context** | Single `AppContext` in Flask 3.2 (was two separate objects pre-3.2) | Simpler — 99% of code needs both anyway; eliminates "request context without app context" errors |
| **ContextVar instead of thread-local** | `contextvars.ContextVar` for `_cv_app` | Correct behavior under async views and greenlets; thread-locals broke with gevent |
| **Sansio split** | `sansio/` module for protocol-agnostic logic | Enables alternative transports (ASGI, testing) without reimplementing routing/hooks |
| **Werkzeug for routing** | Delegates to `werkzeug.routing.Map` | Battle-tested URL matching with converters, host matching, and redirect logic |
| **itsdangerous for sessions** | HMAC-signed cookie payload | Stateless sessions — no server-side storage needed; tampering detectable |
| **blinker for signals** | `Namespace` with named signals | Decoupled observability — extensions can hook lifecycle without modifying Flask internals |

---

## Data Flow Diagram: Request to Response

```
  HTTP Request (environ dict)
        │
        ▼
  Flask.wsgi_app(environ, start_response)           [app.py ~line 1190]
        │
        ├─ AppContext.from_environ(app, environ)
        │      Request(environ) created
        │      url_adapter = app.url_map.bind_to_environ(environ)
        │      ctx._request = request
        │
        ├─ ctx.push()  →  _cv_app.set(ctx)
        │      LocalProxy: request, g, session, current_app now resolve
        │
        ├─ full_dispatch_request(ctx)
        │      │
        │      ├─ request_started.send(app)
        │      │
        │      ├─ preprocess_request(ctx)
        │      │    for func in before_request_funcs[None + blueprints]:
        │      │        rv = func()
        │      │        if rv:  return rv immediately (short-circuit)
        │      │
        │      ├─ dispatch_request(ctx)
        │      │    rule = ctx.request.url_rule
        │      │    view_func = app.view_functions[rule.endpoint]
        │      │    return ensure_sync(view_func)(**view_args)
        │      │
        │      └─ finalize_request(ctx, rv)
        │           response = make_response(rv)
        │           for func in after_request_funcs:
        │               response = func(response)
        │           session_interface.save_session(app, session, response)
        │           request_finished.send(app, response=response)
        │           return response
        │
        ├─ ctx.pop()
        │      teardown_request functions run
        │      teardown_appcontext functions run
        │      _cv_app.reset(token)
        │
        └─ start_response(status, headers)
           yield response body chunks
```

---

## Key Insight: The Sansio Layer

```
┌────────────────────────────────────────────────────────────┐
│  KEY INSIGHT 1: Why sansio/ exists                         │
│                                                            │
│  sansio/app.py  → App class (routing, config, hooks)       │
│  sansio/scaffold.py → Scaffold (shared decorator methods)  │
│  sansio/blueprints.py → Blueprint protocol-agnostic logic  │
│                                                            │
│  app.py (Flask) inherits App and adds WSGI-specific code:  │
│    wsgi_app(), run(), test_client(), ensure_sync()         │
│                                                            │
│  This means Flask can be extended to non-WSGI transports   │
│  without touching the routing or hook machinery.           │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│  KEY INSIGHT 2: The ContextVar mechanism                   │
│                                                            │
│  _cv_app: ContextVar[AppContext]  (globals.py)             │
│                                                            │
│  request  = LocalProxy(_cv_app, unbound_message=...)       │
│  g        = LocalProxy(_cv_app, "g", ...)                  │
│  session  = LocalProxy(_cv_app, "session", ...)            │
│  current_app = LocalProxy(_cv_app, "app", ...)             │
│                                                            │
│  Reading `request.method` → LocalProxy reads _cv_app       │
│  → gets AppContext → returns ctx._request.method           │
│                                                            │
│  Each request/greenlet/asyncio-task has its own ContextVar │
│  value, so proxies are always safe to import globally.     │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│  KEY INSIGHT 3: make_response() is a type coercer          │
│                                                            │
│  View functions can return many types:                     │
│    str           → Response(body=str, status=200)          │
│    dict / list   → jsonify() → application/json Response   │
│    (body, status)→ Response with custom status code        │
│    (body, headers) → Response with extra headers           │
│    Response obj  → passed through unchanged                │
│                                                            │
│  make_response() in sansio/app.py handles all cases.       │
│  This is why view functions look so simple.                │
└────────────────────────────────────────────────────────────┘
```

---

## Error Path: What Happens When a View Raises

```
  View function raises Exception
        │
        ▼
  full_dispatch_request catches in except block
        │
        ├─ handle_user_exception(ctx, e)
        │    ├─ HTTPException?
        │    │    └─ handle_http_exception(ctx, e)
        │    │         find @errorhandler(code) or @errorhandler(ExcClass)
        │    │         if found: call handler
        │    │         if not: return e as-is (Werkzeug formats it)
        │    │
        │    └─ Other exception?
        │         find @errorhandler(ExcClass)
        │         if found: call handler → return response
        │         if not: re-raise (propagates to server)
        │
        ├─ PROPAGATE_EXCEPTIONS=True (debug/testing)?
        │    → re-raise unconditionally (debugger gets it)
        │
        └─ finalize_request(ctx, rv, from_error_handler=True)
             session save + teardown still runs
             request_finished signal NOT sent on unhandled error
```

**What to read next:** [03-system-mechanics.md](03-system-mechanics.md) — routing match algorithm, hook chains, and environment differences
