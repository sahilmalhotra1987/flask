# Domain Guide: Routing, Sessions, Templating, and Async

Four functional domains in Flask, each with its own configuration surface, gotchas, and decision paths.

---

## Domain 1: Routing

### Decision Tree: Which Route Pattern to Use?

```
What does the URL segment contain?
│
├─ Integer (user ID, item ID)?
│   → <int:id>     e.g., /users/<int:user_id>
│
├─ Float?
│   → <float:value>
│
├─ String without slashes (default)?
│   → <string:name>  or just  <name>
│
├─ File path with slashes?
│   → <path:filename>  e.g., /files/<path:filename>
│
├─ UUID (hex format)?
│   → <uuid:id>
│
└─ Custom format (date, slug, etc.)?
    → Register custom converter:
       from werkzeug.routing import BaseConverter
       class DateConverter(BaseConverter):
           regex = r'\d{4}-\d{2}-\d{2}'
       app.url_map.converters['date'] = DateConverter
       @app.route("/events/<date:event_date>")
```

### Routing Gotchas

| Gotcha | What happens | Fix |
|---|---|---|
| Trailing slash in rule `/users/` but request to `/users` | Werkzeug issues 308 redirect to `/users/` | Decide once; be consistent |
| No trailing slash in rule `/users` but request to `/users/` | 404 | Use `strict_slashes=False` on route if needed |
| Two rules matching same URL with different methods | Correct — Flask dispatches by method | Expected behavior |
| Blueprint url_prefix without leading `/` | Routes silently broken | Always start with `/` |
| `url_for("endpoint")` fails with BuildError | Endpoint not registered or wrong blueprint prefix | Check `flask routes` output |
| `<int:id>` receives `0` | Valid — `<int:id>` accepts zero | Use explicit validation in view if 0 is invalid |

---

## Domain 2: Sessions

### How Sessions Work

```
Client sends:   Cookie: session=<itsdangerous-signed-payload>
                         │
                         ▼
                itsdangerous.URLSafeTimedSerializer.loads()
                         │  verifies HMAC with SECRET_KEY
                         ▼
                SecureCookieSession({"user_id": "alice", ...})
                         │
                         ▼
              Accessible as: session["user_id"]

Server sends:   Set-Cookie: session=<new-signed-payload>; HttpOnly; SameSite=Lax
                (only if session.modified = True)
```

### Session Configuration Keys

| Config Key | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | `None` (required) | HMAC signing key |
| `SECRET_KEY_FALLBACKS` | `None` | List of old keys for rotation |
| `SESSION_COOKIE_NAME` | `"session"` | Cookie name |
| `SESSION_COOKIE_HTTPONLY` | `True` | Block JS access |
| `SESSION_COOKIE_SECURE` | `False` | HTTPS only (set True in prod) |
| `SESSION_COOKIE_SAMESITE` | `None` | `"Lax"` or `"Strict"` recommended |
| `SESSION_COOKIE_DOMAIN` | `None` | Cookie domain scope |
| `PERMANENT_SESSION_LIFETIME` | 31 days | Max age for permanent sessions |
| `SESSION_REFRESH_EACH_REQUEST` | `True` | Re-send cookie on every response |
| `MAX_COOKIE_SIZE` | 4093 bytes | Warn if exceeded |

### Session Gotchas

| Gotcha | What happens | Fix |
|---|---|---|
| `SECRET_KEY` not set | RuntimeError when saving session | Always set `SECRET_KEY` |
| Storing large objects in session | Cookie > 4KB; browser may reject | Store ID only; look up in DB |
| Modifying mutable in session (`session["list"].append(x)`) | `session.modified` stays False | Set `session.modified = True` explicitly |
| Session shared across subdomains | `SESSION_COOKIE_DOMAIN` = parent domain | Set to specific domain |
| `session.permanent = True` needed for long-lived sessions | Without it: session expires on browser close | Set before first write |

---

## Domain 3: Templating

### Decision Tree: Template vs JSON Response

```
What is the client?
│
├─ Browser requesting an HTML page?
│   └─ Use render_template("template.html", var=value)
│       Template lives in: templates/<blueprint_name>/<name>.html
│
├─ JavaScript frontend (fetch/axios)?
│   └─ Use jsonify(data) or return dict (auto-jsonified)
│
├─ Mixed (server-rendered + API)?
│   └─ Use Blueprints to separate concerns:
│       api_bp → JSON views
│       web_bp → HTML views
│
└─ Streaming response (large file, SSE)?
    └─ Use stream_template("template.html") or stream_with_context()
```

### Template Context Injection

```python
# 1. Pass vars directly:
render_template("user.html", name="Alice", items=[1, 2, 3])

# 2. Context processor (available in ALL templates):
@app.context_processor
def inject_user():
    return {"current_user": g.get("current_user")}

# 3. Blueprint-scoped context processor:
@auth_bp.context_processor
def inject_auth():
    return {"is_logged_in": "user_id" in session}

# Built-in template globals (always available):
# request, session, g, config, url_for, get_flashed_messages
```

### Jinja2 Auto-escape Rules

```
Auto-escape enabled by default for: .html, .htm, .xml, .xhtml, .svg
Auto-escape disabled for:           .txt, .rst, .md (and unknown extensions)

To manually mark safe:
  {{ variable | safe }}           ← in template
  from markupsafe import Markup
  Markup("<b>safe</b>")           ← in Python

NEVER do: return f"<p>{user_input}</p>"  ← XSS vulnerability
ALWAYS do: return render_template("page.html", content=user_input)
```

---

## Domain 4: Async Views

### Decision Tree: Should This View Be Async?

```
Does this view...
│
├─ Do CPU-bound work only?
│   → Use sync def view()
│       Async adds overhead with no benefit for CPU work
│
├─ Do I/O with async library (aiofiles, asyncpg, httpx async)?
│   → Use async def view()
│       Requires: pip install flask[async]
│       Best with ASGI server (Hypercorn, uvicorn)
│
├─ Call sync I/O (sqlite3, requests, psycopg2)?
│   → Use sync def view()
│       Wrapping sync I/O in async def does NOT improve performance
│
└─ Mix of async and sync?
    → Use async def view() + asyncio.to_thread() for sync calls
```

### How Async Views Run

```python
# flask/src/flask/app.py ensure_sync():
def ensure_sync(self, func):
    if iscoroutinefunction(func):
        return self.async_to_sync(func)   # wraps with asgiref
    return func                            # sync: no change

# async_to_sync():
def async_to_sync(self, func):
    from asgiref.sync import async_to_sync as asgiref_async_to_sync
    return asgiref_async_to_sync(func)
    # Runs coroutine in a new event loop in a thread pool worker
```

### Async Gotchas

| Gotcha | What happens | Fix |
|---|---|---|
| `pip install flask` without `[async]` | `RuntimeError: Install Flask with the 'async' extra` | `pip install flask[async]` |
| Async view on WSGI server (Gunicorn sync worker) | Works but via thread pool, no true concurrency | Use Hypercorn or uvicorn for real async |
| Calling `time.sleep()` inside async view | Blocks event loop thread | Use `await asyncio.sleep()` |
| Accessing `request` in a spawned asyncio task | Context not propagated | Use `copy_current_request_context` or pass data explicitly |

---

## Cross-Domain Rules

| Rule | Domains affected |
|---|---|
| Always set `SECRET_KEY` before using sessions | Sessions |
| Register blueprints before first request | Routing, Templates |
| Only UPPERCASE keys read from config files | All domains |
| `g` is reset every request — do not persist across requests | Sessions, Routing |
| Template variables auto-escaped for HTML extensions | Templating |
| `ensure_sync()` wraps async views — WSGI transport always synchronous | Async |
| Teardown functions run even on exception | All domains (resource cleanup) |

**What to read next:** [10-advanced-topics.md](10-advanced-topics.md) — subclassing Flask, custom session backends, and reading the git history
